"""A reader that meets a ref transaction half applied, made certain on disk.

Git applies one ref transaction ref by ref: it locks every ref (`<ref>.lock`, holding the new value), then
renames each lock over its ref in turn. Between two renames the version ref may have moved while the
last-written ref has not, and that ref's lock is still on disk. These tests leave a repository in exactly that
state, with the lock, and give the store's reader a seam (`GitStore.on_unsettled`, called each time it reads the
refs again because a pair is out of line while a ref lock is held or the refs changed under it); the seam
finishes or ends the transaction. No sleep, no thread: the interleaving is fixed.

- a reader pinning between the two moves sees the old or the new state as the surface wrote it, never a change
  made outside;
- a change made outside the surface, with no transaction under way, is reported at once (the seam is never
  called);
- a change made outside at the same moment as another transaction is reported once that transaction is done.
"""

from __future__ import annotations

from pathlib import Path

from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import SurfaceError
from byoo_surface.stores import git as gitstore
from byoo_surface.stores import outside
from probes_kit import started
from surface_kit import ANA

INSTANCE = "torn"


def _land(s, name: str) -> str:
    got = ops.act(
        s.session(ANA, INSTANCE), "stub", "land", params={"name": name, "type": "concern"}
    )
    assert isinstance(got, ops.Landed), got
    return got.version


def _git(s) -> gitstore.Repository:
    return s.store.repository(INSTANCE)


def _set_ref(s, ref: str, oid: str) -> None:
    _git(s).run("update-ref", ref, oid)


def _lock(s, ref: str, oid: str) -> Path:
    """A ref's lock as git holds it inside a transaction: the new value, beside the ref."""
    lock = Path(_git(s).path) / (ref + ".lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.write_text(oid + "\n")
    return lock


def _finish(s, ref: str, lock: Path) -> None:
    """The transaction's rename of the lock over its ref."""
    lock.replace(Path(_git(s).path) / ref)


def _state(s):
    return ops.state(s.session(ANA, INSTANCE))


def test_a_reader_between_a_landing_s_two_ref_moves_sees_the_new_state_never_an_outside_change(
    tmp_path,
):
    s = started(tmp_path / "store", kind="scat", instance=INSTANCE)
    old = _land(s, "concerns/a.md")
    new = _land(s, "concerns/b.md")
    # the transaction from `old` to `new` half applied: the version ref moved, the last-written ref's lock
    # holding `new`, the ref itself still at `old`
    _set_ref(s, gitstore.WRITTEN_REF, old)
    lock = _lock(s, gitstore.WRITTEN_REF, new)
    seen = []

    def unsettled(refs):
        seen.append(dict(refs))
        if lock.exists():
            _finish(s, gitstore.WRITTEN_REF, lock)

    s.store.on_unsettled = unsettled
    got = _state(s)
    assert not isinstance(got, SurfaceError), (got.kind, got.found)
    assert got.version == new and "concerns/b.md" in got.records
    assert seen and seen[0][gitstore.STATE_REF] == new and seen[0][gitstore.WRITTEN_REF] == old


def test_a_reader_between_the_moves_of_a_landing_whose_version_ref_moves_last_sees_a_consistent_state(
    tmp_path,
):
    s = started(tmp_path / "store", kind="scat", instance=INSTANCE)
    old = _land(s, "concerns/a.md")
    new = _land(s, "concerns/b.md")
    # the other order: the last-written ref moved, the version ref's lock holding `new`
    _set_ref(s, gitstore.STATE_REF, old)
    lock = _lock(s, gitstore.STATE_REF, new)
    calls = []

    def unsettled(refs):
        calls.append(dict(refs))
        if lock.exists():
            _finish(s, gitstore.STATE_REF, lock)

    s.store.on_unsettled = unsettled
    got = _state(s)
    assert not isinstance(got, SurfaceError), (got.kind, got.found)
    assert got.version == new
    assert calls


def test_a_reader_waits_through_many_reads_while_the_transaction_stays_half_applied(tmp_path):
    s = started(tmp_path / "store", kind="scat", instance=INSTANCE)
    old = _land(s, "concerns/a.md")
    new = _land(s, "concerns/b.md")
    _set_ref(s, gitstore.WRITTEN_REF, old)
    lock = _lock(s, gitstore.WRITTEN_REF, new)
    calls = []

    def unsettled(refs):  # the writer is slow: fifty reads see the pair torn before it finishes
        calls.append(1)
        if len(calls) == 50:
            _finish(s, gitstore.WRITTEN_REF, lock)

    s.store.on_unsettled = unsettled
    got = _state(s)
    assert not isinstance(got, SurfaceError), (got.kind, got.found)
    assert got.version == new and len(calls) >= 50  # the reads before the finish, and one after it


def test_a_change_made_outside_with_no_transaction_under_way_is_reported_at_once(tmp_path):
    s = started(tmp_path / "store", kind="scat", instance=INSTANCE)
    written = _land(s, "concerns/a.md")
    repo = _git(s)
    tree = repo.run("rev-parse", written + "^{tree}").stdout.strip()
    outside_commit = repo.run(
        "commit-tree", tree, "-p", written, "-m", "made outside",
        env={"GIT_AUTHOR_NAME": "M", "GIT_AUTHOR_EMAIL": "m@x", "GIT_COMMITTER_NAME": "M",
             "GIT_COMMITTER_EMAIL": "m@x"},
    ).stdout.strip()  # fmt: skip
    _set_ref(s, gitstore.STATE_REF, outside_commit)
    calls = []
    s.store.on_unsettled = lambda refs: calls.append(1)
    got = _state(s)
    assert isinstance(got, SurfaceError) and got.kind == outside.OUTSIDE_CHANGE, got
    assert calls == []


def test_a_change_made_outside_during_another_transaction_is_reported_once_it_is_done(tmp_path):
    s = started(tmp_path / "store", kind="scat", instance=INSTANCE)
    written = _land(s, "concerns/a.md")
    repo = _git(s)
    tree = repo.run("rev-parse", written + "^{tree}").stdout.strip()
    outside_commit = repo.run(
        "commit-tree", tree, "-p", written, "-m", "made outside",
        env={"GIT_AUTHOR_NAME": "M", "GIT_AUTHOR_EMAIL": "m@x", "GIT_COMMITTER_NAME": "M",
             "GIT_COMMITTER_EMAIL": "m@x"},
    ).stdout.strip()  # fmt: skip
    # the outside program's push moved the version ref; a transaction of its own still holds a lock
    _set_ref(s, gitstore.STATE_REF, outside_commit)
    lock = _lock(s, gitstore.TAKEN_REF + "x", outside_commit)
    calls = []

    def unsettled(refs):
        calls.append(1)
        lock.unlink(missing_ok=True)  # the other transaction ends with nothing of its own moved

    s.store.on_unsettled = unsettled
    got = _state(s)
    assert isinstance(got, SurfaceError) and got.kind == outside.OUTSIDE_CHANGE, got
    assert calls == [1]
