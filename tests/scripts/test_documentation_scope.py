"""The documentation scope record (notes/mission-3/documentation-scope.md) is well formed and covers what it must.

The record lays out the site's pages in one table: page, audience, quadrant, fed by, generated, written in, first
release. These tests read that table and fail on a page without an audience, quadrant, source, phase or first-release
mark from the allowed sets; on a source path that does not exist; on a generated page without its generator and its
check; on an audience that lacks a tutorial or how-to page, or an explanation page (in the table, and in the first
release); on a first release whose coverage table leaves out one of the mission's four requirements or names a page
that is not a first-release row; and on a duplicate page name. They also fail when the tree of section 3 or the list
of section 6 names a page that the table does not, or the table has a page they leave out.

Two more tables are read against the page table and two source files. The concept map (section 5) holds each of the
closing plan's 18 concepts and each of the carve list's four hand-off rows, by number and name, each with pages that
are rows of the table or a reason. The generated table (section 7) equals the table's generated rows, with its
`Exists now` cell true to the checkout.

The move of the glossary and the crosswalk (section 9) is prose, and the last block of tests checks the move itself: the
new paths, the pointers, that no file outside the records of history names an old path, and the history `git log --follow`
reaches. Two more are read as prose with a fixed form. The table of the checks the build must pass (section 8) fails on other
columns, an empty cell, a phase that is not `phase N` with N from 1 to 6, and a missing row for any of the five checks
the scope names. The questions for phase 6's sprint (section 10) fail when not numbered Q1.. in turn, when one has no
`Recommendation:` line, or when fewer than eight are asked. Nothing here asserts that `mkdocs.yml` or a `docs`
dependency group is absent: the package's acceptance checks that once, and phase 6 adds them.

The checks are functions of a text and a repository, so that the last block of tests runs each on a small text and a
small repository and shows that it fails on the fault it is for. The real tests run them on this checkout.
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "notes" / "mission-3" / "documentation-scope.md"

COLUMNS = ["page", "audience", "quadrant", "fed by", "generated", "written in", "first release"]
PEOPLE = ("designer", "player", "governance", "custodian")
AUDIENCES = (*PEOPLE, "all")
QUADRANTS = ("tutorial", "how-to", "explanation", "reference")
WRITTEN = ("phase 5", "phase 6", "phase 7")
FIRST = ("yes", "later")
PHASES = range(1, 7)  # a source or generator that does not exist yet is written in one of these
# What each mission requirement needs of the first release: the pages that must all be named in its coverage row,
# and pages of which at least one must be. The names are those of the page table: a name the table lacks is a fault.
API, GLOSSARY, CROSSWALK = (
    "Reference: the API",
    "Reference: the glossary",
    "Reference: the crosswalk",
)
TURNS = ("How to take a turn through MCP", "How to take a turn from the command line")
GAMES = tuple(f"Guide: preconfigured game {letter}" for letter in "ABC")
Need = tuple[tuple[str, ...], tuple[str, ...]]  # (all of these, at least one of these)
REQUIRED: dict[str, Need] = {
    "D-9": ((API, GLOSSARY, CROSSWALK), ()),
    "R-11": (("The examples gallery and the table of their games",), TURNS),
    "R-14": ((API,), ("Tutorial 1: your first game", GAMES[0])),
    "R-21": (GAMES, ()),
}
COVERAGE = ["requirement", "what it asks", "pages"]
READING = ["audience", "pages in reading order"]

# Section headings are found by a word they hold, so that a heading's number or wording may move.
TABLE = "page table"
TREE = "the tree"
RELEASE = "first release"
MAP = "concept map"
GENERATED = "what is generated"

CLOSING = ROOT / "work-packages" / "MISSION-2-closing-plan.md"
CARVE = ROOT / "work-packages" / "WP19-carve-list.md"
MAP_COLUMNS = ["concept", "source", "page(s)", "reason it is not documentation"]
SOURCES = {"C": "closing plan section 1", "H": "carve list hand-off"}
GENERATED_COLUMNS = ["page", "source", "generator", "check", "exists now"]
# The checks the build must pass (section 8), as the scope names them, found by the words a row's first cell holds.
BUILD = "build must pass"
BUILD_COLUMNS = ["check", "what it does", "runs where", "needs", "phase that adds it"]
BUILD_NAMED = ("strict build", "docstring lint", "guides' code", "link check", "currency")
QUESTIONS = "questions for phase"  # section 10's numbered questions, `**Q1. title.**`, each with a `Recommendation:` line
MIN_QUESTIONS = 8

PATH_IN_TEXT = re.compile(r"[\w.\-]+(?:/[\w.\-]+)+\.(?:py|md|yaml|sh|ttl)")
GENERATOR = re.compile(r"^generator:\s*(?P<gen>.+?);\s*check:\s*(?P<check>\S.*)$")


# --- reading the record ---------------------------------------------------------------------------


@dataclass
class Doc:
    sections: dict[str, list[str]]


@dataclass
class Page:
    name: str
    audience: str
    quadrant: str
    fed_by: str
    generated: str
    written_in: str
    first_release: str


def parse(text: str) -> Doc:
    """Split the record into its second-level sections, by heading; the lines before the first are dropped."""
    sections: dict[str, list[str]] = {}
    current: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            current = sections.setdefault(line[3:].strip(), [])
        else:
            current.append(line)
    return Doc(sections)


def section(doc: Doc, key: str) -> list[str] | None:
    """The lines of the first section whose heading holds `key` (case ignored), or None."""
    for heading, lines in doc.sections.items():
        if key in heading.lower():
            return lines
    return None


def tables(lines: list[str]) -> list[list[list[str]]]:
    """Each table in `lines` (a run of lines starting `|`) as its rows of cells: the header, the rule, then the body."""
    found: list[list[list[str]]] = []
    run = False
    for line in lines:
        if line.lstrip().startswith("|"):
            if not run:
                found.append([])
            found[-1].append([cell.strip() for cell in line.strip().strip("|").split("|")])
        run = line.lstrip().startswith("|")
    return found


def table_lines(lines: list[str]) -> list[list[str]]:
    """The rows of the first table in `lines`, or none."""
    return tables(lines)[0] if tables(lines) else []


def read_pages(doc: Doc) -> tuple[list[Page], list[str]]:
    """The rows of the page table as pages, and what is wrong with the table's shape."""
    lines = section(doc, TABLE)
    if lines is None:
        return [], [f"missing section: the {TABLE}"]
    rows = table_lines(lines)
    if not rows or [cell.lower() for cell in rows[0]] != COLUMNS:
        return [], [f"the {TABLE} must have exactly the columns {' | '.join(COLUMNS)}"]
    pages, found = [], []
    for cells in rows[2:]:
        if len(cells) != len(COLUMNS):
            found.append(f"{cells[0]}: {len(cells)} cells, {len(COLUMNS)} expected")
        else:
            pages.append(Page(*cells))
    return pages, found


