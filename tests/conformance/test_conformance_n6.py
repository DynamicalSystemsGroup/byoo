"""N6 taken in (WP41, R-9): every clause the closure left unrun is in the registry with its closure row.

The closure table (``notes/mission-3/closure/README.md``) names, row by row, in its *Not run* cells, each clause whose
test form phase 3 did not run. Each such clause's entry in ``registry.yaml`` carries, in its ``n6`` field, one item per
row: the row, the share of the test form that row names (``all`` for the whole, default 11) and, where a share needs a
live platform, ``n1`` naming it (N1's). The entry's closing package is the package that runs it.

A cell's ids are read as ``trade_study_checks``' ``expand`` reads a run. Shares that name no id are entered by hand
against the clauses their text names, as data here; two ids are cited as run or as context, each left out of its cell.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from test_conformance_registry import CHECKS, entries

ROOT = Path(__file__).resolve().parents[2]
CLOSURE = ROOT / "notes" / "mission-3" / "closure" / "README.md"
CONTEXT = {"C-K4 process and metric": {"C-K4.3"}, "C-B5 adapter and action contract": {"C-B5.29"}}
"""C-K4.3's refusals at assembly are cited as run in process; C-B5.29 is cited for why no adapter call carries a
signal's finding."""
NAMED = {"S9 actuator": {"C-B5.16"}, "C-K1 role and process": {"C-K1.6"}}
NAMED["C-B1 domain adapter"] = {"C-B1.1", "C-B1.15"}
"""Shares named with no clause id, entered by hand: S9's store behind ``HeldState`` (C-B5.16), C-K1's "its confirm
steps' grants" (C-K1.6), and, in the hookup rows C-B1's cell points to, a token moved by an edit in place or surviving
a history rewrite (C-B1.1) and C-B1.15's fields kept within the 124-byte bound."""
POINTERS = {"S5 ledger": ("C-B3 ledger and event schema", "C-P4 ledger slot")}
"""S5's cell reads "as the C-B3 and C-P4 rows"."""


def not_run(text: str) -> tuple[dict[str, set[str]], list[str]]:
    """Each clause a *Not run* cell names, with the rows that name it; and each cell with no id and no entry here."""
    found = CHECKS.tables(CHECKS.block(text, "The table") or [])
    cells = {r[0]: r[4][r[4].index("Not run") :] for r in found[0][2:] if "Not run" in r[4]}
    named = {row: CHECKS.expand(cell) - CONTEXT.get(row, set()) for row, cell in cells.items()}
    named |= {row: named.get(row, set()) | ids for row, ids in NAMED.items()}
    named |= {row: set().union(*(named.get(p, set()) for p in to)) for row, to in POINTERS.items()}
    problems = [f"{row}: a Not run cell that names no clause" for row in cells if not named[row]]
    problems += [
        f"{row}: entered here, with no Not run cell" for row in {*NAMED, *POINTERS} - set(cells)
    ]
    want: dict[str, set[str]] = {}
    for row, ids in named.items():
        for i in ids:
            want.setdefault(i, set()).add(row)
    return want, problems


def n6_problems(rows: list[dict], want: dict[str, set[str]]) -> list[str]:
    """R-9: each entry's N6 rows are exactly the rows that left it unrun, each with its share."""
    problems = []
    for r in rows:
        items = r.get("n6") or []
        if r.get("n6") is not None and not (isinstance(items, list) and items):
            problems.append(f"{r['id']}: n6 is neither null nor a list of rows")
            continue
        for m in items:
            if not str(m.get("share") or "").strip() or set(m) - {"row", "share", "n1"}:
                problems.append(
                    f"{r['id']}: N6 row {m.get('row')!r} needs a row, a share and at most n1"
                )
        have = {m.get("row") for m in items}
        problems += [
            f"{r['id']}: Not run in {w}, with no N6 row"
            for w in sorted(want.get(r["id"], set()) - have)
        ]
        problems += [
            f"{r['id']}: stale N6 row {h}" for h in sorted(have - want.get(r["id"], set()), key=str)
        ]
    return problems + [
        f"{i}: Not run, and not in the registry"
        for i in sorted(set(want) - {r["id"] for r in rows})
    ]


