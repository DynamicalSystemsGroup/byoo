"""The carve list (work-packages/WP19-carve-list.md) is true: its rows, its references, its coverage.

The list records what the carve removes, moves or rewords, the commit that did it, and every test id that
goes, moves or is added. These tests parse it and check it against git and against the collected tests:
each carved item's removing commit is reachable from HEAD and touches the item's first path, that path
reads at Q (the commit the carve started from), and a "moved to" path exists at HEAD; each test id row
parses, and its ids are where its disposition says (in the baseline at Q, collected now). They also check
that the list names Q and the first mission's engine (b19acf7a), that Q is an ancestor of HEAD, that the
baseline file is well formed, and, once the last unit removes the marker line, that the baseline less
the ids that went, moved or were re-id'd, plus those that moved in, were added or were re-id'd, is
exactly the final ids (`WP19-final-ids.txt`, the ids collected at the commit that accepted the carve).
The end state is frozen there: the carve is closed, and a later change of the tests proves its own ids
against its own list; the live tree is compared with the final ids only when it is that commit.

The ids of this file are outside the comparison: it is the checker, added before the carve, and its own
tests are not carve rows (a row naming one of its ids is untrue).

The checks are functions of a list text and a repository, or of lists of ids, so that the last block of
tests can run them on a small repository and on small data and show that each one fails on the fault it is
for. The real tests run them on this checkout and need its full history (CI fetches it); they skip, as
`test_pruning_list.py` does, when Q is absent from a shallow clone.
"""

from __future__ import annotations

import functools
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
LIST = ROOT / "work-packages" / "WP19-carve-list.md"
BASELINE = ROOT / "work-packages" / "WP19-baseline-ids.txt"
FINAL = ROOT / "work-packages" / "WP19-final-ids.txt"
# The commit that accepted the carve: the end state the list is checked against is the ids collected there.
FROZEN = "7c6aaec2bbc8cf77e86e476cbda649306e7932ee"
ENGINE = "b19acf7a"  # the first mission's engine, the reference for R-16
MARKER = "CARVE IN PROGRESS"
HEX40 = re.compile(r"[0-9a-f]{40}")
TICKED = re.compile(r"`([^`]+)`")
LINES = re.compile(r"\d+(-\d+)?")
# The folders whose ids the battery is: the four kept folders, and the emulated world's home when it exists.
BATTERY = (
    "tests/functional",
    "tests/logical",
    "tests/physical",
    "tests/scripts",
    "tests/support",
)
OWN = "tests/scripts/test_carve_list.py::"  # this file's ids, outside the comparison

# Section headings of the list (second-level), as the checks find them.
ITEMS = "Carved items"
IDS = "Test ids"
RECORDS = "Records: design or history"
NAMES = "Retired names"
CROSS = "Cross-imports the carve breaks"
BIND = "The one bind"
REQUIREMENTS = "Requirements: ruling for each"
HANDOFF = "Hand-off to the documentation"
TOTALS = "Totals"

# Each table section and the columns of its header.
HEADERS = {
    ITEMS: [
        "item",
        "was at q",
        "became",
        "removing commit",
        "requirement ids touched",
        "read at q",
    ],
    IDS: ["id at q", "disposition", "id at head", "carve item"],
    RECORDS: ["file", "class", "reason from the file's own status line"],
    NAMES: ["name or pattern", "meaning", "allowed places"],
    CROSS: ["importer at q", "imports", "from", "fixed by"],
    REQUIREMENTS: ["requirement", "ruling", "reason", "commit"],
    HANDOFF: ["closing plan section 1 concept", "record it left", "page that will carry it"],
    TOTALS: ["figure", "at q", "at head", "how counted"],
}
BECAME = ("removed", "moved to", "reworded")
DISPOSITIONS = ("removed", "moved", "added", "re-id'd")
CLASSES = ("design", "history")


# --- reading the list ---------------------------------------------------------------------------


@dataclass
class Doc:
    header: list[str]
    sections: dict[str, list[str]]


def parse(text: str) -> Doc:
    """Split the list into its header (before the first second-level heading) and its sections."""
    header: list[str] = []
    sections: dict[str, list[str]] = {}
    current = header
    for line in text.splitlines():
        if line.startswith("## "):
            current = sections.setdefault(line[3:].strip(), [])
        else:
            current.append(line)
    return Doc(header, sections)


def table_lines(lines: list[str]) -> list[list[str]]:
    """Every row of the first table in `lines`, as its cells: the header, the rule, then the body."""
    return [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in lines
        if line.lstrip().startswith("|")
    ]


def table_rows(lines: list[str]) -> list[list[str]]:
    """The body rows of the table in `lines`; the header and the rule are dropped."""
    return table_lines(lines)[2:]


def table_header(lines: list[str]) -> list[str]:
    rows = table_lines(lines)
    return [cell.lower() for cell in rows[0]] if rows else []