def listed_names(lines: list[str]) -> list[str]:
    """The names of the lines that start with `- ` (a list item or a tree's page line)."""
    return [line.strip()[2:].strip() for line in lines if line.strip().startswith("- ")]


def tree_block(doc: Doc) -> list[str] | None:
    """The first fenced block of the tree's section, or None."""
    lines = section(doc, TREE) or []
    block: list[str] = []
    inside = False
    for line in lines:
        if line.startswith("```"):
            if inside:
                return block
            inside = True
        elif inside:
            block.append(line)
    return None


# --- the checks -----------------------------------------------------------------------------------


def one_of(page: Page, label: str, value: str, allowed: tuple[str, ...]) -> list[str]:
    if value in allowed:
        return []
    return [f"{page.name}: {label} '{value}' is not one of {', '.join(allowed)}"]


def cell_problems(page: Page) -> list[str]:
    """The audience, quadrant, phase and first-release cells hold values of their sets."""
    return [
        *one_of(page, "audience", page.audience, AUDIENCES),
        *one_of(page, "quadrant", page.quadrant, QUADRANTS),
        *one_of(page, "written in", page.written_in, WRITTEN),
        *one_of(page, "first release", page.first_release, FIRST),
    ]


def phase_problem(page: Page, item: str, what: str) -> list[str]:
    """`phase N` with N from 1 to 6 is no problem; another number is."""
    number = int(item.split()[1])
    if number in PHASES:
        return []
    return [f"{page.name}: {what} '{item}' is outside {PHASES[0]} to {PHASES[-1]}"]


def outside(path: str) -> bool:
    """Whether `path` is absolute or climbs out of the repository, so that it names no repository path."""
    return path.startswith("/") or ".." in Path(path).parts


def exists(repo: Path, path: str) -> bool:
    """Whether `path` names something inside the repository."""
    return not outside(path) and (repo / path).exists()


def fed_problems(page: Page, repo: Path) -> list[str]:
    """Each Fed by item is a backticked repository path that exists, or `phase N` with N from 1 to 6."""
    items = [item.strip() for item in page.fed_by.split(";")]
    if items == [""] or items == ["-"]:
        return [f"{page.name}: fed by names no source"]
    found: list[str] = []
    for item in items:
        ticked = re.fullmatch(r"`([^`]+)`", item)
        if re.fullmatch(r"phase \d+", item):
            found += phase_problem(page, item, "fed by")
        elif ticked is None:
            found.append(
                f"{page.name}: fed by item '{item}' is neither a backticked path nor `phase N`"
            )
        elif not exists(repo, ticked.group(1)):
            path = ticked.group(1)
            what = "is not a repository path" if outside(path) else "does not exist"
            found.append(f"{page.name}: fed by path '{path}' {what}")
    return found


def generated_problems(page: Page, repo: Path) -> list[str]:
    """A generated page names its generator (an existing path, or `phase N`) and its check."""
    if page.generated == "-":
        return []
    match = GENERATOR.match(page.generated)
    if match is None:
        return [
            f"{page.name}: a generated page needs 'generator: <path or phase N>; check: <path or command>', a generator and a check"
        ]
    found: list[str] = []
    for item in (part.strip().strip("`") for part in match["gen"].split(",")):
        if re.fullmatch(r"phase \d+", item):
            found += phase_problem(page, item, "generator")
        elif not exists(repo, item):
            found.append(f"{page.name}: generator path '{item}' does not exist")
    for path in PATH_IN_TEXT.findall(match["check"].replace("`", "")):
        if not exists(repo, path):
            found.append(f"{page.name}: check path '{path}' does not exist")
    return found


def duplicate_problems(pages: list[Page]) -> list[str]:
    seen: set[str] = set()
    found: list[str] = []
    for page in pages:
        if page.name in seen:
            found.append(f"{page.name}: the page name is used twice")
        seen.add(page.name)
    return found


def audience_problems(pages: list[Page], where: str) -> list[str]:
    """Each of the four audiences has a tutorial or how-to page, and an explanation page (not counting `all`)."""
    found: list[str] = []
    prefix = "" if where == "the table" else f"{where}: "
    for audience in PEOPLE:
        kinds = {page.quadrant for page in pages if page.audience == audience}
        if not kinds & {"tutorial", "how-to"}:
            found.append(f"{prefix}{audience} has no tutorial or how-to page")
        if "explanation" not in kinds:
            found.append(f"{prefix}{audience} has no explanation page")
    return found


def coverage_problems(
    doc: Doc, pages: list[Page], required: dict[str, Need] = REQUIRED
) -> list[str]:
    """The coverage table names, for each requirement, the first-release pages that meet it."""
    lines = section(doc, RELEASE)
    if lines is None:
        return [f"missing section: the {RELEASE}"]
    rows = table_lines(lines)
    if not rows or [cell.lower() for cell in rows[0]] != COVERAGE:
        return [f"the coverage table must have exactly the columns {' | '.join(COVERAGE)}"]
    by_name = {page.name: page for page in pages}
    covered: dict[str, list[str]] = {}
    found: list[str] = []
    for cells in rows[2:]:
        if len(cells) != len(COVERAGE):
            found.append(f"coverage row '{cells[0]}': {len(cells)} cells, {len(COVERAGE)} expected")
            continue
        requirement = cells[0].strip("` *")
        if requirement in covered:
            found.append(f"{requirement}: the coverage table lists it twice")
        covered[requirement] = [n.strip().strip("`") for n in cells[2].split(";") if n.strip()]
    for requirement, (needed, one_of_these) in required.items():
        if requirement not in covered:
            found.append(f"{requirement}: the coverage table has no row for it")
            continue
        if not covered[requirement]:
            found.append(f"{requirement}: its coverage row names no page")
        found += [
            f"{requirement}: required page '{n}' is not a row of the page table"
            for n in (*needed, *one_of_these)
            if n not in by_name
        ]
        found += [
            f"{requirement}: the coverage row does not name '{n}'"
            for n in needed
            if n in by_name and n not in covered[requirement]
        ]
        if one_of_these and not set(one_of_these) & set(covered[requirement]):
            found.append(f"{requirement}: the coverage row names none of {'; '.join(one_of_these)}")
    for requirement, names in covered.items():
        for name in names:
            if name not in by_name:
                found.append(f"{requirement}: '{name}' is not a row of the page table")
            elif by_name[name].first_release != "yes":
                found.append(f"{requirement}: '{name}' is not a first-release page")
    return found


