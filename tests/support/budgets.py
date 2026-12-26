"""Wall-clock and memory budgets: the one place a time or a memory number becomes a pass condition (the test guide,
`tests/README.md`, rule 7).

Not a test module. A bound in seconds was measured on one machine; on a slower or a loaded one the same code takes
longer, and a fixed number then fails code that is fine. So a bound is written as its base (the number measured on
the machine the bounds were set on) and asked for through `seconds(base)`, which multiplies it by the calibration
factor of this run: a fixed reference workload (`reference_workload`, about a tenth of a second), timed best of `RUNS`
once per test session at the first budget asked for, over the time it took on that machine (`REFERENCE_SECONDS`). The
factor is never below 1, so a fast machine never tightens a bound, and at factor 1 every bound is its base. It is
never above `FACTOR_LIMIT`: a first measure past it is measured once more (a load that passes), and when the second is
past it too, every budget asked for fails (`MachineTooLoaded`), never passes with a looser bound and never skips, so
that a heavily loaded run cannot hide a regression by loosening every bound. No test is ever run again.

A bound is a `Bound`: a number of seconds that shows the factor it was judged at, so that a missed budget says whether
the machine or the code was slow (pytest shows the bound in the failed comparison; a bound plus a number is one too).
The factor measures the machine's speed; load is held down by the gate rules, and a test that must hold under load
compares against a reference timed in the same run.

Memory is not scaled: the bytes a step holds do not depend on the speed of the machine. `CHILD_CEILING` is the one
ceiling a watcher stops a child at, and `held_under(base_bytes)` names a memory pass condition, which must sit below
that ceiling (else the watcher would stop the child before the condition could judge it).

A child that a test writes out reads its ceiling from this module (`from budgets import CHILD_CEILING`, with
`tests/support` on its path) and asks for no time: the parent judges the seconds a child reports.
"""

from __future__ import annotations

import json
import os
import re
import time
from collections.abc import Callable
from typing import Self

REFERENCE_SECONDS = 0.098
"""Seconds `reference_workload` took, best of `RUNS`, on the machine the bounds were set on: the macOS machine (Apple
M1 Max, 10 cores, CPython 3.12.12 under uv) where the bases were measured, on 24 Dec 2026, while a gate ran (1-minute
load 7 to 9, so a core was free): best of 5 was 0.0976 to 0.1046 s over 16 calibrations, best of 10 or 20 down to
0.0962 s; 0.098 is the fastest typical measure. It agrees with six rounds of the earlier one-round workload, 0.0158 s
each at load 4 (0.095 s)."""

RUNS = 5
"""Times the reference workload is run; the fastest is the measure (a run slowed by a moment's load is not kept)."""

FACTOR_LIMIT = 4.0
"""The largest calibration factor a run may judge time at. Its source: the ratio of the Linux CI runner to the macOS
machine the bounds were set on, measured on 24 Dec 2026 at about 2.8 (`tests/test_bounded_everywhere.py`'s slowest
case, 2.5 to 2.8 times the macOS time), plus margin for an ordinary load. A factor past it means the machine is too
loaded for any time to say whether the code is slow."""

FACTOR_AT_LEAST = "BYOO_TEST_FACTOR_AT_LEAST"
"""Test-only: an environment variable that raises the factor to at least its value (to show that a mutant still fails
at a looser bound, as the TQ1 class-6 guard does at 3). It can only raise the measured factor, never stand for it, and
`FACTOR_LIMIT` holds over it."""

CHILD_CEILING = 1 << 30
"""Bytes of its own peak at which a watcher stops a child (a gigabyte): the one ceiling every watcher uses."""

WORKLOAD_RECORDS = 10000
"""Records the reference workload builds, writes as JSON, sorts and searches, `WORKLOAD_ROUNDS` times: the kinds of
work the tests time (building mappings, `json.dumps`, sorting texts, a regular expression over a text)."""
WORKLOAD_ROUNDS = 6
"""Rounds of the reference workload: about 16 ms each, so that a measure is about a tenth of a second (long enough
that a moment's scheduling does not decide it) while it holds the memory of one round only."""

