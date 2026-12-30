"""The status lines of the six design records say what the decisions files record.

Six records of Mission 2 (the functional specification, the logical board, FA-1, the placement record, the crew
stations and the physical test design) carried a status line that read 'Draft' after the packages that delivered
them were accepted. Each line now says that the record is accepted, by which package and at what time, and names
the decisions file that records it. These tests fail when a line still reads 'Draft', when it is missing, when it
does not say accepted, when its package or its time is not the one the decisions files record, when the decisions
file it names does not exist or has no row for that time that says accepted, when the scope reference it began
with has gone, when the specification no longer says what it supersedes, and when the six files are not the six
that `STATUS_FILES` of `rename_list_checks.py` names (read from the module's source, not imported).

The checks are functions of a record's text and a repository, so that the last block of tests runs each on a small
text and shows that it fails on the fault it is for. The real tests run them on this checkout.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CHECKS = ROOT / "tests" / "scripts" / "rename_list_checks.py"

# file -> (the package that delivered the record, its acceptance as the status line writes it)
EXPECTED = {
    "notes/mission-2/functional/spec.md": ("WP14c", "26 Dec 2026 at 21:21"),
    "notes/mission-2/logical/board.md": ("WP14d", "27 Dec 2026 at 16:27"),
    "notes/mission-2/logical/FA-1.md": ("WP14d", "27 Dec 2026 at 16:27"),
    "notes/mission-2/logical/placement.md": ("WP14d", "27 Dec 2026 at 16:27"),
    "notes/mission-2/logical/crew-stations.md": ("WP14d", "27 Dec 2026 at 16:27"),
    "notes/mission-2/physical/test-design.md": ("WP15", "27 Dec 2026 at 16:27"),
}
# what a line says beyond the common text: the supersession the specification states, the gaps the physical test design notes
SAYS = {
    "notes/mission-2/functional/spec.md": (
        "supersedes `notes/mission-2/architecture/math-spec.md`",
    ),
    "notes/mission-2/physical/test-design.md": ("with the review's gaps noted",),
}

PACKAGE = re.compile(r"^\| \*\*Status\*\* \| (WP\d+[a-z]?),")
SCOPE = re.compile(r"`(work-packages/WP\d+[a-z]?-scope-of-work\.md)`")
DECISIONS = re.compile(r"`(work-packages/(WP\d+[a-z]?)-decisions\.md)`")
VERDICT = re.compile(r"(?<!not )(?<!un)\baccepted\b", re.IGNORECASE)
TIME = re.compile(r"(\d{1,2}) ([A-Z][a-z]{2}) (\d{4}) at (\d{2}:\d{2})")


def status_lines(text: str) -> list[str]:
    """The status rows among the first twelve lines of a record."""
    return [ln for ln in text.splitlines()[:12] if ln.startswith("| **Status** |")]


def row_with_time(decisions: str, when: str) -> str | None:
    """The decisions row whose time cell is `when` ('26 Dec 2026 at 21:21') and whose call cell says accepted.

    The verdict is the word in the call cell (the second), not 'not accepted' and not 'unaccepted'."""
    match = TIME.fullmatch(when)
    if match is None:
        return None
    day, month, year, clock = match.groups()
    cell = re.compile(rf"^\| \w{{3}} {day} {month} {year}, {clock} \|")
    for row in decisions.splitlines():
        cells = row.split("|")
        if cell.match(row) and len(cells) > 2 and VERDICT.search(cells[2]):
            return row
    return None


def line_problems(path: str, text: str, root: Path) -> list[str]:
    """What is wrong with the status line of one record (`path`, its `text`), read against `root`'s decisions files."""
    lines = status_lines(text)
    if len(lines) != 1:
        return [f"{path}: {len(lines)} status lines in the first twelve, one is needed"]
    line = lines[0]
    package, when = EXPECTED.get(path, ("", ""))
    problems = []
    if "Draft" in line:
        problems.append(f"{path}: the status line still reads 'Draft'")
    if "Accepted" not in line:
        problems.append(f"{path}: the status line does not say 'Accepted'")
    own = PACKAGE.match(line)
    if own is None or own.group(1) != package:
        problems.append(f"{path}: the line is not the line of {package}")
    for found in SCOPE.findall(line):
        if not (root / found).is_file():
            problems.append(f"{path}: the scope {found} does not exist")
    if not SCOPE.search(line):
        problems.append(f"{path}: the scope reference of the line has gone")
    if when not in line:
        problems.append(f"{path}: the line does not say '{when}'")
    for phrase in SAYS.get(path, ()):
        if phrase not in line:
            problems.append(f"{path}: the line no longer says {phrase!r}")
    named = DECISIONS.search(line)
    if named is None:
        return [*problems, f"{path}: the line names no decisions file"]
    where, pkg = named.groups()
    if pkg != package:
        problems.append(f"{path}: the decisions file {where} is not {package}'s")
    if not (root / where).is_file():
        return [*problems, f"{path}: the decisions file {where} does not exist"]
    decisions = (root / where).read_text(encoding="utf-8")
    if row_with_time(decisions, when) is None:
        problems.append(f"{path}: {where} has no row at {when} that says accepted")
    return problems


