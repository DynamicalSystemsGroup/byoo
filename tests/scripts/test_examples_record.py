"""The examples record (notes/mission-3/examples/) keeps one form, and this check reads it.

The record is an index (README.md) and one entry per game. The index holds the diversity table, the results table of
the eleven rows and the discoveries table. An entry has four bold labels in order (Game, Rows, Played, Results), and
its Results table has one row per row the game presses.

The checks are functions of a text (and a repository root, where a path or a test is cited), so that each is shown
on a small text to fail on the fault it is for. What the record must hold (the eleven ids, the four result kinds, the
five games and their rows, the labels and columns) is written here as data, from the scope, and never read from the
record. The real tests read the index's diversity table now. They check an entry only if its file exists (none
does yet, so that loop is empty and passes), and the index's results and discoveries tables only once they hold rows
or 'None found.'. Three bindings are deferred to the last unit, which fills the index and adds them: that all five
entries exist, that the index's results table holds the eleven ids (`results_problems`), and that each entry covers
exactly its game's rows (`entry_rows_complete`, shown on planted cases only until then).
"""

from __future__ import annotations

import ast
import re
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "notes" / "mission-3" / "examples"
INDEX = EXAMPLES / "README.md"

IDS = ["F1", "F2", "F3", "F4", "F6", "Q1", "Q2", "Q6", "Q7", "Q8", "Q9"]
KINDS = ["wrong", "held", "not a fault", "not expressible"]
HOMES = ["phase 3", "phase 5", "none"]
# game -> (its rows, its entry file, its module, its test file)
GAMES = {
    "fishery": (["F3", "F6", "Q1"], "fishery.md", "fishery.py", "test_contract_fishery.py"),
    "review desk": (
        ["F1", "F2", "Q8", "Q9"],
        "review_desk.md",
        "review_desk.py",
        "test_contract_review_desk.py",
    ),
    "dock gate": (["F4", "Q2"], "dock_gate.md", "dock_gate.py", "test_contract_dock_gate.py"),
    "route choice": (["Q6"], "route_choice.md", "route_choice.py", "test_contract_route_choice.py"),
    "tender": (["Q7"], "tender.md", "tender.py", "test_contract_tender.py"),
}
LABELS = ["Game", "Rows", "Played", "Results"]
RESULT_COLUMNS = ["id", "kind", "test", "contract path", "read against", "proposed home"]
INDEX_RESULT_COLUMNS = [
    "id",
    "game",
    "kind",
    "test",
    "contract path",
    "read against",
    "proposed home",
]
SLOTS = ["roles", "metrics", "ledger", "playbooks", "couplings"]
PROFILE = ["filled", "empty"]
DIVERSITY_COLUMNS = ["game", "world model", "rules", *SLOTS, "nearest existing example"]
DISCOVERY_COLUMNS = ["kind", "name", "date", "item", "evidence", "proposed home"]
DISCOVERY_KINDS = ["fault", "question"]
NONE_FOUND = "None found."
PLACEHOLDER = "Written by the last unit."
SECTIONS = [
    "What this record is",
    "Diversity",
    "The form of an entry",
    "Results",
    "Discoveries",
    "Sources",
]
SOURCES_STATEMENT = "The games are synthetic. No private source was read."
LABEL = re.compile(r"^[ \t]*\*\*(Game|Rows|Played|Results)[.:]?\*\*", re.MULTILINE)
LINE_SUFFIX = re.compile(r":\d+(?:-\d+)?$")
TEST_REF = re.compile(r"^(tests/contract_examples/test_\w+\.py)::(test_\w+)$")


# --- reading ---------------------------------------------------------------------------------------


def headings(text: str, prefix: str = "## ") -> list[str]:
    """The titles of the lines that start with `prefix`."""
    return [line[len(prefix) :].strip() for line in text.splitlines() if line.startswith(prefix)]


def section(text: str, title: str) -> list[str] | None:
    """The lines of the second-level section called `title`, or None."""
    lines: list[str] | None = None
    for line in text.splitlines():
        if line.startswith("## "):
            if lines is not None:
                return lines
            lines = [] if line[3:].strip() == title else None
        elif lines is not None:
            lines.append(line)
    return lines


def tables(lines: list[str]) -> list[list[list[str]]]:
    """Each table in `lines` (a run of lines starting `|`) as rows of cells: the header, the rule, then the body."""
    found: list[list[list[str]]] = []
    run = False
    for line in lines:
        if line.lstrip().startswith("|"):
            if not run:
                found.append([])
            found[-1].append([cell.strip() for cell in line.strip().strip("|").split("|")])
        run = line.lstrip().startswith("|")
    return found


