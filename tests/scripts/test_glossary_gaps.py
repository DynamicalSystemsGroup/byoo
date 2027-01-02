"""Every replacement name of the rename table has a home in a glossary or a row in the proposals note.

The rename table (work-packages/WP20-rename-list.md) gives each retired or avoided word one or more replacement
names. A replacement name has a home when the approved glossary's text (its sections 1 to 7) uses it, when the
functional or logical glossary defines it (a term, an aka or an id), or when the proposals note
(work-packages/WP20-glossary-proposals.md) has a row in 'Words without an entry' that says why none is needed.
Each such row names a replacement name that has no other home, and the note has an entry, in the approved
glossary's form, for each word it proposes. `binding` is defined in the functional glossary, `adapter` and
`game declaration` in the logical one, and the noun `resolution` in the functional one.

The checks are in `glossary_gaps.py`, functions of texts, so that the cases at the end run them on small data and show
that each fails on the fault it is for. The real tests read the live files.
"""

from __future__ import annotations

import pytest
from functional import glossary as fg
from glossary_gaps import (
    APPROVED,
    FRAME,
    LIST,
    PROPOSALS,
    entry_problems,
    homeless,
    no_entry_rows,
    reason_problems,
    records_names,
    replacement_names,
    section_text,
    stale_rows,
)
from logical import glossary as lg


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


def test_every_row_without_an_entry_names_a_replacement_name_with_no_other_home(
    names, approved, records, rows
):
    assert rows
    assert stale_rows(names, approved, records, rows) == []


def test_binding_adapter_game_declaration_and_resolution_are_defined(records):
    functional, logical = (
        lg.functional_names(fg.load()),
        {lg.norm(n) for t in lg.load()["terms"] for n in (t["term"], *t["aka"])},
    )
    assert "binding" in functional and "resolution" in functional
    assert "adapter" in logical and "game declaration" in logical and "bind" in logical
    assert {"binding", "resolution", "adapter", "game declaration"} <= records


def test_the_note_has_an_entry_in_the_glossarys_form_for_each_word_it_proposes(approved, records):
    assert entry_problems(PROPOSALS.read_text(encoding="utf-8"), approved, records) == []


def test_each_reason_without_an_entry_cites_only_what_exists(approved, records, rows):
    assert reason_problems(rows, approved, records) == []


def test_the_derived_noun_cell_of_the_frame_is_where_the_note_says():
    note = section_text(PROPOSALS.read_text(encoding="utf-8"), "Derived nouns")
    assert "glossary-frame.md" in note and "line 58" in note and "kept" in note
    assert "optimisation" in FRAME.read_text(encoding="utf-8").splitlines()[57]


# ---- faults: each check fails on the fault it is for --------------------------------------------------------

APPROVED_SMALL = "## 4. Between\n| **hookup** | a connection | How a game reaches outside itself | narrower |\n## 8. Words to avoid\nx\n"
LIST_SMALL = (
    "# L\n\n## Rename table\n\n| Old | New | Glossary row | Kind | Kept senses | Call |\n|---|---|---|---|---|---|\n"
    "| `step` | `resolve` | r | every sense | - | - |\n| `surface` | `adapter`; `hookup` | r | every sense | - | - |\n"
)
PROPOSAL_SMALL = "## 6. Words without an entry\n\n| Names | Why |\n|---|---|\n| `adapter` | ordinary English |\n\n## 7. Derived nouns\n"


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


def test_an_entry_that_lacks_its_parts_is_reported(approved, records):
    text = PROPOSALS.read_text(encoding="utf-8")
    assert entry_problems(text, approved, records) == []
    renamed = entry_problems(text.replace("## 5. resolution", "## 5. resolve"), approved, records)
    assert "resolution: no section" in renamed and any(
        p.startswith("resolve: no row") for p in renamed
    )
    assert any(
        "no row" in p
        for p in entry_problems(text.replace("| **tier** |", "| tier |"), approved, records)
    )
    assert any(
        "no row" in p
        for p in entry_problems(text.replace("| defined |", "| strange |"), approved, records)
    )
    for label in ("aka: ", "overlaps: ", "Evidence. ", "Choice. "):
        assert any(
            label.strip() in p
            for p in entry_problems(
                text.replace("\n" + label, "\nx " + label, 1), approved, records
            )
        )
    assert any(
        "lean" in p
        for p in entry_problems(
            text.replace("Lean: (a), because the word is already", "The word is already", 1),
            approved,
            records,
        )
    )


def test_a_lean_with_no_reason_is_refused(approved, records):
    text = PROPOSALS.read_text(encoding="utf-8")
    head, found, tail = text.partition("Lean: (a), because the word")
    assert found
    rest = tail[tail.index("\n\n") :]  # the Choice of `binding` ends at its paragraph
    assert entry_problems(text, approved, records) == []
    for weaker in ("Lean: (a).", "Lean: (a), x.", "Lean: (a), because it is."):
        got = entry_problems(head + weaker + rest, approved, records)
        assert got == ["binding: the Choice does not end with its lean and a reason"], weaker


