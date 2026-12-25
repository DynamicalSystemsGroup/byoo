"""A busy store is not ready (hosted readiness, item 1).

`Service.ready` took every error of the store for an answer (`except Stop: return True`). A store that
answers `surface:busy` (another process holds a ref lock of the instance's repository, and has held it for the
store's `lock_wait`) or `surface:raised` (the service cannot read a ref folder of its own repository) does
not answer for the instance: readiness is 503 and the log names why, with the lock file named in the log
only (the HTTP answer keeps an empty body and says nothing). The store's other refusals (an outside change,
for one) are still an answer: the service is alive and a restart would not mend them.

The service holds no lock of its own on the store while it serves. A lock its own landing holds is held for
one ref transaction and is let go in a moment: the store waits for it (`lock_wait`) and the probe is answered
200; only a lock still held after the wait is `surface:busy`, and that one is another process's.

The live cases hold a real lock with a second process: git itself, in the middle of a ref transaction.
"""

from __future__ import annotations

import logging
import subprocess
import threading
import time
from pathlib import Path

import pytest
from byoo_surface.layer import operations
from byoo_surface.layer import store as layer_store
from byoo_surface.layer.refusals import (
    BAD_ARGUMENTS,
    BUSY,
    NO_INSTANCE,
    RAISED,
    SurfaceError,
    stop,
)
from byoo_surface.mcp import sdk
from byoo_surface.mcp.server import Service
from byoo_surface.stores import git as gitstore
from byoo_surface.stores.git import GitStore
from byoo_surface.stores.outside import OUTSIDE_CHANGE
from surface_kit import ANA, bindings_for, kind_installed, surface
from test_readiness import INSTANCE, Served, _memory_surface

LOGGER = "byoo_surface.mcp"


def _started(root: Path, lock_wait: float):
    s = surface(
        kind_installed("crates"),
        bindings=bindings_for("crates", INSTANCE),
        store=GitStore(root, lock_wait=lock_wait),
    )
    operations.start(s.session(ANA, INSTANCE), "crates", "the first state", "two")
    return s


def _out_of_line(s) -> tuple[Path, str]:
    """The instance's repository with its last-written ref gone (the pair of refs out of line, as in the
    middle of a landing), and the version it holds."""
    repo = s.store.repository(INSTANCE)
    version = repo.refs(gitstore.STATE_REF)[gitstore.STATE_REF]
    repo.run("update-ref", "-d", gitstore.WRITTEN_REF)
    return Path(repo.path), version


class OtherProcess:
    """git, in a process of its own, in the middle of a ref transaction: the lock of the last-written ref is
    really held until the process lets go (its input closed ends the transaction without applying it)."""

    def __init__(self, git_dir: Path, version: str):
        self.lock = git_dir / (gitstore.WRITTEN_REF + ".lock")
        self.proc = subprocess.Popen(
            [gitstore.program(), f"--git-dir={git_dir}", "update-ref", "--stdin"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.proc.stdin.write(f"start\ncreate {gitstore.WRITTEN_REF} {version}\nprepare\n".encode())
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


def _warnings(caplog) -> list[str]:
    return [
        r.getMessage() for r in caplog.records if r.name == LOGGER and r.levelno >= logging.WARNING
    ]


def test_a_ref_lock_another_process_holds_makes_the_probe_503_and_the_log_names_the_lock(
    tmp_path, caplog
):
    caplog.set_level(logging.WARNING, logger=LOGGER)
    s = _started(tmp_path / "store", lock_wait=0.3)
    git_dir, version = _out_of_line(s)
    with Served(s) as h:
        assert h.ask().status_code == 200  # out of line, with no lock held: the store answers
        other = OtherProcess(git_dir, version)
        try:
            got = h.ask(token="t-ana")
            head = h.ask("HEAD")
            named = [m for m in _warnings(caplog) if str(other.lock) in m]
        finally:
            other.let_go()
        after = h.ask()
    assert got.status_code == 503 and got.content == b"", got
    assert head.status_code == 503
    assert set(got.headers) <= {"content-length", "date"}, dict(got.headers)
    assert str(other.lock) not in " ".join(got.headers.values())
    assert named and all("busy" in m for m in named), _warnings(caplog)
    assert after.status_code == 200  # the lock let go: ready again


def test_a_lock_the_service_s_own_landing_holds_for_a_moment_is_waited_for_and_is_not_busy(
    tmp_path,
):
    s = _started(tmp_path / "store", lock_wait=5)
    git_dir, _version = _out_of_line(s)
    lock = git_dir / (gitstore.WRITTEN_REF + ".lock")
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


def _answering(error: SurfaceError | Exception, monkeypatch):
    s = _memory_surface()
    service = Service(s, INSTANCE)

    def settings(_instance):
        raise error

    monkeypatch.setattr(s.store, "settings", settings)
    return service


@pytest.mark.parametrize(
    ("kind", "ready"),
    [
        (BUSY, False),  # another process holds a ref lock: the store cannot answer
        (RAISED, False),  # the service cannot read its own repository's ref folders
        (
            OUTSIDE_CHANGE,
            True,
        ),  # the store answers: the instance was changed outside; a restart mends nothing
        (BAD_ARGUMENTS, True),
        (NO_INSTANCE, True),
    ],
)
def test_only_the_refusals_that_mean_the_store_cannot_answer_make_the_probe_not_ready(
    kind, ready, monkeypatch
):
    service = _answering(stop(kind, "found", "where", "required"), monkeypatch)
    assert service.ready() is ready


def test_a_busy_store_is_logged_with_the_lock_file_it_names(monkeypatch, caplog):
    caplog.set_level(logging.WARNING, logger=LOGGER)
    lock = "/volume/instance.git/refs/byoo/written.lock"
    service = _answering(
        stop(BUSY, "the ref lock is still held", "the refs", "no lock", detail={"lock": lock}),
        monkeypatch,
    )
    assert service.ready() is False
    assert any(lock in m and "surface:busy" in m for m in _warnings(caplog)), _warnings(caplog)


def test_a_busy_store_that_names_no_lock_is_still_not_ready_and_logged(monkeypatch, caplog):
    caplog.set_level(logging.WARNING, logger=LOGGER)
    service = _answering(stop(BUSY, "moved", "the refs", "none"), monkeypatch)
    assert service.ready() is False
    assert any("surface:busy" in m for m in _warnings(caplog)), _warnings(caplog)


def test_a_store_that_raises_a_plain_error_is_still_not_ready(monkeypatch):
    assert _answering(OSError("the volume is gone"), monkeypatch).ready() is False


def test_the_probe_s_bound_is_longer_than_the_store_s_default_wait_on_a_lock():
    """So that a lock held by another process is answered by the store (naming the lock) before the probe's
    own bound gives up on the read."""
    assert sdk.READY_BOUND > layer_store.LOCK_WAIT