def table_in(
    lines: list[str] | None, name: str, columns: list[str]
) -> tuple[list[list[str]], list[str]]:
    """The body rows of the first table in `lines`, and what is wrong with its shape."""
    if lines is None:
        return [], [f"missing section: {name}"]
    found = tables(lines)
    if not found:
        return [], [f"{name}: no table"]
    if [cell.lower() for cell in found[0][0]] != columns:
        return [], [f"{name}: the table must have exactly the columns {' | '.join(columns)}"]
    bad = [row[0] for row in found[0][2:] if len(row) != len(columns)]
    if bad:
        return [], [f"{name}: rows without {len(columns)} cells: {', '.join(bad)}"]
    return found[0][2:], []


def plain(cell: str) -> str:
    """A cell without its backticks, bold marks, outer spaces and closing full stop."""
    return cell.replace("`", "").replace("**", "").strip().rstrip(".").strip()


def parts(cell: str) -> list[str]:
    """The items of a cell that lists several, split at commas, semicolons and line breaks."""
    return [p for p in (plain(x) for x in re.split(r"[,;]|<br\s*/?>", cell)) if p]


# --- the checks: an entry --------------------------------------------------------------------------


def label_problems(text: str) -> list[str]:
    """What is wrong with an entry's bold labels: one missing, repeated or out of order."""
    found = [m.group(1) for m in LABEL.finditer(text)]
    if found == LABELS:
        return []
    problems = [f"missing label: {label}" for label in LABELS if label not in found]
    problems += [f"repeated label: {label}" for label, n in Counter(found).items() if n > 1]
    if not problems:
        problems.append(
            f"labels out of order: {', '.join(found)}; they must stand {', '.join(LABELS)}"
        )
    return problems


def entry_results(text: str) -> list[str] | None:
    """The lines of an entry from its Results label to the end, or None."""
    marks = list(LABEL.finditer(text))
    last = [m for m in marks if m.group(1) == "Results"]
    return text[last[0].end() :].splitlines() if last else None


def cited_test_problems(cell: str, root: Path) -> list[str]:
    """What is wrong with a test cell: a reference that is not `<file>::<function>`, or a file or function that is absent."""
    problems: list[str] = []
    refs = parts(cell)
    if not refs:
        return ["test: no test named"]
    for ref in refs:
        m = TEST_REF.match(ref)
        if not m:
            problems.append(
                f"test {ref}: not of the form tests/contract_examples/test_<game>.py::test_<name>"
            )
            continue
        path = root / m.group(1)
        if not path.is_file():
            problems.append(f"test {ref}: no such file {m.group(1)}")
            continue
        names = {
            node.name
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
        }
        if m.group(2) not in names:
            problems.append(f"test {ref}: no function {m.group(2)} in {m.group(1)}")
    return problems


def path_problems(cell: str, root: Path) -> list[str]:
    """What is wrong with a contract path cell: a path not under spec/, or one that does not exist."""
    problems: list[str] = []
    paths = parts(cell)
    if not paths:
        return ["contract path: none named"]
    for item in paths:
        path = LINE_SUFFIX.sub("", item)
        if not path.startswith("spec/"):
            problems.append(f"contract path {item}: not under spec/")
        elif not (root / path).exists():
            problems.append(f"contract path {item}: no such path")
    return problems


def row_problems(game: str, row: dict[str, str], root: Path) -> list[str]:
    """What is wrong with one result row of `game`, given as column -> cell."""
    problems: list[str] = []
    ident = plain(row["id"])
    if ident not in IDS:
        problems.append(f"{ident}: not one of the eleven ids")
    elif game not in GAMES:
        problems.append(f"{ident}: no such game {game}")
    elif ident not in GAMES[game][0]:
        problems.append(f"{ident}: not a row of {game}")
    kind = plain(row["kind"]).lower()
    if kind not in KINDS:
        problems.append(f"{ident}: kind {kind!r} is not one of {', '.join(KINDS)}")
    home = plain(row["proposed home"]).lower()
    if home not in HOMES:
        problems.append(f"{ident}: proposed home {home!r} is not one of {', '.join(HOMES)}")
    elif kind == "held" and home != "none":
        problems.append(f"{ident}: a held row's proposed home must be none, not {home}")
    if not plain(row["read against"]):
        problems.append(f"{ident}: nothing in read against")
    problems += [f"{ident}: {p}" for p in cited_test_problems(row["test"], root)]
    problems += [f"{ident}: {p}" for p in path_problems(row["contract path"], root)]
    return problems


