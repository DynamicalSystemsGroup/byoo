"""R-14: provenance of the ANT snapshot.

Every file taken from ant-rdf is in the manifest with its source path, the commit and a digest; the
snapshot holds those files and no others; the licence notices are kept; the case that waits for the
chief engineer is not there; and where the clone is present the snapshot equals the clone's files.
The clone is only ever read as plain files (never by running a command inside it).
"""

from __future__ import annotations

import csv
import hashlib
import os
import shutil
from pathlib import Path

import ant_entry
import pytest

SNAPSHOT = Path(ant_entry.__file__).resolve().parent / "cases"
MANIFEST_NAME = "MANIFEST.tsv"
NOTICE_NAME = "NOTICE.md"
OWN_FILES = {MANIFEST_NAME, NOTICE_NAME}
"""The two files written here, not copied. Every other file in the snapshot is a copy and has a row."""

CLONE_VARIABLE = "BYOO_ANT_RDF_CLONE"
"""The environment variable that names a local clone of ant-rdf at COMMIT. The tests that compare the snapshot
with the clone skip when it is unset."""
COMMIT = "d71b34ea76413a44764623ee583852debfe4e067"
SOURCE_REPO = "github.com/mzargham/ant-rdf"
COLUMNS = ["path", "source_repo", "source_path", "commit", "sha256", "licence", "licence_file"]

LICENCE_FILES = {"CC0-1.0": "LICENSE-ONTOLOGY", "CC-BY-4.0": "LICENSE-DOCS"}
LICENCE_BY_KIND = {"ontology": "CC0-1.0", "instances": "CC-BY-4.0"}
"""ant-rdf's LICENSE.md: the ontology and its shapes are CC0, the case records are CC-BY-4.0."""

CASES = {"hotel-keys", "koi"}
"""The worked cases in the snapshot. koi is in by the chief engineer's answer (WP6-decisions.md: kept as
published, not pseudonymised)."""
EXCLUDED_CASES = ("scallops", "pi-learning")
"""Cases of ant-rdf that WP6 does not use: they must stay out."""
KOI_FILE_COUNT = 15


def clone_root() -> Path:
    """The clone named by the environment variable; the test skips when the variable is unset."""
    setting = os.environ.get(CLONE_VARIABLE)
    if not setting:
        pytest.skip(
            f"{CLONE_VARIABLE} is unset (set it to a local clone of ant-rdf at {COMMIT[:7]})"
        )
    return Path(setting)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rows(root: Path) -> list[dict[str, str]]:
    with (root / MANIFEST_NAME).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        assert reader.fieldnames == COLUMNS
        return list(reader)


def files_under(root: Path) -> set[str]:
    return {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}


def problems(root: Path) -> list[str]:
    """Everything wrong with a snapshot at `root`, one line each (empty when it is sound)."""
    found: list[str] = []
    rows = read_rows(root)
    listed = [row["path"] for row in rows]
    if len(listed) != len(set(listed)):
        found.append("a path is listed twice")
    for row in rows:
        target = root / row["path"]
        if not target.is_file():
            found.append(f"listed but missing: {row['path']}")
        elif digest(target) != row["sha256"]:
            found.append(f"digest differs: {row['path']}")
    present = files_under(root) - OWN_FILES
    for extra in sorted(present - set(listed)):
        found.append(f"not in the manifest: {extra}")
    return found


@pytest.fixture
def copy_of_snapshot(tmp_path: Path) -> Path:
    target = tmp_path / "cases"
    shutil.copytree(SNAPSHOT, target)
    return target


def test_the_snapshot_is_sound() -> None:
    assert problems(SNAPSHOT) == []


def test_every_row_names_its_source_and_commit() -> None:
    rows = read_rows(SNAPSHOT)
    assert rows
    for row in rows:
        assert row["source_repo"] == SOURCE_REPO
        assert row["source_path"] == row["path"], "the snapshot mirrors the clone's paths"
        assert row["commit"] == COMMIT
        assert len(row["sha256"]) == 64


def test_a_changed_byte_is_found(copy_of_snapshot: Path) -> None:
    victim = copy_of_snapshot / read_rows(copy_of_snapshot)[0]["path"]
    data = bytearray(victim.read_bytes())
    data[0] ^= 0x01
    victim.write_bytes(bytes(data))
    assert problems(copy_of_snapshot) == [f"digest differs: {victim.relative_to(copy_of_snapshot)}"]


