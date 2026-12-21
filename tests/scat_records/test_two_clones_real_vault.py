"""Two real git clones of a real vault (WP5d-U10; the gap named in WP5d-review.md, R-5 and "What was left").

`test_two_clones.py` copies the 13-page vault into two folders and merges by copying files. Here the vault is the
71-page `required` sub-vault of node-pages, in a scratch git repository, and the clones are made by `git clone`:

1. both clones adopt the same vault, at different clock times and as different actors, and commit the store;
2. the clones are merged by `git merge` (the store files do not collide: one file per record, named by its id;
   the one file they share, the empty-store marker, is the same bytes, so git takes it);
3. `reconcile` reports one fork per page above the initial status (the count is derived from the vault);
4. ONE status change per affected page, its `from` the `to` of a head (F2), clears every fork: `reconcile` is clean;
5. every record of both clones is kept, and the page files are untouched throughout.

Skipped where `git` is missing. No sample vault is written: the scratch repository holds a copy.
"""

from __future__ import annotations

import io
import shutil
import subprocess
from pathlib import Path

import pytest
from adoptkit import SAMPLES, Ticker, git
from scat_tools import records
from scat_tools.vault import read_vault

from byoo.records import RecordStatusReader, RecordStore

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")

SOURCE = SAMPLES["node-pages"][0] / "required"
INITIAL = records.initial_status()


def clone_of(origin: Path, where: Path) -> Path:
    subprocess.run(
        ["git", "clone", "-q", str(origin), str(where)], check=True, capture_output=True, text=True
    )
    return where


def records_in(root: Path) -> dict[str, str]:
    """Record id to the actor, for every record the store holds."""
    store = RecordStore(records.store_path(root), records.declaration())
    return {r.id: str(r.get("by")) for r in store.records()}


def store_files(root: Path) -> set[str]:
    return {p.name for p in records.store_path(root).iterdir()}


def merge(into: Path, other: Path) -> str:
    git(into, "fetch", "-q", str(other), "HEAD")
    return git(into, "merge", "-q", "--no-edit", "FETCH_HEAD")


@pytest.fixture
def clones(tmp_path):
    """The origin (a repository of the copied vault) and two clones that each adopted and committed, unmerged."""
    origin = tmp_path / "origin"
    shutil.copytree(SOURCE, origin)
    git(origin, "init", "-q", "-b", "main")
    git(origin, "add", "-A")
    git(origin, "commit", "-q", "-m", "the vault")
    a = clone_of(origin, tmp_path / "clone-a")
    b = clone_of(origin, tmp_path / "clone-b")
    records.adopt(a, actor="alice", clock=Ticker("2026-12-21T10:00:00+00:00"))
    records.adopt(b, actor="bob", clock=Ticker("2026-12-21T11:30:00+00:00"))
    for root, who in ((a, "alice"), (b, "bob")):
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", f"{who} adopts")
    return origin, a, b


def above_initial(root: Path) -> dict[str, str]:
    return {n: s for n, s in records.VaultPages(root).pages().items() if s and s != INITIAL}


def test_two_git_clones_that_adopt_merge_to_one_fork_per_page_and_one_change_per_page_clears_it(
    clones,
):
    _origin, a, b = clones
    above = above_initial(a)
    assert above == above_initial(b)
    assert len(above) > 60, "the 71-page vault has most of its pages above the initial status"
    only_a, only_b = records_in(a), records_in(b)
    assert len(only_a) == len(only_b) == len(above)
    assert not set(only_a) & set(only_b), "two adoptions at different times share no record id"
    assert records.reconcile(a) == () and records.reconcile(b) == ()

    merged = merge(a, b)
    assert "CONFLICT" not in merged
    assert git(a, "status", "--porcelain") == ""
    held = records_in(a)
    assert held == {**only_a, **only_b}, "every record of both clones is kept"
    assert set(held.values()) == {"alice", "bob"}

    found = records.reconcile(a)
    assert {(f.kind, f.subject) for f in found} == {("fork", n) for n in above}
    assert len(found) == len(above)
    for finding in found:
        assert len(finding.records) == 2
        assert {held[i] for i in finding.records} == {"alice", "bob"}

    clock = Ticker("2026-12-21T13:00:00+00:00")
    remaining = len(above)
    for count, (name, status) in enumerate(sorted(above.items()), start=1):
        code = records.main(
            ["status-change", "--vault", str(a), "--subject", name]
            + ["--from", status, "--to", status, "--actor", "alice"],
            clock=clock,
            stdout=io.StringIO(),
            stderr=io.StringIO(),
        )
        assert code == 0, name
        remaining -= 1
        if count in (
            1,
            len(above) // 2,
        ):  # reconcile loads every record: not at each of the 67 steps
            assert len(records.reconcile(a)) == remaining, count
    assert records.reconcile(a) == ()
    # every cleared page now reads as the status the clearing change wrote (one load of the store for all)
    held_now = RecordStore(records.store_path(a), records.declaration()).records()
    reader = RecordStatusReader(held_now, fallback=INITIAL)
    assert {n: reader.read_status(n) for n in above} == above

    after = records_in(a)
    assert len(after) == len(only_a) + len(only_b) + len(above), "one new record per page"
    assert {i: who for i, who in after.items() if i in held} == held, "no earlier record changed"
    assert (
        records.main(["check", "--vault", str(a)], stdout=io.StringIO(), stderr=io.StringIO()) == 0
    )
    # the pages were never written: git sees changes in the store only
    changed = git(a, "status", "--porcelain").splitlines()
    assert changed and all(".byoo/records/" in line for line in changed)
    assert git(a, "diff", "--stat", "HEAD", "--", ".", ":(exclude).byoo") == ""


