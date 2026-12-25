"""WP6b-2 R-4 (B1): byoo's agentic process, declared in the process contract (`agentic_entry.process`).

Check 1 of assembly (the process half, the names, the tiers and the attributes) accepts the entry. One action
requires a justification and a log entry, and lands both; one requires a person's attestation, which a machine
role cannot give. An action lands from the initial status with no stage or status moved (UC-8): statuses are
affordances, and the one gate met (an accepted record is not revised) is a declared admissibility entry.
"""

from __future__ import annotations

from agentic_entry import process as ag

from byoo.assembly.attributes import check_attributes
from byoo.assembly.names import check_names
from byoo.assembly.tiers import check_tiers
from byoo.process import Attribution, Effect, Refusal, RefusalKind, RoleKind, check_process
from byoo.step import InMemoryTrialPort, Landing, Request, Step, Trial


def _actions():
    return {a.name: a for a in ag.ONTOLOGY.actions}


def _scheme():
    (scheme,) = ag.ONTOLOGY.status_schemes
    return scheme


# ---- check 1 accepts the process ---------------------------------------------------------------------


def test_check_1_accepts_the_process():
    assert ag.ONTOLOGY.actions and ag.ONTOLOGY.roles, "the entry declares a process"
    assert check_process(ag.ONTOLOGY) == ()
    assert check_names(ag.ONTOLOGY) == ()
    assert check_tiers(ag.TIERS, ag.ONTOLOGY) == ()
    assert check_attributes(ag.ONTOLOGY, ag.TIERS) == ()
    assert ag.ONTOLOGY.name and ag.ONTOLOGY.version


def test_agents_act_and_a_person_signs():
    kinds = {r.name: r.kind for r in ag.ONTOLOGY.roles}
    assert kinds.get(ag.CHIEF_ENGINEER) is RoleKind.PERSON
    assert {n for n, k in kinds.items() if k is RoleKind.MACHINE} == {ag.ACE, ag.PM}


def test_a_written_list_given_by_a_pairing_is_used_for_every_writing_action_and_the_statuses():
    other = ag.ontology(written=("x-type",))
    assert check_process(other) == ()
    for a in other.actions:
        assert a.writes == (("x-type",) if a.effect in (Effect.RECORD, Effect.STATUS) else ())
    assert other.status_schemes[0].record_types == ("x-type",)


# ---- one action requires a justification, one a person's attestation -----------------------------------


def test_every_change_approval_and_waiver_requires_a_justification_and_a_log_entry_that_land():
    acts = _actions()
    carrying = {n for n, a in acts.items() if a.effect in (Effect.RECORD, Effect.PROCESS_RECORD)}
    assert set(ag.CHANGING) | {"approve", "waive"} <= carrying
    for name in carrying:
        got = {x.name: x for x in acts[name].attachments}
        for need in (ag.JUSTIFICATION, ag.LOG_ENTRY):
            x = got.get(need)
            assert x is not None, (name, need)
            assert x.requirement is Attribution.REQUIRED and x.lands and not x.attests, (name, need)
        assert acts[name].attribution is Attribution.REQUIRED, name


def test_only_the_acceptance_is_a_signature_and_only_a_person_gives_it():
    signed = [(a.name, x.name) for a in ag.ONTOLOGY.actions for x in a.attachments if x.attests]
    assert signed == [("accept", ag.ACCEPTANCE)]
    x = _actions()["accept"].attachment(ag.ACCEPTANCE)
    assert x.person_only and x.lands and x.requirement is Attribution.REQUIRED
    (change,) = ag.ONTOLOGY.status_changes
    assert (change.from_, change.to, change.decider) == (
        _scheme().initial,
        ag.ACCEPTED,
        ag.CHIEF_ENGINEER,
    )


WHY = "the brief names the requirement it serves"
LOG = "added the brief for the unit after reading its scope"
TYPE = "brief"


def _ops():
    def put(copy, params):
        copy.records[params["record"]] = {"type": TYPE, "status": _scheme().initial, "text": "v"}

    def revise(copy, params):
        copy.records[params["record"]]["text"] = params["text"]

    def accept(copy, params):
        copy.records[params["record"]]["status"] = params["to"]

    return {"add_entry": put, "revise_entry": revise, "accept": accept}


def _step(records=None):
    port = InMemoryTrialPort(records=records if records is not None else {})
    return Step(ag.ONTOLOGY, port, _ops(), enforce_deciders=True)


def _seeded():
    return _step({"b1": {"type": TYPE, "status": _scheme().initial, "text": "v"}})


