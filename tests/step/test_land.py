"""WP5f R-8 (PC-31): `land` makes the trial copy the state whole or not at all.

Run against the in-memory port and the port over WP5d's records store (OD3 (b)):

- an action touching several records, made to fail on the last write by a port that raises, leaves every
  record as it was and appends nothing;
- a state changed between a trial and its landing is refused, not overwritten;
- a trial copy outside X (a hard finding the action introduces) is refused with its findings (DC-16).
"""

import json

import pytest
from step_kit import (
    ONTOLOGY,
    OPERATIONS,
    SEED,
    book,
    fingerprint,
    fixed_clock,
    make,
    put,
    req,
    shelf_findings,
)

from byoo.process import Refusal, RefusalKind
from byoo.records import Declaration, RecordStore
from byoo.step import (
    STEP_KINDS,
    DomainRefusalKind,
    InMemoryTrialPort,
    Landing,
    RecordsTrialPort,
    StateSpaceRefusal,
    Step,
    StepRefusalKind,
    WholeJudge,
)


class Broken(Exception):
    """The failure a test port raises."""


class FailingMemoryPort(InMemoryTrialPort):
    """Raises on the `fail_at`-th record write of a landing (1-based), after the earlier ones are made."""

    fail_at = 0

    def write_record(self, name, record):
        self.writes = getattr(self, "writes", 0) + 1
        if self.writes == self.fail_at:
            raise Broken(f"write {self.writes} of {name}")
        super().write_record(name, record)


class FailingStore(RecordStore):
    """A records store that raises on its `fail_at`-th file write."""

    fail_at = 0
    writes = 0

    def _write(self, path, text):
        self.writes += 1
        if self.writes == self.fail_at:
            raise Broken(f"file write {self.writes}")
        super()._write(path, text)


def seeded():
    return json.loads(json.dumps(SEED))


def memory_port(tmp_path, cls=InMemoryTrialPort):
    return cls(stage="", records=seeded())


def records_port(tmp_path, cls=RecordStore):
    store = cls(tmp_path / "records", Declaration(kinds=STEP_KINDS))
    return RecordsTrialPort(store, stage="", records=seeded())


PORTS = pytest.mark.parametrize("new_port", [memory_port, records_port], ids=["memory", "records"])


def stepper(port):
    return Step(
        ONTOLOGY, port, operations=OPERATIONS, judge=WholeJudge(shelf_findings), clock=fixed_clock
    )


SEVERAL = {
    "b1": book("One again"),
    "b2": book("Two again"),
    "b3": book("Three"),
    "b4": book("Four"),
}
WITH_BOTH = {"note": "four books", "stamp": "I attest these four"}


@PORTS
def test_a_landing_makes_the_trial_copy_the_state(new_port, tmp_path):
    port = new_port(tmp_path)
    step = stepper(port)
    got = step.land(put(SEVERAL, attachments=WITH_BOTH))
    assert isinstance(got, Landing), got
    assert port.records == SEVERAL
    assert [(r.name, r.content) for r in step.process_records()] == list(WITH_BOTH.items())
    assert len(step.trajectory()) == 1


def test_a_memory_port_failing_on_the_last_record_write_leaves_every_record_and_appends_nothing(
    tmp_path,
):
    port = memory_port(tmp_path, FailingMemoryPort)
    port.fail_at = len(SEVERAL)
    step = stepper(port)
    before = fingerprint(step, port)
    with pytest.raises(Broken):
        step.land(put(SEVERAL, attachments=WITH_BOTH))
    assert port.writes == len(SEVERAL), "the earlier writes were made before the failure"
    assert port.records == seeded()
    assert fingerprint(step, port) == before


def test_a_records_store_failing_on_its_last_write_leaves_every_record_and_appends_nothing(
    tmp_path,
):
    port = records_port(tmp_path, FailingStore)
    step = stepper(port)
    step.land(put({"b0": book("Zero")}, attachments={"note": "first"}))
    files_before = sorted(p.name for p in port.store.directory.iterdir())
    before = fingerprint(step, port)
    # this landing writes the note, the stamp's sign-off and participation and the trajectory record
    port.store.writes = 0
    port.store.fail_at = 4
    with pytest.raises(Broken):
        step.land(put(SEVERAL, attachments=WITH_BOTH))
    assert port.store.writes == 4
    assert sorted(p.name for p in port.store.directory.iterdir()) == files_before
    assert fingerprint(step, port) == before
    assert "b3" not in port.records


@PORTS
def test_a_state_changed_between_trial_and_land_is_refused_not_overwritten(new_port, tmp_path):
    port = new_port(tmp_path)
    step = stepper(port)
    trial = step.trial(req("bulk", books={"b3": book("Three")}))
    step.land(put({"b2": book("Changed elsewhere")}))
    before = fingerprint(step, port)
    got = step.land(req("bulk", attachments={"stamp": "yes"}, books={"b3": book("Three")}), trial)
    assert isinstance(got, Refusal) and got.kind is StepRefusalKind.STATE_CHANGED
    assert got.kind not in set(RefusalKind)
    assert fingerprint(step, port) == before
    assert port.records["b2"] == book("Changed elsewhere") and "b3" not in port.records


@PORTS
def test_a_state_edited_outside_the_step_after_the_trial_is_refused(new_port, tmp_path):
    port = new_port(tmp_path)
    step = stepper(port)
    trial = step.trial(req("bulk", books={"b3": book("Three")}))
    port.records["b1"]["title"] = "edited by hand"
    got = step.land(req("bulk", attachments={"stamp": "yes"}, books={"b3": book("Three")}), trial)
    assert isinstance(got, Refusal) and got.kind is StepRefusalKind.STATE_CHANGED
    assert got.kind not in set(RefusalKind)
    assert "b3" not in port.records


@PORTS
def test_a_trial_copy_outside_x_is_refused_with_its_findings(new_port, tmp_path):
    port = new_port(tmp_path)
    step = stepper(port)
    before = fingerprint(step, port)
    got = step.land(put({"b3": book(title=None), "b4": book(title="")}))
    assert isinstance(got, StateSpaceRefusal)
    assert got.kind is DomainRefusalKind.NOT_IN_STATE_SPACE
    assert {(f.kind, f.id, f.record) for f in got.findings} == {
        ("constraint", "hard_title", "b3"),
        ("constraint", "hard_title", "b4"),
    }
    assert "hard_title" in got.where and "b3" in got.found
    assert fingerprint(step, port) == before


def test_without_a_judge_nothing_is_found_and_the_landing_carries_no_finding(tmp_path):
    step, port = make(judge=False)
    got = step.land(put({"b3": book(title=None)}))
    assert isinstance(got, Landing) and got.findings == ()
    assert port.records["b3"] == book(title=None)


def test_the_state_changed_kind_is_the_step_s_own_and_says_no_person_was_missing():
    """A person did act on the trial; the state moved under it. The kind is not `PLAN_WITHOUT_PERSON`, and it
    is not one of PC-25's ten process kinds."""
    assert StepRefusalKind.STATE_CHANGED == "state-changed"
    assert "state-changed" not in {k.value for k in RefusalKind}
    assert len(RefusalKind) == 10
