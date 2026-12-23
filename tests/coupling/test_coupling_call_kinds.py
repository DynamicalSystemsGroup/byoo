"""The values a call of the coupling part is handed by hand: a value of the wrong kind at any place of a call gets one
bounded reason (a `ValueError` of one printable line, or the lookup miss the call already raised) and no method of the
value runs; a `TypeError`, an `AttributeError`, an unbounded text or a tick of a method of the value is a failure.

The calls and their places: `Evaluator.evaluate` (the findings, the status source and what it answers, `as_if`),
`evaluate_as_if`, `overlay`, `derive_status`, the coupling `StatusSet` and `TierSet` made by hand (`rank`, `in`,
`stricter`), `OwnConstraint` read by the evaluator, `CouplingError`, `HypotheticalRefused` and `Reason`. A value of a
str kind (a subclass of `str`, a member of a str enumeration) is read as its plain characters and is not wrong. The
hostile values are those of `HOSTILE`; the author's own hostile objects (a mapping whose `items` raises, an iterable
whose `__iter__` raises) are not here: they raise their own exception.
"""

from __future__ import annotations

import enum
from dataclasses import replace

import pytest

from byoo.coupling import (
    Coupling,
    CouplingError,
    Evaluator,
    Finding,
    HypotheticalRefused,
    OwnConstraint,
    Reason,
    StatusSet,
    TierSet,
    derive_status,
    evaluate_as_if,
    overlay,
    verify_couplings,
)
from byoo.shown import TEXT_BOUND

from .shelf import FACTS, TYPE, ladder, threshold

CALLS: list[str] = []


class Probe:
    """A value of no kind any place here holds (it is no iterable): every method of it that runs is recorded."""

    def _ran(name):
        def method(self, *a):
            CALLS.append(name)
            return {"__bool__": True, "__len__": 1, "__hash__": 1, "__eq__": False}.get(name, name)

        return method

    __repr__ = _ran("__repr__")
    __str__ = _ran("__str__")
    __format__ = _ran("__format__")
    __hash__ = _ran("__hash__")
    __eq__ = _ran("__eq__")
    __bool__ = _ran("__bool__")
    __len__ = _ran("__len__")
    __lt__ = _ran("__lt__")
    del _ran


class HostileText(str):
    """A subclass of `str` (a str kind: read as its plain characters) whose own methods raise."""

    def _ran(name):
        def method(self, *a):
            CALLS.append(name)
            raise RuntimeError(f"the {name} of a name ran")

        return method

    __eq__ = _ran("__eq__")
    __ne__ = _ran("__ne__")
    __repr__ = _ran("__repr__")
    __str__ = _ran("__str__")
    __format__ = _ran("__format__")
    __hash__ = str.__hash__
    del _ran


class Colour(enum.Enum):
    RED = "red"


class Tint(str, enum.Enum):
    RED = "red"


HOSTILE = {
    "none": lambda: None,
    "int": lambda: 5,
    "float": lambda: 1.5,
    "bytes": lambda: b"x",
    "empty list": list,
    "list of int": lambda: [5],
    "tuple of int": lambda: (5,),
    "list of probe": lambda: [Probe()],
    "empty dict": dict,
    "dict of int": lambda: {"a": 5},
    "dict int key": lambda: {5: "a"},
    "empty set": lambda: set(),
    "set of int": lambda: {5},
    "a type": lambda: int,
    "object": lambda: object(),
    "probe": lambda: Probe(),
    "hostile str": lambda: HostileText("x"),
    "surrogate": lambda: "\ud800",
    "big str": lambda: "x" * 10**6,
    "big list": lambda: list(range(10**5)),
    "enum": lambda: Colour.RED,
    "str enum": lambda: Tint.RED,
    "str": lambda: "zz",
}

ROWS: dict[str, tuple] = {}
SKIP: dict[str, object] = {}