def same_names(label: str, listed: list[str], wanted: list[str], where: str) -> list[str]:
    """Each listed name is one of `wanted` and each wanted name is listed."""
    found = [f"{label} names '{n}', which is not {where}" for n in listed if n not in wanted]
    return found + [f"{label} leaves out '{n}', {where}" for n in wanted if n not in listed]


def tree_problems(doc: Doc, pages: list[Page]) -> list[str]:
    """The tree's page lines (those starting `- `) are exactly the table's pages."""
    block = tree_block(doc)
    if block is None:
        return [f"missing the tree: a fenced block in the section on {TREE}"]
    where = "a row of the page table"
    return same_names("the tree", listed_names(block), [p.name for p in pages], where)


def release_list_problems(doc: Doc, pages: list[Page]) -> list[str]:
    """The first release's list (lines starting `- `) is exactly the rows marked `yes`."""
    lines = section(doc, RELEASE)
    if lines is None:
        return [f"missing section: the {RELEASE}"]
    marked = [page.name for page in pages if page.first_release == "yes"]
    return same_names("the first release", listed_names(lines), marked, "marked yes in the table")


def reading_problems(doc: Doc, pages: list[Page]) -> list[str]:
    """The reading-order table (in the first release's section) lists, for each audience, exactly the pages marked
    `yes` for it, each page once, tutorials first, then how-tos, explanations and reference pages."""
    lines = section(doc, RELEASE)
    if lines is None:
        return []  # the section's absence is reported by the coverage and list checks
    found_tables = [t for t in tables(lines) if t[0][0].lower() == READING[0]]
    if not found_tables or [cell.lower() for cell in found_tables[0][0]] != READING:
        shape = f"exactly the columns {' | '.join(READING)}"
        return [f"the first release has no table of the audiences and their pages, with {shape}"]
    by_name = {page.name: page for page in pages}
    found: list[str] = []
    seen: set[str] = set()
    for cells in found_tables[0][2:]:
        if len(cells) != len(READING):
            found.append(f"reading row '{cells[0]}': {len(cells)} cells, {len(READING)} expected")
            continue
        audience = cells[0].strip("` *")
        if audience in seen:
            found.append(f"{audience}: the reading-order table lists it twice")
        seen.add(audience)
        names = [n.strip().strip("`") for n in cells[1].split(";") if n.strip()]
        wanted = [p.name for p in pages if p.first_release == "yes" and p.audience == audience]
        for name in dict.fromkeys(names):
            page = by_name.get(name)
            if page is None:
                found.append(f"{audience}: '{name}' is not a row of the page table")
            elif page.first_release != "yes":
                found.append(f"{audience}: '{name}' is not a first-release page")
            elif page.audience != audience:
                found.append(
                    f"'{name}' is listed under {audience}, but the page table gives {page.audience}"
                )
        found += [
            f"{audience}: the reading order leaves out '{n}'" for n in wanted if n not in names
        ]
        found += [
            f"{audience}: '{n}' is listed twice" for n in dict.fromkeys(names) if names.count(n) > 1
        ]
        order = [
            QUADRANTS.index(by_name[n].quadrant)
            for n in names
            if n in by_name and by_name[n].quadrant in QUADRANTS
        ]
        if order != sorted(order):
            found.append(
                f"{audience}: the pages are out of reading order (tutorials, how-tos, explanations, reference)"
            )
    found += [
        f"the reading-order table has no row for audience '{a}'" for a in AUDIENCES if a not in seen
    ]
    return found


def problems(text: str, repo: Path, required: dict[str, Need] = REQUIRED) -> list[str]:
    """Everything wrong with a record's text, read against a repository."""
    doc = parse(text)
    pages, found = read_pages(doc)
    if found or not pages:
        return found or ["the page table has no rows"]
    for page in pages:
        found += cell_problems(page) + fed_problems(page, repo) + generated_problems(page, repo)
    first = [page for page in pages if page.first_release == "yes"]
    return [
        *found,
        *duplicate_problems(pages),
        *audience_problems(pages, "the table"),
        *audience_problems(first, "the first release"),
        *coverage_problems(doc, pages, required),
        *tree_problems(doc, pages),
        *release_list_problems(doc, pages),
        *reading_problems(doc, pages),
    ]


def read_table(
    doc: Doc, key: str, columns: list[str], label: str
) -> tuple[list[list[str]], list[str]]:
    """The body rows of the table of the section holding `key`, and what is wrong with its shape."""
    lines = section(doc, key)
    if lines is None:
        return [], [f"missing section: the {label}"]
    rows = table_lines(lines)
    if not rows or [cell.lower() for cell in rows[0]] != columns:
        return [], [f"the {label} must have exactly the columns {' | '.join(columns)}"]
    return [row for row in rows[2:] if len(row) == len(columns)], []


def plan_names(text: str) -> dict[int, str]:
    """The closing plan's concepts, by number: the bold name of each row of its section 1's table."""
    names: dict[int, str] = {}
    for line in section(parse(text), "user concepts") or []:
        match = re.match(r"\|\s*(\d+)\s*\|\s*\*\*(.+?)\*\*", line)
        if match:
            names[int(match[1])] = match[2].rstrip(":.")
    return names


def handoff_names(text: str) -> list[str]:
    """The carve list's hand-off rows, in table order: the name before the colon of each row's first cell."""
    lines = section(parse(text), "hand-off to the documentation") or []
    matches = (re.match(r"\|\s*\d+\.\s*([^:|]+):", line) for line in lines)
    return [match[1].strip() for match in matches if match]


