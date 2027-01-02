"""The rename list (work-packages/WP20-rename-list.md) is true: its table, its calls, its files, its census.

The list turns the glossary's sections 8 and 9 into one rename table with a replacement name for each
row (or a call put to the ACE where the glossary leaves it open), sorts every tracked file by rule, counts
each term over the tree at Q2, and records each test id that is re-id'd. These tests parse it and check it
against git, against the glossary and against the collected tests: the header names Q2 and Q2 is an
ancestor of HEAD; every row of the table is well formed and every word of the glossary has its row; every
option count of a call and every cell of the census is recomputed from the tree at Q2; each tracked file
matches exactly one rule of the files table and the design set is the previous carve list's; each test id
row parses, its old id is in the baseline and its new id is collected now; and the ids collected now are
the baseline mapped through the rows, exactly.

The ids of this file are outside the comparison: a row naming one of them is untrue.

The checks are in `rename_list_checks.py`, functions of a list text and a repository, so that the last block
of tests runs them on a small repository and small data and shows that each fails on the fault it is for.
The real tests run them on this checkout and need its full history (CI fetches it); they skip when Q2 is
absent from a shallow clone.
"""

from __future__ import annotations

import ast
import functools
import io
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest
import rename_list_checks as rl

ROOT = Path(__file__).resolve().parents[2]
LIST = ROOT / "work-packages" / "WP20-rename-list.md"
BASELINE = ROOT / "work-packages" / "WP20-baseline-ids.txt"
CARVE = ROOT / "work-packages" / "WP19-carve-list.md"
DECISIONS_FILE = ROOT / "work-packages" / "WP20-decisions.md"
GLOSSARY = ROOT / "docs" / "vocabulary" / "glossary.md"
OWN = "tests/scripts/test_rename_list.py::"  # this file's ids, outside the comparison
FINAL = ROOT / "work-packages" / "WP20-final-ids.txt"
FROZEN = "ea7592eb2da7bbae320d6b442b50e64da76ca0ef"  # the merge of the closing unit: the head the reviews read


@functools.cache
def collect(root: Path) -> tuple[str, ...]:
    """The ids of the whole tests tree of the folder `root`, in collection order, less this file's own."""
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "tests"],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, done.stdout[-2000:] + done.stderr[-2000:]
    return tuple(i for i in done.stdout.splitlines() if "::" in i and not i.startswith(OWN))


def collected_now() -> tuple[str, ...]:
    return collect(ROOT)


def final_ids() -> list[str]:
    """The ids that the frozen commit collects (less this file's own): data, so no collection is needed."""
    assert FINAL.is_file(), f"the final ids are missing: {FINAL.relative_to(ROOT)}"
    return FINAL.read_text(encoding="utf-8").splitlines()


def needs_frozen() -> str:
    """The frozen commit, which the checks that read the tree read through git; only a clone without it skips."""
    if not rl.has_commit(ROOT, FROZEN):
        pytest.skip(f"this clone lacks the frozen commit {FROZEN}")
    return FROZEN


TOOLCHAIN = ("uv.lock", "pyproject.toml", ".python-version")


def needs_same_toolchain(repo: Path = ROOT, x: str = FROZEN) -> None:
    """Collecting the frozen commit's tests imports them with this checkout's interpreter and packages, so that
    comparison runs only while the toolchain files are those of the commit (a file that exists in neither is the same)."""
    if rl.git(repo, "diff", "--quiet", x, "HEAD", "--", *TOOLCHAIN).returncode != 0:
        pytest.skip(
            f"the toolchain has changed since the frozen commit {x}: the saved ids are the frozen fact, "
            "compared at the unit's own gate"
        )


def baseline_ids() -> list[str]:
    assert BASELINE.is_file(), f"the baseline is missing: {BASELINE.relative_to(ROOT)}"
    return BASELINE.read_text(encoding="utf-8").splitlines()


def load() -> rl.Doc:
    assert LIST.is_file(), f"the rename list is missing: {LIST.relative_to(ROOT)}"
    return rl.parse(LIST.read_text(encoding="utf-8"))


def q_here() -> str:
    q = rl.q_commit(load())
    assert rl.HEX40.fullmatch(q), "the list must give Q2, the reference commit, as a full hash"
    return q


def needs_history() -> str:
    q = q_here()
    if not rl.has_commit(ROOT, q):
        pytest.skip(f"commit {q} is not in this clone (a shallow clone)")
    return q


# --- the real list, on this checkout ------------------------------------------------------------


def test_the_header_names_q2_and_says_how_to_read_old_code():
    needs_history()
    assert rl.header_problems(load(), ROOT) == []


def test_the_sections_and_their_table_headers_are_there():
    assert rl.section_problems(load()) == []


def test_the_rename_table_is_well_formed_and_holds_every_word_of_the_glossary():
    assert rl.table_problems(load()) == []


# What the table has that the glossary's two tables do not, and the reverse, each with its reason.
TABLE_ONLY = {
    "Plant": "the capitalised code form of `plant`, the class of the emulated world",
    "outcome": "the lower-case word whose kept sense (the world's) section 9's `Outcome` row names",
    "query": "the singular of section 9's `queries`, a name in code",
    "panel": "a picture word of the scope's kinds table; the glossary gives it no replacement",
    "instrument": "a picture word of the scope's kinds table; the glossary gives it no replacement",
    "interlock": "a picture word of the scope's kinds table; the glossary gives it no replacement",
    "verbose": "the retired switch: the ACE's call and acceptance recorded in the decisions files",
    "Port": "a block's `Port`: the scope's call 1, beside section 8's 'socket, port'",
}
GLOSSARY_ONLY = {
    "loss vector": "a compound of `loss`, covered by its row",
    "skill file": "a compound of `skill`, which has no code form",
    "Measurement": "a code name the 29 Dec rulings rename (to `Assessment`): a row of section 9, no row in the list",
    "fitting": "a code name the 29 Dec rulings rename (to plugin or adapter): a row of section 9, no row in the list",
    "envelope": "the ledger wrapper's retired word, a row of section 9 (his ruling of 31 Dec 2026, 15:47, 8.5: bundle); the 29 Dec rename list predates it, no row in the list",
}


def test_the_words_of_the_table_are_those_of_the_glossarys_sections_8_and_9_less_the_extras():
    glossary = set(rl.glossary_words(GLOSSARY.read_text(encoding="utf-8")))
    table = set(rl.EXPECTED_KIND)
    assert glossary - table == set(GLOSSARY_ONLY)
    assert table - glossary == set(TABLE_ONLY)
    assert all(TABLE_ONLY.values()) and all(GLOSSARY_ONLY.values())


def test_every_call_has_counted_options_that_recompute():
    q = needs_history()
    decisions = DECISIONS_FILE.read_text(encoding="utf-8")
    assert rl.calls_problems(load(), ROOT, q, decisions) == []


def test_every_tracked_file_at_q2_matches_exactly_one_rule():
    q = needs_history()
    assert rl.file_problems(load(), ROOT, q, CARVE.read_text(encoding="utf-8")) == []


def test_the_census_recomputes_from_the_tree_at_q2():
    q = needs_history()
    assert rl.census_problems(load(), ROOT, q, baseline_ids()) == []


def test_the_census_holds_what_the_table_names():
    assert rl.cross_problems(load()) == []


def test_the_baseline_has_no_duplicate_and_every_line_is_an_id():
    assert rl.baseline_problems(baseline_ids()) == []


def test_the_baseline_equals_a_fresh_collection_when_this_checkout_is_q2():
    q = needs_history()
    head = rl.git(ROOT, "rev-parse", "HEAD").stdout.strip()
    if head != q:
        pytest.skip("this checkout is not Q2: a fresh collection at Q2 is not available")
    assert list(collected_now()) == baseline_ids()


def test_every_test_id_row_is_true():
    assert rl.id_problems(load(), baseline_ids(), final_ids(), OWN) == []


def test_the_ids_collected_equal_the_baseline_as_the_list_maps_it():
    assert rl.coverage_problems(load(), baseline_ids(), final_ids()) == []


def test_the_saved_final_ids_are_well_formed():
    assert rl.baseline_problems(final_ids()) == []


