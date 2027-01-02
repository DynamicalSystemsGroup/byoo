"""The inputs table (WP41, D-6; R-10): where each phase 4 input goes, held as data beside the registry.

``inputs.yaml`` has one row per entry of the breakdown's table "Where each phase 4 input goes", every item of
``candidate.md`` section 4 among them, each failure of the check shown on a sample first. An item no cell of the table
names sits under the package whose goal names it; an entry the table calls "not design gaps" is out of phase 4. WP49's
figure, the open rows of phase 4's packages, is printed by the last test (``-rP``) and by running this file.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import yaml
from test_conformance_registry import CHECKS

ROOT = Path(__file__).resolve().parents[2]
INPUTS = ROOT / "tests" / "conformance" / "inputs.yaml"
CANDIDATE = ROOT / "notes" / "mission-3" / "design" / "candidate.md"
BREAKDOWN = ROOT / "work-packages" / "MISSION-3-phase-4-breakdown.md"
PACKAGES = tuple(f"WP{n}" for n in range(41, 50))
OUT = "out of phase 4"
TOKEN = re.compile(
    r"\bN\d\b|\bO-\d+\b|\bC-[PKB]\d+\.\d+\b|\bG-N2\b|\bM7d\b|\bF-4\b|\bC8h\b|\bS\d+(?: F\d)?\b"
    r"|clock item|stuck call's cap|engine inputs"
)
ALIAS = {"stuck call's cap": "stuck oracle call"}
"""The table's short name for an item, and the name section 4 and the package's goal give it."""
OTHER = ("O-21", "C-B5.38", "C8h", "stuck oracle call")
"""Section 4's other inputs after its four lags: O-21's bound, the step bound's meter, C8h, the stuck call's cap."""


def section(text: str) -> dict[int, str]:
    """Section 4's lines of ``candidate.md``, by line number."""
    lines = text.splitlines()
    start = next(i for i, s in enumerate(lines) if s.startswith("## 4. "))
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("## "))
    return {i + 1: lines[i] for i in range(start, end)}


def items(lines: dict[int, str]) -> tuple[dict[str, int], list[str]]:
    """Each item of section 4 and its line: the numbered defects, N1 to N6, the engine and other inputs."""
    found: dict[str, int] = {}
    problems: list[str] = []
    for n, line in lines.items():
        if m := re.match(r"(\d+)\. \*\*|- \*\*(N\d)\. ", line):
            found[m.group(1) or m.group(2)] = n
        elif line.startswith("**Inputs for the engine"):
            m = re.search(r"engine-side phase 4 inputs \(([^)]*)\)", line)
            found |= dict.fromkeys(TOKEN.findall(m.group(1) if m else ""), n)
            found |= {"clock item": n} if "clock item" in line else {}
        elif line.startswith("**Other phase 4 inputs:**"):
            m = re.search(r"section 7: ([^)]*)\)", line)
            found |= dict.fromkeys(TOKEN.findall(m.group(1) if m else ""), n)
            problems += [f"{o}: not in section 4's other inputs" for o in OTHER if o not in line]
            found |= dict.fromkeys((o for o in OTHER if o in line), n)
    return found, problems


def unparen(cell: str) -> str:
    while re.search(r"\([^()]*\)", cell):
        cell = re.sub(r"\([^()]*\)", "", cell)
    return cell


def table(text: str, engine: list[str]) -> tuple[dict[str, set[str]], dict[str, str], list[str]]:
    """Each entry of the breakdown's table with its packages, and each package's goal."""
    cols = ["package", "base defects", "other inputs"]
    rows, problems = CHECKS.table_in(text, "Where each phase 4 input goes", cols)
    cols = ["#", "package", "goal", "fixes for later", "size"]
    goals, more = CHECKS.table_in(text, "The packages, in order", cols)
    places: dict[str, set[str]] = {}
    for package, defects, other in rows:
        pkg = OUT if package.lower() == OUT else CHECKS.plain(package)
        for t in re.findall(r"\b\d+\b", unparen(defects)):
            places.setdefault(t, set()).add(pkg)
        for sentence in re.split(r"(?<=\.) ", unparen(other)):
            for t in TOKEN.findall(sentence):
                for i in engine if t == "engine inputs" else [ALIAS.get(t, t)]:
                    places.setdefault(i, set()).add(OUT if "not design gaps" in sentence else pkg)
    return places, {g[0]: g[2] for g in goals}, problems + more


