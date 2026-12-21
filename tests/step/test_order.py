"""The order of the step's checks, and that the first refusal in that order is the one returned.

A trial: resolve, admit (admissibility, permission, guard), the trial's own support, the trial (record types
written), the judgement (DC-16). A landing: resolve, admit; then (1) for a trial-by-default action, a
person's act on a trial of it (`PLAN_WITHOUT_PERSON`); (2) the declaration: attachments (`DECLARATION_UNMET`,
or `MACHINE_DECIDES_PERSON` for an attestation from a machine role, or `ACTOR_MISSING` for one with no
identity), then the record types written (`DECLARATION_UNMET`); (3) that the state is unchanged since the
trial (`STATE_CHANGED`, the step's own kind, PC-31); then the judgement of the trial copy (DC-16); then
everything is applied at once.

One test per adjacent pair: a request that breaks both checks of the pair gets the earlier one's refusal,
and nothing changes.
"""

from step_kit import book, fingerprint, make, req, shelf_findings

from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attachment,
    Effect,
    PermissionRule,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
)
from byoo.step import (
    DomainRefusalKind,
    InMemoryTrialPort,
    Landing,
    Request,
    Step,
    StepRefusalKind,
    WholeJudge,
)

UNTITLED = {"b9": book(title=None)}


def refused(got, kind, cause=None):
    assert isinstance(got, Refusal), got
    assert got.kind == kind, got
    if cause is not None:
        assert got.cause == cause, got
    return got


# ---- a trial --------------------------------------------------------------------------------------------


def test_trial_admit_before_the_trial_support():
    """`stray` does not support a trial; the helper may not `drop`: make the helper ask a trial of an action
    that is both unsupported and denied."""
    onto = ProcessOntology(
        roles=(Role("helper", RoleKind.MACHINE),),
        actions=(Action("act", Effect.RECORD, writes=("t",)),),
        admissibility=(AdmissibilityEntry("act"),),
        permissions=(PermissionRule("helper", "act", allow=False, reason="no"),),
    )
    step = Step(
        onto, InMemoryTrialPort(stage="", records={}), operations={"act": lambda c, p: None}
    )
    refused(step.trial(Request("act", "h", "helper")), RefusalKind.NOT_PERMITTED)


def test_trial_support_before_the_written_types():
    step, _ = make({"x": {"type": "other"}})
    # `stray` does not support a trial and writes an undeclared type
    refused(
        step.trial(req("stray", record="x")), RefusalKind.DECLARATION_UNMET, "trial-unsupported"
    )


def test_trial_written_types_before_the_judgement():
    step, _ = make()
    got = step.trial(req("put", books={"b8": {"type": "other"}, **UNTITLED}))
    refused(got, RefusalKind.DECLARATION_UNMET, "write-undeclared")


# ---- a landing ------------------------------------------------------------------------------------------


def test_land_admit_before_the_second_act():
    """The helper may not `drop`, and a trial-by-default action needs a person: `bulk` is admitted for all,
    so build the pair on an ontology where the trial-by-default action is also denied to the helper."""
    onto = ProcessOntology(
        roles=(Role("helper", RoleKind.MACHINE),),
        actions=(
            Action("act", Effect.RECORD, writes=("t",), supports_trial=True, trial_default=True),
        ),
        admissibility=(AdmissibilityEntry("act"),),
        permissions=(PermissionRule("helper", "act", allow=False, reason="no"),),
    )
    step = Step(
        onto, InMemoryTrialPort(stage="", records={}), operations={"act": lambda c, p: None}
    )
    refused(step.land(Request("act", "h", "helper")), RefusalKind.NOT_PERMITTED)


def test_land_second_act_before_the_declaration():
    step, port = make()
    before = fingerprint(step, port)
    # no trial, and no stamp: the second act is checked first
    refused(step.land(req("bulk", books={"b3": book("Three")})), RefusalKind.PLAN_WITHOUT_PERSON)
    # a trial, a machine's second act, and the stamp from a machine: the second act still first
    trial = step.trial(req("bulk", books={"b3": book("Three")}))
    got = step.land(
        req(
            "bulk",
            actor="bot",
            role="helper",
            attachments={"stamp": "s"},
            books={"b3": book("Three")},
        ),
        trial,
    )
    refused(got, RefusalKind.PLAN_WITHOUT_PERSON)
    assert fingerprint(step, port) == before