def result_rows(rows: list[list[str]], columns: list[str]) -> list[dict[str, str]]:
    """Body rows as dicts of column -> cell."""
    return [dict(zip(columns, row, strict=True)) for row in rows]


def entry_problems(game: str, text: str, root: Path) -> list[str]:
    """What is wrong with the entry of `game`: its labels, and the rows of its Results table."""
    problems = label_problems(text)
    lines = entry_results(text)
    if lines is None:
        return problems
    body, shape = table_in(lines, "Results", RESULT_COLUMNS)
    if shape:
        return problems + shape
    if not body:
        problems.append("Results: the table has no rows")
    seen = Counter(plain(row[0]) for row in body)
    problems += [f"{ident}: repeated in the entry" for ident, n in seen.items() if n > 1]
    for row in result_rows(body, RESULT_COLUMNS):
        problems += row_problems(game, row, root)
    return problems


def entry_rows_complete(game: str, text: str) -> list[str]:
    """What is wrong with an entry's coverage: its result ids must equal its game's rows from the data."""
    lines = entry_results(text)
    body, problems = table_in(lines, "Results", RESULT_COLUMNS)
    if problems:
        return problems
    got = {plain(row[0]) for row in body}
    want = set(GAMES[game][0])
    problems += [f"{i}: a row of {game} with no result" for i in sorted(want - got)]
    problems += [f"{i}: a result that is not a row of {game}" for i in sorted(got - want)]
    return problems


def nearest_problems(text: str, root: Path) -> list[str]:
    """What is wrong with the diversity table's nearest examples: a name with no file under spec/logical/examples/."""
    body, problems = table_in(section(text, "Diversity"), "Diversity", DIVERSITY_COLUMNS)
    for row in body:
        name = plain(row[8])
        if not (root / "spec" / "logical" / "examples" / name).is_file():
            problems.append(
                f"{row[0]}: nearest example {name!r} is not under spec/logical/examples/"
            )
    return problems


# --- the checks: the index ---------------------------------------------------------------------------


def section_problems(text: str) -> list[str]:
    """What is wrong with the index's sections and its statement on sources."""
    problems: list[str] = []
    found = headings(text)
    if found != SECTIONS:
        problems.append(f"sections must be {', '.join(SECTIONS)} in order, not {', '.join(found)}")
    lines = section(text, "Sources")
    if lines is not None and [x.strip() for x in lines if x.strip()] != [SOURCES_STATEMENT]:
        problems.append(f"Sources must say exactly: {SOURCES_STATEMENT}")
    return problems


def diversity_problems(text: str) -> list[str]:
    """What is wrong with the diversity table: a game missing or repeated, a profile cell outside filled or empty,
    a blank world model or rules, or two games equal in both world model and rules, compared as written."""
    body, problems = table_in(section(text, "Diversity"), "Diversity", DIVERSITY_COLUMNS)
    if problems:
        return problems
    names = Counter(plain(row[0]).lower() for row in body)
    problems += [f"game missing from the diversity table: {g}" for g in GAMES if g not in names]
    problems += [
        f"game repeated or not one of the five: {g}"
        for g, n in names.items()
        if n > 1 or g not in GAMES
    ]
    for row in body:
        for slot, cell in zip(SLOTS, row[3:8], strict=True):
            if plain(cell).lower() not in PROFILE:
                problems.append(f"{row[0]}: {slot} must be filled or empty, not {cell!r}")
        if not row[1].strip() or not row[2].strip():
            problems.append(f"{row[0]}: world model and rules must each be stated")
    pairs = Counter((row[1], row[2]) for row in body)
    for row in body:
        if pairs[(row[1], row[2])] > 1:
            problems.append(f"{row[0]}: shares both world model and rules with another game")
    return problems


def results_problems(text: str, root: Path) -> list[str]:
    """What is wrong with the index's results table: an id missing or repeated, or a row at fault."""
    body, problems = table_in(section(text, "Results"), "Results", INDEX_RESULT_COLUMNS)
    if problems:
        return problems
    seen = Counter(plain(row[0]) for row in body)
    problems += [f"{i}: missing from the results table" for i in IDS if i not in seen]
    problems += [f"{i}: repeated in the results table" for i, n in seen.items() if n > 1]
    for row in result_rows(body, INDEX_RESULT_COLUMNS):
        game = plain(row["game"]).lower()
        problems += row_problems(game, row, root)
    return problems


