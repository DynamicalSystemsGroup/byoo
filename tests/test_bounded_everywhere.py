"""The repo-wide net for shown texts: every producer of a returned or logged text in the base is registered
(`byoo.shown_registry`), is driven with hostile values, and keeps to the documented bounds, so that a new producer
nobody registered, or a regression in any registered one, fails here.

What it holds (the slices' own tests say what each site shows; this one is the net under all of them):

- **The registry is complete and exact.** Every function of `src/byoo` that calls `Refusal`, `Finding`, `Rejection`,
  `Reason` or `reason`, or raises an exception whose message is not a literal, is registered; no registered
  producer is missing from the source; every producer names a driver that exists, and every driver is named.
- **A driver reaches its producers.** Each driver is run under a profile with three hostile values and must enter
  every producer registered for it (a driver that stops running, or stops reaching a site, fails).
- **The property.** Each driver is run with each hostile value of its kind (`tests/shown/shown_hostile.py`: texts of
  10^6 characters of every awkward kind, ints of 10^5 digits, floats that are not numbers, bytes, nesting 10^5 deep,
  containers of 10^6, cycles, dataclasses and namedtuples whose methods raise, str and int subclasses, colliding
  long keys, objects whose repr sleeps or allocates). Nothing raises out of the driver; no method of a hostile
  object ran; every text is at most `TEXT_BOUND` characters on printable lines; a refusal is within 64 KiB as JSON writes it (UTF-8, no ASCII escapes) and every other text
  within the bound of its kind (`BOUND_BYTES`); a driver run takes under `TIME_BOUND` seconds on the machine the bounds were set on (`time_limit`); and what is built is
  built again as it is: a dataclass rebuilt from its own fields is equal to it. The surface drivers' values that
  `tests/surface/test_surface_bounded.py` runs by default are left out here (`SURFACE_COVERED`): that file runs
  the same driver with the same value under checks that imply these; the drivers' other values stay.
- **Real texts are unchanged.** The worked cases' findings of the second entry and the first pairing's refusals
  are pinned by count and digest.

The cases that take over about 20 seconds (a container of 10^6 entries is read whole by a step) run only with
`BYOO_FULL=1` (`scripts/check.sh --full`), each in a child process that is stopped on a time limit and on a gigabyte (`budgets.CHILD_CEILING`).
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import subprocess
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any

import pytest
import shown_producers  # noqa: F401 (registers the base's producers)
import shown_sites  # noqa: F401 (registers the base's drivers)
import surface_producers  # noqa: F401 (registers the surface's drivers: the cases are then the same in any run)
import test_surface_bounded as surface_bounded
from shown_drivers import DRIVERS, Driver, called_codes, code_family, code_of, discover
from shown_hostile import TRIPWIRE, canon
from shown_oracle import json_utf8, text_size
from shown_sites import caught
from support import budgets

import byoo
from byoo.process import Refusal
from byoo.shown import TEXT_BOUND
from byoo.shown_registry import BOUND_BYTES, REGISTRY

FULL = os.environ.get("BYOO_FULL") == "1"
SOURCE = Path(byoo.__file__).resolve().parent

TIME_BOUND = 45.0
"""Seconds one run of a driver may take for one hostile value (a driver calls its entry points dozens of times).
Measured: the slowest case that runs by default is layer-call-data with a value at the call limit, about 12 s on
macOS (the dict; the list about 11 s) after WP8-CI1-N (it was about 20 s before), about 31 to 35 s expected on the
Linux runner (measured there at 2.5 to 2.8 times the macOS time). The first derivation (5 times a slowest case of
8.2 s, tiers-sites with a million control characters) no longer holds: 45 is now about 1.3 times the expected
Linux time of the slowest case. It is the base: a run is held to `time_limit`, this scaled by the calibration of
the same run (`tests/support/budgets.py`, TQ1 class 6), never to a raised number."""
HEAVY_TIME_BOUND = 400.0
"""The same for a case that runs only with `BYOO_FULL=1`: measured at most 80 s (assembly-sites), 5 times is 400."""


def time_limit(heavy: bool) -> float:
    """The seconds a driver run may take on this machine: `HEAVY_TIME_BOUND` (a case run only with `BYOO_FULL=1`) or
    `TIME_BOUND`, times the calibration factor of the run (`budgets.seconds`)."""
    return budgets.seconds(HEAVY_TIME_BOUND if heavy else TIME_BOUND)


SLOW_DRIVERS = frozenset(
    {
        "assembly-sites",
        "process-sites",
        "coupling-sites",
        "domain-registry",
        "records-sites",
        "step-sites",
    }
)
SLOW_NAMES = frozenset(
    {
        "a million control characters",
        "a million NULs",
        "a million lone surrogates",
        "a million right-to-left characters",
        "odd mixed",
    }
)
"""A million characters that the text formatter escapes one at a time (0.28 s an echo), echoed at about 150 sites by
a driver of the sites: measured 15 to 80 s a case (assembly 80, process 63, domain 26, coupling 20, records 15, step 13)."""
HEAVY = frozenset(
    {
        "a million-entry list",
        "a million-entry dict",
        "a million-entry set",
        "a million-entry tuple",
        "a million empty lists",
        "a thousand lists of a thousand",
    }
)
"""The hostile values a step reads whole (about a second a call): their cases run only with `BYOO_FULL=1`, in a child."""
REACH = ("a million characters", "4001 characters", "a str subclass")
REACH_ALSO = {"engine-kinds": [lambda: ["T", 3, None]]}
"""Values a driver is also run with for its reach: a text never gets the record types written past the check that
refuses a text, so this driver is also handed a small list."""
TEXT_CLASSES = frozenset({"Finding", "Rejection", "Reason"})
"""The classes (of any package) whose instances are shown texts; any other value a driver returns is data."""
TEXT_FIELDS = frozenset({"message", "place", "found", "where", "required", "reason", "cause"})
BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")


def slow(name: str, label: str) -> bool:
    """Whether a case takes over about 20 s: it runs only with `BYOO_FULL=1`, in a child process."""
    return label in HEAVY or (name in SLOW_DRIVERS and label in SLOW_NAMES)


SURFACE_COVERED = frozenset(
    (name, label)
    for name in surface_bounded.NAMES_OF_DRIVERS
    for label in surface_bounded.QUICK
    if label in DRIVERS[name].hostile() and (name, label) not in surface_bounded.SLOW
)
"""The cases `tests/surface/test_surface_bounded.py` runs by default (its `QUICK` values less its `SLOW` ones): it
checks no error, no method of the value run, the total length, no raw character, the bytes and a tighter time,
which imply this file's checks for what these drivers return. Left out here in both runs."""