def map_problems(doc: Doc, pages: list[Page], closing: str, carve: str) -> list[str]:
    """Every concept of the closing plan (C) and of the hand-off (H) is a row with pages or a reason."""
    rows, found = read_table(doc, MAP, MAP_COLUMNS, MAP)
    wanted = {f"C{n}": (name, SOURCES["C"]) for n, name in plan_names(closing).items()}
    wanted |= {f"H{i}": (n, SOURCES["H"]) for i, n in enumerate(handoff_names(carve), 1)}
    names = {page.name for page in pages}
    seen: set[str] = set()
    for concept, source, where, reason in rows:
        key, _, name = concept.partition(" ")
        if key in seen:
            found.append(f"{key}: the concept map lists it twice")
        seen.add(key)
        if key not in wanted:
            found.append(f"{concept}: is not a concept of the closing plan or the hand-off")
        elif (name, source) != wanted[key]:
            want = wanted[key]
            found.append(f"{key}: expected '{want[0]}' from {want[1]}, read '{name}' from {source}")
        listed = [] if where in ("", "-") else [n.strip() for n in where.split(";")]
        found += [
            f"{key}: page '{n}' is not a row of the page table" for n in listed if n not in names
        ]
        if not listed and reason in ("", "-"):
            found.append(f"{key}: names no page and gives no reason")
        if listed and reason != "-":
            found.append(f"{key}: names pages, so its reason must be -")
    return found + [
        f"{key} {name}: the concept map leaves it out"
        for key, (name, _) in wanted.items()
        if key not in seen
    ]


def exists_now(generator: str, repo: Path) -> str:
    """`yes` when every generator path exists; `no (phase N)` when one is still to be written."""
    items = [item.strip().strip("`") for item in generator.split(",")]
    phases = [item for item in items if re.fullmatch(r"phase \d+", item)]
    if phases:
        return f"no ({phases[0]})"
    return "yes" if all(exists(repo, item) for item in items) else "no"


def generated_table_problems(doc: Doc, pages: list[Page], repo: Path) -> list[str]:
    """The generated table is the page table's generated rows: source, generator, check and what exists."""
    rows, found = read_table(doc, GENERATED, GENERATED_COLUMNS, "generated table")
    wanted: dict[str, list[str]] = {}
    for page in pages:
        match = GENERATOR.match(page.generated)
        if match:
            gen = match["gen"].strip()
            wanted[page.name] = [page.fed_by, gen, match["check"].strip(), exists_now(gen, repo)]
    seen: set[str] = set()
    for name, *cells in rows:
        if name in seen:
            found.append(f"{name}: the generated table lists it twice")
        seen.add(name)
        if name not in wanted:
            found.append(
                f"the generated table names '{name}', which is not a generated row of the page table"
            )
            continue
        for label, got, want in zip(GENERATED_COLUMNS[1:], cells, wanted[name]):
            if got != want:
                found.append(
                    f"{name}: {label} reads '{got}', the page table and the repository give '{want}'"
                )
    return found + [
        f"the generated table leaves out '{name}', a generated row of the page table"
        for name in wanted
        if name not in seen
    ]


def build_problems(doc: Doc) -> list[str]:
    """The checks the build must pass: exact columns, every cell filled, a phase as `phase N` (N 1 to 6), the five named."""
    rows, found = read_table(doc, BUILD, BUILD_COLUMNS, "checks the build must pass")
    for row in rows:
        found += [
            f"{row[0]}: {label} is empty"
            for label, cell in zip(BUILD_COLUMNS[1:], row[1:])
            if not cell
        ]
        phase = re.fullmatch(r"phase (\d+)", row[-1])
        if row[-1] and not (phase and int(phase[1]) in PHASES):
            found.append(f"{row[0]}: phase '{row[-1]}' is not `phase N` with N from 1 to 6")
    names = " ".join(row[0].lower() for row in rows)
    return found + [f"the checks leave out the {name}" for name in BUILD_NAMED if name not in names]


def question_problems(doc: Doc, minimum: int = MIN_QUESTIONS) -> list[str]:
    """The questions are `**Q1. title.**`, `**Q2. ...` in turn, each with a `Recommendation:` line, and at least `minimum`."""
    lines = section(doc, QUESTIONS)
    if lines is None:
        return ["missing section: the questions for phase 6's opening sprint"]
    numbers: list[int] = []
    recommended: list[bool] = []
    for line in lines:
        asked = re.match(r"\*\*Q(\d+)\.", line)
        if asked:
            numbers.append(int(asked[1]))
            recommended.append(False)
        elif line.startswith("Recommendation:") and recommended:
            recommended[-1] = True
    found = []
    if numbers != list(range(1, len(numbers) + 1)):
        found.append(f"the questions are not numbered Q1.. consecutively: {numbers}")
    found += [f"Q{n}: no recommendation" for n, ok in zip(numbers, recommended) if not ok]
    if len(numbers) < minimum:
        found.append(f"{len(numbers)} questions: at least {minimum} questions are asked")
    return found


# --- the real record --------------------------------------------------------------------------------


def test_the_record_has_the_sections_this_unit_writes():
    doc = parse(RECORD.read_text(encoding="utf-8"))
    audiences = " ".join(section(doc, "audiences") or []).lower()
    for name in AUDIENCES:
        assert name in audiences, name


def test_the_record_passes_every_check():
    text = RECORD.read_text(encoding="utf-8")
    assert problems(text, ROOT) == []
    # not vacuous: the table has pages, generated ones, and a first release
    pages, _ = read_pages(parse(text))
    assert pages
    assert any(page.generated != "-" for page in pages)
    assert any(page.first_release == "yes" for page in pages)


def real_parts() -> tuple[Doc, list[Page]]:
    doc = parse(RECORD.read_text(encoding="utf-8"))
    return doc, read_pages(doc)[0]


def test_the_concept_map_holds_the_closing_plans_18_concepts_and_the_four_hand_off_rows():
    closing, carve = (path.read_text(encoding="utf-8") for path in (CLOSING, CARVE))
    assert sorted(plan_names(closing)) == list(range(1, 19))
    assert len(handoff_names(carve)) == 4
    doc, pages = real_parts()
    assert map_problems(doc, pages, closing, carve) == []


def test_the_generated_table_passes_on_this_checkout():
    doc, pages = real_parts()
    assert generated_table_problems(doc, pages, ROOT) == []


def test_the_build_checks_and_the_questions_pass_on_this_checkout():
    doc, _ = real_parts()
    assert build_problems(doc) == []
    assert question_problems(doc) == []


@pytest.mark.parametrize(
    ("requirement", "pages", "expected"),
    [
        ("R-11", API, "R-11: the coverage row names none of"),
    ],
)
def test_the_real_record_fails_when_a_requirement_row_names_other_pages(
    requirement, pages, expected
):
    text = RECORD.read_text(encoding="utf-8")
    row = next(line for line in text.splitlines() if line.startswith(f"| {requirement} |"))
    changed_text = text.replace(row, f"| {requirement} | what it asks | {pages} |")
    assert any(expected in t for t in problems(changed_text, ROOT))


