"""The checks of the replacement names, as functions of texts: the replacement names of the rename table, where each
has a home (the approved glossary's text, a records' glossary, or a row of 'Words without an entry' in the proposals
note), and the form of the note's entries.

They sit apart from `test_glossary_gaps.py` because they read the rename list's `rename_list_checks`, which holds caches that only one
test file may import (`tests/test_no_state_at_import.py`): this helper holds none, and that file is imported, never edited.
"""

from __future__ import annotations

import re
from pathlib import Path

import rename_list_checks as rc
from logical import glossary as lg

ROOT = Path(__file__).resolve().parents[2]
LIST = ROOT / "work-packages" / "WP20-rename-list.md"
APPROVED = ROOT / "docs" / "vocabulary" / "glossary.md"
PROPOSALS = ROOT / "work-packages" / "WP20-glossary-proposals.md"
FRAME = ROOT / "notes" / "mission-2" / "glossary-frame.md"

NO_ENTRY = "Words without an entry"  # the title of a section of the note; its number is not read
MINIMUM = (
    "binding",
    "tier",
    "measurement",
    "adapter",
    "resolution",
)  # the entries the note must hold; it may hold more
GAPS = {"same", "narrower", "broader", "defined"}


def replacement_names(list_text: str) -> list[str]:
    """The replacement names of the rename table's New cells, each once, in the order of the table."""
    doc = rc.parse(list_text)
    seen: dict[str, None] = {}
    for cells in rc.table_rows(doc.sections.get(rc.TABLE, [])):
        for name in rc.new_names(cells[1]) if len(cells) > 1 else []:
            seen.setdefault(name, None)
    return list(seen)


# A word an approved entry's name uses while its code name stays open: word -> the entry's term. The ruling of
# 30 Dec 2026, 10:32 keeps the code name `analysis` open although the entry "continuous analysis (CA)" uses it,
# in its name and where other entries name it.
OPEN_IN_ENTRY_NAME = {"analysis": "continuous analysis"}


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


def section_text(text: str, title: str) -> str:
    """The text of the section `## <number>. <title>` of a note, up to the next section; empty when there is none."""
    match = re.search(
        rf"^## \d+\. {re.escape(title)}\s*$(.*?)(?=^## |\Z)", text, flags=re.MULTILINE | re.DOTALL
    )
    return match[1] if match else ""


def no_entry_rows(proposals_text: str) -> dict[str, str]:
    """The names of each row of 'Words without an entry' (the backticked names of its first cell), with the reason."""
    body = section_text(proposals_text, NO_ENTRY)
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
    """The rows that name a word that is no replacement name, or one that has a home already.

    A use inside the term of an entry in OPEN_IN_ENTRY_NAME does not count for that word.
    """

    def uses(name: str) -> bool:
        text = approved_text
        if name in OPEN_IN_ENTRY_NAME:
            text = re.sub(re.escape(OPEN_IN_ENTRY_NAME[name]), "", text, flags=re.IGNORECASE)
        return approved_uses(text, name)

    return [n for n in rows if n not in names or uses(n) or lg.norm(n.replace("_", " ")) in records]


def approved_terms(approved_text: str) -> set[str]:
    """The entries of the approved glossary (the bold words of the first cell of a row of its sections 1 to 7)."""
    head = approved_text.split("## 8. Words to avoid", 1)[0]
    return {
        lg.norm(word)
        for line in head.splitlines()
        if line.startswith("| **")
        for word in re.findall(r"\*\*(.+?)\*\*", line.split("|")[1])
    }


def section_words(approved_text: str, number: str) -> set[str] | None:
    """The words of the first column of a section's table (a bracketed remark is not a word); None when there is no such section."""
    if f"\n## {number}." not in approved_text:
        return None
    body = approved_text.split(f"\n## {number}.", 1)[1].split("\n## ", 1)[0]
    return {
        lg.norm(re.sub(r"\s*\(.*?\)", "", piece).strip().strip("`*"))
        for cells in rc.table_rows(body.splitlines())
        for piece in cells[0].split(",")
    }


def split_items(line: str) -> list[str]:
    """The items of an aka or overlaps line: split at the commas outside brackets; a closing full stop is dropped."""
    items, depth, current = [], 0, ""
    for char in line:
        depth += (char == "(") - (char == ")")
        if char == "," and depth == 0:
            items.append(current)
            current = ""
        else:
            current += char
    items.append(current)
    return [item.strip().rstrip(".").strip() for item in items if item.strip()]


