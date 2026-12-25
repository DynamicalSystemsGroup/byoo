"""A status that is not exactly a `str` (or none, where none is meant) is refused, not judged.

A status is a declared name (AX-4, RR-12 to RR-17). Admissibility, permission, the status gate and the step used to
compare a status by `==` and to ask at it whatever it was, so a record that held a list, a number, a mapping or a
value of the author's own kind was admitted or refused by a comparison that means nothing. Now each entry refuses it
once, with a typed refusal (`DECLARATION_UNMET`, the refusal for a request or a declaration that does not meet what
the base needs) whose found part shows the value as the formatter shows any value (`shown_repr`: no method of it
runs, one printable bounded line) and says it is not exactly a `str`. None stays the status of a record that has
none, and a text of any characters (the empty one included) stays a status.

The entries: `Admissibility.check(status=...)`, `Permissions.check(status=...)`, `StatusGate.decide(to)`, and the
step: the status a named record holds in the state (`trial` and `land`),
and the status a status-change request asks to move to. The step asks once, before any judging, and names the
record. A status left (`from_status` of a permission, `current` of the gate) is not refused: it is read by its kind
alone, names no status, and only what is declared for any status left applies to it, as at the first version of
the base (`test_gate_status_kinds.py`). An object whose own `__hash__`, `__eq__` or `__repr__` raises is the author's own hostile code and stays out.
"""

from __future__ import annotations

import enum
import json
import os
import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest
from support.hostile import impostor

from byoo.process import (
    Action,
    Admissibility,
    AdmissibilityEntry,
    Admission,
    Effect,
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
    permission,
)
from byoo.process import status as status_module
from byoo.process.refusal import NO_STATUS, read_status, status_kind_refusal
from byoo.shown import TEXT_BOUND, shown_repr
from byoo.step import InMemoryTrialPort, Request, Step, Trial
from byoo.step import state as state_module
from byoo.step import step as step_module

BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
LIMIT_S = 10
SUPPORT = str(Path(__file__).resolve().parent.parent / "support")
CALLS: list[str] = []


class Probe:
    """A value that is no text and records every method of it that runs (the test says none did)."""

    def __repr__(self):
        CALLS.append("__repr__")
        return "probe"

    def __str__(self):
        CALLS.append("__str__")
        return "probe"

    def __format__(self, spec):
        CALLS.append("__format__")
        return "probe"

    def __hash__(self):
        CALLS.append("__hash__")
        return 1

    def __eq__(self, other):
        CALLS.append("__eq__")
        return False

    def __bool__(self):
        CALLS.append("__bool__")
        return True

    def __len__(self):
        CALLS.append("__len__")
        return 1

    def __iter__(self):
        CALLS.append("__iter__")
        return iter(())


class Colour(enum.Enum):
    RED = "open"


LOCAL = {  # this file's own values; `support.hostile` builds the others, from the text of a status
    "bytes": lambda: b"open",
    "a list": lambda: ["open"],
    "a tuple": lambda: ("open", "locked"),
    "a dict": lambda: {"open": 1},
    "a set": lambda: {"open"},
    "a frozenset": lambda: frozenset({"open"}),
    "an enum member": lambda: Colour.RED,
    "a probe": lambda: Probe(),
}
NOT_TEXT = {
    name: LOCAL.get(name, lambda name=name: impostor(name, "open"))
    for name in (
        *("an int", "a float", "nan", "bytes", "a list", "a tuple", "a dict", "a set"),
        *("a frozenset", "an enum member", "a subclass of str", "a member of a str enum"),
        *("a probe", "a long list", "a bool", "long bytes"),
    )
}
# each entry is tried with one of them (a str subclass, which a check by `isinstance` would let pass); every one is
# tried at the shared rules every entry asks (`status_kind_refusal`, `read_status`)
KEPT = {"a subclass of str": NOT_TEXT["a subclass of str"]}
# a status left is read, not refused: its entries are tried with a value of no str kind that writes any method run
KEPT_LEFT = {"a probe": NOT_TEXT["a probe"]}
TEXTS = {
    "a text": "open",
    "the empty text": "",
    "text with a newline": "a\nb",
    "long text": "x" * 5000,
}


def lines_ok(refusal: Refusal) -> None:
    for part in (refusal.found, refusal.where, refusal.required):
        assert isinstance(part, str) and len(part) <= TEXT_BOUND, len(part)
        assert not any(
            unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") or c in BIDI for c in part
        ), part[:100]


