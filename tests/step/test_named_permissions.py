"""MX-3, PC-22: permissions are asked at the status of every record a request names; PC-30's two causes.

The helper may pair `open` docs and is denied at `held` ones. A request naming an `open` doc first and a
`held` doc second is refused `NOT_PERMITTED` at the second's status, on a trial and on a landing; naming
only the first passes. The causes of `PLAN_WITHOUT_PERSON` are pinned: `no-trial` for a landing with no
trial, `not-a-person` for a machine's second act on a trial.
"""

import pytest

from byoo.process import (
    Action,
    AdmissibilityEntry,
    Effect,
    PermissionRule,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
    StatusScheme,
)
from byoo.step import InMemoryTrialPort, Landing, Request, Step, Trial

ONTOLOGY = ProcessOntology(
    roles=(Role("lead", RoleKind.PERSON), Role("helper", RoleKind.MACHINE)),
    status_schemes=(StatusScheme(("doc",), ("open", "held"), "open"),),
    actions=(
        Action("pair", Effect.RECORD, writes=("doc",), supports_trial=True),
        Action("batch", Effect.RECORD, writes=("doc",), supports_trial=True, trial_default=True),
    ),
    admissibility=(AdmissibilityEntry("pair"), AdmissibilityEntry("batch")),
    permissions=(
        PermissionRule(
            "helper", "pair", allow=False, reason="a held doc is the lead's", status="held"
        ),
    ),
)


def _mark(copy, params):
    names = [params["record"]] if "record" in params else list(params["records"])
    for name in names:
        copy.records[name]["mark"] = True


def make():
    port = InMemoryTrialPort(
        stage="",
        records={"a": {"type": "doc", "status": "open"}, "b": {"type": "doc", "status": "held"}},
    )
    return Step(ONTOLOGY, port, operations={"pair": _mark, "batch": _mark}), port


@pytest.mark.parametrize("act", ["trial", "land"])
def test_the_role_is_denied_at_the_second_named_record_s_status(act):
    step, port = make()
    got = getattr(step, act)(Request("pair", "h-1", "helper", {}, {"records": ("a", "b")}))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_PERMITTED, got
    assert "held" in got.where
    assert not any("mark" in r for r in port.records.values())


@pytest.mark.parametrize("act", ["trial", "land"])
def test_the_first_record_alone_is_permitted(act):
    step, _ = make()
    got = getattr(step, act)(Request("pair", "h-1", "helper", {}, {"records": ("a",)}))
    assert isinstance(got, Trial | Landing), got


def test_a_landing_with_no_trial_of_a_trial_default_action_is_refused_no_trial():
    step, port = make()
    got = step.land(Request("batch", "Lee", "lead", {}, {"record": "a"}))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.PLAN_WITHOUT_PERSON
    assert got.cause == "no-trial"
    assert "mark" not in port.records["a"]


@pytest.mark.parametrize("role", ["helper", "stranger"])
def test_a_second_act_by_a_role_that_is_not_a_person_is_refused_not_a_person(role):
    step, port = make()
    trial = step.trial(Request("batch", "Lee", "lead", {}, {"record": "a"}))
    assert isinstance(trial, Trial)
    got = step.land(Request("batch", "x", role, {}, {"record": "a"}), trial)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.PLAN_WITHOUT_PERSON
    assert got.cause == "not-a-person"
    assert "mark" not in port.records["a"]
    assert isinstance(
        step.land(Request("batch", "Lee", "lead", {}, {"record": "a"}), trial), Landing
    )