def name_problems(
    word: str, body: str, approved_text: str, records: set[str], entries: set[str]
) -> list[str]:
    """Each name of an entry's overlaps line is an entry of the approved glossary or of this note; each name of its aka line is
    a name of a glossary, a word of the approved text or of its sections 8 and 9, or marked '(new' in its brackets."""
    problems = []
    entry_terms = approved_terms(approved_text) | entries
    avoided = (section_words(approved_text, "8") or set()) | (
        section_words(approved_text, "9") or set()
    )
    for label in ("aka", "overlaps"):
        line = re.search(rf"^{label}: (.+)$", body, flags=re.MULTILINE)
        for item in split_items(line[1]) if line else []:
            name = lg.norm(item.split(" (", 1)[0])
            if label == "overlaps":
                ok = name in entry_terms
            else:
                ok = (
                    name in entry_terms
                    or name in records
                    or name in avoided
                    or approved_uses(approved_text, name)
                    or "(new" in item
                )
            if not ok:
                problems.append(f"{word}: {label} names {name!r}, which is in no glossary")
    return problems


def entry_problems(proposals_text: str, approved_text: str, records: set[str]) -> list[str]:
    """What is wrong with the entries, each section before 'Words without an entry' (the sections are read from the note, so a
    sixth entry is read too, and the five of MINIMUM must be there): the row in the glossary's form, its aka and overlaps lines
    (the names exist), the evidence, and the choice with its lean."""
    cut = re.search(rf"^## \d+\. {NO_ENTRY}\s*$", proposals_text, flags=re.MULTILINE)
    before = proposals_text[: cut.start()] if cut else proposals_text
    words = re.findall(r"^## \d+\. (\S+)\s*$", before, flags=re.MULTILINE)
    problems = [f"{word}: no section" for word in MINIMUM if word not in words]
    for word in words:
        match = re.search(
            rf"^## \d+\. {re.escape(word)}\n(.*?)(?=^## |\Z)",
            before + "\n## end\n",
            flags=re.MULTILINE | re.DOTALL,
        )
        body = match[1] if match else ""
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
        choice = re.search(r"^Choice\. (.*?)(?=\n\n|\Z)", body, flags=re.MULTILINE | re.DOTALL)
        if choice and not re.search(
            r"Lean: \([abc]\), because \S.{15,}", choice[1], flags=re.DOTALL
        ):
            problems.append(f"{word}: the Choice does not end with its lean and a reason")
        problems += name_problems(word, body, approved_text, records, {lg.norm(w) for w in words})
    return problems


def reason_problems(rows: dict[str, str], approved_text: str, records: set[str]) -> list[str]:
    """What a machine can hold a 'Why no entry is needed' reason to: it is a sentence, and what it cites exists: a section of the
    approved glossary, a word of that section's first column ("section 9's `word` row"), an entry or a records' term in
    asterisks, a phrase in double quotes that the approved text holds."""
    problems = []
    terms = approved_terms(approved_text)
    flat = re.sub(r"\s+", " ", approved_text.replace("\u2019", "'")).lower()
    for name, reason in rows.items():
        if len(reason) < 40:
            problems.append(f"{name}: the reason is no sentence")
        for number in re.findall(r"[Ss]ection (\d+)", reason):
            if f"\n## {number}." not in approved_text:
                problems.append(f"{name}: the approved glossary has no section {number}")
        for number, word in re.findall(r"[Ss]ection (\d+)'s `([^`]+)` row", reason):
            if lg.norm(word) not in (section_words(approved_text, number) or set()):
                problems.append(f"{name}: section {number} has no row {word!r}")
        for cited, entry in re.findall(r"(?<!\*)\*([^*\n]+)\*(?!\*)( entry)?", reason):
            known = lg.norm(cited) in terms or (not entry and lg.norm(cited) in records)
            if not known:
                kind = (
                    "an entry of the approved glossary"
                    if entry
                    else "an entry of it or a term of a records' glossary"
                )
                problems.append(f"{name}: *{cited}* is not {kind}")
        for quote in re.findall(r'"([^"]{8,})"', reason):
            if re.sub(r"\s+", " ", quote).lower() not in flat:
                problems.append(f"{name}: the approved glossary does not say {quote!r}")
    return problems
