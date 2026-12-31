"""The trade studies and the design record's index (notes/mission-3/design/) keep one form, and this reads it.

The checks are functions of a text and a repository root, so that each is shown on a small planted tree to fail
on the fault it is for. The real tests run them on the index and on every study file that exists; a check of a
study that does not yet exist skips, naming the study. What a study must hold (the eight headings and the thirteen
ids) is written here as data, from the scope, and never read from a study.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
INDEX_REL = "notes/mission-3/design/README.md"
STUDIES_REL = "notes/mission-3/design/trade-studies"
CONTRACTS_REL = "notes/mission-2/architecture/contracts"
RESEARCH_REL = "notes/mission-3/research"
STUDY_IDS = [f"S{n}" for n in range(1, 14)]
HEADINGS = [
    "Question",
    "Sources",
    "Alternatives",
    "Criteria and weights",
    "Scores",
    "Robustness",
    "Recommendation",
    "Losing options and what would reopen them",
]
# the study of each part, as the matrix of couplings.md names the parts (the scope's table of parts)
PART_STUDY = {
    "world model": "S1",
    "rules": "S2",
    "metric vector": "S3",
    "roles slot": "S4",
    "ledger slot": "S5",
}
SKELETON = [
    "Contracts",
    "Studies",
    "The research items",
    "Findings",
    "Items for his sight",
    "Physical choices",
    "Q4's seam",
    "How to read a study",
]
PHYSICAL = re.compile(r"phase 3's|physical choice")

# --- reading -----------------------------------------------------------------------------------------


def plain(cell: str) -> str:
    """A cell without its backticks, bold marks, outer spaces and closing full stop."""
    return cell.replace("`", "").replace("**", "").strip().rstrip(".").strip()


def read(path: Path) -> str:
    """The text of a file, or an empty text where it is absent."""
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def block(text: str, title: str) -> list[str] | None:
    """The lines under the second- or third-level heading `title`, to the next heading of its level or above."""
    out: list[str] | None = None
    level = 0
    for line in text.splitlines():
        m = re.match(r"(#{1,6}) (.*)$", line)
        if m and out is not None and len(m.group(1)) <= level:
            break
        if m and out is None and m.group(2).strip() == title and len(m.group(1)) in (2, 3):
            out, level = [], len(m.group(1))
        elif out is not None:
            out.append(line)
    return out


def tables(lines: list[str]) -> list[list[list[str]]]:
    """Each table in `lines` as rows of cells: the header, the rule, then the body."""
    found: list[list[list[str]]] = []
    run = False
    for line in lines:
        if line.lstrip().startswith("|"):
            if not run:
                found.append([])
            found[-1].append([c.strip() for c in line.strip().strip("|").split("|")])
        run = line.lstrip().startswith("|")
    return found


def table_in(text: str, title: str, columns: list[str]) -> tuple[list[list[str]], list[str]]:
    """The body rows of the first table of section `title`, and what is wrong with its shape."""
    lines = block(text, title)
    if lines is None:
        return [], [f"missing section: {title}"]
    found = tables(lines)
    if not found:
        return [], [f"{title}: no table"]
    if [c.lower() for c in found[0][0]] != columns:
        return [], [f"{title}: the table must have exactly the columns {' | '.join(columns)}"]
    bad = [r[0] for r in found[0][2:] if len(r) != len(columns)]
    if bad:
        return [], [f"{title}: rows without {len(columns)} cells: {', '.join(bad)}"]
    return found[0][2:], []


def study_cell(cell: str) -> tuple[set[str], str | None]:
    """The studies a mapping cell names, or `out: reason`; and what is wrong with it."""
    text = plain(cell)
    found = set(re.findall(r"\bS\d+\b", text))
    if found:
        bad = sorted(found - set(STUDY_IDS))
        return found, (f"{', '.join(bad)} is not one of S1 to S13" if bad else None)
    if re.match(r"out: \S", text):
        return set(), None
    return set(), f"{text!r} must name studies S1 to S13 or read 'out: <reason>'"


# --- the contracts -------------------------------------------------------------------------------------


def contracts(root: Path) -> dict[str, dict]:
    """Each contract's title, invariant ids, Version line and reached versions, from its file."""
    found: dict[str, dict] = {}
    for path in sorted((root / CONTRACTS_REL).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for m in re.finditer(r"^## (C-[PKB]\d+) (.+)$", text, re.MULTILINE):
            end = re.search(r"^## ", text[m.end() :], re.MULTILINE)
            body = text[m.end() : m.end() + end.start()] if end else text[m.end() :]
            version = re.search(r"^\*\*Version\.\*\* (\d+\.\d+)", body, re.MULTILINE)
            reached = {version.group(1)} if version else set()
            for a, b in re.findall(r"^\*\*Revision (\d+\.\d+) to (\d+\.\d+)", body, re.MULTILINE):
                reached |= {a, b}
            found[m.group(1)] = {
                "title": m.group(2),
                "invariants": set(re.findall(rf"^\| ({m.group(1)}\.\d+) \|", body, re.MULTILINE)),
                "version": version.group(1) if version else None,
                "reached": reached,
            }
    return found


def expand(cell: str) -> set[str]:
    """The invariant ids a cell names, with `C-P1.1 to C-P1.4` read as a run."""
    ids: set[str] = set()
    for pre, a, b in re.findall(r"(C-[PKB]\d+)\.(\d+)(?: to (?:C-[PKB]\d+\.)?(\d+))?", cell):
        ids |= {f"{pre}.{n}" for n in range(int(a), int(b or a) + 1)}
    return ids


def matrix(root: Path) -> dict[str, set[str]]:
    """The two studies of each coupling's parts, by contract id, from the matrix of couplings.md."""
    text = read(root / CONTRACTS_REL / "couplings.md")
    heads = {k: v["title"].lower() for k, v in contracts(root).items() if k.startswith("C-K")}
    wanted: dict[str, set[str]] = {}
    for t in tables(text.splitlines()):
        if [c.lower() for c in t[0][:5]] != ["pair", "part a", "part b", "meets", "coupling"]:
            continue
        for r in t[2:]:
            name = plain(r[4]).lower()
            for cid, title in heads.items():
                if name != "none" and title.startswith(name):
                    wanted[cid] = {PART_STUDY[plain(r[1])], PART_STUDY[plain(r[2])]}
    return wanted


def contract_problems(text: str, root: Path) -> list[str]:
    """R-1: each contract id mapped, with its invariant ids and Version equal to the contract's text."""
    have = contracts(root)
    listed = set(
        re.findall(r"^\| (C-[PKB]\d+) \|", read(root / CONTRACTS_REL / "README.md"), re.MULTILINE)
    )
    rows, problems = table_in(text, "Contracts", ["contract", "invariants", "version", "study"])
    if problems:
        return problems
    seen = {plain(r[0]): r for r in rows}
    problems += [f"{c}: not mapped in the index" for c in sorted(listed - set(seen))]
    problems += [
        f"{c}: not a contract of the README's id table" for c in sorted(set(seen) - listed)
    ]
    coupled = matrix(root)
    for cid in sorted(set(seen) & set(have)):
        _, invariants, version, study = (plain(c) for c in seen[cid])
        want = have[cid]["invariants"]
        problems += [
            f"{cid}: invariant {i} missing from the index"
            for i in sorted(want - expand(invariants))
        ]
        problems += [
            f"{cid}: invariant {i} is not in the contract"
            for i in sorted(expand(invariants) - want)
        ]
        if version != have[cid]["version"]:
            problems.append(
                f"{cid}: Version {version} in the index, {have[cid]['version']} in the contract"
            )
        studies, bad = study_cell(study)
        if bad:
            problems.append(f"{cid}: {bad}")
        elif cid in coupled and studies != coupled[cid]:
            problems.append(
                f"{cid}: studies {sorted(studies)}, not {sorted(coupled[cid])} (couplings.md)"
            )
    return problems


def research_problems(text: str, root: Path) -> list[str]:
    """R-1: each research item mapped to a study or to out with a reason."""
    items = [
        plain(r[0]) for r in tables(read(root / RESEARCH_REL / "README.md").splitlines())[0][2:]
    ]
    rows, problems = table_in(text, "The research items", ["item", "study"])
    if problems:
        return problems
    seen = {plain(r[0]): r[1] for r in rows}
    problems += [f"{i}: research item not mapped in the index" for i in items if i not in seen]
    problems += [f"{i}: not a research item" for i in seen if i not in items]
    for i, cell in seen.items():
        bad = study_cell(cell)[1]
        if bad and i in items:
            problems.append(f"{i}: {bad}")
    return problems


# --- the index: Q4, sight, physical choices, skeleton ---------------------------------------------------


def q4_problems(text: str, root: Path) -> list[str]:
    """R-8: one row for each numbered test of the CA/CP entry of gaps.md, each with a source."""
    entry = block(read(root / RESEARCH_REL / "gaps.md"), "CA/CP for games") or []
    tests = {m.group(1) for line in entry if (m := re.match(r"(\d+)\. ", line))}
    rows, problems = table_in(text, "Q4's seam", ["test", "answer", "source"])
    if problems:
        return problems
    seen = {plain(r[0]): r for r in rows}
    problems += [f"Q4: test {t} has no row" for t in sorted(tests - set(seen))]
    problems += [
        f"Q4: row {t} is not a numbered test of gaps.md" for t in sorted(set(seen) - tests)
    ]
    problems += [f"Q4: test {t} has no source" for t, r in seen.items() if not plain(r[2])]
    return problems


def sight_problems(text: str, root: Path) -> list[str]:
    """R-9: each `his sight` line of the decisions files is in the index's sight table."""
    rows, problems = table_in(
        text, "Items for his sight", ["decisions file", "time", "item", "seen by him"]
    )
    if problems:
        return problems
    keys = {(plain(r[0]), plain(r[1])) for r in rows}
    for path in sorted((root / "work-packages").glob("*-decisions.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if "his sight" in line:
                cells = line.strip().strip("|").split("|")
                time = cells[0].strip() if line.lstrip().startswith("|") else line.strip()[:40]
                if (path.name, time) not in keys:
                    problems.append(f"his sight: {path.name}, {time}: not in the index")
    return problems


def physical_problems(text: str, root: Path) -> list[str]:
    """R-3 support: each `phase 3's` or `physical choice` line of the contracts is in the physical table."""
    rows, problems = table_in(
        text, "Physical choices", ["file", "marker", "choice", "status", "study"]
    )
    if problems:
        return problems
    for r in rows:
        if plain(r[3]) not in ("open", "answered", "left"):
            problems.append(f"physical choice {plain(r[1])}: status must be open, answered or left")
        if plain(r[3]) == "answered" and not study_cell(r[4])[0]:
            problems.append(f"physical choice {plain(r[1])}: answered needs its study")
    hits: set[tuple[str, str]] = set()
    for path in sorted((root / CONTRACTS_REL).glob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if PHYSICAL.search(line):
                names = [
                    plain(r[1]) for r in rows if plain(r[0]) == path.name and plain(r[1]) in line
                ]
                if not names:
                    problems.append(
                        f"physical choice: {path.name}: {line.strip()[:50]!r} not in the index"
                    )
                hits |= {(path.name, n) for n in names}
    problems += [
        f"physical choice: {plain(r[0])} marker {plain(r[1])!r} matches no hit"
        for r in rows
        if (plain(r[0]), plain(r[1])) not in hits
    ]
    return problems


def skeleton_problems(text: str) -> list[str]:
    """The index's new sections: present, the studies S1 to S13 once each, and the form note."""
    problems = [f"missing section: {t}" for t in SKELETON if block(text, t) is None]
    rows, shape = table_in(
        text, "Studies", ["study", "part", "recommendation", "place", "the ace's call"]
    )
    problems += shape
    if not shape and [plain(r[0]) for r in rows] != STUDY_IDS:
        problems.append(f"Studies: the rows must be {', '.join(STUDY_IDS)} in order")
    problems += table_in(text, "Findings", ["id", "finding", "study", "request", "ruling"])[1]
    note = " ".join(block(text, "How to read a study") or [])
    for word in [*HEADINGS, "seed", "20,000", "tie shares the draw", "expovariate"]:
        if word not in note:
            problems.append(f"How to read a study: must mention {word!r}")
    return problems


# --- a study: the form --------------------------------------------------------------------------------


def defined_names(path: Path) -> set[str]:
    """The names a Python file defines: functions, classes, assigned and annotated names, at any depth."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            names.add(node.name)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            names.add(node.id)
    return names


def form_problems(text: str, root: Path) -> list[str]:
    """R-2: the eight headings in order; cited Versions reached; cited `path::Symbol` existing."""
    problems: list[str] = []
    found = [line[3:].strip() for line in text.splitlines() if line.startswith("## ")]
    if found != HEADINGS:
        problems.append(f"headings must be {', '.join(HEADINGS)} in order, not {', '.join(found)}")
    have = contracts(root)
    for cid, version in re.findall(r"\b(C-[PKB]\d+)(?:\.\d+)? \(Version (\d+\.\d+)\)", text):
        if cid not in have:
            problems.append(f"{cid} (Version {version}): no such contract")
        elif version not in have[cid]["reached"]:
            problems.append(f"{cid} (Version {version}): reached {sorted(have[cid]['reached'])}")
    for rel, symbol in sorted(set(re.findall(r"([\w./-]+\.\w+)::([A-Za-z_][\w.]*)", text))):
        path = root / rel
        if not path.is_file():
            problems.append(f"{rel}::{symbol}: no such file")
        elif path.suffix == ".py":
            missing = [p for p in symbol.split(".") if p not in defined_names(path)]
            if missing:
                problems.append(f"{rel}::{symbol}: {', '.join(missing)} not defined in the file")
        elif symbol not in path.read_text(encoding="utf-8"):
            problems.append(f"{rel}::{symbol}: not in the file")
    return problems


# --- the studies that exist -------------------------------------------------------------------------


def study_file(root: Path, sid: str, index: str) -> Path | None:
    """The file of study `sid`: its H1 names it, or its stem is the Part cell of the index's studies table."""
    rows = table_in(
        index, "Studies", ["study", "part", "recommendation", "place", "the ace's call"]
    )[0]
    stem = next((plain(r[1]) for r in rows if plain(r[0]) == sid), "")
    for path in sorted((root / STUDIES_REL).glob("*.md")):
        first = read(path).split("\n", 1)[0]
        if path.name != "README.md" and (re.search(rf"\b{sid}\b", first) or path.stem == stem):
            return path
    return None


def study_or_skip(sid: str) -> str:
    """The text of study `sid`, or a skip naming it."""
    path = study_file(ROOT, sid, read(ROOT / INDEX_REL))
    if path is None:
        pytest.skip(f"{sid}: no study file yet")
    return path.read_text(encoding="utf-8")


# --- the real record ----------------------------------------------------------------------------------


def index_text() -> str:
    """The index."""
    return read(ROOT / INDEX_REL)


def test_skeleton():
    assert skeleton_problems(index_text()) == []


def test_contracts_mapped_with_ids_and_versions():
    assert contract_problems(index_text(), ROOT) == []


def test_research_items_mapped():
    assert research_problems(index_text(), ROOT) == []


def test_q4_rows():
    assert q4_problems(index_text(), ROOT) == []


def test_his_sight_items():
    assert sight_problems(index_text(), ROOT) == []


def test_physical_choices():
    assert physical_problems(index_text(), ROOT) == []


@pytest.mark.parametrize("sid", STUDY_IDS)
def test_study_form(sid):
    assert form_problems(study_or_skip(sid), ROOT) == []


# --- planted cases: each check fails on the fault it is for ---------------------------------------------

CONTRACT_README = """| Id | Contract | File | Unit |
|---|---|---|---|
| C-P1 | The base with the world model | `parts.md` | U1 |
| C-P2 | The base with the rules | `parts.md` | U1 |
| C-K1 | Role–process coupling | `couplings.md` | U2 |
| C-B1 | Domain adapter | `bindings.md` | U3 |
"""
PARTS = """# parts
## C-P1 The base with the world model

| Id | Invariant |
|---|---|
| C-P1.1 | one |
| C-P1.2 | two |

**Version.** 0.2.

**Revision 0.1 to 0.2 (a day).** Interface.

## C-P2 The base with the rules

| C-P2.1 | one |

**Version.** 0.1.
"""
COUPLINGS = """# couplings
## C-K1 Role–process coupling

| C-K1.1 | one |

**Version.** 0.1.

## 2. The matrix

| Pair | Part A | Part B | Meets | Coupling | Declares | Present when |
|---|---|---|---|---|---|---|
| 2-5 | rules | roles slot | meets | role–process | x | always |
| 1-5 | world model | roles slot | does not meet | none | nothing | never |
"""
BINDINGS = """# bindings
## C-B1 Domain adapter

| C-B1.1 | one |
| C-B1.2 | two |
| C-B1.3 | The bound is phase 3's choice. |

**Version.** 0.4.
"""
RESEARCH = """## Items

| Item | Kind | Entry | Counted under |
|---|---|---|---|
| world model | slot | a | Here. |
| sensor | hookup | b | Here. |
"""
GAPS = """## CA/CP for games

**Contract.** The tests.

1. It takes only what a rig holds.
2. It shows each metric.
3. It decides nothing.

**Candidates.**
"""
DECISIONS = """| Time | Decision |
|---|---|
| Wed 1 Jan, 10:00 | a plain call |
| Wed 1 Jan, 11:00 | a reading marked for his sight |
"""
STUDY_ROWS = "\n".join(f"| {s} | `p{s}` | | | |" for s in STUDY_IDS)
INDEX = f"""# The design record

### Contracts

| Contract | Invariants | Version | Study |
|---|---|---|---|
| C-P1 | C-P1.1 to C-P1.2 | 0.2 | S1 |
| C-P2 | C-P2.1 | 0.1 | S2 |
| C-K1 | C-K1.1 | 0.1 | S2, S4 |
| C-B1 | C-B1.1 to C-B1.3 | 0.4 | S8, S9 |

### Studies

| Study | Part | Recommendation | Place | The ACE's call |
|---|---|---|---|---|
{STUDY_ROWS}

### The research items

| Item | Study |
|---|---|
| world model | S1 |
| sensor | out: phase 5's |

### Findings

| Id | Finding | Study | Request | Ruling |
|---|---|---|---|---|

### Items for his sight

| Decisions file | Time | Item | Seen by him |
|---|---|---|---|
| WP9-decisions.md | Wed 1 Jan, 11:00 | a reading | no |

### Physical choices

| File | Marker | Choice | Status | Study |
|---|---|---|---|---|
| bindings.md | The bound | the bound | open | |

### Q4's seam

| Test | Answer | Source |
|---|---|---|
| 1 | | S3 |
| 2 | | S3 |
| 3 | | the tests |

### How to read a study

{", ".join(f"`{h}`" for h in HEADINGS)}. Method: seed, 20,000 draws, expovariate, a tie shares the draw.
"""


def world(tmp_path: Path) -> Path:
    """A small tree of contracts, research, decisions and a cited Python file under tmp_path."""
    files = {
        f"{CONTRACTS_REL}/README.md": CONTRACT_README,
        f"{CONTRACTS_REL}/parts.md": PARTS,
        f"{CONTRACTS_REL}/couplings.md": COUPLINGS,
        f"{CONTRACTS_REL}/bindings.md": BINDINGS,
        f"{RESEARCH_REL}/README.md": RESEARCH,
        f"{RESEARCH_REL}/gaps.md": GAPS,
        "work-packages/WP9-decisions.md": DECISIONS,
        "spec/m.py": "class Thing:\n    field: int = 0\n",
    }
    for rel, content in files.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(content, encoding="utf-8")
    return tmp_path


def swapped(text: str, old: str, new: str) -> str:
    """`text` with `old` replaced once, which must be there."""
    assert old in text, old
    return text.replace(old, new, 1)


def has(problems: list[str], *words: str) -> bool:
    """Whether one problem holds every word."""
    return any(all(w in p for w in words) for p in problems)


def test_planted_baseline_is_clean(tmp_path):
    root = world(tmp_path)
    assert skeleton_problems(INDEX) == []
    assert contract_problems(INDEX, root) == []
    assert research_problems(INDEX, root) == []
    assert q4_problems(INDEX, root) == []
    assert sight_problems(INDEX, root) == []
    assert physical_problems(INDEX, root) == []


def test_planted_unmapped_contract(tmp_path):
    index = swapped(INDEX, "| C-P2 | C-P2.1 | 0.1 | S2 |\n", "")
    assert has(contract_problems(index, world(tmp_path)), "C-P2", "not mapped")


def test_planted_unmapped_research_item(tmp_path):
    index = swapped(INDEX, "| sensor | out: phase 5's |\n", "")
    assert has(research_problems(index, world(tmp_path)), "sensor", "not mapped")


def test_planted_out_without_reason(tmp_path):
    index = swapped(INDEX, "out: phase 5's", "out")
    assert has(research_problems(index, world(tmp_path)), "sensor", "out: <reason>")


def test_planted_missing_invariant(tmp_path):
    index = swapped(INDEX, "C-P1.1 to C-P1.2", "C-P1.1")
    assert has(contract_problems(index, world(tmp_path)), "C-P1.2", "missing from the index")


def test_planted_extra_invariant(tmp_path):
    index = swapped(INDEX, "C-P1.1 to C-P1.2", "C-P1.1 to C-P1.3")
    assert has(contract_problems(index, world(tmp_path)), "C-P1.3", "not in the contract")


def test_planted_stale_version(tmp_path):
    root = world(tmp_path)
    parts = root / CONTRACTS_REL / "parts.md"
    parts.write_text(swapped(PARTS, "**Version.** 0.2.", "**Version.** 0.3."), encoding="utf-8")
    assert has(contract_problems(INDEX, root), "C-P1", "Version 0.2 in the index, 0.3")


def test_planted_coupling_studies_wrong(tmp_path):
    index = swapped(INDEX, "| S2, S4 |", "| S2, S5 |")
    assert has(contract_problems(index, world(tmp_path)), "C-K1", "not ['S2', 'S4']")


def test_planted_q4_one_row_short(tmp_path):
    index = swapped(INDEX, "| 3 | | the tests |\n", "")
    assert has(q4_problems(index, world(tmp_path)), "test 3", "no row")


def test_planted_q4_without_source(tmp_path):
    index = swapped(INDEX, "| 3 | | the tests |", "| 3 | | |")
    assert has(q4_problems(index, world(tmp_path)), "test 3", "no source")


def test_planted_sight_item_missing(tmp_path):
    index = swapped(INDEX, "| WP9-decisions.md | Wed 1 Jan, 11:00 | a reading | no |\n", "")
    assert has(
        sight_problems(index, world(tmp_path)), "WP9-decisions.md", "11:00", "not in the index"
    )


def test_planted_physical_choice_missing(tmp_path):
    index = swapped(INDEX, "| bindings.md | The bound | the bound | open | |\n", "")
    assert has(physical_problems(index, world(tmp_path)), "bindings.md", "not in the index")


def test_planted_physical_choice_stale_row(tmp_path):
    index = swapped(INDEX, "| The bound |", "| Another |")
    assert has(physical_problems(index, world(tmp_path)), "matches no hit")


def test_planted_skeleton_study_row_missing():
    index = swapped(INDEX, "| S13 | `pS13` | | | |\n", "")
    assert has(skeleton_problems(index), "Studies", "S1, S2")


STUDY = """# Trade study S9: a small one

## Question

q

## Sources

s

## Alternatives

a

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| X1 | first | C-P1 (Version 0.2); C-B1.2 (Version 0.4) | 1 |

## Scores

| | A own |
|---|---|
| X1 | 5: `spec/m.py::Thing.field` |

## Robustness

r

## Recommendation

r

## Losing options and what would reopen them

l
"""


def test_planted_study_baseline_is_clean(tmp_path):
    assert form_problems(STUDY, world(tmp_path)) == []


def test_planted_missing_heading(tmp_path):
    text = swapped(STUDY, "## Sources\n\ns\n\n", "")
    assert has(form_problems(text, world(tmp_path)), "headings must be")


def test_planted_headings_out_of_order(tmp_path):
    text = swapped(STUDY, "## Question", "## Alternatives\n\nz\n\n## Question")
    assert has(form_problems(text, world(tmp_path)), "headings must be")


def test_planted_wrong_cited_version(tmp_path):
    text = swapped(STUDY, "C-P1 (Version 0.2)", "C-P1 (Version 0.9)")
    assert has(form_problems(text, world(tmp_path)), "C-P1 (Version 0.9)", "reached")


def test_planted_cited_symbol_missing(tmp_path):
    text = swapped(STUDY, "Thing.field", "Thing.other")
    assert has(form_problems(text, world(tmp_path)), "spec/m.py::Thing.other", "other")


def test_planted_cited_file_missing(tmp_path):
    text = swapped(STUDY, "spec/m.py::", "spec/gone.py::")
    assert has(form_problems(text, world(tmp_path)), "spec/gone.py", "no such file")


def test_a_study_is_found_by_its_h1_or_its_stem(tmp_path):
    root = world(tmp_path)
    (root / STUDIES_REL).mkdir(parents=True)
    (root / STUDIES_REL / "pS5.md").write_text("# Trade study: no id here\n", encoding="utf-8")
    (root / STUDIES_REL / "other.md").write_text("# Trade study S2: named\n", encoding="utf-8")
    assert study_file(root, "S5", INDEX) == root / STUDIES_REL / "pS5.md"
    assert study_file(root, "S2", INDEX) == root / STUDIES_REL / "other.md"
    assert study_file(root, "S7", INDEX) is None
