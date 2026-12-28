"""The documentation scope record (notes/mission-3/documentation-scope.md) is well formed and covers what it must.

The record lays out the site's pages in one table: page, audience, quadrant, fed by, generated, written in, first
release. These tests read that table and fail on a page without an audience, quadrant, source, phase or first-release
mark from the allowed sets; on a source path that does not exist; on a generated page without its generator and its
check; on an audience that lacks a tutorial or how-to page, or an explanation page (in the table, and in the first
release); on a first release whose coverage table leaves out one of the mission's four requirements or names a page
that is not a first-release row; and on a duplicate page name. They also fail when the tree of section 3 or the list
of section 6 names a page that the table does not, or the table has a page they leave out.

The checks are functions of a text and a repository, so that the last block of tests runs each on a small text and a
small repository and shows that it fails on the fault it is for. The real tests run them on this checkout.
"""

from __future__ import annotations

import re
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

# Section headings are found by a word they hold, so that a heading's number or wording may move.
TABLE = "page table"
TREE = "the tree"
RELEASE = "first release"

PATH_IN_TEXT = re.compile(r"[\w.\-]+(?:/[\w.\-]+)+\.(?:py|md|yaml|sh|ttl)")
GENERATOR = re.compile(r"^generator:\s*(?P<gen>.+?);\s*check:\s*(?P<check>\S.*)$")


# --- reading the record ---------------------------------------------------------------------------


@dataclass
class Doc:
    header: list[str]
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
    """Split the record into its header (before the first second-level heading) and its sections."""
    header: list[str] = []
    sections: dict[str, list[str]] = {}
    current = header
    for line in text.splitlines():
        if line.startswith("## "):
            current = sections.setdefault(line[3:].strip(), [])
        else:
            current.append(line)
    return Doc(header, sections)


def section(doc: Doc, key: str) -> list[str] | None:
    """The lines of the first section whose heading holds `key` (case ignored), or None."""
    for heading, lines in doc.sections.items():
        if key in heading.lower():
            return lines
    return None


def table_lines(lines: list[str]) -> list[list[str]]:
    """Every row of the table in `lines` as its cells: the header, the rule, then the body."""
    return [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in lines
        if line.lstrip().startswith("|")
    ]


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
    lines = section(doc, TREE)
    if lines is None:
        return None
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


def exists(repo: Path, path: str) -> bool:
    """Whether `path` names something inside the repository (no absolute path, no climbing out)."""
    if path.startswith("/") or ".." in Path(path).parts:
        return False
    return (repo / path).exists()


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
            outside = path.startswith("/") or ".." in Path(path).parts
            what = "is not a repository path" if outside else "does not exist"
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
    ]


