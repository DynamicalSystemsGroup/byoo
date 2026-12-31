"""The design record (notes/mission-3/design/) keeps one form, and this check reads it.

The record is an index (README.md) of twenty items and five requests to the chief engineer, one per batch, holding
fifteen questions and one notice. The checks are functions of a text (and a repository root, where a contract, a
path, a symbol or a test is cited), so that each is shown on a small planted case to fail on the fault it is for.
What the record must hold (the twenty ids, their kinds and questions, the five files, the labels and the columns)
is written here as data, from the scope and the breakdown, and never read from the record.

The real tests read the index (`index_problems`, which covers its twenty rows against the data) and every request
file that exists. That every id stands in a question or notice, and that each index row names the same contracts as
its question's Contract cell, are bound without a condition.

Evidence for F5, Q3 and RK: the research record's row or the code inventory's section, plus the `spec/` symbol; RK
may instead cite the tests that the examples record cites for Q2, which show `cannot be determined` as the only
result for a lost receipt.
"""

from __future__ import annotations

import ast
import difflib
import io
import re
import subprocess
import tarfile
from collections import Counter
from collections.abc import Iterable
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "notes" / "mission-3" / "design"
INDEX = DESIGN / "README.md"
REQUESTS_DIR = DESIGN / "requests"
CONTRACTS = "notes/mission-2/architecture/contracts/README.md"
EXAMPLES = "notes/mission-3/examples/README.md"
DECISIONS = "work-packages/MISSION-3-decisions.md"

# id -> (kind, question): from the scope's R-1 and the breakdown's table, in its order
ITEMS = {
    "Q1": ("change", "1.1"),
    "X7": ("change", "1.2"),
    "F1": ("change", "1.3"),
    "Q8": ("new", "1.3"),
    "F2": ("change", "1.4"),
    "F6": ("none", "notice 2"),
    "X1": ("ruling", "2.1"),
    "X2": ("change", "2.2"),
    "X3": ("change", "2.2"),
    "Q9": ("new", "3.1"),
    "F3": ("change", "4.1"),
    "F4": ("ruling", "4.2"),
    "Q2": ("change", "4.3"),
    "RK": ("change", "4.4"),
    "X4": ("change", "4.5"),
    "X5": ("change", "4.5"),
    "Q3": ("ruling", "4.6"),
    "Q7": ("change", "5.1"),
    "X6": ("change", "5.1"),
    "F5": ("change", "5.2"),
}
KINDS = ["change", "new", "ruling", "none"]
RECORD_IDS = {"F5", "Q3", "RK"}  # evidence may be a record row and a symbol instead of a test
ALSO_CITES = {"RK": ["Q2"]}  # RK may cite the tests that the examples record cites for Q2
REQUEST_FILES = {
    1: "1-declaration.md",
    2: "2-metrics.md",
    3: "3-playbooks.md",
    4: "4-hookups.md",
    5: "5-ledger-and-logs.md",
}
FINDINGS_FILE = (
    "6-phase-3-findings.md"  # batch 6 is read from the index's Findings table, not from ITEMS
)
FINDINGS = 14  # the findings whose Request cell names a question of request 6
FINDINGS_COLUMNS = ["id", "finding", "study", "request", "ruling"]
FINDING_ID = re.compile(r"\bS\d+ F\d+(?: \(remainder\))?|\bV\d\b")
IN_SIX = re.compile(r"request 6, (6\.\d+)")
QUESTIONS, NOTICES = 15, 1
TOTALS = ["fifteen questions and one notice", "change 14, new 2, ruling 3, none 1"]
QUESTION_LABELS = ["Items", "Contract", "Question", "Evidence", "Options", "What a ruling changes"]
NOTICE_LABELS = ["Items", "Contract", "Evidence", "What changes"]
ALL_LABELS = [*QUESTION_LABELS, "What changes"]
INDEX_COLUMNS = [
    "id",
    "name",
    "source",
    "kind",
    "contract touched",
    "question",
    "ruling",
    "status",
]
STATUSES = ["asked", "ruled", "applied"]
BATCH_COLUMNS = ["batch", "request", "sitting", "sent", "contract area", "questions", "notices"]
SITTINGS = {
    1: "first",
    2: "second",
    3: "second",
    4: "second",
    5: "second",
}  # batch 1 alone, then 2 to 5 together
SECTIONS = [
    "What this record is",
    "The kinds",
    "The sittings",
    "Items",
    "Batches",
    "The form of a request",
    "Sources",
]
SOURCES_STATEMENT = "No private source was read."

LABEL = re.compile(rf"^[ \t]*\*\*({'|'.join(ALL_LABELS)})[.:]?\*\*", re.MULTILINE)
ID = re.compile(r"\b(?:[FQX]\d|RK)\b")
CONTRACT_ID = re.compile(r"\bC-[PKB]\d+")
VERSIONED = re.compile(r"(C-[PKB]\d+) \(Version ([\d.]+)\)")
TEST_REF = re.compile(r"(tests/[\w/]+\.py)::(test_\w+)")
SPEC_REF = re.compile(r"`(spec/[^`\s]+)`")
LINE_SUFFIX = re.compile(r":\d+(?:-\d+)?$")
TIME = re.compile(r"(?:(?:[A-Z][a-z]{2} )?\d{1,2} [A-Z][a-z]{2} \d{4}, )?\d{2}:\d{2}")
QUESTION_HEAD = re.compile(r"^### (\d+)\.(\d+) \S")
NOTICE_HEAD = re.compile(r"^### Notice: (\S+)$")
OPTION = re.compile(r"^\s*[-*]?\s*\(([a-z])\)", re.MULTILINE)
BEARS = re.compile(r"bears on[^\n]*?(?=\.\s|\.$|$)", re.MULTILINE)  # to a full stop or line end
CITED = re.compile(r"\b(\d\.\d)\b(?: as ruled \((\d{2}:\d{2})\))?")
RECORDS = ("notes/mission-3/research/README.md", "notes/mission-3/code-inventory.md")
# the record, and the marker in it, that holds each id whose evidence is a record
RECORD_HOLDS = {
    "F5": (RECORDS[0], "| F5 |"),
    "Q3": (RECORDS[0], "| Q3 |"),
    "RK": (RECORDS[1], "R-5"),
}
REQUESTS_REL = "notes/mission-3/design/requests/"
SENT_CELL = re.compile(r"[0-9a-f]{7,40}|unsent")
RULED_ROW = "| **Ruled** |"
# what a sent request is read against, at its commit: the contracts, spec/, the examples and the records
AT_SENT = [str(Path(CONTRACTS).parent), "spec", "tests/contract_examples", EXAMPLES, *RECORDS]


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


