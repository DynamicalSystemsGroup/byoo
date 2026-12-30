"""The research record (notes/mission-3/research/) keeps one form, and this check reads it.

The record is an index (README.md) and three area files (slots.md, hookups.md, gaps.md). The index holds a table
of the fourteen items, the overlaps, the accounting of the code inventory's section 6, one section on the
production machine-learning pipeline, the discoveries (contract faults, inventory dispositions changed, new
questions), the list of quotations and the statement on sources. An area file holds one
entry per item, `## <item name>`, with seven bold labels in order: Contract, Candidates, Takes, Departs,
Placement, Inventory, Contract faults.

The checks are functions of a text (and a repository root, where a path is cited), so that each is shown on a
small text to fail on the fault it is for. What the record must hold (the fourteen items and their kinds, the five
placements, the seven labels) is written here as data, from the scope, and never read from the index. The real
tests read the index only; an area file's entries are checked by the planted cases until its own test binds it.
"""

from __future__ import annotations

import re
import subprocess
from collections import Counter
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "notes" / "mission-3" / "research"
INDEX = RESEARCH / "README.md"

# The fourteen items: name -> kind. The kind says which area file holds the entry.
ITEMS = {
    "world model": "slot",
    "rules": "slot",
    "roles": "slot",
    "metrics": "slot",
    "ledger": "slot",
    "playbooks": "slot",
    "couplings": "slot",
    "sensor": "hookup",
    "actuator": "hookup",
    "oracle": "hookup",
    "the logs' interface": "gap",
    "the image definition": "gap",
    "CI/CD for games": "gap",
    "CA/CP for games": "gap",
}
AREA = {"slot": "slots.md", "hookup": "hookups.md", "gap": "gaps.md"}
LABELS = ["Contract", "Candidates", "Takes", "Departs", "Placement", "Inventory", "Contract faults"]
PLACEMENTS = [
    "core",
    "component dependencies",
    "custodian's tooling",
    "adapter or image build",
    "template game, examples and test support",
]
DISPOSITIONS = ("reuse", "learn from", "move", "delete", "gap")
CANDIDATE_COLUMNS = ["candidate", "link", "licence or publisher", "upkeep", "read"]
ITEM_COLUMNS = ["item", "kind", "entry", "counted under"]
OVERLAP_COLUMNS = ["overlap", "entries", "counted once under", "why"]
SECTION6_COLUMNS = ["row", "covered by", "note"]
SECTIONS = [
    "Items",
    "Overlaps",
    "The inventory's section 6",
    "The production machine-learning pipeline",
    "Contract faults",
    "Inventory dispositions changed",
    "New questions",
    "Quotations",
    "Sources",
]
SOURCES_STATEMENT = (
    "No private source was read; text read from the web or a clone was taken as data; "
    "reference clones were read by file reads only"
)
MIN_SEARCHED = 3
MIN_ML_CANDIDATES = 4
ENTRY_LINK = re.compile(r"\b(?:slots|hookups|gaps)\.md#[a-z0-9-]+")
LABEL = re.compile(
    r"^[ \t]*(?:[-*+]|\d+\.)?[ \t]*\*\*(Contract faults|Contract|Candidates|Takes|Departs|Placement|Inventory)\.\*\*",
    re.MULTILINE,
)
RECEIPTS = re.compile(r"\*\*Receipts[.:]?\*\*")
PATH_EXTENSIONS = ("md", "py", "yaml", "yml", "sh", "ttl", "toml", "txt", "json")
LINK_PART = re.compile(
    r"https?://\S+|(?:[\w.-]{2,}/)+[\w.#:-]{2,}|[\w-]+\.(?:" + "|".join(PATH_EXTENSIONS) + ")"
)
GAP_REQUIREMENT = re.compile(r"\bgap\b.*\b(?:R-\d+|G\d+)\b", re.IGNORECASE | re.DOTALL)
AT_COMMIT = re.compile(r"([0-9a-f]{7,40}):(.+)")
FAULT_ID = re.compile(r"F\d+")
FAULT_COLUMNS = [
    "id",
    "name",
    "date",
    "item",
    "contract path",
    "what is wrong",
    "evidence",
    "proposed home",
]
QUESTION_COLUMNS = ["id", "name", "date", "item", "evidence", "proposed home"]
DISPOSITION_COLUMNS = [
    "item",
    "inventory row",
    "disposition then",
    "disposition now",
    "evidence",
    "proposed home",
]
QUOTATION_COLUMNS = ["quotation", "attributed to", "source url", "entry", "where read"]
HOME = re.compile(r"(phase [23]\b|package: \S)")
MIN_WORDS = 4
SPAN = re.compile(r"\"([^\"\n]+)\"|(?<![\w'])'(?=\S)([^'\n]+?)(?<=\S)'(?![\w'])")


def slug(name: str) -> str:
    """The anchor of a heading, as the documentation site makes it: lower case, no punctuation, hyphens."""
    return re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", name.lower()).strip())


def link(name: str) -> str:
    """The entry link of an item, `<area file>#<anchor>`."""
    return f"{AREA[ITEMS[name]]}#{slug(name)}"


ENTRY_LINKS = {link(name) for name in ITEMS}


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


def table_in(text: str, title: str, columns: list[str]) -> tuple[list[list[str]], list[str]]:
    """The body rows of the first table of section `title`, and what is wrong with its shape."""
    lines = section(text, title)
    if lines is None:
        return [], [f"missing section: {title}"]
    found = tables(lines)
    if not found:
        return [], [f"{title}: no table"]
    if [cell.lower() for cell in found[0][0]] != columns:
        return [], [f"{title}: the table must have exactly the columns {' | '.join(columns)}"]
    bad = [row[0] for row in found[0][2:] if len(row) != len(columns)]
    if bad:
        return [], [f"{title}: rows without {len(columns)} cells: {', '.join(bad)}"]
    return found[0][2:], []


def entries(text: str) -> list[tuple[str, str]]:
    """An area file's entries as (heading, body), by `## ` heading."""
    found: list[tuple[str, list[str]]] = []
    for line in text.splitlines():
        if line.startswith("## "):
            found.append((line[3:].strip(), []))
        elif found:
            found[-1][1].append(line)
    return [(heading, "\n".join(body)) for heading, body in found]


def fields(body: str) -> list[tuple[str, str]]:
    """An entry's labelled fields as (label, content), in the order they stand."""
    marks = list(LABEL.finditer(body))
    return [
        (m.group(1), body[m.end() : marks[i + 1].start() if i + 1 < len(marks) else len(body)])
        for i, m in enumerate(marks)
    ]


# --- the checks: the index ---------------------------------------------------------------------------


def iso(text: str) -> bool:
    """Whether `text` is a calendar date written YYYY-MM-DD."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return False
    try:
        date.fromisoformat(text)
    except ValueError:
        return False
    return True


def item_table_problems(text: str) -> list[str]:
    """The items table lists each of the fourteen once, with its kind and the anchor of its entry."""
    rows, found = table_in(text, "Items", ITEM_COLUMNS)
    if found:
        return found
    count = Counter(row[0] for row in rows)
    found += [f"missing item: {name}" for name in ITEMS if name not in count]
    found += [f"repeated item: {name}" for name, n in count.items() if n > 1]
    found += [f"not one of the fourteen: {name}" for name in count if name not in ITEMS]
    for name, kind, entry_cell, counted in rows:
        if name not in ITEMS:
            continue
        if kind != ITEMS[name]:
            found.append(f"{name}: kind is '{kind}', expected '{ITEMS[name]}'")
        if link(name) not in ENTRY_LINK.findall(entry_cell):
            found.append(f"{name}: the entry cell must link {link(name)}")
        if not counted:
            found.append(f"{name}: the counted-under cell is empty")
    return found


def heading_problems(text: str) -> list[str]:
    """The index has its second-level sections, in order, and no other."""
    if headings(text) == SECTIONS:
        return []
    return [
        f"the sections must be, in order: {'; '.join(SECTIONS)}. Found: {'; '.join(headings(text))}"
    ]


def table_problems(text: str) -> list[str]:
    """The overlaps table and the table of the inventory's section 6 have their columns and a row."""
    found: list[str] = []
    for title, columns in (("Overlaps", OVERLAP_COLUMNS), (SECTIONS[2], SECTION6_COLUMNS)):
        rows, shape = table_in(text, title, columns)
        found += shape or ([] if rows else [f"{title}: the table has no rows"])
    return found


