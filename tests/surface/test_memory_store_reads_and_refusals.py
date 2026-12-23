"""The in-memory store copies what it reads by kind, and a landing it refuses changes nothing, the stage included.

A state the store holds is read through `MemoryView` (a snapshot at the first read) and `state_at` (the state at a
version it kept): both copy by the kinds of the base's own port, so a value that is no plain data (one that only a
store changed from outside could hold) is refused with a bounded reason, and none of its methods runs (`copy.deepcopy`
would ask it to copy itself). A landing the store refuses (a copy that holds such a value) is refused before anything
is changed: the stage, the records, the version and the history are as they were.
"""

from __future__ import annotations

from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.store import Intent

from byoo.records.kinds import Refused
from byoo.step import TrajectoryEntry, TrialCopy

CALLS: list[str] = []
ENTRY = TrajectoryEntry("put", "Kim", "keeper", None, "2026-12-23T00:00:00Z")


class Loud:
    def __deepcopy__(self, memo):
        CALLS.append("deepcopy")
        raise RuntimeError("deepcopy ran")

    def __reduce_ex__(self, protocol):
        CALLS.append("reduce_ex")
        raise RuntimeError("reduce_ex ran")

    def __eq__(self, other):
        CALLS.append("eq")
        return False

    def __hash__(self):
        CALLS.append("hash")
        return 7


def caught(fn, *args):
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


def setup_function(function):
    del CALLS[:]


def teardown_function(function):
    del CALLS[:]


def test_a_view_of_a_state_that_holds_no_plain_data_is_refused_and_runs_no_method():
    store = MemoryStore()
    store._get("i").records = {"x": {"type": "book", "note": Loud()}}
    del CALLS[:]
    err = caught(store.open("i").version)
    assert isinstance(err, Refused), type(err).__name__
    assert "not plain data" in err.found
    err = caught(store.open("i").copy)
    assert isinstance(err, Refused), type(err).__name__
    assert CALLS == []


def test_the_state_kept_at_a_version_is_read_by_kind_and_refused_when_it_holds_no_plain_data():
    store = MemoryStore()
    store._states[("i", "v1")] = TrialCopy("", {"x": {"type": "book", "note": Loud()}})
    del CALLS[:]
    err = caught(store.state_at, "i", "v1")
    assert isinstance(err, Refused), type(err).__name__
    assert "not plain data" in err.found
    assert CALLS == []


def test_a_state_kept_at_a_version_is_read_as_a_copy_that_shares_nothing_with_it():
    store = MemoryStore()
    view = store.open("i")
    view.replace(TrialCopy("s1", {"x": {"type": "book", "note": [1]}}), (), ENTRY)
    version = view.written
    got = store.state_at("i", version)
    assert got is not None and got.records == {"x": {"type": "book", "note": [1]}}
    got.records["x"]["note"].append(2)
    again = store.state_at("i", version)
    assert again is not None and again.records["x"]["note"] == [1]


def test_a_landing_the_store_refuses_leaves_the_stage_the_records_and_the_version_as_they_were():
    store = MemoryStore()
    first = store.open("i")
    first.replace(TrialCopy("s1", {"x": {"type": "book", "note": 1}}), (), ENTRY)
    before = store.open("i")
    version, stage, records = before.version(), before.copy().stage, before.copy().records
    history = store.history("i")
    refused = store.open("i")
    refused.intent = Intent()
    bad = TrialCopy(
        "moved", {"x": {"type": "book", "note": 2}, "y": {"type": "book", "note": Loud()}}
    )
    del CALLS[:]
    err = caught(refused.replace, bad, (), ENTRY)
    assert isinstance(err, Refused), type(err).__name__
    after = store.open("i")
    assert after.version() == version
    assert after.copy().stage == stage == "s1"
    assert after.copy().records == records == {"x": {"type": "book", "note": 1}}
    assert store.history("i") == history
    assert len(after.trajectory()) == 1
    assert CALLS == []