def test_the_merge_the_other_way_round_holds_the_same_records_and_the_same_forks(clones):
    _origin, a, b = clones
    above = above_initial(a)
    merge(b, a)
    assert records_in(b) == {**records_in(a), **records_in(b)} and len(records_in(b)) == 2 * len(
        above
    )
    assert {(f.kind, f.subject) for f in records.reconcile(b)} == {("fork", n) for n in above}
    merge(a, b)
    assert store_files(a) == store_files(b), (
        "both clones hold the same files after merging each other"
    )


def test_a_status_change_whose_from_is_no_heads_to_is_refused_and_the_fork_stays(clones):
    _origin, a, b = clones
    merge(a, b)
    above = above_initial(a)
    name, status = min(above.items())
    wrong = next(s for s in records.status_set() if s != status)
    before = store_files(a)
    err = io.StringIO()
    code = records.main(
        ["status-change", "--vault", str(a), "--subject", name]
        + ["--from", wrong, "--to", status, "--actor", "alice"],
        clock=Ticker("2026-12-21T13:00:00+00:00"),
        stdout=io.StringIO(),
        stderr=err,
    )
    assert code == 3
    assert "found:" in err.getvalue() and wrong in err.getvalue()
    assert store_files(a) == before
    assert {(f.kind, f.subject) for f in records.reconcile(a)} == {("fork", n) for n in above}


def test_a_change_that_clears_one_fork_leaves_the_others_and_the_pages_as_they_were(clones):
    _origin, a, b = clones
    merge(a, b)
    above = above_initial(a)
    name, status = min(above.items())
    pages_before = {p.path: p.status for p in read_vault(a).pages}
    code = records.main(
        ["status-change", "--vault", str(a), "--subject", name]
        + ["--from", status, "--to", status, "--actor", "alice"],
        clock=Ticker("2026-12-21T13:00:00+00:00"),
        stdout=io.StringIO(),
        stderr=io.StringIO(),
    )
    assert code == 0
    assert {(f.kind, f.subject) for f in records.reconcile(a)} == {
        ("fork", n) for n in above if n != name
    }
    assert {p.path: p.status for p in read_vault(a).pages} == pages_before


def test_a_fork_cleared_by_a_change_to_another_status_reads_as_that_status(clones):
    """The clearing change of the main test writes the status the page already has; here one writes a different
    status, so the head's `to` is told from its `from` (the page file is not edited: reconcile then names that)."""
    _origin, a, b = clones
    merge(a, b)
    above = above_initial(a)
    name, status = min(above.items())
    new = next(s for s in records.status_set() if s not in (status, INITIAL))
    code = records.main(
        ["status-change", "--vault", str(a), "--subject", name]
        + ["--from", status, "--to", new, "--actor", "alice"],
        clock=Ticker("2026-12-21T13:00:00+00:00"),
        stdout=io.StringIO(),
        stderr=io.StringIO(),
    )
    assert code == 0
    store = RecordStore(records.store_path(a), records.declaration())
    marked = RecordStatusReader(store, fallback=INITIAL).read_status_marked(name)
    assert (marked.status, marked.source) == (new, "record")
    others = {n for n in above if n != name}
    assert {(f.kind, f.subject) for f in records.reconcile(a)} == {
        ("unrecorded-status", name),
        *(("fork", n) for n in others),
    }