def refused_status(got, value, where: str, runs_ok: bool = False) -> None:
    """`got` is the refusal of a status that is no text: the kind the base uses for a declaration it cannot meet,
    the value shown as the formatter shows it, in one bounded line, and no method of it run (`runs_ok`: not
    asked, for the step, whose state's version is written out with the `repr` of a content JSON cannot hold)."""
    assert isinstance(got, Refusal), repr(got)[:300]
    assert got.kind is RefusalKind.DECLARATION_UNMET, got.kind
    lines_ok(got)
    assert shown_repr(value) in got.found, (got.found[:200], shown_repr(value)[:80])
    assert "not exactly a str" in got.found, got.found[:200]
    assert where in got.where, got.where
    assert "exactly a str" in got.required, got.required
    assert runs_ok or CALLS == [], CALLS


def caught(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


# ---- the ontology


def ontology(**over) -> ProcessOntology:
    fields = {
        "roles": (Role("keeper", RoleKind.PERSON), Role("p", RoleKind.PERSON)),
        "status_schemes": (StatusScheme(("doc",), ("open", "locked"), "open"),),
        "status_changes": (StatusChange("lock", "open", "locked", "keeper"),),
        "actions": (
            Action("edit", Effect.RECORD, writes=("doc",), supports_trial=True),
            Action("lock", Effect.STATUS, writes=("doc",), supports_trial=True),
        ),
        "admissibility": (
            AdmissibilityEntry("edit", status="open"),
            AdmissibilityEntry("lock", status="open"),
        ),
        "permissions": (PermissionRule("keeper", "edit", status="open"),),
    }
    fields.update(over)
    return ProcessOntology(**fields)


def step_over(records: dict, **kw) -> Step:
    return Step(
        ontology(),
        InMemoryTrialPort(stage="", records=records),
        operations={"edit": lambda c, p: None, "lock": lambda c, p: None},
        **kw,
    )


def edit(*names: str, **params) -> Request:
    body = {"records": list(names), **params} if len(names) != 1 else {"record": names[0], **params}
    return Request("edit", "Ann", "keeper", {}, body)


@pytest.fixture(autouse=True)
def clean():
    del CALLS[:]
    yield
    del CALLS[:]


# ---- admissibility


def is_str_kind(value) -> bool:
    return issubclass(type(value), str)


@pytest.mark.parametrize("make", NOT_TEXT.values(), ids=NOT_TEXT)
def test_admissibility_reads_the_status_it_is_asked_at_by_its_kind(make):
    """The status of the record admissibility is asked at is read as a status left: a str kind as the characters it
    holds (`open` is admitted), any other kind names no status (no entry names it), and no method of it runs."""
    value = make()
    got = caught(Admissibility(ontology()).check, "edit", status=value)
    if is_str_kind(value):
        assert isinstance(got, Admission), repr(got)[:200]
    else:
        assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_ADMISSIBLE, repr(got)[:200]
        lines_ok(got)
    assert CALLS == [], CALLS


@pytest.mark.parametrize("make", NOT_TEXT.values(), ids=NOT_TEXT)
def test_admissibility_reads_it_so_with_a_stage_asked_and_for_an_action_with_no_entry(make):
    value = make()
    adm = Admissibility(ontology())
    for got in (
        caught(adm.check, "edit", stage="s", status=value),
        caught(adm.check, "lock", status=value),
    ):
        if is_str_kind(value):
            assert isinstance(got, Admission), repr(got)[:200]
        else:
            assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_ADMISSIBLE
    assert CALLS == [], CALLS


class DoneText(str):
    """A text of a subclass whose equality is its own (it says it ran)."""

    def __eq__(self, other):
        CALLS.append("__eq__")
        raise RuntimeError("the equality of a status ran")

    __hash__ = str.__hash__


DoneNamed = enum.StrEnum("DoneNamed", {"DONE": "done"})


@pytest.mark.parametrize("make", NOT_TEXT.values(), ids=NOT_TEXT)
def test_an_entry_that_refuses_at_done_does_not_refuse_a_status_that_names_none(make):
    value = make()
    refusing = ontology(admissibility=(AdmissibilityEntry("edit", status="done", admit=False),))
    got = caught(Admissibility(refusing).check, "edit", status=value)
    assert isinstance(got, Admission), repr(got)[:200]  # none of them is `done`
    assert CALLS == [], CALLS


@pytest.mark.parametrize(
    "make", [lambda: DoneText("done"), lambda: DoneNamed.DONE], ids=["subclass", "str enum"]
)
def test_an_entry_that_refuses_at_done_refuses_a_status_of_a_str_kind_holding_done(make):
    refusing = ontology(admissibility=(AdmissibilityEntry("edit", status="done", admit=False),))
    got = caught(Admissibility(refusing).check, "edit", status=make())
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_ADMISSIBLE, repr(got)[:200]
    assert CALLS == [], CALLS


@pytest.mark.parametrize("text", TEXTS.values(), ids=TEXTS)
def test_admissibility_judges_a_text_as_before(text):
    got = caught(Admissibility(ontology()).check, "edit", status=text)
    assert isinstance(got, (Admission, Refusal)), repr(got)[:200]
    if isinstance(got, Refusal):
        assert got.kind is RefusalKind.NOT_ADMISSIBLE


def test_admissibility_asked_at_none_is_not_asked_at_a_status():
    assert isinstance(Admissibility(ontology()).check("edit"), Admission)
    assert isinstance(Admissibility(ontology()).check("edit", status=None), Admission)
    assert isinstance(Admissibility(ontology()).check("edit", status="open"), Admission)


def test_an_always_admissible_action_is_admitted_whatever_the_status():
    """PC-16: the action is admitted without consulting the table: the kind of the status is not asked."""
    adm = Admissibility(ontology(always_admissible=frozenset({"edit"})))
    assert isinstance(adm.check("edit", status=["x"]), Admission)


# ---- permissions


@pytest.mark.parametrize("make", KEPT.values(), ids=KEPT)
def test_permissions_refuse_a_status_that_is_not_exactly_a_str(make):
    value = make()
    got = caught(Permissions(ontology()).check, "keeper", "edit", status=value)
    refused_status(got, value, "the status asked")


@pytest.mark.parametrize("make", KEPT_LEFT.values(), ids=KEPT_LEFT)
def test_permissions_read_a_status_left_that_is_not_exactly_a_str_by_its_kind(make):
    value = make()
    got = caught(Permissions(ontology()).check, "keeper", "edit", from_status=value)
    assert isinstance(got, Permitted), repr(got)[:200]
    assert CALLS == [], CALLS


@pytest.mark.parametrize("text", TEXTS.values(), ids=TEXTS)
def test_permissions_judge_a_text_and_none_as_before(text):
    perm = Permissions(ontology())
    for got in (
        caught(perm.check, "keeper", "edit", status=text, from_status=text),
        caught(perm.check, "keeper", "edit", status=None, from_status=None),
        caught(perm.check, "keeper", "edit"),
    ):
        assert isinstance(got, (Permitted, Refusal)), repr(got)[:200]
        if isinstance(got, Refusal):
            assert got.kind is RefusalKind.NOT_PERMITTED


# ---- the status gate


@pytest.mark.parametrize("make", KEPT_LEFT.values(), ids=KEPT_LEFT)
def test_the_gate_reads_a_status_left_that_is_not_exactly_a_str_by_its_kind(make):
    value = make()
    got = caught(StatusGate(ontology()).decide, "lock", value, "locked", role="keeper")
    if issubclass(
        type(value), str
    ):  # a str kind is the characters it holds: `open` to `locked` is declared
        assert not isinstance(got, Refusal | Exception), repr(got)[:200]
    else:
        assert isinstance(got, Refusal) and got.kind is RefusalKind.UNDECLARED_MOVE, repr(got)[:200]
        lines_ok(got)
    assert CALLS == [], CALLS


@pytest.mark.parametrize("make", KEPT.values(), ids=KEPT)
def test_the_gate_refuses_a_status_to_that_is_not_exactly_a_str(make):
    value = make()
    got = caught(StatusGate(ontology()).decide, "lock", "open", value, role="keeper")
    refused_status(got, value, "the status to")


def test_the_gate_refuses_a_status_to_that_is_none_where_the_status_left_may_be():
    gate = StatusGate(ontology())
    got = gate.decide("lock", "open", None, role="keeper")
    refused_status(got, None, "the status to")


def test_the_gate_judges_texts_and_a_record_with_no_status_as_before():
    gate = StatusGate(ontology())
    assert not isinstance(gate.decide("lock", "open", "locked", role="keeper"), Refusal)
    undeclared = gate.decide("lock", None, "locked", role="keeper")
    assert isinstance(undeclared, Refusal) and undeclared.kind is RefusalKind.UNDECLARED_MOVE


# ---- the step


@pytest.mark.parametrize("make", KEPT.values(), ids=KEPT)
@pytest.mark.parametrize("entry", ["trial", "land"])
def test_the_step_refuses_a_record_whose_status_is_not_exactly_a_str_and_names_the_record(
    make, entry
):
    value = make()
    del CALLS[:]
    step = step_over({"a": {"type": "doc", "status": value}})
    del CALLS[:]
    got = caught(getattr(step, entry), edit("a"))
    refused_status(got, value, "record `a`", runs_ok=True)


def test_the_step_refuses_a_list_that_is_long_without_scanning_for_its_equal():
    value = [0] * 100_000
    step = step_over({"a": {"type": "doc", "status": value}})
    got = caught(step.trial, edit("a"))
    refused_status(got, value, "record `a`")


def test_the_step_names_the_first_record_that_holds_such_a_status():
    records = {
        "a": {"type": "doc", "status": "open"},
        "b": {"type": "doc", "status": ["open"]},
        "c": {"type": "doc", "status": {"open": 1}},
    }
    got = caught(step_over(records).trial, edit("a", "b", "c"))
    refused_status(got, ["open"], "record `b`")
    assert "`c`" not in got.where


def test_the_step_refuses_it_before_it_asks_whether_the_action_is_admitted():
    """The record's status is judged first: a trial of an action no entry admits at it is refused for its kind."""
    step = Step(
        ontology(admissibility=(AdmissibilityEntry("edit", status="locked"),)),
        InMemoryTrialPort(stage="", records={"a": {"type": "doc", "status": ["open"]}}),
        operations={"edit": lambda c, p: None},
    )
    got = caught(step.trial, edit("a"))
    refused_status(got, ["open"], "record `a`")


@pytest.mark.parametrize("status", [None, "open", ""], ids=["none", "a text", "the empty text"])
def test_the_step_judges_none_and_a_text_status_as_before(status):
    record = {"type": "doc"} if status is None else {"type": "doc", "status": status}
    got = caught(step_over({"a": record}).trial, edit("a"))
    assert isinstance(got, (Trial, Refusal)), repr(got)[:200]
    if isinstance(got, Refusal):
        assert got.kind is not RefusalKind.DECLARATION_UNMET or "status" not in got.found


def test_the_step_refuses_a_record_of_a_type_that_names_its_own_status_field():
    ont = ontology(
        status_schemes=(StatusScheme(("doc",), ("open", "locked"), "open", None, "state"),)
    )
    step = Step(
        ont,
        InMemoryTrialPort(
            stage="",
            records={"a": {"type": "doc", "state": ["open"]}},
            status_fields=ont.status_fields(),
        ),
        operations={"edit": lambda c, p: None},
    )
    got = caught(step.trial, edit("a"))
    refused_status(got, ["open"], "record `a`")


# a str subclass given as a parameter is copied as its text first, so this entry is tried with a list
@pytest.mark.parametrize("make", [NOT_TEXT["a list"]], ids=["a list"])
def test_the_step_refuses_a_status_change_to_a_status_that_is_not_exactly_a_str(make):
    value = make()
    step = step_over({"a": {"type": "doc", "status": "open"}})
    del CALLS[:]
    request = Request("lock", "Ann", "keeper", {}, {"record": "a", "to": value})
    got = caught(step.trial, request)
    if isinstance(
        value, Probe
    ):  # a parameter is copied to plain data first: the request itself is refused
        assert isinstance(got, Refusal), repr(got)[:200]
        assert got.kind is RefusalKind.DECLARATION_UNMET and CALLS == []
    else:
        assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, repr(got)[
            :300
        ]
        assert shown_repr(value) in got.found and "not exactly a str" in got.found, got.found[:200]
        lines_ok(got)


@pytest.mark.parametrize("make", NOT_TEXT.values(), ids=NOT_TEXT)
def test_the_shared_rules_refuse_every_status_that_is_not_exactly_a_str_and_read_it_by_its_kind(
    make,
):
    value = make()
    refused_status(status_kind_refusal(value, "the status asked"), value, "the status asked")
    left = read_status(value)
    assert left == str.__str__(value) if is_str_kind(value) else left is NO_STATUS
    assert CALLS == [], CALLS


# ---- each entry asks the shared rule (`status_kind_refusal`, `read_status`), never a check of its own


def change_to(value):
    return Request("lock", "Ann", "keeper", {}, {"record": "a", "to": value})


ROUTES = {  # an entry: the module it reads the rule from, the rule, the value kept for it, and the call
    "permissions, the status asked": (
        permission,
        "status_kind_refusal",
        "a subclass of str",
        lambda v: Permissions(ontology()).check("keeper", "edit", status=v),
    ),
    "permissions, the status left": (
        permission,
        "read_status",
        "a subclass of str",
        lambda v: Permissions(ontology()).check("keeper", "edit", from_status=v),
    ),
    "the gate, the status to": (
        status_module,
        "status_kind_refusal",
        "a subclass of str",
        lambda v: StatusGate(ontology()).decide("lock", "open", v, role="keeper"),
    ),
    "the gate, the status left": (
        status_module,
        "read_status",
        "a subclass of str",
        lambda v: StatusGate(ontology()).decide("lock", v, "locked", role="keeper"),
    ),
    "the step, a status of a str kind": (
        state_module,
        "status_kind_refusal",
        "a subclass of str",
        lambda v: step_over({"a": {"type": "doc", "status": v}}).trial(edit("a")),
    ),
    "the step, a status of another kind": (
        step_module,
        "status_kind_refusal",
        "a list",
        lambda v: step_over({"a": {"type": "doc", "status": v}}).trial(edit("a")),
    ),
    "the step, the status a change moves to": (
        status_module,
        "status_kind_refusal",
        "a list",
        lambda v: step_over({"a": {"type": "doc", "status": "open"}}).trial(change_to(v)),
    ),
}


@pytest.mark.parametrize("route", ROUTES)
def test_each_entry_asks_the_shared_rule_of_the_status(route, monkeypatch):
    module, rule, kept, call = ROUTES[route]
    value = NOT_TEXT[kept]()
    seen = []
    real = getattr(module, rule)

    def spy(v, *args, **kwargs):
        seen.append(v)
        return real(v, *args, **kwargs)

    monkeypatch.setattr(module, rule, spy)
    caught(call, value)
    assert any(type(v) is type(value) and v == value for v in seen), (route, seen[:3])


# ---- time and size


def test_a_trial_naming_100000_records_of_list_statuses_is_refused_in_time():
    body = """
import json, os, sys, threading, time
from budgets import CHILD_CEILING
from own_peak import own_peak_bytes
def _guard():
    while True:
        if own_peak_bytes() > CHILD_CEILING:
            os._exit(97)
        time.sleep(0.05)
threading.Thread(target=_guard, daemon=True).start()
from byoo.process import *
from byoo.step import InMemoryTrialPort, Request, Step
ONT = ProcessOntology(
    roles=(Role("p", RoleKind.PERSON),),
    status_schemes=(StatusScheme(("doc",), ("open", "locked"), "open"),),
    actions=(Action("pair", Effect.RECORD, writes=("doc",), supports_trial=True),),
    admissibility=(AdmissibilityEntry("pair"),),
)
recs = {f"r{i}": {"type": "doc", "status": [i]} for i in range(100000)}
step = Step(ONT, InMemoryTrialPort(stage="", records=recs), operations={"pair": lambda c, p: None})
t0 = time.perf_counter()
got = step.trial(Request("pair", "Ann", "p", {}, {"records": list(recs)}))
dt = time.perf_counter() - t0
print(json.dumps({"dt": dt, "kind": str(getattr(got, "kind", type(got).__name__)), "found": getattr(got, "found", "")}))
"""
    try:
        done = subprocess.run(
            [sys.executable, "-c", body],
            check=False,
            capture_output=True,
            text=True,
            timeout=LIMIT_S,
            env={**os.environ, "PYTHONPATH": SUPPORT},
        )
    except subprocess.TimeoutExpired:
        pytest.fail(f"the case did not finish in {LIMIT_S} s (the child was killed)")
    assert done.returncode != 97, "the case grew past 1 GB"
    assert done.returncode == 0, done.stderr[-1500:]
    got = json.loads(done.stdout.strip().splitlines()[-1])
    assert got["kind"] == "declaration-unmet" and "not exactly a str" in got["found"], got
    assert got["dt"] < 5.0, got