def test_land_a_trial_of_another_request_is_no_second_act_on_this_one():
    step, _ = make()
    trial = step.trial(req("bulk", books={"b3": book("Three")}))
    got = step.land(req("bulk", attachments={"stamp": "s"}, books={"b4": book("Four")}), trial)
    refused(got, RefusalKind.PLAN_WITHOUT_PERSON)


def test_land_attachments_before_the_written_types():
    onto = ProcessOntology(
        roles=(Role("p", RoleKind.PERSON),),
        actions=(Action("act", Effect.RECORD, writes=("t",), attachments=(Attachment("a"),)),),
        admissibility=(AdmissibilityEntry("act"),),
    )

    def act(copy, params):
        copy.records["x"] = {"type": "other"}

    step = Step(onto, InMemoryTrialPort(stage="", records={}), operations={"act": act})
    refused(
        step.land(Request("act", "p1", "p")), RefusalKind.DECLARATION_UNMET, "attachment-missing"
    )
    refused(
        step.land(Request("act", "p1", "p", {"a": "x"})),
        RefusalKind.DECLARATION_UNMET,
        "write-undeclared",
    )


def test_land_written_types_before_the_unchanged_state():
    onto = ProcessOntology(
        roles=(Role("p", RoleKind.PERSON),),
        actions=(
            Action("act", Effect.RECORD, writes=("t",), supports_trial=True, trial_default=True),
        ),
        admissibility=(AdmissibilityEntry("act"),),
    )

    def act(copy, params):
        copy.records["x"] = {"type": params.get("type", "t")}

    port = InMemoryTrialPort(stage="", records={})
    step = Step(onto, port, operations={"act": act})
    trial = step.trial(Request("act", "p1", "p", {}, {}))
    # the state changes after the trial so that the step, re-running the operation on the state as it is
    # now, finds a record of an undeclared type altered
    port.records["x"] = {"type": "other"}
    got = step.land(Request("act", "p1", "p", {}, {}), trial)
    refused(got, RefusalKind.DECLARATION_UNMET, "write-undeclared")


def test_land_unchanged_state_before_the_judgement():
    """The operation copies the title of `src` onto a new book `x`. After the trial, `src` loses its title,
    so the landing is both on a changed state and would introduce a hard finding on `x`."""
    onto = ProcessOntology(
        roles=(Role("p", RoleKind.PERSON),),
        actions=(
            Action("act", Effect.RECORD, writes=("book",), supports_trial=True, trial_default=True),
        ),
        admissibility=(AdmissibilityEntry("act"),),
    )

    def act(copy, params):
        copy.records["x"] = {"type": "book", "colour": "red", "title": copy.records["src"]["title"]}

    port = InMemoryTrialPort(stage="", records={"src": book("Source")})
    step = Step(onto, port, operations={"act": act}, judge=WholeJudge(shelf_findings))
    trial = step.trial(Request("act", "p1", "p"))
    assert not isinstance(trial, Refusal)
    port.records["src"]["title"] = ""
    before = fingerprint(step, port)
    refused(
        step.land(Request("act", "p1", "p"), trial),
        StepRefusalKind.STATE_CHANGED,
    )
    assert fingerprint(step, port) == before
    fresh = step.trial(Request("act", "p1", "p"))
    assert fresh.kind is DomainRefusalKind.NOT_IN_STATE_SPACE


def test_land_the_judgement_before_anything_is_applied():
    step, port = make()
    before = fingerprint(step, port)
    got = step.land(req("put", attachments={"note": "n"}, books=UNTITLED))
    assert got.kind is DomainRefusalKind.NOT_IN_STATE_SPACE
    assert fingerprint(step, port) == before


def test_land_everything_passes_and_lands_at_once():
    step, port = make()
    trial = step.trial(req("bulk", books={"b9": book("Nine")}))
    got = step.land(req("bulk", attachments={"stamp": "s"}, books={"b9": book("Nine")}), trial)
    assert isinstance(got, Landing)
    assert port.records["b9"] == book("Nine")
    assert [r.name for r in step.process_records()] == ["stamp"]
    assert len(step.trajectory()) == 1


def test_land_an_attestation_from_a_machine_is_its_own_kind_and_comes_with_the_declaration():
    step, _ = make()
    got = step.land(req("signed", actor="bot", role="helper", attachments={"stamp": "s"}, books={}))
    refused(got, RefusalKind.MACHINE_DECIDES_PERSON)