def candidate_table_problems(table: list[list[str]]) -> list[str]:
    """A candidates table has the five columns, no empty cell, and a Read date in ISO form."""
    if [cell.lower() for cell in table[0]] != CANDIDATE_COLUMNS:
        return [
            f"Candidates: the table must have exactly the columns {' | '.join(CANDIDATE_COLUMNS)}"
        ]
    found: list[str] = []
    for row in table[2:]:
        name = row[0] if row else "?"
        if len(row) != len(CANDIDATE_COLUMNS):
            found.append(f"Candidates: {name}: {len(row)} cells, {len(CANDIDATE_COLUMNS)} expected")
            continue
        found += [
            f"Candidates: {name}: the {col} cell is empty"
            for col, cell in zip(CANDIDATE_COLUMNS, row)
            if not cell
        ]
        if not any(LINK_PART.fullmatch(part.strip("` ")) for part in row[1].split(";")):
            found.append(f"Candidates: {name}: the Link cell holds no URL and no repository path")
        if not iso(row[4]):
            found.append(f"Candidates: {name}: Read date '{row[4]}' is not ISO (YYYY-MM-DD)")
    return found


def ml_problems(text: str) -> list[str]:
    """One machine-learning section, with a table of at least four candidates, each read on an ISO date."""
    marks = re.findall(r"^#{1,6} .*machine[- ]learning.*$", text, re.IGNORECASE | re.MULTILINE)
    if len(marks) != 1:
        return [
            f"there must be one section on the production machine-learning pipeline, found {len(marks)}"
        ]
    lines = section(text, SECTIONS[3])
    found = tables(lines or [])
    if not found:
        return [f"{SECTIONS[3]}: no table of candidates"]
    found_problems = candidate_table_problems(found[0])
    if len(found[0]) - 2 < MIN_ML_CANDIDATES:
        found_problems.append(
            f"{SECTIONS[3]}: at least {MIN_ML_CANDIDATES} candidates are read, found {len(found[0]) - 2}"
        )
    return found_problems


def sources_problems(text: str) -> list[str]:
    """Sources holds the generic statement, once, and nothing else."""
    lines = section(text, "Sources")
    if lines is None:
        return ["missing section: Sources"]
    body = " ".join(" ".join(lines).split())
    if body.rstrip(".") != SOURCES_STATEMENT:
        return [f"Sources must hold only: {SOURCES_STATEMENT}."]
    return []


def fault_ids(text: str) -> set[str]:
    """The ids in the first column of the index's contract-faults table (none while it has no rows)."""
    found = tables(section(text, "Contract faults") or [])
    cells = [row[0].strip("`* ") for row in found[0][2:]] if found else []
    return {cell for cell in cells if FAULT_ID.fullmatch(cell)}


def count_problems(text: str, title: str, n: int, unit: str = "rows?") -> list[str]:
    """The section holds one count line ('N rows', or 'N spans') and N is the number counted."""
    body = "\n".join(section(text, title) or [])
    counts = re.findall(rf"^(\d+) {unit}$", body, re.MULTILINE)
    if len(counts) != 1:
        return [f"{title}: needs one count line, 'N {unit.rstrip('?')}'"]
    return (
        [] if int(counts[0]) == n else [f"{title}: the count line says {counts[0]}, there are {n}"]
    )


def discovery_problems(
    text: str, title: str, columns: list[str], prefix: str, root: Path
) -> list[str]:
    """A table of discoveries: its columns, a count line, and in each row every cell, a unique id, a date, items, a home."""
    rows, found = table_in(text, title, columns)
    if found:
        return found
    found = count_problems(text, title, len(rows))
    found += [f"{title}: repeated id: {i}" for i, n in Counter(r[0] for r in rows).items() if n > 1]
    for row in rows:
        cell = dict(zip(columns, row))
        problems = [f"the {name} cell is empty" for name, value in cell.items() if not value]
        if not re.fullmatch(rf"{prefix}\d+", cell["id"]):
            problems.append(f"the id must be {prefix}<number>")
        if not iso(cell["date"]):
            problems.append(f"the date '{cell['date']}' is not ISO (YYYY-MM-DD)")
        problems += [
            f"'{n}' is not one of the fourteen items"
            for n in cell["item"].split(", ")
            if n not in ITEMS
        ]
        if not HOME.match(cell["proposed home"]):
            problems.append("the proposed home must begin 'phase 2', 'phase 3' or 'package: '")
        problems += path_problems("Evidence", cell["evidence"], root)
        if "contract path" in cell:
            problems += [] if cited_paths(cell["contract path"]) else ["no contract path is cited"]
            problems += path_problems("Contract path", cell["contract path"], root)
        found += [f"{title}: {row[0]}: {problem}" for problem in problems]
    return found


def disposition_problems(text: str, inventory: dict[str, str]) -> list[str]:
    """The dispositions section is a table of changes or 'None changed.', and then no entry's Inventory says changed."""
    title = SECTIONS[5]
    lines = section(text, title) or []
    if tables(lines):
        rows, found = table_in(text, title, DISPOSITION_COLUMNS)
        found = found or count_problems(text, title, len(rows))
        found += [f"{title}: {r[0]}: a cell is empty" for r in rows if not all(r)]
        return found + [
            f"{title}: {r[0]}: the proposed home is not one of the three"
            for r in rows
            if not HOME.match(r[-1])
        ]
    found = count_problems(text, title, 0)
    if not re.search(r"^None changed\.", "\n".join(lines), re.MULTILINE):
        found.append(f"{title}: must be a table or begin 'None changed.'")
    return found + [
        f"{title}: 'None changed.', but the Inventory field of {name} says changed"
        for name, content in inventory.items()
        if re.search(r"\bchanged\b", content, re.IGNORECASE)
    ]


def binding_problems(text: str, faults: dict[str, str]) -> list[str]:
    """Each entry's Contract faults field names the ids of the faults whose item it is, and no others."""
    rows, _ = table_in(text, SECTIONS[4], FAULT_COLUMNS)
    found = []
    for name in ITEMS:
        expected = {row[0] for row in rows if name in row[3].split(", ")}
        named = set(FAULT_ID.findall(faults.get(name, "")))
        if named != expected:
            found.append(
                f"{name}: Contract faults names {sorted(named)}, the index lists {sorted(expected)} for it"
            )
    return found


def reference_problems(text: str, bodies: dict[str, str]) -> list[str]:
    """A question id (Q1 ...) in an entry is a row of the New questions table."""
    rows, _ = table_in(text, SECTIONS[6], QUESTION_COLUMNS)
    ids = {row[0] for row in rows}
    return [
        f"{name}: {q} is no row of the New questions table"
        for name, body in bodies.items()
        for q in sorted(set(re.findall(r"\bQ\d+\b", body)) - ids)
    ]


def spans(body: str) -> list[str]:
    """The text inside quotation marks, single or double, in `body`."""
    return [m.group(1) or m.group(2) for m in SPAN.finditer(body)]


