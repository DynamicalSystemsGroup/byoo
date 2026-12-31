"""The checks of the trade studies and of the design record's index (notes/mission-3/design/).

Each check is a function of a text and a repository root, so that `test_trade_studies.py` shows it on a small planted
tree to fail on the fault it is for, and runs it on the real record. What a study must hold (the eight headings and
the thirteen ids) is written here as data, from the scope, and never read from a study.
"""

from __future__ import annotations

import ast
import random
import re
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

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
DRAWS = 20_000
DEFAULT_SEED = 4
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
    problems += [
        f"his sight: {plain(r[0])}, {plain(r[1])}: seen by him is empty"
        for r in rows
        if not plain(r[3])
    ]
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
    bracket = re.compile(r"\b(C-[PKB]\d+)(?:\.\d+)?\s*\(([^()]*versions?[^()]*)\)", re.IGNORECASE)
    comma = re.compile(r"\b(C-[PKB]\d+)(?:\.\d+)?,\s*(versions?\b\s*)(\S*)", re.IGNORECASE)
    number = re.compile(r"(\d+\.\d+)(?=[,:;\s).]|$)")

    def checked(cid: str, version: str | None, shown: str) -> None:
        if cid != cid.upper():
            problems.append(f"{cid}: a contract id is written in capitals ({cid.upper()})")
            return
        if version is None:
            problems.append(f"{cid} ({shown}): the cited Version cannot be read")
        elif cid not in have:
            problems.append(f"{cid} (Version {version}): no such contract")
        elif version not in have[cid]["reached"]:
            problems.append(f"{cid} (Version {version}): reached {sorted(have[cid]['reached'])}")

    for cid, inner in bracket.findall(text):
        if re.match(r"\s*versions?", inner, re.IGNORECASE):
            m = re.match(r"\s*versions?\s+" + number.pattern, inner, re.IGNORECASE)
            if m and re.match(r"\s*versions\b", inner, re.IGNORECASE):
                for each in number.findall(re.split(r"[:;]", inner)[0]):
                    checked(cid, each, inner.strip())
            else:
                checked(cid, m.group(1) if m else None, inner.strip())
    for cid, _, after in comma.findall(text):
        m = number.match(after)
        checked(cid, m.group(1) if m else None, f"Version {after}")
    for rel, symbol in sorted(
        set(re.findall(r"([\w./-]+\.\w+)::([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*)", text))
    ):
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


# --- a study: the numbers (weights, scores, totals, the lead) -------------------------------------------


def parse_study(text: str) -> tuple[dict | None, list[str]]:
    """The weights and scores of a study (ids, options, the stated totals), and what is wrong with them."""
    ct = [
        t
        for t in tables(block(text, "Criteria and weights") or [])
        if "weight" in [c.lower() for c in t[0]]
    ]
    st = tables(block(text, "Scores") or [])
    if not ct or not st:
        return None, ["numbers: the Criteria and Scores sections each need a table"]
    head = [c.lower() for c in ct[0][0]]
    if "id" not in head:
        return None, ["numbers: the criteria table needs an Id column"]
    if any(len(r) != len(head) for r in ct[0][2:]):
        return None, ["numbers: the criteria table rows differ in width from its header"]
    ids = [plain(r[head.index("id")]) for r in ct[0][2:]]
    try:
        exact = [Fraction(plain(r[head.index("weight")])) for r in ct[0][2:]]
    except ValueError as err:
        return None, [f"numbers: a weight cell is not a plain number ({err})"]
    weights = [float(x) for x in exact]
    if abs(sum(weights) - 1) < 1e-6:
        scale = 1.0
    elif abs(sum(weights) - 100) < 1e-6:
        scale = 0.01
    else:
        return None, [f"numbers: the weights sum to {sum(weights)}, not 1 or 100"]
    width = len(st[0][0])
    if any(len(r) != width for r in st[0][2:]) or not all(plain(c).split() for c in st[0][0][1:]):
        return None, [
            "numbers: the Scores table rows differ in width from its header (or an option is unnamed)"
        ]
    cells: dict[str, list[int]] = {}
    stated: list[float] = []
    places: list[int] = []
    for row in st[0][2:]:
        if "total" in plain(row[0]).lower():
            found = [re.search(r"\d+(?:\.(\d+))?", c) for c in row[1:]]
            if not all(found):
                return None, ["numbers: a Total cell holds no number"]
            stated = [float(f.group()) for f in found if f]
            places = [len(f.group(1) or "") for f in found if f]
        else:
            lead = [re.match(r"\**(\d)", c.strip()) for c in row[1:]]
            if not all(lead):
                bad = next(c for c, m in zip(row[1:], lead, strict=True) if not m)
                return None, [
                    f"numbers: the Scores cell {bad.strip()!r} does not start with a digit"
                ]
            cells[plain(row[0])] = [int(m.group(1)) for m in lead if m]
    if set(cells) != set(ids) or not stated:
        return None, ["numbers: the Scores rows must be the criteria's ids, then a Total row"]
    return (
        {
            "ids": ids,
            "w": [x * scale for x in weights],
            "scale": Fraction(1)
            if scale == 1.0
            else Fraction(100),  # the top weight: 1 for decimals, 100 for points
            "wx": [x * Fraction(scale).limit_denominator(100) for x in exact],
            "digits": 3 if scale == 1.0 else 2,  # the precision a flip point is stated to
            "options": [plain(c).split()[0] for c in st[0][0][1:]],
            "S": [cells[i] for i in ids],
            "totals": stated,
            "places": places,
        },
        [],
    )