CASES = [
    pytest.param(
        name,
        label,
        id=f"{name}-{label}",
        marks=[
            pytest.mark.skipif(
                slow(name, label) and not FULL,
                reason="a case over about 20 s (a container of 10^6 entries a step reads whole; a million "
                "characters escaped at 150 sites): runs with BYOO_FULL=1 (scripts/check.sh --full)",
            )
        ],
    )
    for name, d in sorted(DRIVERS.items())
    for label in d.hostile()
    if (name, label) not in SURFACE_COVERED
]


# ---- the registry ------------------------------------------------------------------------------------------


def test_every_producer_of_the_source_is_registered():
    found = discover(SOURCE, "byoo")
    missing = REGISTRY.unregistered(found)
    assert not missing, (
        f"{len(missing)} function(s) build a shown text and are not registered "
        f"(add them to tests/shown/shown_producers.py with a driver): {missing}"
    )


def test_no_registered_producer_is_missing_from_the_source():
    found = discover(SOURCE, "byoo")
    stale = [p.key for p in REGISTRY.producers("byoo") if p.key not in found]
    assert not stale, f"registered, and no longer building a shown text: {stale}"


def test_every_producer_names_a_driver_that_exists_and_every_driver_is_named():
    named = {p.driver for p in REGISTRY.producers()}
    assert named <= set(DRIVERS), sorted(named - set(DRIVERS))
    assert set(DRIVERS) <= named, sorted(set(DRIVERS) - named)


def test_the_base_registers_every_kind_of_text_it_builds():
    kinds = {p.kind for p in REGISTRY.producers("byoo")}
    assert {"refusal", "finding", "reason", "exception"} <= kinds
    assert len(REGISTRY.producers("byoo")) > 100


@pytest.mark.parametrize("name", sorted(DRIVERS))
def test_a_driver_enters_every_producer_registered_for_it(name):
    driver = DRIVERS[name]
    mine = [p for p in REGISTRY.producers() if p.driver == name]
    codes = {code_of(p.module, p.name): p for p in mine}
    assert None not in codes, [p.key for p in mine if code_of(p.module, p.name) is None]
    family = {
        c: code_family(c) for c in codes
    }  # a producer is entered when its code or a nested one is
    watch = set().union(*family.values())
    entered: set[Any] = set()
    hostile = driver.hostile()
    values = [hostile[label]() for label in REACH if label in hostile]
    values += [make() for make in REACH_ALSO.get(name, ())]
    for value in values:
        _, seen = called_codes(lambda v=value: driver.run(v), watch)
        entered |= seen
    missed = sorted(p.key for c, p in codes.items() if not family[c] & entered)
    assert not missed, f"driver {name!r} no longer reaches: {missed}"