def quotation_problems(text: str, bodies: dict[str, str]) -> list[str]:
    """The list of quotations: each is in the entry it names, with a source URL that its Candidates holds."""
    title = SECTIONS[7]
    rows, found = table_in(text, title, QUOTATION_COLUMNS)
    if found:
        return found
    found = count_problems(text, title, len(rows))
    for row in rows:
        quote, _, url, name, _ = row
        body = bodies.get(name)
        problems = [
            f"the {col} cell is empty" for col, cell in zip(QUOTATION_COLUMNS, row) if not cell
        ]
        if body is None:
            problems.append(f"the entry '{name}' is not one of the fourteen items")
        else:
            candidates = dict(fields(body)).get("Candidates", "")
            if quote not in body:
                problems.append("the entry does not hold this text verbatim")
            if not re.fullmatch(r"https?://\S+", url) or not re.search(
                re.escape(url) + r"(?![\w/#%-])", candidates
            ):
                problems.append("the source URL is no link in the entry's Candidates")
        found += [f"{title}: {quote[:40]}: {problem}" for problem in problems]
    return found


def own_text(root: Path):
    """A function that says whether a text is in a document of byoo (this tree or the first mission's commit)."""
    apart = ["--", ".", ":!notes/mission-3/research", ":!tests/scripts/test_research_record.py"]

    def known(text: str) -> bool:
        probe = ["git", "grep", "-F", "-i", "-q", "-e", text]
        for command in (probe + apart, probe + ["f2d8fcec", "--"]):
            if subprocess.run(command, cwd=root, capture_output=True, check=False).returncode == 0:
                return True
        return False

    return known


def unlisted_problems(name: str, body: str, listed: set[tuple[str, str]], known) -> list[str]:
    """A quotation of four words or more outside the Inventory field is listed or is byoo's own text."""
    return [
        f"{name}: {label}: '{quote[:50]}' is in no Quotations row and is none of byoo's own text"
        for label, content in fields(body)
        if label != "Inventory"
        for quote in spans(content)
        if len(quote.split()) >= MIN_WORDS and (name, quote) not in listed and not known(quote)
    ]


def other_spans(bodies: dict[str, str], listed: set[tuple[str, str]]) -> int:
    """How many spans of quoted text in the entries are not a listed quotation."""
    return sum(1 for name, body in bodies.items() for q in spans(body) if (name, q) not in listed)


# --- the checks: an area file and its entries --------------------------------------------------------


def area_problems(text: str, items: list[str]) -> list[str]:
    """An area file has one entry for each item it is assigned, and no heading that is no item."""
    count = Counter(heading for heading, _ in entries(text))
    found = [f"missing entry: {name}" for name in items if name not in count]
    found += [f"repeated entry: {name}" for name, n in count.items() if n > 1]
    found += [f"heading is no item: {name}" for name in count if name not in items]
    return found


def blank(text: str) -> bool:
    """True when `text` holds no letter or digit once comments, tags and HTML entities are stripped."""
    text = re.sub(r"<!--.*?-->|<[^>]*>|&#?\w+;", "", text, flags=re.DOTALL)
    return not re.search(r"[^\W_]", text)


def label_problems(body: str) -> list[str]:
    """The seven labels stand once each, in order."""
    labels = [label for label, _ in fields(body)]
    found = [f"missing label: {label}" for label in LABELS if label not in labels]
    found += [f"repeated label: {label}" for label, n in Counter(labels).items() if n > 1]
    if not found and labels != LABELS:
        found.append(f"labels out of order: {', '.join(labels)}")
    return found


def searched_lists(lines: list[str]) -> list[int]:
    """The length of each list that follows a `Searched:` line."""
    sizes: list[int] = []
    counting = False
    for line in lines:
        if re.match(r"[ \t]*(\*\*)?Searched:(\*\*)?[ \t]*$", line):
            sizes.append(0)
            counting = True
        elif counting and re.match(r"[ \t]*(?:[-*+]|\d+\.)[ \t]+\S", line):
            sizes[-1] += 1
        elif counting and line.strip():
            counting = False
    return sizes


def candidates_problems(content: str) -> list[str]:
    """A candidates table in its form, or 'None found.' with a list of the places searched."""
    lines = content.splitlines()
    found: list[str] = []
    found_tables = tables(lines)
    none_found = re.search(r"none found", content, re.IGNORECASE)
    if not found_tables and not none_found:
        return ["Candidates: no candidate table and no 'None found.'"]
    if not none_found and not any(len(table) > 2 for table in found_tables):
        return ["Candidates: the table has no candidate row and there is no 'None found.'"]
    for table in found_tables:
        found += candidate_table_problems(table)
    if none_found:
        sizes = searched_lists(lines)
        if not sizes:
            found.append("Candidates: 'None found' needs a `Searched:` list")
        found += [
            f"Candidates: Searched lists {n} place(s), at least {MIN_SEARCHED} are named"
            for n in sizes
            if n < MIN_SEARCHED
        ]
    return found


def exists(root: Path, token: str) -> bool:
    """Whether a cited path is in the repository, or at the commit it names (`<commit>:<path>`)."""
    at = AT_COMMIT.fullmatch(token)
    if at is not None:
        probe = subprocess.run(
            ["git", "cat-file", "-e", token], check=False, cwd=root, capture_output=True
        )
        return probe.returncode == 0
    return not (token.startswith("/") or ".." in Path(token).parts) and (root / token).exists()


def cited_paths(content: str) -> list[str]:
    """The backticked paths of a field: a token with a slash or a file extension, anchors and lines dropped."""
    found: list[str] = []
    for token in re.findall(r"`([^`\n]+)`", content):
        token = re.sub(r"(#[^#]*|:\d+)$", "", token.strip())
        extension = token.rsplit(".", 1)[-1] if "." in token else ""
        if (
            " " not in token
            and "://" not in token
            and ("/" in token or extension in PATH_EXTENSIONS)
        ):
            found.append(token)
    return found


def path_problems(label: str, content: str, root: Path) -> list[str]:
    return [
        f"{label}: path '{p}' does not exist" for p in cited_paths(content) if not exists(root, p)
    ]


def contract_problems(content: str, root: Path) -> list[str]:
    """A contract cites the paths it is stated from, and each exists."""
    if not cited_paths(content):
        return ["Contract: no path is cited"]
    return path_problems("Contract", content, root)


def placement_problems(content: str) -> list[str]:
    """A placement is one of the five values, then a reason."""
    text = content.strip().lstrip("`")
    for value in sorted(PLACEMENTS, key=len, reverse=True):
        if text.startswith(value) and not text[len(value) : len(value) + 1].isalnum():
            reason = text[len(value) :].strip("`;:.,- \n")
            if len(reason.split()) >= 3:
                return []
            return [f"Placement: '{value}' needs its reason"]
    return [f"Placement: must begin with one of {'; '.join(PLACEMENTS)}"]


def inventory_problems(content: str, root: Path) -> list[str]:
    """The inventory field's paths exist, and it gives a disposition and `confirmed` or `changed`."""
    found = path_problems("Inventory", content, root)
    if not (cited_paths(content) or spans(content) or GAP_REQUIREMENT.search(content)):
        found.append(
            "Inventory: needs a path in backticks, a quoted disposition, or a gap's requirement"
        )
    if not re.search(rf"\b({'|'.join(DISPOSITIONS)})\b", content, re.IGNORECASE):
        found.append(f"Inventory: no disposition ({', '.join(DISPOSITIONS)})")
    if not re.search(r"\b(confirmed|changed)\b", content, re.IGNORECASE):
        found.append("Inventory: neither confirmed nor changed")
    return found