def _carried(**more):
    return {ag.JUSTIFICATION: WHY, ag.LOG_ENTRY: LOG, **more}


def test_a_change_without_its_justification_is_refused_and_with_it_lands_both():
    step = _step()
    bare = step.land(Request("add_entry", "pm-1", ag.PM, {ag.LOG_ENTRY: LOG}, {"record": "b1"}))
    assert isinstance(bare, Refusal) and bare.kind is RefusalKind.DECLARATION_UNMET
    assert ag.JUSTIFICATION in str(bare)
    landed = step.land(Request("add_entry", "pm-1", ag.PM, _carried(), {"record": "b1"}))
    assert isinstance(landed, Landing), landed
    got = {r.name: r for r in step.process_records()}
    assert set(got) == {ag.JUSTIFICATION, ag.LOG_ENTRY}
    assert (got[ag.JUSTIFICATION].actor, got[ag.JUSTIFICATION].role) == ("pm-1", ag.PM)


def test_the_acceptance_needs_a_person_and_its_attestation():
    step = _seeded()
    to = {"record": "b1", "to": ag.ACCEPTED}
    machine = step.land(Request("accept", "ace-1", ag.ACE, {ag.ACCEPTANCE: "merged"}, to))
    assert isinstance(machine, Refusal), machine
    assert machine.kind in (RefusalKind.DECIDER_NOT_ALLOWED, RefusalKind.MACHINE_DECIDES_PERSON)
    bare = step.land(Request("accept", "Chief", ag.CHIEF_ENGINEER, params=to))
    assert isinstance(bare, Refusal) and bare.kind is RefusalKind.DECLARATION_UNMET
    landed = step.land(
        Request("accept", "Chief", ag.CHIEF_ENGINEER, {ag.ACCEPTANCE: "merged the PR"}, to)
    )
    assert isinstance(landed, Landing), landed
    (signature,) = step.process_records()
    assert signature.attests and (signature.actor, signature.role) == ("Chief", ag.CHIEF_ENGINEER)
    assert step.port.records["b1"]["status"] == ag.ACCEPTED


def test_the_pm_may_not_approve_or_waive_and_the_ace_approves_under_the_mandate():
    step = _seeded()
    for action in ("approve", "waive"):
        got = step.land(Request(action, "pm-1", ag.PM, _carried()))
        assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_PERMITTED, action
    landed = step.land(Request("approve", "ace-1", ag.ACE, _carried()))
    assert isinstance(landed, Landing), landed


# ---- UC-8: an action lands from the initial status, no stage or status moved ---------------------------


def test_an_action_lands_from_the_initial_status_with_no_stage_or_status_moved():
    step = _seeded()
    before = step.port.copy()
    trial = step.trial(
        Request("revise_entry", "pm-1", ag.PM, _carried(), {"record": "b1", "text": "w"})
    )
    assert isinstance(trial, Trial), trial
    landed = step.land(
        Request("revise_entry", "pm-1", ag.PM, _carried(), {"record": "b1", "text": "w"}), trial
    )
    assert isinstance(landed, Landing), landed
    after = step.port.copy()
    assert after.stage == before.stage
    assert after.status_of("b1") == before.status_of("b1") == _scheme().initial
    assert after.records["b1"]["text"] == "w"
    moving = {a.name for a in ag.ONTOLOGY.actions if a.effect in (Effect.STATUS, Effect.STAGE)}
    assert not {e.action for e in step.trajectory()} & moving


def test_the_process_declares_no_stage_and_only_the_lock_gates_by_status():
    o = ag.ONTOLOGY
    assert o.stages == () and o.transitions == () and o.unrecorded is None
    refusing = [e for e in o.admissibility if not e.admit]
    assert {e.action for e in refusing} == set(ag.LOCKED)
    assert all(e.status == ag.ACCEPTED and e.stage is None and e.reason for e in refusing)
    for e in o.admissibility:
        if e.admit:
            assert (e.stage, e.status) == (None, None), e


def test_an_accepted_record_is_fixed_forward_the_gate_met_is_declared():
    step = _step({"b1": {"type": TYPE, "status": ag.ACCEPTED, "text": "v"}})
    got = step.land(
        Request("revise_entry", "pm-1", ag.PM, _carried(), {"record": "b1", "text": "w"})
    )
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_ADMISSIBLE
    reason = next(
        e.reason for e in ag.ONTOLOGY.admissibility if e.action == "revise_entry" and not e.admit
    )
    assert reason in str(got)
    added = step.land(Request("add_entry", "pm-1", ag.PM, _carried(), {"record": "b2"}))
    assert isinstance(added, Landing), added
