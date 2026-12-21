"""WP5c U0 (R-9, R-10, R-24): `docs/coupling-build.py` checks the build map `docs/coupling-build.md` against
SCAT's domain files, `docs/domain-rules.md` and the golden captures; this runs it from pytest so that
`scripts/check.sh` runs it with the rest of `tests/`. A seeded defect in a scratch copy of the map is shown to fail.

The goldens (`tests/coupling/golden/`) are also shown to be what the unchanged check code returns: the capture is run
again in SCAT's environment and compared byte for byte (about half a minute).
"""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "docs" / "coupling-build.py"
DOC = ROOT / "docs" / "coupling-build.md"
GOLDEN = ROOT / "tests" / "coupling" / "golden"
CAPTURE = ROOT / "tests" / "coupling" / "capture_findings.py"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=False
    )


def seeded(tmp_path: Path, old: str, new: str, count: int = 1) -> Path:
    text = DOC.read_text(encoding="utf-8")
    assert old in text, old
    copy = tmp_path / "coupling-build.md"
    copy.write_text(text.replace(old, new, count), encoding="utf-8")
    return copy


def row(rid: str) -> str:
    found = re.search(rf"^\| {re.escape(rid)} \|.*$", DOC.read_text(encoding="utf-8"), re.MULTILINE)
    assert found, rid
    return found.group(0)


def fails(done: subprocess.CompletedProcess, *words: str) -> None:
    assert done.returncode == 1, done.stdout
    for w in words:
        assert w in done.stderr, (w, done.stderr)


# ---- the map is true of the code today


def test_the_script_passes_on_the_document():
    done = run()
    assert done.returncode == 0, done.stderr
    assert done.stderr == ""
    assert "readers in the map: 74" in done.stdout
    assert "token hits: 206 at the baseline" in done.stdout


def test_every_reader_of_the_status_table_has_a_disposition():
    ids = re.findall(r"^\| (SR-\d\d) \|", DOC.read_text(encoding="utf-8"), re.MULTILINE)
    assert ids == [f"SR-{n:02d}" for n in range(1, 75)]


def test_the_final_state_is_reached_when_no_place_is_still_to_move():
    """R-9 and R-10 at the end of the SCAT chain: every law is moved and what remains is listed (WP5c-U6)."""
    done = run("--final")
    assert done.returncode == 0, done.stderr
    assert "move 0," in done.stdout


def test_the_final_state_is_not_reached_while_a_reader_is_still_to_move(tmp_path):
    r = row("SR-09")
    assert "| moved |" in r
    fails(
        run("--final", "--table", str(seeded(tmp_path, r, r.replace("| moved |", "| move |", 1)))),
        "R-9",
        "still `move`",
    )


# ---- seeded defects


def test_an_unknown_disposition_fails(tmp_path):
    r = row("SR-08")
    fails(run("--table", str(seeded(tmp_path, r, r.replace("| keep |", "| maybe |", 1)))), "SR-08")


def test_a_missing_reader_row_fails(tmp_path):
    fails(run("--table", str(seeded(tmp_path, row("SR-30") + "\n", ""))), "SR-30")


def test_a_move_with_no_coupling_element_fails(tmp_path):
    r = row("SR-09")
    assert "CC-7" in r and "| moved |" in r
    fails(
        run("--table", str(seeded(tmp_path, r, r.replace("CC-7", "-", 1)))),
        "SR-09",
        "coupling element",
    )


def test_a_kept_reader_with_no_reason_fails(tmp_path):
    r = row("SR-08")
    cells = r.split(" | ")
    cells[-1] = "ok |"
    fails(run("--table", str(seeded(tmp_path, r, " | ".join(cells)))), "SR-08", "reason")


def test_a_reader_marked_moved_without_a_home_fails(tmp_path):
    r = row("SR-09")
    assert "| moved |" in r
    cells = r.split(" | ")
    cells[-1] = "- |"
    moved = " | ".join(cells)
    fails(run("--table", str(seeded(tmp_path, r, moved))), "SR-09", "new home")


def test_a_move_that_leaves_the_hits_where_they_were_fails(tmp_path):
    """Marking a reader moved is true only if its hits left the file: the token counts must fall by exactly it."""
    r = row("SR-08")
    assert "| keep |" in r  # the call of `by_status` stays in attribution.py
    cells = r.split(" | ")
    cells[-1] = "the evaluator of `coupling/evaluate.py` |"
    moved = " | ".join(cells).replace("| keep |", "| moved |", 1)
    fails(run("--table", str(seeded(tmp_path, r, moved))), "checks/attribution.py", "hits")


def test_a_changed_baseline_hit_count_fails(tmp_path):
    m = re.search(
        r"^\| `src/scat_tools/tbox.py` \| (\d+) \|", DOC.read_text(encoding="utf-8"), re.MULTILINE
    )
    n = int(m.group(1))
    fails(
        run("--table", str(seeded(tmp_path, f"tbox.py` | {n} |", f"tbox.py` | {n + 1} |"))),
        "tbox.py",
    )


def test_an_f10_place_with_a_different_disposition_from_its_row_fails(tmp_path):
    r = next(
        ln for ln in DOC.read_text(encoding="utf-8").splitlines() if ln.startswith("| F10-SR-09 |")
    )
    assert "| moved |" in r
    fails(
        run("--table", str(seeded(tmp_path, r, r.replace("| moved |", "| left |", 1)))), "F10-SR-09"
    )


def test_a_missing_f10_place_fails(tmp_path):
    r = next(
        ln for ln in DOC.read_text(encoding="utf-8").splitlines() if ln.startswith("| F10-SR-34 |")
    )
    fails(run("--table", str(seeded(tmp_path, r + "\n", ""))), "SR-34")


def test_a_counts_block_that_differs_fails(tmp_path):
    fails(
        run("--table", str(seeded(tmp_path, "readers in the map: 74", "readers in the map: 73"))),
        "counts",
    )


# ---- the golden captures


def test_the_goldens_are_the_ones_the_manifest_names(tmp_path):
    names = {"recorded", "status-stub", "status-draft", "status-done", "status-invalid"}
    manifest = json.loads((GOLDEN / "manifest.json").read_text())
    assert {n.split(".")[0] for n in manifest["files"]} == names
    copy = tmp_path / "golden"
    shutil.copytree(GOLDEN, copy)
    with (copy / "status-done.json.gz").open("ab") as f:
        f.write(b"x")
    fails(run("--golden", str(copy)), "status-done.json.gz")


def test_the_script_reads_the_f10_coverage_of_the_goldens(tmp_path):
    copy = tmp_path / "golden"
    shutil.copytree(GOLDEN, copy)
    manifest = json.loads((copy / "manifest.json").read_text())
    del manifest["coverage"]["status-done"]["by_rule"]["SCAT-LINKPAGE"]
    (copy / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    fails(run("--golden", str(copy)), "SCAT-LINKPAGE")


def test_the_goldens_reproduce_on_the_unchanged_check_code():
    """The command in the manifest, run again with --check, returns the same bytes."""
    uv = shutil.which("uv")
    assert uv, "uv is needed to run SCAT's environment"
    done = subprocess.run(
        [uv, "run", "--frozen", "--package", "scat-tools", "python", str(CAPTURE), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=900,
    )
    assert done.returncode == 0, done.stdout[-1500:] + done.stderr[-3000:]
    assert done.stdout.count("checked ") == 6