def ticked(cell: str) -> list[str]:
    return TICKED.findall(cell)


def in_progress(doc: Doc) -> bool:
    return any(line.strip() == MARKER for line in doc.header)


def under(path: str, listed: str) -> bool:
    """Whether `path` is the listed path or, when that ends in a slash, inside the listed folder."""
    return path == listed or (listed.endswith("/") and path.startswith(listed))


def header_hash(doc: Doc, start: str, prefix: str = "") -> str:
    """The first full hash on the header line that begins with `start` (and the hash with `prefix`)."""
    for line in doc.header:
        if line.startswith(start):
            for found in HEX40.findall(line):
                if found.startswith(prefix):
                    return found
    return ""


def q_commit(doc: Doc) -> str:
    return header_hash(doc, "Reference commit Q")


def engine_commit(doc: Doc) -> str:
    return header_hash(doc, "The first mission's engine", ENGINE)


def parse_id(cell: str) -> str | None:
    """The test id of a cell: the text between the first and the last backtick (an id may hold
    backticks and spaces), or None for a dash. A cell of any other form is returned as it is, which fails
    the id check that follows."""
    cell = cell.strip()
    if cell == "-":
        return None
    if len(cell) > 2 and cell.startswith("`") and cell.endswith("`"):
        return cell[1:-1]
    return cell


@dataclass
class IdRow:
    old: str | None
    disposition: str
    new: str | None
    item: str
    raw: tuple[str, str]  # the cells as written, for a message


def id_rows(doc: Doc) -> tuple[list[IdRow], list[str]]:
    """The rows of the test-id table, and what is wrong with their form."""
    rows: list[IdRow] = []
    problems: list[str] = []
    for cells in table_rows(doc.sections.get(IDS, [])):
        label = " | ".join(cells)
        if len(cells) != 4:
            problems.append(f"test id row has {len(cells)} cells, 4 expected: {label}")
            continue
        old, disposition, new = parse_id(cells[0]), cells[1], parse_id(cells[2])
        row = IdRow(old, disposition, new, cells[3], (cells[0], cells[2]))
        if disposition not in DISPOSITIONS:
            problems.append(f"{disposition!r} is not one of {DISPOSITIONS}: {label}")
            continue
        if not row.item or row.item == "-":
            problems.append(f"no carve item named: {label}")
        bad = [x for x in (old, new) if x is not None and ("::" not in x or "|" in x)]
        if bad:
            problems.append(f"not a test id (a path::name, no pipe): {bad[0]}")
            continue
        needs_old = disposition != "added"
        needs_new = disposition != "removed"
        if needs_old != (old is not None):
            problems.append(f"{disposition}: the id at Q must be {'given' if needs_old else '-'}")
            continue
        if needs_new != (new is not None):
            problems.append(
                f"{disposition}: the id at head must be {'given' if needs_new else '-'}"
            )
            continue
        if disposition in ("moved", "re-id'd") and old == new:
            problems.append(f"{disposition}: the id at head equals the id at Q: {old}")
            continue
        rows.append(row)
    return rows, problems


# --- git ----------------------------------------------------------------------------------------


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "core.quotepath=off", *args],
        cwd=repo,
        check=False,
        capture_output=True,
        text=True,
    )


def has_commit(repo: Path, ref: str) -> bool:
    return git(repo, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").returncode == 0


def is_ancestor(repo: Path, ancestor: str, descendant: str) -> bool:
    return git(repo, "merge-base", "--is-ancestor", ancestor, descendant).returncode == 0


def touched_by(repo: Path, commit: str) -> list[str]:
    """The paths the commit changes against its first parent; a rename counts as a deletion and an addition."""
    done = git(repo, "diff", "-z", "--name-only", "--no-renames", f"{commit}^1", commit)
    assert done.returncode == 0, done.stderr
    return [name for name in done.stdout.split("\0") if name]


def full_hash(repo: Path, ref: str) -> str:
    return git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}").stdout.strip()


def reads_at(repo: Path, commit: str, path: str) -> bool:
    return git(repo, "cat-file", "-e", f"{commit}:{path.rstrip('/')}").returncode == 0


# --- the checks ---------------------------------------------------------------------------------


