"""R-5: two real git clones append and merge with no manual editing (layout L3, one file per record)."""

from __future__ import annotations

import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

import pytest

from byoo.records import RecordStore, forks

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")

ENV = {
    **os.environ,
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.org",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.org",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
}
REL = Path(".byoo") / "records"


def git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    done = subprocess.run(
        ["git", *args], cwd=cwd, env=ENV, capture_output=True, text=True, check=False
    )
    if check:
        assert done.returncode == 0, f"git {' '.join(args)}: {done.stdout}{done.stderr}"
    return done


def commit_all(cwd: Path, message: str) -> None:
    git(cwd, "add", "-A")
    git(cwd, "commit", "-q", "-m", message)


def store_of(clone: Path, who: str, at: str = "2026-01-02T00:00:00+00:00") -> RecordStore:
    return RecordStore(clone / REL, actor=lambda: who, clock=lambda: datetime.fromisoformat(at))


@pytest.fixture
def clones(tmp_path):
    origin = tmp_path / "origin"
    origin.mkdir()
    git(origin, "init", "-q", "-b", "main")
    base = RecordStore(origin / REL, actor=lambda: "seed")
    base.append("SignOff", over="seed", at="2026-01-01T00:00:00+00:00")
    base.status_change("page-a", "one", at="2026-01-01T00:00:01+00:00")
    commit_all(origin, "seed")
    out = []
    for name in ("alice", "bob"):
        dest = tmp_path / name
        git(tmp_path, "clone", "-q", str(origin), str(dest))
        out.append(dest)
    return out


def merge(into: Path, other: Path, check: bool = True) -> subprocess.CompletedProcess:
    git(into, "fetch", "-q", str(other), "main")
    return git(into, "merge", "-q", "--no-edit", "FETCH_HEAD", check=check)


def files(clone: Path) -> dict[str, bytes]:
    return {p.name: p.read_bytes() for p in (clone / REL).glob("*.ttl")}


def test_different_records_in_two_clones_merge_without_conflict_and_both_are_held(clones):
    alice, bob = clones
    a = store_of(alice, "alice").append(
        "Waiver", constraint="c-a", subject="page-a", justification="from alice"
    )
    commit_all(alice, "alice appends")
    b = store_of(bob, "bob").status_change("page-b", "one")
    commit_all(bob, "bob appends")
    done = merge(alice, bob)
    assert done.returncode == 0
    held = {r.id for r in RecordStore(alice / REL).records()}
    assert {a.id, b.id} <= held and len(held) == 4
    merge(bob, alice)
    assert files(alice) == files(bob)
    assert git(alice, "status", "--porcelain").stdout == ""


def test_the_same_record_appended_byte_identically_in_both_clones_is_one_record(clones):
    alice, bob = clones
    args = {
        "constraint": "c",
        "subject": "page-a",
        "justification": "same",
        "by": "carol",
        "at": "2026-03-03T03:03:03+00:00",
    }
    ra = RecordStore(alice / REL).append("Waiver", **args)
    rb = RecordStore(bob / REL).append("Waiver", **args)
    assert ra.id == rb.id
    commit_all(alice, "a")
    commit_all(bob, "b")
    merge(alice, bob)
    held = RecordStore(alice / REL).records()
    assert [r.id for r in held].count(ra.id) == 1 and len(held) == 3
    assert len(files(alice)) == 3


def test_a_second_merge_is_a_no_op(clones):
    alice, bob = clones
    store_of(alice, "alice").append("SignOff", over="x")
    commit_all(alice, "a")
    store_of(bob, "bob").append("SignOff", over="y")
    commit_all(bob, "b")
    merge(alice, bob)
    head = git(alice, "rev-parse", "HEAD").stdout
    before = files(alice)
    merge(alice, bob)
    assert git(alice, "rev-parse", "HEAD").stdout == head
    assert files(alice) == before


def test_same_subject_from_the_same_status_in_both_clones_merges_and_is_a_fork_until_followed(
    clones,
):
    alice, bob = clones
    ra = store_of(alice, "alice").status_change("page-a", "two", from_="one")
    commit_all(alice, "a")
    rb = store_of(bob, "bob").status_change("page-a", "three", from_="one")
    commit_all(bob, "b")
    assert merge(alice, bob).returncode == 0
    store = RecordStore(alice / REL)
    found = forks(store)
    assert len(found) == 1
    assert found[0].subject == "page-a"
    assert set(found[0].ids) == {ra.id, rb.id}
    # a fork stays reported across further unrelated appends and a re-merge
    store.append("SignOff", over="elsewhere")
    assert len(forks(store)) == 1
    # a status change that follows both heads clears it
    done = store.status_change("page-a", "three", from_="three")  # a fork: name one head's `to`
    assert set(done["after"]) == {ra.id, rb.id}
    assert forks(store) == ()
    commit_all(alice, "resolve")
    merge(bob, alice)
    assert forks(RecordStore(bob / REL)) == ()
    assert files(alice) == files(bob)