def row_problems(row: dict, lines: dict[int, str], found: dict[str, int]) -> list[str]:
    """A row's package, state, commit and source line."""
    item, line, state = str(row.get("item")), row.get("line"), row.get("state")
    problems = []
    if row.get("package") not in (*PACKAGES, OUT):
        problems.append(f"{item}: package {row.get('package')!r}, not WP41 to WP49 or {OUT!r}")
    if state not in ("open", "closed"):
        problems.append(f"{item}: state {state!r}, not open or closed")
    if (state == "closed") != bool(row.get("commit")):
        problems.append(f"{item}: {state} {'with' if row.get('commit') else 'with no'} commit")
    if item in found and line != found[item]:
        problems.append(f"{item}: line {line}, section 4 names it at {found[item]}")
    elif item not in found and line is not None and item not in lines.get(line, ""):
        problems.append(f"{item}: line {line} of section 4 does not name it")
    elif line is None and any(item in s for s in lines.values()):
        problems.append(f"{item}: no line, and section 4 names it")
    return problems


def problems_of(rows: list[dict], candidate: str, breakdown: str) -> list[str]:
    """R-10: every item of section 4 and entry of the breakdown's table, once in its package, well formed."""
    lines = section(candidate)
    found, problems = items(lines)
    engine = [i for i, n in found.items() if "engine-side" in lines[n] and i != "clock item"]
    places, goals, more = table(breakdown, engine)
    have = Counter((str(r.get("item")), r.get("package")) for r in rows)
    problems += more + [
        f"{i}: an item of section 4 with no row" for i in sorted(set(found) - {i for i, _ in have})
    ]
    problems += [
        f"{i}: in {p}'s row of the breakdown's table, with no row there"
        for i, ps in sorted(places.items())
        for p in sorted(ps)
        if (i, p) not in have
    ]
    problems += [f"{i}: entered {n} times under {p}" for (i, p), n in sorted(have.items()) if n > 1]
    for i, p in sorted(have):
        if i in places and p not in places[i]:
            problems.append(f"{i}: under {p}, the breakdown's table puts it in {sorted(places[i])}")
        elif i not in places and i in found and i not in goals.get(p, ""):
            problems.append(f"{i}: no cell of the breakdown's table names it, nor {p}'s goal")
        elif i not in places and i not in found:
            problems.append(f"{i}: neither an item of section 4 nor an entry of the table")
    return problems + [p for r in rows for p in row_problems(r, lines, found)]


def open_rows(rows: list[dict]) -> Counter:
    """WP49's figure: the open rows of phase 4's packages, by package."""
    return Counter(r["package"] for r in rows if r["state"] == "open" and r["package"] != OUT)


def rows_of() -> list[dict]:
    return yaml.safe_load(INPUTS.read_text(encoding="utf-8"))["inputs"]