def item_problems(doc: Doc, repo: Path, q: str, head: str = "HEAD") -> list[str]:
    """What is untrue of the carved items' rows."""
    problems: list[str] = []
    for cells in table_rows(doc.sections.get(ITEMS, [])):
        item = cells[0]
        if len(cells) != 6:
            problems.append(f"{item}: {len(cells)} cells, 6 expected")
            continue
        was = []
        for entry in ticked(cells[1]):
            path, _, lines = entry.partition(":")
            if lines and not LINES.fullmatch(lines):
                problems.append(f"{item}: {entry} has a line range that is not N or N-M")
            was.append(path)
        if not was:
            problems.append(f"{item}: no path listed under was at Q")
            continue
        first = was[0]
        if not reads_at(repo, q, first):
            problems.append(f"{item}: {first} does not read at Q")
        if first not in cells[5] or "git show" not in cells[5]:
            problems.append(f"{item}: the read-at-Q cell is not a git show of {first}")
        became = cells[2]
        if not became.startswith(BECAME):
            problems.append(f"{item}: became must start with one of {BECAME}")
        elif became.startswith("moved to"):
            targets = ticked(became)
            if not targets:
                problems.append(f"{item}: 'moved to' names no path")
            problems += [
                f"{item}: the path moved to, {target}, does not exist at {head}"
                for target in targets
                if not reads_at(repo, head, target)
            ]
        if not cells[4]:
            problems.append(f"{item}: the requirement ids cell is empty (a dash if none)")
        commits = re.findall(r"`([0-9a-f]{7,40})`", cells[3])
        if len(commits) != 1 or not has_commit(repo, commits[0]):
            problems.append(
                f"{item}: the removing commit cell must hold one commit of this repository"
            )
            continue
        commit = commits[0]
        if not is_ancestor(repo, commit, head):
            problems.append(f"{item}: {commit} is not reachable from {head}")
        elif commit == full_hash(repo, q) or not is_ancestor(repo, q, commit):
            problems.append(f"{item}: {commit} is not a descendant of Q")
        elif not any(under(name, first) for name in touched_by(repo, commit)):
            problems.append(f"{item}: {commit} does not touch {first}")
    return problems


def record_problems(doc: Doc, repo: Path, q: str) -> list[str]:
    problems: list[str] = []
    for cells in table_rows(doc.sections.get(RECORDS, [])):
        if len(cells) != 3:
            problems.append(f"{cells[0]}: {len(cells)} cells, 3 expected")
            continue
        path = ticked(cells[0])
        if len(path) != 1 or not reads_at(repo, q, path[0]):
            problems.append(f"{cells[0]}: the file cell must name one path that reads at Q")
        if cells[1] not in CLASSES:
            problems.append(f"{cells[0]}: the class is {cells[1]!r}, not one of {CLASSES}")
    return problems


def id_problems(doc: Doc, baseline: list[str], collected: list[str]) -> list[str]:
    """What is untrue of the test-id rows: the form, then where each id must be found."""
    rows, problems = id_rows(doc)
    in_baseline, now = set(baseline), set(collected)
    seen_old: set[str] = set()
    seen_new: set[str] = set()
    for row in rows:
        if row.old is not None:
            if row.old not in in_baseline and row.disposition != "added":
                problems.append(f"{row.disposition}: {row.old} is not in the baseline")
            if row.old in seen_old:
                problems.append(f"{row.old} is listed twice as an id at Q")
            seen_old.add(row.old)
        if row.new is not None:
            if row.new not in now and row.disposition != "removed":
                problems.append(f"{row.disposition}: {row.new} is not in the final ids")
            if row.new in seen_new:
                problems.append(f"{row.new} is listed twice as an id at head")
            seen_new.add(row.new)
        for own in (row.old, row.new):
            if own is not None and own.startswith(OWN):
                problems.append(f"{own} is this checker's own id, outside the carve rows")
    return problems


def item_name_problems(doc: Doc) -> list[str]:
    """What is untrue of the carve-item cell of each test-id row: it names an item of the carved items.

    An empty cell, or a dash, is the form check's to name (`id_rows`)."""
    items = {cells[0] for cells in table_rows(doc.sections.get(ITEMS, []))}
    rows, _ = id_rows(doc)
    return [
        f"{row.old or row.new}: {row.item!r} is not a carved item"
        for row in rows
        if row.item and row.item != "-" and row.item not in items
    ]


def baseline_problems(baseline: list[str]) -> list[str]:
    problems = [f"no '::' in the line {line!r}" for line in baseline if "::" not in line]
    seen: set[str] = set()
    for line in baseline:
        if line in seen:
            problems.append(f"the id is in the baseline twice: {line}")
        seen.add(line)
    return problems


def expected_ids(doc: Doc, baseline: list[str]) -> set[str]:
    """The ids the list says the battery holds at head: the baseline less what left, plus what came."""
    rows, _ = id_rows(doc)
    left = {row.old for row in rows if row.old is not None and row.disposition != "added"}
    came = {row.new for row in rows if row.new is not None and row.disposition != "removed"}
    return (set(baseline) - left) | came


def coverage_problems(doc: Doc, baseline: list[str], collected: list[str]) -> list[str]:
    """The ids collected at head against the ids the list's rows make of the baseline, exactly."""
    expected, now = expected_ids(doc, baseline), set(collected)
    counts = Counter(collected)
    problems = [f"collected twice: {i}" for i in sorted(i for i in counts if counts[i] > 1)]
    problems += [f"expected by the list, not collected: {i}" for i in sorted(expected - now)]
    problems += [f"collected, not named by the list: {i}" for i in sorted(now - expected)]
    return problems