def faults_problems(content: str, ids: set[str]) -> list[str]:
    """Contract faults is `none`, or ids of the index's table (any id, while that table has no rows)."""
    text = content.replace("`", "").strip(" .\n")
    if text == "none":
        return []
    named = [part.strip() for part in re.split(r",|;|\band\b", text)]
    if not all(FAULT_ID.fullmatch(part) for part in named):
        return ["Contract faults: must be `none` or the ids of the index's table (F1, F2 ...)"]
    return [
        f"Contract faults: {part} is no row of the index's table"
        for part in named
        if ids and part not in ids
    ]


def receipts_problems(heading: str, body: str) -> list[str]:
    """The actuator's Candidates, Takes and Departs each have a part labelled Receipts."""
    if heading != "actuator":
        return []
    have = dict(fields(body))
    found = [
        f"{label}: the actuator's entry needs a part labelled Receipts"
        for label in ("Candidates", "Takes", "Departs")
        if label in have and not RECEIPTS.search(have[label])
    ]
    found += [
        f"{label}: the actuator's Receipts part is empty"
        for label in ("Candidates", "Takes", "Departs")
        if label in have and any(blank(part) for part in RECEIPTS.split(have[label])[1:])
    ]
    found += [
        f"{label}: the actuator's Receipts part has a table with no row"
        for label in ("Candidates",)
        if label in have
        for part in RECEIPTS.split(have[label])[1:]
        if (found_tables := tables(part.splitlines())) and not any(len(t) > 2 for t in found_tables)
    ]
    return found


def entry_problems(heading: str, body: str, root: Path, ids: set[str]) -> list[str]:
    """Every check of an entry, each problem led by the entry's name."""
    have = dict(fields(body))
    found = label_problems(body) + receipts_problems(heading, body)
    checks = {
        "Contract": lambda c: contract_problems(c, root),
        "Candidates": candidates_problems,
        "Placement": placement_problems,
        "Inventory": lambda c: inventory_problems(c, root),
        "Contract faults": lambda c: faults_problems(c, ids),
    }
    for label, check in checks.items():
        if label in have:
            found += check(have[label])
    found += [f"{label}: is empty" for label, content in have.items() if blank(content)]
    return [f"{heading}: {problem}" for problem in found]


# --- small texts for the planted cases ---------------------------------------------------------------

