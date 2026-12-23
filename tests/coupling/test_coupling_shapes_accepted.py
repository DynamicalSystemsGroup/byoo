"""What the coupling calls took before they judged what they are handed, and takes still (WP6b-A14f, round 2): a
finding is any object that has a constraint and a record; `as_if` is any pair that unpacks to two (a named tuple, a
sequence class of our own, as well as a tuple or a list); a set of names is any collection of names (a set, a
frozenset, a mapping's keys, a list); a collaborator that is no class of ours but has the method a call reads (an
evaluator held as an instance attribute) is read by what it has. Each answer is the answer the plain value gives.
"""

from __future__ import annotations

from collections import namedtuple
from types import SimpleNamespace

import pytest

from byoo.coupling import (
    Evaluator,
    Finding,
    StatusSet,
    TierSet,
    evaluate_as_if,
)

from .shelf import FACTS, ladder, threshold

CPL = (threshold("c1", "bud"), ladder("c3", [("sprout", "note")]))
Pair = namedtuple("Pair", "record status")


class Indexed:
    """A pair that is no tuple and no list: it is read by index, as `a, b = pair` reads it."""

    def __init__(self, record, status):
        self._held = (record, status)

    def __getitem__(self, i):
        return self._held[i]


def graded(findings, status_of=lambda r: "seed", **kw):
    return [
        (g.constraint, g.record, g.tier)
        for g in Evaluator(CPL, FACTS).evaluate(findings, status_of, **kw)
    ]


class Desk:
    """A finding that is a class of its own: the two parts are properties."""

    @property
    def constraint(self):
        return "c1"

    @property
    def record(self):
        return "r1"


@pytest.mark.parametrize(
    "make",
    [
        lambda: SimpleNamespace(constraint="c1", record="r1"),
        lambda: SimpleNamespace(constraint="c1", record="r1", extra=5),
        Desk,
    ],
    ids=["namespace", "namespace with more", "a class of its own"],
)
def test_a_finding_is_any_object_that_has_a_constraint_and_a_record(make):
    assert graded([make()], as_if=("r1", "bloom")) == graded(
        [Finding("c1", "r1")], as_if=("r1", "bloom")
    )
    assert graded([make()], lambda r: "bloom") == [("c1", "r1", "flag")]


@pytest.mark.parametrize(
    "pair",
    [Pair("r1", "bloom"), Indexed("r1", "bloom"), ["r1", "bloom"]],
    ids=["named tuple", "indexed sequence", "list"],
)
def test_as_if_is_any_pair_of_a_record_and_a_status(pair):
    assert graded([Finding("c1", "r1")], as_if=pair) == [("c1", "r1", "flag")]


def test_as_if_is_read_for_the_record_it_names_and_no_other():
    pair = Indexed("r1", "bloom")
    got = graded([Finding("c1", "r1"), Finding("c1", "r2")], as_if=pair)
    assert got == [("c1", "r1", "flag")]


@pytest.mark.parametrize(
    "make",
    [frozenset, set, lambda n: dict.fromkeys(n).keys(), list, tuple, lambda n: iter(tuple(n))],
    ids=["frozenset", "set", "keys", "list", "tuple", "iterator"],
)
def test_a_set_of_names_is_any_collection_of_names(make):
    names = ("seed", "sprout")
    held = make(names)
    one = StatusSet(held)
    assert ("seed" in one, "bloom" in one) == (True, False)


@pytest.mark.parametrize("make", [list, tuple], ids=["list", "tuple"])
def test_a_set_of_names_ranks_by_position_when_it_is_ordered(make):
    assert (
        StatusSet(make(("seed", "bud"))).rank("bud"),
        TierSet(make(("a", "b"))).stricter("a", "b"),
    ) == (1, True)


def test_an_evaluator_held_as_an_instance_attribute_evaluates():
    seen = []

    def evaluate(findings, status_of, *, as_if):
        seen.append((list(findings), as_if))
        return ("graded",)

    holder = SimpleNamespace(evaluate=evaluate)
    assert evaluate_as_if(holder, [1], None, "r1", "bloom") == ("graded",)
    assert seen == [([1], ("r1", "bloom"))]


class Declared:
    """A class that declares `evaluate` and also answers other attributes by itself: judged by its type, which has it."""

    def evaluate(self, findings, status_of, *, as_if):
        return ("declared", as_if)

    def __getattr__(self, name):
        raise AttributeError(name)


def test_an_evaluator_whose_class_declares_evaluate_evaluates_whatever_else_it_answers():
    assert evaluate_as_if(Declared(), [], None, "r1", "bloom") == ("declared", ("r1", "bloom"))


def test_an_evaluator_that_would_answer_evaluate_only_by_its_own_getattr_is_judged_by_its_type_alone():
    ticks = []

    class Answers:
        def __getattr__(self, name):
            ticks.append(name)
            return lambda *a, **k: ("answered", name)

    with pytest.raises(ValueError, match="cannot evaluate"):
        evaluate_as_if(Answers(), [], None, "r1", "bloom")
    assert ticks == []  # what it would answer is its author's code: it is never run to ask


# ---- a status source is judged where it is asked, as it was read: a source no finding reads is not asked


def test_a_status_source_that_no_finding_reads_is_not_judged():
    # c2 has no law: no status is read, so what stands for the source is never called
    assert graded([Finding("c2", "r1")], 5) == [("c2", "r1", "block")]
    assert graded([Finding("c2", "r1")], "not a function") == [("c2", "r1", "block")]


def test_a_status_source_that_a_finding_reads_and_is_no_function_is_one_bounded_reason():
    with pytest.raises(ValueError, match="no callable"):
        graded([Finding("c1", "r1")], 5)


def test_an_overlay_answers_its_own_record_without_asking_the_source_it_defers_to():
    from byoo.coupling import overlay

    assert overlay(5, "r1", "bud")("r1") == "bud"


def test_an_overlay_asked_for_another_record_of_a_source_that_is_no_function_is_one_bounded_reason():
    from byoo.coupling import overlay

    with pytest.raises(ValueError, match="no callable"):
        overlay(5, "r1", "bud")("r2")