def end_state_problems(doc: Doc, baseline: list[str], final: list[str]) -> list[str]:
    """The final ids against the baseline as the rows change it: the same set, no id twice."""
    expected, now = expected_ids(doc, baseline), set(final)
    counts = Counter(final)
    problems = [f"the id is in the final ids twice: {i}" for i in sorted(counts) if counts[i] > 1]
    problems += [f"carried by the list, not in the final ids: {i}" for i in sorted(expected - now)]
    problems += [f"in the final ids, not carried by the list: {i}" for i in sorted(now - expected)]
    return problems


def header_problems(doc: Doc) -> list[str]:
    """The sections and their table headers."""
    problems: list[str] = []
    for name in (ITEMS, IDS, RECORDS, NAMES, CROSS, BIND, REQUIREMENTS, HANDOFF, TOTALS):
        if name not in doc.sections:
            problems.append(f"missing section: {name}")
    for name, columns in HEADERS.items():
        if name in doc.sections and table_header(doc.sections[name]) != columns:
            problems.append(f"{name}: the table header is not {columns}")
    return problems


# --- collecting the battery ---------------------------------------------------------------------


@functools.cache
def collected_now() -> tuple[str, ...]:
    """The ids of the battery as it is now, in collection order, less this file's own."""
    folders = [folder for folder in BATTERY if (ROOT / folder).is_dir()]
    done = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-q",
            "-p",
            "no:cacheprovider",
            *folders,
        ],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, done.stdout[-2000:] + done.stderr[-2000:]
    return tuple(
        line for line in done.stdout.splitlines() if "::" in line and not line.startswith(OWN)
    )


def baseline_ids() -> list[str]:
    assert BASELINE.is_file(), f"the baseline is missing: {BASELINE.relative_to(ROOT)}"
    return BASELINE.read_text(encoding="utf-8").splitlines()


def final_ids() -> list[str]:
    assert FINAL.is_file(), f"the final ids are missing: {FINAL.relative_to(ROOT)}"
    return FINAL.read_text(encoding="utf-8").splitlines()


# --- the real list, on this checkout ------------------------------------------------------------


def load() -> Doc:
    assert LIST.is_file(), f"the carve list is missing: {LIST.relative_to(ROOT)}"
    return parse(LIST.read_text(encoding="utf-8"))


def q_here() -> str:
    q = q_commit(load())
    assert HEX40.fullmatch(q), "the list must give Q, the reference commit, as a full hash"
    return q


def needs_history(*refs: str) -> None:
    for ref in refs:
        if not has_commit(ROOT, ref):
            pytest.skip(f"commit {ref} is not in this clone (a shallow clone)")


def test_the_list_names_q_and_the_first_missions_engine():
    doc = load()
    assert HEX40.fullmatch(q_here())
    engine = engine_commit(doc)
    assert HEX40.fullmatch(engine), f"the list must give {ENGINE} as a full hash (R-16)"
    assert engine.startswith(ENGINE)
    assert q_here() != engine


def test_the_header_says_how_to_read_old_code():
    text = "\n".join(load().header)
    assert "git show Q:<path>" in text


def test_q_and_the_engine_are_commits_and_q_is_an_ancestor_of_head():
    q = q_here()
    needs_history(q)
    assert is_ancestor(ROOT, q, "HEAD")
    engine = engine_commit(load())
    needs_history(engine)
    assert has_commit(ROOT, engine)


def test_the_sections_and_their_table_headers_are_there():
    assert header_problems(load()) == []


def test_every_carved_item_is_true():
    q = q_here()
    needs_history(q)
    assert item_problems(load(), ROOT, q) == []


def test_every_record_is_classed_and_reads_at_q():
    q = q_here()
    needs_history(q)
    assert record_problems(load(), ROOT, q) == []


def test_the_baseline_has_no_duplicate_and_every_line_is_an_id():
    assert baseline_problems(baseline_ids()) == []


def test_the_baseline_equals_a_fresh_collection_when_this_checkout_is_q():
    q = q_here()
    needs_history(q)
    head = git(ROOT, "rev-parse", "HEAD").stdout.strip()
    if head != q:
        pytest.skip("this checkout is not Q: a fresh collection at Q is not available")
    assert list(collected_now()) == baseline_ids()


def test_every_test_id_row_is_true():
    doc = load()
    q = q_here()
    needs_history(q)
    assert id_problems(doc, baseline_ids(), final_ids()) == []


def test_every_test_id_row_names_a_carved_item():
    assert item_name_problems(load()) == []


