"""The probe's wait on a held lock looks at the lock, not at the whole of `refs/` again and again.

The first look is a scan (`GitStore.held_lock`); while the lock it found is still there, each further look
is one stat of that same file; the scan is made again only when that file is gone, which also finds a lock
that moved (a second one taken as the first was let go). So a stale lock in a repository of a hundred
thousand refs costs a probe one scan and a stat every 25 ms, not a scan every 25 ms.
"""

from __future__ import annotations

import os
import threading
import time
from pathlib import Path

from byoo_surface.mcp.server import Service
from byoo_surface.stores import git as gitstore
from support import budgets
from test_readiness import INSTANCE
from test_readiness_busy import _started


def _many_refs(git_dir: Path) -> None:
    """A hundred thousand ref files under BYOO_FULL, a fifth of that otherwise."""
    folders = 500 if os.environ.get("BYOO_FULL") == "1" else 100
    for d in range(folders):
        folder = git_dir / "refs" / "many" / f"d{d:04d}"
        folder.mkdir(parents=True)
        for f in range(200):
            os.close(os.open(folder / f"r{f:04d}", os.O_CREAT | os.O_WRONLY))


def _spied(s) -> list[float]:
    """The store's `held_lock`, counted: the times of its calls, and how long each took."""
    calls: list[float] = []
    real = s.store.held_lock

    def spy(instance):
        began = time.monotonic()
        try:
            return real(instance)
        finally:
            calls.append(time.monotonic() - began)

    s.store.held_lock = spy
    return calls


def test_a_stale_lock_in_a_large_repository_costs_one_scan_and_then_stats(tmp_path):
    s = _started(tmp_path / "store", lock_wait=1.0)
    git_dir = Path(s.store.repository(INSTANCE).path)
    _many_refs(git_dir)
    service = Service(s, INSTANCE)
    stale = git_dir / "refs" / "many" / "d0000" / "left-behind.lock"
    stale.write_text("")
    calls = _spied(s)
    began = time.monotonic()
    assert service.ready() is False
    waited = time.monotonic() - began
    # 0.9 is a floor, not a budget: the probe must have waited out the store's 1 s lock_wait
    assert waited >= 0.9, "the probe did not wait the store's time on the lock"
    assert len(calls) == 1, f"{len(calls)} scans in {waited:.2f} s: one was due"


def test_a_lock_that_moves_is_found_by_the_scan_made_when_the_first_is_gone(tmp_path):
    s = _started(tmp_path / "store", lock_wait=1.0)
    git_dir = Path(s.store.repository(INSTANCE).path)
    _many_refs(git_dir)
    service = Service(s, INSTANCE)
    first = git_dir / "refs" / "many" / "d0000" / "one.lock"
    second = git_dir / "refs" / "byoo" / "two.lock"
    first.write_text("")
    calls = _spied(s)

    def move():
        second.write_text("")
        first.unlink()

    timer = threading.Timer(0.3, move)
    timer.start()
    try:
        assert service.ready() is False
    finally:
        timer.join()
    assert second.exists() and len(calls) == 2, len(calls)


def test_a_lock_that_goes_and_is_not_replaced_ends_the_wait_at_once(tmp_path):
    wait = 10.0  # the store's lock_wait: above the scaled bound below at every factor up to FACTOR_LIMIT
    s = _started(tmp_path / "store", lock_wait=wait)
    git_dir = Path(s.store.repository(INSTANCE).path)
    service = Service(s, INSTANCE)
    lock = git_dir / (gitstore.STATE_REF + ".lock")
    lock.write_text("")
    timer = threading.Timer(0.3, lock.unlink)
    timer.start()
    began = time.monotonic()
    try:
        assert service.ready() is True
    finally:
        timer.join()
    # capped below the 10 s lock_wait, the delay of a probe that waited it out instead of ending when the lock went
    assert time.monotonic() - began < min(budgets.seconds(2.0), wait)
