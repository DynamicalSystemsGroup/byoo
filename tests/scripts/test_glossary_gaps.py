"""R-6 (WP20, D-5): every replacement name of the rename table has a home in a glossary or a row in the proposals note.

The rename table (work-packages/WP20-rename-list.md) gives each retired or avoided word one or more replacement
names. A replacement name has a home when the approved glossary's text (its sections 1 to 7) uses it, when the
functional or logical glossary defines it (a term, an aka or an id), or when the proposals note
(work-packages/WP20-glossary-proposals.md) has a row in 'Words without an entry' that says why none is needed.
Each such row names a replacement name that has no other home, and the note has an entry, in the approved
glossary's form, for each word it proposes. `binding` is defined in the functional glossary, `adapter` and
`game declaration` in the logical one, and the noun `resolution` in the functional one.

The checks are functions of texts, so that the plants at the end run them on small data and show that each fails on
the fault it is for. The real tests read the live files. R0's functions (`rename_list_checks`) are imported and
never edited.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import rename_list_checks as rc
from functional import glossary as fg
from logical import glossary as lg

ROOT = Path(__file__).resolve().parents[2]
LIST = ROOT / "work-packages" / "WP20-rename-list.md"
APPROVED = ROOT / "notes" / "mission-2" / "glossary-draft.md"
PROPOSALS = ROOT / "work-packages" / "WP20-glossary-proposals.md"
FRAME = ROOT / "notes" / "mission-2" / "glossary-frame.md"

NO_ENTRY = "## 6. Words without an entry"
ENTRIES = ("binding", "tier", "measurement", "adapter", "resolution")
GAPS = {"same", "narrower", "broader", "defined"}


def replacement_names(list_text: str) -> list[str]:
    """The replacement names of the rename table's New cells, each once, in the order of the table."""
    doc = rc.parse(list_text)
    seen: dict[str, None] = {}
    for cells in rc.table_rows(doc.sections.get(rc.TABLE, [])):
        for name in rc.new_names(cells[1]) if len(cells) > 1 else []:
            seen.setdefault(name, None)
    return list(seen)


def approved_uses(approved_text: str, name: str) -> bool:
    """Whether a line of the approved glossary before its section 8 uses the name (whole words, inflected last)."""
    wanted = rc.words(name.replace("_", " "))
    return any(rc.hits_term(line, wanted) for line in approved_text.split("## 8. Words to avoid", 1)[0].splitlines())


def records_names(functional: dict, logical: dict) -> set[str]:
    """Every name the two records' glossaries bind: terms, ids and akas, in one spelling."""
    names = set(lg.functional_names(functional))
    for term in logical["terms"]:
        names |= {lg.norm(n) for n in (term["term"], term["id"], *term["aka"])}
    return names


def no_entry_rows(proposals_text: str) -> dict[str, str]:
    """The names of each row of 'Words without an entry' (the backticked names of its first cell), with the reason."""
    if NO_ENTRY not in proposals_text:
        return {}
    body = proposals_text.split(NO_ENTRY, 1)[1].split("\n## ", 1)[0]
    rows: dict[str, str] = {}
    for cells in rc.table_rows(body.splitlines()):
        for name in rc.ticked(cells[0]):
            rows[name] = cells[1] if len(cells) > 1 else ""
    return rows


def homeless(names: list[str], approved_text: str, records: set[str], rows: dict[str, str]) -> list[str]:
    """The replacement names with no home: not in the approved text, not a records' name, and with no row."""
    return [
        n
        for n in names
        if not approved_uses(approved_text, n)
        and lg.norm(n.replace("_", " ")) not in records
        and not rows.get(n, "").strip()
    ]


def stale_rows(names: list[str], approved_text: str, records: set[str], rows: dict[str, str]) -> list[str]:
    """The rows that name a word that is no replacement name, or one that has a home already."""
    return [
        n
        for n in rows
        if n not in names or approved_uses(approved_text, n) or lg.norm(n.replace("_", " ")) in records
    ]


def entry_problems(proposals_text: str) -> list[str]:
    """What is missing from the entries: a heading, the row in the glossary's form, its aka and overlaps, the evidence and the choice."""
    problems = []
    for word in ENTRIES:
        match = re.search(rf"^## \d+\. {word}\n(.*?)(?=^## |\Z)", proposals_text, flags=re.M | re.S)
        if match is None:
            problems.append(f"{word}: no section")
            continue
        body = match[1]
        rows = [c for c in rc.table_rows(body.splitlines()) if c[0] == f"**{word}**"]
        if len(rows) != 1 or len(rows[0]) != 4 or rows[0][3] not in GAPS or not rows[0][1] or not rows[0][2]:
            problems.append(f"{word}: no row of the glossary's form (word, everyday sense, byoo's sense, gap)")
        for label in ("aka: ", "overlaps: ", "Evidence. ", "Choice. "):
            if not re.search(rf"^{re.escape(label)}\S", body, flags=re.M):
                problems.append(f"{word}: no '{label.strip()}' paragraph")
    return problems