def test_the_ids_collected_equal_the_baseline_as_the_list_changes_it():
    doc = load()
    if in_progress(doc):
        pytest.skip(
            f"the list is marked {MARKER}: the last unit removes the marker and starts this check"
        )
    assert end_state_problems(doc, baseline_ids(), final_ids()) == []


def test_the_final_ids_are_well_formed():
    assert baseline_problems(final_ids()) == []


def test_the_final_ids_equal_a_fresh_collection_when_this_checkout_is_the_frozen_commit():
    head = git(ROOT, "rev-parse", "HEAD").stdout.strip()
    if head != FROZEN:
        pytest.skip("this checkout is not the commit that accepted the carve")
    assert list(collected_now()) == final_ids()


# --- the checks, run on a small repository and small data ---------------------------------------


def commit(repo: Path, message: str) -> str:
    assert git(repo, "add", "-A").returncode == 0
    done = git(
        repo,
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@t",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "-q",
        "-m",
        message,
    )
    assert done.returncode == 0, done.stderr
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def write(repo: Path, relative: str, text: str = "x\n") -> None:
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture
def small(tmp_path: Path) -> dict[str, str]:
    """A repository: Q holds `old/a.py` and `keep/c.py`; the next commit moves `old/a.py` to `new/a.py`."""
    repo = tmp_path / "repo"
    repo.mkdir()
    assert git(repo, "init", "-q").returncode == 0
    write(repo, "old/a.py", "def a():\n    return 1\n")
    write(repo, "keep/c.py")
    q = commit(repo, "q")
    (repo / "new").mkdir()
    (repo / "old" / "a.py").rename(repo / "new" / "a.py")
    (repo / "old").rmdir()
    moving = commit(repo, "move a")
    return {"repo": str(repo), "q": q, "moving": moving}


ENGINE_HASH = ENGINE + "0" * 32


def item_row(
    small: dict[str, str],
    *,
    was: str = "`old/a.py:1-2`",
    became: str = "moved to `new/a.py`",
    commit: str | None = None,
    ids: str = "LR-1",
    read: str = "`git show Q:old/a.py`",
) -> str:
    commit = commit or small["moving"]
    return f"| Item A | {was} | {became} | `{commit}` | {ids} | {read} |"


def list_text(
    small: dict[str, str], *, marker: bool = False, items: str = "", ids: str = ""
) -> str:
    """A list with its sections and table headers, and the given item and id rows."""

    def table(name: str, body: str = "") -> str:
        columns = HEADERS[name]
        rule = "|" + "---|" * len(columns)
        text = f"## {name}\n\n| " + " | ".join(columns) + f" |\n{rule}\n"
        return text + (body + "\n" if body else "")

    return (
        f"# Carve list\n{MARKER if marker else ''}\n\n"
        f"Reference commit Q: `{small['q']}`\n\n"
        f"The first mission's engine (R-16): `{ENGINE_HASH}`\n\n"
        "Read old code with `git show Q:<path>`.\n\n"
        + table(ITEMS, items)
        + "\n"
        + table(IDS, ids)
        + "\n"
        + table(RECORDS)
        + "\n"
        + table(NAMES)
        + "\n"
        + table(CROSS)
        + f"\n## {BIND}\n\n"
        + table(REQUIREMENTS)
        + "\n"
        + table(HANDOFF)
        + "\n"
        + table(TOTALS)
    )


def small_item_problems(small: dict[str, str], **kwargs) -> list[str]:
    doc = parse(list_text(small, items=item_row(small, **kwargs)))
    return item_problems(doc, Path(small["repo"]), small["q"])


def test_a_true_item_row_has_no_problem(small):
    assert small_item_problems(small) == []


def test_a_commit_that_does_not_touch_the_first_path_is_found(small):
    repo = Path(small["repo"])
    write(repo, "keep/d.py")
    other = commit(repo, "other")
    assert any("does not touch" in text for text in small_item_problems(small, commit=other))


def test_a_commit_that_edits_the_first_path_is_enough(small):
    repo = Path(small["repo"])
    write(repo, "keep/c.py", "y\n")
    edit = commit(repo, "edit c")
    problems = small_item_problems(
        small, was="`keep/c.py`", became="reworded", commit=edit, read="`git show Q:keep/c.py`"
    )
    assert problems == []


def test_a_commit_not_reachable_from_head_is_found(small):
    repo = Path(small["repo"])
    assert git(repo, "checkout", "-q", "-b", "other", small["q"]).returncode == 0
    write(repo, "old/a.py", "def a():\n    return 2\n")
    side = commit(repo, "side")
    assert git(repo, "checkout", "-q", "-").returncode == 0
    assert any("not reachable" in text for text in small_item_problems(small, commit=side))


def test_a_removing_commit_that_is_q_itself_is_found(small):
    assert any("not a descendant of Q" in t for t in small_item_problems(small, commit=small["q"]))