# --- each check fails on its fault ------------------------------------------------------------------

# A small good record: a how-to or tutorial and an explanation for each of the four audiences, the pages the four
# requirements need, one generated page, a page left for later, and a tree and a list that name the same pages.

FILES = ("a/source.md", "a/more.md", "gen/make.py", "gen/test_make.py")
GEN = "generator: `gen/make.py`; check: `gen/test_make.py`"
GOOD = [
    ["Home", "all", "explanation", "`a/source.md`", "-", "phase 6", "yes"],
    ["Learn it", "designer", "tutorial", "`a/source.md`; phase 5", "-", "phase 6", "yes"],
    ["Slots", "designer", "explanation", "`a/more.md`", "-", "phase 6", "yes"],
    ["Take a turn", "player", "how-to", "phase 4", "-", "phase 6", "yes"],
    ["What a player is", "player", "explanation", "`a/source.md`", "-", "phase 6", "yes"],
    ["Read reports", "governance", "how-to", "phase 5", "-", "phase 6", "yes"],
    ["Goals", "governance", "explanation", "`a/more.md`", "-", "phase 6", "yes"],
    ["Deploy it", "custodian", "how-to", "phase 4", "-", "phase 6", "yes"],
    ["Facilities", "custodian", "explanation", "`a/more.md`", "-", "phase 6", "yes"],
    ["API", "designer", "reference", "phase 4", GEN, "phase 6", "yes"],
    ["Later page", "designer", "how-to", "`a/source.md`", "-", "phase 6", "later"],
]
LATER = 10  # the row of GOOD that no list, tree rule or coverage row depends on
COVERAGE_ROWS = [
    ["D-9", "the generated reference", "API; Home"],
    ["R-11", "a served example", "Take a turn; Deploy it"],
    ["R-14", "a strict build, tested guides", "API; Learn it"],
    ["R-21", "a guide for each game", "Learn it; Slots"],
]
SMALL: dict[str, Need] = {
    "D-9": (("API", "Home"), ()),
    "R-11": (("Take a turn",), ("Deploy it", "Later page")),
    "R-14": (("API",), ("Learn it", "Slots")),
    "R-21": (("Learn it", "Slots"), ()),
}
HEAD = ["Page", "Audience", "Quadrant", "Fed by", "Generated", "Written in", "First release"]
COVERAGE_HEAD = ["Requirement", "What it asks", "Pages"]


def row_text(cells: list[str]) -> str:
    return "| " + " | ".join(cells) + " |"


def reading_rows(rows=None) -> list[list[str]]:
    """What the reading-order table says of `rows`: each audience's first-release pages, by quadrant."""
    rows = GOOD if rows is None else rows
    return [
        [
            audience,
            "; ".join(
                row[0]
                for quadrant in QUADRANTS
                for row in rows
                if row[1] == audience and row[2] == quadrant and row[-1] == "yes"
            ),
        ]
        for audience in AUDIENCES
    ]


def record_text(
    rows=None, header=None, tree=None, listed=None, coverage=None, cover_head=None, reading=None
):
    """A record of the shape the checks read; each argument replaces one part of the good one."""
    rows = GOOD if rows is None else rows
    tree = [row[0] for row in rows] if tree is None else tree
    listed = [row[0] for row in rows if row[-1] == "yes"] if listed is None else listed
    coverage = COVERAGE_ROWS if coverage is None else coverage
    head, cover_head = header or HEAD, cover_head or COVERAGE_HEAD
    lines = ["# Record", "", "## 3. The tree", "", "```text", "Home"]
    lines += [f"  - {name}" for name in tree] + ["```", "", "## 4. The page table", ""]
    lines += [row_text(head), row_text(["---"] * len(head))] + [row_text(row) for row in rows]
    lines += ["", "## 6. The first release", ""] + [f"- {name}" for name in listed] + [""]
    lines += [row_text(cover_head), row_text(["---"] * 3)] + [row_text(r) for r in coverage]
    if reading is not False:
        reading = reading_rows(rows) if reading is None else reading
        lines += ["", row_text(["Audience", "Pages in reading order"]), row_text(["---"] * 2)]
        lines += [row_text(r) for r in reading]
    return "\n".join(lines) + "\n"


@pytest.fixture
def small(tmp_path) -> Path:
    """A repository holding FILES, beside a file outside it that `../outside.md` would reach."""
    repo = tmp_path / "repo"
    for name in FILES:
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text("x\n", encoding="utf-8")
    (tmp_path / "outside.md").write_text("x\n", encoding="utf-8")
    return repo


def found(text: str, repo: Path, required: dict[str, Need] = SMALL) -> list[str]:
    return problems(text, repo, required)


def changed(index: int, column: str, value: str) -> list[list[str]]:
    """GOOD with one cell of one row replaced."""
    rows = [list(row) for row in GOOD]
    rows[index][COLUMNS.index(column)] = value
    return rows


def swap(requirement: str, pages: str) -> list[list[str]]:
    """The coverage rows with one requirement's pages replaced."""
    return [[r[0], r[1], pages] if r[0] == requirement else r for r in COVERAGE_ROWS]


def test_the_small_record_is_clean(small):
    assert found(record_text(), small) == []


def test_a_page_table_with_no_rows_is_found(small):
    assert found(record_text(rows=[], tree=[], listed=[]), small) == ["the page table has no rows"]


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("audience", "operator"),
        ("quadrant", "guide"),
        ("written in", "phase 4"),
        ("first release", "maybe"),
    ],
)
def test_a_cell_outside_its_set_is_found_with_no_other_fault(small, column, value):
    result = found(record_text(changed(LATER, column, value)), small)
    assert len(result) == 1
    assert result[0].startswith(f"Later page: {column} '{value}' is not one of ")


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("", "fed by names no source"),
        ("-", "fed by names no source"),
        ("a/source.md", "neither a backticked path nor"),
        ("phase 0", "outside 1 to 6"),
        ("`a/source.md`; `a/gone.md`", "does not exist"),
    ],
)
def test_a_fed_by_that_is_not_an_existing_path_or_a_phase_is_found(small, value, expected):
    assert any(expected in t for t in found(record_text(changed(1, "fed by", value)), small))


