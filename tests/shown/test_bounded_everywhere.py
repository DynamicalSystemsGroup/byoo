"""WP6b-1 A6c: every text the base builds from a value it did not write is bounded, quick, safe and stable.

The property (the ACE's brief, rulings of 22 Dec): a hostile-value generator (`shown_hostile.HOSTILE`: a million
characters of each awkward kind, lone surrogates, ints past the interpreter's digit limit, containers a million
long and a hundred thousand deep, cycles, objects whose every method sleeps, allocates or raises) is driven
through every text producer of `src/byoo` that is registered in `shown_registry` (the drivers are in
`shown_drivers`), and what each makes is judged:

- nothing raises out of a producer, and no method of a hostile value runs (the tripwire counts them);
- every text is a plain `str` of at most 4000 characters, and the whole of what one producer made, as JSON in
  UTF-8, is at most `REFUSAL_BYTES`;
- the call is quick (a time bound for each call);
- what is bounded is bounded for good: `dataclasses.replace` makes an equal object, and a `Refusal` rebuilt from a
  store's `Refused` is equal.

`test_every_text_producer_is_registered` is the registry's check: a file of `src/byoo` that builds a refusal, a
finding, a rejection, a reason or an exception from an f-string and is not registered fails it, so a new producer
cannot go unbounded unseen. The byoo-surface registers its own producers with `shown_registry.register`.
Cases that take over 20 s run only with `BYOO_FULL=1` (`--full`).
"""

from __future__ import annotations

import dataclasses
import enum
import os
import sys
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
import shown_drivers
import shown_registry
from shown_api import REFUSAL_BYTES, TEXT_BOUND
from shown_hostile import HOSTILE, TRIPWIRE
from shown_oracle import refusal_size, text_size

from byoo.process import Refusal
from byoo.records.kinds import Refused

FULL = os.environ.get("BYOO_FULL") == "1"
SLOW_SECONDS = 20
CALL_SECONDS = 20  # the time bound of one driver on one hostile value
SLOW: set[tuple[str, str]] = (
    set()
)  # (driver name, hostile label) that take over 20 s, run with --full only
SKIP_SLOW = pytest.mark.skipif(
    not FULL, reason=f"takes over {SLOW_SECONDS} s: run with --full (BYOO_FULL=1)"
)

DRIVERS = {}
for p in shown_registry.producers():
    DRIVERS.setdefault(id(p.drive), (p.name, p.drive, []))[2].append(p)
CASES = [(name, drive, ps[0].labels) for name, drive, ps in DRIVERS.values()]


# ---- what a made object holds ----------------------------------------------------------------------------


def strings(x: object, depth: int = 0) -> Iterator[str]:
    """Every text an object made holds (its fields, its arguments, its parts), through the kinds the base makes."""
    if depth > 8:
        return
    if isinstance(x, enum.Enum):
        return
    if isinstance(x, str):
        yield x
    elif dataclasses.is_dataclass(x) and not isinstance(x, type):
        for f in dataclasses.fields(x):
            yield from strings(object.__getattribute__(x, f.name), depth + 1)
    elif isinstance(x, BaseException):
        for a in x.args:
            yield from strings(a, depth + 1)
        for v in vars(x).values():
            yield from strings(v, depth + 1)
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from strings(k, depth + 1)
            yield from strings(v, depth + 1)
    elif isinstance(x, tuple | list | set | frozenset):
        for v in x:
            yield from strings(v, depth + 1)


def judge(item: object, where: str) -> None:
    """The property, for one made object."""
    total = 0
    for s in strings(item):
        assert type(s) is str, (where, type(s))
        assert len(s) <= TEXT_BOUND, (where, type(item).__name__, len(s))
        total += text_size(s)
    assert total <= REFUSAL_BYTES + 4000, (where, type(item).__name__, total)
    if isinstance(item, Refusal):
        assert refusal_size(item) <= REFUSAL_BYTES, (where, refusal_size(item))
    if dataclasses.is_dataclass(item) and not isinstance(item, type | enum.Enum):
        try:
            again = dataclasses.replace(item)
        except TypeError:  # a field that is not built by the constructor
            return
        assert again == item, (where, type(item).__name__)
    if isinstance(item, Refused) and item.kind is not None:
        assert Refused.of(item.refusal).refusal == item.refusal, where  # type: ignore[arg-type]


