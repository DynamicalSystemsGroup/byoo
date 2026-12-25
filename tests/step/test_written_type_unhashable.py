"""The step reads the type of every record a trial changed by its kind, not through a method of the value held.

A record an operation writes (or one the state held and the operation removed or changed) holds its type as
data: it may be a list or a dict, which no set holds, or a `str` subclass whose `__eq__`, `__ne__` or `__hash__`
raises. The step collects the types written (PC-13) without hashing or comparing a value it was handed:

- an exact text, or a text subclass (read as its text, as a request's texts are: a member of a string enumeration
  lands as its value), is a written type;
- anything else (a value no set holds, a number, none) is a type no action declares, so the trial or the landing
  is refused as `write-undeclared`, naming it as a name is named; it is never raised, and nothing is landed;
- whether a record changed is read without a method of a value that could raise: a record whose comparison
  raises is counted as changed.
"""

from __future__ import annotations

import enum
import unicodedata

import pytest
from support.hostile import CALLS, impostor, quiet

from byoo.process import (
    Action,
    AdmissibilityEntry,
    Effect,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
)
from byoo.shown import TEXT_BOUND
from byoo.step import InMemoryTrialPort, Landing, Request, Step, Trial

ONTOLOGY = ProcessOntology(
    roles=(Role("keeper", RoleKind.PERSON),),
    actions=(Action("write", Effect.RECORD, writes=("book",), supports_trial=True),),
    admissibility=(AdmissibilityEntry("write"),),
)


class QuirkyEq(str):
    """A text whose comparison raises."""

    def __eq__(self, other):
        raise RuntimeError("a hostile __eq__ ran")

    def __ne__(self, other):
        raise RuntimeError("a hostile __ne__ ran")

    __hash__ = str.__hash__


class QuirkyHash(str):
    """A text whose hash and comparison both raise."""

    def __eq__(self, other):
        raise RuntimeError("a hostile __eq__ ran")

    def __ne__(self, other):
        raise RuntimeError("a hostile __ne__ ran")

    def __hash__(self):
        raise RuntimeError("a hostile __hash__ ran")


class Kind(enum.StrEnum):
    BOOK = "book"


UNHASHABLE = {
    "list": lambda: ["book"],
    "dict": lambda: {"a": 1},
    "set": lambda: {"book"},
    "bytearray": lambda: bytearray(b"book"),
    "long-list": lambda: ["x"] * 100_000,
    "nested-list": lambda: [["book"], ["book"]],
}
OTHER = {
    "int": lambda: 5,
    "none": lambda: None,
    "tuple": lambda: ("book",),
    "float-nan": lambda: float("nan"),
}


def step_of(operation, records=None):
    port = InMemoryTrialPort(records={} if records is None else records)
    return Step(ONTOLOGY, port, {"write": operation}), port


def writes(kind, name="n", **more):
    def operation(copy, params):
        copy.records[name] = {"type": kind(), **more}

    return operation


def ask():
    return Request("write", "Kim", "keeper", {}, {})


def run(step, entry):
    try:
        return getattr(step, entry)(ask())
    except Exception as err:  # noqa: BLE001 (the test reads what was raised)
        return err


def printable_line(text):
    return not any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") for c in text)


@pytest.mark.parametrize("entry", ["trial", "land"])
@pytest.mark.parametrize("label", UNHASHABLE)
def test_a_record_type_no_set_holds_is_refused_as_undeclared_not_raised(label, entry):
    step, port = step_of(writes(UNHASHABLE[label]))
    got = run(step, entry)
    assert isinstance(got, Refusal), repr(got)[:200]
    assert got.kind is RefusalKind.DECLARATION_UNMET and got.cause == "write-undeclared", got
    for text in (got.found, got.where, got.required):
        assert len(text) <= TEXT_BOUND and printable_line(text), repr(text[:80])
    assert port.records == {} and step.trajectory() == ()


