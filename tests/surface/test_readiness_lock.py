"""A ref lock held anywhere in the instance's repository is a busy store, in line or out of line (hosted
readiness, the residual of item 1).

`GitStore.held_lock(instance)` reads, and never writes, whether any ref lock (`*.lock` under the repository's
`refs/`, or `packed-refs.lock`) is held. The probe asks it after the store's settings read: a lock still held
after the store's wait on it (`lock_wait`) is busy, whatever the pair of refs looks like; a lock that goes in
that time (the service's own landing) is not.

A lock file has no owner: a stale one (a git process that died mid-move) cannot be told from one held by a
live process, so it is treated as held, which is what a landing does too (it refuses, naming the file to
remove once no git process runs).
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest
from byoo_surface.stores import git as gitstore
from test_readiness import INSTANCE, Served
from test_readiness_busy import LOGGER, _started, _warnings

HERE = Path(__file__).resolve().parent


class LiveLock:
    """git in a process of its own, in the middle of a ref transaction on the version ref (the refs stay in
    line: the update is to the value it already has); the lock is really held until `let_go`."""

    def __init__(self, git_dir: Path, version: str):
        self.lock = git_dir / (gitstore.STATE_REF + ".lock")
        self.proc = subprocess.Popen(
            [gitstore.program(), f"--git-dir={git_dir}", "update-ref", "--stdin"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        script = f"start\nupdate {gitstore.STATE_REF} {version} {version}\nprepare\n"
        self.proc.stdin.write(script.encode())
        self.proc.stdin.flush()
        deadline = time.monotonic() + 8
        while not self.lock.exists():
            assert time.monotonic() < deadline, "the second process did not take the lock"
            time.sleep(0.02)

    def let_go(self) -> None:
        self.proc.stdin.close()
        self.proc.wait(10)
        self.proc.stdout.close()
        self.proc.stderr.close()
        assert not self.lock.exists()


def _repository(s) -> tuple[Path, str]:
    repo = s.store.repository(INSTANCE)
    return Path(repo.path), repo.refs(gitstore.STATE_REF)[gitstore.STATE_REF]


def test_a_real_lock_another_process_holds_with_the_refs_in_line_is_busy_after_the_wait(
    tmp_path, caplog
):
    caplog.set_level(logging.WARNING, logger=LOGGER)
    s = _started(tmp_path / "store", lock_wait=0.3)
    git_dir, version = _repository(s)
    with Served(s) as h:
        assert h.ask().status_code == 200
        other = LiveLock(git_dir, version)
        try:
            got = h.ask(token="t-ana")
            named = [m for m in _warnings(caplog) if str(other.lock) in m]
        finally:
            other.let_go()
        after = h.ask()
    assert got.status_code == 503 and got.content == b"", got
    assert set(got.headers) <= {"content-length", "date"}, dict(got.headers)
    assert str(other.lock) not in " ".join(got.headers.values())
    assert named and all("busy" in m for m in named), _warnings(caplog)
    assert after.status_code == 200


def test_a_lock_the_service_s_own_landing_holds_for_a_moment_is_waited_for_with_the_refs_in_line(
    tmp_path,
):
    s = _started(tmp_path / "store", lock_wait=5)
    git_dir, _version = _repository(s)
    lock = git_dir / (gitstore.STATE_REF + ".lock")
    h = Served(s)  # the service reads the instance when it is made: before the lock is taken
    lock.write_text("")
    timer = threading.Timer(0.4, lock.unlink)
    timer.start()
    try:
        with h:
            began = time.monotonic()
            got = h.ask()
            waited = time.monotonic() - began
    finally:
        timer.join()
    assert got.status_code == 200 and got.content == b"", got
    assert waited >= 0.3, "the probe did not wait for the lock"


def test_a_stale_lock_file_cannot_be_told_from_a_held_one_and_is_busy_the_same(tmp_path, caplog):
    caplog.set_level(logging.WARNING, logger=LOGGER)
    s = _started(tmp_path / "store", lock_wait=0.3)
    git_dir, _version = _repository(s)
    stale = git_dir / "refs" / "byoo" / "left-behind.lock"
    with Served(s) as h:
        assert h.ask().status_code == 200
        stale.write_text("")
        got = h.ask()
        named = [m for m in _warnings(caplog) if str(stale) in m]
        stale.unlink()
        after = h.ask()
    assert got.status_code == 503 and got.content == b"", got
    assert named, _warnings(caplog)
    assert after.status_code == 200


def _files(root: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        h.update(p.relative_to(root).as_posix().encode())
        if p.is_file():
            h.update(p.read_bytes())
    return h.hexdigest()


def test_held_lock_names_a_lock_under_refs_at_any_depth_and_the_packed_refs_lock(tmp_path):
    s = _started(tmp_path / "store", lock_wait=0)
    git_dir, _version = _repository(s)
    assert s.store.held_lock(INSTANCE) is None
    deep = git_dir / "refs" / "a" / "b" / "c" / "x.lock"
    deep.parent.mkdir(parents=True)
    deep.write_text("")
    assert s.store.held_lock(INSTANCE) == deep
    deep.unlink()
    packed = git_dir / "packed-refs.lock"
    packed.write_text("")
    assert s.store.held_lock(INSTANCE) == packed


def test_held_lock_ignores_a_lock_file_outside_refs(tmp_path):
    s = _started(tmp_path / "store", lock_wait=0)
    git_dir, _version = _repository(s)
    (git_dir / "objects" / "ab").mkdir(exist_ok=True)
    (git_dir / "objects" / "ab" / "x.lock").write_text("")
    (git_dir / "config.lock").write_text("")
    assert s.store.held_lock(INSTANCE) is None


def test_held_lock_of_an_instance_with_no_repository_is_none_and_it_makes_none(tmp_path):
    s = _started(tmp_path / "store", lock_wait=0)
    assert s.store.held_lock("never-started") is None
    assert not list((tmp_path / "store").glob("never-started*"))


def test_held_lock_writes_nothing(tmp_path):
    s = _started(tmp_path / "store", lock_wait=0)
    git_dir, _version = _repository(s)
    (git_dir / "refs" / "byoo" / "x.lock").write_text("held")
    before = _files(tmp_path / "store")
    for _ in range(3):
        assert s.store.held_lock(INSTANCE) is not None
    assert _files(tmp_path / "store") == before


SCAN = r"""
import json, os, sys, time
from pathlib import Path
from byoo_surface.stores.git import GitStore

