"""The checks behind R-6 (WP20, D-5), as functions of texts: the replacement names of the rename table, where each
has a home (the approved glossary's text, a records' glossary, or a row of 'Words without an entry' in the proposals
note), and the form of the note's entries.

They sit apart from `test_glossary_gaps.py` because they read R0's `rename_list_checks`, which holds caches that only one
test file may import (`tests/test_no_state_at_import.py`): this helper holds none, and R0's file is imported, never edited.
"""

from __future__ import annotations

import re
from pathlib import Path

import rename_list_checks as rc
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
    return any(
        rc.hits_term(line, wanted)
        for line in approved_text.split("## 8. Words to avoid", 1)[0].splitlines()
    )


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


def homeless(
    names: list[str], approved_text: str, records: set[str], rows: dict[str, str]
) -> list[str]:
    """The replacement names with no home: not in the approved text, not a records' name, and with no row."""
    return [
        n
        for n in names
        if not approved_uses(approved_text, n)
        and lg.norm(n.replace("_", " ")) not in records
        and not rows.get(n, "").strip()
    ]


def stale_rows(
    names: list[str], approved_text: str, records: set[str], rows: dict[str, str]
) -> list[str]:
    """The rows that name a word that is no replacement name, or one that has a home already."""
    return [
        n
        for n in rows
        if n not in names
        or approved_uses(approved_text, n)
        or lg.norm(n.replace("_", " ")) in records
    ]


def entry_problems(proposals_text: str) -> list[str]:
    """What is missing from the entries: a heading, the row in the glossary's form, its aka and overlaps, the evidence and the choice."""
    problems = []
    for word in ENTRIES:
        match = re.search(
            rf"^## \d+\. {word}\n(.*?)(?=^## |\Z)", proposals_text, flags=re.MULTILINE | re.DOTALL
        )
        if match is None:
            problems.append(f"{word}: no section")
            continue
        body = match[1]
        rows = [c for c in rc.table_rows(body.splitlines()) if c[0] == f"**{word}**"]
        if (
            len(rows) != 1
            or len(rows[0]) != 4
            or rows[0][3] not in GAPS
            or not rows[0][1]
            or not rows[0][2]
        ):
            problems.append(
                f"{word}: no row of the glossary's form (word, everyday sense, byoo's sense, gap)"
            )
        for label in ("aka: ", "overlaps: ", "Evidence. ", "Choice. "):
            if not re.search(rf"^{re.escape(label)}\S", body, flags=re.MULTILINE):
                problems.append(f"{word}: no '{label.strip()}' paragraph")
    return problems