def test_a_missing_file_is_found(copy_of_snapshot: Path) -> None:
    victim = copy_of_snapshot / read_rows(copy_of_snapshot)[0]["path"]
    victim.unlink()
    assert any(p.startswith("listed but missing") for p in problems(copy_of_snapshot))


def test_a_file_that_is_not_in_the_manifest_is_found(copy_of_snapshot: Path) -> None:
    (copy_of_snapshot / "stray.ttl").write_text("# not from ant-rdf\n", encoding="utf-8")
    assert problems(copy_of_snapshot) == ["not in the manifest: stray.ttl"]


def test_the_notices_are_kept() -> None:
    rows = read_rows(SNAPSHOT)
    used = {row["licence"] for row in rows}
    assert used == set(LICENCE_FILES), "the snapshot holds ontology (CC0) and case data (CC-BY)"
    by_path = {row["path"]: row for row in rows}
    for row in rows:
        assert row["licence_file"] == LICENCE_FILES[row["licence"]]
        assert row["licence_file"] in by_path, "the licence text is copied into the snapshot"
        kind = row["path"].split("/", 1)[0]
        if kind in LICENCE_BY_KIND:
            assert row["licence"] == LICENCE_BY_KIND[kind], row["path"]
    assert "LICENSE.md" in by_path, "ant-rdf's table that says which class takes which licence"
    notice = (SNAPSHOT / NOTICE_NAME).read_text(encoding="utf-8")
    assert SOURCE_REPO in notice
    assert COMMIT in notice
    for licence, licence_file in LICENCE_FILES.items():
        assert licence in notice
        assert licence_file in notice


def test_the_case_directories_are_exactly_the_worked_cases() -> None:
    cases_dir = SNAPSHOT / "instances" / "cases"
    assert {p.name for p in cases_dir.iterdir()} == CASES
    for rel in files_under(SNAPSHOT) - OWN_FILES:
        for excluded in EXCLUDED_CASES:
            assert excluded not in rel.lower(), f"{rel}: an excluded case's file"


def test_koi_is_present_and_listed() -> None:
    prefix = "instances/cases/koi/"
    on_disk = {rel for rel in files_under(SNAPSHOT) if rel.startswith(prefix)}
    listed = {row["path"] for row in read_rows(SNAPSHOT) if row["path"].startswith(prefix)}
    assert len(on_disk) == KOI_FILE_COUNT
    assert listed == on_disk
    for row in read_rows(SNAPSHOT):
        if row["path"].startswith(prefix):
            assert row["licence"] == "CC-BY-4.0"
            assert row["licence_file"] == "LICENSE-DOCS"


def test_koi_equals_the_clone_where_it_is_present() -> None:
    CLONE = clone_root()
    clone_koi = CLONE / "instances" / "cases" / "koi"
    if not clone_koi.is_dir():
        pytest.skip(f"the ant-rdf clone's koi case is absent at {clone_koi}")
    prefix = "instances/cases/koi/"
    rows = [row for row in read_rows(SNAPSHOT) if row["path"].startswith(prefix)]
    in_clone = {p.relative_to(CLONE).as_posix() for p in clone_koi.rglob("*") if p.is_file()}
    assert {row["path"] for row in rows} == in_clone, "the same files as the clone's koi directory"
    for row in rows:
        assert digest(CLONE / row["source_path"]) == row["sha256"], row["path"]


def test_the_snapshot_equals_the_clone_where_it_is_present() -> None:
    CLONE = clone_root()
    head = CLONE / ".git" / "HEAD"
    if not CLONE.is_dir():
        pytest.skip(f"the ant-rdf clone is absent at {CLONE}")
    if not head.is_file() or head.read_text(encoding="utf-8").strip() != COMMIT:
        pytest.skip(f"the clone at {CLONE} is not at {COMMIT[:7]} (read from .git/HEAD)")
    for row in read_rows(SNAPSHOT):
        source = CLONE / row["source_path"]
        assert source.is_file(), f"absent in the clone: {row['source_path']}"
        assert digest(source) == row["sha256"], f"differs from the clone: {row['source_path']}"
        assert source.read_bytes() == (SNAPSHOT / row["path"]).read_bytes()