CANDIDATE_SAMPLE = """## 4. After his read

1. **One:** a.
2. **Two:** b.
- **N1. Stand-in** (x): c.
**Inputs for the engine** (x): six engine-side phase 4 inputs (O-4, O-5). **The clock item** (M5). O-3.
**Other phase 4 inputs:** lags (section 7: G-N2, M7d's gap), and O-21, C-B5.38, C8h, a stuck oracle call.
## 5. Next
"""
BREAKDOWN_SAMPLE = """## The packages, in order

| # | Package | Goal | Fixes for later | Size |
|---|---|---|---|---|
| WP45 | x | the step limit (C-B5.38) | x | 1 |
| WP46 | x | C8h's build | x | 1 |

## Where each phase 4 input goes

| Package | Base defects | Other inputs |
|---|---|---|
| WP42 | 1 (one), 2 | S1 F2 |
| WP44 | None | N1 (x); M7d |
| WP46 | 2's half | The engine inputs above; the clock item; G-N2; O-21; the stuck call's cap. O-3 is, not design gaps |
"""
GOOD = yaml.safe_load("""
  - {item: "1", package: WP42, line: 3, state: open}
  - {item: "2", package: WP42, line: 4, state: open}
  - {item: "2", package: WP46, line: 4, state: open}
  - {item: "N1", package: WP44, line: 5, state: open}
  - {item: "O-4", package: WP46, line: 6, state: open}
  - {item: "O-5", package: WP46, line: 6, state: closed, commit: abc1234}
  - {item: "clock item", package: WP46, line: 6, state: open}
  - {item: "G-N2", package: WP46, line: 7, state: open}
  - {item: "M7d", package: WP44, line: 7, state: open}
  - {item: "O-21", package: WP46, line: 7, state: open}
  - {item: "C-B5.38", package: WP45, line: 7, state: open}
  - {item: "C8h", package: WP46, line: 7, state: open}
  - {item: "stuck oracle call", package: WP46, line: 7, state: open}
  - {item: "O-3", package: out of phase 4, line: 6, state: closed, commit: abc1234}
  - {item: "S1 F2", package: WP42, line: null, state: open}
""")


def test_a_sample_item_missing_twice_misplaced_named_nowhere_or_malformed_fails():
    def check(rows):
        return problems_of(rows, CANDIDATE_SAMPLE, BREAKDOWN_SAMPLE)

    def but(item, pkg, **change):
        return [{**r, **change} if (r["item"], r["package"]) == (item, pkg) else r for r in GOOD]

    assert check(GOOD) == []
    for rows, found in [
        ([r for r in GOOD if r["item"] != "N1"], "N1: an item of section 4 with no row"),
        ([*GOOD, GOOD[0]], "1: entered 2 times under WP42"),
        ([r for r in GOOD if r is not GOOD[2]], "2: in WP46's row of the breakdown's table"),
        ([r for r in GOOD if r["item"] != "S1 F2"], "S1 F2: in WP42's row of the breakdown's"),
        (but("C8h", "WP46", package="WP45"), "C8h: no cell of the breakdown's table names it"),
        (but("O-3", OUT, package="WP46"), "O-3: under WP46, the breakdown's table puts it in"),
        ([*GOOD, {**GOOD[0], "item": "O-9"}], "O-9: neither an item of section 4 nor an entry"),
        (but("1", "WP42", package="WP40"), "1: package 'WP40', not WP41 to WP49"),
        (but("1", "WP42", state="done"), "1: state 'done', not open or closed"),
        (but("1", "WP42", state="closed"), "1: closed with no commit"),
        (but("1", "WP42", commit="abc1234"), "1: open with commit"),
        (but("1", "WP42", line=4), "1: line 4, section 4 names it at 3"),
        (but("S1 F2", "WP42", line=3), "S1 F2: line 3 of section 4 does not name it"),
        (but("O-3", OUT, line=None), "O-3: no line, and section 4 names it"),
    ]:
        assert [p for p in check(rows) if p.startswith(found)], found


def test_every_input_has_one_row_in_its_package():
    candidate = CANDIDATE.read_text(encoding="utf-8")
    breakdown = BREAKDOWN.read_text(encoding="utf-8")
    found, problems = items(section(candidate))
    assert problems == [] and len(found) == 37 + 6 + 7 + 8
    assert problems_of(rows_of(), candidate, breakdown) == []


def test_the_open_rows_of_phase_4_are_counted():
    count = open_rows(rows_of())
    print(f"inputs: {sum(count.values())} open in phase 4:", dict(sorted(count.items())))
    assert count["WP41"] == 0


if __name__ == "__main__":
    test_the_open_rows_of_phase_4_are_counted()
