"""The records-store port's added fields and kinds stay append-only.

The port writes `SignOff` (with the added `action`, `name`, `version`, `seq`), `Participation`, `Attached`
and `Landed` records through WP5d's store, which has no call that edits or removes a record; neither has the
port. A file rewritten with other bytes is refused when the store is read, and a file taken away is found
by `check_since` against an earlier copy.
"""

import json
import shutil

import pytest
from step_kit import ONTOLOGY, OPERATIONS, SEED, book, fixed_clock, put

from byoo.records import Declaration, Record, RecordStore, StoreError, to_turtle
from byoo.step import STEP_KINDS, RecordsTrialPort, Step

ADDED = ("SignOff", "Participation", "Attached", "Landed")


def landed(tmp_path):
    store = RecordStore(tmp_path / "records", Declaration(kinds=STEP_KINDS))
    port = RecordsTrialPort(store, stage="", records=json.loads(json.dumps(SEED)))
    step = Step(ONTOLOGY, port, operations=OPERATIONS, clock=fixed_clock)
    step.land(
        put({"b3": book("Three")}, attachments={"note": "n", "stamp": "s"}),
    )
    return port


def _changing(obj):
    names = {n for n in dir(obj) if not n.startswith("_")}
    return {n for n in names if any(w in n for w in ("edit", "remove", "delete", "update"))}


def test_the_store_has_no_call_that_edits_or_removes_a_record():
    assert _changing(RecordStore) == set()


def test_the_port_s_one_removal_is_of_a_domain_record_and_never_reaches_the_store(tmp_path):
    """`remove_record` is the in-memory state's single write (X_D); X_P has no call that changes it."""
    assert _changing(RecordsTrialPort) == {"remove_record"}
    port = landed(tmp_path)
    held = port.store.records()
    port.remove_record("b3")
    assert port.store.records() == held and "b3" not in port.records


@pytest.mark.parametrize("kind", ADDED)
def test_a_record_of_each_kind_edited_in_place_is_refused(tmp_path, kind):
    port = landed(tmp_path)
    (held,) = [r for r in port.store.records() if r.kind == kind]
    field = {"SignOff": "seq", "Participation": "who", "Attached": "content", "Landed": "seq"}[kind]
    edited = Record(kind, {**held.fields, field: "other"})
    (port.store.directory / f"{held.id}.ttl").write_text(to_turtle(edited, STEP_KINDS), "utf-8")
    with pytest.raises(StoreError):
        port.store.records()
    with pytest.raises(StoreError):
        port.trajectory()


@pytest.mark.parametrize("kind", ADDED)
def test_a_record_of_each_kind_taken_away_is_found(tmp_path, kind):
    port = landed(tmp_path)
    earlier = tmp_path / "earlier"
    shutil.copytree(port.store.directory, earlier)
    (held,) = [r for r in port.store.records() if r.kind == kind]
    (port.store.directory / f"{held.id}.ttl").unlink()
    problems = port.store.check_since(earlier)
    assert [(p.kind, p.record_id) for p in problems] == [("removed", held.id)]


def test_appending_the_same_landing_again_adds_a_record_and_changes_none(tmp_path):
    port = landed(tmp_path)
    before = {r.id: r for r in port.store.records()}
    step = Step(ONTOLOGY, port, operations=OPERATIONS, clock=fixed_clock)
    step.land(put({"b4": book("Four")}, attachments={"note": "n"}))
    after = {r.id: r for r in port.store.records()}
    assert set(before) < set(after)
    assert all(after[i] == r for i, r in before.items())