@pytest.mark.parametrize("entry", ["trial", "land"])
@pytest.mark.parametrize("label", OTHER)
def test_a_record_type_that_is_no_text_is_refused_as_undeclared(label, entry):
    step, port = step_of(writes(OTHER[label]))
    got = run(step, entry)
    assert isinstance(got, Refusal), repr(got)[:200]
    assert got.kind is RefusalKind.DECLARATION_UNMET and got.cause == "write-undeclared", got
    assert "write" in got.found and "`write`" in got.where
    assert port.records == {} and step.trajectory() == ()


@pytest.mark.parametrize("entry", ["trial", "land"])
def test_a_record_type_is_judged_by_its_type_alone_and_never_asked_for_its_class(entry):
    """The step's own exact test (`issubclass(type(kind), str)`): `isinstance` would ask the value its `__class__`."""
    step, port = step_of(writes(lambda: impostor("an object of the author's class")))
    quiet()
    got = run(step, entry)
    assert isinstance(got, Refusal) and got.cause == "write-undeclared", repr(got)[:200]
    assert port.records == {} and CALLS == []


def test_a_record_type_the_state_held_and_the_operation_removed_is_read_the_same_way():
    def remove(copy, params):
        del copy.records["old"]

    step, port = step_of(remove, {"old": {"type": ["book"]}})
    for entry in ("trial", "land"):
        got = run(step, entry)
        assert isinstance(got, Refusal) and got.cause == "write-undeclared", repr(got)[:200]
    assert port.records == {"old": {"type": ["book"]}}


@pytest.mark.parametrize("entry", ["trial", "land"])
@pytest.mark.parametrize("quirky", [QuirkyEq, QuirkyHash], ids=["raising-eq", "raising-hash"])
def test_a_text_subclass_whose_comparison_raises_is_a_written_type_by_its_text(quirky, entry):
    step, port = step_of(writes(lambda: quirky("book")))
    got = run(step, entry)
    assert isinstance(got, Trial | Landing), repr(got)[:200]
    assert got.touched == {"n"}
    if entry == "trial":
        assert got.written == frozenset({"book"})
        assert all(type(t) is str for t in got.written)
    else:
        assert str.__eq__(port.records["n"]["type"], "book")


@pytest.mark.parametrize("entry", ["trial", "land"])
@pytest.mark.parametrize("quirky", [QuirkyEq, QuirkyHash], ids=["raising-eq", "raising-hash"])
def test_a_text_subclass_whose_comparison_raises_is_refused_when_its_text_is_no_declared_type(
    quirky, entry
):
    step, port = step_of(writes(lambda: quirky("other")))
    got = run(step, entry)
    assert isinstance(got, Refusal), repr(got)[:200]
    assert got.cause == "write-undeclared" and "`other`" in got.found, got
    assert port.records == {}


@pytest.mark.parametrize("entry", ["trial", "land"])
@pytest.mark.parametrize("quirky", [QuirkyEq, QuirkyHash], ids=["raising-eq", "raising-hash"])
def test_a_record_retyped_by_a_text_whose_comparison_raises_counts_as_changed(quirky, entry):
    def retype(copy, params):
        copy.records["b1"]["type"] = quirky("book")

    seed = {"b1": {"type": "book", "title": "One"}}
    step, port = step_of(retype, seed)
    got = run(step, entry)
    assert isinstance(got, Trial | Landing), repr(got)[:200]
    assert got.touched == {"b1"}
    if entry == "land":
        assert str.__eq__(port.records["b1"]["type"], "book")


@pytest.mark.parametrize("entry", ["trial", "land"])
def test_a_member_of_a_string_enumeration_is_still_a_written_type_by_its_value(entry):
    step, _ = step_of(writes(lambda: Kind.BOOK))
    got = run(step, entry)
    assert isinstance(got, Trial | Landing), repr(got)[:200]
    if entry == "trial":
        assert got.written == frozenset({"book"})
        assert all(type(t) is str for t in got.written)


def test_an_exact_text_type_is_read_as_before():
    step, port = step_of(writes(lambda: "book"))
    got = run(step, "land")
    assert isinstance(got, Landing) and got.touched == {"n"}
    assert port.records == {"n": {"type": "book"}}
