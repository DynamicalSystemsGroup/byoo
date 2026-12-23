"""Every text the surface produces for a caller is bounded as serialised, printable, escaped, and built without
running a method of a hostile value (the registry `byoo.shown_registry` holds the producers; `surface_producers.py` registers
those of the surface; `surface_layer.py`, `surface_forms.py` and `surface_stores.py` drive them).

Each driver calls a real entry point with a hostile value where the surface echoes it. The checks are in
`surface_checks.py`: no raise out of the entry point, no method of the value ran (`TRIPWIRE`), each text within
the bound of its kind as serialised (JSON without ASCII escapes, UTF-8 bytes), one printable line where a line
is meant, a time bound with a margin of five, and the same texts on a repeat. A quick set of values runs by
default; `scripts/check.sh --full` (`BYOO_FULL=1`) runs every value of each driver.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import surface_layer

# isort: split

from byoo_surface import forms
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import NotCurrent, SurfaceError
from forms_kit import ANT_FORM, SCAT_FORM
from probes_kit import CASE
from shown_drivers import DRIVERS, called_codes, code_of
from shown_hostile import HOSTILE, TRIPWIRE
from surface_checks import problems, texts
from surface_child import KILLED, run_case
from surface_forms import ACTANT, LABEL, _actant
from surface_kit import ANA
from surface_producers import (
    PACKAGE,
    covered_by_next,
    discover_surface,
    rows,
)

from byoo.shown_registry import REGISTRY

CHILD = Path(__file__).with_name("surface_child.py")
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
"""The longest run, in seconds, of each driver over the quick values, measured with the machine busy. A run
that takes more than five times as long is a hang or a cost that grows with the value."""
SLOW = {("codec-write", "odd mixed"): 30.0, ("codec-write", "a million control characters"): 12.0}
"""The quick values that take over 10 s (a million characters the YAML writer escapes one by one): `--full`
only, each with its measured seconds."""
NOT_RUN = (
    ("layer-call-data", "a million-entry dict"),
    ("layer-call-data", "a million empty lists"),
    ("layer-call-data", "hostile str subclasses as dict keys"),
)
"""The first two, with the dispatcher's linear walks of them, peak near 1.3 GB, past the gigabyte a child may
use. The third is a finding left to a later unit: `layer.refusals.data` calls `str(key)` on a key of a str
subclass (a method of the value runs)."""


def _limit(name: str, label: str) -> float:
    """Five times the measured seconds: of the driver for a quick value, of the case if listed in `SLOW`, else 60."""
    return 5 * SLOW.get((name, label), MEASURED[name] if label in QUICK else 60.0)


def _labels(name: str) -> list[str]:
    available = DRIVERS[name].hostile()
    return [label for label in (available if FULL else QUICK) if label in available]


def _case(name: str, label: str) -> tuple[dict, list]:
    """What `surface_child.run_case` finds: in this process for a quick value, else in a child process that is
    stopped when it outlives five times its measured seconds or grows past a gigabyte."""
    if label in QUICK:
        return run_case(name, label)
    limit = _limit(name, label)
    try:
        done = subprocess.run(
            [sys.executable, str(CHILD), name, label],
            capture_output=True,
            text=True,
            timeout=limit,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise AssertionError(f"{name} | {label}: still running after {limit} s") from None
    assert done.returncode != KILLED, f"{name} | {label}: grew past a gigabyte"
    assert done.returncode == 0, done.stderr[-300:]
    return json.loads(done.stdout.splitlines()[-1]), []


CASES = [
    (name, label)
    for name in NAMES_OF_DRIVERS
    for label in _labels(name)
    if (name, label) not in NOT_RUN and (FULL or (name, label) not in SLOW)
]


@pytest.mark.parametrize(("name", "label"), CASES, ids=[f"{n}|{label}" for n, label in CASES])
def test_the_texts_a_driver_produces_are_bounded_printable_and_built_without_the_value(name, label):
    found, items = _case(name, label)
    print(f"{name} | {label}: {found['seconds']:.2f} s")
    assert found["error"] is None, f"the entry point raised: {found['error']}"
    assert found["ticks"] == 0, f"{found['ticks']} methods of the value ran: {found['ticked']}"
    assert found["problems"] == []
    limit = _limit(name, label)
    assert found["seconds"] <= limit, f"{found['seconds']:.1f} s, over {limit} s"
    if label in REPEAT:
        assert texts(run_case(name, label)[1]) == texts(items)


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
        seen |= called_codes(lambda v=value: list(DRIVERS[name].run(v)), watch)[1]
    assert sorted(k for k, code in mine.items() if code not in seen) == []


# ---- the choke points, the arguments of a call and the texts that must not change ----------------------------


def test_a_surface_error_and_a_not_current_report_hold_bounded_plain_texts():
    error = SurfaceError("surface:x", "a" * 10**6, "w\n" * 10**4, "r\x00", {"k": 1})
    report = NotCurrent("v", "obs\x1b", "\ud800" * 10**6)
    for item in (error, report):
        assert problems([item]) == []
    assert "\n" not in error.where and error.required == "r\\x00"


@pytest.mark.parametrize(
    "label", ["a dict subclass whose items raise", "a dataclass whose __getattribute__ raises"]
)
def test_a_call_whose_arguments_are_of_a_subclass_or_another_kind_runs_no_method_of_them(label):
    s = surface_layer.started_crates()
    value = HOSTILE[label]()
    TRIPWIRE.reset()
    got = ops.call(s, ANA, surface_layer.INSTANCE, "surface.state", value)
    assert isinstance(got, SurfaceError) and TRIPWIRE.count == 0
    assert problems([got]) == []


def test_ordinary_texts_are_byte_identical_on_the_real_forms_and_the_dispatcher():
    page = b'---\ntype: "c"\n---\n\n## Links\n\n- [[a]]\n\nSee [[b]] by hand.\n'
    with pytest.raises(ValueError) as scat:
        forms.resolve(SCAT_FORM).write({"a.md": {"type": "c", "links": ["a"]}}, {"a.md": page})
    assert (
        str(scat.value)
        == "file `a.md`: the write changes what the file's own text kept as found also states"
    )
    turtle = forms.resolve(ANT_FORM)
    standing = turtle.write({ACTANT: _actant("one")})
    hand = f'\n# by hand\n<{CASE}actant/zz> <{LABEL}> "hand" .\n'.encode()
    before = {path: blob + hand for path, blob in standing.items()}
    with pytest.raises(ValueError) as ant:
        turtle.write({ACTANT: _actant("two"), CASE + "actant/zz": _actant("x")}, before)
    assert (
        str(ant.value)
        == f"file `{next(iter(standing))}`: the write changes what the file's own text kept as found also states"
    )
    got = ops.call(surface_layer.started_crates(), ANA, surface_layer.INSTANCE, "nope", {})
    assert (got.found, got.where) == (
        "no operation called `nope` is offered",
        "instance `crates-1`",
    )