def test_a_removing_commit_older_than_q_is_found(small):
    """Reachable from head, touching the first path, and not Q itself: but a commit before Q, not after."""
    repo = Path(small["repo"])
    write(repo, "keep/c.py", "older edit\n")
    older = commit(repo, "edit c, before the carve began")
    write(repo, "keep/e.py")
    later_q = commit(repo, "the carve starts here")
    assert is_ancestor(repo, older, "HEAD") and older != later_q
    doc = parse(
        list_text(
            small,
            items=item_row(
                small,
                was="`keep/c.py`",
                became="reworded",
                commit=older,
                read="`git show Q:keep/c.py`",
            ),
        )
    )
    problems = item_problems(doc, repo, later_q)
    assert any("not a descendant of Q" in text for text in problems), problems


def test_an_unknown_commit_is_found(small):
    problems = small_item_problems(small, commit="1" * 40)
    assert any("removing commit cell" in text for text in problems)


def test_a_first_path_that_does_not_read_at_q_is_found(small):
    problems = small_item_problems(small, was="`never/x.py`", read="`git show Q:never/x.py`")
    assert any("does not read at Q" in text for text in problems)


def test_a_path_that_is_a_folder_reads_at_q(small):
    problems = small_item_problems(small, was="`old/`", read="`git show Q:old/`")
    assert problems == []


def test_a_moved_to_path_that_is_missing_at_head_is_found(small):
    problems = small_item_problems(small, became="moved to `new/nowhere.py`")
    assert any("does not exist at HEAD" in text for text in problems)


def test_a_moved_to_row_that_names_no_path_is_found(small):
    assert any("names no path" in t for t in small_item_problems(small, became="moved to there"))


def test_a_became_cell_of_another_kind_is_found(small):
    assert any("became must start" in t for t in small_item_problems(small, became="gone"))


def test_a_read_cell_that_does_not_name_the_first_path_is_found(small):
    problems = small_item_problems(small, read="`git show Q:keep/c.py`")
    assert any("read-at-Q cell" in text for text in problems)


def test_a_line_range_that_is_not_a_range_is_found(small):
    problems = small_item_problems(small, was="`old/a.py:one`")
    assert any("line range" in text for text in problems)


def test_an_empty_requirement_cell_is_found(small):
    assert any("requirement ids cell" in t for t in small_item_problems(small, ids=""))


def test_a_row_of_the_wrong_width_is_found(small):
    doc = parse(list_text(small, items="| Item A | `old/a.py` |"))
    assert any("6 expected" in text for text in item_problems(doc, Path(small["repo"]), small["q"]))


def test_a_record_must_be_classed_and_read_at_q(small):
    def problems(row: str) -> list[str]:
        doc = parse(list_text(small))
        doc.sections[RECORDS] += [row]
        return record_problems(doc, Path(small["repo"]), small["q"])

    assert problems("| `keep/c.py` | design | a status line |") == []
    assert any("reads at Q" in t or "must name" in t for t in problems("| `x.py` | design | r |"))
    assert any("class" in t for t in problems("| `keep/c.py` | other | r |"))


def test_the_marker_is_read_from_the_header_only():
    assert in_progress(parse(f"# t\n{MARKER}\n\n## S\n"))
    assert not in_progress(parse(f"# t\n\n## S\n{MARKER}\n"))
    assert not in_progress(parse("# t\n\n## S\n"))


def test_the_marker_line_of_a_list_text_is_found_and_its_removal_is_seen(small):
    marked = list_text(small, marker=True)
    assert in_progress(parse(marked))
    removed = "\n".join(line for line in marked.splitlines() if line.strip() != MARKER)
    assert not in_progress(parse(removed))
    assert not in_progress(parse(list_text(small, marker=False)))


def test_a_missing_section_or_a_wrong_table_header_is_found(small):
    text = list_text(small)
    assert header_problems(parse(text.replace(f"## {TOTALS}", "## Elsewhere"))) == [
        f"missing section: {TOTALS}"
    ]
    wrong = text.replace("| id at q |", "| the id |")
    assert any(IDS in t for t in header_problems(parse(wrong)))


# The test-id rows.

BASELINE_IDS = [
    "tests/logical/test_a.py::test_one",
    "tests/logical/test_a.py::test_two[a b-`x`]",
    "tests/logical/test_a.py::test_three",
]


def id_doc(small: dict[str, str], *rows: str) -> Doc:
    return parse(list_text(small, ids="\n".join(rows)))


def test_ids_may_hold_spaces_and_backticks(small):
    row = "| `tests/logical/test_a.py::test_two[a b-`x`]` | removed | - | Item A |"
    doc = id_doc(small, row)
    rows, problems = id_rows(doc)
    assert problems == []
    assert rows[0].old == "tests/logical/test_a.py::test_two[a b-`x`]"
    assert id_problems(doc, BASELINE_IDS, BASELINE_IDS[:1]) == []


