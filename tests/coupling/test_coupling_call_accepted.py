"""What the coupling calls accepted before they judged the kind of what they are handed still is accepted: a call is
never narrowed to the one class the annotation names. A subclass of a declaration class, a list for a tuple, a
generator, a mapping that is not a `dict`, a callable that is not a function, a `str` subclass and a member of a str
enumeration (each read as its plain characters) all give what the plain value gives.
"""

from __future__ import annotations

import enum
from collections import OrderedDict
from dataclasses import dataclass, replace
from types import MappingProxyType

import pytest

from byoo.coupling import (
    Evaluator,
    Facts,
    Finding,
    HypotheticalRefused,
    OwnConstraint,
    StatusSet,
    TierSet,
    derive_status,
    evaluate_as_if,
    overlay,
)

from .shelf import FACTS, ladder, threshold

CPL = (threshold("c1", "bud"), ladder("c3", [("sprout", "note")]))


class Text(str):
    pass


class Tint(str, enum.Enum):
    BUD = "bud"
    SEED = "seed"


class MyStatuses(StatusSet):
    pass


class MyTiers(TierSet):
    pass


@dataclass(frozen=True)
class MyFinding(Finding):
    pass


class Source:
    """A status source that is no function: a callable object."""

    def __init__(self, status):
        self.status = status

    def __call__(self, record):
        return self.status


def graded(findings, status_of, **kw):
    return [
        (g.constraint, g.tier) for g in Evaluator(CPL, FACTS).evaluate(findings, status_of, **kw)
    ]


PLAIN = graded([Finding("c1", "r1")], lambda r: "bud")


@pytest.mark.parametrize(
    "status", ["bud", Text("bud"), Tint.BUD], ids=["str", "str subclass", "str enum member"]
)
def test_a_status_of_a_str_kind_is_read_as_its_plain_characters(status):
    assert graded([Finding("c1", "r1")], lambda r: status) == PLAIN
    assert graded([Finding("c1", "r1")], Source(status)) == PLAIN
    assert graded([Finding("c1", "r1")], None, as_if=("r1", status)) == PLAIN
    assert graded([Finding("c1", "r1")], None, as_if=["r1", status]) == PLAIN
    ev = Evaluator(CPL, FACTS)
    assert [
        (g.constraint, g.tier)
        for g in evaluate_as_if(ev, [Finding("c1", "r1")], None, "r1", status)
    ] == PLAIN
    assert overlay(None, Text("r1"), status)("r1") == status


@pytest.mark.parametrize(
    "findings",
    [
        [Finding("c1", "r1")],
        (Finding("c1", "r1"),),
        (f for f in [Finding("c1", "r1")]),
        [MyFinding("c1", "r1")],
        [Finding(Text("c1"), Text("r1"))],
    ],
    ids=["list", "tuple", "generator", "a subclass of Finding", "str subclass names"],
)
def test_findings_are_any_iterable_of_findings_and_subclasses(findings):
    assert graded(findings, lambda r: "bud") == PLAIN


def test_an_evaluator_is_made_with_a_list_of_couplings_and_a_subclassed_facts():
    class MyFacts(Facts):
        pass

    facts = MyFacts(
        statuses={"plant": MyStatuses(["seed", "sprout", "bud", "bloom"])},
        tiers=MyTiers(["block", "flag", "note"]),
        constraints=MappingProxyType(FACTS.constraints),
        derived=FACTS.derived,
        written_by=OrderedDict(FACTS.written_by),
    )
    got = Evaluator(list(CPL), facts).evaluate([Finding("c1", "r1")], lambda r: "bud")
    assert [(g.constraint, g.tier) for g in got] == PLAIN


def test_a_refused_hypothetical_status_is_still_refused():
    with pytest.raises(HypotheticalRefused):
        graded([Finding("c1", "r1")], None, as_if=("r1", Text("nowhere")))


@pytest.mark.parametrize("make", [tuple, list], ids=["tuple", "list"])
def test_a_status_set_and_a_tier_set_made_by_hand_take_a_tuple_or_a_list(make):
    s = MyStatuses(make(["a", "b", "c"]))
    assert ("b" in s, Text("b") in s, Tint.BUD in s, "z" in s) == (True, True, False, False)
    assert (s.rank("c"), s.rank(Text("a"))) == (2, 0)
    t = MyTiers(make(["x", "y"]))
    assert (t.stricter("x", "y"), t.stricter(Text("y"), "x"), "y" in t) == (True, False, True)


def test_a_status_set_still_refuses_a_name_it_does_not_hold_with_a_value_error():
    with pytest.raises(ValueError):
        StatusSet(("a",)).rank("nowhere")
    with pytest.raises(ValueError):
        TierSet(("a",)).stricter("a", "nowhere")


@pytest.mark.parametrize("asserting", [["a", "b"], ("a", "b"), iter(["b", "a"]), {"a": 1, "b": 2}])
def test_derive_status_takes_any_iterable_of_statuses(asserting):
    assert derive_status(MyStatuses(["a", "b"]), asserting) == "a"
    assert derive_status(StatusSet(["a", "b"]), [Text("b"), "b"]) == "b"
    assert derive_status(StatusSet(("a", "b")), []) is None


def test_an_own_constraint_subclass_is_read_by_the_evaluator():
    class Mine(OwnConstraint):
        pass

    facts = replace(FACTS, constraints={**FACTS.constraints, "c1": Mine("flag", "soft")})
    got = Evaluator(CPL, facts).evaluate([Finding("c1", "r1")], lambda r: "bud")
    assert [(g.constraint, g.tier) for g in got] == PLAIN