HEAD = "| Candidate | Link | Licence or publisher | Upkeep | Read |\n|---|---|---|---|---|\n"
ROW = "| Tool | https://example.org/tool | MIT | 2026-11-30, active | 2026-12-29 |\n"
GOOD = {
    "Contract": "The slot holds facts, stated from `docs/vocabulary/glossary.md` and `spec/logical/a.py`.",
    "Candidates": f"\n\n{HEAD}{ROW}",
    "Takes": "Typed building blocks.",
    "Departs": "Players close the loop.",
    "Placement": "`component dependencies`; the tool is a component's own dependency.",
    "Inventory": "reuse `spec/logical/a.py`; `confirmed`, the research bears it out.",
    "Contract faults": "`none`",
}
NONE_FOUND = "None found.\n\nSearched:\n- the web, for 'a'\n- the package index, for 'b'\n- the standards bodies, for 'c'\n"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    for name in ("spec/logical/a.py", "docs/vocabulary/glossary.md", "MISSION-3.md"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("x\n")
    return tmp_path


def entry(name: str = "world model", over: dict[str, str] | None = None, order=LABELS) -> str:
    """An entry in its form; `over` replaces a field's content, and a label left out of `order` is missing."""
    content = {**GOOD, **(over or {})}
    parts = [f"## {name}"] + [f"**{label}.**{_sp(content[label])}" for label in order]
    return "\n\n".join(parts) + "\n"


def _sp(content: str) -> str:
    return content if content.startswith("\n") else f" {content}"


def actuator(over: dict[str, str] | None = None) -> str:
    receipts = f"\n\n**Receipts.**\n\n{HEAD}{ROW}"
    base = {
        "Candidates": f"\n\n{HEAD}{ROW}{receipts}",
        "Takes": "Typed. **Receipts.** What a receipt holds.",
        "Departs": "Players close the loop. **Receipts.** A receipt is not a reading.",
    }
    return entry("actuator", {**base, **(over or {})})


def items_table(rows: list[tuple[str, str, str, str]] | None = None) -> str:
    rows = rows if rows is not None else [(n, k, link(n), "-") for n, k in ITEMS.items()]
    head = "| Item | Kind | Entry | Counted under |\n|---|---|---|---|\n"
    return head + "".join(f"| {a} | {b} | [{c}]({c}) | {d} |\n" for a, b, c, d in rows)


OVERLAPS = (
    "| Overlap | Entries | Counted once under | Why |\n|---|---|---|---|\n| a | b | c | d |\n"
)
SIX = "| Row | Covered by | Note |\n|---|---|---|\n| R-6 | hookups.md#actuator | receipts |\n"


def ml_table(rows: int = 4) -> str:
    return HEAD + ROW * rows


FAULT_ROW = [
    "F1",
    "a name",
    "2026-12-29",
    "rules",
    "`spec/logical/a.py`",
    "what is wrong",
    "`MISSION-3.md`, read 2026-12-29",
    "phase 3 (the reason)",
]
QUESTION_ROW = [
    "Q1",
    "a name",
    "2026-12-29",
    "ledger",
    "`MISSION-3.md`, read 2026-12-29",
    "phase 2",
]
DISPOSITION_ROW = ["sensor", "R-6", "move", "reuse", "`MISSION-3.md`", "package: a small one"]
QUOTE = "one two three four five"


def md(columns: list[str], rows: list[list[str]], count: int | None = None) -> str:
    """A table of `rows` under the count line of the index's discoveries ('N rows')."""
    head = "| " + " | ".join(columns) + " |\n|" + "---|" * len(columns) + "\n"
    body = "".join("| " + " | ".join(row) + " |\n" for row in rows)
    return f"{len(rows) if count is None else count} rows\n\n{head}{body}"


def index(over: dict[str, str] | None = None, order: list[str] = SECTIONS) -> str:
    bodies = {
        "Items": "Paragraph.\n\n" + items_table(),
        "Overlaps": OVERLAPS,
        "The inventory's section 6": SIX,
        "The production machine-learning pipeline": "Prose.\n\n" + ml_table(),
        "Contract faults": md(FAULT_COLUMNS, [FAULT_ROW]),
        "Inventory dispositions changed": "None changed. Every entry says confirmed.\n\n0 rows",
        "New questions": md(QUESTION_COLUMNS, [QUESTION_ROW]),
        "Quotations": md(QUOTATION_COLUMNS, []) + "\n### Not quotations\n\n0 spans",
        "Sources": SOURCES_STATEMENT + ".",
    }
    bodies.update(over or {})
    return "# Research record\n\n" + "".join(f"## {t}\n\n{bodies[t]}\n\n" for t in order)


def some(problems: list[str], word: str) -> bool:
    return any(word in problem for problem in problems)


# --- planted cases: the index ------------------------------------------------------------------------


def test_a_good_index_passes_every_index_check():
    text = index()
    assert item_table_problems(text) == []
    assert heading_problems(text) == []
    assert table_problems(text) == []
    assert ml_problems(text) == []
    assert sources_problems(text) == []


@pytest.mark.parametrize("name", list(ITEMS))
def test_an_item_missing_from_the_items_table_fails(name):
    rows = [(n, k, link(n), "-") for n, k in ITEMS.items() if n != name]
    problems = item_table_problems(index({"Items": items_table(rows)}))
    assert some(problems, "missing") and some(problems, name)


def test_a_repeated_item_fails():
    rows = [(n, k, link(n), "-") for n, k in ITEMS.items()] + [
        ("sensor", "hookup", link("sensor"), "-")
    ]
    assert some(item_table_problems(index({"Items": items_table(rows)})), "repeated")


def test_a_fifteenth_item_fails():
    rows = [(n, k, link(n), "-") for n, k in ITEMS.items()] + [
        ("extras", "slot", "slots.md#extras", "-")
    ]
    assert some(item_table_problems(index({"Items": items_table(rows)})), "extras")


def test_a_wrong_kind_fails():
    rows = [(n, "slot" if n == "sensor" else k, link(n), "-") for n, k in ITEMS.items()]
    assert some(item_table_problems(index({"Items": items_table(rows)})), "kind")


@pytest.mark.parametrize("bad", ["slots.md#sensor", "hookups.md#senzor", "hookups.md", "-"])
def test_an_entry_that_is_not_the_items_anchor_fails(bad):
    rows = [(n, k, bad if n == "sensor" else link(n), "-") for n, k in ITEMS.items()]
    assert some(item_table_problems(index({"Items": items_table(rows)})), "entry")


def test_an_empty_counted_under_cell_fails():
    rows = [(n, k, link(n), "" if n == "sensor" else "-") for n, k in ITEMS.items()]
    assert some(item_table_problems(index({"Items": items_table(rows)})), "counted-under")


def test_an_items_table_with_other_columns_fails():
    assert item_table_problems(
        index({"Items": "| Item | Kind |\n|---|---|\n| sensor | hookup |\n"})
    )


def test_the_index_sections_must_stand_in_order():
    assert some(heading_problems(index(order=SECTIONS[1:])), "Items")
    swapped = [SECTIONS[1], SECTIONS[0], *SECTIONS[2:]]
    assert heading_problems(index(order=swapped))


def test_a_second_machine_learning_section_fails():
    text = index() + "## Another machine-learning pipeline\n\nProse.\n"
    assert some(ml_problems(text), "one section")
    assert some(ml_problems(index() + "### Machine learning again\n"), "one section")


def test_the_machine_learning_section_needs_four_dated_candidates():
    assert some(ml_problems(index({SECTIONS[3]: ml_table(3)})), "at least 4")
    undated = HEAD + ROW * 3 + ROW.replace("2026-12-29", "29 Dec 2026")
    assert some(ml_problems(index({SECTIONS[3]: undated})), "Read")


def test_sources_hold_the_statement_and_nothing_else():
    assert sources_problems(index({"Sources": SOURCES_STATEMENT + ".\n\nA private note."}))
    assert sources_problems(index({"Sources": "Public sources."}))
    assert some(sources_problems(index(order=SECTIONS[:-1])), "Sources")


def test_the_overlaps_and_section_6_tables_need_their_columns_and_a_row():
    assert some(table_problems(index({"Overlaps": "Prose only."})), "no table")
    assert some(
        table_problems(index({"Overlaps": "| Overlap | Entries |\n|---|---|\n| a | b |\n"})),
        "columns",
    )
    assert some(
        table_problems(index({SECTIONS[2]: SIX.splitlines()[0] + "\n|---|---|---|\n"})), "no rows"
    )


def test_fault_ids_are_the_first_column_of_the_faults_table():
    rows = "| Id | Item |\n|---|---|\n| F1 | a |\n| F2 | b |\n"
    assert fault_ids(index({"Contract faults": rows})) == {"F1", "F2"}
    assert fault_ids(index({"Contract faults": "None."})) == set()


# --- planted cases: the discoveries, the dispositions, the quotations -----------------------------------


def with_rows(title: str, columns: list[str], *rows: list[str], count: int | None = None) -> str:
    return index({title: md(columns, list(rows), count)})


def at(row: list[str], column: int, value: str) -> list[str]:
    return [value if i == column else cell for i, cell in enumerate(row)]


def faults(root: Path, *rows: list[str], count: int | None = None) -> list[str]:
    text = with_rows(SECTIONS[4], FAULT_COLUMNS, *rows, count=count)
    return discovery_problems(text, SECTIONS[4], FAULT_COLUMNS, "F", root)


def questions(root: Path, *rows: list[str]) -> list[str]:
    text = with_rows(SECTIONS[6], QUESTION_COLUMNS, *rows)
    return discovery_problems(text, SECTIONS[6], QUESTION_COLUMNS, "Q", root)


BAD_FAULT_CELLS = {
    "an id that is not F<number>": (0, "G1", "id"),
    "a date that is not ISO": (2, "29 Dec 2026", "date"),
    "an item that is none of the fourteen": (3, "extras", "fourteen"),
    "one of two items that is none": (3, "rules, extras", "extras"),
    "a contract path that is missing": (4, "`spec/logical/gone.py`", "gone.py"),
    "a contract path that is not cited": (4, "the declarations", "no contract path"),
    "an evidence path that is missing": (6, "`gone.md`, read today", "gone.md"),
    "a home that is none of the three": (7, "later", "proposed home"),
    "a home of phase 4": (7, "phase 4", "proposed home"),
}


def test_a_good_faults_table_passes_and_the_three_homes_and_two_items_are_accepted(repo):
    assert faults(repo, FAULT_ROW) == []
    two = at(at(FAULT_ROW, 3, "sensor, actuator"), 0, "F2")
    assert faults(repo, at(FAULT_ROW, 7, "phase 2"), two) == []
    assert faults(repo, at(FAULT_ROW, 7, "package: a small one")) == []


@pytest.mark.parametrize("fault", list(BAD_FAULT_CELLS))
def test_a_faults_row_with_a_bad_cell_fails(fault, repo):
    column, value, word = BAD_FAULT_CELLS[fault]
    assert some(faults(repo, at(FAULT_ROW, column, value)), word)


@pytest.mark.parametrize("column", range(len(FAULT_COLUMNS)))
def test_a_faults_row_with_an_empty_cell_fails(column, repo):
    assert some(faults(repo, at(FAULT_ROW, column, "")), "empty")


def test_faults_need_unique_ids_a_matching_count_and_the_columns(repo):
    title = SECTIONS[4]

    def shaped(body: str) -> list[str]:
        return discovery_problems(index({title: body}), title, FAULT_COLUMNS, "F", repo)

    assert some(faults(repo, FAULT_ROW, FAULT_ROW), "repeated id")
    assert some(faults(repo, FAULT_ROW, count=2), "count")
    assert some(shaped("1 rows\n"), "no table")
    assert some(shaped(md(FAULT_COLUMNS, [FAULT_ROW]).split("\n", 1)[1]), "count line")
    assert some(shaped(md(FAULT_COLUMNS[:3], [FAULT_ROW[:3]])), "columns")


def test_new_questions_are_rows_with_q_ids_and_the_same_cells_checked(repo):
    assert questions(repo, QUESTION_ROW) == []
    assert some(questions(repo, at(QUESTION_ROW, 0, "F1")), "id")
    assert some(questions(repo, at(QUESTION_ROW, 5, "someday")), "proposed home")
    assert some(questions(repo, at(QUESTION_ROW, 4, "")), "empty")
    assert some(questions(repo, QUESTION_ROW, QUESTION_ROW), "repeated id")


def test_the_dispositions_are_a_table_or_none_changed_and_never_both_ways_wrong():
    title = SECTIONS[5]
    none = {"sensor": "reuse; `confirmed`.", "actuator": "move; `confirmed (carried out since)`."}
    assert disposition_problems(index(), none) == []
    said = {**none, "oracle": "reuse; `changed` from the inventory."}
    assert some(disposition_problems(index(), said), "oracle")
    assert some(disposition_problems(index({title: "None changed.\n\n1 rows"}), none), "count")
    assert some(
        disposition_problems(index({title: "Nothing moved.\n\n0 rows"}), none), "None changed"
    )
    table = index({title: md(DISPOSITION_COLUMNS, [DISPOSITION_ROW])})
    assert disposition_problems(table, said) == []
    assert some(
        disposition_problems(
            index({title: md(DISPOSITION_COLUMNS, [at(DISPOSITION_ROW, 3, "")])}), none
        ),
        "empty",
    )
    assert some(
        disposition_problems(index({title: md(DISPOSITION_COLUMNS, [DISPOSITION_ROW], 2)}), none),
        "count",
    )
    assert some(
        disposition_problems(
            index({title: md(DISPOSITION_COLUMNS, [at(DISPOSITION_ROW, 5, "x")])}), none
        ),
        "home",
    )


def test_each_entrys_contract_faults_names_the_faults_of_its_item_and_no_others():
    two = at(at(FAULT_ROW, 3, "rules, sensor"), 0, "F2")
    text = index({SECTIONS[4]: md(FAULT_COLUMNS, [FAULT_ROW, two])})
    named = {name: "`none`" for name in ITEMS} | {"rules": "F1, F2", "sensor": "`F2`"}
    assert binding_problems(text, named) == []
    assert some(binding_problems(text, named | {"rules": "F1"}), "rules")
    assert some(binding_problems(text, named | {"sensor": "`none`"}), "sensor")
    assert some(binding_problems(text, named | {"oracle": "F1"}), "oracle")
    assert some(binding_problems(text, named | {"rules": "F1, F2, F3"}), "F3")


def test_a_question_id_in_an_entry_must_be_a_row_of_the_new_questions_table():
    text = index()
    assert reference_problems(text, {"ledger": entry(over={"Takes": "See Q1 for it."})}) == []
    assert some(reference_problems(text, {"ledger": entry(over={"Takes": "See Q7."})}), "Q7")


def quoted(takes: str = f"The page says '{QUOTE}'.") -> dict[str, str]:
    return {"sensor": entry("sensor", over={"Takes": takes})}


def quotations(*rows: list[str], bodies: dict[str, str] | None = None) -> list[str]:
    text = index(
        {SECTIONS[7]: md(QUOTATION_COLUMNS, list(rows)) + "\n### Not quotations\n\n0 spans"}
    )
    return quotation_problems(text, bodies if bodies is not None else quoted())


QUOTE_ROW = [QUOTE, "A Tool", "https://example.org/tool", "sensor", "the page"]


def test_a_listed_quotation_is_in_its_entry_with_a_source_url_the_entry_links():
    assert quotations(QUOTE_ROW) == []
    assert some(quotations(at(QUOTE_ROW, 0, "one two three six")), "verbatim")
    assert some(quotations(at(QUOTE_ROW, 2, "https://example.org/other")), "Candidates")
    assert some(quotations(at(QUOTE_ROW, 2, "https://example.org/too")), "Candidates")
    assert some(quotations(at(QUOTE_ROW, 2, "example.org/tool")), "Candidates")
    assert some(quotations(at(QUOTE_ROW, 3, "oracle")), "entry")
    assert some(quotations(at(QUOTE_ROW, 3, "extras")), "fourteen")
    assert some(quotations(at(QUOTE_ROW, 4, "")), "empty")
    assert quotations(QUOTE_ROW, QUOTE_ROW) == []
    text = index(
        {SECTIONS[7]: md(QUOTATION_COLUMNS, [QUOTE_ROW], 3) + "\n### Not quotations\n\n0 spans"}
    )
    assert some(quotation_problems(text, quoted()), "count")


def test_spans_read_single_and_double_quotes_and_not_apostrophes():
    text = "The logs' interface and the player's move: 'one two' and \"three four\" and 'it's'."
    assert spans(text) == ["one two", "three four"]
    assert spans("a 'span, with a comma.' and 'another'") == ["span, with a comma.", "another"]


def test_an_unlisted_quotation_of_four_words_or_more_fails_unless_it_is_byoos_own_text():
    body = quoted()["sensor"]
    never = lambda _: False
    assert some(unlisted_problems("sensor", body, set(), never), "Quotations")
    assert unlisted_problems("sensor", body, {("sensor", QUOTE)}, never) == []
    assert some(unlisted_problems("oracle", body, {("sensor", QUOTE)}, never), "Quotations")
    assert unlisted_problems("sensor", body, set(), lambda q: q == QUOTE) == []
    double = quoted(f'The page says "{QUOTE}".')["sensor"]
    assert some(unlisted_problems("sensor", double, set(), never), "Quotations")
    assert (
        unlisted_problems("sensor", quoted("The page says 'two three'.")["sensor"], set(), never)
        == []
    )
    inventory = entry("sensor", over={"Inventory": f"reuse; `confirmed`; it says '{QUOTE}'."})
    assert unlisted_problems("sensor", inventory, set(), never) == []


def test_the_count_of_other_spans_is_what_the_listed_quotations_leave():
    bodies = quoted(f"'{QUOTE}', 'a term', and \"another term\"; also 'one two'.")
    assert other_spans(bodies, {("sensor", QUOTE)}) == 3
    assert other_spans(bodies, set()) == 4
    assert other_spans({}, set()) == 0


def test_a_sentence_only_in_the_record_or_in_this_check_is_not_byoos_own_text(tmp_path):
    files = {
        "notes/mission-3/research/slots.md": "only the record holds this sentence",
        "tests/scripts/test_research_record.py": "only the check holds this sentence",
        "docs/note.md": "a document of byoo holds this sentence",
    }
    for name, text in files.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text + "\n")
    for command in (["init", "-q"], ["add", "."]):
        subprocess.run(["git", *command], cwd=tmp_path, check=True)
    known = own_text(tmp_path)
    assert known("a document of byoo holds this sentence")
    assert not known("only the record holds this sentence")
    assert not known("only the check holds this sentence")