def totals(w: list[float], s: list[list[int]]) -> list[float]:
    """The weighted total of each option."""
    return [sum(w[i] * s[i][j] for i in range(len(w))) for j in range(len(s[0]))]


def winners(tot: list[float]) -> list[int]:
    """The options that lead, totals rounded to nine decimals."""
    top = max(round(t, 9) for t in tot)
    return [j for j, t in enumerate(tot) if round(t, 9) == top]


def breakpoints(st: dict, k: int) -> list[tuple[str, Fraction, list[str]]]:
    """Every crossing at which the leader changes as the weight of criterion `k` runs across its range.

    The other weights are scaled in proportion (w_j (1 - x) / (1 - w_k)). Each total is a line in x, so the leader's
    changes are found exactly, in closed form: the pairwise crossings inside the range, and the leader (the set of
    leaders, where lines coincide) between each two. A breakpoint is (`above` or `below` the base weight, its weight
    on the study's scale, the options that lead past it, away from the base).
    """
    w = st["wx"]
    share = [x / sum(w) for x in w]
    rest = 1 - share[k]
    if rest == 0:
        return []
    n_o = len(st["S"][0])
    icpt = [
        sum(share[i] / rest * st["S"][i][o] for i in range(len(share)) if i != k)
        for o in range(n_o)
    ]
    slope = [st["S"][k][o] - icpt[o] for o in range(n_o)]
    cuts = {Fraction(0), Fraction(1)}
    for o in range(n_o):
        for p in range(o + 1, n_o):
            if slope[o] != slope[p]:
                x = (icpt[p] - icpt[o]) / (slope[o] - slope[p])
                if 0 < x < 1:
                    cuts.add(x)
    cuts_sorted = sorted(cuts)

    def leaders(x: Fraction) -> frozenset[int]:
        tot = [icpt[o] + slope[o] * x for o in range(n_o)]
        return frozenset(o for o in range(n_o) if tot[o] == max(tot))

    sides = [leaders((a + b) / 2) for a, b in pairwise(cuts_sorted)]
    found: list[tuple[str, Fraction, list[str]]] = []
    for x, left, right in zip(cuts_sorted[1:], sides, sides[1:], strict=False):
        if left != right:
            above = x > share[k]
            past = right if above else left
            found.append(
                (
                    "above" if above else "below",
                    x * st["scale"],
                    [st["options"][o] for o in sorted(past)],
                )
            )
    return found


def draws(st: dict, seed: int, kind: str, n: int = DRAWS) -> list[Fraction]:
    """The count of the 20,000 draws each option leads, exactly; a tie shares the draw equally."""
    rng = random.Random(seed)
    n_c, n_o = len(st["w"]), len(st["S"][0])
    count = [Fraction(0)] * n_o
    for _ in range(n):
        if kind == "weights":
            x = [rng.expovariate(1.0) for _ in range(n_c)]
            w, s = [v / sum(x) for v in x], st["S"]
        else:
            w, s = st["w"], [[0] * n_o for _ in range(n_c)]
            for j in range(n_o):
                for i in range(n_c):
                    s[i][j] = min(5, max(1, st["S"][i][j] + rng.choice((-1, 0, 1))))
        lead = winners(totals(w, s))
        for j in lead:
            count[j] += Fraction(1, len(lead))
    return count