# --- the real record --------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def doc() -> Doc:
    assert RECORD.is_file(), f"{RECORD} is not written"
    return parse(RECORD.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def pages(doc) -> list[Page]:
    rows, found = read_pages(doc)
    assert found == []
    assert rows, "the page table has no rows"
    return rows


def test_the_record_has_the_sections_this_unit_writes(doc):
    for number in ("1.", "2.", "3.", "4.", "6."):
        assert any(head.startswith(number) for head in doc.sections), number
    audiences = " ".join(section(doc, "audiences") or []).lower()
    for name in AUDIENCES:
        assert name in audiences, name


def test_the_record_passes_every_check():
    assert problems(RECORD.read_text(encoding="utf-8"), ROOT) == []


def test_every_page_has_each_cell_from_its_set(pages):
    assert [t for page in pages for t in cell_problems(page)] == []


def test_every_fed_by_names_existing_paths_or_a_phase(pages):
    assert [t for page in pages for t in fed_problems(page, ROOT)] == []


def test_every_generated_page_names_a_generator_and_a_check(pages):
    assert [t for page in pages for t in generated_problems(page, ROOT)] == []
    assert any(page.generated != "-" for page in pages)


def test_no_page_name_is_used_twice(pages):
    assert duplicate_problems(pages) == []


def test_every_audience_has_a_tutorial_or_how_to_and_an_explanation_page(pages):
    assert audience_problems(pages, "the table") == []


def test_the_first_release_gives_every_audience_the_same(pages):
    first = [page for page in pages if page.first_release == "yes"]
    assert first
    assert audience_problems(first, "the first release") == []


def test_the_first_release_covers_the_missions_four_requirements(doc, pages):
    assert coverage_problems(doc, pages) == []


def test_the_tree_and_the_release_list_agree_with_the_table(doc, pages):
    assert tree_problems(doc, pages) == []
    assert release_list_problems(doc, pages) == []


@pytest.mark.parametrize(
    ("requirement", "pages", "expected"),
    [
        ("R-21", "Home", f"R-21: the coverage row does not name '{GAMES[1]}'"),
        ("D-9", "Home", f"D-9: the coverage row does not name '{API}'"),
        ("R-11", API, "R-11: the coverage row names none of"),
        ("R-14", GAMES[0], f"R-14: the coverage row does not name '{API}'"),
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


def record_text(rows=None, header=None, tree=None, listed=None, coverage=None, cover_head=None):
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


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("audience", "operator"),
        ("audience", ""),
        ("quadrant", "guide"),
        ("written in", "phase 4"),
        ("written in", "later"),
        ("first release", "maybe"),
        ("first release", ""),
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
        ("`a/nowhere.md`", "does not exist"),
        ("phase 0", "outside 1 to 6"),
        ("phase 7", "outside 1 to 6"),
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
        ("generator: `gen/make.py`", "a generator and a check"),
        ("generator: `gen/make.py`; check:", "a generator and a check"),
        ("check: `gen/test_make.py`", "a generator and a check"),
        ("a generated page", "a generator and a check"),
        ("generator: `gen/absent.py`; check: `gen/test_make.py`", "generator path"),
        ("generator: phase 9; check: `gen/test_make.py`", "outside 1 to 6"),
        ("generator: `gen/make.py`; check: `gen/test_absent.py`", "check path"),
        ("generator: `gen/make.py`, `gen/absent.py`; check: a test", "generator path"),
    ],
)
def test_a_generated_page_without_its_generator_or_check_is_found(small, value, expected):
    assert any(expected in t for t in found(record_text(changed(9, "generated", value)), small))


@pytest.mark.parametrize(
    ("index", "column", "value"),
    [
        (1, "fed by", "`a/source.md`; `a/more.md`; phase 3"),
        (9, "generated", "generator: phase 6; check: a test that the page equals its source"),
        (9, "generated", "generator: `gen/make.py`, phase 5; check: `gen/test_make.py` and a test"),
        (9, "generated", "generator: gen/make.py; check: uv run python gen/make.py --check"),
    ],
)
def test_paths_and_phases_in_one_cell_and_a_generator_that_exists_are_clean(
    small, index, column, value
):
    assert found(record_text(changed(index, column, value)), small) == []


@pytest.mark.parametrize(
    ("index", "column", "value", "message", "in_table"),
    [
        (5, "quadrant", "reference", "governance has no tutorial or how-to page", True),
        (8, "quadrant", "reference", "custodian has no explanation page", True),
        (
            3,
            "audience",
            "all",
            "player has no tutorial or how-to page",
            True,
        ),  # `all` is no stand-in
        (5, "first release", "later", "governance has no tutorial or how-to page", False),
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
    [
        ([r for r in COVERAGE_ROWS if r[0] != gone], f"{gone}: the coverage table has no row")
        for gone in ("D-9", "R-11", "R-14", "R-21")
    ]
    + [
        (swap("R-21", ""), "R-21: its coverage row names no page"),
        (swap("R-11", "Take a turn; Nowhere"), "R-11: 'Nowhere' is not a row"),
        (swap("R-21", "Later page"), "R-21: 'Later page' is not a first-release page"),
        ([*COVERAGE_ROWS, COVERAGE_ROWS[0]], "D-9: the coverage table lists it twice"),
        (swap("R-21", "Home"), "R-21: the coverage row does not name 'Learn it'"),
        (swap("D-9", "Home"), "D-9: the coverage row does not name 'API'"),
        (swap("R-11", "Take a turn; Home"), "R-11: the coverage row names none of Deploy it"),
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


def test_a_row_the_tree_leaves_out_is_found(small):
    names = [row[0] for row in GOOD if row[0] != "Facilities"]
    assert any(
        "the tree leaves out 'Facilities'" in t for t in found(record_text(tree=names), small)
    )


@pytest.mark.parametrize("fence", ["a missing fence", "a missing section"])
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