# ---- the property -------------------------------------------------------------------------------------------


def printable_line(text: str) -> bool:
    return not any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") or c in BIDI for c in text)


def lines_ok(text: str, problems: list[str], what: str) -> None:
    for line in text.split("\n"):
        if len(line) > TEXT_BOUND:
            problems.append(f"{what}: a line of {len(line)} characters")
        if not printable_line(line):
            problems.append(f"{what}: a raw control character in {line[:60]!r}")


def outcomes(obj: Any, depth: int = 0) -> list[Any]:
    """The things a driver returned that are texts or hold texts, flattened."""
    if depth > 4:
        return []
    if isinstance(obj, (list, tuple)) and not hasattr(obj, "_fields"):
        return [x for item in obj for x in outcomes(item, depth + 1)]
    return [obj]


def check_object(obj: Any, name: Any, problems: list[str]) -> None:
    """The bounds of one thing a driver returned."""
    what = type(obj).__name__
    if obj is None or isinstance(obj, (int, float, bool, bytes)):
        return
    if isinstance(obj, str):
        lines_ok(obj, problems, "text")
        if text_size(obj) > BOUND_BYTES["reply"]:
            problems.append("text: over the bound of a reply")
        return
    if isinstance(obj, Refusal):
        size = json_utf8(obj)
        if size > BOUND_BYTES["refusal"]:
            problems.append(f"refusal: {size} bytes as JSON")
        for part in (obj.found, obj.where, obj.required, obj.cause):
            if part is not None:
                lines_ok(part, problems, "refusal")
        if canon(dataclasses.replace(obj)) != canon(obj):
            problems.append("refusal: rebuilding it changed it")
        return
    if isinstance(obj, BaseException):
        message = obj.args[0] if isinstance(obj, KeyError) and obj.args else str(obj)
        message = message if isinstance(message, str) else str(message)
        if len(message) > TEXT_BOUND:
            problems.append(f"{what}: a message of {len(message)} characters")
        lines_ok(message, problems, what)
        if text_size(message) > BOUND_BYTES["exception"]:
            problems.append(f"{what}: a message of {text_size(message)} bytes")
        refusal = getattr(obj, "refusal", None)
        if isinstance(refusal, Refusal):
            check_object(refusal, name, problems)
        return
    if type(obj).__name__ in TEXT_CLASSES and dataclasses.is_dataclass(obj):
        size = 0
        for f in dataclasses.fields(obj):
            if f.name not in TEXT_FIELDS:
                continue  # a name or an id the finding carries is data; its texts are what is shown
            held = object.__getattribute__(obj, f.name)
            for item in outcomes(held):
                if isinstance(item, str):
                    lines_ok(item, problems, f"{what}.{f.name}")
                    size += text_size(item)
        if size > BOUND_BYTES["finding"]:
            problems.append(f"{what}: {size} bytes of text")
        if all(f.init for f in dataclasses.fields(obj)):
            try:
                again = dataclasses.replace(obj)
            except Exception as error:  # noqa: BLE001
                problems.append(f"{what}: rebuilding it raised {error!r}"[:200])
            else:
                if canon(again) != canon(obj):
                    problems.append(f"{what}: rebuilding it changed it")
        return
    if isinstance(obj, dict):
        for item in (*obj.keys(), *obj.values()):
            for sub in outcomes(item):
                check_object(sub, name, problems)


def called_by_the_base(name: str) -> bool:
    """Whether the base is on the stack of the hostile method that just ticked: a method that a test's own builder
    calls on its own value is the test's, and only a method the base ran is a finding."""
    frame = sys._getframe(2)
    while frame is not None:
        if frame.f_code.co_filename.startswith(str(SOURCE)):
            return True
        frame = frame.f_back
    return False


