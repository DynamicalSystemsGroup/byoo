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
import os
import subprocess
import sys
import types
import unicodedata
from collections import OrderedDict
from dataclasses import dataclass, replace
from types import MappingProxyType
from typing import Any

import pytest
from support.hostile import CALLS, impostor

from byoo.coupling import (
    Coupling,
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
from byoo.coupling.facts import facts_kinds
from byoo.shown import SORT_CAP, TEXT_BOUND

from .shelf import FACTS, TYPE, ladder, threshold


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


LOCAL: dict[str, Any] = {  # values of this file's own (see the catalogue's docstring)
    "bytes": b"x",
    "a probe": Probe(),
    "a dict": {"a": 1},
    "a set": {"a"},
    "a text": "plant",
}
HOSTILE: dict[str, Any] = {
    k: LOCAL[k] if k in LOCAL else impostor(k)
    for k in (
        "none",
        "an int",
        "a float",
        "bytes",
        "a type",
        "an unrelated object",
        "a probe",
        "a subclass of str",
        "a subclass of str that raises",
        "an empty list",
        "a list of ints",
        "an empty tuple",
        "a dict",
        "a set",
        "a text",
    )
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


CHECKS = {"exactly a str": "name", "a tuple or a list": "names", "a mapping": "entries"}
"""The check inside `facts_kinds` that judges a place, by what the place says a value is not; a place that holds
one declaration is judged by `single`, and `derived` by a check of its own."""


def check_of(pos: Position) -> str | None:
    return None if pos.name == "derived" else CHECKS.get(pos.phrase, "single")


def kept(pos: Position) -> str:
    """The one impostor every place of a kind keeps."""
    return "a subclass of str that raises" if pos.phrase == "exactly a str" else "a probe"


FULL = {"name": "status name", "names": "status names", "entries": "statuses", "single": "facts"}
"""The one place of each check that is tried with every value; every other place of that check keeps its `kept`
impostor (the test of routing below shows that it is judged by the same check), and `derived`, judged by a check
of its own, is tried with every value."""


def every_case():
    unhashable = ("an empty list", "a list of ints", "a dict", "a set")
    for p in POSITIONS:
        for label in HOSTILE:
            if label in p.valid or (p.key and label in unhashable):
                continue
            yield pytest.param(p, label, id=f"{p.name}-{label}")


def cases():
    for case in every_case():
        p, label = case.values
        if check_of(p) is None or FULL[check_of(p)] == p.name or label == kept(p):
            yield case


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


# ---- each place hands its value to the check of its kind in `facts_kinds`


def handed(check: str, run) -> list[object]:
    """The values the check `check` inside `facts_kinds` was handed while `run` ran."""
    codes = {
        c
        for c in facts_kinds.__code__.co_consts
        if isinstance(c, types.CodeType) and c.co_name == check
    }
    got: list[object] = []

    def profile(frame: types.FrameType, event: str, arg: object) -> None:
        if event == "call" and frame.f_code in codes:
            got.append(frame.f_locals["value"])

    old = sys.getprofile()
    sys.setprofile(profile)
    try:
        run()
    finally:
        sys.setprofile(old)
    return got


ROUTED = [p for p in POSITIONS if check_of(p) is not None]


@pytest.mark.parametrize("pos", ROUTED, ids=[p.name for p in ROUTED])
def test_each_place_hands_its_value_to_the_check_of_its_kind(pos):
    value = HOSTILE[kept(pos)]
    got = handed(check_of(pos), lambda: verify_couplings(COUPLINGS, pos.build(value)))
    assert any(v is value for v in got), f"{pos.name} is not judged by `{check_of(pos)}`"


def test_a_member_of_a_set_is_handed_to_the_check_of_a_name():
    value = HOSTILE["a subclass of str that raises"]
    for make in SETS.values():
        facts = replace(FACTS, derived=make({"d1", value}))
        got = handed("name", lambda f=facts: verify_couplings(COUPLINGS, f))
        assert any(v is value for v in got), (
            f"a member of a {make.__name__} is not judged by `name`"
        )


CHECKED = "constraint tier-a subclass of str that raises"
"""Of the cases this test once took (every seventh), the one it keeps: `check` and `Evaluator` hand the facts to
`verify_couplings`, whose every place is tried above."""


@pytest.mark.parametrize(("pos", "label"), [c for c in list(every_case())[::7] if c.id == CHECKED])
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


# ---- the members of a set are judged whole, whatever their number


def aggregate_on(name: str):
    return Coupling("ag", "aggregate", name, TYPE, reason="least advanced", tier="flag")


SETS = {"a set": set, "a frozenset": frozenset}
PAST_THE_CAP = SORT_CAP + 1  # more members than `sorted_names` reads
BAD_MEMBERS = {
    k: HOSTILE[k]
    for k in (
        "an int",
        "none",
        "bytes",
        "a subclass of str",
        "a subclass of str that raises",
        "an unrelated object",
    )
}


MEMBER_KEPT = "a subclass of str that raises"
"""A set's members are judged by one check: every bad member is tried inside the cap of a set, and the other
cases keep this one."""


@pytest.mark.parametrize("label", [MEMBER_KEPT])
@pytest.mark.parametrize("make", SETS.values(), ids=SETS)
def test_a_set_member_past_the_cap_of_the_display_sort_is_judged(make, label):
    derived = make({*(str(i) for i in range(PAST_THE_CAP)), BAD_MEMBERS[label]})
    facts = replace(FACTS, derived=derived)
    got, exc = outcome(lambda: verify_couplings((aggregate_on("x"),), facts))
    assert exc is None, f"verify_couplings raised {type(exc).__name__}: {str(exc)[:120]}"
    judged(got)
    assert [r.id for r in got] == ["RR-57"], [str(r) for r in got][:3]
    assert "member of derived" in got[0].where + got[0].found, str(got[0])


@pytest.mark.parametrize(
    ("make", "label"),
    [
        pytest.param(make, label, id=f"{name}-{label}")
        for name, make in SETS.items()
        for label in BAD_MEMBERS
        if make is set or label == MEMBER_KEPT
    ],
)
def test_a_set_member_inside_the_cap_is_judged(make, label):
    facts = replace(FACTS, derived=make({"d1", "d2", BAD_MEMBERS[label]}))
    got = reasons_of(facts)
    judged(got)
    assert [r.id for r in got] == ["RR-57"] and "member of derived" in got[0].found, [
        str(r) for r in got
    ]


@pytest.mark.parametrize("make", SETS.values(), ids=SETS)
def test_the_reasons_of_a_set_are_in_an_order_that_does_not_depend_on_the_hash_seed(make):
    facts = replace(FACTS, derived=make({"d1", 5, 6.5, None, b"x"}))
    got = reasons_of(facts)
    assert [r.found for r in got] == sorted(r.found for r in got)


# ---- what is legitimate stays accepted, with the result of the plain kind


class OrderedStatuses(dict):
    """A subclass of `dict`: a mapping."""


@dataclass(frozen=True)
class MoreFacts(Facts):
    pass


@dataclass(frozen=True)
class MoreStatusSet(StatusSet):
    pass


LEGITIMATE = {
    "a dict subclass for statuses": lambda: replace(
        FACTS, statuses=OrderedStatuses(FACTS.statuses)
    ),
    "an OrderedDict for statuses": lambda: replace(FACTS, statuses=OrderedDict(FACTS.statuses)),
    "a mapping proxy for statuses": lambda: replace(
        FACTS, statuses=MappingProxyType(dict(FACTS.statuses))
    ),
    "a mapping proxy for constraints": lambda: replace(
        FACTS, constraints=MappingProxyType(dict(FACTS.constraints))
    ),
    "a mapping proxy for written by": lambda: replace(
        FACTS, written_by=MappingProxyType(dict(FACTS.written_by))
    ),
    "a list of names for a status set": lambda: replace(
        FACTS, statuses={TYPE: StatusSet(list(FACTS.statuses[TYPE].names))}
    ),
    "a list of names for the tiers": lambda: replace(FACTS, tiers=TierSet(list(FACTS.tiers.names))),
    "a list of names for derived": lambda: replace(FACTS, derived=["d1"]),
    "a tuple of names for derived": lambda: replace(FACTS, derived=("d1",)),
    "a set of names for derived": lambda: replace(FACTS, derived={"d1"}),
    "a list of writers": lambda: replace(FACTS, written_by={"d1": ["a1"]}),
    "a tuple of writers": lambda: replace(FACTS, written_by={"d1": ("a1",)}),
    "a subclass of Facts": lambda: MoreFacts(
        FACTS.statuses, FACTS.tiers, FACTS.constraints, FACTS.derived, FACTS.written_by
    ),
    "a subclass of StatusSet": lambda: replace(
        FACTS, statuses={TYPE: MoreStatusSet(FACTS.statuses[TYPE].names)}
    ),
}
# a coupling with a content reason, so that "the same result" is a result and not only an empty one
WRONG = (threshold("c1", "zzz"),)


@pytest.mark.parametrize("make", LEGITIMATE.values(), ids=LEGITIMATE)
def test_a_legitimate_kind_stays_accepted_with_the_result_of_the_plain_kind(make):
    facts = make()
    assert verify_couplings(COUPLINGS, facts) == ()
    assert verify_couplings(WRONG, facts) == verify_couplings(WRONG, replace(FACTS)) != ()
    check(COUPLINGS, facts)
    Evaluator(COUPLINGS, facts)


# ---- one reason for each bad member of a set, in an order that does not depend on the hash seed


def bad_members(n: int) -> list:
    """`n` bad members of mixed kinds, no two equal: ints, none, bytes, a subclass of str, plain objects."""
    mixed = [None, b"x", impostor("a subclass of str"), *(object() for _ in range(3))]
    return [*mixed, *range(n)][:n]


@pytest.mark.parametrize("n", [10, 100])
@pytest.mark.parametrize("make", SETS.values(), ids=SETS)
def test_each_bad_member_of_a_set_is_one_reason(make, n):
    members = bad_members(n)
    got = reasons_of(replace(FACTS, derived=make({"d1", "d2", *members})))
    judged(got)
    assert len(got) == n, [str(r) for r in got][:4]
    assert {r.id for r in got} == {"RR-57"}
    assert all("member of derived" in r.found for r in got)


SEED_CHILD = """
import sys
from dataclasses import replace
from byoo.coupling import Facts, OwnConstraint, StatusSet, TierSet, verify_couplings
facts = Facts({"plant": StatusSet(("seed",))}, TierSet(("block",)), {})
members = {"d1", None, b"x", 1.5, *range(40)}
for make in (set, frozenset):
    got = verify_couplings((), replace(facts, derived=make(members)))
    print(len(got), "|".join(r.found for r in got))
"""


def test_the_reasons_of_a_set_are_the_same_under_two_hash_seeds():
    outputs = []
    for seed in ("1", "2"):
        run = subprocess.run(
            [sys.executable, "-c", SEED_CHILD],
            env={**os.environ, "PYTHONHASHSEED": seed},
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        assert run.returncode == 0, run.stderr[-300:]
        outputs.append(run.stdout)
    assert outputs[0] == outputs[1]
    assert outputs[0].splitlines()[0].startswith("43 ")