def discoveries_problems(text: str) -> list[str]:
    """What is wrong with the discoveries section: no columns, or neither rows nor the line 'None found.'"""
    lines = section(text, "Discoveries")
    if lines is None:
        return ["missing section: Discoveries"]
    stated = any(line.strip() == NONE_FOUND for line in lines)
    if not tables(lines):
        return [] if stated else [f"Discoveries: no table and no line {NONE_FOUND!r}"]
    body, problems = table_in(lines, "Discoveries", DISCOVERY_COLUMNS)
    if problems:
        return problems
    if not body and not stated:
        return [f"Discoveries: the table has no rows and the line {NONE_FOUND!r} is absent"]
    for row in body:
        if plain(row[0]).lower() not in DISCOVERY_KINDS:
            problems.append(f"{row[1]}: kind {row[0]!r} is not fault or question")
        problems += [
            f"{row[1]}: nothing in {c}"
            for c, cell in zip(DISCOVERY_COLUMNS, row, strict=True)
            if not plain(cell)
        ]
    return problems


def unfilled(text: str, title: str) -> bool:
    """True while a section still holds only the placeholder line, which the last unit replaces."""
    lines = section(text, title) or []
    return [x.strip() for x in lines if x.strip()] == [PLACEHOLDER]


# --- planted cases: an entry -------------------------------------------------------------------------