def run_case(driver_name: str, label: str) -> dict[str, Any]:
    """Drive one hostile value through one driver; what is wrong with it, and how long it took."""
    driver = DRIVERS[driver_name]
    value = driver.hostile()[label]()
    TRIPWIRE.reset()
    tick = TRIPWIRE.tick
    TRIPWIRE.tick = lambda name: tick(name) if called_by_the_base(name) else None  # type: ignore[method-assign]
    problems: list[str] = []
    start = time.perf_counter()
    try:
        returned = driver.run(value)
    except BaseException as error:  # noqa: BLE001 (a driver that raises is a producer that raised)
        return {
            "problems": [f"raised out of the driver: {type(error).__name__}: {error}"[:300]],
            "seconds": time.perf_counter() - start,
        }
    finally:
        del TRIPWIRE.tick  # the class's own method again
    seconds = time.perf_counter() - start
    if TRIPWIRE.count:
        problems.append(f"a method of a hostile object ran: {TRIPWIRE.names[:5]}")
    items = outcomes(returned)
    for item in items:
        check_object(item, value, problems)
    return {"problems": problems[:12], "seconds": seconds}


def verdict(result: dict[str, Any], limit: float) -> None:
    assert not result["problems"], result["problems"]
    assert result["seconds"] < limit, f"{result['seconds']:.1f} s"


@pytest.mark.parametrize(("name", "label"), CASES)
def test_a_hostile_value_through_a_driver_is_bounded_and_runs_no_method_of_it(name, label):
    if slow(name, label):
        limit = time_limit(heavy=True)
        child = subprocess.run(
            [sys.executable, "-c", CHILD, name, label],
            capture_output=True,
            text=True,
            timeout=int(limit),
            check=False,
        )
        assert child.returncode == 0, child.stderr[-400:]
        verdict(json.loads(child.stdout.splitlines()[-1]), limit)
    else:
        verdict(run_case(name, label), time_limit(heavy=False))


CHILD = f"""
import json, os, sys, threading, time
sys.path.insert(0, {str(Path(__file__).resolve().parent)!r})
sys.path.insert(0, {str(Path(__file__).resolve().parent / "support")!r})
sys.path.insert(0, {str(Path(__file__).resolve().parent / "shown")!r})
sys.path.append({str(Path(__file__).resolve().parent / "surface")!r})
from budgets import CHILD_CEILING
from own_peak import own_peak_bytes
def watch():
    while True:
        if own_peak_bytes() > CHILD_CEILING:
            os._exit(137)
        time.sleep(0.2)
threading.Thread(target=watch, daemon=True).start()
import test_bounded_everywhere as m
print(json.dumps(m.run_case(sys.argv[1], sys.argv[2])))
"""


# ---- real texts are unchanged -------------------------------------------------------------------------------

GOLDEN = Path(__file__).resolve().parent / "process" / "golden"


# measured on the tree before the texts were unified (dev at 2d60603c), and on this one: the same
REAL_ANT = {
    "hotel-keys": (3, "ba08402422ab5e851a0529be21882342edea180ae52b6937baa069da846f4af6"),
    "koi": (2, "76a4eb40a46f9e6ce948bfffb82818ffd7ee095e9e0e931446008a01825ddcd2"),
}
REAL_SCAT = {
    "scat_admissibility_refusals.json": (
        297243,
        "d5604e211278b94da9a4183b9ab9c884c85070bfd3c39d2fcf1fee10de15adfb",
    ),
    "scat_status_refusals.json": (
        64384,
        "6c85f8c9a366c7e743558d18559b14e3f50430b6ff17aa381fc70f83bfef90e5",
    ),
}


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=repr).encode()).hexdigest()


@pytest.mark.parametrize("case", sorted(REAL_ANT))
def test_the_findings_of_a_worked_case_are_the_same_texts_as_before(case):
    from ant_entry import cases

    port = cases.case_port(case)
    found = cases.step_findings(cases.graph_of(port.records))
    texts = sorted((f.kind, f.id, f.record, f.tier, f.sense, f.message, f.place) for f in found)
    assert (len(texts), digest(texts)) == REAL_ANT[case]


@pytest.mark.parametrize("golden", sorted(REAL_SCAT))
def test_the_refusals_the_first_pairing_gave_are_the_same_bytes_as_before(golden):
    data = (GOLDEN / golden).read_bytes()
    assert (len(data), hashlib.sha256(data).hexdigest()) == REAL_SCAT[golden]


# ---- the checks find what they are for (a check that cannot fail is no check) ----------------------------------


def problems_of(thing: Any) -> list[str]:
    found: list[str] = []
    check_object(thing, "x", found)
    return found


def test_the_checks_find_a_raw_control_character_a_bidi_mark_a_long_line_and_a_long_message():
    assert problems_of("a fine text\nof two lines") == []
    assert problems_of(ValueError("a fine message")) == []
    for bad in ("a\x00b", "a\x07b", "a\u202eb", "a\ud800b", "a\u2028b", "x" * (TEXT_BOUND + 1)):
        assert problems_of(bad), bad
        assert problems_of(ValueError(bad)), bad
    assert problems_of("x" * TEXT_BOUND) == []
    assert problems_of(KeyError("x" * (TEXT_BOUND + 1)))
    assert problems_of("\U0001f600" * TEXT_BOUND) == []
    assert problems_of(ValueError("\U0001f600" * TEXT_BOUND)) == []


