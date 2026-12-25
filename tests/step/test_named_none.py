"""MX-3: every named record is asked at its own status, and a record with no status is asked at None.

A record that exists with no status and a record the state does not hold both have the status None (the
in-memory port does not tell them apart: `TrialCopy.status_of` answers None for both). The table below
admits `pair` at stage `s` only for an `open` record; asked at stage `s` with no status, the entry at stage
`t` is the one in scope, so the request is refused (`NO_ENTRY`). A request naming an `open` record and a
record with no status is therefore refused for the second, whatever the first's status: the None is not
dropped because another named record has a status.
"""

import pytest

from byoo.process import (
    Action,
    AdmissibilityCause,
    AdmissibilityEntry,
    Effect,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
)
from byoo.step import InMemoryTrialPort, Landing, Request, Step, Trial

ONTOLOGY = ProcessOntology(
    roles=(Role("lead", RoleKind.PERSON),),
    stages=("s", "t"),
    actions=(Action("pair", Effect.RECORD, writes=("doc",), supports_trial=True),),
    admissibility=(
        AdmissibilityEntry("pair", stage="s", status="open"),
        AdmissibilityEntry("pair", stage="t"),
    ),
)


def _mark(copy, params):
    for name in params["records"]:
        copy.records.setdefault(name, {"type": "doc"})["mark"] = True


def make():
    port = InMemoryTrialPort(
        stage="s",
        records={"a": {"type": "doc", "status": "open"}, "n": {"type": "doc"}},
    )
    return Step(ONTOLOGY, port, operations={"pair": _mark}), port


@pytest.mark.parametrize("act", ["trial", "land"])
@pytest.mark.parametrize("second", ["n", "absent"], ids=["no-status", "not-in-state"])
def test_a_named_record_with_no_status_is_asked_at_none_and_refused(act, second):
    step, port = make()
    got = getattr(step, act)(Request("pair", "Lee", "lead", {}, {"records": ("a", second)}))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_ADMISSIBLE, got
    assert got.cause is AdmissibilityCause.NO_ENTRY
    assert "mark" not in port.records["a"]


@pytest.mark.parametrize("act", ["trial", "land"])
def test_the_open_record_alone_is_admitted(act):
    step, _ = make()
    got = getattr(step, act)(Request("pair", "Lee", "lead", {}, {"records": ("a",)}))
    assert isinstance(got, Trial | Landing), got


@pytest.mark.parametrize("act", ["trial", "land"])
def test_the_order_of_the_named_records_does_not_matter(act):
    step, _ = make()
    got = getattr(step, act)(Request("pair", "Lee", "lead", {}, {"records": ("n", "a")}))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_ADMISSIBLE