SPEC_PATH = "spec/logical/binding.py"
TEST_FILE = "tests/contract_examples/test_contract_fishery.py"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A small repository: one spec file and one game test file with two test functions."""
    (tmp_path / "spec" / "logical").mkdir(parents=True)
    (tmp_path / SPEC_PATH).write_text("X = 1\n", encoding="utf-8")
    (tmp_path / "tests" / "contract_examples").mkdir(parents=True)
    (tmp_path / TEST_FILE).write_text(
        "def helper():\n    pass\n\n\ndef test_f3_two_sensors():\n    pass\n\n\n"
        "class TestX:\n    def test_f6_range(self):\n        pass\n",
        encoding="utf-8",
    )
    return tmp_path


def good_row(**over: str) -> dict[str, str]:
    row = {
        "id": "F3",
        "kind": "held",
        "test": f"`{TEST_FILE}::test_f3_two_sensors`",
        "contract path": f"`{SPEC_PATH}:12`",
        "read against": "glossary, sensor",
        "proposed home": "none",
    }
    return {**row, **over}


def entry(labels: list[str] | None = None, rows: list[dict[str, str]] | None = None) -> str:
    """An entry text with the given labels (default all four in order) and result rows."""
    rows = [good_row()] if rows is None else rows
    table = ["| " + " | ".join(RESULT_COLUMNS) + " |", "|" + "---|" * len(RESULT_COLUMNS)]
    table += ["| " + " | ".join(r[c] for c in RESULT_COLUMNS) + " |" for r in rows]
    out = ["# fishery", ""]
    for label in LABELS if labels is None else labels:
        out += [f"**{label}.** text", ""]
        if label == "Results":
            out += [*table, ""]
    return "\n".join(out)


def has(problems: list[str], *words: str) -> bool:
    return any(all(w in p for w in words) for p in problems)


def test_a_good_entry_has_no_problem(repo):
    assert entry_problems("fishery", entry(), repo) == []


@pytest.mark.parametrize("missing", LABELS)
def test_an_entry_missing_a_label_fails_naming_it(missing):
    labels = [x for x in LABELS if x != missing]
    assert has(label_problems(entry(labels)), "missing label", missing)


def test_an_entry_with_its_labels_out_of_order_fails():
    assert has(label_problems(entry(["Game", "Played", "Rows", "Results"])), "out of order")


def test_an_entry_repeating_a_label_fails():
    assert has(
        label_problems(entry(["Game", "Rows", "Rows", "Played", "Results"])),
        "repeated label",
        "Rows",
    )


def test_the_labels_may_end_in_a_stop_or_a_colon_inside_the_bold():
    text = "**Game:** a\n**Rows.** b\n**Played** c\n**Results.** d\n"
    assert label_problems(text) == []


@pytest.mark.parametrize("kind", ["fixed", "ok", ""])
def test_a_kind_outside_the_four_fails(kind, repo):
    assert has(entry_problems("fishery", entry(rows=[good_row(kind=kind)]), repo), "kind")


@pytest.mark.parametrize("kind", KINDS)
def test_each_of_the_four_kinds_passes(kind, repo):
    home = "none" if kind == "held" else "phase 3"
    row = good_row(kind=f"`{kind}`", **{"proposed home": home})
    assert entry_problems("fishery", entry(rows=[row]), repo) == []


@pytest.mark.parametrize("ident", ["F5", "Q3", "Q4", "Q5", "X1", ""])
def test_an_id_outside_the_eleven_fails(ident, repo):
    assert has(
        entry_problems("fishery", entry(rows=[good_row(id=ident)]), repo), "not one of the eleven"
    )


def test_an_id_that_is_not_the_games_fails(repo):
    problems = entry_problems("fishery", entry(rows=[good_row(id="Q9")]), repo)
    assert has(problems, "Q9", "not a row of fishery")


def test_an_id_repeated_in_an_entry_fails(repo):
    rows = [good_row(), good_row(id="F6", test=f"{TEST_FILE}::test_f6_range"), good_row()]
    assert has(entry_problems("fishery", entry(rows=rows), repo), "F3", "repeated")


def test_a_test_in_a_file_that_does_not_exist_fails(repo):
    cell = "tests/contract_examples/test_contract_dock_gate.py::test_f4_x"
    assert has(cited_test_problems(cell, repo), "no such file")


def test_a_test_function_that_does_not_exist_fails(repo):
    assert has(
        cited_test_problems(f"{TEST_FILE}::test_f3_missing", repo), "no function test_f3_missing"
    )


def test_a_name_that_is_not_a_test_function_fails(repo):
    assert has(cited_test_problems(f"{TEST_FILE}::helper", repo), "not of the form")


def test_a_test_cell_with_no_file_part_fails(repo):
    assert has(cited_test_problems("test_f3_two_sensors", repo), "not of the form")


def test_a_test_cell_naming_a_method_or_several_tests_passes_when_each_exists(repo):
    cell = f"`{TEST_FILE}::test_f3_two_sensors`, `{TEST_FILE}::test_f6_range`"
    assert cited_test_problems(cell, repo) == []


def test_one_missing_test_among_several_fails(repo):
    cell = f"{TEST_FILE}::test_f3_two_sensors; {TEST_FILE}::test_nope"
    assert len(cited_test_problems(cell, repo)) == 1


def test_an_empty_test_cell_fails(repo):
    assert has(cited_test_problems(" ", repo), "no test named")


@pytest.mark.parametrize("cell", ["spec/logical/nowhere.py", "spec/nothing", f"{SPEC_PATH}x"])
def test_a_contract_path_that_does_not_exist_fails(cell, repo):
    assert has(path_problems(cell, repo), "no such path")


@pytest.mark.parametrize(
    "cell", ["tests/support/world.py", "README.md", "../spec/logical/binding.py"]
)
def test_a_contract_path_outside_spec_fails(cell, repo):
    assert has(path_problems(cell, repo), "not under spec/")


@pytest.mark.parametrize(
    "cell", [SPEC_PATH, f"`{SPEC_PATH}:30`", f"{SPEC_PATH}:30-41", f"spec/logical, {SPEC_PATH}"]
)
def test_a_contract_path_that_exists_passes_with_or_without_lines_and_a_directory_too(cell, repo):
    assert path_problems(cell, repo) == []


@pytest.mark.parametrize("home", ["phase 2", "phase 4", "wp23", "later", ""])
def test_a_proposed_home_outside_phase_3_phase_5_and_none_fails(home, repo):
    row = good_row(kind="wrong", **{"proposed home": home})
    assert has(entry_problems("fishery", entry(rows=[row]), repo), "proposed home")


@pytest.mark.parametrize("home", ["phase 3", "Phase 5", "`phase 3`."])
def test_a_wrong_row_may_go_to_phase_3_or_phase_5(home, repo):
    row = good_row(kind="wrong", **{"proposed home": home})
    assert entry_problems("fishery", entry(rows=[row]), repo) == []


@pytest.mark.parametrize("home", ["phase 3", "phase 5"])
def test_a_held_row_whose_home_is_not_none_fails(home, repo):
    row = good_row(kind="held", **{"proposed home": home})
    assert has(entry_problems("fishery", entry(rows=[row]), repo), "held", "none")


def test_a_result_table_with_other_columns_fails(repo):
    text = entry().replace("read against", "reading")
    assert has(entry_problems("fishery", text, repo), "must have exactly the columns")


def test_a_result_table_with_no_rows_fails(repo):
    assert has(entry_problems("fishery", entry(rows=[]), repo), "no rows")


def test_a_result_row_with_nothing_read_against_fails(repo):
    problems = entry_problems("fishery", entry(rows=[good_row(**{"read against": " "})]), repo)
    assert has(problems, "read against")


# --- planted cases: the index ----------------------------------------------------------------------

PROFILE_ROWS = {
    "fishery": ["empty", "filled", "empty", "empty", "empty"],
    "review desk": ["filled", "filled", "filled", "empty", "empty"],
    "dock gate": ["empty"] * 5,
    "route choice": ["empty", "filled", "empty", "empty", "empty"],
    "tender": ["filled", "empty", "filled", "empty", "empty"],
}


def diversity(drop: str | None = None, edit: dict[str, list[str]] | None = None) -> str:
    """An index text holding a diversity table of the five games; `edit` replaces a game's cells after its name."""
    rows = []
    for game, profile in PROFILE_ROWS.items():
        if game == drop:
            continue
        cells = (edit or {}).get(
            game, [f"world of {game}", f"rules of {game}", *profile, "nearest.py"]
        )
        rows.append("| " + " | ".join([game, *cells]) + " |")
    head = ["| " + " | ".join(DIVERSITY_COLUMNS) + " |", "|" + "---|" * len(DIVERSITY_COLUMNS)]
    return "\n".join(["## Diversity", "", *head, *rows, "", "## Results", ""])


