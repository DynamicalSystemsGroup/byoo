"""R-10: the records store's waiver ledger passes WP5c's ledger contract suite."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tiers"))

from ledger_contract import LedgerContract, waiver

from byoo.records import RecordLedger, RecordStore
from byoo.tiers import Waiver, WaiverLedger


class StoreHarness:
    """A restart reopens the same directory; a clone copies it; a merge unions the files (as git would)."""

    def __init__(self, root: Path):
        self.root = root
        self.n = 0

    def _dir(self) -> Path:
        self.n += 1
        return self.root / f"ledger-{self.n}"

    def _ledger(self, directory: Path) -> RecordLedger:
        return RecordLedger(RecordStore(directory), Waiver)

    def new(self):
        return self._ledger(self._dir())

    def reopen(self, ledger):
        # The append order is not in the store; a restart gives back the order the ledger listed.
        return RecordLedger(RecordStore(ledger.store.directory), Waiver, order=ledger.listing())

    def clone(self, ledger):
        dest = self._dir()
        if ledger.store.directory.exists():
            shutil.copytree(ledger.store.directory, dest)
        return self._ledger(dest)

    def merge(self, a, b):
        dest = self._dir()
        dest.mkdir()
        for src in (a.store.directory, b.store.directory):
            for f in src.glob("*.ttl"):
                target = dest / f.name
                if target.exists():
                    assert target.read_bytes() == f.read_bytes(), "same id, different bytes"
                else:
                    shutil.copy2(f, target)
        return self._ledger(dest)


class TestRecordLedger(LedgerContract):
    @pytest.fixture
    def harness(self, tmp_path):
        return StoreHarness(tmp_path)


def test_the_ledger_is_a_waiver_ledger(tmp_path):
    assert isinstance(RecordLedger(RecordStore(tmp_path / "l"), Waiver), WaiverLedger)


def test_the_ledger_stores_a_waiver_kind_record_in_the_store(tmp_path):
    store = RecordStore(tmp_path / "l")
    ledger = RecordLedger(store, Waiver)
    w = waiver(expires="2027-01-01T00:00:00+00:00")
    ledger.append(w)
    (rec,) = store.records()
    assert rec.kind == "Waiver"
    assert (rec["constraint"], rec["subject"], rec["by"], rec["at"], rec["expires"]) == (
        w.constraint,
        w.subject,
        w.by,
        w.at,
        w.expires,
    )


def test_an_instant_not_in_the_utc_form_is_refused_rather_than_changed(tmp_path):
    from byoo.records import Refused

    ledger = RecordLedger(RecordStore(tmp_path / "l"), Waiver)
    with pytest.raises(Refused):
        ledger.append(waiver(at="2026-01-01T05:00:00+05:00"))
    assert ledger.records() == ()


def test_two_git_clones_with_different_file_times_give_the_same_ledger_order(tmp_path):
    """File times are local (a clone resets them); the order of held records must not depend on them."""
    import os
    import subprocess

    if shutil.which("git") is None:
        pytest.skip("git is not installed")
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@example.org",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@example.org",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_SYSTEM": os.devnull,
    }

    def git(cwd, *args):
        done = subprocess.run(
            ["git", *args], check=False, cwd=cwd, env=env, capture_output=True, text=True
        )
        assert done.returncode == 0, done.stderr

    origin = tmp_path / "origin"
    origin.mkdir()
    git(origin, "init", "-q", "-b", "main")
    ledger = RecordLedger(RecordStore(origin / "records"), Waiver)
    for i in range(8):  # one instant for all: only the id can order them
        ledger.append(waiver(constraint=f"c-{i}"))
    git(origin, "add", "-A")
    git(origin, "commit", "-q", "-m", "seed")
    orders = []
    for name, sign in (("one", 1), ("two", -1)):
        dest = tmp_path / name
        git(tmp_path, "clone", "-q", str(origin), str(dest))
        files = sorted((dest / "records").glob("*.ttl"))
        for n, path in enumerate(files[::sign]):
            os.utime(path, ns=(10**18 + n * 10**9, 10**18 + n * 10**9))
        orders.append([w.id for w in RecordLedger(RecordStore(dest / "records"), Waiver).records()])
    assert orders[0] == orders[1]
    assert len(orders[0]) == 8