store = GitStore(Path(sys.argv[1]))
began = time.monotonic()
found = store.held_lock("big")
took = time.monotonic() - began
print(json.dumps({"found": str(found), "took": took}), flush=True)
os._exit(0)
"""


def test_held_lock_scans_a_hundred_thousand_refs_in_about_a_second_and_never_walks_objects(
    tmp_path,
):
    """The refs are made here (the whole of them under BYOO_FULL, a fifth otherwise); the scan runs in a
    process of its own, killed at 10 seconds."""
    folders = 500 if os.environ.get("BYOO_FULL") == "1" else 100
    git_dir = Path(gitstore.GitStore(tmp_path / "store").repository("big").path)
    for d in range(folders):
        folder = git_dir / "refs" / "many" / f"d{d:04d}"
        folder.mkdir(parents=True)
        for f in range(200):
            os.close(os.open(folder / f"r{f:04d}", os.O_CREAT | os.O_WRONLY))
    last = git_dir / "refs" / "many" / f"d{folders - 1:04d}" / "zz.lock"
    last.write_text("")
    (git_dir / "objects" / "ab").mkdir(exist_ok=True)
    (git_dir / "objects" / "ab" / "not-a-ref.lock").write_text("")
    try:
        done = subprocess.run(
            [sys.executable, "-c", SCAN, str(tmp_path / "store")],
            env={"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(HERE)},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=10,
            check=False,
        )
    except subprocess.TimeoutExpired:
        pytest.fail("the scan did not end in 10 seconds")
    got = json.loads(done.stdout.decode().strip().splitlines()[-1])
    assert got["found"] == str(last), got
    assert got["took"] < 1.0, got