_RECORD = re.compile(r'"r\d+"')

CLOCK: Callable[[], float] = time.perf_counter
"""The clock the calibration reads (a test of this module stands in for it, to make a workload take a known time)."""


class MachineTooLoaded(AssertionError):
    """The calibration factor of this run is over `FACTOR_LIMIT` on two measures: no time it measures can judge the
    code."""


class Bound(float):
    """A bound in seconds that shows the calibration factor it was judged at (`repr`), so that a failed comparison
    against it says whether the machine or the code was slow; a number added to it is a `Bound` at the same factor."""

    factor: float

    def __new__(cls, value: float, factor: float) -> Self:
        bound = super().__new__(cls, value)
        bound.factor = factor
        return bound

    def __repr__(self) -> str:
        return f"{float(self)!r} (a budget at calibration factor {self.factor:.2f})"

    def __add__(self, other: float) -> Bound:
        return Bound(float(self) + other, self.factor)

    __radd__ = __add__


def reference_workload() -> None:
    """The fixed work the calibration times (pure Python and the standard library, no byoo)."""
    for _ in range(WORKLOAD_ROUNDS):
        records = {
            f"r{i}": {"type": "book", "title": f"T{i} (x)", "tags": ["a", {"k": i}]}
            for i in range(WORKLOAD_RECORDS)
        }
        text = json.dumps(records, sort_keys=True)
        sorted(text.split(","))
        _RECORD.findall(text)


def measure(
    workload: Callable[[], None], runs: int = RUNS, clock: Callable[[], float] | None = None
) -> float:
    """Seconds `workload` takes by `clock` (by default `CLOCK`), the fastest of `runs`."""
    clock = CLOCK if clock is None else clock
    best = float("inf")
    for _ in range(runs):
        start = clock()
        workload()
        best = min(best, clock() - start)
    return best


def factor_of(measured: float, reference: float = REFERENCE_SECONDS) -> float:
    """The calibration factor of a measure: its time over the reference time, and never below 1."""
    return max(1.0, measured / reference)


def judged(factor: float) -> float:
    """`factor`, or `MachineTooLoaded` when it is over `FACTOR_LIMIT`."""
    if factor > FACTOR_LIMIT:
        raise MachineTooLoaded(
            f"machine too loaded to judge: calibration factor {factor:.2f} over FACTOR_LIMIT {FACTOR_LIMIT:g}"
        )
    return factor


_measured: list[float] = []
"""The factor this session measured, at the first budget asked for (empty until then)."""


def session_factor() -> float:
    """The calibration factor of this run: measured at the first call, and measured once more when the first is over
    `FACTOR_LIMIT` (the second is kept); raised to `FACTOR_AT_LEAST` when that is set, and judged against
    `FACTOR_LIMIT` at every call."""
    if not _measured:
        factor = factor_of(measure(reference_workload))
        if factor > FACTOR_LIMIT:
            factor = factor_of(measure(reference_workload))
        _measured.append(factor)
    at_least = float(os.environ.get(FACTOR_AT_LEAST) or 1.0)
    return judged(max(_measured[0], at_least))


def seconds(base: float) -> Bound:
    """The bound of `base` seconds on this machine: `base` times the calibration factor of this run (at least `base`),
    showing that factor; `MachineTooLoaded` when the factor is over `FACTOR_LIMIT`."""
    factor = session_factor()
    return Bound(base * factor, factor)


def held_under(base_bytes: int) -> int:
    """The bytes a memory pass condition lets a process hold: `base_bytes`, as measured (memory is not scaled), which
    must be above 0 and below `CHILD_CEILING`."""
    if not 0 < base_bytes < CHILD_CEILING:
        raise ValueError(
            f"a memory budget of {base_bytes} bytes is not below the ceiling {CHILD_CEILING}"
        )
    return base_bytes
