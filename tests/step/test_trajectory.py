"""WP5f R-10 (MX-9): each landed action appends one trajectory record; a trial appends nothing.

The record holds the action, the acting identity and role, whether the decider was enforced or only
claimed (PC-12), the time, the attachments that land and the findings reported. A refusal appends nothing.
"""

import json

import pytest
from step_kit import SEED, T0, book, make, put, req

from byoo.process import (
    ANY,
    Action,
    Direction,
    Effect,
    PredicateKind,
    ProcessOntology,
    Role,
    RoleKind,
    Transition,
)
from byoo.records import Declaration, RecordStore
from byoo.step import STEP_KINDS, InMemoryTrialPort, RecordsTrialPort, Request, Step


def test_a_landing_appends_one_record_with_what_landed_and_what_was_found():
    step, _ = make()
    step.land(put({"b3": book("Three", colour=None)}, attachments={"note": "n", "stamp": "s"}))
    (entry,) = step.trajectory()
    assert (entry.action, entry.actor, entry.role, entry.at) == (
        "put",
        "Kim",
        "keeper",
        T0.isoformat(),
    )
    assert entry.attachments == ("note", "stamp")
    assert [(f.id, f.record, f.sense) for f in entry.findings] == [("soft_colour", "b3", "soft")]
    assert entry.decider is None  # the action has no decider


def test_records_append_in_order_and_refusals_and_trials_append_nothing():
    step, _ = make()
    step.land(put({"b3": book("Three")}))
    step.trial(put({"b4": book("Four")}))
    step.land(req("drop", actor="bot", role="helper", record="b1"))  # refused
    step.land(req("drop", actor="Lee", record="b1"))
    assert [(e.action, e.actor) for e in step.trajectory()] == [("put", "Kim"), ("drop", "Lee")]


STAGED = ProcessOntology(
    roles=(Role("lead", RoleKind.PERSON),),
    unrecorded="none",
    stages=("one", "two"),
    transitions=(
        Transition("S1", "none", ANY, PredicateKind.PERSON, "lead", Direction.START, "it starts"),
        Transition("S2", "one", "two", PredicateKind.PERSON, "lead", Direction.FORWARD, "on"),
    ),
    actions=(Action("move", Effect.STAGE),),
    always_admissible=frozenset({"move"}),
)


def _move(copy, params):
    copy.stage = params["to"]


@pytest.mark.parametrize("enforced", [True, False])
def test_the_record_says_whether_the_decider_was_enforced_or_claimed(enforced):
    port = InMemoryTrialPort(stage="none", records={})
    step = Step(STAGED, port, operations={"move": _move}, enforce_deciders=enforced)
    step.land(Request("move", "Ann", "lead", {}, {"to": "one"}))
    assert port.stage == "one"
    (entry,) = step.trajectory()
    assert entry.decider == ("enforced" if enforced else "claimed")


def test_the_records_store_port_keeps_the_same_trajectory(tmp_path):
    store = RecordStore(tmp_path / "r", Declaration(kinds=STEP_KINDS))
    port = RecordsTrialPort(store, stage="", records=json.loads(json.dumps(SEED)))
    step, _ = make(port=port)
    step.land(put({"b3": book("Three", colour=None)}, attachments={"note": "n"}))
    step.land(req("drop", actor="Lee", record="b1"))
    got = step.trajectory()
    assert [(e.action, e.actor, e.role) for e in got] == [
        ("put", "Kim", "keeper"),
        ("drop", "Lee", "keeper"),
    ]
    assert got[0].attachments == ("note",)
    assert [(f.id, f.record) for f in got[0].findings] == [("soft_colour", "b3")]
    # read back from the store alone, by a fresh port over the same directory
    again = RecordsTrialPort(RecordStore(tmp_path / "r", Declaration(kinds=STEP_KINDS)), stage="")
    assert again.trajectory() == got
