"""WP5b R-17: the scripts of D-1 and D-6 (`docs/domain-rules.py`) run from pytest, so `scripts/check.sh` runs them
with the rest of `tests/`; each fails on a mismatch between `docs/domain-rules.md` and the code.

The one script checks both: the table of SCAT's 31 rules (D-1) and the table of status readers (D-6). A seeded
mismatch in a scratch copy of the document is shown to fail it.
"""

import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "docs" / "domain-rules.py"
DOC = ROOT / "docs" / "domain-rules.md"


def run(table: Path | None = None) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(SCRIPT)]
    if table is not None:
        cmd += ["--table", str(table)]
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def seeded(tmp_path: Path, old: str, new: str, count: int = 1) -> Path:
    text = DOC.read_text(encoding="utf-8")
    assert old in text, old
    copy = tmp_path / "domain-rules.md"
    copy.write_text(text.replace(old, new, count), encoding="utf-8")
    return copy


def test_scripts_pass_on_the_document():
    done = run()
    assert done.returncode == 0, done.stderr
    assert "status readers (D-6)" in done.stdout
    assert done.stderr == ""


# ---- D-1: the table of rules


def test_d1_a_seeded_severity_mismatch_fails(tmp_path):
    row = re.search(
        r"^\| `SCAT-FM-REQUIRED` .*$", DOC.read_text(encoding="utf-8"), re.MULTILINE
    ).group(0)
    copy = seeded(tmp_path, row, row.replace("| error |", "| warning |", 1))
    done = run(copy)
    assert done.returncode == 1
    assert "SCAT-FM-REQUIRED" in done.stderr


def test_d1_a_missing_row_fails(tmp_path):
    row = re.search(r"^\| `SCAT-CAP` .*$", DOC.read_text(encoding="utf-8"), re.MULTILINE).group(0)
    done = run(seeded(tmp_path, row + "\n", ""))
    assert done.returncode == 1
    assert "registered id has no row: SCAT-CAP" in done.stderr


# ---- D-6: the status readers


def test_d6_a_moved_line_fails(tmp_path):
    done = run(seeded(tmp_path, "checks/ctx.py:109` |", "checks/ctx.py:110` |"))
    assert done.returncode == 1
    assert "ctx.py:110 holds no status token" in done.stderr


def test_d6_a_changed_hit_count_fails(tmp_path):
    row = re.search(
        r"^\| `src/scat_tools/checks/ctx.py` \| (\d+) \|",
        DOC.read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    n = int(row.group(1))
    old = f"checks/ctx.py` | {n} |"
    done = run(seeded(tmp_path, old, f"checks/ctx.py` | {n + 1} |"))
    assert done.returncode == 1
    assert "ctx.py" in done.stderr and f"has {n} hits, the table says {n + 1}" in done.stderr


def test_d6_a_dropped_reader_fails(tmp_path):
    row = re.search(
        r"^\| SR-\d+ \| `src/scat_tools/checks/noedges.py:104`.*$",
        DOC.read_text(encoding="utf-8"),
        re.MULTILINE,
    ).group(0)
    done = run(seeded(tmp_path, row + "\n", ""))
    assert done.returncode == 1
    assert "noedges.py" in done.stderr


def test_d6_a_file_with_hits_and_no_row_fails(tmp_path):
    row = re.search(
        r"^\| `src/scat_tools/checks/vaultwide.py` .*$",
        DOC.read_text(encoding="utf-8"),
        re.MULTILINE,
    ).group(0)
    done = run(seeded(tmp_path, row + "\n", ""))
    assert done.returncode == 1
    assert "vaultwide.py has 1 hits and no row" in done.stderr


def test_d6_an_unknown_test_fails(tmp_path):
    done = run(seeded(tmp_path, "test_by_status_grading |", "test_no_such_test |"))
    assert done.returncode == 1
    assert "test_no_such_test" in done.stderr


@pytest.mark.parametrize("element", ["CC-99"])
def test_d6_an_unknown_coupling_element_fails(tmp_path, element):
    done = run(
        seeded(
            tmp_path,
            "| CC-5 | test_as_done_substitution",
            f"| {element} | test_as_done_substitution",
        )
    )
    assert done.returncode == 1
    assert element in done.stderr