@pytest.fixture(scope="module")
def names() -> list[str]:
    return replacement_names(LIST.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def approved() -> str:
    return APPROVED.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def records() -> set[str]:
    return records_names(fg.load(), lg.load())


@pytest.fixture(scope="module")
def rows() -> dict[str, str]:
    return no_entry_rows(PROPOSALS.read_text(encoding="utf-8"))


def test_the_rename_table_has_replacement_names(names):
    assert len(names) > 40 and "adapter" in names and "game_declaration" in names


def test_every_replacement_name_has_a_home(names, approved, records, rows):
    assert homeless(names, approved, records, rows) == []


def test_every_row_without_an_entry_names_a_replacement_name_with_no_other_home(names, approved, records, rows):
    assert rows
    assert stale_rows(names, approved, records, rows) == []


def test_binding_adapter_game_declaration_and_resolution_are_defined(records):
    functional, logical = lg.functional_names(fg.load()), {
        lg.norm(n) for t in lg.load()["terms"] for n in (t["term"], *t["aka"])
    }
    assert "binding" in functional and "resolution" in functional
    assert "adapter" in logical and "game declaration" in logical and "bind" in logical
    assert {"binding", "resolution", "adapter", "game declaration"} <= records


def test_the_note_has_an_entry_in_the_glossarys_form_for_each_word_it_proposes():
    assert entry_problems(PROPOSALS.read_text(encoding="utf-8")) == []


def test_the_derived_noun_cell_of_the_frame_is_where_the_note_says():
    note = PROPOSALS.read_text(encoding="utf-8").split("## 7. Derived nouns", 1)[1]
    assert "glossary-frame.md" in note and "line 58" in note
    assert "optimisation" in FRAME.read_text(encoding="utf-8").splitlines()[57]


# ---- plants: each check fails on the fault it is for --------------------------------------------------------

APPROVED_SMALL = "## 4. Between\n| **hookup** | a connection | How a game reaches outside itself | narrower |\n## 8. Words to avoid\nx\n"
LIST_SMALL = (
    "# L\n\n## Rename table\n\n| Old | New | Glossary row | Kind | Kept senses | Call |\n|---|---|---|---|---|---|\n"
    "| `step` | `resolve` | r | every sense | - | - |\n| `surface` | `adapter`; `hookup` | r | every sense | - | - |\n"
)
PROPOSAL_SMALL = (
    "## 6. Words without an entry\n\n| Names | Why |\n|---|---|\n| `adapter` | ordinary English |\n\n## 7. Derived nouns\n"
)


def test_a_replacement_name_with_no_home_is_reported():
    names = replacement_names(LIST_SMALL)
    assert names == ["resolve", "adapter", "hookup"]
    assert homeless(names, APPROVED_SMALL, set(), {}) == ["resolve", "adapter"]
    assert homeless(names, APPROVED_SMALL, {"adapter", "resolve"}, {}) == []
    assert homeless(names, APPROVED_SMALL, set(), no_entry_rows(PROPOSAL_SMALL)) == ["resolve"]


def test_a_row_for_a_word_that_has_a_home_or_is_no_replacement_name_is_reported():
    rows = no_entry_rows(PROPOSAL_SMALL)
    names = ["resolve", "adapter", "hookup"]
    assert stale_rows(names, APPROVED_SMALL, set(), rows) == []
    assert stale_rows(names, APPROVED_SMALL, {"adapter"}, rows) == ["adapter"]
    assert stale_rows(["hookup"], APPROVED_SMALL, set(), rows) == ["adapter"]
    assert stale_rows(["hookup", "adapter"], APPROVED_SMALL, set(), {"hookup": "x"}) == ["hookup"]
    assert no_entry_rows("no such section") == {}


def test_a_row_with_no_reason_does_not_count():
    rows = no_entry_rows(PROPOSAL_SMALL.replace("ordinary English", " "))
    assert homeless(["adapter"], APPROVED_SMALL, set(), rows) == ["adapter"]


def test_an_entry_that_lacks_its_parts_is_reported():
    text = PROPOSALS.read_text(encoding="utf-8")
    assert entry_problems(text) == []
    assert entry_problems(text.replace("## 5. resolution", "## 5. resolve")) == ["resolution: no section"]
    assert any("no row" in p for p in entry_problems(text.replace("| **tier** |", "| tier |")))
    assert any("no row" in p for p in entry_problems(text.replace("| defined |", "| strange |")))
    for label in ("aka: ", "overlaps: ", "Evidence. ", "Choice. "):
        assert any(label.strip() in p for p in entry_problems(text.replace("\n" + label, "\nx " + label, 1)))
