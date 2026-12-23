"""`Facts` is a public dataclass of which "all of it is handed in", so a value handed in by hand that is not what a
field says is judged and not run: `verify_couplings` returns, `check` and `Evaluator` refuse, a bounded reason at the
place of each such value (`facts, statuses`, `entry 1 of names of statuses of plant`, ...), and no method of the
value runs.

The positions are those of `Facts` and of every declaration it holds (`StatusSet`, the coupling `TierSet`,
`OwnConstraint`), found by `dataclasses.fields` below and not by a list: a field that is added and not covered by
a position here fails the test of the inventory.
"""

from __future__ import annotations

import dataclasses
import unicodedata
from dataclasses import dataclass, replace
from typing import Any

import pytest

from byoo.coupling import (
    CouplingError,
    Evaluator,
    Facts,
    OwnConstraint,
    Reason,
    StatusSet,
    TierSet,
    check,
    verify_couplings,
)
from byoo.shown import TEXT_BOUND

from .shelf import FACTS, TYPE, ladder, threshold

CALLS: list[str] = []


class Probe:
    """A value of no kind a field holds, that records every method of it that runs (the test says none did)."""

    def _ran(name):
        def method(self, *a):
            CALLS.append(name)
            return {"__bool__": True, "__len__": 1, "__hash__": 1}.get(name, name)

        return method

    __repr__ = _ran("__repr__")
    __str__ = _ran("__str__")
    __format__ = _ran("__format__")
    __hash__ = _ran("__hash__")
    __eq__ = _ran("__eq__")
    __bool__ = _ran("__bool__")
    __len__ = _ran("__len__")
    __iter__ = _ran("__iter__")
    __getitem__ = _ran("__getitem__")
    __contains__ = _ran("__contains__")
    __getattr__ = _ran("__getattr__")
    del _ran


class Text(str):
    """A subclass of `str`: a name is exactly a `str`."""


class LoudText(str):
    """A subclass of `str` whose own methods raise."""

    def __eq__(self, other):
        CALLS.append("__eq__")
        raise RuntimeError("the equality of a name ran")

    def __repr__(self):
        CALLS.append("__repr__")
        raise RuntimeError("the repr of a name ran")

    __str__ = __repr__
    __hash__ = str.__hash__


HOSTILE: dict[str, Any] = {
    "none": None,
    "an int": 5,
    "a float": 1.5,
    "bytes": b"x",
    "a type": int,
    "an unrelated object": object(),
    "a probe": Probe(),
    "a subclass of str": Text("x"),
    "a subclass of str that raises": LoudText("x"),
    "an empty list": [],
    "a list of ints": [5, 6],
    "an empty tuple": (),
    "a dict": {"a": 1},
    "a set": {"a"},
    "a text": "plant",
}


def printable_line(text: str) -> bool:
    return not any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") for c in text)


@dataclass(frozen=True)
class Position:
    """A place a value is handed in: `build` puts a value there in the valid facts; `rr` and `where` say the
    reason; `phrase` is what it says the value is not; `valid` are the kinds of `HOSTILE` that are what the place
    holds (judged further down, not here); `key` says the value is the key of a mapping."""

    name: str
    build: Any
    rr: str
    where: str
    phrase: str
    valid: tuple[str, ...] = ()
    key: bool = False


TEXT = ("a text",)
LISTS = ("an empty list", "an empty tuple", "a list of ints")
MAPPING = ("a dict",)


def at(field, **more):
    return lambda x: replace(FACTS, **{field: x}, **more)


POSITIONS = (
    Position("facts", lambda x: x, "RR-56", "facts", "a set of facts"),
    Position("statuses", at("statuses"), "RR-58", "facts, statuses", "a mapping", MAPPING),
    Position(
        "status type",
        lambda x: replace(FACTS, statuses={x: FACTS.statuses[TYPE]}),
        "RR-58",
        "facts, statuses",
        "exactly a str",
        TEXT,
        True,
    ),
    Position(
        "status set",
        lambda x: replace(FACTS, statuses={TYPE: x}),
        "RR-58",
        "facts, statuses",
        "a status set",
    ),
    Position(
        "status names",
        lambda x: replace(FACTS, statuses={TYPE: StatusSet(x)}),
        "RR-58",
        "facts, statuses",
        "a tuple or a list",
        LISTS,
    ),
    Position(
        "status name",
        lambda x: replace(FACTS, statuses={TYPE: StatusSet(("seed", x, "bud", "bloom"))}),
        "RR-58",
        "facts, statuses",
        "exactly a str",
        TEXT,
    ),
    Position("tiers", at("tiers"), "RR-60", "facts, tiers", "a tier set"),
    Position(
        "tier names",
        lambda x: replace(FACTS, tiers=TierSet(x)),
        "RR-60",
        "facts, tiers",
        "a tuple or a list",
        LISTS,
    ),
    Position(
        "tier name",
        lambda x: replace(FACTS, tiers=TierSet(("block", x, "note"))),
        "RR-60",
        "facts, tiers",
        "exactly a str",
        TEXT,
    ),
    Position("constraints", at("constraints"), "RR-57", "facts, constraints", "a mapping", MAPPING),
    Position(
        "constraint id",
        lambda x: replace(FACTS, constraints={**FACTS.constraints, x: OwnConstraint("flag")}),
        "RR-57",
        "facts, constraints",
        "exactly a str",
        TEXT,
        True,
    ),
    Position(
        "constraint",
        lambda x: replace(FACTS, constraints={**FACTS.constraints, "c1": x}),
        "RR-57",
        "facts, constraints",
        "an own constraint",
    ),
    Position(
        "constraint tier",
        lambda x: replace(FACTS, constraints={**FACTS.constraints, "c1": OwnConstraint(x, "soft")}),
        "RR-57",
        "facts, constraints",
        "exactly a str",
        TEXT,
    ),
    Position(
        "constraint sense",
        lambda x: replace(FACTS, constraints={**FACTS.constraints, "c1": OwnConstraint("flag", x)}),
        "RR-57",
        "facts, constraints",
        "exactly a str",
        TEXT,
    ),
    Position(
        "derived", at("derived"), "RR-57", "facts, derived", "a collection", (*LISTS, "a set")
    ),
    Position(
        "derived name",
        lambda x: replace(FACTS, derived=("d1", x)),
        "RR-57",
        "facts, derived",
        "exactly a str",
        TEXT,
    ),
    Position("written by", at("written_by"), "RR-67", "facts, written by", "a mapping", MAPPING),
    Position(
        "writer of",
        lambda x: replace(FACTS, written_by={x: ()}),
        "RR-67",
        "facts, written by",
        "exactly a str",
        TEXT,
        True,
    ),
    Position(
        "writers",
        lambda x: replace(FACTS, written_by={"d1": x}),
        "RR-67",
        "facts, written by",
        "a tuple or a list",
        LISTS,
    ),
    Position(
        "writer",
        lambda x: replace(FACTS, written_by={"d1": ("a1", x)}),
        "RR-67",
        "facts, written by",
        "exactly a str",
        TEXT,
    ),
)