def test_a_good_diversity_table_has_no_problem():
    assert diversity_problems(diversity()) == []


@pytest.mark.parametrize("game", list(GAMES))
def test_a_diversity_table_missing_a_game_fails_naming_it(game):
    assert has(diversity_problems(diversity(drop=game)), "missing", game)


def test_a_diversity_table_repeating_a_game_fails():
    text = diversity().replace("| dock gate |", "| fishery |", 1)
    assert has(diversity_problems(text), "repeated", "fishery")


@pytest.mark.parametrize("cell", ["yes", "", "Filled in part", "n/a"])
def test_a_profile_cell_outside_filled_and_empty_fails(cell):
    cells = ["world a", "rules a", cell, "empty", "empty", "empty", "empty", "x.py"]
    assert has(diversity_problems(diversity(edit={"fishery": cells})), "roles", "filled or empty")


def test_two_games_equal_in_world_model_and_rules_fail_even_if_their_profiles_differ():
    same = ["one world", "one rule", "filled", "empty", "empty", "empty", "empty", "x.py"]
    other = ["one world", "one rule", "empty", "filled", "empty", "empty", "empty", "y.py"]
    problems = diversity_problems(diversity(edit={"fishery": same, "dock gate": other}))
    assert has(problems, "fishery", "shares both") and has(problems, "dock gate", "shares both")


def test_two_games_equal_in_world_model_alone_pass():
    same = ["one world", "rule a", "empty", "empty", "empty", "empty", "empty", "x.py"]
    other = ["one world", "rule b", "empty", "empty", "empty", "empty", "empty", "y.py"]
    assert diversity_problems(diversity(edit={"fishery": same, "dock gate": other})) == []


def test_a_blank_world_model_or_rules_cell_fails():
    cells = [" ", "rules a", "empty", "empty", "empty", "empty", "empty", "x.py"]
    assert has(diversity_problems(diversity(edit={"fishery": cells})), "must each be stated")


def test_a_diversity_table_with_other_columns_fails():
    assert has(diversity_problems(diversity().replace("couplings", "links")), "exactly the columns")


def test_an_index_with_no_diversity_section_fails():
    assert has(diversity_problems("## Results\n"), "missing section")


def results_text(rows: list[dict[str, str]]) -> str:
    table = [
        "| " + " | ".join(INDEX_RESULT_COLUMNS) + " |",
        "|" + "---|" * len(INDEX_RESULT_COLUMNS),
    ]
    table += ["| " + " | ".join(r[c] for c in INDEX_RESULT_COLUMNS) + " |" for r in rows]
    return "\n".join(["## Results", "", *table, "", "## Discoveries", ""])