@pytest.mark.parametrize("kind", ["climbs out", "absolute"])
def test_a_path_outside_the_repository_is_found_though_it_exists(small, kind):
    path = "../outside.md" if kind == "climbs out" else str(small.parent / "outside.md")
    assert (small / path).exists()
    result = found(record_text(changed(1, "fed by", f"`{path}`")), small)
    assert any("is not a repository path" in t for t in result)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("generator: `gen/make.py`; check:", "a generator and a check"),
        ("generator: phase 9; check: `gen/test_make.py`", "outside 1 to 6"),
        ("generator: `gen/make.py`; check: `gen/test_absent.py`", "check path"),
        ("generator: `gen/make.py`, `gen/absent.py`; check: a test", "generator path"),
    ],
)
def test_a_generated_page_without_its_generator_or_check_is_found(small, value, expected):
    assert any(expected in t for t in found(record_text(changed(9, "generated", value)), small))


@pytest.mark.parametrize(
    ("index", "column", "value", "message", "in_table"),
    [
        (
            3,
            "audience",
            "all",
            "player has no tutorial or how-to page",
            True,
        ),  # `all` is no stand-in
        (6, "first release", "later", "governance has no explanation page", False),
    ],
)
def test_an_audience_without_a_how_to_or_an_explanation_is_found_where_it_lacks_it(
    small, index, column, value, message, in_table
):
    result = found(record_text(changed(index, column, value)), small)
    assert (message in result) == in_table  # the table's own check, with no prefix
    assert "the first release: " + message in result  # the first release lacks it either way


def test_a_duplicate_page_name_is_found(small):
    result = found(record_text([*GOOD, list(GOOD[2])]), small)
    assert "Slots: the page name is used twice" in result


@pytest.mark.parametrize(
    ("coverage", "expected"),
    [([r for r in COVERAGE_ROWS if r[0] != "D-9"], "D-9: the coverage table has no row")]
    + [
        (swap("R-21", ""), "R-21: its coverage row names no page"),
        (swap("R-11", "Take a turn; Nowhere"), "R-11: 'Nowhere' is not a row"),
        (swap("R-21", "Later page"), "R-21: 'Later page' is not a first-release page"),
        ([*COVERAGE_ROWS, COVERAGE_ROWS[0]], "D-9: the coverage table lists it twice"),
        (swap("D-9", "Home"), "D-9: the coverage row does not name 'API'"),
        (swap("R-14", "API"), "R-14: the coverage row names none of Learn it; Slots"),
        ([COVERAGE_ROWS[0][:2], *COVERAGE_ROWS[1:]], "coverage row 'D-9': 2 cells, 3 expected"),
    ],
)
def test_a_coverage_table_that_misses_a_requirement_or_its_pages_is_found(
    small, coverage, expected
):
    assert any(expected in t for t in found(record_text(coverage=coverage), small))


def test_a_required_page_the_table_lacks_is_found(small):
    required = {**SMALL, "D-9": (("Nowhere page",), ())}
    result = found(record_text(), small, required)
    assert "D-9: required page 'Nowhere page' is not a row of the page table" in result


def test_a_coverage_table_with_other_columns_is_found(small):
    result = found(record_text(cover_head=["Requirement", "Asks", "Pages"]), small)
    assert (
        "the coverage table must have exactly the columns requirement | what it asks | pages"
        in result
    )


def test_a_page_in_the_tree_that_is_not_a_row_is_found(small):
    result = found(record_text(tree=[*(row[0] for row in GOOD), "Invented"]), small)
    assert any("the tree names 'Invented'" in t for t in result)


@pytest.mark.parametrize("fence", ["a missing fence"])
def test_a_missing_tree_is_found(small, fence):
    text = record_text()
    text = (
        text.replace("```text", "").replace("```", "")
        if fence == "a missing fence"
        else text.replace("## 3. The tree", "## 3. x")
    )
    assert any(t.startswith("missing the tree") for t in found(text, small))


def test_a_release_list_that_differs_from_the_marked_rows_is_found(small):
    marked = [row[0] for row in GOOD if row[-1] == "yes"]
    extra = found(record_text(listed=[*marked, "Later page"]), small)
    assert any("the first release names 'Later page'" in t for t in extra)
    short = found(record_text(listed=marked[1:]), small)
    assert any(f"the first release leaves out '{marked[0]}'" in t for t in short)


def test_a_table_with_other_columns_or_a_short_row_is_found(small):
    result = found(record_text(header=[HEAD[0], "Who", *HEAD[2:]]), small)
    assert any("exactly the columns" in t for t in result)
    result = found(record_text([GOOD[0][:6], *GOOD[1:]]), small)
    assert any("6 cells, 7 expected" in t for t in result)


@pytest.mark.parametrize(
    ("heading", "expected", "times"),
    [
        ("## 4. The page table", "missing section: the page table", 1),
        (
            "## 6. The first release",
            "missing section: the first release",
            2,
        ),  # the list and the table
    ],
)
def test_a_missing_page_table_or_first_release_section_is_found(small, heading, expected, times):
    text = record_text().replace(heading, heading[:5] + "x")
    assert found(text, small).count(expected) == times


def reading_with(audience: str, change) -> list[list[str]]:
    """The good reading-order rows with the cell of `audience` replaced by `change(its page names)`."""
    return [
        [name, "; ".join(change(cell.split("; ")))] if name == audience else [name, cell]
        for name, cell in reading_rows()
    ]


@pytest.mark.parametrize(
    ("reading", "expected"),
    [
        (reading_with("custodian", lambda n: n[:-1]), "leaves out 'Facilities'"),
        (
            reading_with("designer", lambda n: [*n, "Later page"]),
            "'Later page' is not a first-release page",
        ),
        (
            reading_with("designer", lambda n: [*n, "Invented"]),
            "'Invented' is not a row of the page table",
        ),
        (
            [
                [a, c.replace("; Goals", "") if a == "governance" else c + "; Goals"]
                if a in ("governance", "custodian")
                else [a, c]
                for a, c in reading_rows()
            ],
            "'Goals' is listed under custodian, but the page table gives governance",
        ),
        (reading_rows()[:-1], "no row for audience 'all'"),
        (reading_with("designer", lambda n: [*n, n[0]]), "'Learn it' is listed twice"),
        ([*reading_rows(), reading_rows()[0]], "designer: the reading-order table lists it twice"),
        (
            reading_with("designer", lambda n: n[::-1]),
            "are out of reading order",
        ),
    ],
)
def test_a_reading_order_table_that_differs_from_the_first_release_rows_is_found(
    small, reading, expected
):
    assert any(expected in t for t in found(record_text(reading=reading), small))


