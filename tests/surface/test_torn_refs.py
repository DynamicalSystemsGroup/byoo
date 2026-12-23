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

import time
from pathlib import Path

from byoo_surface import forms
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import BUSY, SurfaceError
from byoo_surface.stores import git as gitstore
from byoo_surface.stores import outside
from probes_kit import one_line, started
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


class _Clock:
    """The store's clock in a test: it moves only when the test moves it, so no outcome rests
    on how long a real read takes."""

    def __init__(self):
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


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

    s.store.clock = _Clock()  # frozen: the reads take no time on the store's clock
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

    s.store.clock = _Clock()  # frozen: the reads take no time on the store's clock
    s.store.on_unsettled = unsettled
    got = _state(s)
    assert not isinstance(got, SurfaceError), (got.kind, got.found)
    assert got.version == new
    assert calls


def test_a_reader_waits_through_many_reads_while_the_transaction_stays_half_applied(tmp_path):
    s = started(tmp_path / "store", kind="scat", instance=INSTANCE, lock_wait=1)
    old = _land(s, "concerns/a.md")
    new = _land(s, "concerns/b.md")
    _set_ref(s, gitstore.WRITTEN_REF, old)
    lock = _lock(s, gitstore.WRITTEN_REF, new)
    calls = []
    real = s.store._refs

    def slow(
        repo,
    ):  # each read is slow, as on a loaded machine: fifty of them outlast the wait in real time
        time.sleep(0.05)
        return real(repo)

    s.store._refs = slow

    def unsettled(refs):  # the writer is slow: fifty reads see the pair torn before it finishes
        calls.append(1)
        if len(calls) == 50:
            _finish(s, gitstore.WRITTEN_REF, lock)

    s.store.clock = _Clock()  # frozen: the reads take no time on the store's clock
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

    s.store.clock = _Clock()  # frozen: the reads take no time on the store's clock
    s.store.on_unsettled = unsettled
    got = _state(s)
    assert isinstance(got, SurfaceError) and got.kind == outside.OUTSIDE_CHANGE, got
    assert calls == [1]


# ---- a lock that stays: the wait is bounded by `lock_wait`, on the store's clock -----------------------------

REMOVE = (
    "a landing is in progress or a git process stopped mid-move; if no git process runs, remove "
)


def _half_applied(tmp_path, **settings):
    s = started(tmp_path / "store", kind="scat", instance=INSTANCE, **settings)
    old = _land(s, "concerns/a.md")
    new = _land(s, "concerns/b.md")
    _set_ref(s, gitstore.WRITTEN_REF, old)
    return s, new, _lock(s, gitstore.WRITTEN_REF, new)


def test_a_lock_that_clears_within_the_wait_is_read_through(tmp_path):
    s, new, lock = _half_applied(tmp_path, lock_wait=10)
    clock = s.store.clock = _Clock()
    calls = []

    def unsettled(refs):
        calls.append(1)
        clock.now += 1
        if len(calls) == 9 and lock.exists():  # cleared after 9 seconds: inside the wait
            _finish(s, gitstore.WRITTEN_REF, lock)

    s.store.on_unsettled = unsettled
    got = _state(s)
    assert not isinstance(got, SurfaceError), (got.kind, got.found)
    assert got.version == new


def test_a_lock_that_stays_is_refused_after_the_wait_naming_the_lock_file(tmp_path):
    s, _, lock = _half_applied(tmp_path, lock_wait=10)
    clock = s.store.clock = _Clock()
    calls = []

    def unsettled(refs):
        calls.append(1)
        assert len(calls) < 10_000, "the wait on a held lock is not bounded"
        clock.now += 1

    s.store.on_unsettled = unsettled
    got = _state(s)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got
    one_line(got.found)
    assert REMOVE + forms.shown(str(lock)) in got.found, got.found
    assert len(calls) == 10  # ten seconds on the store's clock, one a read
    assert lock.exists()  # nothing removed by the store


def test_a_lock_wait_of_0_refuses_at_the_first_read_under_a_lock(tmp_path):
    s, _, lock = _half_applied(tmp_path, lock_wait=0)
    s.store.clock = _Clock()
    calls = []

    def unsettled(refs):
        calls.append(1)
        raise AssertionError("a lock wait of 0 read the refs again under a lock")

    s.store.on_unsettled = unsettled
    got = _state(s)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got
    assert forms.shown(str(lock)) in got.found and calls == []


def test_a_change_made_outside_is_never_reported_while_a_lock_is_held(tmp_path):
    s = started(tmp_path / "store", kind="scat", instance=INSTANCE, lock_wait=5)
    written = _land(s, "concerns/a.md")
    repo = _git(s)
    tree = repo.run("rev-parse", written + "^{tree}").stdout.strip()
    made = repo.run(
        "commit-tree", tree, "-p", written, "-m", "made outside",
        env={"GIT_AUTHOR_NAME": "M", "GIT_AUTHOR_EMAIL": "m@x", "GIT_COMMITTER_NAME": "M",
             "GIT_COMMITTER_EMAIL": "m@x"},
    ).stdout.strip()  # fmt: skip
    _set_ref(s, gitstore.STATE_REF, made)
    lock = _lock(s, gitstore.WRITTEN_REF, written)
    clock = s.store.clock = _Clock()

    def unsettled(refs):
        clock.now += 1

    s.store.on_unsettled = unsettled
    got = _state(s)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got  # never OUTSIDE_CHANGE
    assert forms.shown(str(lock)) in got.found


def test_a_torn_pair_with_no_lock_is_read_again_with_no_limit_whatever_the_clock(tmp_path):
    s = started(tmp_path / "store", kind="scat", instance=INSTANCE, lock_wait=1)
    _land(s, "concerns/a.md")
    store = s.store
    real = store._refs
    reads = [0]

    def refs(repo):  # a writer landing without pause: each read sees a different torn pair
        reads[0] += 1
        got = dict(real(repo))
        if reads[0] < 600:
            got[gitstore.WRITTEN_REF] = f"{reads[0]:040x}"
        return got

    clock = store.clock = _Clock()

    def unsettled(refs):
        clock.now += 100  # far past the lock wait: no lock is held, so the wait does not bound this

    store._refs = refs
    store.on_unsettled = unsettled
    got = _state(s)
    assert not isinstance(got, SurfaceError), (got.kind, got.found)
    assert reads[0] >= 600