def cases():
    unhashable = ("an empty list", "a list of ints", "a dict", "a set")
    for p in POSITIONS:
        for label in HOSTILE:
            if label in p.valid or (p.key and label in unhashable):
                continue
            yield pytest.param(p, label, id=f"{p.name}-{label}")


COUPLINGS = (threshold("c1", "bud"), ladder("c3", [("sprout", "note")]))


def outcome(call):
    """What `call` returned and what it raised: the raise is asserted by the test, never left to escape it."""
    CALLS.clear()
    try:
        return call(), None
    except Exception as e:  # noqa: BLE001
        return None, e


def reasons_of(facts: Any) -> tuple[Reason, ...]:
    got, exc = outcome(lambda: verify_couplings(COUPLINGS, facts))
    assert exc is None, f"verify_couplings raised {type(exc).__name__}: {str(exc)[:120]}"
    return got


def judged(reasons: tuple[Reason, ...]) -> None:
    assert not CALLS, f"a method of the value ran: {CALLS}"
    for r in reasons:
        for part in (r.found, r.where, r.required):
            assert len(part) <= TEXT_BOUND and printable_line(part), part[:200]


def test_the_valid_facts_have_no_reason():
    assert verify_couplings(COUPLINGS, FACTS) == ()


@pytest.mark.parametrize(("pos", "label"), list(cases()))
def test_a_value_that_is_not_what_the_field_says_is_one_reason_at_its_place(pos, label):
    reasons = reasons_of(pos.build(HOSTILE[label]))
    judged(reasons)
    assert len(reasons) == 1, [str(r) for r in reasons]
    r = reasons[0]
    assert r.id == pos.rr, str(r)
    assert pos.where in r.where, str(r)
    assert "which is not" in r.found and pos.phrase in r.found + r.required, str(r)


@pytest.mark.parametrize(("pos", "label"), list(cases())[::7])
def test_check_and_the_evaluator_refuse_it_with_that_reason(pos, label):
    facts = pos.build(HOSTILE[label])
    wanted = [str(r) for r in reasons_of(facts)]
    assert wanted
    for call in (lambda: check(COUPLINGS, facts), lambda: Evaluator(COUPLINGS, facts)):
        got, exc = outcome(call)
        assert got is None and isinstance(exc, CouplingError), (
            f"{type(exc).__name__}: {str(exc)[:120]}"
        )
        judged(exc.reasons)
        assert [str(r) for r in exc.reasons] == wanted


def test_every_field_of_facts_and_of_what_it_holds_has_a_position():
    covered = {
        "statuses",
        "tiers",
        "constraints",
        "derived",
        "written_by",
        "names",
        "tier",
        "sense",
    }
    held = {
        f.name
        for cls in (Facts, StatusSet, TierSet, OwnConstraint)
        for f in dataclasses.fields(cls)
    }
    assert held == covered, held ^ covered


def test_every_wrong_value_is_a_reason_and_the_reasons_are_linear():
    names = tuple(5 for _ in range(300))
    reasons = reasons_of(replace(FACTS, statuses={TYPE: StatusSet(names)}))
    judged(reasons)
    assert len(reasons) == 300


@pytest.mark.parametrize("size", [10**6])
def test_a_long_text_where_a_collection_is_said_is_refused_by_its_kind_and_bounded(size):
    reasons = reasons_of(replace(FACTS, derived="d" * size))
    judged(reasons)
    assert [r.id for r in reasons] == ["RR-57"]
    assert "a str" in reasons[0].found or "which is not" in reasons[0].found


def test_a_long_name_and_a_lone_surrogate_are_names():
    facts = replace(FACTS, derived=("d1", "n" * 10**6, "a\ud800b"))
    assert reasons_of(facts) == ()