def test_a_missing_reading_order_table_or_other_columns_are_found(small):
    result = found(record_text(reading=False), small)
    assert any("no table of the audiences and their pages" in t for t in result)
    text = record_text().replace("| Audience | Pages in reading order |", "| Audience | Pages |")
    assert any("no table of the audiences" in t for t in found(text, small))


# --- the concept map and what is generated ------------------------------------

PLAN = "## 1. User concepts\n\n| # | Concept |\n|---|---|\n| 1 | **Alpha one:** a | b |\n| 2 | **Beta.** c | d |\n"
CARVE_TEXT = (
    "## Hand-off to the documentation\n\n| Concept | Record |\n|---|---|\n| 1. Alpha one: a | r |\n"
)
C, H = SOURCES["C"], SOURCES["H"]
MAP_GOOD = [
    ["C1 Alpha one", C, "Home; Slots", "-"],
    ["C2 Beta", C, "-", "the examples' and tests' business"],
    ["H1 Alpha one", H, "Learn it", "-"],
]
GEN_GOOD = [["API", "phase 4", "`gen/make.py`", "`gen/test_make.py`", "yes"]]


def with_tables(rows=None, map_rows=MAP_GOOD, gen_rows=GEN_GOOD, heads=None):
    """A small record with a concept map and a generated table; `heads` replaces headers."""
    heads = {
        "map": ["Concept", "Source", "Page(s)", "Reason it is not documentation"],
        "gen": ["Page", "Source", "Generator", "Check", "Exists now"],
        **(heads or {}),
    }
    lines = [record_text(rows)]
    for title, key, body in (
        ("5. The concept map", "map", map_rows),
        ("7. What is generated and from what", "gen", gen_rows),
    ):
        lines += ["", f"## {title}", "", row_text(heads[key]), row_text(["---"] * len(heads[key]))]
        lines += [row_text(row) for row in body]
    doc = parse("\n".join(lines))
    return doc, read_pages(doc)[0]


def test_the_small_concept_map_and_generated_table_are_clean(small):
    doc, pages = with_tables()
    assert map_problems(doc, pages, PLAN, CARVE_TEXT) == []
    assert generated_table_problems(doc, pages, small) == []


def test_the_closing_plans_and_the_carve_lists_concepts_are_read_by_number_and_name():
    assert plan_names(PLAN) == {1: "Alpha one", 2: "Beta"}
    assert handoff_names(CARVE_TEXT) == ["Alpha one"]


def mapped(index: int, column: int, value: str) -> list[list[str]]:
    """MAP_GOOD with one cell replaced."""
    rows = [list(row) for row in MAP_GOOD]
    rows[index][column] = value
    return rows


@pytest.mark.parametrize(
    ("rows", "expected"),
    [
        (MAP_GOOD[1:], "C1 Alpha one: the concept map leaves it out"),
        ([*MAP_GOOD, ["C3 Gamma", C, "Home", "-"]], "C3 Gamma: is not a concept of"),
        ([*MAP_GOOD, MAP_GOOD[0]], "C1: the concept map lists it twice"),
        (mapped(0, 0, "C1 Alpha"), "C1: expected 'Alpha one'"),
        (mapped(2, 1, C), "H1: expected 'Alpha one' from carve list hand-off"),
        (mapped(0, 2, "Home; Nowhere"), "C1: page 'Nowhere' is not a row of the page table"),
        (mapped(1, 3, ""), "C2: names no page and gives no reason"),
        (mapped(0, 3, "not needed"), "C1: names pages, so its reason must be -"),
        (mapped(0, 2, ""), "C1: names no page and gives no reason"),
    ],
)
def test_a_concept_map_that_misses_a_concept_or_its_page_or_reason_is_found(rows, expected):
    doc, pages = with_tables(map_rows=rows)
    assert any(expected in t for t in map_problems(doc, pages, PLAN, CARVE_TEXT))


@pytest.mark.parametrize(
    ("rows", "expected"),
    [
        ([], "leaves out 'API', a generated row of the page table"),
        ([*GEN_GOOD, ["Home", "x", "y", "z", "yes"]], "names 'Home', which is not a generated"),
        ([*GEN_GOOD, GEN_GOOD[0]], "API: the generated table lists it twice"),
        (
            [["API", "phase 4", "`gen/other.py`", "`gen/test_make.py`", "yes"]],
            "API: generator reads",
        ),
    ],
)
def test_a_generated_table_that_differs_from_the_page_tables_generated_rows_is_found(
    small, rows, expected
):
    doc, pages = with_tables(gen_rows=rows)
    assert any(expected in t for t in generated_table_problems(doc, pages, small))


@pytest.mark.parametrize(
    ("generated", "now"),
    [
        ("generator: `gen/make.py`, phase 5; check: a test", "no (phase 5)"),
        ("generator: `gen/make.py`, `gen/absent.py`; check: a test", "no"),
        ("generator: `gen/make.py`, `a/more.md`; check: a test", "yes"),
    ],
)
def test_exists_now_is_yes_only_when_every_generator_path_exists(small, generated, now):
    gen = generated.split(";")[0].removeprefix("generator: ")
    row = [["API", "phase 4", gen, "a test", now]]
    doc, pages = with_tables(rows=changed(9, "generated", generated), gen_rows=row)
    assert generated_table_problems(doc, pages, small) == []
    other = "yes" if now != "yes" else "no (phase 6)"
    doc, pages = with_tables(
        rows=changed(9, "generated", generated), gen_rows=[[*row[0][:4], other]]
    )
    assert any("exists now reads" in t for t in generated_table_problems(doc, pages, small))


# --- the build checks and the questions ----------------------------------------------------------------


def build_doc_rows() -> list[list[str]]:
    return [[f"The {name}", "does it", "check.sh", "a tool", "phase 6"] for name in BUILD_NAMED]


def build_doc(rows=None, head=None) -> Doc:
    rows = build_doc_rows() if rows is None else rows
    head = head or [c.capitalize() for c in BUILD_COLUMNS]
    lines = ["## 8. The checks the build must pass", "", row_text(head), row_text(["---"] * 5)]
    return parse("\n".join([*lines, *map(row_text, rows)]))


def questions_doc(numbers=(1, 2, 3), skip=0) -> Doc:
    lines = ["## 10. The questions for phase 6's opening sprint", ""]
    for n in numbers:
        lines += [f"**Q{n}. A question.** Why it matters.", ""]
        lines += [] if n == skip else ["Recommendation: do it.", ""]
    return parse("\n".join(lines))


