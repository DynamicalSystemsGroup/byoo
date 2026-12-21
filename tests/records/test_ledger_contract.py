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
        return self._ledger(ledger.store.directory)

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


def test_ledger_order_is_a_function_of_content_whatever_the_append_order(tmp_path):
    """ACE decision (A): records()/query() list by (at, id); two stores holding the same records list alike."""
    ws = [
        waiver(constraint="c-1", at="2026-01-03T00:00:00+00:00"),
        waiver(constraint="c-2", at="2026-01-01T00:00:00+00:00"),
        waiver(constraint="c-3", at="2026-01-02T00:00:00+00:00"),
        waiver(constraint="c-4", at="2026-01-02T00:00:00+00:00"),  # the same instant as c-3
        waiver(constraint="c-5", at="2026-01-02T00:00:00+00:00"),  # and as c-3 and c-4
    ]
    listings = []
    for n, order in enumerate((ws, ws[::-1], [ws[i] for i in (2, 4, 0, 3, 1)])):
        store = RecordStore(tmp_path / f"s{n}")
        ledger = RecordLedger(store, Waiver)
        for w in order:
            ledger.append(w)
        listings.append([w.constraint for w in ledger.records()])
        assert [w.constraint for w in ledger.query()] == listings[-1]
        assert [
            w.constraint for w in RecordLedger(RecordStore(store.directory), Waiver)
        ] == listings[-1]
        by_content = sorted(ws, key=lambda w: (w.at, w.id))
        assert listings[-1] == [w.constraint for w in by_content]
    assert listings[0] == listings[1] == listings[2]
    assert listings[0][0] == "c-2" and listings[0][-1] == "c-1"  # by instant first
    middle = [r for r in listings[0][1:4]]
    assert sorted(middle) == [
        "c-3",
        "c-4",
        "c-5",
    ]  # the three of one instant, ordered by id (not by append)


def test_apply_waivers_over_the_real_ledger_picks_the_lowest_waiver_id_among_same_instant_ones(
    tmp_path,
):
    """The ledger answers 'latest applicable': among waivers of one instant it lists by waiver id, so the first wins."""
    from byoo.tiers import Finding, Tier, TierSet, apply_waivers

    tiers = TierSet((Tier("beta", blocks=False, waivable=True, advisory=False),))
    ws = [waiver(justification=f"reason {i}", at="2026-01-01T00:00:00+00:00") for i in range(6)]
    lowest = min(w.id for w in ws)
    store_last = {}
    for n, appended in enumerate((ws, ws[::-1])):
        store = RecordStore(tmp_path / f"s{n}")
        ledger = RecordLedger(store, Waiver)
        for w in appended:
            ledger.append(w)
        (reported,) = apply_waivers(
            [Finding("c-1", "rec-1", "beta")], ledger, tiers, at="2026-02-01T00:00:00+00:00"
        )
        assert reported.waived and reported.waiver_id == lowest
        store_last[n] = store.records()[-1]["justification"]
    # a reader taking the last of the store's own listing may name another waiver: only the ledger answers
    assert store_last[0] == store_last[1]