UNHASHABLE = (
    "empty list",
    "list of int",
    "list of probe",
    "empty dict",
    "dict of int",
    "dict int key",
    "empty set",
    "set of int",
    "big list",
    "probe",
)  # a value that cannot be a key of a dict, or ticks when it is made one: not the call's to judge


def add(name, params, call, doc=(), returns_reasons=False, skip=()):
    ROWS[name] = (params, call, doc)
    SKIP[name] = skip


def ps(**kw):
    return kw


def line_problem(text):
    for line in text.split("\n"):
        if len(line) > TEXT_BOUND + 4 or not line.isprintable():
            return f"a line of {len(line)} characters, printable {line.isprintable()}"
    return None


def problem(row, param, label):
    """None when the call with `label`'s value at `param` is as the unit says, else what is wrong with it."""
    params, call, doc = ROWS[row]
    kw = {k: f() for k, f in params.items()}
    kw[param] = HOSTILE[label]()
    CALLS.clear()
    try:
        call(**kw)
        exc = None
    except Exception as e:  # noqa: BLE001
        exc = e
    if CALLS:
        return f"methods of the value ran: {CALLS[:4]}"
    if exc is None:
        return None
    if not any(c.__name__ in doc for c in type(exc).__mro__):
        return f"raised {type(exc).__name__}: {str(exc)[:120]!r}"
    first = exc.args[0] if isinstance(exc, KeyError) and exc.args else None
    if issubclass(type(first), str):
        if type(first) is not str:
            return f"the key of the miss is a {type(first).__name__}, not a plain str"
        msg = first
    else:
        msg = str(exc)
    return line_problem(msg)


AGG = Coupling(
    id="ag",
    kind="aggregate",
    constraint="d1",
    status_type=TYPE,
    reason="least advanced",
    tier="flag",
)
CPL = (threshold("c1", "bud"), ladder("c3", [("sprout", "note")]), AGG)


def ev():
    return Evaluator(CPL, FACTS)


def SS():
    return StatusSet(("a", "b"))


def F1():
    return [Finding("c1", "r1")]


def SO():
    return lambda r: "bud"