def test_a_removed_id_must_be_in_the_baseline(small):
    row = "| `tests/logical/test_a.py::test_gone` | removed | - | Item A |"
    problems = id_problems(id_doc(small, row), BASELINE_IDS, BASELINE_IDS)
    assert problems == ["removed: tests/logical/test_a.py::test_gone is not in the baseline"]


def test_a_moved_id_must_be_in_the_baseline_and_collected_at_its_new_place(small):
    new = "tests/support/test_a.py::test_one"
    row = f"| `{BASELINE_IDS[0]}` | moved | `{new}` | Item A |"
    assert id_problems(id_doc(small, row), BASELINE_IDS, [*BASELINE_IDS[1:], new]) == []
    missing = id_problems(id_doc(small, row), BASELINE_IDS, BASELINE_IDS[1:])
    assert missing == [f"moved: {new} is not in the final ids"]
    unknown = f"| `tests/logical/test_a.py::test_x` | moved | `{new}` | Item A |"
    problems = id_problems(id_doc(small, unknown), BASELINE_IDS, [*BASELINE_IDS, new])
    assert problems == ["moved: tests/logical/test_a.py::test_x is not in the baseline"]


def test_an_added_id_must_be_collected_now(small):
    row = "| - | added | `tests/logical/test_b.py::test_new` | Item A |"
    assert id_problems(id_doc(small, row), BASELINE_IDS, BASELINE_IDS) == [
        "added: tests/logical/test_b.py::test_new is not in the final ids"
    ]
    collected = [*BASELINE_IDS, "tests/logical/test_b.py::test_new"]
    assert id_problems(id_doc(small, row), BASELINE_IDS, collected) == []


def test_a_row_of_a_wrong_form_is_found(small):
    cases = {
        "| `tests/a.py::t` | gone | - | Item A |": "is not one of",
        "| `tests/a.py::t` | removed | `tests/a.py::t` | Item A |": "must be -",
        "| - | removed | - | Item A |": "must be given",
        "| - | added | - | Item A |": "must be given",
        "| `tests/a.py::t` | added | `tests/b.py::t` | Item A |": "must be -",
        "| `tests/a.py::t` | moved | `tests/a.py::t` | Item A |": "equals",
        "| `tests/a.py` | removed | - | Item A |": "not a test id",
        "| `tests/a.py::t` | removed | - | |": "no carve item",
        "| `tests/a.py::t` | removed |": "4 expected",
    }
    for row, expected in cases.items():
        _, problems = id_rows(id_doc(small, row))
        assert any(expected in text for text in problems), (row, problems)


def test_an_id_listed_twice_is_found(small):
    rows = [f"| `{BASELINE_IDS[0]}` | removed | - | Item A |"] * 2
    assert any("twice" in t for t in id_problems(id_doc(small, *rows), BASELINE_IDS, BASELINE_IDS))


def test_an_id_at_head_listed_twice_is_found(small):
    new = "tests/support/test_a.py::test_one"
    rows = [
        f"| `{BASELINE_IDS[0]}` | moved | `{new}` | Item A |",
        f"| `{BASELINE_IDS[1]}` | moved | `{new}` | Item A |",
    ]
    collected = [BASELINE_IDS[2], new]
    problems = id_problems(id_doc(small, *rows), BASELINE_IDS, collected)
    assert problems == [f"{new} is listed twice as an id at head"]


def test_a_test_id_row_naming_no_carved_item_is_found(small):
    row = f"| `{BASELINE_IDS[0]}` | removed | - | Item B |"
    doc = parse(list_text(small, items=item_row(small), ids=row))
    assert item_name_problems(doc) == [f"{BASELINE_IDS[0]}: 'Item B' is not a carved item"]
    row = f"| `{BASELINE_IDS[0]}` | removed | - | Item A |"
    assert item_name_problems(parse(list_text(small, items=item_row(small), ids=row))) == []
    # an added row has its id at head, and is held to the same
    row = f"| - | added | `{BASELINE_IDS[0]}` | Item B |"
    problems = item_name_problems(parse(list_text(small, items=item_row(small), ids=row)))
    assert problems == [f"{BASELINE_IDS[0]}: 'Item B' is not a carved item"]


def test_a_row_for_this_files_own_id_is_found(small):
    own = OWN + "test_x"
    row = f"| - | added | `{own}` | Item A |"
    problems = id_problems(id_doc(small, row), BASELINE_IDS, [*BASELINE_IDS, own])
    assert any("own id" in text for text in problems)


# The baseline.


def test_a_baseline_with_a_duplicate_or_a_line_without_an_id_is_found():
    assert baseline_problems(BASELINE_IDS) == []
    assert baseline_problems([*BASELINE_IDS, BASELINE_IDS[0]]) == [
        f"the id is in the baseline twice: {BASELINE_IDS[0]}"
    ]
    assert baseline_problems([*BASELINE_IDS, "tests/a.py"]) == ["no '::' in the line 'tests/a.py'"]