def all_rows(repo: Path) -> list[dict[str, str]]:
    """One good row for each of the eleven ids, each in a stub test file of its game."""
    rows = []
    for game, (ids, _, _, tests) in GAMES.items():
        rel = f"tests/contract_examples/{tests}"
        names = [f"test_{i.lower()}_play" for i in ids]
        (repo / rel).write_text(
            "\n".join(f"def {n}():\n    pass\n" for n in names), encoding="utf-8"
        )
        rows += [
            {**good_row(id=i, test=f"{rel}::{n}"), "game": game}
            for i, n in zip(ids, names, strict=True)
        ]
    return rows


def test_a_results_table_of_the_eleven_ids_once_each_has_no_problem(repo):
    assert results_problems(results_text(all_rows(repo)), repo) == []


def test_a_results_table_missing_an_id_fails_naming_it(repo):
    rows = [r for r in all_rows(repo) if r["id"] != "Q8"]
    assert has(results_problems(results_text(rows), repo), "Q8", "missing")


def test_a_results_table_repeating_an_id_fails(repo):
    rows = all_rows(repo)
    assert has(results_problems(results_text([*rows, rows[0]]), repo), rows[0]["id"], "repeated")


def test_a_results_row_at_fault_fails_in_the_index_as_in_an_entry(repo):
    rows = all_rows(repo)
    rows[0] = {**rows[0], "kind": "fixed"}
    assert has(results_problems(results_text(rows), repo), "kind")


def test_a_results_row_naming_the_wrong_game_fails(repo):
    rows = all_rows(repo)
    rows[0] = {**rows[0], "game": "dock gate"}
    assert has(results_problems(results_text(rows), repo), "not a row of dock gate")


def discoveries(*lines: str) -> str:
    return "\n".join(["## Discoveries", "", *lines, "", "## Sources", ""])


DISCOVERY_HEAD = [
    "| " + " | ".join(DISCOVERY_COLUMNS) + " |",
    "|" + "---|" * len(DISCOVERY_COLUMNS),
]
DISCOVERY_ROW = "| fault | a name | 30 Dec 2026 | an item | an evidence | phase 3 |"


def test_the_line_none_found_passes_alone():
    assert discoveries_problems(discoveries("None found.")) == []


def test_a_discoveries_table_with_rows_passes():
    assert discoveries_problems(discoveries(*DISCOVERY_HEAD, DISCOVERY_ROW)) == []


def test_a_discoveries_section_with_neither_rows_nor_none_found_fails():
    assert has(discoveries_problems(discoveries("Nothing yet.")), "no table")


def test_a_discoveries_table_with_columns_but_no_rows_fails_without_the_line():
    assert has(discoveries_problems(discoveries(*DISCOVERY_HEAD)), "no rows")


@pytest.mark.parametrize("drop", DISCOVERY_COLUMNS)
def test_a_discoveries_table_without_a_column_fails(drop):
    head = [
        "| " + " | ".join(c for c in DISCOVERY_COLUMNS if c != drop) + " |",
        "|---|---|---|---|---|",
    ]
    assert has(
        discoveries_problems(discoveries(*head, "| a | b | c | d | e |")), "exactly the columns"
    )


def test_a_discovery_of_a_kind_other_than_fault_or_question_fails():
    row = DISCOVERY_ROW.replace("fault", "wish")
    assert has(discoveries_problems(discoveries(*DISCOVERY_HEAD, row)), "fault or question")


def test_a_discovery_with_an_empty_cell_fails():
    row = DISCOVERY_ROW.replace("an evidence", " ")
    assert has(discoveries_problems(discoveries(*DISCOVERY_HEAD, row)), "evidence")


def test_a_missing_discoveries_section_fails():
    assert has(discoveries_problems("## Results\n"), "missing section")


def test_the_placeholder_is_unfilled_and_nothing_else_is():
    assert unfilled(discoveries(PLACEHOLDER), "Discoveries")
    assert not unfilled(discoveries("None found."), "Discoveries")
    assert not unfilled(discoveries(*DISCOVERY_HEAD), "Discoveries")
    assert has(discoveries_problems(discoveries(PLACEHOLDER)), "no table")


GOOD_SECTIONS = (
    "\n".join(f"## {t}\n\ntext\n" for t in SECTIONS[:-1]) + f"\n## Sources\n\n{SOURCES_STATEMENT}\n"
)


def test_an_index_with_its_sections_in_order_and_its_statement_has_no_problem():
    assert section_problems(GOOD_SECTIONS) == []