def test_the_sections_are_found_by_their_titles_not_their_numbers(approved, records):
    text = PROPOSALS.read_text(encoding="utf-8")
    sixth = (
        "## 6. gizmo\n\n| Word | Everyday sense | byoo's sense | Gap |\n|---|---|---|---|\n"
        "| **gizmo** | a device | A thing. | narrower |\n\naka: slot.\n\noverlaps: slot.\n\n"
        "Evidence. None.\n\nChoice. (a) Add it. Lean: (a), because a gizmo is always wanted here.\n\n"
    )
    moved = text.replace("## 6. Words without an entry", sixth + "## 7. Words without an entry")
    moved = moved.replace("## 7. Derived nouns", "## 8. Derived nouns")
    assert entry_problems(moved, approved, records) == []
    assert no_entry_rows(moved) == no_entry_rows(text) and no_entry_rows(text)
    assert "glossary-frame.md" in section_text(moved, "Derived nouns")
    assert section_text(moved, "No such title") == ""


def test_a_sixth_entry_is_read_too_and_a_name_that_no_glossary_has_is_refused(approved, records):
    text = PROPOSALS.read_text(encoding="utf-8")
    sixth = (
        "## 6. gizmo\n\n| Word | Everyday sense | byoo's sense | Gap |\n|---|---|---|---|\n"
        "| **gizmo** | a device | A thing. | narrower |\n\naka: slot.\n\noverlaps: slot.\n\nEvidence. None.\n\n"
    )
    altered = text.replace("## 6. Words without an entry", sixth + "## 7. Words without an entry")
    assert entry_problems(altered, approved, records) == ["gizmo: no 'Choice.' paragraph"]
    altered = text.replace("overlaps: slot (a function", "overlaps: slot kind (a function")
    assert entry_problems(altered, approved, records) == [
        "tier: overlaps names 'slot kind', which is in no glossary"
    ]
    altered = text.replace("aka: bind (", "aka: zzzz (", 1)
    assert entry_problems(altered, approved, records) == [
        "binding: aka names 'zzzz', which is in no glossary"
    ]
    assert (
        entry_problems(text.replace("aka: bind (", "aka: zzzz (new; ", 1), approved, records) == []
    )


def test_a_reason_that_cites_what_does_not_exist_is_refused(approved, records, rows):
    def cited(name: str, reason: str) -> list[str]:
        return reason_problems({**rows, name: reason}, approved, records)

    assert (
        cited("x", "ordinary English, as section 9's `finding` row says: the word is plain here")
        == []
    )
    assert cited("x", "short") == ["x: the reason is no sentence"]
    assert cited(
        "x", "the glossary's *potential game* entry says what the analysis reads, always"
    ) == ["x: *potential game* is not an entry of the approved glossary"]
    assert (
        cited("x", "the glossary's *potential* entry says what the analysis reads, as ever") == []
    )
    assert cited(
        "x", "see section 12 of the approved glossary, which says nothing of it at all"
    ) == ["x: the approved glossary has no section 12"]
    assert cited(
        "x", "section 8's `zzz` row names it, and so the word is only ordinary English"
    ) == ["x: section 8 has no row 'zzz'"]
    assert cited(
        "x", 'the glossary says "a fault nobody named", which is only ordinary English'
    ) == ["x: the approved glossary does not say 'a fault nobody named'"]


def test_analysis_inside_the_continuous_analysis_entry_name_leaves_its_row_open():
    approved = (
        "## 5. S\n\n| **continuous analysis (CA)** | (none) | Watching the game | defined |\n"
    )
    rows = {"analysis": "open"}
    assert stale_rows(["analysis"], approved, set(), rows) == []


def test_analysis_used_elsewhere_in_the_approved_text_makes_its_row_stale():
    entry = "| **continuous analysis (CA)** | (none) | Watching the game | defined |\n"
    elsewhere = "| **measure** | y | Analysis of the state | narrower |\n"
    rows = {"analysis": "open"}
    approved = "## 5. S\n\n" + entry + elsewhere
    assert stale_rows(["analysis"], approved, set(), rows) == ["analysis"]
    body = "| **continuous analysis (CA)** | (none) | Does analysis of play | defined |\n"
    assert stale_rows(["analysis"], "## 5. S\n\n" + body, set(), rows) == ["analysis"]


def test_another_entry_naming_continuous_analysis_leaves_the_row_open():
    approved = "## 5. S\n\n| **continuous publication (CP)** | (none) | What continuous analysis finds | defined |\n"
    assert stale_rows(["analysis"], approved, set(), {"analysis": "open"}) == []
