"""`StatusGate.guard` and `StatusGate.change` read a status by its kind first, as `StatusGate.decide` does.

`decide` refuses a status that is not exactly a `str` (or none, for the status left) with the refusal of a
declaration that cannot be met. `guard` is a public entry of the gate too, and `change` compares the statuses it is
given with `==`, which runs a method of a text of a subclass that has its own. So `guard` refuses by the same
refusal and `change` declares no change for such a status; neither runs a method of the value.
"""

from __future__ import annotations

import enum

import pytest

from byoo.process import (
    Action,
    AdmissibilityEntry,
    Effect,
    GuardRegistry,
    GuardVerdict,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
    StatusChange,
    StatusGate,
    StatusScheme,
)
from byoo.process.stage import ANY
from byoo.shown import shown_repr

CALLS: list[str] = []


class EqText(str):
    """A text of a subclass whose equality and hash are its own (and record that they ran)."""

    def __eq__(self, other):
        CALLS.append("__eq__")
        raise RuntimeError("the equality of a status ran")

    def __ne__(self, other):
        CALLS.append("__ne__")
        raise RuntimeError("the equality of a status ran")

    def __hash__(self):
        CALLS.append("__hash__")
        raise RuntimeError("the hash of a status ran")

    def __repr__(self):
        CALLS.append("__repr__")
        raise RuntimeError("the repr of a status ran")


class Probe:
    def __eq__(self, other):
        CALLS.append("__eq__")
        return True

    def __hash__(self):
        CALLS.append("__hash__")
        return 1

    def __repr__(self):
        CALLS.append("__repr__")
        return "probe"


class Colour(enum.Enum):
    OPEN = "open"


NOT_TEXT = {
    "an int": lambda: 5,
    "a list": lambda: ["open"],
    "a dict": lambda: {"open": 1},
    "an enum member": lambda: Colour.OPEN,
    "a subclass of str with its own equality": lambda: EqText("open"),
    "a probe": lambda: Probe(),
    "bytes": lambda: b"open",
}


def gate() -> StatusGate:
    ontology = ProcessOntology(
        roles=(Role("keeper", RoleKind.PERSON),),
        status_schemes=(StatusScheme(("doc",), ("open", "locked"), "open"),),
        status_changes=(StatusChange("lock", "open", "locked", "keeper", guard="g"),),
        actions=(Action("lock", Effect.STATUS, writes=("doc",), supports_trial=True),),
        admissibility=(AdmissibilityEntry("lock", status="open"),),
    )
    return StatusGate(ontology, GuardRegistry({}))


@pytest.fixture(autouse=True)
def clean():
    del CALLS[:]
    yield
    del CALLS[:]


def caught(fn, *args):
    """What `fn` returns, or the exception it raised (the test then says what was raised)."""
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001
        return err


@pytest.mark.parametrize("make", NOT_TEXT.values(), ids=NOT_TEXT)
def test_guard_refuses_a_status_left_that_is_not_exactly_a_str(make):
    value = make()
    got = caught(gate().guard, value, "locked", None)
    assert isinstance(got, Refusal), repr(got)[:200]
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert "the status left" in got.where and "not exactly a str" in got.found
    assert len(got.found) <= 4000
    assert CALLS == [], CALLS
    if type(value) is not EqText:
        assert shown_repr(value) in got.found


@pytest.mark.parametrize("make", NOT_TEXT.values(), ids=NOT_TEXT)
def test_guard_refuses_a_status_to_that_is_not_exactly_a_str(make):
    got = caught(gate().guard, "open", make(), None)
    assert isinstance(got, Refusal), repr(got)[:200]
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert "the status to" in got.where and "not exactly a str" in got.found
    assert CALLS == [], CALLS


def test_guard_refuses_none_as_the_status_to():
    got = caught(gate().guard, "open", None, None)
    assert isinstance(got, Refusal) and "the status to" in got.where, repr(got)[:200]


@pytest.mark.parametrize("make", NOT_TEXT.values(), ids=NOT_TEXT)
def test_change_declares_no_change_from_or_to_a_status_that_is_not_exactly_a_str(make):
    assert caught(gate().change, make(), "locked") is None
    assert caught(gate().change, "open", make()) is None
    assert CALLS == [], CALLS


def test_change_judges_texts_and_none_as_before():
    g = gate()
    assert g.change("open", "locked").id == "lock"
    assert g.change("open", "open") is None
    assert g.change(None, "locked") is None


def any_gate() -> StatusGate:
    ontology = ProcessOntology(
        roles=(Role("keeper", RoleKind.PERSON),),
        status_schemes=(StatusScheme(("doc",), ("open", "locked"), "open"),),
        status_changes=(StatusChange("lock", ANY, "locked", "keeper", guard="g"),),
        actions=(Action("lock", Effect.STATUS, writes=("doc",), supports_trial=True),),
        admissibility=(AdmissibilityEntry("lock"),),
    )
    guards = GuardRegistry(
        {"g": lambda subject: GuardVerdict(False, "found", "required", ("why",))}
    )
    return StatusGate(ontology, guards)


def test_a_record_with_no_status_is_asked_as_it_always_was():
    """None is the status left of a record that has none: `change` reads it and `guard` runs the guard."""
    g = any_gate()
    assert g.change(None, "locked").id == "lock"
    got = g.guard(None, "locked", None)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.GUARD_FAILED
    assert got.detail == ("why",)