def read(root: Path, rel: str) -> str:
    """The text of `rel` under `root`, or an empty text where the file is absent."""
    path = root / rel
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def defined_names(path: Path) -> set[str]:
    """The names a Python file defines: functions, classes and assigned names, at any depth."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names |= {t.id for t in node.targets if isinstance(t, ast.Name)}
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names


def contracts(root: Path) -> dict[str, tuple[str, str | None]]:
    """Each contract id of the contracts README's table -> (its file, the Version line of its section)."""
    found: dict[str, tuple[str, str | None]] = {}
    body, _ = table_in(
        section(read(root, CONTRACTS), "1. The ids"), "ids", ["id", "contract", "file", "unit"]
    )
    folder = Path(CONTRACTS).parent
    for row in body:
        text = read(root, str(folder / plain(row[2])))
        mine = re.search(rf"^## {row[0]}\b.*?(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
        version = (
            re.search(r"\*\*Version\.\*\*\s*([\d.]+?)\.?\s*$", mine.group(0), re.MULTILINE)
            if mine
            else None
        )
        found[row[0]] = (plain(row[2]), version.group(1) if version else None)
    return found


REVISION = re.compile(r"^\*\*Revision [\d.]+ to ([\d.]+)[ (]", re.MULTILINE)


def reached(root: Path, cid: str) -> set[str]:
    """The Versions the contract's own Revision lines record as reached."""
    body, _ = table_in(
        section(read(root, CONTRACTS), "1. The ids"), "ids", ["id", "contract", "file", "unit"]
    )
    for row in body:
        if row[0] == cid:
            text = read(root, str(Path(CONTRACTS).parent / plain(row[2])))
            mine = re.search(rf"^## {cid}\b.*?(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
            return {"0.1", *REVISION.findall(mine.group(0))} if mine else set()
    return set()


# --- the checks: references ------------------------------------------------------------------------


def spec_problems(text: str, root: Path) -> list[str]:
    """What is wrong with the `spec/` references in a text: a path or a `path::Symbol` that does not resolve."""
    problems: list[str] = []
    for ref in SPEC_REF.findall(text):
        if LINE_SUFFIX.search(ref):
            problems.append(f"{ref}: cites a line number, and a symbol is cited by name")
            continue
        path, _, symbol = ref.partition("::")
        if not (root / path).exists():
            problems.append(f"{ref}: no such path")
        elif symbol and not path.endswith(".py"):
            problems.append(f"{ref}: a symbol is named in a file that is not Python")
        elif symbol and symbol not in defined_names(root / path):
            problems.append(f"{ref}: {symbol} is not defined in {path}")
    return problems


def contract_id_problems(text: str, root: Path) -> list[str]:
    """What is wrong with the contract ids in a text: one that the contracts README's table does not list."""
    known = contracts(root)
    return [
        f"{c}: not a contract id of the contracts README"
        for c in sorted(set(CONTRACT_ID.findall(text)))
        if c not in known
    ]


def contract_cell_problems(text: str, root: Path, live: Path | None = None) -> list[str]:
    """What is wrong with a Contract cell: ids not in the table, a Version that is not the contract's, or nothing cited.

    With `live` (an applied item's cell), a Version is not read against `root`'s contract but against the Revision
    lines of the contract under `live`, which must record it as reached.
    """
    seen = live if live is not None else root
    known = contracts(seen)
    problems = contract_id_problems(text, seen)
    versioned = VERSIONED.findall(text)
    for cid, version in versioned:
        if live is not None:
            if cid in known and version not in reached(live, cid):
                problems.append(
                    f"{cid}: Version {version} is recorded as reached by no revision line"
                )
        elif cid in known and known[cid][1] != version:
            problems.append(
                f"{cid}: Version {version} is not the contract's Version {known[cid][1]}"
            )
    if not versioned and not re.search(r"\bnone\b", text, re.IGNORECASE):
        problems.append("Contract: cites no `C-xx (Version n)` and does not say none")
    return problems + spec_problems(text, root)


def cited_for(root: Path) -> dict[str, set[str]]:
    """Each id -> the tests the examples record cites for it: its results row, and for X1 to X7 its discoveries row in order."""
    text = read(root, EXAMPLES)
    found: dict[str, set[str]] = {}
    for row in table_in(
        section(text, "Results"),
        "Results",
        ["id", "game", "kind", "test", "contract path", "read against", "proposed home"],
    )[0]:
        found[plain(row[0])] = {"::".join(m) for m in TEST_REF.findall(row[3])}
    cols = ["kind", "name", "date", "item", "evidence", "proposed home"]
    for i, row in enumerate(table_in(section(text, "Discoveries"), "Discoveries", cols)[0], 1):
        found[f"X{i}"] = {"::".join(m) for m in TEST_REF.findall(row[4])}
    return found


def evidence_problems(text: str, items: list[str], root: Path) -> list[str]:
    """What is wrong with an Evidence cell: a test not defined or not cited for the question's ids, or no evidence at all."""
    problems: list[str] = []
    cited = cited_for(root)
    allowed = set().union(
        *(cited.get(i, set()) for i in [*items, *[x for i in items for x in ALSO_CITES.get(i, [])]])
    )
    good = 0
    for path, func in TEST_REF.findall(text):
        ref = f"{path}::{func}"
        if not (root / path).is_file() or func not in defined_names(root / path):
            problems.append(f"{ref}: not defined")
        elif ref not in allowed:
            problems.append(f"{ref}: not cited in the examples record for {', '.join(items)}")
        else:
            good += 1
    record = bool(items) and all(
        i in RECORD_HOLDS
        and RECORD_HOLDS[i][0] in text
        and RECORD_HOLDS[i][1] in read(root, RECORD_HOLDS[i][0])
        for i in items
    )
    symbol = any("::" in ref for ref in SPEC_REF.findall(text))
    if not good and not (set(items) <= RECORD_IDS and record and symbol) and not problems:
        problems.append(
            "Evidence: no pinned test, and no record row with a spec/ symbol (F5, Q3 and RK only)"
        )
    return problems + spec_problems(text, root)


# --- the checks: the index -------------------------------------------------------------------------


def index_problems(text: str, root: Path, at_sent: dict[int, Path] | None = None) -> list[str]:
    """What is wrong with the index: its sections, the twenty rows against the data, and its batches table.

    `at_sent` maps a batch to the tree its request was sent at; the contract cells of that batch's items are read
    against it, and the others against `root`.
    """
    problems: list[str] = []
    found = headings(text)
    if found != SECTIONS:
        problems.append(f"sections must be {', '.join(SECTIONS)} in order, not {', '.join(found)}")
    lines = section(text, "Sources")
    if lines is not None and SOURCES_STATEMENT not in [x.strip() for x in lines]:
        problems.append(f"Sources must say: {SOURCES_STATEMENT}")
    body, shape = table_in(section(text, "Items"), "Items", INDEX_COLUMNS)
    problems += shape
    seen = Counter(plain(row[0]) for row in body)
    problems += [f"{i}: repeated in the index" for i, n in seen.items() if n > 1]
    problems += [f"{i}: missing from the index" for i in ITEMS if i not in seen and not shape]
    for row in body:
        ident = plain(row[0])
        cell = dict(zip(INDEX_COLUMNS, row, strict=True))
        if ident not in ITEMS:
            problems.append(f"{ident}: not one of the twenty ids")
            continue
        kind, question = ITEMS[ident]
        if plain(cell["kind"]) not in KINDS:
            problems.append(
                f"{ident}: kind {plain(cell['kind'])!r} is not one of {', '.join(KINDS)}"
            )
        elif plain(cell["kind"]) != kind:
            problems.append(f"{ident}: kind is {plain(cell['kind'])}, not {kind}")
        if plain(cell["question"]) != question:
            problems.append(f"{ident}: question is {plain(cell['question'])}, not {question}")
        ruling = plain(cell["ruling"])
        if ruling != "asked" and not TIME.fullmatch(ruling):
            problems.append(f"{ident}: ruling {ruling!r} must be asked or a time")
        if plain(cell["status"]) not in STATUSES:
            problems.append(
                f"{ident}: status {plain(cell['status'])!r} is not one of {', '.join(STATUSES)}"
            )
        batch = int(re.sub(r"\D.*", "", question.removeprefix("notice ")))
        problems += [
            f"{ident}: {p}"
            for p in contract_cell_problems(
                cell["contract touched"],
                (at_sent or {}).get(batch, root),
                root if plain(cell["status"]) == "applied" else None,
            )
        ]
    batches, shape = table_in(section(text, "Batches"), "Batches", BATCH_COLUMNS)
    problems += shape
    batches = [
        r for r in batches if plain(r[0]) in map(str, REQUEST_FILES)
    ]  # batch 6: findings_problems
    files = [plain(r[1]) for r in batches]
    if not shape and files != list(REQUEST_FILES.values()):
        problems.append(f"Batches: the requests must be {', '.join(REQUEST_FILES.values())}")
    places = {q for _, q in ITEMS.values()}
    for r in batches:
        n = plain(r[0])
        if n.isdigit() and plain(r[2]) != SITTINGS.get(int(n)):
            problems.append(f"Batches: batch {n} is in the {SITTINGS.get(int(n))} sitting")
        if not SENT_CELL.fullmatch(plain(r[3])):
            problems.append(f"Batches: batch {n}: sent must be a short commit or unsent")
        want = (
            str(sum(1 for q in places if q.startswith(f"{n}."))),
            str(sum(1 for q in places if q == f"notice {n}")),
        )
        if (plain(r[5]), plain(r[6])) != want:
            problems.append(f"Batches: batch {n} has {want[0]} questions and {want[1]} notices")
    lines = section(text, "Batches") or []
    for stated in TOTALS:
        if not any(stated in line for line in lines):
            problems.append(f"Batches: the totals must say: {stated}")
    return problems


# --- the checks: a request as sent ----------------------------------------------------------------


class GitRepo:
    """A repository read at a commit: `show` a path, `export` paths to a folder, test for an ancestor of HEAD."""

    def __init__(self, root: Path):
        self.root = root

    def _git(self, *args: str) -> subprocess.CompletedProcess[bytes]:
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True, check=False)

    def exists(self, commit: str) -> bool:
        return self._git("rev-parse", "--verify", "-q", f"{commit}^{{commit}}").returncode == 0

    def is_ancestor(self, commit: str) -> bool:
        return self._git("merge-base", "--is-ancestor", commit, "HEAD").returncode == 0

    def show(self, commit: str, path: str) -> str | None:
        done = self._git("show", f"{commit}:{path}")
        return done.stdout.decode("utf-8") if done.returncode == 0 else None

    def export(self, commit: str, paths: Iterable[str], dest: Path) -> None:
        done = self._git("archive", commit, "--", *paths)
        with tarfile.open(fileobj=io.BytesIO(done.stdout)) as tar:
            tar.extractall(dest, filter="data")


def sittings(text: str) -> dict[int, str]:
    """Each batch -> its sitting."""
    rows, _ = table_in(section(text, "Batches"), "Batches", BATCH_COLUMNS)
    return {int(plain(r[0])): plain(r[2]) for r in rows if plain(r[0]).isdigit()}


def sent_cells(text: str) -> dict[int, str]:
    """Each batch -> its `sent` cell: a short commit or `unsent`."""
    rows, _ = table_in(section(text, "Batches"), "Batches", BATCH_COLUMNS)
    return {int(plain(r[0])): plain(r[3]) for r in rows if plain(r[0]).isdigit()}


def ruled_row_ok(row: str) -> bool:
    """Whether a Ruled row is one table row that names a time as hh:mm and the decisions file."""
    return (
        bool(re.fullmatch(r"\| \*\*Ruled\*\* \| .* \|", row.strip()))
        and bool(re.search(r"\b\d{2}:\d{2}\b", row))
        and "MISSION-3-decisions.md" in row
    )


def only_ruled_added(name: str, sent: str, live: str) -> list[str]:
    """What the live request changed since it was sent, other than one `| **Ruled** |` row."""
    problems: list[str] = []
    old, new = sent.splitlines(), live.splitlines()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(
        None, old, new, autojunk=False
    ).get_opcodes():
        if tag != "equal":
            problems += [f"{name}: a sent line changed or went: {x[:60]!r}" for x in old[i1:i2]]
            problems += [
                f"{name}: a line was added after it was sent, other than a Ruled row: {x[:60]!r}"
                for x in new[j1:j2]
                if not x.startswith(RULED_ROW)
            ]
    problems += [
        f"{name}: a Ruled row must be `| **Ruled** | ... |` naming a time as hh:mm and MISSION-3-decisions.md"
        for x in new
        if x.startswith(RULED_ROW) and x not in old and not ruled_row_ok(x)
    ]
    ruled = sum(1 for x in new if x.startswith(RULED_ROW))
    if ruled > 1:
        problems.append(f"{name}: {ruled} Ruled rows, and a sent request takes at most one")
    return problems


def sent_view(
    index_text: str, live: dict[str, str], repo, root: Path, work: Path
) -> tuple[dict[str, str], dict[int, Path], list[str]]:
    """The requests as they are read, the trees they are read against, and what is wrong with their sending.

    A batch whose `sent` cell is a commit is read as its request stood at that commit, against the tree there;
    a batch that is `unsent` is read live. `repo` has `exists`, `is_ancestor`, `show` and `export`.
    """
    decided = [r for t in tables(read(root, DECISIONS).splitlines()) for r in t[2:]]
    texts, trees, problems = dict(live), {}, []
    for batch, cell in sent_cells(index_text).items():
        name = REQUEST_FILES.get(batch)
        if name is None or not re.fullmatch("[0-9a-f]{7,40}", cell):
            continue
        if not repo.exists(cell) or not repo.is_ancestor(cell):
            problems.append(f"batch {batch}: {cell} is not a commit that HEAD has as an ancestor")
            continue
        sitting = sittings(index_text)[batch]
        if not any(
            re.search(r"\bsent\b", r[1])
            and re.search(rf"\b{sitting}\b", r[1])
            and cell in "|".join(r)
            for r in decided
            if len(r) > 1
        ):
            problems.append(
                f"batch {batch}: no row of {DECISIONS} whose title says sent in the {sitting} "
                f"sitting names {cell}"
            )
        sent = repo.show(cell, REQUESTS_REL + name)
        if sent is None:
            problems.append(f"batch {batch}: {name} is not at {cell}")
            continue
        texts[name] = sent
        if cell not in trees:
            trees[cell] = work / cell
            repo.export(cell, AT_SENT, trees[cell])
        if name in live:
            problems += only_ruled_added(name, sent, live[name])
    return texts, {b: trees[c] for b, c in sent_cells(index_text).items() if c in trees}, problems


# --- the checks: a request -------------------------------------------------------------------------


def blocks(text: str) -> list[tuple[str, str]]:
    """The `### ` blocks of a request as (heading, body)."""
    parts = re.split(r"^(### .*)$", text, flags=re.MULTILINE)
    return [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def label_texts(body: str) -> tuple[list[str], dict[str, str]]:
    """The bold labels of a block in order, and the text under each (its first use)."""
    marks = list(LABEL.finditer(body))
    out: dict[str, str] = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        out.setdefault(m.group(1), body[m.end() : end].strip())
    return [m.group(1) for m in marks], out


def label_problems(found: list[str], want: list[str]) -> list[str]:
    """What is wrong with a block's labels: one missing, repeated, out of order or not allowed."""
    if found == want:
        return []
    problems = [f"missing label: {x}" for x in want if x not in found]
    problems += [f"repeated label: {x}" for x, n in Counter(found).items() if n > 1]
    problems += [f"label not allowed here: {x}" for x in found if x not in want]
    if not problems:
        problems.append(
            f"labels out of order: {', '.join(found)}; they must stand {', '.join(want)}"
        )
    return problems


def ids_of(items: str) -> list[str]:
    """The ids named in an Items cell."""
    return ID.findall(items)


def options_problems(options: str, changes: str) -> list[str]:
    """What is wrong with the options: not two to four, not lettered a, b, c, or without a line in the ruling section."""
    letters = OPTION.findall(options)
    problems: list[str] = []
    if not 2 <= len(letters) <= 4:
        problems.append(f"Options: {len(letters)} lettered options, and there must be two to four")
    if letters != [chr(97 + i) for i in range(len(letters))]:
        problems.append(f"Options: letters are {', '.join(letters)}, and must run a, b, c")
    ruled = OPTION.findall(changes)
    problems += [
        f"option ({x}): no line under What a ruling changes" for x in letters if x not in ruled
    ]
    problems += [f"ruling line ({x}): no such option" for x in ruled if x not in letters]
    return problems


def block_problems(heading: str, body: str, batch: int, root: Path) -> list[str]:
    """What is wrong with one question or notice of a request."""
    found, texts = label_texts(body)
    notice = NOTICE_HEAD.match(heading)
    head = QUESTION_HEAD.match(heading)
    if notice is None and head is None:
        return [f"{heading}: a heading must be `### n.m <name>` or `### Notice: <id>`"]
    problems: list[str] = []
    if head and int(head.group(1)) != batch:
        problems.append(f"{heading}: question {head.group(1)}.{head.group(2)} is in batch {batch}")
    problems += [
        f"{heading}: {p}"
        for p in label_problems(found, NOTICE_LABELS if notice else QUESTION_LABELS)
    ]
    items = ids_of(texts.get("Items", ""))
    if not items:
        problems.append(f"{heading}: Items names no id")
    problems += [f"{heading}: {p}" for p in contract_cell_problems(texts.get("Contract", ""), root)]
    problems += [
        f"{heading}: {p}" for p in evidence_problems(texts.get("Evidence", ""), items, root)
    ]
    if head:
        if not texts.get("Question", "").endswith("?"):
            problems.append(f"{heading}: the Question cell must end in a question mark")
        problems += [
            f"{heading}: {p}"
            for p in options_problems(
                texts.get("Options", ""), texts.get("What a ruling changes", "")
            )
        ]
    return problems


def request_problems(name: str, text: str, root: Path) -> list[str]:
    """What is wrong with the request file `name`: each of its questions and notices."""
    batch = int(name.split("-")[0])
    found = blocks(text)
    problems = [] if found else [f"{name}: no question or notice"]
    for heading, body in found:
        problems += block_problems(heading, body, batch, root)
    return problems


def placements(requests: dict[str, str]) -> list[tuple[str, str]]:
    """Every (id, place) the requests give: place is `n.m` for a question, `notice n` for a notice."""
    out: list[tuple[str, str]] = []
    for name, text in requests.items():
        batch = name.split("-")[0]
        for heading, body in blocks(text):
            head = QUESTION_HEAD.match(heading)
            place = f"{head.group(1)}.{head.group(2)}" if head else f"notice {batch}"
            out += [(i, place) for i in ids_of(label_texts(body)[1].get("Items", ""))]
    return out


def cross_problems(requests: dict[str, str]) -> list[str]:
    """What is wrong across the requests: an id placed in none or two, the counts, an id in a place the data does not give."""
    problems: list[str] = []
    placed = placements(requests)
    where: dict[str, list[str]] = {}
    for ident, place in placed:
        where.setdefault(ident, []).append(place)
    for ident, (_, question) in ITEMS.items():
        got = where.get(ident, [])
        if not got:
            problems.append(f"{ident}: in no question or notice")
        elif len(got) > 1:
            problems.append(f"{ident}: in {len(got)} places ({', '.join(got)})")
        elif got[0] != question:
            problems.append(f"{ident}: placed at {got[0]}, and the data gives {question}")
    heads = [h for text in requests.values() for h, _ in blocks(text)]
    questions = sum(1 for h in heads if QUESTION_HEAD.match(h))
    notices = sum(1 for h in heads if NOTICE_HEAD.match(h))
    if questions != QUESTIONS:
        problems.append(f"{questions} questions, and there must be {QUESTIONS}")
    if notices != NOTICES:
        problems.append(f"{notices} notices, and there must be {NOTICES}")
    return problems


# --- the checks: request 6, the findings --------------------------------------------------------------


def findings_rows(text: str) -> list[list[str]]:
    """The body rows of the index's Findings table."""
    lines = section(text, "Sources") or []
    start = next((i for i, x in enumerate(lines) if x.strip() == "### Findings"), None)
    rest = lines[start + 1 :] if start is not None else []
    rest = rest[: next((i for i, x in enumerate(rest) if x.startswith("### ")), len(rest))]
    return table_in(rest, "Findings", FINDINGS_COLUMNS)[0]


def finding_evidence_problems(text: str, root: Path) -> list[str]:
    """What is wrong with a finding's Evidence: a test not defined, or neither a test nor `no test pins it` with a clause and symbol."""
    problems = [
        f"{path}::{func}: not defined"
        for path, func in TEST_REF.findall(text)
        if not (root / path).is_file() or func not in defined_names(root / path)
    ]
    clause = (
        "no test pins" in text.lower()
        and CONTRACT_ID.search(text)
        and any("::" in ref for ref in SPEC_REF.findall(text))
    )
    if not TEST_REF.search(text) and not clause:
        problems.append(
            "Evidence: no pinned test, and no `no test pins` with a clause and a symbol"
        )
    return problems + spec_problems(text, root)


def findings_problems(index_text: str, request_text: str, root: Path) -> list[str]:
    """What is wrong with request 6 and its index rows: the Findings rows against the questions, each question's form, batch 6's row.

    A Findings row names its question in its Request cell (`request 6, 6.m`); it must stand in exactly that question.
    """
    problems: list[str] = []
    want: dict[str, str] = {}
    for row in findings_rows(index_text):
        ident = plain(row[0])
        if match := IN_SIX.search(row[3]):
            want[ident] = match.group(1)
        elif "batch for his sitting" in row[3]:
            problems.append(
                f"{ident}: still reads batch for his sitting, and must name its question"
            )
    if len(want) != FINDINGS:
        problems.append(f"Findings: {len(want)} rows name request 6, and there must be {FINDINGS}")
    got: dict[str, list[str]] = {}
    heads: list[str] = []
    for heading, body in blocks(request_text):
        head = QUESTION_HEAD.match(heading)
        if not head or head.group(1) != "6":
            problems.append(f"{heading}: a heading of request 6 must be `### 6.m <name>`")
            continue
        heads.append(f"6.{head.group(2)}")
        found, texts = label_texts(body)
        problems += [f"{heading}: {p}" for p in label_problems(found, QUESTION_LABELS)]
        items = FINDING_ID.findall(texts.get("Items", ""))
        if not items:
            problems.append(f"{heading}: Items names no finding")
        for ident in items:
            got.setdefault(ident, []).append(heads[-1])
        problems += [
            f"{heading}: {p}"
            for p in contract_cell_problems(texts.get("Contract", ""), root)
            + finding_evidence_problems(texts.get("Evidence", ""), root)
        ]
        if not texts.get("Question", "").endswith("?"):
            problems.append(f"{heading}: the Question cell must end in a question mark")
        problems += [
            f"{heading}: {p}"
            for p in options_problems(
                texts.get("Options", ""), texts.get("What a ruling changes", "")
            )
        ]
    for ident, place in want.items():
        if not got.get(ident):
            problems.append(f"{ident}: in no question of request 6")
        elif got[ident] != [place]:
            problems.append(
                f"{ident}: placed at {', '.join(got[ident])}, and the index gives {place}"
            )
    problems += [
        f"{i}: in a question, and no Findings row names request 6 for it"
        for i in got
        if i not in want
    ]
    rows, shape = table_in(section(index_text, "Batches"), "Batches", BATCH_COLUMNS)
    six = [r for r in rows if plain(r[0]) == "6"]
    if not six:
        return problems + shape + ["Batches: no row for batch 6"]
    row = six[0]
    counts = (str(len(set(want.values()))), "0")
    if plain(row[1]) != FINDINGS_FILE:
        problems.append(f"Batches: batch 6's request must be {FINDINGS_FILE}")
    if not SENT_CELL.fullmatch(plain(row[3])):
        problems.append("Batches: batch 6: sent must be a short commit or unsent")
    if (plain(row[5]), plain(row[6])) != counts or len(heads) != int(counts[0]):
        problems.append(f"Batches: batch 6 has {counts[0]} questions and {counts[1]} notices")
    if not any(
        f"Batch 6: {FINDINGS} findings in {counts[0]} questions" in x
        for x in section(index_text, "Batches") or []
    ):
        problems.append(
            f"Batches: the totals must say: Batch 6: {FINDINGS} findings in {counts[0]} questions"
        )
    return problems


def _later(a: str, b: str) -> bool:
    """Whether Version `a` is later than Version `b`."""
    return [int(x) for x in a.split(".")] > [int(x) for x in b.split(".")]


def contract_agreement_problems(index_text: str, requests: dict[str, str]) -> list[str]:
    """For each id, what the index's contract cell and its question's Contract cell do not share: ids, or a Version.

    A Version is equal to the question's, unless the item is applied: then it is later than the question's.
    """
    asked: dict[str, str] = {}
    for text in requests.values():
        for _, body in blocks(text):
            cell = label_texts(body)[1].get("Contract", "")
            for ident in ids_of(label_texts(body)[1].get("Items", "")):
                asked[ident] = cell
    rows, _ = table_in(section(index_text, "Items"), "Items", INDEX_COLUMNS)
    problems: list[str] = []
    for row in rows:
        ident, cell = plain(row[0]), row[4]
        if ident not in asked:
            continue
        have, want = set(CONTRACT_ID.findall(cell)), set(CONTRACT_ID.findall(asked[ident]))
        applied = plain(row[7]) == "applied"
        if (want - have) if applied else (have != want):
            problems.append(
                f"{ident}: the index names {', '.join(sorted(have)) or 'no contract'} "
                f"and its question names {', '.join(sorted(want)) or 'no contract'}"
            )
            continue
        versions, wanted = dict(VERSIONED.findall(cell)), dict(VERSIONED.findall(asked[ident]))
        problems += [
            f"{ident}: the index names {c} without its Version"
            for c in sorted(have - set(versions))
        ]
        shared = sorted(set(versions) & set(wanted))
        if applied:  # it cites the Version its ruling landed in, later than the request's
            problems += [
                f"{ident}: applied, so {c} is cited at a Version later than {wanted[c]}"
                for c in shared
                if not _later(versions[c], wanted[c])
            ]
        else:
            problems += [
                f"{ident}: the index and its question give {c} different Versions"
                for c in shared
                if versions[c] != wanted[c]
            ]
    return problems


# --- the checks: rulings --------------------------------------------------------------------------


def ruling_problems(text: str, root: Path) -> list[str]:
    """What is wrong with the ruling and status cells: a time with no ruling row, a status out of step, a split question."""
    rows, _ = table_in(section(text, "Items"), "Items", INDEX_COLUMNS)
    decided = [r for t in tables(read(root, DECISIONS).splitlines()) for r in t[2:]]
    problems: list[str] = []
    first: dict[str, tuple[str, str, str]] = {}
    for row in rows:
        ident, question, ruling, status = (plain(row[i]) for i in (0, 5, 6, 7))
        if TIME.fullmatch(ruling):
            if not any(r[0].strip() == ruling and "his ruling" in "".join(r[1:2]) for r in decided):
                problems.append(f"{ident}: no row of {DECISIONS} at {ruling} says his ruling")
            if status not in ("ruled", "applied"):
                problems.append(f"{ident}: ruled at {ruling}, so its status is ruled or applied")
        elif ruling == "asked" and status != "asked":
            problems.append(f"{ident}: asked, so its status is asked, not {status}")
        other, *seen = first.setdefault(question, (ident, ruling, status))
        if seen != [ruling, status]:
            problems.append(f"{ident}: shares {question} with {other}, not its ruling and status")
    return problems


def rulings_of(text: str) -> dict[str, str]:
    """Each question that the index gives as ruled -> the time of its ruling."""
    rows, _ = table_in(section(text, "Items"), "Items", INDEX_COLUMNS)
    return {plain(r[5]): plain(r[6]) for r in rows if TIME.fullmatch(plain(r[6]))}


def bears_problems(text: str, rulings: dict[str, str]) -> list[str]:
    """What is wrong with a request's `bears on` phrases: a ruled question not cited as ruled, with its time."""
    problems: list[str] = []
    for clause in BEARS.findall(text):
        for m in CITED.finditer(clause):
            at = rulings.get(m.group(1))
            if at and not (m.group(2) and at.endswith(m.group(2))):
                problems.append(
                    f"bears on {m.group(1)}: ruled at {at}, not cited as ruled ({at[-5:]})"
                )
    return problems


# --- planted cases ---------------------------------------------------------------------------------


def planted_files() -> dict[str, str]:
    """The files of a small repository: two contracts, a spec file, a test file, an examples record and a research record."""
    return {
        CONTRACTS: "## 1. The ids\n\n| Id | Contract | File | Unit |\n|---|---|---|---|\n"
        "| C-P1 | The base | parts.md | u |\n| C-B1 | Adapter | bindings.md | u |\n",
        "notes/mission-2/architecture/contracts/parts.md": "## C-P1 The base\n\n**Version.** 0.2.\n\n## C-P2 Rules\n\n**Version.** 0.3.\n",
        "notes/mission-2/architecture/contracts/bindings.md": "## C-B1 Adapter\n\n**Version.** 0.4.\n",
        "spec/functional/base.py": "class Read:\n    pass\n\n\ndef entry():\n    pass\n",
        "spec/logical/listing.py": "",
        "tests/contract_examples/test_x.py": "def test_q1_a():\n    pass\n\n\ndef test_q2_a():\n    pass\n\n\ndef test_other():\n    pass\n",
        EXAMPLES: "## Results\n\n| id | game | kind | test | contract path | read against | proposed home |\n|---|---|---|---|---|---|---|\n"
        "| Q1 | g | wrong | `tests/contract_examples/test_x.py::test_q1_a` | `spec/functional/base.py` | r | phase 3 |\n"
        "| Q2 | g | wrong | `tests/contract_examples/test_x.py::test_q2_a` | `spec/functional/base.py` | r | phase 3 |\n"
        "| F6 | g | wrong | `tests/contract_examples/test_x.py::test_other` | `spec/functional/base.py` | r | phase 3 |\n\n"
        "## Discoveries\n\n| kind | name | date | item | evidence | proposed home |\n|---|---|---|---|---|---|\n"
        "| question | n | d | i | `tests/contract_examples/test_x.py::test_q1_a` | phase 3 |\n",
        RECORDS[0]: "| F5 | a row |\n",
        RECORDS[1]: "## 6. Gaps\nR-5 result kinds\n",
        DECISIONS: "| Time | Item | Record |\n|---|---|---|\n"
        "| Wed 30 Dec 2026, 13:10 | **Answers (his rulings)** | r |\n"
        "| Wed 30 Dec 2026, 13:34 | **Clarified (his clarification)** | r |\n"
        "| Wed 30 Dec 2026, 12:02 | **Phase 3, first sitting sent: request 1 (ACE)** | at `aaa1111` |\n",
    }


def make_root(tmp: Path) -> Path:
    """The planted repository written under `tmp`."""
    for rel, content in planted_files().items():
        (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp / rel).write_text(content, encoding="utf-8")
    return tmp


def good_question(
    items: str = "Q1", heading: str = "### 1.1 the laws of motion", version: str = "0.2"
) -> str:
    """A well-formed question that cites the planted root."""
    return (
        f"{heading}\n\n**Items.** {items}\n\n**Contract.** C-P1 (Version {version}); `spec/functional/base.py::Read`\n\n"
        "**Question.** What must the base do with a law?\n\n"
        "**Evidence.** `tests/contract_examples/test_x.py::test_q1_a` shows today.\n\n"
        "**Options.**\n- (a) keep it.\n- (b) change it.\n\n"
        "**What a ruling changes.**\n- (a) nothing.\n- (b) the text.\n"
    )


def good_notice() -> str:
    """A well-formed notice that cites the planted root."""
    return (
        "### Notice: F6\n\n**Items.** F6\n\n**Contract.** C-P1 (Version 0.2)\n\n"
        "**Evidence.** `tests/contract_examples/test_x.py::test_other` shows it.\n\n**What changes.** A default.\n"
    )


def good_index(version: str = "0.2", sent: str = "aaa1111") -> str:
    """An index in form, written from the data; batch 1 is sent at `sent`, the others are not."""
    rows = "\n".join(
        f"| {i} | name | source | {k} | C-P1 (Version {version if q.startswith('1.') else '0.2'}) "
        f"| {q} | asked | asked |"
        for i, (k, q) in ITEMS.items()
    )
    counts = {1: (4, 0), 2: (2, 1), 3: (1, 0), 4: (6, 0), 5: (2, 0)}
    files = "\n".join(
        f"| {n} | {f} | {SITTINGS[n]} | {sent if n == 1 else 'unsent'} | area | {counts[n][0]} | {counts[n][1]} |"
        for n, f in REQUEST_FILES.items()
    )
    parts = {s: "words" for s in SECTIONS}
    parts["Items"] = (
        f"| id | name | source | kind | contract touched | question | ruling | status |\n|---|---|---|---|---|---|---|---|\n{rows}"
    )
    parts["Batches"] = (
        f"| batch | request | sitting | sent | contract area | questions | notices |\n|---|---|---|---|---|---|---|\n{files}\n\n"
        f"Totals: {TOTALS[0]}; by kind, {TOTALS[1]}."
    )
    parts["Sources"] = SOURCES_STATEMENT
    return (
        "# The design record\n\n" + "\n\n".join(f"## {s}\n\n{b}" for s, b in parts.items()) + "\n"
    )


def replaced(text: str, old: str, new: str, count: int = 1) -> str:
    """`text` with `old` replaced, failing loudly if the planted case does not apply."""
    assert old in text, old
    return text.replace(old, new, count)


def full_requests() -> dict[str, str]:
    """Five request texts that place every id as the data gives, with bare headings and Items."""
    by_place: dict[str, list[str]] = {}
    for ident, (_, place) in ITEMS.items():
        by_place.setdefault(place, []).append(ident)
    out = {name: "" for name in REQUEST_FILES.values()}
    for place, ids in by_place.items():
        batch = int(place.split()[-1] if place.startswith("notice") else place.split(".")[0])
        head = f"### Notice: {ids[0]}" if place.startswith("notice") else f"### {place} name"
        out[REQUEST_FILES[batch]] += f"{head}\n\n**Items.** {', '.join(ids)}\n\n"
    return out


def test_the_planted_index_is_in_form(tmp_path):
    assert index_problems(good_index(), make_root(tmp_path)) == []


@pytest.mark.parametrize(
    ("old", "new", "expect"),
    [
        ("| Q9 | name", "| Q1 | name", "Q1: repeated"),
        ("| Q9 | name", "| Z9 | name", "Q9: missing"),
        (
            "| Q8 | name | source | new",
            "| Q8 | name | source | brand new",
            "kind 'brand new' is not one of",
        ),
        (
            "| Q8 | name | source | new",
            "| Q8 | name | source | change",
            "Q8: kind is change, not new",
        ),
        ("| 4.3 |", "| 4.2 |", "Q2: question is 4.2, not 4.3"),
        ("| asked | asked |", "| ruled | asked |", "ruling 'ruled' must be asked or a time"),
        ("| asked | asked |", "| asked | done |", "status 'done' is not one of"),
        ("C-P1 (Version 0.2) | 1.1", "C-P9 (Version 0.2) | 1.1", "C-P9: not a contract id"),
        (
            "C-P1 (Version 0.2) | 1.1",
            "C-P1 (Version 0.9) | 1.1",
            "C-P1: Version 0.9 is not the contract's Version 0.2",
        ),
        ("C-P1 (Version 0.2) | 1.1", "`spec/functional/nowhere.py` | 1.1", "no such path"),
        (
            "C-P1 (Version 0.2) | 1.1",
            "`spec/functional/base.py::Nope` | 1.1",
            "Nope is not defined in spec/functional/base.py",
        ),
        ("C-P1 (Version 0.2) | 1.1", "`spec/functional/base.py:12` | 1.1", "cites a line number"),
        (SOURCES_STATEMENT, "Some source was read.", "Sources must say"),
    ],
)
def test_each_fault_in_the_index_is_named(tmp_path, old, new, expect):
    root = make_root(tmp_path)
    problems = index_problems(replaced(good_index(), old, new), root)
    assert any(expect in p for p in problems), problems


def test_a_ruling_may_be_a_time(tmp_path):
    text = replaced(good_index(), "| asked | asked |", "| Wed 30 Dec 2026, 10:46 | ruled |")
    assert index_problems(text, make_root(tmp_path)) == []


def test_a_batch_in_the_wrong_sitting_is_named(tmp_path):
    text = replaced(
        good_index(), "| 3 | 3-playbooks.md | second |", "| 3 | 3-playbooks.md | first |"
    )
    problems = index_problems(text, make_root(tmp_path))
    assert any("batch 3 is in the second sitting" in p for p in problems), problems


def test_a_batches_table_with_the_wrong_files_is_named(tmp_path):
    text = replaced(good_index(), "5-ledger-and-logs.md", "5-ledger.md")
    assert any("the requests must be" in p for p in index_problems(text, make_root(tmp_path)))


def test_the_planted_question_and_notice_are_in_form(tmp_path):
    root = make_root(tmp_path)
    assert request_problems("1-declaration.md", good_question(), root) == []
    assert request_problems("2-metrics.md", good_notice(), root) == []
    # RK may cite the tests the record cites for Q2; F5 may cite a record and a symbol
    assert (
        block_problems(
            "### 4.4 x",
            good_question("RK").split("\n", 2)[2].replace("test_q1_a", "test_q2_a"),
            4,
            root,
        )
        == []
    )
    record = good_question("F5").replace(
        "`tests/contract_examples/test_x.py::test_q1_a` shows today.",
        f"{RECORDS[0]}, `spec/functional/base.py::Read`.",
    )
    assert request_problems("1-declaration.md", record, root) == []


@pytest.mark.parametrize(
    ("old", "new", "expect"),
    [
        ("### 1.1 the laws", "### 2.1 the laws", "is in batch 1"),
        ("### 1.1 the laws of motion", "### 1.1", "a heading must be"),
        ("**Items.** Q1\n\n", "", "missing label: Items"),
        ("**Question.** What must the base do with a law?\n\n", "", "missing label: Question"),
        ("**Evidence.**", "**Question.** Again?\n\n**Evidence.**", "repeated label: Question"),
        ("- (b) change it.\n", "", "1 lettered options"),
        ("- (b) change it.\n", "- (b) b.\n- (c) c.\n- (d) d.\n- (e) e.\n", "5 lettered options"),
        ("- (b) the text.\n", "", "option (b): no line under What a ruling changes"),
        ("- (b) the text.\n", "- (b) t.\n- (c) u.\n", "ruling line (c): no such option"),
        ("do with a law?", "do with a law.", "must end in a question mark"),
        (
            "C-P1 (Version 0.2)",
            "C-P1 (Version 0.3)",
            "Version 0.3 is not the contract's Version 0.2",
        ),
        ("C-P1 (Version 0.2); ", "", "cites no `C-xx (Version n)`"),
        ("test_q1_a` shows", "test_q9_zz` shows", "test_q9_zz: not defined"),
        (
            "test_q1_a` shows",
            "test_other` shows",
            "test_other: not cited in the examples record for Q1",
        ),
        (
            "test_q1_a` shows today.",
            "test_q2_a` shows today.",
            "test_q2_a: not cited in the examples record for Q1",
        ),
        (
            "`tests/contract_examples/test_x.py::test_q1_a` shows today.",
            "None.",
            "Evidence: no pinned test",
        ),
        (
            "- (a) keep it.\n- (b) change it.",
            "- (b) keep it.\n- (c) change it.",
            "letters are b, c, and must run a, b, c",
        ),
    ],
)
def test_each_fault_in_a_question_is_named(tmp_path, old, new, expect):
    problems = request_problems(
        "1-declaration.md", replaced(good_question(), old, new), make_root(tmp_path)
    )
    assert any(expect in p for p in problems), problems


def test_labels_out_of_order_are_named():
    swapped = ["Contract", "Items", *QUESTION_LABELS[2:]]
    assert any("labels out of order" in p for p in label_problems(swapped, QUESTION_LABELS))
    assert label_problems(QUESTION_LABELS, QUESTION_LABELS) == []


def test_counts_totals_and_record_holders_are_bound(tmp_path):
    root = make_root(tmp_path)
    text = replaced(good_index(), "| area | 2 | 1 |", "| area | 2 | 0 |")
    assert any("batch 2 has 2 questions and 1 notices" in p for p in index_problems(text, root))
    text = replaced(good_index(), "| area | 6 | 0 |", "| area | 5 | 0 |")
    assert any("batch 4 has 6 questions" in p for p in index_problems(text, root))
    text = replaced(good_index(), "fifteen questions and one notice", "fourteen questions")
    assert any("the totals must say" in p for p in index_problems(text, root))
    wrong = good_question("RK").replace(
        "`tests/contract_examples/test_x.py::test_q1_a` shows today.",
        f"{RECORDS[0]}, `spec/functional/base.py::Read`.",
    )
    assert any("no record row" in p for p in request_problems("4-hookups.md", wrong, root))
    q3 = good_question("Q3").replace(
        "`tests/contract_examples/test_x.py::test_q1_a` shows today.",
        f"{RECORDS[0]}, `spec/functional/base.py::Read`.",
    )  # the planted research record holds no Q3 row
    assert any("no record row" in p for p in request_problems("4-hookups.md", q3, root))


@pytest.mark.parametrize("ident", ["F5", "Q3"])
def test_only_rk_may_cite_the_tests_cited_for_q2(tmp_path, ident):
    text = good_question(ident).replace("test_q1_a", "test_q2_a")
    problems = request_problems("1-declaration.md", text, make_root(tmp_path))
    assert any("not cited" in p for p in problems), problems


def test_a_record_id_needs_a_record_and_a_symbol(tmp_path):
    root = make_root(tmp_path)
    bare = good_question("F5").replace(
        "`tests/contract_examples/test_x.py::test_q1_a` shows today.", f"{RECORDS[0]}."
    )
    assert any(
        "no record row with a spec/ symbol" in p
        for p in request_problems("1-declaration.md", bare, root)
    )
    other = good_question("Q1").replace(
        "`tests/contract_examples/test_x.py::test_q1_a` shows today.",
        f"{RECORDS[0]}, `spec/functional/base.py::Read`.",
    )
    assert any(
        "Evidence: no pinned test" in p for p in request_problems("1-declaration.md", other, root)
    )


def test_a_notice_with_an_options_label_or_a_missing_label_is_named(tmp_path):
    root = make_root(tmp_path)
    with_options = good_notice() + "\n**Options.**\n- (a) x.\n- (b) y.\n"
    assert any(
        "label not allowed here: Options" in p
        for p in request_problems("2-metrics.md", with_options, root)
    )
    lacking = replaced(good_notice(), "**What changes.** A default.\n", "")
    assert any(
        "missing label: What changes" in p for p in request_problems("2-metrics.md", lacking, root)
    )


def test_the_planted_requests_place_every_id_once():
    assert cross_problems(full_requests()) == []


@pytest.mark.parametrize(
    ("old", "new", "expect"),
    [
        ("**Items.** Q1\n", "**Items.** X7\n", "X7: in 2 places"),
        ("**Items.** Q1\n", "**Items.** Q7\n", "Q1: in no question or notice"),
        ("**Items.** Q7, X6", "**Items.** Q7", "X6: in no question or notice"),
    ],
)
def test_each_fault_across_the_requests_is_named(old, new, expect):
    requests = full_requests()
    for name, text in requests.items():
        if old in text:
            requests[name] = text.replace(old, new, 1)
            break
    problems = cross_problems(requests)
    assert any(expect in p for p in problems), problems


def test_a_moved_id_a_missing_question_and_an_extra_notice_are_named():
    moved = full_requests()
    moved["3-playbooks.md"] = moved["3-playbooks.md"].replace("**Items.** Q9", "**Items.** Q9, Q1")
    assert any("Q1: in 2 places" in p for p in cross_problems(moved))
    fewer = full_requests()
    fewer["1-declaration.md"] = fewer["1-declaration.md"].replace("### 1.4 name", "### Notice: F2")
    problems = cross_problems(fewer)
    assert any("14 questions" in p for p in problems) and any("2 notices" in p for p in problems)
    assert any("F2: placed at notice 1, and the data gives 1.4" in p for p in problems)


def with_contracts(cell: str, other: str | None = None) -> dict[str, str]:
    """`full_requests` with every Contract cell `cell`, and in question 1.1 the cell `other` when given."""
    out = {}
    for name, text in full_requests().items():
        parts = re.split(r"(?m)^(?=### )", text)
        fixed = []
        for part in parts:
            if part.startswith("### 1.1") and other is not None:
                use = other
            else:
                use = cell
            fixed.append(part.rstrip("\n") + f"\n\n**Contract.** {use}\n\n" if part else part)
        out[name] = "".join(fixed)
    return out


def test_the_planted_index_and_requests_agree_on_contracts():
    requests = with_contracts("C-P1 (Version 0.2)")
    assert contract_agreement_problems(good_index(), requests) == []


@pytest.mark.parametrize(
    ("index_old", "index_new", "other", "expect"),
    [
        (
            None,
            None,
            "C-P1 (Version 0.2); C-B1 (Version 0.4)",
            "Q1: the index names C-P1 and its question names C-B1, C-P1",
        ),
        (
            "| Q9 | name | source | new | C-P1 (Version 0.2)",
            "| Q9 | name | source | new | C-P1 (Version 0.2); C-B1 (Version 0.4)",
            None,
            "Q9: the index names C-B1, C-P1 and its question names C-P1",
        ),
        (
            "| Q9 | name | source | new | C-P1 (Version 0.2)",
            "| Q9 | name | source | new | C-P1 (Version 0.3)",
            None,
            "Q9: the index and its question give C-P1 different Versions",
        ),
        (
            "| Q9 | name | source | new | C-P1 (Version 0.2)",
            "| Q9 | name | source | new | C-P1",
            None,
            "Q9: the index names C-P1 without its Version",
        ),
    ],
)
def test_each_contract_mismatch_is_named(index_old, index_new, other, expect):
    index = good_index() if index_old is None else replaced(good_index(), index_old, index_new)
    requests = with_contracts("C-P1 (Version 0.2)", other)
    assert any(expect in p for p in contract_agreement_problems(index, requests))


def applied_index(version: str, status: str = "applied") -> str:
    """The planted index with Q1's cell at C-P1 `version` and its status `status`."""
    return replaced(
        good_index(),
        "| Q1 | name | source | change | C-P1 (Version 0.2) | 1.1 | asked | asked |",
        f"| Q1 | name | source | change | C-P1 (Version {version}) | 1.1 | asked | {status} |",
    )


def reaching(tmp: Path, *reached: str) -> Path:
    """The planted root whose C-P1 section records each of `reached` by a Revision line, at the last one."""
    root = make_root(tmp)
    lines = "".join(f"\n**Revision 0.1 to {v} (day, ruling).** words.\n" for v in reached)
    text = read(root, PARTS).replace("**Version.** 0.2.", f"**Version.** {reached[-1]}.{lines}", 1)
    (root / PARTS).write_text(text, encoding="utf-8")
    return root


def test_an_applied_item_cites_a_later_version_that_a_revision_line_records(tmp_path):
    sent = {n: make_root(tmp_path / "sent") for n in range(1, 6)}
    assert index_problems(applied_index("0.3"), reaching(tmp_path / "live", "0.3"), sent) == []
    assert (
        contract_agreement_problems(applied_index("0.3"), with_contracts("C-P1 (Version 0.2)"))
        == []
    )


def test_an_applied_item_still_citing_its_requests_version_is_named(tmp_path):
    problems = contract_agreement_problems(
        applied_index("0.2"), with_contracts("C-P1 (Version 0.2)")
    )
    assert any("Q1: applied, so C-P1 is cited at a Version later than 0.2" in p for p in problems)


def test_an_applied_item_citing_a_version_no_revision_line_records_is_named(tmp_path):
    sent = {n: make_root(tmp_path / "sent") for n in range(1, 6)}
    problems = index_problems(applied_index("0.3"), reaching(tmp_path / "live", "0.2"), sent)
    assert any(
        "Q1: C-P1: Version 0.3 is recorded as reached by no revision line" in p for p in problems
    )


def test_an_applied_item_may_add_a_contract_born_after_its_request(tmp_path):
    cell = "C-P1 (Version 0.3); C-B1 (Version 0.1)"
    index = replaced(applied_index("0.3"), "C-P1 (Version 0.3)", cell)
    assert contract_agreement_problems(index, with_contracts("C-P1 (Version 0.2)")) == []
    assert (
        contract_cell_problems(
            cell, make_root(tmp_path / "sent"), reaching(tmp_path / "live", "0.3")
        )
        == []
    )


def test_an_applied_item_dropping_a_contract_its_request_named_is_named():
    requests = with_contracts("C-P1 (Version 0.2); C-P2 (Version 0.3)")
    problems = contract_agreement_problems(applied_index("0.3"), requests)
    assert any("Q1: the index names C-P1 and its question names C-P1, C-P2" in p for p in problems)


def test_a_ruled_item_adding_a_contract_is_named():
    index = replaced(
        applied_index("0.3", "ruled"),
        "C-P1 (Version 0.3)",
        "C-P1 (Version 0.2); C-P2 (Version 0.3)",
    )
    problems = contract_agreement_problems(index, with_contracts("C-P1 (Version 0.2)"))
    assert any("Q1: the index names C-P1, C-P2 and its question names C-P1" in p for p in problems)


def test_a_ruled_item_citing_a_later_version_is_named(tmp_path):
    problems = contract_agreement_problems(
        applied_index("0.3", "ruled"), with_contracts("C-P1 (Version 0.2)")
    )
    assert any("Q1: the index and its question give C-P1 different Versions" in p for p in problems)
    problems = index_problems(applied_index("0.3", "ruled"), make_root(tmp_path))
    assert any("Q1: C-P1: Version 0.3 is not the contract's Version" in p for p in problems)


@pytest.mark.parametrize(
    ("question", "new", "expect"),
    [
        ("1.1", "Wed 30 Dec 2026, 13:10 | ruled", None),
        ("1.1", "Wed 30 Dec 2026, 13:10 | applied", None),
        ("1.3", "Wed 30 Dec 2026, 13:10 | ruled", None),  # F1 and Q8 together
        ("1.1", "Wed 30 Dec 2026, 13:11 | ruled", "Q1: no row of"),
        ("1.1", "13:10 | ruled", "Q1: no row of"),  # a time without its date
        ("1.1", "Wed 30 Dec 2026, 13:34 | ruled", "at Wed 30 Dec 2026, 13:34 says his ruling"),
        ("1.1", "Wed 30 Dec 2026, 13:10 | asked", "Q1: ruled at Wed 30 Dec 2026, 13:10, so its"),
        ("1.1", "asked | ruled", "Q1: asked, so its status is asked, not ruled"),
    ],
)
def test_each_fault_in_a_ruling_is_named(tmp_path, question, new, expect):
    text = good_index().replace(f"| {question} | asked | asked |", f"| {question} | {new} |")
    problems = ruling_problems(text, make_root(tmp_path))
    assert (problems == []) if expect is None else any(expect in p for p in problems), problems


def test_items_that_share_a_question_share_its_ruling(tmp_path):
    text = replaced(
        good_index(), "| 1.3 | asked | asked |", "| 1.3 | Wed 30 Dec 2026, 13:10 | ruled |"
    )
    problems = ruling_problems(text, make_root(tmp_path))
    assert any("Q8: shares 1.3 with F1, not its ruling and status" in p for p in problems)
    assert rulings_of(text) == {"1.3": "Wed 30 Dec 2026, 13:10"}


@pytest.mark.parametrize(
    ("line", "expect"),
    [
        ("- (b) x; bears on 1.4 as ruled (13:10): none.", None),
        ("- (b) x; bears on 2.1: none, and on 4.5(b).", None),
        ("- (b) x; bears on 1.4: none.", "bears on 1.4: ruled at Wed 30 Dec 2026, 13:10"),
        ("- (b) x; bears on 1.4 as ruled (13:33): none.", "bears on 1.4: ruled at"),
        ("- (b) x; it bears on 4.3 and 4.4, and on 1.4 as in (b).", "bears on 1.4: ruled at"),
        ("| **Sitting** | its key bears on question 1.4 |", "bears on 1.4: ruled at"),
    ],
)
def test_a_ruled_question_is_cited_as_ruled(line, expect):
    problems = bears_problems(line + "\n", {"1.4": "Wed 30 Dec 2026, 13:10"})
    assert (problems == []) if expect is None else any(expect in p for p in problems), problems


# --- planted cases: a request as sent --------------------------------------------------------------


class Planted:
    """A repository of planted commits: each a dict of path -> text; no git is run."""

    def __init__(self, trees: dict[str, dict[str, str]], ancestors: set[str]):
        self.trees, self.ancestors = trees, ancestors

    def exists(self, commit: str) -> bool:
        return commit in self.trees

    def is_ancestor(self, commit: str) -> bool:
        return commit in self.ancestors

    def show(self, commit: str, path: str) -> str | None:
        return self.trees[commit].get(path)

    def export(self, commit: str, paths: Iterable[str], dest: Path) -> None:
        for rel, text in self.trees[commit].items():
            if any(rel == p or rel.startswith(p.rstrip("/") + "/") for p in paths):
                (dest / rel).parent.mkdir(parents=True, exist_ok=True)
                (dest / rel).write_text(text, encoding="utf-8")


PARTS = "notes/mission-2/architecture/contracts/parts.md"
REQ1 = REQUESTS_REL + "1-declaration.md"
RULED = "| **Ruled** | In the first sitting; 1.1 at 13:33 in `work-packages/MISSION-3-decisions.md`. |\n"


def sent_case(tmp: Path, **kw) -> list[str]:
    """The problems of a planted record whose batch 1 was sent at `aaa1111`: all its checks, with the changes in `kw`.

    `sent_version`, `live_version`, `index_version` and `request_version` are C-P1's Version in the sent tree, the
    live tree, the index's cells for batch 1 and the sent request; `live_request` is the live request's text;
    `live_files` replaces files of the live tree; `cell` is the batch's sent cell.
    """
    sent_v, live_v = kw.get("sent_version", "0.2"), kw.get("live_version", "0.2")
    index_v = kw.get("index_version", sent_v)
    sent_request = good_question(version=kw.get("request_version", sent_v))
    sent_tree = {**planted_files(), REQ1: sent_request}
    sent_tree[PARTS] = sent_tree[PARTS].replace("0.2.", f"{sent_v}.", 1)
    root = make_root(tmp / "live")
    live_files = {
        PARTS: read(root, PARTS).replace("0.2.", f"{live_v}.", 1),
        **kw.get("live_files", {}),
    }
    for rel, text in live_files.items():
        (root / rel).write_text(text, encoding="utf-8")
    if "title" in kw:
        (root / DECISIONS).write_text(
            planted_files()[DECISIONS].replace(
                "Phase 3, first sitting sent: request 1 (ACE)", kw["title"]
            )
        )
    if kw.get("no_row"):
        (root / DECISIONS).write_text(
            planted_files()[DECISIONS].split("| Wed 30 Dec 2026, 12:02")[0]
        )
    repo = Planted({"aaa1111": sent_tree}, set() if kw.get("orphan") else {"aaa1111"})
    index = good_index(version=index_v, sent=kw.get("cell", "aaa1111"))
    live = {"1-declaration.md": kw.get("live_request", sent_request)}
    texts, trees, problems = sent_view(index, live, repo, root, tmp / "work")
    problems += index_problems(index, root, trees)
    for name, text in texts.items():
        problems += request_problems(name, text, trees.get(int(name[0]), root))
    return problems + contract_agreement_problems(index, texts)


def test_a_request_as_sent_is_in_form(tmp_path):
    assert sent_case(tmp_path) == []


@pytest.mark.parametrize(
    ("kw", "expect"),
    [
        ({"no_row": True}, "no row of work-packages/MISSION-3-decisions.md whose title says sent"),
        ({"title": "Consent given (ACE)"}, "whose title says sent in the first sitting"),
        (
            {"title": "Phase 3, second sitting sent: requests 2 to 5 (ACE)"},
            "whose title says sent in the first sitting",
        ),
        (
            {"title": "Phase 3, first sitting resent: request 1 (ACE)"},
            "whose title says sent in the first sitting",
        ),
        (
            {"live_request": "| **Ruled** | In the first sitting. |\n" + good_question()},
            "a Ruled row must be `| **Ruled** | ... |` naming a time as hh:mm",
        ),
        (
            {
                "live_request": RULED.replace("`work-packages/MISSION-3-decisions.md`", "a file")
                + good_question()
            },
            "naming a time as hh:mm and MISSION-3-decisions.md",
        ),
        ({"orphan": True}, "aaa1111 is not a commit that HEAD has as an ancestor"),
        ({"cell": "bbb2222"}, "bbb2222 is not a commit that HEAD has as an ancestor"),
        ({"cell": "later"}, "sent must be a short commit or unsent"),
        (  # the Version matches the live contract and not the contract as it stood at the send
            {"sent_version": "0.1", "request_version": "0.2", "index_version": "0.2"},
            "C-P1: Version 0.2 is not the contract's Version 0.1",
        ),
        (
            {"live_request": good_question(version="0.2").replace("keep it.", "keep it, edited.")},
            "a sent line changed or went: '- (a) keep it.'",
        ),
        (
            {"live_request": good_question() + "\nA new line.\n"},
            "a line was added after it was sent, other than a Ruled row: 'A new line.'",
        ),
        (
            {"live_request": RULED + RULED + good_question()},
            "2 Ruled rows, and a sent request takes at most one",
        ),
        (  # an unsent batch is read live: its Version is checked against the live contract
            {"cell": "unsent", "live_request": good_question(version="0.3")},
            "C-P1: Version 0.3 is not the contract's Version 0.2",
        ),
    ],
)
def test_each_fault_in_a_sent_request_is_named(tmp_path, kw, expect):
    problems = sent_case(tmp_path, **kw)
    assert any(expect in p for p in problems), problems


def test_a_later_version_a_renamed_test_and_a_ruled_row_leave_a_sent_request_green(tmp_path):
    # the contract and the index's cells and the request as sent all read 0.1; the live contract is 0.2
    assert sent_case(tmp_path / "a", sent_version="0.1", live_version="0.2") == []
    renamed = planted_files()["tests/contract_examples/test_x.py"].replace("test_q1_a", "test_q1_b")
    assert (
        sent_case(tmp_path / "b", live_files={"tests/contract_examples/test_x.py": renamed}) == []
    )
    ruled = RULED + good_question()
    assert sent_case(tmp_path / "c", live_request=ruled) == []
    assert any("2 Ruled rows" in p for p in sent_case(tmp_path / "d", live_request=RULED + ruled))


def test_the_checks_read_the_request_as_sent_and_not_the_live_one(tmp_path):
    # the live request cites a Version no contract has; read live it would be named, as sent it is not
    problems = sent_case(tmp_path, live_request=good_question(version="0.3"))
    assert any("a sent line changed or went" in p for p in problems), problems
    assert not any("is not the contract's" in p for p in problems), problems


def test_a_ruled_row_is_the_only_line_a_sent_request_may_gain():
    sent = "# R\n\n| a | b |\n\ntext\n"
    assert only_ruled_added("r", sent, sent) == []
    assert only_ruled_added("r", sent, sent.replace("text", RULED.strip() + "\ntext")) == []
    assert any(
        "changed or went" in p for p in only_ruled_added("r", sent, sent.replace("text", "other"))
    )


# --- the real record -------------------------------------------------------------------------------


def test_the_data_is_the_scopes():
    kinds = Counter(k for k, _ in ITEMS.values())
    assert len(ITEMS) == 20
    assert kinds == {"change": 14, "new": 2, "ruling": 3, "none": 1}
    places = {q for _, q in ITEMS.values()}
    assert len([p for p in places if not p.startswith("notice")]) == QUESTIONS
    assert len(REQUEST_FILES) == 5


@pytest.fixture(scope="module")
def view(tmp_path_factory):
    """The requests as read (as sent, or live where unsent), the trees they are read against, and the sending's faults."""
    live = {
        n: (REQUESTS_DIR / n).read_text(encoding="utf-8")
        for n in REQUEST_FILES.values()
        if (REQUESTS_DIR / n).is_file()
    }
    work = tmp_path_factory.mktemp("sent")
    return sent_view(INDEX.read_text(encoding="utf-8"), live, GitRepo(ROOT), ROOT, work)


def test_each_sent_request_was_sent_at_a_commit_that_is_its_own(view):
    assert view[2] == []


def test_the_index_is_in_form_and_holds_the_twenty_rows(view):
    assert index_problems(INDEX.read_text(encoding="utf-8"), ROOT, view[1]) == []


def test_every_request_file_that_exists_is_in_form(view):
    """Each request file that exists is in form, as sent where it was sent."""
    problems: list[str] = []
    for name, text in view[0].items():
        problems += request_problems(name, text, view[1].get(int(name[0]), ROOT))
    assert problems == []


def test_every_id_is_in_one_question_or_notice(view):
    assert cross_problems(view[0]) == []


def test_the_index_and_the_requests_name_the_same_contracts(view):
    assert contract_agreement_problems(INDEX.read_text(encoding="utf-8"), view[0]) == []


def test_each_ruling_has_its_row_and_shared_questions_agree():
    assert ruling_problems(INDEX.read_text(encoding="utf-8"), ROOT) == []


def test_requests_open_to_a_sitting_cite_each_ruled_question_as_ruled():
    rulings = rulings_of(INDEX.read_text(encoding="utf-8"))
    open_ = [
        name
        for n, name in REQUEST_FILES.items()
        if not all(q in rulings for _, q in ITEMS.values() if q.startswith(f"{n}."))
    ]  # a ruled request keeps its questions as they were put
    texts = {name: (REQUESTS_DIR / name).read_text(encoding="utf-8") for name in open_}
    assert {n: bears_problems(t, rulings) for n, t in texts.items()} == {n: [] for n in open_}


# --- request 6: the findings -----------------------------------------------------------------------


def findings_index(request_cell: str = "request 6, 6.1", batch_row: str | None = None) -> str:
    """An index with fourteen Findings rows, two of them named in planted questions, and a batch 6 row."""
    rows = [("S1 F1", request_cell), ("V1", "request 6, 6.2")]
    rows += [(f"S{n} F9", f"request 6, 6.{n}") for n in range(3, 15)]
    table = "\n".join(f"| {i} | f | S | {c} | awaits |" for i, c in rows)
    table += "\n| S2 F2 | f | S | none: phase 4 input | a phase 4 input |"
    row = batch_row or f"| 6 | {FINDINGS_FILE} | third | unsent | area | 14 | 0 |"
    return (
        "# The design record\n\n## Batches\n\n"
        "| batch | request | sitting | sent | contract area | questions | notices |\n|---|---|---|---|---|---|---|\n"
        f"{row}\n\nTotals: Batch 6: 14 findings in 14 questions.\n\n"
        "## Sources\n\n### Findings\n\n| Id | Finding | Study | Request | Ruling |\n|---|---|---|---|---|\n"
        f"{table}\n\n### Items for his sight\n"
    )


def findings_request(ids: Iterable[str] = ("S1 F1", "V1")) -> str:
    """Fourteen planted questions: the first two take `ids`, the rest the planted rows."""
    named = [*ids, *[f"S{n} F9" for n in range(3, 15)]]
    return "\n".join(good_question(i, f"### 6.{n} finding {n}") for n, i in enumerate(named, 1))


def test_the_planted_findings_are_in_form(tmp_path):
    assert findings_problems(findings_index(), findings_request(), make_root(tmp_path)) == []


FINDING_FAULTS = [
    ("**Evidence.**", "**Evidences.**", "missing label: Evidence"),
    ("C-P1 (Version 0.2)", "C-P1 (Version 0.1)", "Version 0.1 is not the contract's Version 0.2"),
    ("test_q1_a", "test_q9_a", "test_q9_a: not defined"),
    ("- (b) change it.\n", "", "1 lettered options, and there must be two to four"),
    (
        "What must the base do with a law?",
        "What the base does with a law.",
        "must end in a question mark",
    ),
]


@pytest.mark.parametrize(("old", "new", "expect"), FINDING_FAULTS)
def test_each_fault_in_a_finding_question_is_named(tmp_path, old, new, expect):
    request = replaced(findings_request(), old, new)
    problems = findings_problems(findings_index(), request, make_root(tmp_path))
    assert any(expect in p for p in problems), problems


def test_a_finding_without_a_test_may_stand_on_a_clause_and_a_symbol(tmp_path):
    cite = "`tests/contract_examples/test_x.py::test_q1_a` shows today."
    stands = "No test pins it; C-P1 (Version 0.2) and `spec/functional/base.py::Read` say it."
    ok = replaced(findings_request(), cite, stands)
    assert findings_problems(findings_index(), ok, make_root(tmp_path)) == []
    bare = replaced(findings_request(), cite, "It is so.")
    problems = findings_problems(findings_index(), bare, tmp_path)
    assert any("no pinned test" in p for p in problems), problems


@pytest.mark.parametrize(
    ("index", "request_ids", "expect"),
    [
        (findings_index(), ("S1 F1",), "V1: in no question of request 6"),
        (
            findings_index(),
            ("S1 F1", "S1 F1"),
            "S1 F1: placed at 6.1, 6.2, and the index gives 6.1",
        ),
        (
            findings_index("request 6, 6.2"),
            ("S1 F1", "V1"),
            "S1 F1: placed at 6.1, and the index gives 6.2",
        ),
        (
            findings_index("batch for his sitting"),
            ("S1 F1", "V1"),
            "S1 F1: still reads batch for his sitting",
        ),
    ],
)
def test_each_finding_row_stands_in_exactly_the_question_it_names(
    tmp_path, index, request_ids, expect
):
    problems = findings_problems(index, findings_request(request_ids), make_root(tmp_path))
    assert any(expect in p for p in problems), problems


@pytest.mark.parametrize(
    ("row", "expect"),
    [
        ("| 6 | 6-x.md | third | unsent | area | 14 | 0 |", f"request must be {FINDINGS_FILE}"),
        (f"| 6 | {FINDINGS_FILE} | third | later | area | 14 | 0 |", "sent must be a short commit"),
        (
            f"| 6 | {FINDINGS_FILE} | third | unsent | area | 9 | 0 |",
            "batch 6 has 14 questions and 0 notices",
        ),
    ],
)
def test_batch_6s_row_is_bound(tmp_path, row, expect):
    problems = findings_problems(
        findings_index(batch_row=row), findings_request(), make_root(tmp_path)
    )
    assert any(expect in p for p in problems), problems


def findings_view(
    index_text: str, live: str, repo, root: Path, work: Path
) -> tuple[str, Path, list[str]]:
    """Request 6, the tree it is read against, and what is wrong with its sending: as it stood at batch 6's sent
    commit, against the tree there (as `sent_view` reads requests 1 to 5), or live at `root` while the cell reads
    `unsent`. Of `sent_view`'s checks it makes two: the commit exists and is an ancestor, and the live request
    adds at most a Ruled row; its sending row is not in MISSION-3-decisions.md, where `sent_view` looks for one."""
    cell = sent_cells(index_text).get(6, "unsent")
    if not re.fullmatch("[0-9a-f]{7,40}", cell):
        return live, root, []
    if not repo.exists(cell) or not repo.is_ancestor(cell):
        return live, root, [f"batch 6: {cell} is not a commit that HEAD has as an ancestor"]
    sent = repo.show(cell, REQUESTS_REL + FINDINGS_FILE)
    if sent is None:
        return live, root, [f"batch 6: {FINDINGS_FILE} is not at {cell}"]
    # its evidence cites tests beyond the examples
    repo.export(cell, [*AT_SENT, "tests"], work / cell)
    return sent, work / cell, only_ruled_added(FINDINGS_FILE, sent, live)


def test_request_6_as_sent_is_read_at_its_commit_so_a_later_version_does_not_fail(tmp_path):
    root = make_root(tmp_path / "live")
    (root / PARTS).write_text(read(root, PARTS).replace("0.2.", "0.3.", 1), encoding="utf-8")
    sent = {**planted_files(), REQUESTS_REL + FINDINGS_FILE: findings_request()}
    row = f"| 6 | {FINDINGS_FILE} | third | `bbb2222` | area | 14 | 0 |"
    index = findings_index(batch_row=row)
    live = findings_request()
    assert any(
        "is not the contract's Version 0.3" in p for p in findings_problems(index, live, root)
    )
    repo = Planted({"bbb2222": sent}, {"bbb2222"})
    text, tree, faults = findings_view(index, live, repo, root, tmp_path)
    assert faults == [] and findings_problems(index, text, tree) == []
    unsent = findings_index()
    assert findings_view(unsent, live, Planted({}, set()), root, tmp_path) == (live, root, [])
    orphan = findings_view(index, live, Planted({"bbb2222": sent}, set()), root, tmp_path)[2]
    assert orphan == ["batch 6: bbb2222 is not a commit that HEAD has as an ancestor"]


def test_request_6_changed_after_sending_by_more_than_a_ruled_row_is_flagged(tmp_path):
    root = make_root(tmp_path / "live")
    sent = {**planted_files(), REQUESTS_REL + FINDINGS_FILE: findings_request()}
    index = findings_index(batch_row=f"| 6 | {FINDINGS_FILE} | third | `bbb2222` | area | 14 | 0 |")
    repo = Planted({"bbb2222": sent}, {"bbb2222"})
    ruled = (
        findings_request()
        + "| **Ruled** | 6.1 at 07:57 in `work-packages/MISSION-3-decisions.md`. |\n"
    )
    assert findings_view(index, ruled, repo, root, tmp_path)[2] == []
    edited = findings_request() + "A line added after sending.\n"
    assert findings_view(index, edited, repo, root, tmp_path)[2] != []


def test_the_real_request_6_places_each_finding_the_index_names(tmp_path):
    request = REQUESTS_DIR / FINDINGS_FILE
    assert request.is_file(), f"{FINDINGS_FILE} is not written"
    index = INDEX.read_text(encoding="utf-8")
    text, tree, faults = findings_view(
        index, request.read_text(encoding="utf-8"), GitRepo(ROOT), ROOT, tmp_path
    )
    assert faults == []
    assert findings_problems(index, text, tree) == []
    assert bears_problems(text, rulings_of(index)) == []


APPLIED_IN_BATCHES_4_AND_5 = ("F3", "F4", "Q2", "RK", "X4", "X5", "Q3", "Q7", "X6", "F5")
"""The ten items of batches 4 and 5, which the contracts and the specification now carry."""


def unapplied_problems(index_text: str, ids: Iterable[str]) -> list[str]:
    """The items of `ids` whose status is not applied."""
    got = _statuses(index_text)
    return [
        f"{i}: reads {got.get(i, 'absent')}, and must read applied"
        for i in ids
        if got.get(i) != "applied"
    ]


# --- an applied item stays applied -----------------------------------------------------------------


def _statuses(index_text: str) -> dict[str, str]:
    rows, _ = table_in(section(index_text, "Items"), "Items", INDEX_COLUMNS)
    return {plain(r[0]): plain(r[7]) for r in rows}


def status_regression_problems(history: list[str]) -> list[str]:
    """The items that read applied in some text of the history (oldest first) and do not in the last (the head)."""
    head = _statuses(history[-1])
    seen = {
        i for text in history[:-1] for i, status in _statuses(text).items() if status == "applied"
    }
    return [
        f"{i}: applied at an earlier commit, and {head.get(i, 'absent')} at the head"
        for i in sorted(seen)
        if head.get(i) != "applied"
    ]


def test_an_item_that_reverts_from_applied_to_ruled_is_named(tmp_path):
    applied, ruled = applied_index("0.3"), applied_index("0.3", status="ruled")
    assert status_regression_problems([ruled, applied, ruled]) == [
        "Q1: applied at an earlier commit, and ruled at the head"
    ]


def test_an_item_applied_and_still_applied_is_not_named():
    applied = applied_index("0.3")
    assert (
        status_regression_problems([applied_index("0.3", status="ruled"), applied, applied]) == []
    )


HISTORY_FILE = "notes/mission-3/design/README.md"


def history_of_index(root: Path = ROOT) -> list[str]:
    """The texts of the index at each commit that touched it (oldest first), then the working copy as the head."""
    log = subprocess.run(
        ["git", "log", "--format=%H", "--", HISTORY_FILE],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    texts = []
    for sha in reversed(log):  # oldest first
        shown = subprocess.run(
            ["git", "show", f"{sha}:{HISTORY_FILE}"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if shown.returncode == 0:
            texts.append(shown.stdout)
    if log:
        head = (root / HISTORY_FILE).read_text(encoding="utf-8")  # the working copy is the head
        texts.append(head)
    return texts


def test_the_working_copy_is_the_head_of_the_history(tmp_path):
    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, capture_output=True, check=True)

    git("init", "-q")
    target = tmp_path / HISTORY_FILE
    target.parent.mkdir(parents=True)
    target.write_text(applied_index("0.3"), encoding="utf-8")
    git("add", HISTORY_FILE)
    git(
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@example.invalid",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "-q",
        "--no-verify",
        "-m",
        "applied",
    )
    target.write_text(applied_index("0.3", status="ruled"), encoding="utf-8")  # uncommitted
    assert status_regression_problems(history_of_index(tmp_path)) == [
        "Q1: applied at an earlier commit, and ruled at the head"
    ]


def test_every_item_that_was_applied_in_the_records_history_is_applied_now():
    texts = history_of_index()
    if not texts:
        pytest.skip("no history")
    assert status_regression_problems(texts) == []


def _all_applied_except(*ids: str) -> str:
    text = good_index()
    for i in APPLIED_IN_BATCHES_4_AND_5:
        status = "ruled" if i in ids else "applied"
        text = re.sub(
            rf"(?m)^(\| {i} \|.*\| )asked \| asked \|$",
            rf"\1Wed 30 Dec 2026, 14:30 | {status} |",
            text,
        )
    return text


def test_an_item_that_reads_ruled_where_it_must_be_applied_is_named():
    problems = unapplied_problems(_all_applied_except("X4"), APPLIED_IN_BATCHES_4_AND_5)
    assert problems == ["X4: reads ruled, and must read applied"]


def test_ten_items_that_read_applied_are_not_named():
    assert unapplied_problems(_all_applied_except(), APPLIED_IN_BATCHES_4_AND_5) == []


def test_the_ten_items_of_batches_4_and_5_read_applied():
    assert unapplied_problems(INDEX.read_text(encoding="utf-8"), APPLIED_IN_BATCHES_4_AND_5) == []


def test_an_applied_item_with_one_of_two_contracts_left_behind_is_named():
    index = replaced(
        applied_index("0.3"), "C-P1 (Version 0.3)", "C-P1 (Version 0.3); C-B1 (Version 0.2)"
    )
    problems = contract_agreement_problems(
        index, with_contracts("C-P1 (Version 0.2); C-B1 (Version 0.2)")
    )
    assert [p for p in problems if p.startswith("Q1:")] == [
        "Q1: applied, so C-B1 is cited at a Version later than 0.2"
    ]


def test_a_version_reached_only_by_another_contracts_revision_line_is_named(tmp_path):
    sent = {n: make_root(tmp_path / "sent") for n in range(1, 6)}
    index = replaced(
        applied_index("0.3"), "C-P1 (Version 0.3)", "C-P1 (Version 0.3); C-B1 (Version 0.3)"
    )
    problems = index_problems(index, reaching(tmp_path / "live", "0.3"), sent)
    assert any(
        "Q1: C-B1: Version 0.3 is recorded as reached by no revision line" in p for p in problems
    )


def test_an_item_applied_with_no_ruling_is_named(tmp_path):
    text = good_index().replace("| 1.1 | asked | asked |", "| 1.1 | asked | applied |")
    problems = ruling_problems(text, make_root(tmp_path))
    assert any("Q1: asked, so its status is asked, not applied" in p for p in problems)


def test_the_ten_items_that_must_read_applied_are_these():
    assert set(APPLIED_IN_BATCHES_4_AND_5) == {
        "F3", "F4", "Q2", "RK", "X4", "X5", "Q3", "Q7", "X6", "F5",
    }  # fmt: skip
