"""WP7 R-4 (unit U3, first part): the close of the decisions log, `work-packages/D-8-close.md`, holds the lists
the mission names (mission D-8, R-4, R-10, R-12), and each list equals what the repository shows.

- The changed SCAT tests: the paths it lists are exactly `git diff --name-only <the import commit>..HEAD --
  packages/scat-tools/tests` (the import commit is the join of WP4, `WP4-import.md`; the tests skip where the
  history does not hold it), and each row gives a reason and the record that approves it, which exists.
- The trade studies: every study document under `docs/trade-studies/` and `docs/*/studies/` is named, with the
  record of its decision.
- The amendments: each mission amendment file and each amendment candidate AC-n of the contracts' traceability
  is named; every decisions file of the work-packages is pointed to.
- The breakdown's final state names every package of the board, and each path the record cites exists.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "work-packages" / "D-8-close.md"
IMPORT = "0ed307ac29dbd0ef070caa0bb82a2bf7b14507c1"
TESTS = "packages/scat-tools/tests"


def text() -> str:
    assert DOC.is_file(), "work-packages/D-8-close.md does not exist"
    return DOC.read_text()


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout


def section(heading: str) -> str:
    """The body of the `## heading` section."""
    m = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text(), re.DOTALL | re.MULTILINE)
    assert m, f"no section `{heading}`"
    return m.group(1)


def rows(body: str) -> list[list[str]]:
    """The cells of each data row of the tables in `body`."""
    out = []
    for line in body.split("\n"):
        if line.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", line):
            out.append([c.strip() for c in line.strip().strip("|").split("|")])
    return out[1:] if out else out  # the first row is a header


def test_the_record_names_the_import_commit():
    assert IMPORT in text()


def test_changed_scat_tests_are_the_diff_since_the_import():
    try:
        git("cat-file", "-e", f"{IMPORT}^{{commit}}")
    except subprocess.CalledProcessError:
        pytest.skip("the history does not hold the import commit (a shallow clone)")
    shown = git("diff", "--name-only", f"{IMPORT}..HEAD", "--", TESTS).split()
    listed = [re.sub(r"`", "", r[0]) for r in rows(section("Changed SCAT tests"))]
    assert sorted(listed) == sorted(shown) and len(set(listed)) == len(listed)


def test_each_changed_test_has_a_reason_and_an_approving_record_that_exists():
    table = rows(section("Changed SCAT tests"))
    assert table
    for cells in table:
        assert len(cells) == 4, cells
        path, change, reason, record = cells
        assert change and len(reason) > 20, path
        cited = re.findall(r"`(work-packages/[^`#]+\.md)`", record)
        assert cited, f"{path}: no approving record"
        for c in cited:
            assert (ROOT / c).is_file(), (path, c)


def trade_studies() -> list[str]:
    found = sorted(
        p.relative_to(ROOT).as_posix()
        for pattern in ("docs/trade-studies/*.md", "docs/*/studies/*.md")
        for p in ROOT.glob(pattern)
        if p.name != "README.md"
    )
    assert len(found) >= 10, found
    return found


def test_every_trade_study_is_named_with_the_record_of_its_decision():
    body = section("Trade studies")
    table = {c[0].strip("`"): c for c in rows(body)}
    for study in trade_studies():
        assert study in table, f"{study} is not listed"
        record = table[study][-1]
        cited = re.findall(r"`(work-packages/[^`#]+\.md)`", record)
        assert cited, f"{study}: no decision record"
        for c in cited:
            assert (ROOT / c).is_file(), (study, c)


def test_every_mission_amendment_and_contract_amendment_candidate_is_named():
    body = section("Amendments and R-10 raises")
    for f in sorted((ROOT / "work-packages").glob("MISSION-amendment-*.md")):
        assert f"work-packages/{f.name}" in body, f.name
    candidates = set(
        re.findall(r"\bAC-\d+\b", (ROOT / "docs/contracts/traceability.md").read_text())
    )
    assert len(candidates) >= 10
    for ac in sorted(candidates):
        assert re.search(rf"\b{ac}\b", body), ac


def test_every_decisions_file_is_pointed_to():
    body = section("Where the decisions are")
    files = sorted(p.name for p in (ROOT / "work-packages").glob("*-decisions.md"))
    assert len(files) >= 20
    for name in files:
        assert f"work-packages/{name}" in body, name


def test_the_breakdowns_final_state_names_every_package_of_the_board():
    body = section("The breakdown's final state")
    board = (ROOT / "work-packages/board.md").read_text()
    packages = {
        c
        for line in board.split("\n")
        if line.startswith("| WP")
        for c in [line.split("|")[1].strip()]
        if re.fullmatch(r"WP\d+[a-z]?(-\d)?", c)
    }
    assert len(packages) >= 20
    named = {r[0].strip("`") for r in rows(body)}
    assert packages <= named, sorted(packages - named)


def test_every_path_the_record_cites_exists():
    missing = []
    for path in sorted(
        set(re.findall(r"`((?:work-packages|docs|notes|packages)/[^`\s*<>]+)`", text()))
    ):
        if "#" in path:
            path = path.split("#")[0]
        if not (ROOT / path).exists():
            missing.append(path)
    assert missing == []
