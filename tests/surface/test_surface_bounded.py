"""Every text the surface produces for a caller is bounded as serialised, printable, escaped, and built without
running a method of a hostile value (the registry of A6c-3 holds the producers; `surface_producers.py` registers
those of the surface; `surface_layer.py`, `surface_forms.py` and `surface_stores.py` drive them).

Each driver calls a real entry point with a hostile value where the surface echoes it. The checks are in
`surface_checks.py`: no raise out of the entry point, no method of the value ran (`TRIPWIRE`), each text within
the bound of its kind as serialised (JSON without ASCII escapes, UTF-8 bytes), one printable line where a line
is meant, a time bound with a margin of five, and the same texts on a repeat. A quick set of values runs by
default; `scripts/check.sh --full` (`BYOO_FULL=1`) runs every value of each driver.
"""

from __future__ import annotations

import os
import time

import pytest
import surface_layer  # noqa: F401 (puts tests/shown on the path)

# isort: split

from shown_drivers import DRIVERS, code_of
from shown_hostile import TRIPWIRE
from surface_checks import problems, reached, texts
from surface_producers import (
    PACKAGE,
    covered_by_next,
    discover_surface,
    rows,
)

from byoo.shown_registry import REGISTRY

FULL = os.environ.get("BYOO_FULL") == "1"
NAMES_OF_DRIVERS = sorted({driver for *_, driver in rows()})
QUICK = (
    "a short odd mixed text",
    "a million characters",
    "a million control characters",
    "odd mixed",
    "a str subclass",
    "empty",
    "an int of 5000 digits",
    "none",
    "1001 characters",
    "4001 characters",
    "a cyclic dict",
    "true",
    "a dict subclass whose items raise",
    "a dataclass whose __getattribute__ raises",
)
"""The values run by default: each kind of awkward text and a few awkward objects (about 5 s a driver)."""
REACH = (
    "4001 characters",
    "a short odd mixed text",
    "a str subclass",
    "empty",
    "none",
    "a cyclic dict",
    "true",
)
"""The values a driver is run with to prove it reaches its producers (some are reached by a kind of value)."""
REPEAT = ("odd mixed", "4001 characters", "empty", "none")
MEASURED = {
    "layer-call-names": 3.5,
    "layer-call-data": 1.5,
    "layer-declared": 1.0,
    "layer-named": 0.5,
    "layer-memory": 0.5,
    "codec-write": 2.0,
    "codec-read": 1.0,
    "forms-settings": 0.5,
    "git-store": 4.5,
    "export-build": 1.0,
}
"""The longest run, in seconds, of each driver over the quick values, measured with the machine busy."""
SECONDS = {name: 5 * seconds for name, seconds in MEASURED.items()}
"""Five times that: a run that takes longer is a hang or a cost that grows with the value."""
SLOW = {("codec-write", "odd mixed"), ("codec-write", "a million control characters")}
"""Runs of about 20 s (a million characters the YAML writer escapes one by one): with `--full` only."""


def _labels(name: str) -> list[str]:
    available = DRIVERS[name].hostile()
    return [label for label in (available if FULL else QUICK) if label in available]


def _run(name: str, label: str):
    """The driver's texts for one value and what it cost; the value is built before the tripwire is reset."""
    value = DRIVERS[name].hostile()[label]()
    TRIPWIRE.reset()
    started = time.perf_counter()
    try:
        items, error = list(DRIVERS[name].run(value)), None
    except Exception as raised:  # noqa: BLE001 (a raise out of an entry point is the finding)
        items, error = [], f"{type(raised).__name__}: {ascii(BaseException.__str__(raised))[:200]}"
    return items, error, time.perf_counter() - started, TRIPWIRE.count, list(TRIPWIRE.names)


CASES = [
    (name, label)
    for name in NAMES_OF_DRIVERS
    for label in _labels(name)
    if FULL or (name, label) not in SLOW
]


@pytest.mark.parametrize(("name", "label"), CASES, ids=[f"{n}|{label}" for n, label in CASES])
def test_the_texts_a_driver_produces_are_bounded_printable_and_built_without_the_value(name, label):
    items, error, seconds, ticks, ticked = _run(name, label)
    print(f"{name} | {label}: {seconds:.2f} s")
    assert error is None, f"the entry point raised: {error}"
    assert ticks == 0, f"{ticks} methods of the value ran: {ticked[:5]}"
    assert problems(items) == []
    assert seconds <= SECONDS[name], f"{seconds:.1f} s, over {SECONDS[name]} s"
    if label in REPEAT:
        again = _run(name, label)[0]
        assert texts(again) == texts(items)


# ---- the registration ---------------------------------------------------------------------------------------


def _unregistered(found):
    return set(REGISTRY.unregistered(found)) - covered_by_next()


def test_every_producer_of_the_surface_is_registered():
    assert sorted(_unregistered(discover_surface())) == []


def test_every_registered_row_names_a_driver_and_a_function_of_the_source():
    for module, name, _kind, driver in rows():
        assert driver in DRIVERS, (
            f"{module}:{name} names the driver {driver}, which is not registered"
        )
        assert code_of(module, name) is not None, f"{module}:{name} is not a function of the source"
    assert {p.driver for p in REGISTRY.producers(PACKAGE)} <= set(DRIVERS)


def test_the_producers_left_to_the_next_unit_are_producers_not_yet_registered():
    covered = covered_by_next()
    assert sorted(covered - discover_surface()) == [], "named but not a producer"
    assert sorted(k for k in covered if REGISTRY.lookup(*k)) == [], "named but already registered"


SNIPPETS = (
    "def f(x):\n    raise stop(RAISED, f'a {x}', 'w', 'r')\n",
    "def f(x):\n    return SurfaceError('k', x, 'w', 'r')\n",
    "def f(x):\n    return one_line(x)\n",
    "def f(x):\n    raise ValueError(f'a {x}')\n",
)


@pytest.mark.parametrize("snippet", SNIPPETS)
@pytest.mark.parametrize("family", ["layer", "forms", "stores", "export", "cli", "mcp"])
def test_a_new_producer_in_any_family_fails_the_registration(tmp_path, family, snippet):
    folder = tmp_path / family
    folder.mkdir()
    (folder / "newcomer.py").write_text(snippet)
    found = discover_surface(tmp_path)
    assert (f"{PACKAGE}.{family}.newcomer", "f") in found
    assert _unregistered(found) == {(f"{PACKAGE}.{family}.newcomer", "f")}


# ---- each driver reaches its producers --------------------------------------------------------------------


@pytest.mark.parametrize("name", NAMES_OF_DRIVERS)
def test_each_driver_reaches_the_producers_registered_for_it(name):
    mine = {(m, n): code_of(m, n) for m, n, _k, d in rows() if d == name}
    watch = {c for c in mine.values() if c is not None}
    seen: set = set()
    for label in (x for x in REACH if x in DRIVERS[name].hostile()):
        value = DRIVERS[name].hostile()[label]()
        seen |= reached(lambda v=value: list(DRIVERS[name].run(v)), watch)[1]
    assert sorted(k for k, code in mine.items() if code not in seen) == []