def build_edit(index: int, column: int, value: str) -> list[list[str]]:
    rows = [list(row) for row in build_doc_rows()]
    rows[index][column] = value
    return rows


@pytest.mark.parametrize(
    ("rows", "head", "expected"),
    [
        (build_doc_rows()[:3] + build_doc_rows()[4:], None, "the checks leave out the link check"),
        (build_edit(1, 3, ""), None, "The docstring lint: needs is empty"),
        (build_edit(2, 4, "phase 7"), None, "phase 'phase 7' is not `phase N` with N from 1 to 6"),
        (build_edit(2, 4, "nightly"), None, "phase 'nightly' is not `phase N` with N from 1 to 6"),
        (
            None,
            ["Check", "What", "Runs where", "Needs", "Phase that adds it"],
            "exactly the columns",
        ),
    ],
)
def test_a_build_checks_table_that_lacks_a_check_a_cell_or_a_phase_is_found(rows, head, expected):
    assert any(expected in t for t in build_problems(build_doc(rows, head)))


@pytest.mark.parametrize(
    ("doc", "expected"),
    [
        (parse("# nothing"), "missing section"),
        (questions_doc((1, 3, 4)), "not numbered Q1.. consecutively"),
        (questions_doc(skip=2), "Q2: no recommendation"),
        (questions_doc((1, 2)), "at least 3 questions"),
    ],
)
def test_questions_that_skip_a_number_a_recommendation_or_fall_short_are_found(doc, expected):
    assert any(expected in t for t in question_problems(doc, 3))


# --- the move of the approved glossary and its crosswalk ---------------------------------

NEW_GLOSSARY = "docs/vocabulary/glossary.md"
NEW_CROSSWALK = "docs/vocabulary/crosswalk"
CROSSWALK_FILES = ("build.py", "crosswalk.md", "crosswalk.ttl", "sources.md")
OLD_GLOSSARY = "notes/mission-2/glossary-draft.md"
OLD_CROSSWALK = "notes/mission-2/crosswalk"
OLD_NAMES = ("glossary-draft", "mission-2/crosswalk")  # the two names of the old-path search
# The commit that created each moved file, which `git log --follow` must reach from the new path.
CREATED = {
    NEW_GLOSSARY: "7ef6bfc9",
    f"{NEW_CROSSWALK}/build.py": "bbfb897c",
    f"{NEW_CROSSWALK}/crosswalk.md": "bbfb897c",
    f"{NEW_CROSSWALK}/crosswalk.ttl": "bbfb897c",
    f"{NEW_CROSSWALK}/sources.md": "cc5115d7",
}
FIGURES = [
    f"docs/images/{name}.svg"
    for name in ("abstraction-levels", "action-arena", "dependency-structure")
]
# Where an old path may still be named: the records of history, the two pointers, this record and this test's data.
POINTERS = (OLD_GLOSSARY, f"{OLD_CROSSWALK}/README.md")
ALLOWED_OLD = (
    *POINTERS,
    "notes/mission-3/documentation-scope.md",
    "tests/scripts/test_documentation_scope.py",
)


def git(*args: str, repo: Path = ROOT) -> str:
    done = subprocess.run(["git", *args], cwd=repo, check=False, capture_output=True, text=True)
    return done.stdout


def is_history(path: str) -> bool:
    """The history set: the work packages, the first two missions' documents and the mission's."""
    name = path.split("/")[-1]
    return path.startswith("work-packages/") or (
        "/" not in path
        and (name == "MISSION-3.md" or (name.startswith("MISSION-2") and name.endswith(".md")))
    )


def old_path_readers(repo: Path, files: list[str]) -> list[str]:
    """The files, outside the places that may name them, that hold an old path of the glossary or the crosswalk."""
    found = []
    for name in files:
        if is_history(name) or name in ALLOWED_OLD:
            continue
        path = repo / name
        if path.is_file() and any(
            old in path.read_text(encoding="utf-8", errors="ignore") for old in OLD_NAMES
        ):
            found.append(name)
    return found


def test_the_glossary_and_the_crosswalk_are_at_their_new_paths_and_the_glossarys_link_holds():
    glossary = ROOT / NEW_GLOSSARY
    assert glossary.is_file()
    for name in CROSSWALK_FILES:
        assert (ROOT / NEW_CROSSWALK / name).is_file(), name
    links = [
        target.split("#")[0]
        for target in re.findall(r"\]\(([^)\s]+)\)", glossary.read_text(encoding="utf-8"))
        if not target.startswith(("http:", "https:", "#", "mailto:"))
    ]
    assert links  # the crosswalk's
    for target in links:
        assert (glossary.parent / target).exists(), target


def test_each_old_path_is_a_pointer_to_the_new_one():
    old = (ROOT / OLD_GLOSSARY).read_text(encoding="utf-8")
    assert len(old.splitlines()) == 1 and NEW_GLOSSARY in old
    assert git("ls-files", OLD_CROSSWALK).split() == [f"{OLD_CROSSWALK}/README.md"]
    assert NEW_CROSSWALK in (ROOT / OLD_CROSSWALK / "README.md").read_text(encoding="utf-8")


def test_no_file_outside_the_records_of_history_names_an_old_path():
    assert old_path_readers(ROOT, git("ls-files").splitlines()) == []


@pytest.mark.parametrize(
    "old", ["glossary-draft", "mission-2/crosswalk"]
)  # the old-path search, one name at a time
def test_a_file_that_names_an_old_path_is_found(tmp_path, old):
    names = ["live.md", "work-packages/record.md", "MISSION-2.md", "sub/MISSION-3.md"]
    for name in names:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(f"see {old}\n", encoding="utf-8")
    assert old_path_readers(tmp_path, names) == ["live.md", "sub/MISSION-3.md"]


@pytest.mark.parametrize("new", CREATED)
def test_git_log_follows_each_moved_file_back_through_its_old_path(new):
    created = CREATED[new]
    if not git("rev-parse", "--verify", "--quiet", f"{created}^{{commit}}"):
        pytest.skip(f"commit {created} is not in this clone (a shallow clone)")
    history = git("log", "--follow", "--format=%H", "--", new).split()
    assert any(commit.startswith(created) for commit in history), (
        f"{new}: {len(history)} commits, none is {created}"
    )


def test_the_figures_are_the_only_images_the_documentation_holds():
    assert git("ls-files", "docs/images").split() == FIGURES