def test_the_known_text_is_byoos_own_text_outside_the_record_and_this_check():
    known = own_text(ROOT)
    assert known("What a player may do, at which stage, and under what conditions")
    assert known("WHAT A PLAYER MAY DO, AT WHICH STAGE")
    assert not known("zzqx a sentence that no document holds")
    assert not known("a sentence about nothing else, quoted above and below this line")


# --- planted cases: the area files and the entries ---------------------------------------------------


def test_a_good_entry_passes_every_entry_check(repo):
    assert entry_problems("world model", entry(), repo, set()) == []
    assert entry_problems("actuator", actuator(), repo, set()) == []
    none = {"Candidates": NONE_FOUND}
    assert entry_problems("world model", entry(over=none), repo, set()) == []


def test_an_area_file_without_the_entry_of_an_item_fails():
    text = entry("sensor") + entry("oracle")
    problems = area_problems(text, ["sensor", "actuator", "oracle"])
    assert some(problems, "missing") and some(problems, "actuator")


def test_an_area_file_with_a_heading_that_is_no_item_fails():
    text = entry("sensor") + entry("Sensor extras")
    assert some(area_problems(text, ["sensor"]), "Sensor extras")
    assert area_problems(entry("sensor"), ["sensor"]) == []


def test_an_area_file_with_a_repeated_entry_fails():
    assert some(area_problems(entry("sensor") * 2, ["sensor"]), "repeated")


@pytest.mark.parametrize("label", LABELS)
def test_an_entry_missing_a_label_fails(label):
    problems = label_problems(entry(order=[x for x in LABELS if x != label]))
    assert some(problems, "missing") and some(problems, label)


def test_labels_out_of_order_or_repeated_fail():
    swapped = [LABELS[1], LABELS[0], *LABELS[2:]]
    assert some(label_problems(entry(order=swapped)), "order")
    assert some(label_problems(entry(order=[*LABELS, "Takes"])), "repeated")


def test_a_label_inside_a_list_item_counts_and_one_inside_a_sentence_does_not():
    listed = entry().replace("**Takes.**", "- **Takes.**")
    assert label_problems(listed) == []
    inline = entry().replace("**Takes.** ", "See **Takes.** ")
    assert some(label_problems(inline), "Takes")