def test_the_saved_final_ids_are_the_collection_of_the_frozen_commit(tmp_path):
    """The commit is extracted by git alone, so the later state of this checkout cannot move the comparison; it
    is collected with this checkout's interpreter and packages, so it runs only while those are the commit's."""
    x = needs_frozen()
    needs_same_toolchain()
    archive = subprocess.run(
        ["git", "-C", str(ROOT), "archive", x], check=True, capture_output=True
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(tmp_path, filter="data")
    assert rl.final_ids_problems(final_ids(), collect(tmp_path)) == []


def needs_units_history() -> None:
    if rl.git(ROOT, "rev-parse", "--is-shallow-repository").stdout.strip() == "true":
        pytest.skip("the units replay needs full history; fetch-depth 0")


def test_every_chained_label_names_the_units_that_renamed_the_test():
    needs_units_history()
    assert rl.chain_problems(load(), ROOT, needs_frozen()) == []


def test_the_replay_follows_every_re_id_d_row_to_the_id_the_row_gives():
    """No row is lost on the way: a row that the alignment could not follow would pass the label check unread."""
    needs_units_history()
    doc = load()
    units, _ = rl.unit_rows(doc)
    replay = rl.Replay(ROOT, rl.q_commit(doc), units)
    rows = [r for r in rl.id_rows(doc)[0] if r.disposition == "re-id'd" and r.old]
    ends = {r.old: replay.chain(*rl.function_of(r.old)) for r in rows}
    assert [o for o, e in ends.items() if e is None or e[1] is None] == []
    unlike = [r.old for r in rows if ends[r.old][1] != rl.function_of(r.new)]
    assert unlike == []


def test_the_units_table_is_the_merge_order_of_the_units_and_every_label_is_in_it():
    needs_units_history()
    doc = load()
    assert rl.unit_problems(doc, ROOT, needs_frozen()) == []
    assert rl.label_problems(doc) == []


def test_a_merge_deleted_from_the_real_units_table_is_found_whatever_the_labels_say():
    needs_units_history()
    text = LIST.read_text(encoding="utf-8")
    merges = [
        line
        for line in text.splitlines()
        if re.fullmatch(r"\| \S+ \| `\w{40}` \| \S+ \| merge \|", line)
    ]
    named = {label for row in rl.id_rows(rl.parse(text))[0] for label in row.unit.split(", ")}
    named_merges = [row for row in merges if row.split("|")[1].strip() in named]
    for row in merges[:-1][::4] + named_merges[-1:]:
        doc = rl.parse(text.replace(row + "\n", "", 1))
        only(rl.unit_problems(doc, ROOT, needs_frozen()), "is not a row of the table")


def without_a_row(disposition: str) -> tuple[rl.Doc, str, str | None]:
    """The live list less its first row of the disposition (in memory only), with that row's new and old ids."""
    text = LIST.read_text(encoding="utf-8")
    row = next(r for r in rl.id_rows(rl.parse(text))[0] if r.disposition == disposition)
    line = next(ln for ln in text.splitlines() if f"`{row.new}`" in ln and ln.startswith("| "))
    return rl.parse(text.replace(line + "\n", "", 1)), row.new, row.old


def test_a_live_re_id_row_taken_away_is_found_on_the_real_collection():
    doc, new, old = without_a_row("re-id'd")
    problems = rl.coverage_problems(doc, baseline_ids(), final_ids())
    assert f"expected by the list, not collected: {old}" in problems
    assert f"collected, not named by the list: {new}" in problems


def test_a_live_added_row_taken_away_is_found_on_the_real_collection():
    doc, new, _ = without_a_row("added")
    problems = rl.coverage_problems(doc, baseline_ids(), final_ids())
    assert problems == [f"collected, not named by the list: {new}"]


def test_the_exemption_table_names_whole_files_that_are_new_since_q2():
    assert rl.exempt_problems(rl.EXEMPT, baseline_ids(), ROOT) == []
    assert {e.path for e in rl.EXEMPT} == {
        "tests/scripts/test_documentation_scope.py",
        "tests/scripts/test_vocabulary_identifiers.py",
    }


def test_the_kept_hits_equal_the_tree():
    assert rl.kept_hits(load(), ROOT, at=needs_frozen())[1] == []


def test_the_hand_over_has_a_row_for_each_thing_and_the_six_status_lines_read_draft_at_q2():
    q = needs_history()
    assert rl.handover_problems(load(), ROOT, q) == []


def test_every_hand_over_row_is_closed_by_a_named_test_or_record_that_exists_at_its_commit():
    needs_units_history()
    assert rl.closing_problems(load(), ROOT, at=needs_frozen()) == []


def test_every_total_of_the_list_is_what_its_tables_give():
    assert rl.totals_problems(load(), baseline_ids(), final_ids()) == []


# --- the checks, run on a small repository and small data ---------------------------------------


def commit(repo: Path, message: str) -> str:
    assert rl.git(repo, "add", "-A").returncode == 0
    done = rl.git(
        repo,
        *("-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"),
        *("commit", "-q", "-m", message),
    )
    assert done.returncode == 0, done.stderr
    return rl.git(repo, "rev-parse", "HEAD").stdout.strip()


def write(repo: Path, relative: str, text: str) -> None:
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


BASE = ["tests/test_a.py::test_step_runs"]
CARVE_TEXT = (
    "## Records: design or history\n\n| File | Class | Reason |\n|---|---|---|\n"
    "| `notes/design.md` | design | r |\n| `notes/history.md` | history | r |\n"
)


@pytest.fixture
def mini(tmp_path: Path, monkeypatch) -> dict[str, str]:
    """A repository at Q2 holding a specification, a test, a design file, a history file and a front door.
    The checks read the folders finished one at a time here, as the small lists of these tests mean."""
    monkeypatch.setattr(rl, "ALL_FOLDERS", False)
    repo = tmp_path / "repo"
    repo.mkdir()
    assert rl.git(repo, "init", "-q").returncode == 0
    write(repo, "spec/a.py", "def step(x):\n    return Plant()\n\n\nclass Plant:\n    pass\n")
    write(repo, "tests/test_a.py", "from a import step\n\n\ndef test_step_runs():\n    step(1)\n")
    write(repo, "notes/design.md", "the step of the plant\n")
    write(repo, "notes/history.md", "step\n")
    write(repo, "README.md", "x **Status** Draft\n")
    q = commit(repo, "q2")
    write(repo, "later.txt", "later\n")
    return {"repo": str(repo), "q": q, "later": commit(repo, "later")}


RECORDS = "Kept hits (records)"


def table(name: str, *rows: str) -> str:
    columns = rl.HEADERS.get(name) or rl.HEADERS[rl.KEPT]
    rule = "|" + "---|" * len(columns)
    body = "\n".join(rows)
    return (
        f"## {name}\n\n| " + " | ".join(columns) + f" |\n{rule}\n" + (body + "\n" if body else "")
    )


TABLE_ROWS = (
    "| `step` | `resolve` | `step` is resolving a move (9) | every sense | none | - |",
    "| `Plant` | `emulated_world` | `plant`: the world (9) | every sense | none | 1 |",
)
DECIDED = "DECIDED Mon 28 Dec 2026, 03:17 (`WP20-decisions.md`): (a)"
DECISIONS = "| Mon 28 Dec 2026, 03:17 | **calls decided** | (a) |\n"
CALL_ROWS = (f"| 1 | which word? | (a) `step` 1/2/1; (b) `Plant` 2/0/0 | {DECIDED} |",)
FILE_ROWS = (
    "| `spec/**` | code | the specification |",
    "| `tests/**` | code | the tests |",
    "| `notes/design.md` | design | design |",
    "| `notes/history.md` | history | a dated review |",
    "| `README.md` | deferred | to the phase gate that writes the front doors |",
)
CENSUS_ROWS = (
    "| `step` | retired | 1 | 1 | 2 | 3 | 1 | 1 | 1 |",
    "| `Plant` | retired | 2 | 2 | 0 | 0 | 0 | 0 | 0 |",
    "| `resolve` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 0 |",
    "| `emulated world` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 0 |",
)
HAND_ROWS = (
    "| `binding` in the glossaries | a term | the glossary test |",
    "| the six status lines | six records | the status test: README.md |",
    "| moved code that kept its names | tests/support | the check |",
    "| `crew-stations.md` words | seat, knob | the sorted search |",
)
MINI_EXPECTED = {"step": "every sense"}


def list_text(
    mini: dict[str, str],
    *,
    header: str | None = None,
    tables: dict[str, tuple[str, ...]] | None = None,
    after_table: str = "",
) -> str:
    rows = {
        rl.TABLE: TABLE_ROWS,
        rl.CALLS: CALL_ROWS,
        rl.FILES: FILE_ROWS,
        rl.KEPT: (),
        RECORDS: (),
        rl.CENSUS: CENSUS_ROWS,
        rl.UNITS: (),
        rl.IDS: (),
        rl.HAND: HAND_ROWS,
        rl.CLOSED: (),
        rl.TOTALS: (),
        **(tables or {}),
    }
    head = header or (
        f"# Rename list\n\nReference commit Q2: `{mini['q']}`\n\n"
        "**How to read old code.** `git show Q2:<path>`.\n\n**How a row is written.** As said.\n\n"
    )
    return head + "\n".join(
        table(n, *r) + (after_table if n == rl.TABLE else "") for n, r in rows.items()
    )


def small(mini: dict[str, str], **kwargs) -> rl.Doc:
    return rl.parse(list_text(mini, **kwargs))


def repo_of(mini: dict[str, str]) -> Path:
    return Path(mini["repo"])


def only(problems: list[str], *needles: str) -> None:
    assert problems, "nothing was found"
    for needle in needles:
        assert any(needle in p for p in problems), (needle, problems)


def test_a_true_small_list_has_no_problem(mini):
    doc, repo, q = small(mini), repo_of(mini), mini["q"]
    assert rl.section_problems(doc) == []
    assert rl.header_problems(doc, repo, mini["later"]) == []
    assert rl.table_problems(doc, MINI_EXPECTED) == []
    assert rl.calls_problems(doc, repo, q) == []
    assert rl.file_problems(doc, repo, q, CARVE_TEXT) == []
    assert rl.census_problems(doc, repo, q, BASE) == []
    assert rl.cross_problems(doc) == []
    assert rl.handover_problems(doc, repo, q, ("README.md",)) == []


# Reading a name.


def test_the_words_of_a_glossary_table_are_its_first_cells_less_what_follows_a_comma_for():
    text = (
        "## 8. Words to avoid\n\n| Word | Why | Say |\n|---|---|---|\n| cause, effect | x | y |\n"
        "| policy, for the rules or more | x | y |\n| control (on its own) | x | y |\n"
        "| win, score | x | y |\n\n## 9. Code names to change at x\n\n| Code today | Word |\n"
        "|---|---|\n| `step` | r |\n| `Outcome`, for a move's result | r |\n"
        "| class, `ClassDecl` | game |\n"
    )
    assert rl.glossary_words(text) == [
        *("cause", "effect", "policy", "control", "win", "score"),
        *("step", "Outcome", "class", "ClassDecl"),
    ]


def test_the_narrowed_skill_row_still_reads_as_skill_and_skill_file():
    text = (
        "## 8. Words to avoid\n\n| Word | Why | Say |\n|---|---|---|\n"
        "| skill, skill file (except as the way a play is implemented) | x | playbook |\n"
    )
    assert rl.glossary_words(text) == ["skill", "skill file"]
    assert "skill" in rl.AVOID_WORDS and "skill file" not in rl.AVOID_WORDS


def test_the_census_needs_python_3_12_and_a_file_that_does_not_parse_stops_it(mini, capsys):
    with pytest.raises(SystemExit) as stop:
        rl.require_python((3, 9))
    assert stop.value.code == 2
    assert "Python 3.12 or later (this is 3.9" in capsys.readouterr().err
    rl.require_python((3, 12))
    repo = repo_of(mini)
    write(repo, "spec/bad.py", "def (:\n")
    bad = commit(repo, "a file that does not parse")
    with pytest.raises(SyntaxError):
        rl.name_words(repo, bad)


def test_a_name_is_read_as_lower_case_words():
    assert rl.words("ClassDecl") == rl.words("class_decl") == ("class", "decl")
    assert rl.words("HTTPServer2") == ("http", "server", "2")
    assert rl.words("domain ontology") == ("domain", "ontology")
    assert rl.has_run(rl.words("test_step_runs"), ("step",))
    assert rl.has_run(rl.words("a_domain_ontology_b"), ("domain", "ontology"))
    assert not rl.has_run(rl.words("stepper"), ("step",))
    assert not rl.has_run(rl.words("domain_x_ontology"), ("domain", "ontology"))


def test_every_kind_of_name_of_a_syntax_tree_is_read():
    source = (
        "import step.core as sc\nfrom land import observe\n\n"
        "def f(answer, *, flag=1):\n    global tier\n    try:\n        x.seat(knob=1)\n"
        "    except Error as problem:\n        pass\n\n\nclass Plant:\n    LIMIT = 2\n"
    )
    found = set(rl.identifiers(ast.parse(source)))
    assert found == {
        "step.core", "sc", "land", "observe", "f", "answer", "flag", "tier", "x", "seat",
        "knob", "Error", "problem", "Plant", "LIMIT",
    }  # fmt: skip


# The header.


def test_a_q2_that_is_not_a_full_hash_or_not_a_commit_or_not_an_ancestor_is_found(mini):
    repo = repo_of(mini)
    short = mini["q"][:10]
    bad = list_text(mini).replace(mini["q"], short)
    only(rl.header_problems(rl.parse(bad), repo), "full hash")
    gone = list_text(mini).replace(mini["q"], "1" * 40)
    only(rl.header_problems(rl.parse(gone), repo), "not a commit")
    assert rl.git(repo, "checkout", "-q", "--orphan", "other").returncode == 0
    side = commit(repo, "a root that is not a descendant of Q2")
    only(rl.header_problems(rl.parse(list_text(mini)), repo, side), "not an ancestor")


def test_a_header_that_does_not_say_how_to_read_old_code_is_found(mini):
    text = (
        list_text(mini)
        .replace("How to read old code", "Reading")
        .replace("`git show Q2:<path>`", "")
    )
    only(rl.header_problems(rl.parse(text), repo_of(mini)), "How to read old code", "git show")


def test_a_missing_section_or_a_wrong_table_header_is_found(mini):
    text = list_text(mini)
    only(rl.section_problems(rl.parse(text.replace(f"## {rl.HAND}", "## Elsewhere"))), rl.HAND)
    only(rl.section_problems(rl.parse(text.replace("| kept senses |", "| kept |"))), rl.TABLE)


# The rename table.


def table_with(mini, *rows: str, **kwargs) -> rl.Doc:
    return small(mini, tables={rl.TABLE: rows}, **kwargs)


def test_a_row_of_the_wrong_width_or_a_kind_that_is_not_one_is_found(mini):
    doc = table_with(mini, "| `step` | `resolve` | row | every sense | none |")
    only(rl.table_problems(doc, MINI_EXPECTED), "6 expected")
    doc = table_with(mini, "| `step` | `resolve` | row | often | none | - |")
    only(rl.table_problems(doc, MINI_EXPECTED), "not one of")


def test_a_kind_the_scope_does_not_give_the_word_is_found(mini):
    doc = table_with(mini, "| `step` | `resolve` | row | one sense | none | - |")
    only(rl.table_problems(doc, MINI_EXPECTED), "the scope's table says every sense")


def test_a_dash_for_a_new_name_is_found_even_with_a_call(mini):
    for call in ("-", "1"):
        doc = table_with(mini, f"| `step` | - | row | every sense | none | {call} |")
        only(rl.table_problems(doc, MINI_EXPECTED), "step: the new name is a dash")


def test_a_new_name_by_sense_is_read_and_a_malformed_one_is_found(mini):
    row = "| `step` | {} | row | every sense | none | 1 |"
    good = "`world` (the world); `emulated` (only where the scope has another `world`)"
    assert rl.table_problems(table_with(mini, row.format(good)), MINI_EXPECTED) == []
    assert rl.new_names("`a_b` (one); `c`") == ["a_b", "c"]
    for bad in ("`world` (a); emulated", "`world`; ", "`world` and `emulated`", "world"):
        only(rl.table_problems(table_with(mini, row.format(bad)), MINI_EXPECTED), "snake_case")


def test_a_call_that_is_not_in_the_calls_table_is_found(mini):
    doc = table_with(mini, "| `step` | `resolve` | row | every sense | none | 7 |")
    only(rl.table_problems(doc, MINI_EXPECTED), "not a call")
    ok = table_with(mini, "| `step` | `resolve` | row | every sense | none | 1, 1 |")
    assert rl.table_problems(ok, MINI_EXPECTED) == []


def test_a_new_name_that_is_not_snake_case_is_found(mini):
    doc = table_with(mini, "| `step` | `Resolve It` | row | every sense | none | 1 |")
    only(rl.table_problems(doc, MINI_EXPECTED), "snake_case")


def test_retired_is_for_the_row_of_the_retired_switch_alone(mini):
    row = "| `{}` | retired | row | {} | `verbose cache` | - |"
    doc = table_with(mini, row.format("step", "every sense"))
    only(rl.table_problems(doc, MINI_EXPECTED), "only the verbose row")
    doc = table_with(mini, row.format("verbose", "verbose"))
    assert rl.table_problems(doc, {"verbose": "verbose"}) == []


def test_two_rows_for_one_old_name_are_found(mini):
    row = "| `step` | `resolve` | row | every sense | none | - |"
    only(rl.table_problems(table_with(mini, row, row), MINI_EXPECTED), "two rows")


def test_a_word_of_the_glossary_with_no_row_and_no_listing_is_found(mini):
    doc = table_with(mini, TABLE_ROWS[0])
    only(rl.table_problems(doc, {"step": "every sense", "land": "every sense"}), "land: no row")


def test_the_no_code_form_list_is_read_and_held_to_the_avoid_list(mini):
    note = "\nAvoid-list words with no code form at Q2: `win`, `step`, `land`.\n"
    doc = table_with(mini, TABLE_ROWS[0], after_table=note)
    expected = {"step": "every sense", "win": "avoid"}
    problems = rl.table_problems(doc, expected)
    only(problems, "step: has a row and is listed", "land: listed as having no code form")
    assert not any(p.startswith("win") for p in problems)


# The calls.


def calls_of(mini, *rows: str) -> list[str]:
    doc = small(mini, tables={rl.CALLS: rows})
    return rl.calls_problems(doc, repo_of(mini), mini["q"], DECISIONS)


def test_a_call_with_counts_that_are_not_the_tree_s_is_found(mini):
    row = f"| 1 | q? | (a) `step` 1/2/9; (b) `Plant` 2/0/0 | {DECIDED} |"
    only(calls_of(mini, row), "`step` counts ['1', '2', '9']")


def test_a_call_with_fewer_than_two_counted_options_or_no_decision_is_found(mini):
    only(
        calls_of(mini, "| 1 | q? | (a) `step` 1/2/1; (b) step | |"),
        "fewer than two",
        "a question and a decision",
    )


def test_a_call_that_no_row_names_is_found(mini):
    row = f"| 2 | q? | (a) `step` 1/2/1; (b) `Plant` 2/0/0 | {DECIDED} |"
    only(calls_of(mini, *CALL_ROWS, row), "call 2")


def test_a_call_id_that_is_not_a_number_with_a_letter_is_found(mini):
    row = f"| first | q? | (a) `step` 1/2/1; (b) `Plant` 2/0/0 | {DECIDED} |"
    only(calls_of(mini, row), "an id like 3 or 5a")


def test_a_call_that_is_not_decided_is_found(mini):
    row = "| 1 | q? | (a) `step` 1/2/1; (b) `Plant` 2/0/0 | (a) is the default |"
    only(calls_of(mini, row), "call 1: not DECIDED, with a time and a reference")


def test_a_decision_whose_time_the_decisions_file_does_not_record_is_found(mini):
    row = f"| 1 | q? | (a) `step` 1/2/1; (b) `Plant` 2/0/0 | {DECIDED.replace('03:17', '04:17')} |"
    only(calls_of(mini, row), "04:17 is not a time of the decisions file")


# The files.


def files_with(mini, *rows: str) -> list[str]:
    doc = small(mini, tables={rl.FILES: rows})
    return rl.file_problems(doc, repo_of(mini), mini["q"], CARVE_TEXT)


def test_a_file_that_no_rule_matches_is_found(mini):
    only(files_with(mini, *FILE_ROWS[:-1]), "README.md: no rule matches it")


def test_a_file_that_two_rules_match_is_found(mini):
    problems = files_with(mini, *FILE_ROWS, "| `notes/**` | history | a dated review |")
    only(problems, "notes/design.md: 2 rules match it")


def test_a_rule_that_matches_no_file_is_found(mini):
    only(
        files_with(mini, *FILE_ROWS, "| `nowhere/**` | other | none |"),
        "nowhere/**: matches no file",
    )


def test_a_disposition_that_is_not_one_or_a_reason_that_is_empty_is_found(mini):
    problems = files_with(mini, *FILE_ROWS[:-1], "| `README.md` | maybe | |")
    only(problems, "not one of", "no reason")


def test_a_design_set_that_is_not_the_previous_lists_is_found(mini):
    rows = [r.replace("| design |", "| history |") for r in FILE_ROWS]
    only(files_with(mini, *rows), "design in the carve list, no design rule")
    extra = [*FILE_ROWS[:-1], "| `README.md` | design | extra |"]
    only(files_with(mini, *extra), "README.md: a design rule, not design")


def test_a_file_the_previous_list_calls_history_must_be_history_here(mini):
    rows = [r.replace("| history |", "| other |") for r in FILE_ROWS]
    only(files_with(mini, *rows), "notes/history.md: history in the carve list")


def test_a_glob_reads_double_star_across_folders_and_single_star_within_one():
    assert rl.glob_regex("spec/**").match("spec/a/b.py")
    assert rl.glob_regex("notes/*.md").match("notes/a.md")
    assert not rl.glob_regex("notes/*.md").match("notes/x/a.md")
    assert not rl.glob_regex("a?c").match("a/c")
    assert not rl.glob_regex("a.py").match("abpy")


# The census.


def census_with(mini, *rows: str) -> list[str]:
    doc = small(mini, tables={rl.CENSUS: rows})
    return rl.census_problems(doc, repo_of(mini), mini["q"], BASE)


def test_a_cell_that_is_not_what_the_tree_gives_is_found(mini):
    columns = rl.HEADERS[rl.CENSUS][2:]
    for column, wrong in (
        ("spec/ lines", 4),
        ("tests/ names", 9),
        ("tests/ ids", 0),
        ("other lines", 5),
    ):
        cells = ["1", "1", "2", "3", "1", "1", "1"]  # what the tree gives for `step`
        cells[columns.index(column)] = str(wrong)
        row = "| `step` | retired | " + " | ".join(cells) + " |"
        only(census_with(mini, row), f"{column} is {wrong}")


def test_a_cell_that_is_not_a_count_or_a_role_that_is_not_one_is_found(mini):
    only(census_with(mini, "| `step` | retired | many | 1 | 2 | 3 | 1 | 1 | 1 |"), "not a count")
    only(census_with(mini, "| `step` | kept | 1 | 1 | 2 | 3 | 1 | 1 | 1 |"), "not one of")


def test_a_term_counted_twice_is_found(mini):
    only(census_with(mini, CENSUS_ROWS[0], CENSUS_ROWS[0]), "two rows")


def test_line_hits_are_whole_word_and_case_sensitive_and_names_are_neither(mini):
    # `Plant` has two lines in spec/ and none of the lower-case word; its names are read as `plant`.
    assert census_with(mini, "| `Plant` | retired | 2 | 2 | 0 | 0 | 0 | 0 | 0 |") == []
    assert census_with(mini, "| `plant` | retired | 0 | 2 | 0 | 0 | 0 | 1 | 0 |") == []


def test_a_name_of_the_table_with_no_census_row_is_found(mini):
    doc = small(mini, tables={rl.CENSUS: CENSUS_ROWS[:1]})
    only(rl.cross_problems(doc), "Plant: a name of the table, no census row", "resolve: a new name")


def test_a_census_word_that_no_row_names_is_found(mini):
    doc = small(
        mini, tables={rl.CENSUS: (*CENSUS_ROWS, "| `loss` | retired | 0 | 0 | 0 | 0 | 0 | 0 | 0 |")}
    )
    only(rl.cross_problems(doc), "loss: a retired word that no row")
    doc = small(
        mini,
        tables={
            rl.CENSUS: (*CENSUS_ROWS, "| `metric` | replacement | 0 | 0 | 0 | 0 | 0 | 0 | 0 |")
        },
    )
    only(rl.cross_problems(doc), "metric: a replacement that no row")


def test_a_word_listed_as_having_no_code_form_that_is_a_name_is_found(mini):
    note = "\nAvoid-list words with no code form at Q2: `step`.\n"
    doc = small(mini, tables={rl.TABLE: TABLE_ROWS[1:]}, after_table=note)
    only(rl.cross_problems(doc), "step: listed as having no code form, yet a name")


# The baseline and the test ids.


def test_a_baseline_with_a_duplicate_or_a_line_without_an_id_is_found():
    assert rl.baseline_problems(BASE) == []
    assert rl.baseline_problems([*BASE, BASE[0]]) == [f"the id is in the baseline twice: {BASE[0]}"]
    assert rl.baseline_problems([*BASE, "tests/a.py"]) == ["no '::' in the line 'tests/a.py'"]


IDS3 = ["tests/a.py::test_step_one", "tests/a.py::test_two[a b-`x`]", "tests/a.py::test_three"]


def id_doc(mini, *rows: str) -> rl.Doc:
    return small(mini, tables={rl.IDS: rows})


def re_id(old: str, new: str, unit: str = "U1") -> str:
    return f"| {unit} | re-id'd | `{old}` | `{new}` |"


def test_ids_may_hold_spaces_and_backticks(mini):
    row = re_id(IDS3[1], "tests/a.py::test_2[a b-`x`]")
    rows, problems = rl.id_rows(id_doc(mini, row))
    assert problems == [] and rows[0].old == IDS3[1]
    new = "tests/a.py::test_2[a b-`x`]"
    assert rl.id_problems(id_doc(mini, row), IDS3, [IDS3[0], new, IDS3[2]], OWN) == []


def test_an_old_id_that_is_not_in_the_baseline_or_a_new_id_not_collected_is_found(mini):
    row = re_id("tests/a.py::test_gone", "tests/a.py::test_new")
    problems = rl.id_problems(id_doc(mini, row), IDS3, IDS3, OWN)
    assert problems == [
        "re-id'd: tests/a.py::test_gone is not in the baseline",
        "re-id'd: tests/a.py::test_new is not collected now",
    ]


def test_a_row_of_a_wrong_form_is_found(mini):
    cases = {
        "| U1 | moved | `tests/a.py::t` | `tests/b.py::t` |": "is not one of",
        "| U1 | removed | `tests/a.py::t` | - |": "no test is deleted",
        "| - | re-id'd | `tests/a.py::t` | `tests/b.py::t` |": "no unit named",
        "| U1 | re-id'd | `tests/a.py` | `tests/b.py::t` |": "not a test id",
        "| U1 | re-id'd | `tests/a.py::t` | `tests/a.py::t` |": "equals the old",
        "| U1 | re-id'd | - | `tests/a.py::t` |": "not a test id",
        "| U1 | added | `tests/a.py::t` | `tests/b.py::t` |": "an added row has a dash",
        "| U1 | added | - | - |": "not a test id",
        "| U1 | re-id'd | `tests/a.py::t` |": "4 expected",
    }
    for row, needle in cases.items():
        _, problems = rl.id_rows(id_doc(mini, row))
        only(problems, needle)


def added(new: str, unit: str = "U2") -> str:
    return f"| {unit} | added | - | `{new}` |"


def test_an_added_id_must_be_collected_now_and_not_in_the_baseline(mini):
    new = "tests/b.py::test_new"
    assert rl.id_problems(id_doc(mini, added(new)), IDS3, [*IDS3, new], OWN) == []
    only(
        rl.id_problems(id_doc(mini, added(new)), IDS3, IDS3, OWN),
        f"added: {new} is not collected now",
    )
    already = added(IDS3[0])
    only(
        rl.id_problems(id_doc(mini, already), IDS3, IDS3, OWN),
        f"added: {IDS3[0]} is already in the baseline",
    )


def test_an_added_id_listed_twice_or_this_files_own_is_found(mini):
    new = "tests/b.py::test_new"
    problems = rl.id_problems(id_doc(mini, added(new), added(new)), IDS3, [*IDS3, new], OWN)
    only(problems, "listed twice as a new id")
    own = OWN + "test_x"
    only(rl.id_problems(id_doc(mini, added(own)), IDS3, [*IDS3, own], OWN), "own id")


def test_the_coverage_holds_added_ids_and_a_test_added_without_a_row_is_found(mini):
    new = "tests/b.py::test_new"
    assert rl.coverage_problems(id_doc(mini, added(new)), IDS3, [*IDS3, new]) == []
    problems = rl.coverage_problems(id_doc(mini), IDS3, [*IDS3, new])
    assert problems == [f"collected, not named by the list: {new}"]
    problems = rl.coverage_problems(id_doc(mini, added(new)), IDS3, IDS3)
    assert problems == [f"expected by the list, not collected: {new}"]


def test_an_id_listed_twice_is_found(mini):
    rows = [re_id(IDS3[0], "tests/a.py::n1"), re_id(IDS3[0], "tests/a.py::n2")]
    problems = rl.id_problems(id_doc(mini, *rows), IDS3, ["tests/a.py::n1", "tests/a.py::n2"], OWN)
    only(problems, "listed twice as a old id")
    rows = [re_id(IDS3[0], "tests/a.py::n1"), re_id(IDS3[1], "tests/a.py::n1")]
    only(rl.id_problems(id_doc(mini, *rows), IDS3, ["tests/a.py::n1"], OWN), "twice as a new id")


def test_a_row_for_this_files_own_id_is_found(mini):
    own = OWN + "test_x"
    problems = rl.id_problems(id_doc(mini, re_id(IDS3[0], own)), IDS3, [own], OWN)
    only(problems, "own id")


def test_with_no_rows_the_collected_ids_are_the_baseline(mini):
    assert rl.coverage_problems(id_doc(mini), IDS3, IDS3) == []


def test_the_coverage_is_the_baseline_mapped_through_the_rows(mini):
    row = re_id(IDS3[2], "tests/a.py::test_three_renamed")
    doc = id_doc(mini, row)
    assert rl.coverage_problems(doc, IDS3, [*IDS3[:2], "tests/a.py::test_three_renamed"]) == []


def test_an_id_collected_that_no_row_names_is_found(mini):
    extra = "tests/b.py::test_stray"
    problems = rl.coverage_problems(id_doc(mini), IDS3, [*IDS3, extra])
    assert problems == [f"collected, not named by the list: {extra}"]


def test_a_baseline_id_gone_without_a_row_is_found(mini):
    problems = rl.coverage_problems(id_doc(mini), IDS3, IDS3[1:])
    assert problems == [f"expected by the list, not collected: {IDS3[0]}"]


def test_an_id_collected_twice_is_found(mini):
    problems = rl.coverage_problems(id_doc(mini), IDS3, [*IDS3, IDS3[0]])
    assert problems == [f"collected twice: {IDS3[0]}"]


def test_a_row_that_re_ids_an_id_still_collected_is_found(mini):
    doc = id_doc(mini, re_id(IDS3[0], "tests/a.py::n1"))
    problems = rl.coverage_problems(doc, IDS3, [*IDS3, "tests/a.py::n1"])
    assert problems == [f"collected, not named by the list: {IDS3[0]}"]


# The chained labels: the units table, the labels and the replay of git.


def chain_file(*names: str) -> str:
    return "\n\n".join(f"def {name}():\n    pass\n" for name in names)


CHAIN_BASE = {
    "tests/chain/test_chain.py": chain_file("test_one", "test_three"),
    "tests/chain/test_still.py": chain_file("test_two"),
}
CHAIN_A = {
    "tests/chain/test_chain.py": chain_file("test_uno", "test_three", "test_four", "test_six"),
    "tests/chain/test_still.py": CHAIN_BASE["tests/chain/test_still.py"],
}
CHAIN_B = {
    "tests/chain/test_link.py": chain_file(
        "test_eins", "test_three", "test_vier", "test_six", "test_five"
    ),
    "tests/chain/test_still.py": CHAIN_BASE["tests/chain/test_still.py"],
}
CHAIN_ONE = "tests/chain/test_chain.py::test_one"
CHAIN_EINS = "tests/chain/test_link.py::test_eins"
CHAIN_THREE = ("tests/chain/test_chain.py::test_three", "tests/chain/test_link.py::test_three")
CHAIN_TWO = ("tests/chain/test_still.py::test_two[x]", "tests/chain/test_still.py::test_two[y]")
CHAIN_VIER = "tests/chain/test_link.py::test_vier"
CHAIN_FIVE = "tests/chain/test_link.py::test_five"


def chain_repo(mini, *states: dict[str, str]) -> dict[str, str]:
    """The small repository with one commit more for each state, whole files of `tests/chain`: the first is
    taken for Q2 by the list; the second is the merge of the first unit, the others are units that joined by fast-forward.
    Returns the mini dict with `q` and the commits of the units."""
    repo = repo_of(mini)
    hashes = []
    for number, state in enumerate(states):
        shutil.rmtree(repo / "tests" / "chain", ignore_errors=True)
        for path, text in state.items():
            write(repo, path, text)
        hashes.append(commit(repo, ("the base", "Merge A: the merge", "B: the commit")[number]))
    return {**mini, "q": hashes[0], **dict(zip("AB", hashes[1:], strict=True))}


@pytest.fixture
def chain(mini) -> dict[str, str]:
    return chain_repo(mini, CHAIN_BASE, CHAIN_A, CHAIN_B)


def unit_rows_of(chain: dict[str, str], *units: str) -> tuple[str, ...]:
    joined = {"A": "merge", "B": "fast-forward"}
    return tuple(f"| {u} | `{chain[u]}` | {u} | {joined[u]} |" for u in units or ("A", "B"))


def chained(chain: dict[str, str], *ids: str, units: tuple[str, ...] | None = None) -> rl.Doc:
    return small(chain, tables={rl.UNITS: units or unit_rows_of(chain), rl.IDS: ids})


TRUE_IDS = (
    re_id(CHAIN_ONE, CHAIN_EINS, "A, B"),
    re_id(*CHAIN_THREE, "B"),
    re_id(*CHAIN_TWO, "A"),
    added(CHAIN_VIER, "A, B"),
    added(CHAIN_FIVE, "B"),
)


def test_a_true_chain_has_no_problem(chain):
    doc = chained(chain, *TRUE_IDS)
    assert rl.section_problems(doc) == []
    assert rl.chain_problems(doc, repo_of(chain)) == []


def test_a_unit_row_with_a_wrong_width_hash_or_label_is_found(chain):
    rows = unit_rows_of(chain)
    cases = {
        "| A | `x` |": "4 cells",
        f"| A | `{chain['A'][:12]}` | A | merge |": "not a full commit hash",
        f"| A | `{chain['A']}` | B | merge |": "not the unit's name or the start of it",
        f"| A | `{chain['A']}` | | merge |": "4 cells",
    }
    for row, needle in cases.items():
        only(rl.unit_rows(chained(chain, units=(row, rows[1])))[1], needle)
    only(rl.unit_rows(chained(chain, units=(rows[0], rows[0])))[1], "listed twice")
    assert rl.unit_rows(chained(chain))[1] == []
    wide = (
        f"| A2 | `{chain['A']}` | A | fast-forward |",
        f"| B | `{chain['B']}` | B | fast-forward |",
    )
    assert rl.unit_rows(chained(chain, units=wide))[1] == []


def test_a_label_split_over_rows_that_others_separate_is_found(chain):
    rows = (*unit_rows_of(chain, "A", "B"), f"| A3 | `{chain['q']}` | A | merge |")
    only(rl.unit_rows(chained(chain, units=rows))[1], "split over rows")
    near = (f"| A | `{chain['A']}` | A | merge |", f"| A3 | `{chain['q']}` | A | merge |")
    assert rl.unit_rows(chained(chain, units=near))[1] == []


def test_a_table_of_no_unit_is_found(chain):
    doc = small(chain, tables={rl.UNITS: ()})
    only(rl.unit_problems(doc, repo_of(chain)), "no unit row")


def test_a_unit_commit_that_is_not_a_commit_or_not_an_ancestor_is_found(chain):
    repo = repo_of(chain)
    gone = (f"| A | `{'1' * 40}` | A | merge |", unit_rows_of(chain)[1])
    only(rl.unit_problems(chained(chain, units=gone), repo), "is not a commit of this repository")
    only(
        rl.unit_problems(chained(chain), repo, chain["A"]),
        "B: ",
        "is not on the first-parent line",
    )


def branch_unit(repo: Path, chain: dict[str, str], subject: str, merge: str) -> tuple[str, str]:
    """A unit's own commit on a side branch of the line, then its merge into the line; returns both commits."""
    line = rl.git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    assert rl.git(repo, "checkout", "-q", "-b", "side", chain["B"]).returncode == 0
    write(repo, "side.txt", "the unit's own commit\n")
    own = commit(repo, subject)
    assert rl.git(repo, "checkout", "-q", line).returncode == 0
    config = ("-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false")
    merged = rl.git(repo, *config, "merge", "--no-ff", "-q", "-m", merge, own)
    assert merged.returncode == 0, merged.stderr
    return own, rl.git(repo, "rev-parse", "HEAD").stdout.strip()


def test_a_trailing_row_that_names_a_commit_of_the_unit_branch_is_found(chain):
    """A unit that joined by a merge is its merge: its own commit, on the side branch, is not a row's commit."""
    repo = repo_of(chain)
    own, merge = branch_unit(repo, chain, "C: the unit's own commit", "Merge C: the unit")
    rows = (*unit_rows_of(chain), f"| C | `{merge}` | C | merge |")
    assert rl.unit_problems(chained(chain, units=rows), repo) == []
    altered = (*unit_rows_of(chain), f"| C | `{own}` | C | fast-forward |")
    only(
        rl.unit_problems(chained(chain, units=altered), repo),
        "C: ",
        "is not on the first-parent line",
    )


def test_a_merge_made_on_a_unit_branch_is_not_a_merge_of_the_line(chain):
    repo = repo_of(chain)
    branch_unit(repo, chain, "Merge C: made inside the unit's branch", "the merge of the unit")
    named = chained(chain, re_id(CHAIN_ONE, CHAIN_EINS, "A, B, C"))
    assert rl.unit_problems(named, repo) == []


def test_the_table_equals_the_merges_git_shows_and_marks_the_unit_that_is_none(chain):
    repo, (merge, ff) = repo_of(chain), unit_rows_of(chain)
    wrong = {  # the rows, the label of the id row, what is found
        "the merge A has no row": ((ff,), "A", "A: the merge", "is not a row of the table"),
        "a merge before the last row that no label names": (
            (ff,),
            "B",
            "A: the merge",
            "is not a row of the table",
        ),
        "a merge marked fast-forward": (
            (merge.replace("| merge |", "| fast-forward |"), ff),
            "A",
            "the form of a fast-forward unit",
        ),
        "a commit of the unit marked merge": (
            (merge, ff.replace("| fast-forward |", "| merge |")),
            "A",
            "the form of a merge unit",
        ),
    }
    for rows, label, *needles in wrong.values():
        doc = chained(chain, re_id(CHAIN_ONE, CHAIN_EINS, label), units=rows)
        only(rl.unit_problems(doc, repo), *needles)
    # a merge after the last row may wait for its row, unless a label names it
    write(repo, "tests/chain/later.py", "")
    commit(repo, "Merge C: later")
    waits = chained(chain, re_id(CHAIN_ONE, CHAIN_EINS, "A, B"), units=(merge, ff))
    assert rl.unit_problems(waits, repo) == []
    named = chained(chain, re_id(CHAIN_ONE, CHAIN_EINS, "A, B, C"), units=(merge, ff))
    only(rl.unit_problems(named, repo), "C: the merge")


def test_units_listed_out_of_merge_order_are_found(chain):
    swapped = tuple(reversed(unit_rows_of(chain)))
    only(rl.unit_problems(chained(chain, units=swapped), repo_of(chain)), "not in merge order")


def test_a_commit_whose_subject_does_not_name_the_unit_is_found(chain):
    rows = (f"| C | `{chain['A']}` | C | merge |", unit_rows_of(chain)[1])
    only(rl.unit_problems(chained(chain, units=rows), repo_of(chain)), "C: the subject of")


def test_a_unit_name_inside_a_longer_word_is_not_the_unit_named(chain):
    rows = (f"| Mer | `{chain['A']}` | Mer | merge |", unit_rows_of(chain)[1])
    only(rl.unit_problems(chained(chain, units=rows), repo_of(chain)), "Mer: the subject of")


def test_the_label_of_a_row_is_units_of_the_table_in_merge_order_each_once(chain):
    for unit, needle in {
        "A": None,
        "A, B": None,
        "B, A": "not in merge order",
        "A, A": "twice in the label",
        "Z": "not a unit of the table",
        "A,B": "not a unit of the table",
        "a": "not a unit of the table",
        "A, ": "not a unit of the table",
    }.items():
        problems = rl.label_problems(chained(chain, re_id(CHAIN_ONE, CHAIN_EINS, unit)))
        if needle is None:
            assert problems == [], unit
        else:
            only(problems, needle, CHAIN_EINS)


def test_a_unit_that_has_no_merge_yet_is_read_for_its_form_and_comes_last(chain):
    def problems(unit: str) -> list[str]:
        return rl.label_problems(chained(chain, re_id(CHAIN_ONE, CHAIN_EINS, unit)))

    assert problems("A, B, P1") == [] and problems("A, B, P1, P2b") == []
    only(problems("P1, B"), "after a unit not yet merged")
    only(problems("A, P1, P1"), "twice in the label")
    only(problems("A, p1"), "not a unit of the table")
    only(problems("A, P"), "not a unit of the table")


def test_a_label_naming_only_the_first_of_two_renames_is_found(chain):
    """A label that names the unit of the first rename and not the second is found, and the other way round."""
    repo = repo_of(chain)
    only(
        rl.chain_problems(chained(chain, re_id(CHAIN_ONE, CHAIN_EINS, "A")), repo),
        "renamed in ['B']",
    )
    only(
        rl.chain_problems(chained(chain, re_id(CHAIN_ONE, CHAIN_EINS, "B")), repo),
        "renamed in ['A']",
    )
    assert rl.chain_problems(chained(chain, re_id(CHAIN_ONE, CHAIN_EINS, "A, B")), repo) == []


def test_a_label_in_the_wrong_order_is_found_by_the_chain_check_too(chain):
    problems = rl.chain_problems(
        chained(chain, re_id(CHAIN_ONE, CHAIN_EINS, "B, A")), repo_of(chain)
    )
    only(problems, "not in merge order")


def test_a_label_naming_a_unit_not_in_the_table_is_found_by_the_chain_check(chain):
    problems = rl.chain_problems(
        chained(chain, re_id(CHAIN_ONE, CHAIN_EINS, "A, B, Z")), repo_of(chain)
    )
    only(problems, "not a unit of the table")


def test_a_move_of_the_file_alone_is_the_unit_that_moved_it(chain):
    repo = repo_of(chain)
    only(rl.chain_problems(chained(chain, re_id(*CHAIN_THREE, "A")), repo), "renamed in ['B']")
    assert rl.chain_problems(chained(chain, re_id(*CHAIN_THREE, "A, B")), repo) == []


def test_a_unit_that_renamed_nothing_of_a_test_may_still_be_named_where_a_parameter_changed(chain):
    repo = repo_of(chain)
    for unit in ("A", "B", "A, B"):
        assert rl.chain_problems(chained(chain, re_id(*CHAIN_TWO, unit)), repo) == []


def test_an_old_name_that_is_no_test_of_q2_is_found(chain):
    row = re_id("tests/chain/test_chain.py::test_nine", CHAIN_EINS, "A")
    only(rl.chain_problems(chained(chain, row), repo_of(chain)), "no test function at Q2")
    row = re_id("tests/chain/test_nowhere.py::test_one", CHAIN_EINS, "A")
    only(rl.chain_problems(chained(chain, row), repo_of(chain)), "no test function at Q2")


def test_an_added_test_is_not_labelled_with_a_unit_before_the_one_that_first_holds_it(chain):
    repo = repo_of(chain)
    only(rl.chain_problems(chained(chain, added(CHAIN_FIVE, "A")), repo), "first holds it")
    only(rl.chain_problems(chained(chain, added(CHAIN_FIVE, "A, B")), repo), "first holds it")
    assert rl.chain_problems(chained(chain, added(CHAIN_FIVE, "B")), repo) == []


def test_an_added_test_that_a_later_unit_renamed_is_held_from_the_unit_that_added_it(chain):
    repo = repo_of(chain)
    for unit in ("A, B", "A", "B"):
        assert rl.chain_problems(chained(chain, added(CHAIN_VIER, unit)), repo) == []


def test_an_added_test_that_the_last_unit_does_not_hold_is_found(chain):
    row = added("tests/chain/test_link.py::test_nine", "B")
    only(
        rl.chain_problems(chained(chain, row), repo_of(chain)), "no test function at the last unit"
    )


def test_an_added_test_of_a_unit_with_no_merge_yet_is_read_for_its_form_only(chain):
    row = added("tests/chain/test_link.py::test_nine", "P1")
    assert rl.chain_problems(chained(chain, row), repo_of(chain)) == []
    row = added("tests/chain/test_link.py::test_nine", "B, P1")
    assert rl.chain_problems(chained(chain, row), repo_of(chain)) == []


def test_a_test_that_an_unequal_rewrite_hides_is_followed_no_further(mini):
    """Two tests replaced by three in one place: which became which is not told, so no fault is made up."""
    file = "tests/chain/test_chain.py"
    base = {file: chain_file("test_one", "test_three")}
    first = {file: chain_file("test_one", "test_three", "test_four")}
    second = {file: chain_file("test_one", "test_six", "test_seven", "test_five")}
    chain = chain_repo(mini, base, first, second)
    repo = repo_of(chain)
    lost = re_id(
        "tests/chain/test_chain.py::test_three", "tests/chain/test_chain.py::test_six", "A"
    )
    assert rl.chain_problems(chained(chain, lost), repo) == []
    hidden = added("tests/chain/test_chain.py::test_five", "A")
    assert rl.chain_problems(chained(chain, hidden), repo) == []
    inserted = chain_repo(
        mini,
        base,
        first,
        {
            "tests/chain/test_chain.py": first["tests/chain/test_chain.py"]
            + "\n\ndef test_five():\n    pass\n"
        },
    )
    only(rl.chain_problems(chained(inserted, hidden), repo), "first holds it")


def test_a_unit_commit_that_the_clone_lacks_is_a_fault_of_the_check_and_not_a_crash(chain):
    rows = (f"| A | `{'2' * 40}` | A | merge |", unit_rows_of(chain)[1])
    problems = rl.chain_problems(
        chained(chain, re_id(CHAIN_ONE, CHAIN_EINS, "A, B"), units=rows), repo_of(chain)
    )
    only(problems, "is not a commit of this repository")


# The hand-over.


def test_a_hand_over_with_a_missing_row_or_an_empty_cell_is_found(mini):
    repo, q = repo_of(mini), mini["q"]
    doc = small(mini, tables={rl.HAND: HAND_ROWS[:2]})
    only(rl.handover_problems(doc, repo, q, ("README.md",)), "no row for 'moved code'")
    doc = small(mini, tables={rl.HAND: (*HAND_ROWS[:3], "| `crew-stations.md` words | seat | |")})
    only(rl.handover_problems(doc, repo, q, ("README.md",)), "3 cells, all filled")


def test_a_status_file_that_does_not_read_draft_at_q2_is_found(mini):
    repo, q = repo_of(mini), mini["q"]
    only(
        rl.handover_problems(small(mini), repo, q, ("notes/design.md",)),
        "no status line reading 'Draft'",
    )
    only(rl.handover_problems(small(mini), repo, q, ("README.md", "later.txt")), "later.txt")
    doc = small(mini, tables={rl.HAND: tuple(r.replace("README.md", "x") for r in HAND_ROWS)})
    only(
        rl.handover_problems(doc, repo, q, ("README.md",)), "README.md: the hand-over names no row"
    )


# The hand-over closed: each row of the hand-over is closed by a named test or record, at a commit.


def closed_row(item: str, by: str, commit: str) -> str:
    return f"| {item} | {by} | `{commit}` |"


A_TEST = f"`{BASE[0]}`"  # the small repository's one test


def closed_rows(mini, by: str = A_TEST, commit: str | None = None):
    """One closing row for each row of the small hand-over."""
    items = [row.split(" | ")[0].lstrip("| ") for row in HAND_ROWS]
    return tuple(closed_row(item, by, commit or mini["q"]) for item in items)


def closed_doc(mini, *rows: str, hand: tuple[str, ...] = HAND_ROWS) -> rl.Doc:
    return small(mini, tables={rl.HAND: hand, rl.CLOSED: rows})


def test_a_hand_over_closed_by_a_test_that_exists_at_its_commit_has_no_problem(mini):
    doc = closed_doc(mini, *closed_rows(mini))
    assert rl.closing_problems(doc, repo_of(mini)) == []
    record = closed_rows(mini, f"{A_TEST}; `notes/design.md`")
    assert rl.closing_problems(closed_doc(mini, *record), repo_of(mini)) == []


def test_a_hand_over_row_with_no_closing_row_or_with_two_is_found(mini):
    rows = closed_rows(mini)
    only(
        rl.closing_problems(closed_doc(mini, *rows[:3]), repo_of(mini)),
        "`crew-stations.md` words: 0 closing rows",
    )
    only(
        rl.closing_problems(closed_doc(mini, *rows, rows[0]), repo_of(mini)),
        "`binding` in the glossaries: 2 closing rows",
    )


def test_a_closing_row_for_an_item_that_the_hand_over_does_not_have_is_found(mini):
    rows = (*closed_rows(mini), closed_row("a thing nobody handed over", "`README.md`", mini["q"]))
    only(
        rl.closing_problems(closed_doc(mini, *rows), repo_of(mini)),
        "a thing nobody handed over: closes no row of 'Hand-over'",
    )


def test_a_closing_row_of_the_wrong_width_or_naming_nothing_in_backticks_is_found(mini):
    rows = closed_rows(mini)
    short = f"{rows[0].rsplit(' | ', 1)[0]} |"
    only(rl.closing_problems(closed_doc(mini, short, *rows[1:]), repo_of(mini)), "3 cells")
    bare_row = closed_rows(mini, "the glossary test")
    only(rl.closing_problems(closed_doc(mini, *bare_row), repo_of(mini)), "no test or record")


@pytest.mark.parametrize(
    ("by", "needle"),
    [
        (A_TEST.replace("test_a.py", "test_gone.py"), "tests/test_gone.py is not a file"),
        ("`tests/test_a.py::test_gone`", "test_gone is not defined in tests/test_a.py"),
        ("`notes/design.md::test_x`", "is not a Python file"),
        ("`notes/gone.md`", "notes/gone.md is not a file"),
    ],
)
def test_a_test_or_record_that_is_not_there_is_found(mini, by, needle):
    only(rl.closing_problems(closed_doc(mini, *closed_rows(mini, by)), repo_of(mini)), needle)


KEYWORD = (
    "cl" + "ass"
)  # built from two parts: this file holds no word of the rename table it is about
TESTS_OF_B = (
    "def names():\n    pass\n\n\ndef test_outer():\n    def test_inner():\n        pass\n\n\n"
    f"{KEYWORD} TestC:\n    def test_method(self):\n        pass\n"
)


@pytest.fixture
def with_b(mini) -> dict[str, str]:
    write(repo_of(mini), "tests/test_b.py", TESTS_OF_B)
    return {
        **mini,
        "q": commit(repo_of(mini), "a module of a fixture, a nested def and a test group"),
    }


@pytest.mark.parametrize(
    ("name", "needle"),
    [
        ("names", "is not a test"),  # a fixture: a function that no test is
        ("test_inner", "is not a test"),  # a nested def, which no run collects
    ],
)
def test_a_function_that_is_not_a_collected_test_is_found(with_b, name, needle):
    by = f"`tests/test_b.py::{name}`; `notes/design.md`"
    only(rl.closing_problems(closed_doc(with_b, *closed_rows(with_b, by)), repo_of(with_b)), needle)


def test_a_module_function_and_a_method_of_a_test_group_are_tests(with_b):
    for name in ("test_outer", "test_method", "TestC::test_method"):
        by = f"`tests/test_b.py::{name}`"
        assert (
            rl.closing_problems(closed_doc(with_b, *closed_rows(with_b, by)), repo_of(with_b)) == []
        )


def test_a_closing_row_that_names_only_records_is_found(mini):
    for by in ("`notes/design.md`", "`notes/design.md`; `notes/history.md`"):
        only(
            rl.closing_problems(closed_doc(mini, *closed_rows(mini, by)), repo_of(mini)),
            "names no test",
        )


def test_a_test_that_the_commit_does_not_yet_hold_is_found(mini):
    repo = repo_of(mini)
    name = BASE[0].split("::")[1]
    write(repo, "tests/test_a.py", f"def {name}():\n    pass\n\n\ndef test_later():\n    pass\n")
    write(repo, "notes/new.md", "a record written later\n")
    head = commit(repo, "a test and a record added")
    for by, needle in (
        ("`tests/test_a.py::test_later`", "test_later is not defined in tests/test_a.py at"),
        (f"{A_TEST}; `notes/new.md`", "notes/new.md is not a file at"),
    ):
        doc = closed_doc(mini, *closed_rows(mini, by))
        only(rl.closing_problems(doc, repo, head), needle)
        later = closed_rows(mini, by, head)
        assert rl.closing_problems(closed_doc(mini, *later), repo, head) == []


@pytest.mark.parametrize(
    ("commit_cell", "needle"),
    [
        ("`not-a-hash`", "is not a full commit hash"),
        ("`" + "1" * 40 + "`", "is not a commit of this repository"),
    ],
)
def test_a_closing_commit_that_is_not_a_commit_is_found(mini, commit_cell, needle):
    row = closed_row("`binding` in the glossaries", "`README.md`", "x").rsplit(" | ", 1)[0]
    rows = (f"{row} | {commit_cell} |", *closed_rows(mini)[1:])
    only(rl.closing_problems(closed_doc(mini, *rows), repo_of(mini)), needle)


def test_a_closing_commit_that_is_not_an_ancestor_of_the_head_is_found(mini):
    rows = closed_rows(mini, commit=mini["later"])
    only(
        rl.closing_problems(closed_doc(mini, *rows), repo_of(mini), mini["q"]),
        "is not an ancestor of",
    )


# The exemption of the test files that other packages created after Q2.


EXEMPT3 = (rl.Exempt("tests/c.py", "a package", "a whole file written after Q2"),)


def test_a_collected_id_of_an_exempt_file_is_not_reported(mini):
    ids = [*IDS3, "tests/c.py::test_x", "tests/c.py::test_y[p]"]
    assert rl.coverage_problems(id_doc(mini), IDS3, ids, EXEMPT3) == []


def test_an_id_of_a_new_file_that_is_not_exempt_or_of_a_q2_file_outside_a_row_is_found(mini):
    for stray in ("tests/d.py::test_x", "tests/a.py::test_added_to_a_q2_file"):
        problems = rl.coverage_problems(id_doc(mini), IDS3, [*IDS3, stray], EXEMPT3)
        assert problems == [f"collected, not named by the list: {stray}"]
    row = added("tests/a.py::test_added_to_a_q2_file")
    assert (
        rl.coverage_problems(
            id_doc(mini, row), IDS3, [*IDS3, "tests/a.py::test_added_to_a_q2_file"], EXEMPT3
        )
        == []
    )


def test_an_exemption_of_a_file_that_is_missing_or_is_a_q2_file_is_a_problem_of_the_table(mini):
    root = repo_of(mini)
    write(root, "tests/c.py", "x = 1\n")
    write(root, "tests/a.py", "x = 1\n")
    assert rl.exempt_problems(EXEMPT3, IDS3, root) == []
    gone = (rl.Exempt("tests/gone.py", "p", "r"),)
    only(rl.exempt_problems(gone, IDS3, root), "tests/gone.py: the file does not exist")
    old = (rl.Exempt("tests/a.py", "p", "r"),)
    only(rl.exempt_problems(old, IDS3, root), "tests/a.py: a baseline id has this path")
    twice = (*EXEMPT3, *EXEMPT3)
    only(rl.exempt_problems(twice, IDS3, root), "tests/c.py: two rows")
    bare_row = (rl.Exempt("tests/c.py", "", ""),)
    only(rl.exempt_problems(bare_row, IDS3, root), "tests/c.py: a package and a reason")


# The kept hits.


def kept(
    file: str, term: str, count: int, unit: str = "U1", reason: str = "ordinary English"
) -> str:
    return f"| {unit} | `{file}` | `{term}` | {count} | {reason} |"


KEPT_ROWS = (kept("spec/a.py", "step", 1), kept("tests/test_a.py", "step", 3))


def kept_doc(mini, *rows: str) -> rl.Doc:
    return small(mini, tables={rl.KEPT: rows})


def test_the_hits_of_a_term_are_the_whole_word_lines_of_the_tracked_files_of_spec_and_tests(mini):
    repo = repo_of(mini)
    (repo / "tests" / "blob.bin").write_bytes(b"step\n\0step\n")
    commit(repo, "a tracked binary file that holds the term")
    found = rl.tree_hits(repo, ["step", "Plant", "nothing"])
    assert found == {
        "step": {"spec/a.py": 1, "tests/test_a.py": 3},
        "Plant": {"spec/a.py": 2},
        "nothing": {},
    }


def test_kept_rows_that_are_the_tree_s_hits_have_no_problem(mini):
    doc = kept_doc(mini, *KEPT_ROWS)
    assert rl.kept_hit_problems(doc, rl.tree_hits(repo_of(mini), ["step"])) == []
    assert rl.kept_hits(doc, repo_of(mini)) == (4, [])


def test_a_hit_with_no_row_a_wrong_count_and_a_row_with_no_hit_are_each_found(mini):
    hits = rl.tree_hits(repo_of(mini), ["step"])
    only(rl.kept_hit_problems(kept_doc(mini, KEPT_ROWS[0]), hits), "tests/test_a.py", "no row")
    wrong = kept_doc(mini, KEPT_ROWS[0], kept("tests/test_a.py", "step", 5))
    only(rl.kept_hit_problems(wrong, hits), "the row says 5", "the tree has 3")
    extra = kept_doc(mini, *KEPT_ROWS, kept("README.md", "step", 1))
    only(rl.kept_hit_problems(extra, hits), "README.md", "a row, and no hit")


def test_a_term_with_no_row_is_not_checked(mini):
    hits = rl.tree_hits(repo_of(mini), ["step", "Plant"])
    assert rl.kept_hit_problems(kept_doc(mini, *KEPT_ROWS), hits) == []
    assert rl.kept_hit_problems(kept_doc(mini), hits) == []


def test_a_kept_row_of_the_wrong_form_is_found(mini):
    hits = {"step": {"spec/a.py": 1}}
    cases = {
        "| U1 | `spec/a.py` | `step` | 1 |": "5 cells",
        kept("spec/a.py", "step", 1, reason=""): "a reason",
        "| U1 | `spec/a.py` | `step` | many | r |": "not a count",
        kept("spec/a.py", "step", 1, unit="-"): "a unit",
    }
    for row, needle in cases.items():
        only(rl.kept_hit_problems(kept_doc(mini, row), hits), needle)
    twice = kept_doc(mini, kept("spec/a.py", "step", 1), kept("spec/a.py", "step", 1))
    only(rl.kept_hit_problems(twice, hits), "two rows")


def test_a_fault_of_a_row_s_form_is_reported_once_by_the_whole_check(mini):
    bad = "| U1 | `spec/a.py` | `step` | many | r |"
    problems = rl.kept_hits(kept_doc(mini, *KEPT_ROWS, bad), repo_of(mini))[1]
    assert sum("not a count" in p for p in problems) == 1


def test_the_entry_prints_the_count_and_exits_clean_or_names_the_problems(mini, capsys):
    root = repo_of(mini)
    write(root, "work-packages/WP20-rename-list.md", list_text(mini))
    assert rl.main(root) == 0
    assert capsys.readouterr().out.strip() == "0 hits, every one a kept row"
    write(root, "work-packages/WP20-rename-list.md", kept_text(mini, *KEPT_ROWS))
    assert rl.main(root) == 0
    assert capsys.readouterr().out.strip() == "4 hits, every one a kept row"
    write(root, "work-packages/WP20-rename-list.md", kept_text(mini, KEPT_ROWS[0]))
    assert rl.main(root) == 1
    assert "tests/test_a.py" in capsys.readouterr().out


def kept_text(mini, *rows: str) -> str:
    return list_text(mini, tables={rl.KEPT: rows})


# The kept hits of the design records: the second table, read against the design files.

DESIGN_RULES = (
    "| `notes/more.md` | design | design |",
    "| `notes/quiet.md` | design | design |",
    "| `notes/doc.md` | design | design |",
    "| `notes/fig.mmd` | design | design |",
    "| `notes/k.yaml` | design | design |",
    "| `notes/word.md` | design | design |",
)


def records_doc(mini, code: tuple[str, ...] = (), records: tuple[str, ...] = ()) -> rl.Doc:
    """The small list with two design files more (one holds the word, one is quiet), and its rows."""
    repo = repo_of(mini)
    if not (repo / "notes" / "more.md").exists():
        write(repo, "notes/more.md", "a step of the plant\n")
        write(repo, "notes/quiet.md", "nothing here\n")
        commit(repo, "more design files")
    files = (*FILE_ROWS, *DESIGN_RULES[:2])
    return small(mini, tables={rl.FILES: files, rl.KEPT: code, RECORDS: records})


def test_records_rows_that_are_the_design_files_hits_have_no_problem(mini):
    rows = (kept("notes/design.md", "step", 1), kept("notes/more.md", "step", 1))
    assert rl.kept_hits(records_doc(mini, records=rows), repo_of(mini)) == (2, [])
    both = records_doc(mini, KEPT_ROWS, rows)
    assert rl.kept_hits(both, repo_of(mini)) == (6, [])


def test_a_hit_in_a_design_file_of_a_finished_folder_with_no_row_is_found(mini):
    doc = finished(mini, "notes", records=(kept("notes/design.md", "step", 1),))
    only(rl.kept_hits(doc, repo_of(mini))[1], "notes/more.md", "no row")


def test_a_records_row_with_the_wrong_count_is_found(mini):
    rows = (kept("notes/design.md", "step", 2), kept("notes/more.md", "step", 1))
    only(rl.kept_hits(records_doc(mini, records=rows), repo_of(mini))[1], "the row says 2")


def test_a_records_row_for_a_design_file_with_no_hit_is_found(mini):
    rows = (*(kept(f, "step", 1) for f in ("notes/design.md", "notes/more.md")),)
    rows += (kept("notes/quiet.md", "step", 1),)
    problems = rl.kept_hits(records_doc(mini, records=rows), repo_of(mini))[1]
    only(problems, "notes/quiet.md has a row, and no hit in the tree")


def test_a_records_row_for_a_file_that_is_not_a_design_file_is_found(mini):
    rows = (*(kept(f, "step", 1) for f in ("notes/design.md", "notes/more.md")),)
    for file in ("notes/history.md", "spec/a.py", "README.md"):
        problems = rl.kept_hits(
            records_doc(mini, records=(*rows, kept(file, "step", 1))), repo_of(mini)
        )[1]
        only(problems, f"{file} is not a design file")


def test_a_code_row_for_a_design_file_is_found(mini):
    doc = records_doc(mini, code=(*KEPT_ROWS, kept("notes/design.md", "step", 1)))
    only(rl.kept_hits(doc, repo_of(mini))[1], "notes/design.md is a design file", "belongs in")


def test_a_duplicate_records_row_and_a_records_row_of_the_wrong_form_are_found(mini):
    row = kept("notes/design.md", "step", 1)
    twice = records_doc(mini, records=(row, row, kept("notes/more.md", "step", 1)))
    only(rl.kept_hits(twice, repo_of(mini))[1], "two rows")
    bad = "| U1 | `notes/design.md` | `step` | many | r |"
    problems = rl.kept_hits(records_doc(mini, records=(bad,)), repo_of(mini))[1]
    assert sum("not a count" in p for p in problems) == 1
    short = "| U1 | `notes/design.md` | `step` | 1 |"
    only(rl.kept_hits(records_doc(mini, records=(short,)), repo_of(mini))[1], "5 cells")


def test_each_table_checks_the_terms_that_have_rows_in_it(mini):
    one = (kept("notes/design.md", "step", 1), kept("notes/more.md", "step", 1))
    assert rl.kept_hits(records_doc(mini, records=one), repo_of(mini))[1] == []
    assert rl.kept_hits(records_doc(mini, code=KEPT_ROWS), repo_of(mini))[1] == []
    assert rl.kept_hits(records_doc(mini), repo_of(mini)) == (0, [])
    word = (kept("notes/design.md", "plant", 1), kept("notes/more.md", "plant", 1))
    other = records_doc(mini, code=KEPT_ROWS, records=word)
    assert rl.kept_hits(other, repo_of(mini)) == (6, [])


def test_the_roots_of_the_search_are_folders_or_files_and_the_default_is_spec_and_tests(mini):
    repo = repo_of(mini)
    default = {"step": {"spec/a.py": 1, "tests/test_a.py": 3}}
    assert rl.tree_hits(repo, ["step"]) == default
    assert rl.tree_hits(repo, ["step"], ("spec", "tests")) == default
    mixed = rl.tree_hits(repo, ["step"], roots=("notes/design.md", "tests"))
    assert mixed == {"step": {"notes/design.md": 1, "tests/test_a.py": 3}}
    assert rl.tree_hits(repo, ["step"], roots=()) == {"step": {}}


def test_a_design_file_is_read_by_whole_lines_whatever_its_extension(mini):
    repo = repo_of(mini)
    write(repo, "notes/doc.md", "a class of games\nclass Plant:\n    pass\n")
    write(repo, "notes/fig.mmd", "classDiagram\n  class Plant\n")
    write(repo, "notes/k.yaml", "kind: class\nname: nothing\n")
    commit(repo, "design files that hold the word class")
    files = (*FILE_ROWS, *DESIGN_RULES[2:5])
    rows = (kept("notes/doc.md", "class", 2), kept("notes/fig.mmd", "class", 2))
    rows += (kept("notes/k.yaml", "class", 1),)
    doc = small(mini, tables={rl.FILES: files, RECORDS: rows})
    assert rl.kept_hits(doc, repo) == (5, [])
    wrong = small(
        mini, tables={rl.FILES: files, RECORDS: (kept("notes/doc.md", "class", 1), *rows[1:])}
    )
    only(rl.kept_hits(wrong, repo)[1], "the row says 1", "the tree has 2")


def test_the_second_table_is_a_section_of_the_list_and_may_be_empty(mini):
    assert rl.section_problems(small(mini)) == []
    gone = small(mini)
    del gone.sections[RECORDS]
    only(rl.section_problems(gone), f"missing section: {RECORDS}")
    odd = rl.parse(
        list_text(mini).replace(f"## {RECORDS}\n\n| unit |", f"## {RECORDS}\n\n| kept |")
    )
    only(rl.section_problems(odd), RECORDS, "the table header is not")


def test_the_entry_counts_the_hits_of_both_tables(mini, capsys):
    root = repo_of(mini)
    code = (*KEPT_ROWS,)
    rows = (kept("notes/design.md", "step", 1), kept("notes/more.md", "step", 1))
    records_doc(mini)
    text = list_text(
        mini, tables={rl.FILES: (*FILE_ROWS, *DESIGN_RULES[:2]), rl.KEPT: code, RECORDS: rows}
    )
    write(root, "work-packages/WP20-rename-list.md", text)
    assert rl.main(root) == 0
    assert capsys.readouterr().out.strip() == "6 hits, every one a kept row"
    write(
        root,
        "work-packages/WP20-rename-list.md",
        text.replace("| `notes/more.md` | `step` | 1 |", "| `notes/more.md` | `step` | 3 |"),
    )
    assert rl.main(root) == 1
    assert "notes/more.md" in capsys.readouterr().out


# The finished folders: every term of the rename table, in every design file of a listed folder.

NO_FORM_LINE = "\nAvoid-list words with no code form at Q2: `gamify`.\n"


def with_folders(doc: rl.Doc, *folders: str) -> rl.Doc:
    """The list's section 'Kept hits (records)' with a finished-folders list of one path to a line."""
    doc.sections[RECORDS] = [f"- `{folder}`" for folder in folders] + doc.sections[RECORDS]
    return doc


def finished(mini, *folders: str, records: tuple[str, ...] = ()) -> rl.Doc:
    return with_folders(records_doc(mini, records=records), *folders)


BOTH_ROWS = tuple(
    kept(file, term, 1)
    for term in ("step", "plant")
    for file in ("notes/design.md", "notes/more.md")
)


def test_a_folder_on_the_list_needs_a_row_for_every_term_of_the_rename_table(mini):
    problems = rl.kept_hits(finished(mini, "notes"), repo_of(mini))[1]
    only(problems, "step: notes/design.md has 1 lines of it, no row")
    only(problems, "Plant: notes/more.md has 1 lines of it, no row")
    half = finished(mini, "notes", records=(kept("notes/design.md", "step", 1),))
    only(rl.kept_hits(half, repo_of(mini))[1], "step: notes/more.md", "Plant: notes/design.md")


def test_a_word_with_no_code_form_is_a_term_of_a_finished_folder_too(mini):
    repo = repo_of(mini)
    records_doc(mini)
    write(repo, "other/g.md", "gamify the work\n")
    commit(repo, "a design file in another folder that holds a word with no code form")
    files = (*FILE_ROWS, *DESIGN_RULES[:2], "| `other/g.md` | design | design |")
    tables = {rl.FILES: files, RECORDS: BOTH_ROWS}
    doc = rl.parse(list_text(mini, tables=tables, after_table=NO_FORM_LINE))
    assert rl.kept_hits(doc, repo) == (4, [])
    assert rl.kept_hits(with_folders(doc, "notes"), repo) == (4, [])
    listed = with_folders(
        rl.parse(list_text(mini, tables=tables, after_table=NO_FORM_LINE)), "other"
    )
    only(rl.kept_hits(listed, repo)[1], "gamify: other/g.md has 1 lines of it, no row")


def test_a_folder_off_the_list_is_not_checked_for_the_terms_with_no_row(mini):
    assert rl.kept_hits(records_doc(mini), repo_of(mini)) == (0, [])


def test_a_folder_on_the_list_whose_hits_are_all_kept_rows_has_no_problem(mini):
    assert rl.kept_hits(finished(mini, "notes", records=BOTH_ROWS), repo_of(mini)) == (4, [])


def test_an_entry_that_names_no_design_folder_is_found_and_a_duplicate_too(mini):
    both = finished(mini, "notes", "tests", "notes/missing", "spec", records=BOTH_ROWS)
    problems = rl.kept_hits(both, repo_of(mini))[1]
    for entry in ("tests", "notes/missing", "spec"):
        only(problems, f"{entry}: a finished folder holds no design file")
    twice = finished(mini, "notes", "notes", records=BOTH_ROWS)
    only(rl.kept_hits(twice, repo_of(mini))[1], "notes: a finished folder is listed twice")


def test_the_list_is_read_from_the_section_and_no_list_is_an_empty_one(mini):
    records_doc(mini)
    tables = {rl.FILES: (*FILE_ROWS, *DESIGN_RULES[:2])}
    head = f"## {RECORDS}\n\n"
    text = list_text(mini, tables=tables).replace(head, head + "- `notes`\n- `x/y`\n\n")
    only(rl.kept_hits(rl.parse(text), repo_of(mini))[1], "step: notes/design.md", "x/y")
    bare = small(mini, tables=tables)
    assert rl.kept_hits(bare, repo_of(mini)) == (0, [])
    assert rl.finished_folders(bare) == ([], [])
    got = rl.finished_folders(rl.parse(text))
    assert got == (["notes", "x/y"], ["x/y: a finished folder holds no design file"])


AS_SHIPPED = rl.ALL_FOLDERS  # read at import, before any fixture sets the constant for a small list


def test_every_design_folder_must_be_on_the_list_and_the_constant_says_so():
    assert AS_SHIPPED is True


def test_the_default_call_asks_that_every_design_folder_is_listed(mini, monkeypatch):
    monkeypatch.setattr(rl, "ALL_FOLDERS", AS_SHIPPED)
    repo = repo_of(mini)
    plain = records_doc(mini, records=BOTH_ROWS)
    problems = rl.kept_hits(plain, repo)[1]
    only(problems, "notes/design.md: its folder is not on the list of finished folders")
    only(problems, "notes/quiet.md: its folder is not on the list of finished folders")
    assert rl.kept_hits(plain, repo, all_folders=False)[1] == []
    partly = with_folders(records_doc(mini, records=BOTH_ROWS), "notes")
    assert rl.kept_hits(partly, repo) == (4, [])


# Folders are finished one at a time: a row is checked against the tree wherever it is; a hit with no row
# is a fault only in a finished folder (and everywhere once every folder is asked for).


def two_folders(mini, *folders: str, records: tuple[str, ...] = ()) -> rl.Doc:
    """Folder `notes` (two design files that hold `step` and `plant`) and folder `other` (one that holds
    them too); the finished folders are those named."""
    repo = repo_of(mini)
    records_doc(mini)
    if not (repo / "other" / "b.md").exists():
        write(repo, "other/b.md", "a step of the plant\n")
        commit(repo, "a design file of another folder")
    files = (*FILE_ROWS, *DESIGN_RULES[:2], "| `other/b.md` | design | design |")
    return with_folders(small(mini, tables={rl.FILES: files, RECORDS: records}), *folders)


def test_a_hit_with_no_row_in_a_folder_that_is_not_finished_is_no_fault(mini):
    repo = repo_of(mini)
    assert rl.kept_hits(two_folders(mini, records=BOTH_ROWS), repo) == (4, [])
    assert rl.kept_hits(two_folders(mini, "notes", records=BOTH_ROWS), repo) == (4, [])


def test_a_hit_with_no_row_is_a_fault_in_the_finished_folder_only(mini):
    repo = repo_of(mini)
    rows = BOTH_ROWS[:1] + BOTH_ROWS[2:]  # no row for `step` in notes/more.md
    problems = rl.kept_hits(two_folders(mini, "notes", records=rows), repo)[1]
    only(problems, "step: notes/more.md has 1 lines of it, no row")
    assert not any("other/b.md" in p for p in problems)
    both = rl.kept_hits(two_folders(mini, "notes", "other", records=BOTH_ROWS), repo)[1]
    only(both, "step: other/b.md has 1 lines of it, no row", "plant: other/b.md")


def test_a_row_that_differs_from_the_tree_is_a_fault_whether_or_not_its_folder_is_finished(mini):
    repo = repo_of(mini)
    wrong = (kept("other/b.md", "step", 3), *BOTH_ROWS)
    for folders in ((), ("notes",), ("other",)):
        problems = rl.kept_hits(two_folders(mini, *folders, records=wrong), repo)[1]
        only(problems, "step: other/b.md: the row says 3, the tree has 1")


def test_every_design_file_has_its_hits_rowed_once_all_folders_are_asked_for(mini):
    repo = repo_of(mini)
    plain = two_folders(mini, "notes", records=BOTH_ROWS)
    assert rl.kept_hits(plain, repo)[1] == []
    problems = rl.kept_hits(plain, repo, all_folders=True)[1]
    only(problems, "step: other/b.md has 1 lines of it, no row", "other/b.md: its folder is not")


# A design path of the rules is a path at Q2; the search reads it where it is now.


def test_a_design_file_that_was_renamed_is_read_at_its_current_path(mini):
    repo = repo_of(mini)
    assert rl.git(repo, "mv", "notes/design.md", "notes/renamed.md").returncode == 0
    commit(repo, "the design file is renamed")
    quiet = {rl.KEPT: ()}
    bare = with_folders(small(mini, tables=quiet), "notes")
    only(rl.kept_hits(bare, repo)[1], "step: notes/renamed.md has 1 lines of it, no row")
    row = small(mini, tables={RECORDS: (kept("notes/renamed.md", "step", 1),)})
    assert rl.kept_hits(row, repo) == (1, [])
    old = small(mini, tables={RECORDS: (kept("notes/design.md", "step", 1),)})
    only(rl.kept_hits(old, repo)[1], "notes/design.md is not a design file")


def test_a_design_file_that_is_neither_tracked_nor_renamed_is_found(mini):
    repo = repo_of(mini)
    assert rl.git(repo, "rm", "-q", "notes/design.md").returncode == 0
    commit(repo, "the design file is removed")
    only(rl.kept_hits(small(mini), repo)[1], "notes/design.md: a design file that is neither")


def test_a_folder_is_a_path_prefix_with_its_slash(mini):
    repo = repo_of(mini)
    write(repo, "notes2/x.md", "a step of it\n")
    commit(repo, "a design file of a folder named like another")
    rule = "| `notes2/x.md` | design | design |"
    both = with_folders(small(mini, tables={rl.FILES: (*FILE_ROWS, rule)}), "notes")
    problems = rl.kept_hits(both, repo)[1]
    only(problems, "step: notes/design.md has 1 lines of it, no row")
    assert not any("notes2/x.md" in p for p in problems)
    alone = (*FILE_ROWS[:2], *FILE_ROWS[3:], rule)
    doc = with_folders(small(mini, tables={rl.FILES: alone}), "notes")
    only(rl.kept_hits(doc, repo)[1], "notes: a finished folder holds no design file")
    only(rl.kept_hits(doc, repo, all_folders=True)[1], "notes2/x.md: its folder is not on the list")


def test_the_records_rows_are_read_against_no_hits_when_none_are_given(mini):
    doc = small(mini, tables={RECORDS: (kept("notes/design.md", "step", 1),)})
    hits = {"step": {"notes/design.md": 1}}
    only(rl.kept_hit_problems(doc, hits), "notes/design.md has a row, and no hit in the tree")


def test_a_term_with_no_row_is_read_in_every_folder_once_all_folders_are_asked_for(
    mini, monkeypatch
):
    repo = repo_of(mini)
    rows = (kept("notes/design.md", "step", 1), kept("notes/more.md", "step", 1))
    doc = two_folders(mini, "notes", records=rows)
    quiet = rl.kept_hits(doc, repo)[1]
    assert not any("other/b.md" in p for p in quiet if "no row" in p)
    only(
        rl.kept_hits(doc, repo, all_folders=True)[1], "Plant: other/b.md has 1 lines of it, no row"
    )
    monkeypatch.setattr(rl, "ALL_FOLDERS", True)
    only(rl.kept_hits(doc, repo)[1], "Plant: other/b.md has 1 lines of it, no row")


def test_a_design_file_is_missing_and_q2_cannot_be_read_says_so_and_no_more(mini):
    repo = repo_of(mini)
    assert rl.git(repo, "rm", "-q", "notes/design.md").returncode == 0
    commit(repo, "the design file is removed")
    fault = "notes/design.md: a design file that is neither tracked nor renamed"
    hedged = [f"{fault} (Q2 could not be read in this clone)"]
    absent = list_text(mini).replace(mini["q"], "0" * 40)
    assert rl.kept_hits(rl.parse(absent), repo)[1] == hedged
    empty = list_text(mini).replace(mini["q"], "")
    assert rl.kept_hits(rl.parse(empty), repo)[1] == hedged
    assert rl.kept_hits(small(mini), repo)[1] == [fault]


def test_a_design_file_renamed_and_much_changed_is_found_by_rename_detection(tmp_path):
    repo = tmp_path / "moved"
    repo.mkdir()
    assert rl.git(repo, "init", "-q").returncode == 0
    old = "".join(f"line {k} of a design record that is long enough\n" for k in range(10))
    write(repo, "notes/a.md", old)
    write(repo, "notes/b.md", old)
    q = commit(repo, "q2")
    some = "".join(old.splitlines(keepends=True)[:4])  # four of ten lines kept: about 40%
    changed = "".join(f"new text {k} that has nothing to do with it\n" for k in range(6))
    assert rl.git(repo, "mv", "notes/a.md", "notes/a2.md").returncode == 0
    assert rl.git(repo, "mv", "notes/b.md", "notes/b2.md").returncode == 0
    write(repo, "notes/a2.md", some + changed)
    write(repo, "notes/b2.md", "".join(old.splitlines(keepends=True)[:1]) + changed * 2)
    commit(repo, "renamed, and much changed")
    found = rl.git(repo, "diff", "--cached", "-M", "--name-status", q).stdout
    assert not any(line.startswith("R") for line in found.splitlines())  # git's default is 50%
    rows = ("| `notes/a.md` | design | design |", "| `notes/b.md` | design | design |")
    doc = rl.parse(list_text({"q": q}, tables={rl.FILES: rows}))
    fault = "notes/b.md: a design file that is neither tracked nor renamed"
    assert rl.design_files_now(doc, repo) == (["notes/a2.md", "notes/b.md"], [fault])


def test_a_design_file_renamed_at_under_thirty_percent_similarity_stays_in_the_design_set(tmp_path):
    repo = tmp_path / "moved-most"
    repo.mkdir()
    assert rl.git(repo, "init", "-q").returncode == 0
    old = "".join(f"line {k} of a design record that is long enough\n" for k in range(10))
    write(repo, "notes/a.md", old)
    q = commit(repo, "q2")
    kept = "".join(old.splitlines(keepends=True)[:3])  # three of ten lines kept: about 29%
    changed = "".join(f"new text {k} that has nothing to do with it\n" for k in range(8))
    assert rl.git(repo, "mv", "notes/a.md", "notes/a2.md").returncode == 0
    write(repo, "notes/a2.md", kept + changed)
    commit(repo, "renamed, and most of it changed")

    def at(percent: int) -> list[str]:
        return rl.git(
            repo, "diff", "--cached", f"-M{percent}%", "--name-status", q
        ).stdout.splitlines()

    assert not any(line.startswith("R") for line in at(30))  # a rename at 30% is not found
    assert any(line.startswith("R") for line in at(20))  # and at 20% it is
    doc = rl.parse(list_text({"q": q}, tables={rl.FILES: ("| `notes/a.md` | design | design |",)}))
    assert rl.design_files_now(doc, repo) == (["notes/a2.md"], [])


def two_renamed_records(tmp_path, second_kept: bool):
    """A repository whose two design files were renamed; the second keeps only a tenth of its text."""
    repo = tmp_path / "two"
    repo.mkdir()
    assert rl.git(repo, "init", "-q").returncode == 0
    old = "".join(f"line {k} of a design record that is long enough\n" for k in range(10))
    write(repo, "notes/a.md", old)
    write(repo, "notes/b.md", old)
    q = commit(repo, "q2")
    assert rl.git(repo, "mv", "notes/a.md", "notes/a2.md").returncode == 0
    assert rl.git(repo, "mv", "notes/b.md", "notes/b2.md").returncode == 0
    changed = "".join(f"new text {k} that has nothing to do with it\n" for k in range(6))
    write(
        repo,
        "notes/b2.md",
        (old if second_kept else old[:50]) + (changed if not second_kept else ""),
    )
    commit(repo, "renamed")
    rows = ("| `notes/a.md` | design | design |", "| `notes/b.md` | design | design |")
    return repo, rl.parse(list_text({"q": q}, tables={rl.FILES: rows}))


def test_a_design_set_of_the_expected_size_has_no_count_fault(tmp_path):
    repo, doc = two_renamed_records(tmp_path, second_kept=True)
    assert rl.design_files_now(doc, repo, 2) == (["notes/a2.md", "notes/b2.md"], [])


def test_a_rename_that_is_not_found_makes_the_design_set_smaller_than_expected(tmp_path):
    repo, doc = two_renamed_records(tmp_path, second_kept=False)
    now, faults = rl.design_files_now(doc, repo, 2)
    assert now == ["notes/a2.md", "notes/b.md"]
    assert faults[0].startswith("notes/b.md: a design file that is neither tracked nor renamed")
    assert faults[1] == (
        "the design set resolves to 1 tracked files, 2 are expected: a rename was not found, or two files were matched to one path"
    )
    assert len(faults) == 2


def test_two_design_files_matched_to_one_path_make_the_design_set_smaller_than_expected(tmp_path):
    here = {"notes/a2.md", "notes/c.md"}
    assert rl.design_count_problems(["notes/a2.md", "notes/a2.md"], here, 2) == [
        "the design set resolves to 1 tracked files, 2 are expected: a rename was not found, or two files were matched to one path"
    ]
    assert rl.design_count_problems(["notes/a2.md", "notes/c.md"], here, 2) == []


def test_a_design_set_of_another_size_than_expected_is_found(tmp_path):
    repo, doc = two_renamed_records(tmp_path, second_kept=True)
    assert len(rl.design_files_now(doc, repo, 3)[1]) == 1
    assert len(rl.design_files_now(doc, repo, 1)[1]) == 1


def test_the_kept_hits_check_holds_the_design_set_to_the_count_it_is_given(tmp_path, monkeypatch):
    monkeypatch.setattr(rl, "ALL_FOLDERS", False)  # the count is the subject
    repo, doc = two_renamed_records(tmp_path, second_kept=True)
    expected = "the design set resolves to 2 tracked files, 3 are expected: "
    faults = rl.kept_hits(doc, repo, design_count=3)[1]
    assert faults == [expected + "a rename was not found, or two files were matched to one path"]
    assert rl.kept_hits(doc, repo, design_count=2)[1] == []
    assert rl.kept_hits(doc, repo)[1] == []  # no count asked: none held


def test_the_entry_on_this_checkout_holds_the_design_set_to_the_fixed_count(monkeypatch, capsys):
    needs_history()
    x = needs_frozen()
    assert rl.main(at=x) == 0
    monkeypatch.setattr(rl, "DESIGN_FILES", rl.DESIGN_FILES - 1)
    assert rl.main(at=x) == 1
    assert "50 are expected" in capsys.readouterr().out


def test_the_real_design_set_resolves_to_the_fixed_count():
    needs_history()
    assert len(rl.design_files(load())) == rl.DESIGN_FILES
    assert rl.design_files_now(load(), ROOT, rl.DESIGN_FILES, at=needs_frozen())[1] == []


# The search reads a name by its words and a line by its whole words, in any case.


def hits_in(tmp_path: Path, source: str, term: str, name: str = "spec/x.py") -> int:
    """The lines of one planted file that hit `term`."""
    repo = tmp_path / "plant"
    repo.mkdir(parents=True, exist_ok=True)
    assert rl.git(repo, "init", "-q").returncode == 0
    write(repo, name, source)
    commit(repo, "x")
    return rl.tree_hits(repo, [term])[term].get(name, 0)


HIT_CASES = {
    "an upper-case constant": ("LOSSES = 1\n", "losses", 1),
    "a title-case class": ("class Loss:\n    pass\n", "loss", 1),
    "a part of a snake-case name": ("def loss_inputs():\n    pass\n", "loss", 1),
    "a part of a camel-case name": ("x = RawLosses\n", "losses", 1),
    "an upper-case part of a constant": ("SURFACE_CONFTEST = 1\n", "surface", 1),
    "the other part of that constant": ("SURFACE_CONFTEST = 1\n", "conftest", 1),
    "a word in capitals in a comment": ("# the LOSS of it\n", "loss", 1),
    "a word in capitals in a docstring": ('"""LOSS."""\n', "loss", 1),
    "a title-case word in prose": ("# Loss is a number\n", "loss", 1),
    "a multi-word term in a snake name": ("event_log = 1\n", "event log", 1),
    "a multi-word term in a camel name": ("class EventLog:\n    pass\n", "event log", 1),
    "a multi-word term in prose, in capitals": ("# the EVENT LOG\n", "event log", 1),
    "a term written with an underscore": ("# the event log\n", "event_log", 1),
    "a name with a digit between": ("loss2 = 1\nstep7 = 1\n", "loss", 1),
    "a name of a longer run": ("domain_ontology_of_x = 1\n", "domain ontology", 1),
    "a title-case term in a name": ("class ClassDecl:\n    pass\n", "ClassDecl", 1),
    "its words apart in prose": ("# a class decl\n", "ClassDecl", 1),
    "two hits on one line count once": ("loss = Loss(loss_inputs, LOSS)\n", "loss", 1),
    "two lines count twice": ("loss = 1\nLoss = 2\n", "loss", 2),
    # the last word of a term is also read in the forms the identifier check reads
    "the plural of a term": ("steps = 1\n", "step", 1),
    "the plural in a name": ("RawLosses = 1\n", "loss", 1),
    "the plural in capitals": ("LOSSES = 1\n", "loss", 1),
    "the plural in title case": ("# Losses are counted\n", "loss", 1),
    "an inflected form in a snake name": ("steps_taken = 1\n", "step", 1),
    "a multi-word term with a plural last word, snake": ("event_logs = 1\n", "event log", 1),
    "a multi-word term with a plural last word, camel": ("x = EventLogs\n", "event log", 1),
    "a multi-word term with a plural last word, in prose": ("# the event logs\n", "event log", 1),
    "the plural of a word that ends in s": ("classes = 1\n", "class", 1),
    "the plural of a word that ends in ss": ("addresses = 1\n", "address", 1),
    "a plural in a longer snake name": ("def ports_of(x):\n    pass\n", "port", 1),
    "a past form": ("ported = 1\n", "port", 1),
    "a present participle": ("processing = 1\n", "process", 1),
    "a participle of a word that ends in e": ("losing = 1\nlosed = 2\n", "lose", 2),
    "the plural of a word that ends in e": ("instances = 1\n", "instance", 1),
    "a term already in the plural": ("losses = 1\n", "losses", 1),
    "a doubled final consonant before ing": ("stepping = 1\n", "step", 1),
    "a doubled final consonant before ed": ("permitted = 1\n", "permit", 1),
    "a doubled one before ing, in a snake name": (
        "def permitting_roles():\n    pass\n",
        "permit",
        1,
    ),
    "an undoubled form of a word that doubles": ("opened = 1\nvisiting = 2\n", "open", 1),
    "the plural of a word that ends in a consonant and y": ("carries = 1\n", "carry", 1),
    "the plural in a snake name": ("def role_carries():\n    pass\n", "carry", 1),
    "the plural in a capitalised name and in prose": (
        "Carries = 1\n# the carries\n",
        "carry",
        2,
    ),
    "a past form of a word that ends in a consonant and y": ("studied = 1\n", "study", 1),
    "a plural of a multi-word term whose last word ends in y": (
        "# the role carries\n",
        "role carry",
        1,
    ),
    "the plural of a word with a vowel before y": ("plays = 1\n", "play", 1),
    "the plain s of a word that ends in y": ("carrys = 1\n", "carry", 1),
}
NON_HITS = {
    "a longer word": ("glossary = 1\n", "loss"),
    "a past participle of another word": ("lost = 1\n", "loss"),
    "a longer word with the letters inside": ("closure = 1\n", "loss"),
    "an adjective made of the word": ("lossy = 1\n", "loss"),
    "the singular of a plural term": ("loss = 1\n", "losses"),
    "a multi-word term split by a comma": ("# event, log\n", "event log"),
    "an inner word of a multi-word term in the plural": ("events_log = 1\n", "event log"),
    "a word that runs on": ("stepwise = 1\n", "step"),
    "a doubled form of a word that does not double": ("heatted = 1\nparkked = 2\n", "heat"),
    "the words in the other order": ("log_event = 1\n", "event log"),
    "another word that starts with the word": ("portal = 1\nreport = 2\n", "port"),
    "a shorter word that the ies of the stem would make": ("caries = 1\n", "carry"),
    "a word that starts with the stem of a y term": ("carrier = 1\ncarriage = 2\n", "carry"),
    "ies on a word with a vowel before y": ("playies = 1\n", "play"),
    "ies on a word that does not end in y": ("tabies = 1\n", "tab"),
}


@pytest.mark.parametrize(("source", "term", "lines"), HIT_CASES.values(), ids=list(HIT_CASES))
def test_a_term_hits_a_line_by_the_words_of_a_name_and_by_whole_words_in_any_case(
    tmp_path, source, term, lines
):
    assert hits_in(tmp_path, source, term) == lines


@pytest.mark.parametrize(("source", "term"), NON_HITS.values(), ids=list(NON_HITS))
def test_a_longer_word_another_word_and_a_split_term_are_not_hits(tmp_path, source, term):
    assert hits_in(tmp_path, source, term) == 0


# The keyword `class` and the docstring role `:class:` are syntax, not the word: the search blanks them
# (the keyword by its token, the role by its marker) before it reads the line.
SYNTAX_CASES = {
    "the keyword alone": ("class Foo:\n    pass\n", "class", 0, "spec/x.py"),
    "the keyword of a nested class": (
        "def f():\n    class Bias:\n        pass\n",
        "class",
        0,
        "spec/x.py",
    ),
    "the keyword and a word in a comment": (
        "class Foo:  # a class of states\n    pass\n",
        "class",
        1,
        "spec/x.py",
    ),
    "the keyword and a word in a docstring": (
        'class Foo:\n    """A class of states."""\n',
        "class",
        1,
        "spec/x.py",
    ),
    "a docstring line that starts with the word": (
        'X = """\nclass declares the domain\n"""\n',
        "class",
        1,
        "spec/x.py",
    ),
    "the word in a string": ('KIND = "class"\n', "class", 1, "spec/x.py"),
    "the keyword quoted in a string": ('S = "class Foo:\\n    pass"\n', "class", 1, "spec/x.py"),
    "the keyword and a name that holds the word": (
        "class ClassDecl:\n    pass\n",
        "class",
        1,
        "spec/x.py",
    ),
    "a name that holds the word and a word": ("x: ClassVar = 1\n", "class", 1, "spec/x.py"),
    "a dunder name": ("x = type(y).__class__\n", "class", 1, "spec/x.py"),
    "the keyword is no part of a run of words": (
        "class Decl:\n    pass\n",
        "class decl",
        0,
        "spec/x.py",
    ),
    "isinstance and issubclass": (
        "isinstance(x, Foo)\nissubclass(a, b)\n",
        "instance",
        0,
        "spec/x.py",
    ),
    "issubclass is no hit of class": ("issubclass(a, b)\n", "class", 0, "spec/x.py"),
    "a file that does not tokenise is read whole": ("class Foo(:\n", "class", 1, "spec/x.py"),
    "a data file has no keyword": ("class: 1\n", "class", 1, "tests/data.yaml"),
    "the role alone in a docstring": ('"""See :class:`Foo`."""\n', "class", 0, "spec/x.py"),
    "the role and the word on one line": (
        '"""A class of states, see :class:`Foo`."""\n',
        "class",
        1,
        "spec/x.py",
    ),
    "the role with its prefix": ('"""See :py:class:`Foo`."""\n', "class", 0, "spec/x.py"),
    "the role in a comment": ("# see :class:`Foo`\n", "class", 0, "spec/x.py"),
    "the role in a string": ('X = ":class:`Foo`"\n', "class", 0, "spec/x.py"),
    "the role in a data file": ("see: :class:`Foo`\n", "class", 0, "tests/data.yaml"),
    "the role and the keyword": ("class Foo:  # the :class:`Bar`\n", "class", 0, "spec/x.py"),
    "two roles on a line": ("# :class:`A` and :py:class:`B`\n", "class", 0, "spec/x.py"),
    "a role whose target holds the word": ("# :class:`ClassDecl`\n", "class", 1, "spec/x.py"),
    "the role's name in capitals is no role": ("# :CLASS:`Foo`\n", "class", 1, "spec/x.py"),
    "the role's name without a target is the word": (
        "# the :class: role\n",
        "class",
        1,
        "spec/x.py",
    ),
    "another role is read as before": ("# :func:`class_of`\n", "class", 1, "spec/x.py"),
}


@pytest.mark.parametrize(
    ("source", "term", "lines", "name"), SYNTAX_CASES.values(), ids=list(SYNTAX_CASES)
)
def test_the_keyword_and_the_docstring_role_are_syntax_and_the_word_beside_them_is_a_hit(
    tmp_path, source, term, lines, name
):
    assert hits_in(tmp_path, source, term, name) == lines


NAMES = [
    "step",
    "steps",
    "stepped",
    "stepping",
    "stepwise",
    "permit",
    "permitted",
    "permitting",
    "get_permitted_ids",
    "opened",
    "opening",
    "openned",
    "visited",
    "visiting",
    "visitted",
    "heated",
    "heatted",
    "parked",
    "parkked",
    "planned",
    "planning",
    "planet",
    "steps_taken",
    "StepsTaken",
    "STEPS",
    "taken_steps",
    "loss",
    "Loss",
    "LOSS",
    "losses",
    "Losses",
    "LOSSES",
    "RawLosses",
    "lost",
    "lossy",
    "glossary",
    "closure",
    "loss2",
    "event_log",
    "event_logs",
    "EventLog",
    "EventLogs",
    "events_log",
    "log_event",
    "EVENT_LOGS",
    "class",
    "classes",
    "ClassDecl",
    "class_decls",
    "process",
    "processes",
    "processing",
    "address",
    "addresses",
    "lose",
    "loses",
    "losing",
    "losed",
    "port",
    "ports",
    "ported",
    "porting",
    "portal",
    "instance",
    "instances",
    "carry",
    "carries",
    "Carries",
    "CARRIES",
    "role_carries",
    "caries",
    "carrier",
    "carrying",
    "studied",
    "studies",
    "plays",
]
TERMS = [
    "step",
    "permit",
    "plan",
    "open",
    "visit",
    "heat",
    "park",
    "loss",
    "losses",
    "lose",
    "event log",
    "event_log",
    "class",
    "class decl",
    "process",
    "address",
    "port",
    "instance",
    "carry",
    "study",
    "play",
    "role carry",
]


@pytest.mark.parametrize("term", TERMS)
def test_the_search_and_the_identifier_check_read_every_name_alike(term):
    """The two checks share one rule for a name's words and for the forms of a term's last word: fed
    the same names they cannot answer differently."""
    vocab = rl.VOCABULARY
    assert rl.inflects is vocab._inflects
    for name in NAMES:
        assert rl.words(name) == tuple(vocab.name_words(name)), name
        in_check = bool(vocab.terms_in(name, [" ".join(vocab.name_words(term))]))
        assert rl.hits_term(name, rl.words(term)) == in_check, (name, term)


def test_a_hit_is_found_in_a_data_file_of_the_tree_and_not_outside_spec_and_tests(tmp_path):
    assert hits_in(tmp_path, "SURFACE: 1\n", "surface", "tests/data.yaml") == 1
    assert hits_in(tmp_path / "b", "SURFACE: 1\n", "surface", "notes/x.md") == 0


def test_the_row_of_a_term_is_one_row_whatever_the_case_the_tree_spells_it_in(mini):
    repo = repo_of(mini)
    write(repo, "tests/test_s.py", "surface = 1\nSURFACE = 2\nx = 3\n")
    commit(repo, "s")
    hits = rl.tree_hits(repo, ["surface"])
    assert rl.kept_hit_problems(kept_doc(mini, kept("tests/test_s.py", "surface", 2)), hits) == []
    # the row of the upper-case spelling is gone: the lines it held are still the term's, found
    one = kept_doc(mini, kept("tests/test_s.py", "surface", 1))
    only(rl.kept_hit_problems(one, hits), "the row says 1", "the tree has 2")
    # a row spelt in capitals is the same term's row; a second row of the same file is a second row
    caps = kept_doc(mini, kept("tests/test_s.py", "SURFACE", 2))
    assert rl.kept_hit_problems(caps, hits) == []
    both = kept_doc(
        mini, kept("tests/test_s.py", "surface", 1), kept("tests/test_s.py", "SURFACE", 1)
    )
    only(rl.kept_hits(both, repo)[1], "two rows")


def test_a_new_hit_by_a_name_and_a_stale_row_are_each_found_with_the_words_read(mini):
    repo = repo_of(mini)
    write(repo, "tests/test_s.py", "class RawStep:\n    pass\n")
    commit(repo, "s")
    only(
        rl.kept_hits(kept_doc(mini, *KEPT_ROWS), repo)[1],
        "tests/test_s.py has 1 lines of it, no row",
    )
    covered = kept_doc(mini, *KEPT_ROWS, kept("tests/test_s.py", "step", 1))
    assert rl.kept_hits(covered, repo) == (5, [])
    stale = kept_doc(
        mini, *KEPT_ROWS, kept("tests/test_s.py", "step", 1), kept("spec/b.py", "step", 1)
    )
    only(rl.kept_hits(stale, repo)[1], "spec/b.py has a row, and no hit in the tree")


@pytest.mark.parametrize(
    ("term", "stem"),
    [
        (("carry",), ("carr",)),
        (("role", "carry"), ("role", "carr")),
        (("study",), ("stud",)),
        (("play",), ("play",)),
        (("tab",), ("tab",)),
        (("y",), ("y",)),
    ],
)
def test_the_prefilter_stem_drops_the_final_e_and_the_y_of_a_consonant_y_ending(term, stem):
    """The git-grep prefilter must find every line a form can hit: `carries` has no `carry` in it."""
    assert rl.stem(term) == stem


# The totals: every count of the list is a row, recomputed from the list's own tables.

TOTAL_ID_ROWS = (
    re_id("tests/a.py::t_1", "tests/a.py::t_2", "U1"),
    re_id("tests/a.py::t_3", "tests/b.py::t_3", "U1, U2"),
    added("tests/a.py::t_4", "U2"),
)
TOTAL_KEPT = (kept("notes/design.md", "nothing", 1),)
UNIT_COMMIT = "`" + "a" * 40 + "`"
# Counted by hand from the small list below (the rename table has two rows; the files table five; and so on).
MINI_TOTALS = {
    **{f"rename table rows: {k}": 0 for k in rl.KINDS},
    **{f"files rules: {d}": 0 for d in rl.DISPOSITIONS},
    "rename table rows": 2,
    "rename table rows: every sense": 2,
    "calls": 1,
    "files rules": 5,
    "files rules: code": 2,
    "files rules: design": 1,
    "files rules: history": 1,
    "files rules: deferred": 1,
    "census rows": 4,
    "kept rows: code table": 2,
    "kept hits: code table": 4,
    "kept rows: records table": 1,
    "kept hits: records table": 1,
    "kept hits: both tables": 5,
    "test id rows": 3,
    "test id rows: re-id'd": 2,
    "test id rows: added": 1,
    "test id rows: unit U1": 2,
    "test id rows: unit U2": 2,
    "baseline ids": 1,
    "hand-over rows": 4,
    "hand-over closing rows": 4,
    "units": 2,
}
FINAL_SEARCH = "The last run printed `5 hits, every one a kept row`."


def totals_text(counts: dict[str, int], **changed: int) -> tuple[str, ...]:
    return tuple(f"| {k} | {changed.get(k, v)} | a table of the list |" for k, v in counts.items())


def totals_doc(mini, rows: tuple[str, ...], note: str = FINAL_SEARCH) -> rl.Doc:
    list_rows = {rl.CLOSED: closed_rows(mini), rl.TOTALS: rows}
    doc = small(
        mini,
        tables={
            rl.IDS: TOTAL_ID_ROWS,
            rl.KEPT: KEPT_ROWS,
            RECORDS: TOTAL_KEPT,
            rl.UNITS: (
                f"| U1 | {UNIT_COMMIT} | U1 | merge |",
                f"| U2 | {UNIT_COMMIT} | U2 | merge |",
            ),
            **list_rows,
        },
    )
    doc.sections[rl.TOTALS] = [note, "", *doc.sections[rl.TOTALS]]
    return doc


def test_the_totals_are_counted_from_the_tables_of_the_list(mini):
    doc = totals_doc(mini, ())
    assert rl.totals(doc, BASE) == MINI_TOTALS


def test_totals_that_state_every_count_have_no_problem(mini):
    doc = totals_doc(mini, totals_text(MINI_TOTALS))
    assert rl.totals_problems(doc, BASE) == []
    assert rl.section_problems(doc) == []


@pytest.mark.parametrize("count", MINI_TOTALS)
def test_a_wrong_cell_of_the_totals_is_found_for_each_count(mini, count):
    rows = totals_text(MINI_TOTALS, **{count: MINI_TOTALS[count] + 1})
    problems = rl.totals_problems(totals_doc(mini, rows), BASE)
    assert problems == [
        f"{count}: the list says {MINI_TOTALS[count] + 1}, its tables give {MINI_TOTALS[count]}"
    ]


def test_a_total_that_the_list_does_not_state_or_states_twice_or_does_not_count_is_found(mini):
    rows = totals_text(MINI_TOTALS)
    calls = next(r for r in rows if r.startswith("| calls |"))
    without = tuple(r for r in rows if r != calls)
    only(rl.totals_problems(totals_doc(mini, without), BASE), "calls: no row")
    only(rl.totals_problems(totals_doc(mini, (*rows, calls)), BASE), "calls: two rows")
    extra = "| apples | 3 | the orchard |"
    only(rl.totals_problems(totals_doc(mini, (*rows, extra)), BASE), "apples: no such count")


def test_a_totals_row_of_the_wrong_width_or_with_no_number_is_found(mini):
    rows = totals_text(MINI_TOTALS)
    only(rl.totals_problems(totals_doc(mini, ("| calls | 1 |", *rows[1:])), BASE), "3 cells")
    only(
        rl.totals_problems(totals_doc(mini, ("| calls | many | x |", *rows[1:])), BASE),
        "calls: 'many'",
    )


@pytest.mark.parametrize(
    "cell", ["1,4", "14,", ",14", "014", "1,0000", "１", "1１", "1 000", "0,001"]
)
def test_a_count_that_is_not_written_whole_or_in_groups_of_three_is_found(mini, cell):
    rows = totals_text(MINI_TOTALS)
    wrong = tuple(r.replace("| baseline ids | 1 |", f"| baseline ids | {cell} |") for r in rows)
    only(
        rl.totals_problems(totals_doc(mini, wrong), BASE), f"baseline ids: {cell!r} is not a count"
    )


@pytest.mark.parametrize("cell", ["0", "1", "999", "1,000", "12,345", "1234567"])
def test_a_count_written_whole_or_in_groups_of_three_is_read(cell):
    assert rl.count_of(cell) == int(cell.replace(",", ""))


def test_a_table_the_counts_read_that_changes_makes_its_total_wrong(mini):
    doc = totals_doc(mini, totals_text(MINI_TOTALS))
    for section, count in (
        (rl.TABLE, "rename table rows"),
        (rl.CALLS, "calls"),
        (rl.FILES, "files rules"),
    ):
        lines = doc.sections[section]
        last = max(i for i, line in enumerate(lines) if line.startswith("|"))
        cut = rl.Doc(doc.header, {**doc.sections, section: [*lines[:last], *lines[last + 1 :]]})
        only(rl.totals_problems(cut, BASE), f"{count}: the list says")
    only(rl.totals_problems(doc, [*BASE, "tests/a.py::t_9"]), "baseline ids: the list says 1")


def test_the_final_search_the_note_quotes_is_the_kept_hits_of_the_list(mini):
    rows = totals_text(MINI_TOTALS)
    wrong = "The last run printed `6,312 hits, every one a kept row`."
    only(
        rl.totals_problems(totals_doc(mini, rows, wrong), BASE), "6312 hits, but the tables hold 5"
    )
    only(rl.totals_problems(totals_doc(mini, rows, "no search"), BASE), "the final search")


def test_the_functional_glossary_names_what_an_actuated_write_does_an_actuated_change():
    """What an actuated write does to the world is its `actuated change` (id `actuated-change`, symbol delta), and the
    glossary has no term of the retired name."""
    from functional import glossary

    terms = {t["id"]: t for t in glossary.load()["terms"]}
    assert terms["actuated-change"]["term"] == "actuated change"
    assert terms["actuated-change"]["symbol"] == r"\delta_{a,p}"
    assert "write-effect" not in terms
    assert "actuation effect" not in {t["term"] for t in terms.values()}


# --- the freeze: the checks that read the tree read the frozen commit through git ----------------
# Each check below is made green and red at the commit it is given, and a later commit moves none of them.


def test_the_saved_final_ids_equal_a_collection_exactly_and_in_order():
    saved = ["tests/a.py::test_one", "tests/a.py::test_two", "tests/b.py::test_one"]
    assert rl.final_ids_problems(saved, tuple(saved)) == []
    only(
        rl.final_ids_problems(saved[:2], tuple(saved)),
        "collected at the frozen commit, not saved: tests/b.py::test_one",
    )
    only(
        rl.final_ids_problems(saved, tuple(saved[:2])),
        "saved, not collected at the frozen commit: tests/b.py::test_one",
    )
    only(rl.final_ids_problems(saved, (saved[1], saved[0], saved[2])), "order or in count")
    only(rl.final_ids_problems([*saved, saved[0]], tuple(saved)), "order or in count")


def test_the_collection_of_the_frozen_commit_runs_only_while_the_toolchain_files_are_unchanged(
    mini,
):
    repo, q = repo_of(mini), mini["later"]
    write(repo, "uv.lock", "locked\n")
    x = commit(repo, "the toolchain at the frozen commit")
    needs_same_toolchain(repo, x)  # the head is the commit: it runs
    write(repo, "notes/later.md", "an edit that is no toolchain file\n")
    commit(repo, "a later edit")
    needs_same_toolchain(repo, x)  # it still runs
    write(repo, "uv.lock", "locked again\n")
    commit(repo, "the lock changes")
    with pytest.raises(
        pytest.skip.Exception, match=f"toolchain has changed since the frozen commit {x}"
    ):
        needs_same_toolchain(repo, x)
    write(repo, ".python-version", "3.13\n")
    commit(repo, "and a file that the commit lacks")
    with pytest.raises(pytest.skip.Exception, match="the saved ids are the frozen fact"):
        needs_same_toolchain(repo, q)  # a file that one commit lacks and the other has is a change


def test_a_clone_without_the_frozen_commit_skips_and_says_so(monkeypatch):
    monkeypatch.setattr(sys.modules[__name__], "FROZEN", "1" * 40)
    with pytest.raises(
        pytest.skip.Exception, match=f"this clone lacks the frozen commit {'1' * 40}"
    ):
        needs_frozen()


def test_the_hits_are_read_at_the_commit_given_and_a_later_edit_does_not_move_them(mini):
    repo, x = repo_of(mini), mini["later"]
    source = (repo / "spec" / "a.py").read_text(encoding="utf-8")
    write(repo, "spec/a.py", source + source)
    commit(repo, "a later edit that doubles the file")
    assert rl.tree_hits(repo, ["return"], at=x) == {"return": {"spec/a.py": 1}}
    assert rl.tree_hits(repo, ["return"]) == {"return": {"spec/a.py": 2}}


def test_the_keyword_is_blanked_by_the_file_as_it_was_at_the_commit_given(mini):
    repo, x = repo_of(mini), mini["later"]
    write(repo, "spec/a.py", "a = 1\n" * 4 + f"# the {KEYWORD} of things\n")
    commit(repo, "the keyword's line is now a comment that holds the word")
    assert rl.tree_hits(repo, [KEYWORD], at=x) == {KEYWORD: {}}
    assert rl.tree_hits(repo, [KEYWORD]) == {KEYWORD: {"spec/a.py": 1}}


def test_the_design_set_is_read_at_the_commit_given_and_a_later_move_or_removal_does_not_move_it(
    mini,
):
    repo, x = repo_of(mini), mini["later"]
    doc = small(mini, tables={rl.FILES: FILE_ROWS})
    assert rl.design_files_now(doc, repo, 1, at=x) == (["notes/design.md"], [])
    assert rl.git(repo, "mv", "notes/design.md", "notes/moved.md").returncode == 0
    commit(repo, "the design file moved")
    assert rl.design_files_now(doc, repo, 1, at=x) == (["notes/design.md"], [])
    assert rl.design_files_now(doc, repo, 1) == (["notes/moved.md"], [])
    assert rl.git(repo, "rm", "-q", "notes/moved.md").returncode == 0
    commit(repo, "and removed")
    assert rl.design_files_now(doc, repo, 1, at=x) == (["notes/design.md"], [])
    assert rl.design_files_now(doc, repo, 1)[1]  # the live tree has lost it
    absent = (*FILE_ROWS, "| `notes/absent.md` | design | design |")
    faults = rl.design_files_now(small(mini, tables={rl.FILES: absent}), repo, 2, at=x)[1]
    only(faults, "notes/absent.md: a design file that is neither tracked nor renamed")


def test_a_rename_before_the_commit_given_is_followed_there_whatever_comes_after(tmp_path):
    repo, doc = two_renamed_records(tmp_path, second_kept=True)
    x = rl.git(repo, "rev-parse", "HEAD").stdout.strip()
    assert rl.git(repo, "mv", "notes/a2.md", "notes/a3.md").returncode == 0
    commit(repo, "moved again")
    assert rl.design_files_now(doc, repo, 2, at=x) == (["notes/a2.md", "notes/b2.md"], [])
    assert rl.design_files_now(doc, repo, 2) == (["notes/a3.md", "notes/b2.md"], [])


def test_the_kept_hits_are_the_tree_at_the_commit_given_and_a_later_edit_does_not_turn_them_red(
    mini,
):
    repo, x = repo_of(mini), mini["later"]
    doc = kept_doc(mini, *KEPT_ROWS)
    assert rl.kept_hits(doc, repo, at=x) == (4, [])
    source = (repo / "tests" / "test_a.py").read_text(encoding="utf-8")
    write(repo, "tests/test_a.py", source + source)
    commit(repo, "a later edit that doubles a test file")
    only(
        rl.kept_hits(doc, repo)[1], "the row says 3", "the tree has 6"
    )  # the live tree has moved on
    assert rl.kept_hits(doc, repo, at=x) == (4, [])
    only(rl.kept_hits(kept_doc(mini, KEPT_ROWS[0]), repo, at=x)[1], "tests/test_a.py", "no row")
    wrong = kept_doc(mini, KEPT_ROWS[0], KEPT_ROWS[1].replace(" 3 ", " 4 "))
    only(rl.kept_hits(wrong, repo, at=x)[1], "the row says 4", "the tree has 3")
    assert rl.git(repo, "rm", "-q", "notes/design.md").returncode == 0
    commit(repo, "and the design file removed")
    assert rl.kept_hits(doc, repo, design_count=1, at=x) == (4, [])
    only(
        rl.kept_hits(doc, repo, design_count=1)[1], "notes/design.md: a design file that is neither"
    )


def test_the_entry_reads_the_commit_it_is_given(mini, capsys):
    repo = repo_of(mini)
    write(repo, "work-packages/WP20-rename-list.md", list_text(mini, tables={rl.KEPT: KEPT_ROWS}))
    x = commit(repo, "the list")
    source = (repo / "tests" / "test_a.py").read_text(encoding="utf-8")
    write(repo, "tests/test_a.py", source + source)
    commit(repo, "a later edit that doubles a test file")
    assert rl.main(repo, at=x) == 0
    assert capsys.readouterr().out.strip() == "4 hits, every one a kept row"
    assert rl.main(repo) == 1


def test_the_names_a_hand_over_row_gives_are_read_at_the_frozen_commit_and_not_in_the_checkout(
    mini,
):
    repo, x = repo_of(mini), mini["later"]
    doc = closed_doc(mini, *closed_rows(mini, A_TEST, x))
    assert rl.closing_problems(doc, repo, at=x) == []
    write(repo, "tests/test_a.py", "def test_renamed_later():\n    pass\n")
    head = commit(repo, "the named test is renamed")
    assert rl.closing_problems(doc, repo, head, at=x) == []  # the later rename turns nothing red
    only(
        rl.closing_problems(doc, repo, head), "is not defined in tests/test_a.py"
    )  # the checkout read
    only(rl.closing_problems(doc, repo, head, at=head), "is not defined in tests/test_a.py at")


def test_the_commit_of_a_hand_over_row_is_an_ancestor_of_the_frozen_commit_not_of_the_head(mini):
    repo, x = repo_of(mini), mini["later"]
    doc = closed_doc(mini, *closed_rows(mini, A_TEST, x))
    config = ("-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false")
    assert rl.git(repo, "checkout", "-q", "-b", "squashed", mini["q"]).returncode == 0
    assert rl.git(repo, *config, "merge", "--squash", "-q", x).returncode == 0
    squash = commit(repo, "the squash of the line: the head holds no row commit in its history")
    only(rl.closing_problems(doc, repo, squash), f"{x} is not an ancestor of {squash}")
    assert rl.closing_problems(doc, repo, squash, at=x) == []
    other = closed_doc(mini, *closed_rows(mini, A_TEST, squash))
    only(rl.closing_problems(other, repo, squash, at=x), f"{squash} is not an ancestor of {x}")


def test_a_name_the_frozen_commit_does_not_hold_is_found_though_the_row_commit_holds_it(mini):
    repo = repo_of(mini)
    write(repo, "tests/test_a.py", "def test_renamed():\n    pass\n")
    x = commit(repo, "renamed before the frozen commit")
    doc = closed_doc(mini, *closed_rows(mini, A_TEST, mini["q"]))  # the row's commit still holds it
    only(
        rl.closing_problems(doc, repo, x, at=x),
        f"{BASE[0].split('::')[1]} is not defined in tests/test_a.py at",
    )
    assert (
        rl.closing_problems(doc, repo, x, at=mini["later"]) == []
    )  # a frozen commit that holds it


def test_the_ids_of_the_frozen_commit_are_a_total_when_they_are_given(mini):
    final = [*BASE, "tests/test_a.py::test_two"]
    name = "test ids at the frozen commit"
    doc = totals_doc(mini, totals_text({**MINI_TOTALS, name: 2}))
    assert rl.totals_problems(doc, BASE, final) == []
    wrong = totals_doc(mini, totals_text({**MINI_TOTALS, name: 2}, **{name: 3}))
    only(rl.totals_problems(wrong, BASE, final), f"{name}: the list says 3, its tables give 2")
    only(
        rl.totals_problems(totals_doc(mini, totals_text(MINI_TOTALS)), BASE, final),
        f"{name}: no row",
    )
    only(rl.totals_problems(doc, BASE), f"{name}: no such count")  # no ids given: nothing to match


def test_the_units_are_read_from_the_frozen_commit_whatever_comes_after(chain):
    """A later commit, the merge of the line into another branch and a squash change what the head's first-parent
    line holds; the line of the frozen commit (a fixed point of the unit line) is the same in each."""
    repo, x = repo_of(chain), chain["B"]
    doc = chained(chain)
    config = ("-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false")
    write(repo, "later.txt", "a later commit\n")
    commit(repo, "a later commit")
    assert rl.unit_problems(doc, repo, x) == []
    for shape in ("merge", "squash"):
        assert rl.git(repo, "checkout", "-q", "-b", shape, chain["q"]).returncode == 0
        write(repo, f"{shape}.txt", "the receiving branch\n")
        commit(repo, "a commit of the receiving branch")
        if shape == "merge":
            made = rl.git(repo, *config, "merge", "--no-ff", "-q", "-m", "the merge", x)
        else:
            made = rl.git(repo, *config, "merge", "--squash", "-q", x)
            commit(repo, "the squash of the units")
        assert made.returncode == 0, made.stderr
        only(
            rl.unit_problems(doc, repo), "is not on the first-parent line of HEAD"
        )  # the head's line
        assert rl.unit_problems(doc, repo, x) == []  # the frozen line
    assert rl.unit_problems(doc, repo, x) == []


def test_a_row_deleted_or_naming_an_own_commit_is_found_at_the_frozen_commit(chain):
    repo, x = repo_of(chain), chain["B"]
    only(rl.unit_problems(chained(chain, units=unit_rows_of(chain, "B")), repo, x), "A: the merge")
    own = f"| B | `{chain['q']}` | B | fast-forward |"
    only(
        rl.unit_problems(chained(chain, units=(unit_rows_of(chain, "A")[0], own)), repo, x),
        "B: ",
        "is not on the first-parent line",
    )
