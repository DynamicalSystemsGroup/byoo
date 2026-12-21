"""R-11 (a): the status reader over the records through `StatePort`'s `read_status` (WP5d-U5)."""

from __future__ import annotations

import pytest

from byoo.process import InMemoryPort, StatePort
from byoo.records import (
    CARRIES,
    RETIRES,
    Finding,
    ForkError,
    RecordsStatePort,
    RecordStatusReader,
    StatusRead,
)

from .vaultkit import make_fork

FALLBACK = "stub"


def test_a_subject_reads_the_to_of_its_head(store):
    store.status_change("a", "draft")
    store.status_change("a", "done")
    reader = RecordStatusReader(store, fallback=FALLBACK)
    assert reader.read_status("a") == "done"
    assert reader.read_status_marked("a") == StatusRead("done", "record")


def test_a_subject_with_no_status_change_reads_the_declared_fallback_marked_as_one(store):
    store.status_change("a", "done")
    reader = RecordStatusReader(store, fallback=FALLBACK)
    assert reader.read_status("b") == FALLBACK
    got = reader.read_status_marked("b")
    assert got == StatusRead(FALLBACK, "fallback") and got.is_fallback


def test_the_fallback_may_depend_on_the_subject(store):
    reader = RecordStatusReader(store, fallback={"a": "one"}.get)
    assert reader.read_status("a") == "one"
    assert reader.read_status("z") is None
    assert reader.read_status_marked("z") == StatusRead(None, "fallback")


def test_a_fork_is_not_answered_silently(store, make_store):
    store.status_change("a", "draft")
    make_fork(make_store, store, "a", "done", "stub")
    reader = RecordStatusReader(store, fallback=FALLBACK)
    with pytest.raises(ForkError) as err:
        reader.read_status("a")
    finding = err.value.finding
    assert isinstance(finding, Finding) and (finding.kind, finding.subject) == ("fork", "a")
    assert len(finding.records) == 2
    with pytest.raises(ForkError):
        reader.read_status_marked("a")


def test_a_renamed_subject_reads_through_the_chain(store):
    store.status_change("old", "done")
    store.append("Renaming", from_="old", to="new", how=CARRIES)
    reader = RecordStatusReader(store, fallback=FALLBACK)
    assert reader.read_status("new") == "done"
    assert reader.read_status("old") == "done"


def test_a_retired_name_reads_its_own_history_and_the_survivor_its_own(store):
    store.status_change("kept", "draft")
    store.status_change("absorbed", "done")
    store.append("Renaming", from_="absorbed", to="kept", how=RETIRES)
    reader = RecordStatusReader(store, fallback=FALLBACK)
    assert reader.read_status("kept") == "draft"
    assert reader.read_status("absorbed") == "done"


def test_the_reader_loads_the_records_once_per_read(make_store):
    class Counting(type(make_store())):
        loads = 0

        def records(self):
            type(self).loads += 1
            return super().records()

    s = Counting(make_store().directory, actor=lambda: "alice")
    s.status_change("a", "draft")
    Counting.loads = 0
    RecordStatusReader(s, fallback=FALLBACK).read_status("a")
    assert Counting.loads == 1


def test_the_state_port_form_is_a_state_port_whose_status_comes_from_the_records(store):
    store.status_change("a", "done")
    inner = InMemoryPort(stage="s1", records={"a": ("note", "draft")}, role="reviewer")
    port = RecordsStatePort(RecordStatusReader(store, fallback=FALLBACK), inner)
    assert isinstance(port, StatePort)
    assert port.read_status("a") == "done", "the records, not the inner port's value"
    assert port.read_stage() == "s1"
    assert port.acting_role() == "reviewer"
    assert port.records_of("note") == ("a",)
    port.write_stage("s2")
    assert inner.read_stage() == "s2"