def stated_flips(robust: list[str]) -> dict[str, list[tuple[str, str, str | None]]]:
    """The flip clauses a Robustness section states, by criterion id: (direction, figure, who leads).

    From a sweep table (`above n, X leads`, `below n, X leads`, `none`), or from sentences reading
    `criterion k ... above n`, which name no leader.
    """
    flips: dict[str, list[tuple[str, str, str | None]]] = {}
    for t in tables(robust):
        if plain(t[0][0]).lower().startswith("criterion"):
            for r in t[2:]:
                found = re.findall(r"(above|below) (\d+(?:\.\d+)?)(?:,? (\w+) leads)?", r[1])
                flips.setdefault(plain(r[0]).split()[0], []).extend(
                    (d, n, who or None) for d, n, who in found
                )
    prose = " ".join(line for line in robust if not line.lstrip().startswith("|"))
    for cid, way, figure in re.findall(
        r"[Cc]riterion (\w+)\b(?:[^.\n]|\.(?=\d))*?(above|below) (\d+(?:\.\d+)?)", prose
    ):
        flips.setdefault(cid, []).append((way, figure, None))
    return flips


def tie_mentions(robust: list[str]) -> dict[str, bool]:
    """Whether a criterion's row of the sweep table, or its sentence, says `tie`."""
    said: dict[str, bool] = {}
    for t in tables(robust):
        if plain(t[0][0]).lower().startswith("criterion"):
            for r in t[2:]:
                said[plain(r[0]).split()[0]] = "tie" in r[1]
    for line in robust:
        for cid in re.findall(r"[Cc]riterion (\w+)\b", line):
            said[cid] = said.get(cid, False) or "tie" in line
    return said


def stated_shares(rest: str) -> dict[str, str]:
    """The `Option n%` shares at the start of `rest` as written (`C, D and E 0.0%` gives each of C, D and E)."""
    cut = re.search(r"\.(?=\s|$)|\((?![\d,]+ draws\))", rest)
    shares: dict[str, str] = {}
    for names, figure in re.findall(
        r"([A-Za-z][\w ,-]*?)\s+(\d+(?:\.\d+)?)%", rest[: cut.start() if cut else None]
    ):
        for name in re.split(r",\s*|\s+and\s+", names.strip()):
            if name:
                shares[name] = figure
    return shares


SHARE_LINES = (
    ("Random weights", "weights", r"Random weights\**\s*\(([^)]*)\):\s*(.*)"),
    (
        "Cell shifts",
        "cells",
        (
            r"(?:Cell shifts|Cells shifted by one point|Each cell varied by up to one point"
            r"|Each score shifted by -1, 0 or \+1)\**\s*\(([^)]*)\):\s*(.*)"
        ),
    ),
)


def number_problems(text: str) -> list[str]:
    """R-5 and R-6: the weights, totals, lead (a tie stated and verified), flip points and the two draw sets."""
    st, problems = parse_study(text)
    if st is None:
        return problems
    robust = block(text, "Robustness") or []
    flat = " ".join(robust)
    prose = " ".join(line for line in robust if not line.lstrip().startswith("|"))  # not sweep rows
    for name, want, got, d in zip(
        st["options"], st["totals"], totals(st["w"], st["S"]), st["places"], strict=True
    ):
        if abs(want - got) > 0.5 * 10**-d + 1e-9:
            problems.append(f"totals: {name} states {want:.{d}f}, computed {got:.{max(d, 2)}f}")
    lead = winners(totals(st["w"], st["S"]))
    names = [st["options"][j] for j in lead]
    claims = []
    for m in re.finditer(
        r"\b((?:\w+,\s*)+(?:and )?\w+|(?:\w+, )*\w+ and \w+) tie(?:[;.,]| for the lead)", prose
    ):
        names_in = re.split(r",\s*(?:and\s+)?|\s+and\s+", m.group(1))
        if not all(n in st["options"] for n in names_in):
            continue
        claims.append(m.group(1))
    for claim in claims:
        stated = sorted(re.split(r",\s*(?:and\s+)?|\s+and\s+", claim))
        if stated != sorted(names):
            problems.append(
                f"tie: the study states a tie of {', '.join(stated)}, computed leaders {', '.join(names)}"
            )
    if len(lead) > 1 and not claims:
        problems.append(
            f"tie: the base totals tie for the lead ({', '.join(names)}) and the study does not say so"
        )
    if len(lead) == 1:
        problems += flip_problems(st, robust)
    method = re.search(r"seed (\d+)", flat)
    for label, kind, pattern in SHARE_LINES:
        m = re.search(pattern, flat)
        if not m:
            problems.append(f"{label}: no line stating its shares")
            continue
        stated_n = re.search(r"([\d,]+) draws", m.group(1))
        n = int(stated_n.group(1).replace(",", "")) if stated_n else DRAWS
        own = re.search(r"seed (\d+)", m.group(1)) or method
        counts = draws(st, int(own.group(1)) if own else DEFAULT_SEED, kind, n)
        want = stated_shares(m.group(2))
        for name, count in zip(st["options"], counts, strict=True):
            exact = count * 100 / n
            if name in want and abs(Fraction(want[name]) - exact) > Fraction(1, 10):
                problems.append(
                    f"{label}: {name} states {want[name]}%, computed {float(exact):.1f}% (within 0.1)"
                )
            elif name not in want and exact > Fraction(1, 10):
                problems.append(f"{label}: {name} is not stated and computed {float(exact):.1f}%")
    problems += unranked_problems(text)
    return problems