@pytest.mark.parametrize("read", ["29 Dec 2026", "2026-13-40", "2026-12", "", "12/29/2026"])
def test_a_candidate_whose_read_date_is_not_iso_fails(read):
    row = ROW.replace("2026-12-29", read)
    assert some(candidates_problems(f"\n\n{HEAD}{row}"), "Read")


def test_a_candidate_table_with_other_columns_or_cells_fails():
    assert candidates_problems("\n\n| Candidate | Link |\n|---|---|\n| T | u |\n")
    assert candidates_problems(f"\n\n{HEAD}| Tool | u | MIT | 2026-11-30 |\n")
    assert candidates_problems(f"\n\n{HEAD}{ROW.replace('MIT', '')}")


def test_a_candidate_table_with_a_renamed_column_fails():
    renamed = HEAD.replace("Licence or publisher", "Terms")
    assert some(candidates_problems(f"\n\n{renamed}{ROW}"), "columns")


def test_none_found_needs_a_searched_list_of_three_places():
    assert some(candidates_problems("None found."), "Searched")
    two = "None found.\n\nSearched:\n- the web, for 'a'\n- the index, for 'b'\n"
    assert some(candidates_problems(two), "Searched")
    assert candidates_problems(NONE_FOUND) == []


def test_candidates_with_neither_a_table_nor_none_found_fail():
    assert some(candidates_problems("Several tools exist."), "no candidate table")


def test_a_candidates_table_with_a_header_and_no_rows_and_no_none_found_fails():
    assert some(candidates_problems(f"\n\n{HEAD}"), "no candidate row")
    assert some(candidates_problems(HEAD.splitlines()[0]), "no candidate row")
    assert candidates_problems(f"\n\n{HEAD}{ROW}") == []
    assert candidates_problems(NONE_FOUND) == []


@pytest.mark.parametrize("empty", ["", "   ", ".", "-", " ;. ", "`"])
@pytest.mark.parametrize(
    "label", ["Contract", "Takes", "Departs", "Placement", "Inventory", "Contract faults"]
)
def test_a_field_with_nothing_after_its_label_fails_naming_the_entry_and_the_field(
    label, empty, repo
):
    problems = entry_problems("world model", entry(over={label: empty}), repo, set())
    assert any(p.startswith("world model: ") and label in p for p in problems)


def test_a_path_that_does_not_exist_in_a_contract_fails(repo):
    bad = "Stated from `spec/logical/missing.py`."
    assert some(contract_problems(bad, repo), "spec/logical/missing.py")
    assert some(contract_problems("Stated from `../outside.md`.", repo), "outside.md")
    assert contract_problems("Stated from `MISSION-3.md#r-11` and R-11.", repo) == []


def test_a_contract_that_cites_no_path_fails(repo):
    assert some(contract_problems("It holds facts. See R-11.", repo), "no path")


def test_a_path_that_does_not_exist_in_an_inventory_field_fails(repo):
    bad = "reuse `spec/logical/gone.py`; `confirmed`, as it was."
    assert some(inventory_problems(bad, repo), "gone.py")


def test_an_inventory_path_may_be_read_at_a_commit_that_has_it():
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()
    here = f"learn from `{head}:AGENTS.md`; `confirmed`."
    assert inventory_problems(here, ROOT) == []
    assert some(inventory_problems(f"learn from `{head}:NOPE.md`; `changed`.", ROOT), "NOPE.md")
    assert some(inventory_problems("learn from `0123456:AGENTS.md`; `changed`.", ROOT), "AGENTS.md")


def test_an_inventory_field_without_a_disposition_or_a_verdict_fails(repo):
    assert some(inventory_problems("`spec/logical/a.py`; `confirmed`.", repo), "disposition")
    assert some(inventory_problems("reuse `spec/logical/a.py`.", repo), "confirmed")
    assert inventory_problems("gap: none; `changed` from the mission's R-17.", repo) == []


@pytest.mark.parametrize("value", PLACEMENTS)
def test_each_of_the_five_placements_passes(value):
    assert placement_problems(f"`{value}`; because the reason is given here.") == []


@pytest.mark.parametrize(
    "bad",
    ["`somewhere`; the reason is here.", "adapters; the reason is here.", "`core`", "`core`; ok"],
)
def test_a_placement_outside_the_five_or_without_a_reason_fails(bad):
    assert placement_problems(bad)


@pytest.mark.parametrize("label", ["Candidates", "Takes", "Departs"])
def test_the_actuators_entry_needs_a_receipts_part_in_each_field(label):
    text = actuator(
        {label: "No part is labelled." if label != "Candidates" else f"\n\n{HEAD}{ROW}"}
    )
    problems = receipts_problems("actuator", text)
    assert some(problems, "Receipts") and some(problems, label)
    assert receipts_problems("sensor", entry("sensor")) == []


HIDDEN = ["<!-- TODO -->", "<!--\nTODO\n-->", "<br>", "<b></b>", "&nbsp;", "&#160; <i> </i>"]


@pytest.mark.parametrize("hidden", HIDDEN)
def test_a_field_or_receipts_part_with_only_markup_is_empty_and_with_text_beside_it_is_not(
    hidden, repo
):
    takes = entry_problems("world model", entry(over={"Takes": hidden}), repo, set())
    assert any("Takes" in p and "empty" in p for p in takes)
    part = actuator({"Takes": f"Typed. **Receipts.** {hidden}"})
    assert any(
        "Takes" in p and "Receipts" in p for p in entry_problems("actuator", part, repo, set())
    )
    for text in (f"Typed blocks. {hidden}", f"{hidden} Typed blocks."):
        assert entry_problems("world model", entry(over={"Takes": text}), repo, set()) == []
        part = actuator({"Takes": f"Typed. **Receipts.** {text}"})
        assert entry_problems("actuator", part, repo, set()) == []


@pytest.mark.parametrize("label", ["Candidates", "Takes", "Departs"])
@pytest.mark.parametrize("empty", ["", " ", " ."])
def test_the_actuators_receipts_part_may_not_be_empty(label, empty, repo):
    bare = {"Candidates": f"\n\n{HEAD}{ROW}\n\n**Receipts.**"}.get(label, "Typed. **Receipts.**")
    problems = entry_problems("actuator", actuator({label: bare + empty}), repo, set())
    assert any(
        p.startswith("actuator: ") and label in p and "Receipts" in p and "empty" in p
        for p in problems
    )


# Three holes in the form: a Link cell that links nothing, an Inventory with no path or quotation, a header-only
# Receipts table. Each planted entry has that one fault.


@pytest.mark.parametrize("cell", ["-", "n/a", "see the page", "`-`"])
def test_a_candidate_row_whose_link_cell_is_not_a_link_fails(cell):
    row = ROW.replace("https://example.org/tool", cell)
    assert some(candidates_problems(f"\n\n{HEAD}{row}"), "Link")
    assert some(candidate_table_problems(tables(f"{HEAD}{row}".splitlines())[0]), "Link")


@pytest.mark.parametrize(
    "cell",
    [
        "https://example.org/a ; https://example.org/b",
        "`spec/logical/a.py`",
        "notes/mission-3/research/README.md",
        "`MISSION-3.md`",
    ],
)
def test_a_link_cell_with_urls_or_a_repository_path_is_accepted(cell):
    row = ROW.replace("https://example.org/tool", cell)
    assert candidates_problems(f"\n\n{HEAD}{row}") == []


@pytest.mark.parametrize(
    "content", ["reuse. confirmed.", "gap. `changed`.", "learn from; confirmed"]
)
def test_an_inventory_with_no_path_and_no_quoted_disposition_fails(content, repo):
    assert some(inventory_problems(content, repo), "quoted disposition")