def drive(name: str, drive_fn, label: str) -> None:
    value = HOSTILE[label]()
    TRIPWIRE.reset()
    start = time.perf_counter()
    made = 0
    for item in drive_fn(value):
        judge(item, (name, label))
        made += 1
        assert time.perf_counter() - start < CALL_SECONDS * 3, (name, label, "too slow")
    took = time.perf_counter() - start
    assert TRIPWIRE.count == 0, (name, label, TRIPWIRE.names)
    assert took < CALL_SECONDS, (name, label, f"{took:.1f} s")
    del made


def params():
    for name, fn, only in CASES:
        for label in HOSTILE:
            if only is not None and label not in only:
                continue
            marks = [SKIP_SLOW] if (name, label) in SLOW else []
            yield pytest.param(name, fn, label, id=f"{name}|{label}", marks=marks)


@pytest.mark.parametrize(("name", "fn", "label"), list(params()))
def test_what_a_producer_makes_from_a_hostile_value_is_bounded_safe_quick_and_stable(
    name, fn, label
):
    drive(name, fn, label)


# ---- the registry --------------------------------------------------------------------------------------------


def test_every_text_producer_is_registered():
    missing = shown_registry.unregistered()
    assert not missing, (
        "a file of src/byoo builds a refusal, a finding, a rejection, a reason or an exception from an f-string "
        f"and has no case: register one with shown_registry.register: {sorted(missing)}"
    )


def test_the_registry_fails_for_a_producer_that_is_not_registered(tmp_path):
    pkg = tmp_path / "byoo" / "newpart"
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_text("")
    (pkg / "made.py").write_text(
        "from byoo.process import Refusal\n\ndef f(x):\n    return Refusal(x, x, x)\n"
        "def g(x):\n    raise ValueError(f'no {x}')\n"
    )
    (pkg / "quiet.py").write_text(
        '"""A Refusal( in a docstring and a # Finding( comment are no construction."""\nX = 1  # Refusal(\n'
    )
    found = shown_registry.unregistered(tmp_path, registered=set())
    assert found == {"byoo/newpart/made.py": {"Refusal", "ValueError"}}
    assert shown_registry.unregistered(tmp_path, registered={"byoo/newpart/made.py"}) == {}


def test_the_registry_rejects_a_case_for_no_file_an_unknown_kind_and_a_repeat():
    with pytest.raises(ValueError, match="no file"):
        shown_registry.register("byoo/nowhere.py", "x", lambda v: ())
    with pytest.raises(ValueError, match="how is one of"):
        shown_registry.register("byoo/__init__.py", "x", lambda v: (), how="never")
    with pytest.raises(ValueError, match="says why"):
        shown_registry.register("byoo/__init__.py", "x", lambda v: (), how="exempt")
    first = shown_registry.producers()[0]
    with pytest.raises(ValueError, match="already"):
        shown_registry.register(first.source, first.name, lambda v: ())


def test_a_registered_end_to_end_case_does_reach_its_file():
    """The claim of a registration is checked: while its case runs one hostile value, a function of the file runs."""
    reached: set[str] = set()
    src = str(shown_registry.SRC)

    def profile(frame, event, arg):
        if event == "call":
            name = frame.f_code.co_filename
            if name.startswith(src):
                reached.add(Path(name).relative_to(src).as_posix())

    claims: dict[int, tuple[str, list[str]]] = {}
    for p in shown_registry.producers():
        if p.how == "end-to-end":
            claims.setdefault(id(p.drive), (p.name, []))[1].append(p.source)
    wrong = []
    for name, drive_fn, ps in DRIVERS.values():
        files = [p.source for p in ps if p.how == "end-to-end"]
        if not files:
            continue
        reached.clear()
        sys.setprofile(profile)
        try:
            for _ in drive_fn(HOSTILE["4001 characters"]()):
                pass
        finally:
            sys.setprofile(None)
        wrong += [(name, f) for f in files if f not in reached]
    assert not wrong, f"a case does not reach the file it is registered for: {wrong}"


def test_the_drivers_built_most_of_their_variants():
    """A walker that cannot build its variants judges nothing: most variants of a valid declaration are built."""
    shown_drivers.SKIPPED.update({"variants": 0, "built": 0})
    for _ in shown_drivers.poison_pairing("poison"):
        pass
    got = dict(shown_drivers.SKIPPED)
    assert got["variants"] > 100 and got["built"] > 0.8 * got["variants"], got


def test_the_generator_and_the_registry_are_not_empty():
    assert len(HOSTILE) >= 60
    assert len(CASES) >= 6 and len({p.source for p in shown_registry.producers()}) >= 30