SAMPLE = """## The table

| Part | Contract | Component | Trade | Status now | Test |
|---|---|---|---|---|---|
| S1 world model | C-P1 | x | x | working in part: C-P1.2 runs. Not run: C-P1.1, C-P1.3's refusal (N6) | x |
| S5 ledger | C-P4 | x | x | working in part. Not run: as the C-P4 row (N6) | x |
| S9 actuator | C-B5 | x | x | working in part. Not run: the store (N6) | x |
| C-P4 ledger slot | C-P4 | x | x | Not run: C-P4.9 to C-P4.10 (N6) | x |
| C-K4 process and metric | C-K4 | x | x | Not run: C-K4.1 (N6); C-K4.3's refusals run in process | x |
| C-K1 role and process | C-K1 | x | x | Not run: its confirm steps' grants (N6) | x |
| C-B1 domain adapter | C-B1 | x | x | Not run: what the hookup rows name as not built (N6) | x |
"""
E = {"version": "0.8", "status": "failing", "closes": "WP42", "subject": "spec"}
ROWS = [
    {"id": "C-P1.1", **E, "n6": [{"row": "S1 world model", "share": "all"}]},
    {"id": "C-P1.2", **E, "n6": None},
    {"id": "C-P1.3", **E, "n6": [{"row": "S1 world model", "share": "its refusal"}]},
    *(
        {"id": i, **E, "n6": [{"row": "C-B1 domain adapter", "share": "x"}]}
        for i in ("C-B1.1", "C-B1.15")
    ),
    {"id": "C-K4.1", **E, "n6": [{"row": "C-K4 process and metric", "share": "all"}]},
    {"id": "C-K1.6", **E, "n6": [{"row": "C-K1 role and process", "share": "its grants"}]},
    {
        "id": "C-B5.16",
        **E,
        "n6": [{"row": "S9 actuator", "share": "the store", "n1": "a live platform"}],
    },
    *(
        {
            "id": i,
            **E,
            "n6": [
                {"row": "C-P4 ledger slot", "share": "all"},
                {"row": "S5 ledger", "share": "all"},
            ],
        }
        for i in ("C-P4.9", "C-P4.10")
    ),
]


def test_the_planted_table_reads_each_cell_and_the_registry_agrees():
    want, problems = not_run(SAMPLE)
    assert problems == []
    assert want == {
        "C-P1.1": {"S1 world model"},
        "C-P1.3": {"S1 world model"},
        "C-B5.16": {"S9 actuator"},
        "C-K1.6": {"C-K1 role and process"},
        "C-K4.1": {"C-K4 process and metric"},
        "C-B1.1": {"C-B1 domain adapter"},
        "C-B1.15": {"C-B1 domain adapter"},
        "C-P4.9": {"C-P4 ledger slot", "S5 ledger"},
        "C-P4.10": {"C-P4 ledger slot", "S5 ledger"},
    }
    assert n6_problems(ROWS, want) == []


@pytest.mark.parametrize(
    "change, found",
    [
        ({"id": "C-P1.3", "n6": None}, "C-P1.3: Not run in S1 world model, with no N6 row"),
        (
            {"id": "C-P1.2", "n6": [{"row": "S1 world model", "share": "all"}]},
            "C-P1.2: stale N6 row S1 world model",
        ),
        (
            {"id": "C-P1.1", "n6": [{"row": "S1 world model", "share": " "}]},
            "C-P1.1: N6 row 'S1 world model' needs",
        ),
        ({"id": "C-P1.1", "n6": []}, "C-P1.1: n6 is neither null nor a list of rows"),
        (
            {"id": "C-P4.9", "n6": [{"row": "C-P4 ledger slot", "share": "all"}]},
            "C-P4.9: Not run in S5 ledger",
        ),
    ],
    ids=["missing", "stale", "no share", "empty", "a pointer's row missing"],
)
def test_a_planted_missing_or_stale_n6_row_fails(change, found):
    rows = [{**r, **change} if r["id"] == change["id"] else r for r in ROWS]
    assert [p for p in n6_problems(rows, not_run(SAMPLE)[0]) if p.startswith(found)]


def test_a_planted_clause_missing_from_the_registry_or_a_cell_with_no_clause_fails():
    want, _ = not_run(SAMPLE)
    assert n6_problems(ROWS[1:], want) == ["C-P1.1: Not run, and not in the registry"]
    cited = SAMPLE.replace("C-P4.9 to C-P4.10 (N6)", "C-P4.9 to C-P4.10, C-K4.3 (N6)")
    assert n6_problems(ROWS, not_run(cited)[0]) == ["C-K4.3: Not run, and not in the registry"]
    bare = SAMPLE.replace("C-P4.9 to C-P4.10 (N6)", "nothing named (N6)")
    assert not_run(bare)[1] == [
        "S5 ledger: a Not run cell that names no clause",
        "C-P4 ledger slot: a Not run cell that names no clause",
    ]


def test_every_clause_the_closure_left_unrun_has_its_n6_rows():
    want, problems = not_run(CLOSURE.read_text(encoding="utf-8"))
    assert problems == []
    assert len(want) == 74 and len(set(want) - {"C-B5.16", "C-K1.6", "C-B1.1", "C-B1.15"}) == 70
    assert n6_problems(entries(), want) == []
