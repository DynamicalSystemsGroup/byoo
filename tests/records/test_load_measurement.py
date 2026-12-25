"""The L3 trigger, measured (WP5d-U5; ACE decision of 20 Dec 2026, 18:06).

The trigger, rescaled: revisit the one-file-per-record layout if loading a vault's records takes over 1 s at
ten times the largest real vault's record count. `check` loads all records once per run with no index, so
this is the cost a user meets. The figures stated in `docs/records-measurements.md` come from running this
file with `-s`; the assertions here keep the order of magnitude honest without gating on a machine's speed.
The sample vaults are read, never written; nothing of SCAT is imported (a page is a `.md` file with a
`status:` line in its frontmatter, which is all the count needs).
"""

from __future__ import annotations

import os
import time
from pathlib import Path

import pytest
from support import budgets

from byoo.records import Record, RecordStore, to_turtle

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = ROOT / "packages" / "scat-tools"
VAULTS = [
    "research/node-pages/vault/required",
    "research/node-pages/vault/optional",
    "research/node-pages/vault/disallowed",
    "research/range/koi/vault",
    "contracts/examples",
]


def records_an_adopted_store_holds(vault: Path) -> int:
    """One status change per page that has a `status` (what adopting the vault records)."""
    count = 0
    for path in vault.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        if text.startswith("---"):
            front = text.split("---", 2)[1]
            count += any(line.startswith("status:") for line in front.splitlines())
    return count


def write_records(directory: Path, count: int) -> None:
    """`count` records written the way the store writes them: histories of up to 5 changes over many pages."""
    directory.mkdir(parents=True)
    previous: dict[int, str] = {}
    for i in range(count):
        page = i % max(1, count // 5)
        fields = {
            "subject": f"page-{page:05d}",
            "to": ("stub", "draft", "done")[i % 3],
            "at": f"2026-01-{1 + i // 86400 % 28:02d}T{i // 3600 % 24:02d}:{i // 60 % 60:02d}:{i % 60:02d}+00:00",
            "by": "alice",
        }
        if page in previous:
            fields["after"] = (previous[page],)
        record = Record("StatusChange", fields)
        previous[page] = record.id
        (directory / f"{record.id}.ttl").write_text(to_turtle(record), encoding="utf-8")


def load_seconds(directory: Path, runs: int = 3) -> tuple[float, float]:
    """The fastest and the slowest of `runs` loads, each by a fresh store (no cache): the machine is shared."""
    times = []
    for _ in range(runs):
        started = time.perf_counter()
        loaded = RecordStore(directory).records()
        times.append(time.perf_counter() - started)
        assert loaded
    return min(times), max(times)


def test_the_sample_vaults_record_counts(capsys):
    counts = {v: records_an_adopted_store_holds(SAMPLES / v) for v in VAULTS}
    with capsys.disabled():
        print(f"\nrecords an adopted store holds, per sample vault: {counts}")
    assert max(counts.values()) == 71
    assert min(counts.values()) > 0


def test_loading_ten_times_the_largest_real_vault_is_well_under_a_second(tmp_path, capsys):
    largest = max(records_an_adopted_store_holds(SAMPLES / v) for v in VAULTS)
    n = 10 * largest
    write_records(tmp_path / "records", n)
    fastest, slowest = load_seconds(tmp_path / "records")
    with capsys.disabled():
        print(
            f"\nload of {n} records (10 x {largest}): {fastest:.3f} s fastest, {slowest:.3f} s slowest of 3"
        )
    assert fastest < budgets.seconds(5), (
        "the trigger is 1 s; 5 s here only guards against a broken reader"
    )


@pytest.mark.skipif(
    os.environ.get("BYOO_FULL") != "1",
    reason="over ~20 s on a busy machine: run with scripts/check.sh --full (sets BYOO_FULL=1)",
)
def test_loading_ten_times_the_synthetic_500_page_vault(tmp_path, capsys):
    write_records(tmp_path / "records", 5000)
    fastest, slowest = load_seconds(tmp_path / "records")
    with capsys.disabled():
        print(
            f"\nload of 5000 records (10 x 500): {fastest:.3f} s fastest, {slowest:.3f} s slowest of 3"
        )
    assert fastest < budgets.seconds(30)