def digits_of(figure: str) -> int:
    """The decimals a figure is stated to."""
    return len(figure.split(".")[1]) if "." in figure else 0


def flip_problems(st: dict, robust: list[str]) -> list[str]:
    """R-5: each criterion's stated crossings against every computed one (the leader's changes), to the stated precision.

    A stated figure passes within one unit of its own last digit; a crossing found by one side only is an error;
    a stated end-of-range tie must be true, and an unstated one is not required.
    """
    problems: list[str] = []
    stated = stated_flips(robust)
    for k, cid in enumerate(st["ids"]):
        computed = breakpoints(st, k)
        have = stated.get(cid, [])
        matched: set[int] = set()
        for way, figure, who in have:
            tolerance = Fraction(1) / 10 ** digits_of(figure)
            hit = [
                i
                for i, (d, x, past) in enumerate(computed)
                if d == way
                and abs(x - Fraction(figure)) <= tolerance
                and (who is None or who in past)
            ]
            if hit:
                matched |= set(hit)
            else:
                near = [
                    f"{d} {float(x):.{max(digits_of(figure), 2)}f} ({', '.join(p)} lead)"
                    for d, x, p in computed
                ]
                close = [
                    p for d, x, p in computed if d == way and abs(x - Fraction(figure)) <= tolerance
                ]
                if close and who is not None:
                    problems.append(
                        f"flip: criterion {cid} {way} {figure} names {who}, computed {', '.join(close[0])}"
                    )
                else:
                    problems.append(
                        f"flip: criterion {cid} states {way} {figure}, but none exists there (computed {near or 'none'})"
                    )
        for i, (d, x, past) in enumerate(computed):
            if i not in matched:
                problems.append(
                    f"flip: criterion {cid} flips the leader {d} {float(x):.{st['digits']}f} ({', '.join(past)} lead) and the study states none"
                )
    problems += tie_claim_problems(st, robust)
    return problems


def tie_claim_problems(st: dict, robust: list[str]) -> list[str]:
    """A stated `at 100, A and B tie` must be true: the named options have equal totals there."""
    problems: list[str] = []
    for t in tables(robust):
        if not plain(t[0][0]).lower().startswith("criterion"):
            continue
        for r in t[2:]:
            cid = plain(r[0]).split()[0]
            if cid not in st["ids"]:
                continue
            k = st["ids"].index(cid)
            for at, names in re.findall(r"at (\d+(?:\.\d+)?), ((?:\w+, )*\w+ and \w+) tie", r[1]):
                named = re.split(r",\s*|\s+and\s+", names)
                if any(n not in st["options"] for n in named):
                    continue
                x = Fraction(at) / Fraction(st["scale"])
                w = st["wx"]
                share = [v / sum(w) for v in w]
                rest = 1 - share[k]
                tot = {
                    o: x * st["S"][k][j]
                    + (1 - x)
                    * sum(share[i] / rest * st["S"][i][j] for i in range(len(share)) if i != k)
                    for j, o in enumerate(st["options"])
                    if rest != 0
                }
                if len({tot.get(n) for n in named}) != 1:
                    problems.append(
                        f"flip: criterion {cid} at {at}: {' and '.join(named)} do not tie"
                    )
    return problems


NOT_RANKED = re.compile(
    r"\b((?:\w+, )*\w+ (?:and|against) \w+) (?:are |is )?not ranked|(?:does|do) not rank them"
)
LOCAL = re.compile(r"\b(?:share[sd]?|same|identical)\b", re.IGNORECASE)
REC = re.compile(r"\bno (?:new )?dependenc(?:y|ies)\b", re.IGNORECASE)


def unranked_problems(text: str) -> list[str]:
    """`Not ranked` is for options making the same decision: the paragraph or bullet, or the Recommendation, names it."""
    units = [u for chunk in re.split(r"\n\s*\n", text) for u in re.split(r"\n(?=\s*[-*] )", chunk)]
    recommendation = "\n".join(block(text, "Recommendation") or [])
    return [
        "not ranked: the line names no shared decision"
        for unit in units
        if NOT_RANKED.search(unit) and not (LOCAL.search(unit) or REC.search(recommendation))
    ]
