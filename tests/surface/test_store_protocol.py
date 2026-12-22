"""SN-17 (F-5, F-10; R-12, R-15): the store protocol's state by version and its one whole-set write.

The protocol (`byoo_surface.layer.store`) declares both capabilities: `Store.state_at(instance, version)`,
the stage and X_D as they were at a version of the history (None for any other value), and
`View.replace_whole(copy, records, entries)`, one conditional write of a whole set of landings: one version
for every landing of the set, or `VersionMoved` and nothing written. The conformance tests run the same
assertions over both stores: the in-memory store and the git store on a repository in a temporary directory.
The work on sets' test double is the in-memory store itself, with only a count of whole writes beside it.
"""

from __future__ import annotations

import pytest
from byoo_surface.layer import store as protocol
from byoo_surface.layer.memory import MemoryStore, MemoryView
from byoo_surface.layer.store import VersionMoved
from byoo_surface.stores.git import GitStore
from sets_kit import SetStore, SetView

from byoo.step import ProcessRecord, TrajectoryEntry, TrialCopy

AT = "2026-12-21T12:00:00+00:00"
INSTANCE = "conformance-1"
STORES = ("memory", "git")


def _store(kind, tmp_path):
    return MemoryStore() if kind == "memory" else GitStore(tmp_path / "repos")


def _landing(action: str, words: str):
    record = ProcessRecord("words", words, action, "Ana", "keeper", AT)
    entry = TrajectoryEntry(action, "Ana", "keeper", None, AT, ("words",), ())
    return record, entry


def _write(store, copy: TrialCopy, action: str = "pack") -> str:
    view = store.open(INSTANCE)
    view.version()
    record, entry = _landing(action, f"{action} words")
    view.replace(copy, (record,), entry)
    return view.written


def test_SN17_the_protocol_declares_both_capabilities():
    assert callable(getattr(protocol.Store, "state_at", None))
    assert callable(getattr(protocol.View, "replace_whole", None))


@pytest.mark.parametrize("kind", STORES)
def test_SN17_both_stores_meet_the_protocol(kind, tmp_path):
    s = _store(kind, tmp_path)
    assert callable(getattr(s, "state_at", None))
    assert isinstance(s.open(INSTANCE), protocol.View)


@pytest.mark.parametrize("kind", STORES)
def test_SN17_state_at_gives_the_state_of_each_version_and_none_for_any_other(kind, tmp_path):
    s = _store(kind, tmp_path)
    first = s.open(INSTANCE).version()
    v1 = _write(s, TrialCopy("yard", {"a": {"n": 1}}))
    v2 = _write(s, TrialCopy("dock", {"a": {"n": 2}, "b": {"n": 3}}))
    assert s.state_at(INSTANCE, v1) == TrialCopy("yard", {"a": {"n": 1}})
    assert s.state_at(INSTANCE, v2) == TrialCopy("dock", {"a": {"n": 2}, "b": {"n": 3}})
    for other in (first, f"{v1}+1", "0" * 40, "not a version"):
        assert s.state_at(INSTANCE, other) is None, other
    got = s.state_at(INSTANCE, v1)
    got.records["a"]["n"] = 99  # a fresh copy each time
    assert s.state_at(INSTANCE, v1).records["a"]["n"] == 1


@pytest.mark.parametrize("kind", STORES)
def test_SN17_a_whole_write_lands_every_landing_at_one_version(kind, tmp_path):
    s = _store(kind, tmp_path)
    _write(s, TrialCopy("yard", {"a": {"n": 1}}))
    acts_before = len(s.history(INSTANCE))
    view = s.open(INSTANCE)
    pinned = view.version()
    landings = [_landing(a, f"{a} words") for a in ("one", "two", "three")]
    after = TrialCopy("yard", {"a": {"n": 1}, "b": {"n": 2}})
    view.replace_whole(after, tuple(r for r, _ in landings), tuple(e for _, e in landings))
    assert view.written and view.written != pinned
    acts = s.history(INSTANCE)[acts_before:]
    assert [a.action for a in acts] == ["one", "two", "three"]
    assert {a.version for a in acts} == {view.written}  # one version for the set
    fresh = s.open(INSTANCE)
    assert fresh.version() == view.written and fresh.copy() == after
    assert [e.action for e in fresh.trajectory()][-3:] == ["one", "two", "three"]
    assert [p.content for p in fresh.process_records()][-3:] == [
        "one words",
        "two words",
        "three words",
    ]
    assert s.state_at(INSTANCE, view.written) == after


@pytest.mark.parametrize("kind", STORES)
def test_SN17_a_whole_write_from_a_moved_version_raises_and_writes_nothing(kind, tmp_path):
    s = _store(kind, tmp_path)
    _write(s, TrialCopy("yard", {"a": {"n": 1}}))
    late = s.open(INSTANCE)
    late.version()
    moved = _write(s, TrialCopy("yard", {"a": {"n": 5}}))
    history = s.history(INSTANCE)
    record, entry = _landing("one", "late words")
    with pytest.raises(VersionMoved):
        late.replace_whole(TrialCopy("yard", {"z": {"n": 0}}), (record,), (entry,))
    assert s.history(INSTANCE) == history
    fresh = s.open(INSTANCE)
    assert fresh.version() == moved and fresh.copy() == TrialCopy("yard", {"a": {"n": 5}})


def test_SN17_the_sets_double_is_the_in_memory_store_itself():
    assert issubclass(SetStore, MemoryStore) and issubclass(SetView, MemoryView)
    for name in ("state_at", "_write", "_snapshot", "settings", "history"):
        assert name not in SetStore.__dict__, name
    assert "replace_whole" not in SetView.__dict__
    assert set(SetView.__dict__) <= {"__module__", "__doc__", "__qualname__", "__firstlineno__"} | {
        "__static_attributes__"
    }
