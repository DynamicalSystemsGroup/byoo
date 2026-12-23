"""`StatusGate.guard`, `.change` and `.decide` read a status left by its kind and refuse a status to that is no text.

A status left that is not exactly a `str` (a number, a list, a truth value, a mapping, a value of the author's own
kind, a text of a subclass) is read by its kind alone: it names no status, so it is never hashed, compared or shown
by a method of its own, and only a change declared from any status applies to it: the same as none, and what the
first version of the base gave for a number or a list. It is no refusal: SCAT repairs a page whose status is
malformed by setting it to `draft`. A status to that is not exactly a `str` (nor none) is refused by the refusal of
a declaration that cannot be met (`DECLARATION_UNMET`), whose detail is an empty tuple, as a failing guard's detail
is a tuple, and no method of it runs. Permissions read `from_status` the same way.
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
    PermissionRule,
    Permissions,
    Permitted,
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


def _boom(name):
    def method(self, *args):
        CALLS.append(name)
        raise RuntimeError(f"{name} of a status ran")

    return method


class Hostile:
    """An object every method of which raises (and records that it ran), the class included."""

    __eq__ = _boom("__eq__")
    __ne__ = _boom("__ne__")
    __hash__ = _boom("__hash__")
    __repr__ = _boom("__repr__")
    __str__ = _boom("__str__")
    __bool__ = _boom("__bool__")
    __len__ = _boom("__len__")
    __iter__ = _boom("__iter__")

    @property
    def __class__(self):
        CALLS.append("__class__")
        raise RuntimeError("__class__ of a status ran")


class HostileText(str):
    """A text of a subclass every method of which raises."""

    __eq__ = _boom("__eq__")
    __ne__ = _boom("__ne__")
    __hash__ = _boom("__hash__")
    __repr__ = _boom("__repr__")
    __str__ = _boom("__str__")
    __bool__ = _boom("__bool__")
    __len__ = _boom("__len__")
    __iter__ = _boom("__iter__")
    __contains__ = _boom("__contains__")


class SubText(str):
    """A text of a subclass with no method of its own."""


Named = enum.StrEnum("Named", {"OPEN": "open", "LOCKED": "locked"})


class Colour(enum.Enum):
    OPEN = "open"


NOT_TEXT = {
    "an int": lambda: 5,
    "a list": lambda: ["open"],
    "a dict": lambda: {"open": 1},
    "an enum member": lambda: Colour.OPEN,
    "a probe": lambda: Probe(),
    "bytes": lambda: b"open",
    "an object whose every method raises": lambda: Hostile(),
}
STR_KINDS = {
    "a subclass of str with its own equality": lambda: EqText("open"),
    "a text whose every method raises": lambda: HostileText("open"),
    "a plain subclass of str": lambda: SubText("open"),
    "a member of a str enum": lambda: Named.OPEN,
}
ALL = {**NOT_TEXT, **STR_KINDS}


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
def test_guard_reads_a_status_left_that_is_not_exactly_a_str_by_its_kind_and_refuses_nothing(make):
    got = caught(gate().guard, make(), "locked", None)
    assert got is None, repr(got)[:200]  # no change is declared from it
    assert CALLS == [], CALLS
    got = caught(any_gate().guard, make(), "locked", None)  # a change from any status applies
    assert isinstance(got, Refusal) and got.kind is RefusalKind.GUARD_FAILED, repr(got)[:200]
    assert got.detail == ("why",) and len(got.found) <= 4000
    assert CALLS == [], CALLS


@pytest.mark.parametrize("make", ALL.values(), ids=ALL)
def test_guard_refuses_a_status_to_that_is_not_exactly_a_str(make):
    got = caught(gate().guard, "open", make(), None)
    assert isinstance(got, Refusal), repr(got)[:200]
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert "the status to" in got.where and "not exactly a str" in got.found
    assert CALLS == [], CALLS


def test_guard_refuses_none_as_the_status_to():
    got = caught(gate().guard, "open", None, None)
    assert isinstance(got, Refusal) and "the status to" in got.where, repr(got)[:200]


@pytest.mark.parametrize("make", ALL.values(), ids=ALL)
def test_change_declares_no_change_to_a_status_that_is_not_exactly_a_str(make):
    for g in (gate(), any_gate()):
        got = caught(g.change, "open", make())
        assert got is None, repr(got)[:200]
    assert CALLS == [], CALLS


@pytest.mark.parametrize("make", NOT_TEXT.values(), ids=NOT_TEXT)
def test_change_matches_a_status_left_that_is_not_exactly_a_str_only_to_a_change_from_any_status(
    make,
):
    got = caught(gate().change, make(), "locked")
    assert got is None, repr(got)[:200]
    got = caught(any_gate().change, make(), "locked")
    assert getattr(got, "id", got) == "lock", got
    assert CALLS == [], CALLS


@pytest.mark.parametrize("make", NOT_TEXT.values(), ids=NOT_TEXT)
def test_decide_reads_a_status_left_that_is_not_exactly_a_str_as_guard_and_change_do(make):
    got = caught(lambda: gate().decide("lock", make(), "locked", role="keeper"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.UNDECLARED_MOVE, repr(got)[:200]
    assert len(got.found) <= 4000 and got.found.isprintable()
    assert CALLS == [], CALLS
    got = caught(lambda: any_gate().decide("lock", make(), "locked", role="keeper"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.GUARD_FAILED, repr(got)[:200]
    assert CALLS == [], CALLS


@pytest.mark.parametrize("make", ALL.values(), ids=ALL)
def test_decide_refuses_a_status_to_that_is_not_exactly_a_str(make):
    got = caught(lambda: any_gate().decide("lock", "open", make(), role="keeper"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, repr(got)[:200]
    assert "the status to" in got.where and CALLS == [], CALLS


def permissions() -> Permissions:
    ontology = ProcessOntology(
        roles=(Role("keeper", RoleKind.PERSON),),
        status_schemes=(StatusScheme(("doc",), ("open", "locked"), "open"),),
        actions=(Action("lock", Effect.STATUS, writes=("doc",), supports_trial=True),),
        admissibility=(AdmissibilityEntry("lock"),),
        permissions=(PermissionRule("keeper", "lock", from_status="open"),),
    )
    return Permissions(ontology)


@pytest.mark.parametrize("make", NOT_TEXT.values(), ids=NOT_TEXT)
def test_permissions_match_a_status_left_that_is_not_exactly_a_str_to_no_named_status(make):
    """As for a number at the first version: the rule for a status left `open` is in scope and does not match."""
    got = caught(lambda: permissions().check("keeper", "lock", status="locked", from_status=make()))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_PERMITTED, repr(got)[:200]
    assert CALLS == [], CALLS
    assert isinstance(
        permissions().check("keeper", "lock", status="locked", from_status=None), Permitted
    )
    assert isinstance(
        permissions().check("keeper", "lock", status="locked", from_status="open"), Permitted
    )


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


@pytest.mark.parametrize("right", ALL.values(), ids=ALL)
@pytest.mark.parametrize("left", ALL.values(), ids=ALL)
def test_every_pair_of_statuses_of_the_wrong_kind_is_judged_without_a_raise_or_a_method_run(
    left, right
):
    for g in (gate(), any_gate()):
        for got in (
            caught(g.change, left(), right()),
            caught(g.guard, left(), right(), None),
            caught(lambda g=g: g.decide("lock", left(), right(), role="keeper")),
        ):
            assert not isinstance(got, Exception), repr(got)[:200]
            if isinstance(got, Refusal):
                assert got.found.isprintable() and len(got.found) <= 4000
                assert got.kind is RefusalKind.DECLARATION_UNMET  # the status to is the wrong kind
    assert CALLS == [], CALLS


# ---- a status left of a str kind is read as the characters it holds


def named_gate() -> StatusGate:
    """A change declared by value (open to locked) with a guard that fails, and one from any status to `done`."""
    ontology = ProcessOntology(
        roles=(Role("keeper", RoleKind.PERSON),),
        status_schemes=(StatusScheme(("doc",), ("open", "locked", "done"), "open"),),
        status_changes=(
            StatusChange("lock", "open", "locked", "keeper", guard="g"),
            StatusChange("finish", ANY, "done", "keeper"),
        ),
        actions=(Action("lock", Effect.STATUS, writes=("doc",), supports_trial=True),),
        admissibility=(AdmissibilityEntry("lock"),),
    )
    guards = GuardRegistry(
        {"g": lambda subject: GuardVerdict(False, "found", "required", ("why",))}
    )
    return StatusGate(ontology, guards)


@pytest.mark.parametrize("make", STR_KINDS.values(), ids=STR_KINDS)
def test_change_matches_a_status_left_of_a_str_kind_by_the_characters_it_holds(make):
    got = caught(named_gate().change, make(), "locked")
    assert getattr(got, "id", got) == "lock", repr(got)[:200]
    got = caught(named_gate().change, make(), "done")
    assert getattr(got, "id", got) == "finish", repr(got)[:200]
    assert CALLS == [], CALLS


def test_change_declares_none_from_a_status_to_itself_by_value_or_through_a_str_kind():
    ontology = ProcessOntology(
        roles=(Role("keeper", RoleKind.PERSON),),
        status_schemes=(StatusScheme(("doc",), ("open", "locked"), "open"),),
        status_changes=(StatusChange("any", ANY, ANY, "keeper"),),
        actions=(Action("lock", Effect.STATUS, writes=("doc",), supports_trial=True),),
        admissibility=(AdmissibilityEntry("lock"),),
    )
    g = StatusGate(ontology)
    assert g.change("open", "open") is None
    assert g.change(None, "open").id == "any"
    for make in STR_KINDS.values():
        got = caught(g.change, make(), "open")
        assert got is None, repr(got)[:200]
    assert CALLS == [], CALLS


@pytest.mark.parametrize("make", STR_KINDS.values(), ids=STR_KINDS)
def test_guard_and_decide_judge_a_status_left_of_a_str_kind_as_the_text_it_holds(make):
    got = caught(named_gate().guard, make(), "locked", None)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.GUARD_FAILED, repr(got)[:200]
    assert got.detail == ("why",) and got.found.isprintable() and len(got.where) <= 4000
    got = caught(lambda: named_gate().decide("lock", make(), "locked", role="keeper"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.GUARD_FAILED, repr(got)[:200]
    got = caught(lambda: named_gate().decide("lock", make(), "done", role="keeper"))
    assert not isinstance(got, Refusal | Exception), repr(got)[:200]  # `finish`, from any status
    assert CALLS == [], CALLS


def with_rules(*rules: PermissionRule) -> Permissions:
    ontology = ProcessOntology(
        roles=(Role("keeper", RoleKind.PERSON),),
        status_schemes=(StatusScheme(("doc",), ("open", "locked"), "open"),),
        actions=(Action("lock", Effect.STATUS, writes=("doc",), supports_trial=True),),
        admissibility=(AdmissibilityEntry("lock"),),
        permissions=rules,
    )
    return Permissions(ontology)


@pytest.mark.parametrize("make", STR_KINDS.values(), ids=STR_KINDS)
def test_a_deny_rule_for_a_status_left_applies_to_one_of_a_str_kind(make):
    perm = with_rules(PermissionRule("keeper", "lock", allow=False, from_status="open"))
    got = caught(lambda: perm.check("keeper", "lock", status="locked", from_status=make()))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_PERMITTED, repr(got)[:200]
    assert got.cause == "deny" and CALLS == [], (got.cause, CALLS)


@pytest.mark.parametrize("make", STR_KINDS.values(), ids=STR_KINDS)
def test_an_allow_rule_for_a_status_left_permits_one_of_a_str_kind(make):
    perm = with_rules(PermissionRule("keeper", "lock", from_status="open"))
    got = caught(lambda: perm.check("keeper", "lock", status="locked", from_status=make()))
    assert isinstance(got, Permitted), repr(got)[:200]
    assert CALLS == [], CALLS