def status_files_of(source: str) -> tuple[str, ...]:
    """The tuple `STATUS_FILES` that a module's source assigns, read without importing the module.

    The module holds caches, and a helper that two test files import may hold none (tests/test_no_state_at_import.py)."""
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            targets, value = [node.target], node.value
        else:
            continue
        if any(isinstance(t, ast.Name) and t.id == "STATUS_FILES" for t in targets):
            return tuple(ast.literal_eval(value))
    raise AssertionError("STATUS_FILES is not assigned in the module")


def file_problems(files: tuple[str, ...], expected: dict[str, tuple[str, str]]) -> list[str]:
    """The files the checker names (the checker's `STATUS_FILES`) against the files this test expects."""
    problems = [f"{p}: a status file without an expected line" for p in files if p not in expected]
    problems += [f"{p}: expected, and not a status file" for p in expected if p not in files]
    return problems


# --- the real records ----------------------------------------------------------------------------


def test_the_six_files_are_the_status_files_of_the_rename_list_checks():
    files = status_files_of(CHECKS.read_text(encoding="utf-8"))
    assert file_problems(files, EXPECTED) == []
    assert len(files) == 6


@pytest.mark.parametrize("path", sorted(EXPECTED))
def test_a_status_line_says_accepted_by_which_package_when_and_where(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    assert line_problems(path, text, ROOT) == []


@pytest.mark.parametrize("path", sorted(EXPECTED))
def test_a_status_line_reads_draft_nowhere_in_the_head_of_its_record(path):
    head = "\n".join((ROOT / path).read_text(encoding="utf-8").splitlines()[:12])
    assert "Draft" not in head


# --- the checks, run on small texts: each fails on the fault it is for ------------------------------

GOOD = (
    "# D-9\n\n| | |\n|---|---|\n"
    "| **Status** | WP14d, deliverable D-9 (`work-packages/WP14d-scope-of-work.md`). "
    "Accepted by the chief engineer through A-14 on 27 Dec 2026 at 16:27 "
    "(`work-packages/WP14d-decisions.md`) |\n| **What it is** | x |\n"
)
ROW = "| Sun 27 Dec 2026, 16:27 | **Accepted (the chief engineer, through A-14)** | a | b |\n"
PATH = "notes/mission-2/logical/board.md"


@pytest.fixture
def mini(tmp_path: Path) -> Path:
    (tmp_path / "work-packages").mkdir()
    (tmp_path / "work-packages" / "WP14d-scope-of-work.md").write_text("scope\n", encoding="utf-8")
    (tmp_path / "work-packages" / "WP14d-decisions.md").write_text(
        "| Time | Call | A | B |\n|---|---|---|---|\n" + ROW, encoding="utf-8"
    )
    return tmp_path


def only(problems: list[str], part: str) -> None:
    assert len(problems) == 1, problems
    assert part in problems[0], problems


def test_a_good_line_has_no_problem(mini):
    assert line_problems(PATH, GOOD, mini) == []


def test_a_line_that_still_reads_draft_is_found(mini):
    text = GOOD.replace("Accepted by the chief engineer", "Draft. Accepted by the chief engineer")
    only(line_problems(PATH, text, mini), "still reads 'Draft'")


def test_a_record_without_a_status_line_is_found(mini):
    only(line_problems(PATH, GOOD.replace("**Status**", "**State**"), mini), "0 status lines")
    late = "\n" * 12 + GOOD
    only(line_problems(PATH, late, mini), "0 status lines")
    twice = GOOD.replace("| **What it is** | x |", GOOD.splitlines()[4])
    only(line_problems(PATH, twice, mini), "2 status lines")


def test_a_line_that_does_not_say_accepted_is_found(mini):
    text = GOOD.replace("Accepted by", "Approved by")
    only(line_problems(PATH, text, mini), "does not say 'Accepted'")


def test_a_decisions_path_that_is_missing_is_found(mini):
    (mini / "work-packages" / "WP14d-decisions.md").unlink()
    only(line_problems(PATH, GOOD, mini), "does not exist")
    only(
        line_problems(PATH, GOOD.replace("`work-packages/WP14d-decisions.md`", "none"), mini),
        "names no",
    )


def test_a_decisions_file_of_another_package_is_found(mini):
    (mini / "work-packages" / "WP15-decisions.md").write_text(ROW, encoding="utf-8")
    text = GOOD.replace("WP14d-decisions", "WP15-decisions")
    only(line_problems(PATH, text, mini), "is not WP14d's")


def test_a_time_that_no_row_has_is_found(mini):
    text = GOOD.replace("16:27", "16:28")
    only(line_problems(PATH, text, mini), "does not say '27 Dec 2026 at 16:27'")
    (mini / "work-packages" / "WP14d-decisions.md").write_text(
        ROW.replace("16:27", "16:30"), encoding="utf-8"
    )
    only(line_problems(PATH, GOOD, mini), "has no row at 27 Dec 2026 at 16:27")


def test_a_row_at_the_time_that_does_not_say_accepted_is_found(mini):
    (mini / "work-packages" / "WP14d-decisions.md").write_text(
        ROW.replace("Accepted", "Reviewed"), encoding="utf-8"
    )
    only(line_problems(PATH, GOOD, mini), "that says accepted")
    # 'not accepted' and 'unaccepted' are no verdict of acceptance; nor is the word in another cell
    for verdict in ("Not accepted", "not accepted yet", "Unaccepted"):
        row = ROW.replace("Accepted (the chief engineer, through A-14)", verdict)
        (mini / "work-packages" / "WP14d-decisions.md").write_text(row, encoding="utf-8")
        only(line_problems(PATH, GOOD, mini), "that says accepted")
    row = ROW.replace("Accepted (the chief engineer, through A-14)", "Reviewed").replace(
        "| a |", "| accepted |"
    )
    (mini / "work-packages" / "WP14d-decisions.md").write_text(row, encoding="utf-8")
    only(line_problems(PATH, GOOD, mini), "that says accepted")


def test_a_scope_reference_that_has_gone_or_does_not_exist_is_found(mini):
    gone = GOOD.replace(" (`work-packages/WP14d-scope-of-work.md`)", "")
    only(line_problems(PATH, gone, mini), "scope reference of the line has gone")
    (mini / "work-packages" / "WP14d-scope-of-work.md").unlink()
    only(line_problems(PATH, GOOD, mini), "scope-of-work.md does not exist")


def test_a_line_of_another_package_is_found(mini):
    text = GOOD.replace("| WP14d, deliverable", "| WP15, deliverable")
    only(line_problems(PATH, text, mini), "is not the line of WP14d")


def test_a_supersession_or_a_note_that_has_gone_is_found(mini):
    spec = "notes/mission-2/functional/spec.md"
    problems = line_problems(spec, GOOD.replace("WP14d", "WP14c"), mini)
    assert any("supersedes" in p for p in problems), problems
    design = "notes/mission-2/physical/test-design.md"
    problems = line_problems(design, GOOD.replace("WP14d", "WP15"), mini)
    assert any("gaps noted" in p for p in problems), problems


def test_a_file_that_is_not_in_the_status_files_is_found():
    six = tuple(EXPECTED)
    only(file_problems(tuple(p for p in six if "board" not in p), EXPECTED), "not a status file")
    only(file_problems((*six, "notes/other.md"), EXPECTED), "without an expected line")


def test_the_status_files_are_read_from_the_source_of_the_checks_and_not_found_when_it_has_none():
    assert status_files_of('STATUS_FILES = (\n    "a.md",\n    "b.md",\n)\n') == ("a.md", "b.md")
    with pytest.raises(AssertionError, match="STATUS_FILES is not assigned"):
        status_files_of("OTHER = ('a.md',)\n")
    annotated = 'STATUS_FILES: tuple[str, ...] = (\n    "a.md",\n)\n'
    assert status_files_of(annotated) == ("a.md",)
    with pytest.raises(AssertionError, match="STATUS_FILES is not assigned"):
        status_files_of("STATUS_FILES: tuple[str, ...]\n")