# The coverage: what is collected at head is the baseline as the rows change it.


def test_with_no_rows_the_collected_ids_are_the_baseline(small):
    doc = parse(list_text(small))
    assert coverage_problems(doc, BASELINE_IDS, BASELINE_IDS) == []


def test_the_coverage_is_the_baseline_less_removed_and_moved_plus_moved_added_and_re_id(small):
    new_moved = "tests/support/test_a.py::test_one"
    added = "tests/logical/test_b.py::test_new"
    new_re_id = "tests/logical/test_a.py::test_three_renamed"
    rows = [
        f"| `{BASELINE_IDS[0]}` | moved | `{new_moved}` | Item A |",
        f"| `{BASELINE_IDS[1]}` | removed | - | Item A |",
        f"| - | added | `{added}` | Item A |",
        f"| `{BASELINE_IDS[2]}` | re-id'd | `{new_re_id}` | Item A |",
    ]
    doc = id_doc(small, *rows)
    assert expected_ids(doc, BASELINE_IDS) == {new_moved, added, new_re_id}
    assert coverage_problems(doc, BASELINE_IDS, [new_moved, added, new_re_id]) == []


def test_an_id_collected_that_no_row_names_is_found(small):
    doc = parse(list_text(small))
    extra = "tests/logical/test_b.py::test_stray"
    problems = coverage_problems(doc, BASELINE_IDS, [*BASELINE_IDS, extra])
    assert problems == [f"collected, not named by the list: {extra}"]


def test_a_baseline_id_that_is_gone_without_a_row_is_found(small):
    doc = parse(list_text(small))
    problems = coverage_problems(doc, BASELINE_IDS, BASELINE_IDS[1:])
    assert problems == [f"expected by the list, not collected: {BASELINE_IDS[0]}"]


def test_an_id_collected_twice_is_found(small):
    doc = parse(list_text(small))
    problems = coverage_problems(doc, BASELINE_IDS, [*BASELINE_IDS, BASELINE_IDS[0]])
    assert problems == [f"collected twice: {BASELINE_IDS[0]}"]


def test_a_row_that_removes_an_id_still_collected_is_found(small):
    row = f"| `{BASELINE_IDS[0]}` | removed | - | Item A |"
    problems = coverage_problems(id_doc(small, row), BASELINE_IDS, BASELINE_IDS)
    assert problems == [f"collected, not named by the list: {BASELINE_IDS[0]}"]


# The end state, frozen: the rows carry the baseline exactly to the final ids.


def test_rows_that_carry_the_baseline_to_the_final_ids_exactly_have_no_problem(small):
    new_moved = "tests/support/test_a.py::test_one"
    added = "tests/logical/test_b.py::test_new"
    doc = id_doc(
        small,
        f"| `{BASELINE_IDS[0]}` | moved | `{new_moved}` | Item A |",
        f"| `{BASELINE_IDS[1]}` | removed | - | Item A |",
        f"| - | added | `{added}` | Item A |",
    )
    final = [BASELINE_IDS[2], new_moved, added]
    assert end_state_problems(doc, BASELINE_IDS, final) == []


def test_a_final_id_that_no_row_and_no_baseline_entry_carries_is_found(small):
    stray = "tests/logical/test_b.py::test_stray"
    problems = end_state_problems(id_doc(small), BASELINE_IDS, [*BASELINE_IDS, stray])
    assert problems == [f"in the final ids, not carried by the list: {stray}"]


def test_a_row_whose_new_id_is_not_a_final_id_is_found(small):
    added = "tests/logical/test_b.py::test_new"
    doc = id_doc(small, f"| - | added | `{added}` | Item A |")
    problems = end_state_problems(doc, BASELINE_IDS, BASELINE_IDS)
    assert problems == [f"carried by the list, not in the final ids: {added}"]


def test_a_removed_row_whose_old_id_is_still_a_final_id_is_found(small):
    doc = id_doc(small, f"| `{BASELINE_IDS[0]}` | removed | - | Item A |")
    problems = end_state_problems(doc, BASELINE_IDS, BASELINE_IDS)
    assert problems == [f"in the final ids, not carried by the list: {BASELINE_IDS[0]}"]


def test_a_baseline_id_missing_from_the_final_ids_without_a_row_is_found(small):
    problems = end_state_problems(id_doc(small), BASELINE_IDS, BASELINE_IDS[1:])
    assert problems == [f"carried by the list, not in the final ids: {BASELINE_IDS[0]}"]


def test_a_final_id_listed_twice_is_found(small):
    final = [*BASELINE_IDS, BASELINE_IDS[0]]
    problems = end_state_problems(id_doc(small), BASELINE_IDS, final)
    assert problems == [f"the id is in the final ids twice: {BASELINE_IDS[0]}"]