def test_a_case_over_the_time_bound_or_with_a_problem_fails_and_the_bounds_are_the_measured_ones():
    verdict({"problems": [], "seconds": TIME_BOUND - 0.1}, TIME_BOUND)
    for result in (
        {"problems": [], "seconds": TIME_BOUND + 0.1},
        {"problems": ["x"], "seconds": 0.0},
    ):
        with pytest.raises(AssertionError):
            verdict(result, TIME_BOUND)
    assert 8.2 * 5 <= TIME_BOUND <= 60 and 80 * 5 <= HEAVY_TIME_BOUND <= 400
    # the limit a run is held to is the base scaled by the run's own calibration, not a raised number
    assert time_limit(heavy=False) == budgets.seconds(TIME_BOUND)
    assert time_limit(heavy=True) == budgets.seconds(HEAVY_TIME_BOUND)
    assert TIME_BOUND <= time_limit(heavy=False) <= TIME_BOUND * budgets.FACTOR_LIMIT


def test_a_method_of_a_hostile_object_that_the_base_runs_is_found_and_one_the_test_runs_is_not(
    monkeypatch,
):
    # `Registry.lookup` hashes its key in the base: a hostile hash is then run by the base
    monkeypatch.setitem(
        DRIVERS,
        "base-runs",
        Driver("base-runs", lambda v: [caught(REGISTRY.lookup, v, "x")], "data"),
    )
    monkeypatch.setitem(
        DRIVERS, "test-runs", Driver("test-runs", lambda v: [caught(hash, v)], "data")
    )
    ran = run_case("base-runs", "an int subclass")["problems"]
    assert ran and "a method of a hostile object ran" in ran[0] and "HostileInt.__hash__" in ran[0]
    assert run_case("test-runs", "an int subclass")["problems"] == []


def test_a_driver_that_raises_is_a_failing_case(monkeypatch):
    def run(value):
        raise RuntimeError("out")

    monkeypatch.setitem(DRIVERS, "raises", Driver("raises", run, "data"))
    result = run_case("raises", "empty")
    assert result["problems"] and "raised out of the driver" in result["problems"][0]


def test_the_slow_cases_are_the_measured_ones_and_each_names_a_value_its_driver_has():
    assert slow("assembly-sites", "a million NULs") and slow("step-data", "a million-entry list")
    assert not slow("tiers-sites", "a million NULs") and not slow(
        "assembly-sites", "4001 characters"
    )
    assert all(any(label in d.hostile() for d in DRIVERS.values()) for label in HEAVY)
    for name in SLOW_DRIVERS:
        assert name in DRIVERS and SLOW_NAMES <= set(DRIVERS[name].hostile()), name


def test_a_case_run_in_a_child_reports_the_way_the_parent_reads_it():
    child = subprocess.run(
        [sys.executable, "-c", CHILD, "tiers-sites", "empty"],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert child.returncode == 0, child.stderr[-400:]
    result = json.loads(child.stdout.splitlines()[-1])
    assert result["problems"] == [] and 0 <= result["seconds"] < time_limit(heavy=False)
    assert run_case("tiers-sites", "empty")["problems"] == []


def test_every_driver_is_given_the_hostile_values_that_matter_and_a_case_is_skipped_only_when_slow():
    from shown_hostile import HOSTILE, NAMES

    must = {"a million characters", "a million control characters", "odd mixed", "4001 characters"}
    must |= {"1001 characters", "a str subclass", "a long str subclass"}
    assert must <= set(NAMES) and len(HOSTILE) >= 60 and set(NAMES) <= set(HOSTILE)
    for name, driver in DRIVERS.items():
        given = set(driver.hostile())
        assert given >= (set(NAMES) if driver.values == "names" else set(HOSTILE)) - driver.unfit, (
            name
        )
        assert driver.unfit <= {"empty"}, f"{name}: a value is left out of a driver"
    assert len(CASES) >= 240
    assert SURFACE_COVERED and SURFACE_COVERED <= set(surface_bounded.CASES), (
        "a case left out here that the surface's own file does not run"
    )
    for case in CASES:
        name, label = case.values
        assert [bool(m.args[0]) for m in case.marks] == [slow(name, label) and not FULL], case.id