def test_an_index_with_a_section_out_of_order_fails():
    text = GOOD_SECTIONS.replace("## Results", "## Zed").replace("## Discoveries", "## Results")
    text = text.replace("## Zed", "## Discoveries")
    assert has(section_problems(text), "sections must be")


def test_an_index_without_the_statement_on_sources_fails():
    assert has(
        section_problems(GOOD_SECTIONS.replace(SOURCES_STATEMENT, "Nothing read.")),
        "Sources must say",
    )


# --- planted cases: a row short of a cell, coverage, nearest examples ----------------------------------


def test_a_result_row_with_a_missing_cell_fails(repo):
    text = entry().replace(" | glossary, sensor | none |", " | none |")
    assert has(entry_problems("fishery", text, repo), "rows without 6 cells")


def test_a_diversity_row_with_a_missing_cell_fails():
    text = diversity().replace("| nearest.py |", "|", 1)
    assert has(diversity_problems(text), "rows without 9 cells")


def test_an_entry_covering_exactly_its_games_rows_is_complete(repo):
    rows = [good_row(id=i) for i in GAMES["fishery"][0]]
    assert entry_rows_complete("fishery", entry(rows=rows)) == []


def test_an_entry_missing_a_row_of_its_game_is_incomplete():
    rows = [good_row(id="F3"), good_row(id="F6")]
    assert has(entry_rows_complete("fishery", entry(rows=rows)), "Q1", "no result")


def test_an_entry_with_a_row_of_another_game_is_incomplete():
    rows = [good_row(id=i) for i in [*GAMES["fishery"][0], "Q9"]]
    assert has(entry_rows_complete("fishery", entry(rows=rows)), "Q9", "not a row of fishery")


def test_an_entry_with_no_results_table_is_incomplete():
    assert has(entry_rows_complete("fishery", "**Game.** x\n"), "missing section")


def examples_repo(tmp_path: Path, names: list[str]) -> Path:
    where = tmp_path / "spec" / "logical" / "examples"
    where.mkdir(parents=True)
    for name in names:
        (where / name).write_text("", encoding="utf-8")
    return tmp_path


def test_nearest_examples_that_exist_pass(tmp_path):
    assert nearest_problems(diversity(), examples_repo(tmp_path, ["nearest.py"])) == []


def test_a_nearest_example_that_does_not_exist_fails_naming_the_game(tmp_path):
    problems = nearest_problems(diversity(), examples_repo(tmp_path, ["other.py"]))
    assert has(problems, "fishery", "nearest.py", "not under spec/logical/examples/")


# --- the record, now -------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def index_text() -> str:
    return INDEX.read_text(encoding="utf-8")


def test_the_index_has_its_sections_in_order_and_states_its_sources(index_text):
    assert section_problems(index_text) == []


def test_the_diversity_table_has_the_five_games_in_form_and_no_two_share_world_model_and_rules(
    index_text,
):
    assert diversity_problems(index_text) == []
    body, _ = table_in(section(index_text, "Diversity"), "Diversity", DIVERSITY_COLUMNS)
    assert len(body) == 5


def test_the_diversity_profiles_match_the_scope_s_assignment(index_text):
    body, _ = table_in(section(index_text, "Diversity"), "Diversity", DIVERSITY_COLUMNS)
    got = {plain(row[0]).lower(): [plain(c).lower() for c in row[3:8]] for row in body}
    assert got == PROFILE_ROWS


@pytest.mark.parametrize("game", list(GAMES))
def test_an_entry_that_exists_is_in_form(game):
    """Runs over every entry file that exists; today none does, so each case passes with nothing to read."""
    path = EXAMPLES / GAMES[game][1]
    if path.exists():
        assert entry_problems(game, path.read_text(encoding="utf-8"), ROOT) == []


def test_the_results_table_is_in_form_once_it_holds_rows(index_text):
    """Until the last unit fills the table the section holds the placeholder and there is nothing to read."""
    if not unfilled(index_text, "Results"):
        assert results_problems(index_text, ROOT) == []


def test_the_discoveries_section_is_in_form_once_it_holds_rows_or_none_found(index_text):
    """Until the last unit fills the section it holds the placeholder and there is nothing to read."""
    if not unfilled(index_text, "Discoveries"):
        assert discoveries_problems(index_text) == []


def test_each_nearest_example_named_in_the_diversity_table_exists(index_text):
    assert nearest_problems(index_text, ROOT) == []
