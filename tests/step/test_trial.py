"""WP5f R-7 (PC-30): a trial computes the result and applies nothing.

For an action that supports it, `trial` returns the changes, the touched set and the findings the proposed
state would have, and leaves the state and the trajectory byte-identical (hashed before and after). A trial
requested of an action that does not support it is refused (`DECLARATION_UNMET`). A trial of an action that
would be refused carries the refusal and applies nothing. Required attachments are not checked at a trial:
the ones not yet supplied are listed as information.
"""

from step_kit import book, fingerprint, make, put, req

from byoo.process import Refusal, RefusalKind
from byoo.step import Trial


def test_a_trial_returns_the_changes_the_touched_set_and_the_findings():
    step, _port = make()
    got = step.trial(put({"b1": book("One", colour=None), "b3": book("Three")}))
    assert isinstance(got, Trial)
    assert got.touched == {"b1", "b3"}
    assert set(got.changes) == {"b1", "b3"}
    assert got.changes["b3"] == (None, book("Three"))
    assert got.changes["b1"][0] == book("One")
    assert [(f.id, f.record) for f in got.findings] == [("soft_colour", "b1")]


def test_a_trial_leaves_the_state_the_trajectory_and_the_process_records_byte_identical():
    step, port = make()
    step.land(put({"b0": book("Zero")}, attachments={"note": "first"}))
    before = fingerprint(step, port)
    got = step.trial(put({"b1": book("Changed"), "b9": book("New")}, attachments={"note": "x"}))
    assert isinstance(got, Trial)
    assert fingerprint(step, port) == before
    assert port.records["b1"] == book("One") and "b9" not in port.records


def test_an_operation_cannot_reach_the_stored_state_through_the_trial_copy():
    step, port = make()
    held = port.records["b1"]
    step.trial(put({"b1": book("Changed")}))
    assert held == book("One") and port.records["b1"] is held


def test_a_trial_of_an_action_that_does_not_support_it_is_refused():
    step, port = make()
    before = fingerprint(step, port)
    got = step.trial(req("stray", record="x"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET
    assert got.cause == "trial-unsupported"
    assert fingerprint(step, port) == before


def test_a_trial_that_would_be_refused_carries_the_refusal_and_applies_nothing():
    step, port = make()
    before = fingerprint(step, port)
    got = step.trial(req("drop", actor="bot", role="helper", record="b1"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_PERMITTED
    assert fingerprint(step, port) == before


def test_a_trial_lists_the_required_attachments_not_yet_supplied_and_is_not_refused_for_them():
    step, _ = make()
    got = step.trial(req("signed", books={"b3": book("Three")}))
    assert isinstance(got, Trial) and got.pending_attachments == ("stamp",)
    supplied = step.trial(req("signed", attachments={"stamp": "yes"}, books={"b3": book("Three")}))
    assert supplied.pending_attachments == ()


def test_a_trial_that_writes_an_undeclared_type_is_refused():
    """PC-13: the record types written are an upper bound on what a trial may create, alter or remove."""
    step, port = make({"b1": book("One"), "x": {"type": "other"}})
    before = fingerprint(step, port)
    got = step.trial(req("drop", record="x"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET
    assert got.cause == "write-undeclared" and "other" in got.found
    assert fingerprint(step, port) == before


def test_a_trial_of_a_trial_default_action_is_made_by_anyone_and_applies_nothing():
    step, port = make()
    before = fingerprint(step, port)
    got = step.trial(req("bulk", actor="bot", role="helper", books={"b3": book("Three")}))
    assert isinstance(got, Trial) and got.touched == {"b3"}
    assert fingerprint(step, port) == before


def test_a_trial_appends_nothing_to_the_trajectory():
    step, _ = make()
    for _ in range(3):
        step.trial(put({"b3": book("Three")}))
    assert step.trajectory() == () and step.process_records() == ()