add(
    "coupling.Evaluator.evaluate",
    ps(findings=F1, status_of=SO, as_if=lambda: None),
    lambda findings, status_of, as_if: ev().evaluate(findings, status_of, as_if=as_if),
    doc=("ValueError", "HypotheticalRefused"),
)
add(
    "coupling.Evaluator.evaluate(as_if tuple)",
    ps(record=lambda: "r1", status=lambda: "seed"),
    lambda record, status: ev().evaluate(F1(), SO(), as_if=(record, status)),
    doc=("ValueError", "HypotheticalRefused"),
)
add(
    "coupling.Evaluator.evaluate(finding entry)",
    ps(x=lambda: Finding("c1", "r1")),
    lambda x: ev().evaluate([x], SO()),
    doc=("ValueError", "HypotheticalRefused"),
)
add(
    "coupling.Evaluator.evaluate(status_of result)",
    ps(x=lambda: "bud"),
    lambda x: ev().evaluate(F1(), lambda r: x),
    doc=("ValueError", "HypotheticalRefused"),
)
add(
    "coupling.Finding(constraint,record)",
    ps(constraint=lambda: "c1", record=lambda: "r1"),
    lambda constraint, record: ev().evaluate([Finding(constraint, record)], SO()),
    doc=("ValueError", "KeyError"),
)
add(
    "coupling.evaluate_as_if",
    ps(evaluator=ev, findings=F1, status_of=SO, record=lambda: "r1", status=lambda: "seed"),
    lambda evaluator, findings, status_of, record, status: evaluate_as_if(
        evaluator, findings, status_of, record, status
    ),
    doc=("ValueError", "HypotheticalRefused"),
)
add(
    "coupling.overlay",
    ps(status_of=SO, record=lambda: "r1", status=lambda: "seed"),
    lambda status_of, record, status: overlay(status_of, record, status)("r2"),
    doc=("KeyError", "ValueError"),
)
add(
    "coupling.overlay(read arg)",
    ps(r=lambda: "r2"),
    lambda r: overlay(SO(), "r1", "seed")(r),
    doc=("KeyError", "ValueError"),
)
add(
    "coupling.derive_status",
    ps(order=SS, asserting=lambda: ["a"]),
    lambda order, asserting: derive_status(order, asserting),
    doc=("ValueError",),
)
add(
    "coupling.StatusSet(names).rank",
    ps(names=lambda: ("a", "b"), status=lambda: "a"),
    lambda names, status: StatusSet(names).rank(status),
    doc=("ValueError",),
)
add(
    "coupling.StatusSet(names).contains",
    ps(names=lambda: ("a", "b"), status=lambda: "a"),
    lambda names, status: status in StatusSet(names),
    doc=("ValueError",),
)
add(
    "coupling.TierSet(names).stricter",
    ps(names=lambda: ("a", "b"), a=lambda: "a", b=lambda: "b"),
    lambda names, a, b: TierSet(names).stricter(a, b),
    doc=("ValueError",),
)
add(
    "coupling.TierSet(names).contains",
    ps(names=lambda: ("a", "b"), tier=lambda: "a"),
    lambda names, tier: tier in TierSet(names),
    doc=("ValueError",),
)
add(
    "coupling.OwnConstraint()",
    ps(tier=lambda: "a", sense=lambda: "soft"),
    lambda tier, sense: OwnConstraint(tier, sense),
    doc=("ValueError",),
)
add(
    "coupling.OwnConstraint as Evaluator constraint",
    ps(tier=lambda: "flag", sense=lambda: "soft"),
    lambda tier, sense: Evaluator(
        CPL, replace(FACTS, constraints={**FACTS.constraints, "c1": OwnConstraint(tier, sense)})
    ).evaluate(F1(), SO()),
    doc=("ValueError", "CouplingError"),
)
add(
    "coupling.CouplingError",
    ps(reasons=lambda: [Reason("RR-1", "f", "w", "r")]),
    lambda reasons: str(CouplingError(reasons)),
    doc=("ValueError",),
)
add(
    "coupling.HypotheticalRefused",
    ps(reason=lambda: Reason("RR-1", "f", "w", "r")),
    lambda reason: str(HypotheticalRefused(reason)),
    doc=("ValueError",),
)
add(
    "coupling.Reason()",
    ps(id=lambda: "RR-1", found=lambda: "f", where=lambda: "w", required=lambda: "r"),
    lambda **kw: str(Reason(**kw)),
    doc=("ValueError",),
)
add(
    "coupling.Coupling()",
    ps(
        id=lambda: "i",
        kind=lambda: "threshold",
        constraint=lambda: "c1",
        status_type=lambda: TYPE,
        reason=lambda: "r",
        threshold=lambda: "bud",
        ladder=lambda: (),
        tier=lambda: None,
    ),
    lambda **kw: verify_couplings([Coupling(**kw)], FACTS),
    returns_reasons=True,
)


def skipped(row, param):
    skip = SKIP[row]
    return skip.get(param, ()) if isinstance(skip, dict) else skip


CELLS = [
    (r, p, h)
    for r, (pms, _c, _d) in ROWS.items()
    for p in pms
    for h in HOSTILE
    if h not in skipped(r, p)
]


@pytest.mark.parametrize(
    ("row", "param", "label"), CELLS, ids=[f"{r}|{p}|{h}" for r, p, h in CELLS]
)
def test_a_value_of_the_wrong_kind_is_one_bounded_reason_and_none_of_its_methods_run(
    row, param, label
):
    assert problem(row, param, label) is None


@pytest.mark.parametrize("row", list(ROWS))
def test_the_call_of_each_row_with_the_values_it_is_meant_for_is_accepted(row):
    params, call, _doc = ROWS[row]
    call(**{k: f() for k, f in params.items()})