@pytest.mark.parametrize(
    "content",
    [
        "reuse `spec/logical/a.py`; `confirmed`.",
        "reuse; `confirmed`; the inventory says 'the potential is the core'.",
        'learn from; `confirmed`; the inventory says "a seed".',
    ],
)
def test_an_inventory_with_a_path_or_a_quoted_disposition_alone_is_accepted(content, repo):
    assert inventory_problems(content, repo) == []


def test_a_receipts_table_with_no_data_row_fails_though_another_table_has_rows():
    bare = f"\n\n{HEAD}{ROW}\n\n**Receipts.**\n\n{HEAD}"
    problems = receipts_problems("actuator", actuator({"Candidates": bare}))
    assert some(problems, "Candidates") and some(problems, "Receipts") and some(problems, "row")
    assert receipts_problems("actuator", actuator()) == []


@pytest.mark.parametrize("content", ["F1", "`F1`, `F2`", "none", "`none`", "`none`."])
def test_contract_faults_naming_none_or_ids_pass_before_the_table_has_rows(content):
    assert faults_problems(content, set()) == []


@pytest.mark.parametrize(
    "content", ["maybe", "", "`none`, `F1`", "F", "no fault found", "F1 is wrong"]
)
def test_contract_faults_neither_none_nor_an_id_fail(content):
    assert faults_problems(content, set())


def test_an_id_that_is_no_row_of_the_faults_table_fails_once_it_has_rows():
    assert faults_problems("`F1`", {"F1", "F2"}) == []
    assert some(faults_problems("`F1`, `F3`", {"F1", "F2"}), "F3")
    assert faults_problems("`none`", {"F1"}) == []


ENTRY_FAULTS = {
    "a label missing from the entry": (
        "world model",
        lambda: entry(order=[label for label in LABELS if label != "Takes"]),
        "missing label: Takes",
    ),
    "a missing path in Contract": (
        "world model",
        lambda: entry(over={"Contract": "Stated from `spec/logical/gone.py`."}),
        "gone.py",
    ),
    "a bad Read date in Candidates": (
        "world model",
        lambda: entry(over={"Candidates": f"\n\n{HEAD}{ROW.replace('2026-12-29', 'Dec 29')}"}),
        "Read date",
    ),
    "a placement outside the five": (
        "world model",
        lambda: entry(over={"Placement": "`somewhere`; the reason is given here."}),
        "Placement",
    ),
    "an inventory with no verdict": (
        "world model",
        lambda: entry(over={"Inventory": "reuse `spec/logical/a.py`."}),
        "confirmed",
    ),
    "a Contract faults value that is no id": (
        "world model",
        lambda: entry(over={"Contract faults": "maybe"}),
        "Contract faults",
    ),
    "the actuator without a Receipts part": (
        "actuator",
        lambda: actuator({"Takes": "No part is labelled."}),
        "Receipts",
    ),
}


@pytest.mark.parametrize("fault", list(ENTRY_FAULTS))
def test_entry_problems_report_each_fault_with_the_entrys_name_in_front(fault, repo):
    name, build, word = ENTRY_FAULTS[fault]
    problems = entry_problems(name, build(), repo, set())
    assert some(problems, word)
    assert all(problem.startswith(f"{name}: ") for problem in problems)


# --- the real record: the index ----------------------------------------------------------------------


@pytest.fixture(scope="module")
def index_text() -> str:
    assert INDEX.is_file(), "notes/mission-3/research/README.md is missing"
    return INDEX.read_text()


def test_the_index_has_its_sections_in_order(index_text):
    assert heading_problems(index_text) == []


def test_the_index_lists_the_fourteen_items_once_each_with_their_entries(index_text):
    assert item_table_problems(index_text) == []


def test_the_index_has_the_overlaps_and_section_6_tables(index_text):
    assert table_problems(index_text) == []


def test_the_index_has_one_machine_learning_section_with_dated_candidates(index_text):
    assert ml_problems(index_text) == []


def test_the_index_states_its_sources_once_and_in_the_one_form(index_text):
    assert sources_problems(index_text) == []


# --- the real record: the slots file ---------------------------------------------------------------------
SLOTS = RESEARCH / "slots.md"
SLOT_ITEMS = [name for name, kind in ITEMS.items() if kind == "slot"]


def test_the_slots_file_holds_the_entries_of_all_seven_slots_in_form(index_text):
    assert SLOTS.is_file(), "notes/mission-3/research/slots.md is missing"
    text = SLOTS.read_text()
    assert len(SLOT_ITEMS) == 7
    assert area_problems(text, SLOT_ITEMS) == []
    ids = fault_ids(index_text)
    for heading, body in entries(text):
        assert entry_problems(heading, body, ROOT, ids) == []


# --- the real record: the hookups --------------------------------------------------------------------


def test_the_hookups_file_has_one_entry_for_each_hookup_in_the_one_form(index_text):
    path = RESEARCH / AREA["hookup"]
    assert path.is_file(), "notes/mission-3/research/hookups.md is missing"
    text = path.read_text()
    hookups = [name for name, kind in ITEMS.items() if kind == "hookup"]
    problems = area_problems(text, hookups)
    for heading, body in entries(text):
        problems += entry_problems(heading, body, ROOT, fault_ids(index_text))
    assert problems == [], "\n".join(problems)


# --- the real record: the gaps' entries --------------------------------------------------------------

GAPS = [name for name, kind in ITEMS.items() if kind == "gap"]


def test_the_gaps_file_has_one_entry_for_each_gap_and_each_entry_is_in_form():
    path = RESEARCH / AREA["gap"]
    assert path.is_file(), "notes/mission-3/research/gaps.md is missing"
    text = path.read_text()
    assert area_problems(text, GAPS) == []
    ids = fault_ids(INDEX.read_text())
    assert [p for name, body in entries(text) for p in entry_problems(name, body, ROOT, ids)] == []


# --- the real record: the discoveries, the dispositions and the quotations -----------------------------


@pytest.fixture(scope="module")
def bodies() -> dict[str, str]:
    """Every entry of the three area files, by item name."""
    return {
        name: body
        for file in AREA.values()
        for name, body in entries((RESEARCH / file).read_text())
    }


def test_the_index_lists_each_contract_fault_once_with_its_evidence_and_a_proposed_home(index_text):
    problems = discovery_problems(index_text, SECTIONS[4], FAULT_COLUMNS, "F", ROOT)
    assert problems == [], "\n".join(problems)


def test_the_index_lists_each_new_question_once_with_its_evidence_and_a_proposed_home(index_text):
    problems = discovery_problems(index_text, SECTIONS[6], QUESTION_COLUMNS, "Q", ROOT)
    assert problems == [], "\n".join(problems)


def test_the_index_accounts_for_the_inventory_dispositions_the_research_changed(index_text, bodies):
    inventory = {name: dict(fields(body)).get("Inventory", "") for name, body in bodies.items()}
    problems = disposition_problems(index_text, inventory)
    assert problems == [], "\n".join(problems)


def test_every_contract_faults_field_names_the_faults_of_its_item_and_each_question_id_is_a_row(
    index_text, bodies
):
    named = {name: dict(fields(body)).get("Contract faults", "") for name, body in bodies.items()}
    problems = binding_problems(index_text, named) + reference_problems(index_text, bodies)
    assert problems == [], "\n".join(problems)


def test_every_quotation_in_the_record_is_listed_with_its_source_or_is_byoos_own_text(
    index_text, bodies
):
    problems = quotation_problems(index_text, bodies)
    rows, _ = table_in(index_text, SECTIONS[7], QUOTATION_COLUMNS)
    listed = {(row[3], row[0]) for row in rows}
    known = own_text(ROOT)
    for name, body in bodies.items():
        problems += unlisted_problems(name, body, listed, known)
    problems += count_problems(index_text, SECTIONS[7], other_spans(bodies, listed), "spans?")
    assert problems == [], "\n".join(problems)
