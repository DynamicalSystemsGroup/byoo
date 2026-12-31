"""R-13's derivation trials checked against the code, not by report.

Each trial (`work-packages/WP14c-trials/trial-{A,B,C,D}.md`, frozen records) derived the resolution of one or
two games from the documents. Here every `| W-` row of their wire tables, and every row of their block
tables, is compared with the resolution the code builds for that game with `Binding.reduce()`.
"""

from __future__ import annotations

import re

import pytest
from functional import byoo
from functional.examples import eligibility, letters, minimal, traceability
from functional.glossary import ROOT
from functional.model import Tier

TRIALS = ROOT / "work-packages" / "WP14c-trials"
ALL = {**byoo.WIRES, **byoo.CROSS}
NAME = {id(w): k for k, w in ALL.items()}
CROSS = set(byoo.CROSS)
LATER = {"W-56", "W-57", "W-58", "W-59"}
LATER_BLOCKS = {
    "receipt input"
}  # the receipt input and its wires came after the trials, which are not edited
BLOCKS = {b.name: b for b in byoo.BLOCKS if b.name not in LATER_BLOCKS}
RETIRED = {
    "land": "actuate",
    "observe": "observation",
    "logging rules": "ledger rules",
    "logging pipeline": "ledger pipeline",
    "loss inputs": "measure inputs",
    "loss evaluation": "metric evaluation",
}  # the frozen trial records are not edited: they name the block as it was called
RETIRED_PORTS = {
    "answer": "move_result",
    "proposal": "move",
    "queries": "questions",
    "losses": "metrics",
}  # a port, and a type, as the trials called them
RETIRED_BLOCKS = {
    "verbose " + "persistence"
}  # the trials' block 17, with its wire W-42 and the mark χ:
RETIRED_WIRES = {
    "W-42"
}  # the base has no persistence component, so a trial's row for either is skipped
RETIRED_TYPES = {
    "Answer": "MoveResult",
    "Proposal": "Move",
    "OracleInputs": "MeasureInputs",
    "RawLosses": "Measures",
    "Losses": "MetricVector",
}  # the trials' `Answer` is a byoo type, not the per-item `Answer` of `logical.oracles`


def current(name: str) -> str:
    """A block name, or a ``block.port`` end, as a frozen trial wrote it, in the code's words."""
    block, dot, port = name.partition(".")
    return RETIRED.get(block, block) + dot + RETIRED_PORTS.get(port, port)


CASES = {
    "letters": lambda: letters.Office().binding(),
    "eligibility": lambda: eligibility.Board().binding(),
    "minimal": lambda: minimal.Desk().binding(),
    "minimal, χ off": lambda: minimal.Desk().binding(),
    "positions-only": lambda: minimal.Desk(minimal.Review(coupled=False)).binding(),
    "positions-only, χ off": lambda: minimal.Desk(minimal.Review(coupled=False)).binding(),
    "traceability": lambda: traceability.Office().binding(),
}  # fmt: skip


def text(trial: str) -> str:
    return (TRIALS / f"trial-{trial}.md").read_text(encoding="utf-8")


def expand(cell: str) -> list[str]:
    """``"W-5..W-10"``, ``"W-49–W-52"`` or ``"W-47, W-48"`` as the ids it names."""
    pairs = re.findall(r"W-(\d+)(?:\s*(?:\.\.|–|—)\s*W-(\d+))?", cell)
    ids = [f"W-{i}" for a, b in pairs for i in range(int(a), int(b or a) + 1)]
    return [i for i in ids if i not in RETIRED_WIRES]


def tables(trial: str) -> list[list[tuple[list[str], list[str]]]]:
    """Each wire table of a trial: its rows, each as (the ids, the cells)."""
    out, cur = [], []
    for line in [*text(trial).splitlines(), ""]:
        if line.startswith("| W-"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if ids := expand(cells[0]):  # a row of a retired wire is skipped, the table goes on
                cur.append((ids, cells))
        elif cur:
            out, cur = [*out, cur], []
    return out


def inside(binding) -> set[str]:
    return {NAME[id(w)] for w in binding.reduce().wires} - LATER


def unfolded(binding) -> set[str]:
    """The resolution before folding: the wires less those of a null coupling or to a dropped block."""
    off, gone = binding.filling.off, binding.nulls
    return {
        k
        for k, w in byoo.WIRES.items()
        if k not in LATER and not w.leaves_with & off and not {w.source.name, w.target.name} & gone
    }


def mark(cell: str) -> str | None:
    """A coupling mark in the code's terms: C-K4's rule, binding (β to σ) or condition read."""
    s = cell.lower()
    if "cross" in s:
        return "cross"
    if not (m := re.search(r"c-k(\d)", s)):
        return None
    if m.group(1) != "4":
        return f"C-K{m.group(1)}"
    return next(f"C-K4:{k}" for k, w in (("rule", "rule"), ("binding", "β"), ("binding", "bind"),
                                          ("condition", "cond")) if w in s)  # fmt: skip


def misread(rows) -> list[str]:
    """Each row's type, coupling mark and, for a one-wire row, source and target, against the code."""
    issues = []
    for ids, cells in rows:
        for i in ids:
            w = ALL[i]
            kind = cells[2]
            for was, now in RETIRED_TYPES.items():  # a cell may list several types
                kind = kind.replace(was, now)
            if not (cells[2].startswith("as in") or w.source_type.__name__ in kind):
                issues.append(f"{i}: type {cells[2]!r}")
            got = mark(cells[3])
            if (got not in ("cross", None)) if i in CROSS else got != w.coupling:
                issues.append(f"{i}: mark {cells[3]!r}")
        if len(ids) == 1 and "→" in cells[1]:
            w, ends = ALL[ids[0]], cells[1].replace("(next step)", "").split("→")
            if [current(e.strip()) for e in ends] != [f"{w.source.name}.{w.source_port}",
                                             f"{w.target.name}.{w.target_port}"]:  # fmt: skip
                issues.append(f"{ids[0]}: ends {cells[1]!r}")
    return issues


def column(rows, col: int) -> set[str]:
    """The ids a presence column marks present: ✓ (χ marked only the retired wire). B's f and D's c are the
    folded convention (present unfolded, or only as the constant on the target port): absent."""
    return {i for ids, cells in rows for i in ids if cells[col].startswith(("✓", "χ"))}


# Per trial: each wire table's columns of presence, the case each reads, and the resolution it is compared
# with (reduced, or unfolded). Trial A's tables have no presence column: see the tests below.
COLUMNS = {
    "B": [(0, 4, "minimal", unfolded), (0, 4, "minimal, χ off", unfolded),
          (0, 5, "minimal", inside), (0, 5, "minimal, χ off", inside),
          (0, 6, "positions-only", inside), (0, 6, "positions-only, χ off", inside),
          (0, 7, "traceability", inside)],
    "C": [(0, 4, "letters", inside), (0, 5, "eligibility", inside)],
    "D": [(0, 4, "minimal", unfolded), (0, 5, "minimal", inside), (0, 6, "traceability", inside)],
}  # fmt: skip


@pytest.mark.parametrize("trial", "ABCD")
def test_each_trial_s_wire_rows_agree_with_the_code_s_sources_targets_types_and_couplings(trial):
    found = tables(trial)
    assert found and all(i in ALL for t in found for ids, _ in t for i in ids)
    assert [misread(t) for t in found] == [[] for _ in found]


@pytest.mark.parametrize(("trial", "spec"), [(t, s) for t, ss in COLUMNS.items() for s in ss])
def test_each_trial_s_wire_set_is_the_code_s_for_each_game_it_derived(trial, spec):
    table, col, case, wires_of = spec
    rows, binding = tables(trial)[table], CASES[case]()
    assert column(rows, col) - CROSS == wires_of(binding), case
    assert column(rows, col) & CROSS == CROSS


def test_trial_a_s_letters_table_lists_the_code_s_wires():
    (rows, _) = tables("A")
    assert {i for ids, _ in rows for i in ids} - CROSS == inside(CASES["letters"]())


def test_trial_a_s_eligibility_wires_are_the_code_s_with_w17_on_its_primary_reading():
    """Round 1's one caveat (C-K1 under "the empty role policy" of trial A, settled at 14:11): A also gave an
    alternative without W-17. The primary reading is the code's; the alternative differs by W-17 only."""
    listed = re.search(r"^Present: (.*?) \(W-17 per E1\)", text("A"), flags=re.MULTILINE)
    primary, code = set(expand(listed.group(1))), inside(CASES["eligibility"]())
    assert primary == code and code - (primary - {"W-17"}) == {"W-17"}


def test_trial_d_s_c_marks_are_the_wires_out_of_folded_blocks_and_its_totals_count_cross_wires():
    rows, binding = tables("D")[0], CASES["minimal"]()
    c = {i for ids, cells in rows for i in ids if cells[5] == "c"}
    alive = {b.name for b in binding.reduce().blocks}
    out = {k for k, w in byoo.WIRES.items() if w.source.name in binding.folded}
    assert c == {k for k in out if byoo.WIRES[k].target.name in alive}
    totals = [
        tuple(map(int, t))
        for t in re.findall(r"(\d+) in-step, plus W-47 to W-52: (\d+)", text("D"))
    ]
    gone = len(RETIRED_WIRES)  # the trial's counts for χ = ⊤ include the retired W-42
    assert totals == [(len(unfolded(binding)) + gone, len(unfolded(binding)) + gone + 6),
                      (n := len(inside(CASES["traceability"]())), n + 6)]  # fmt: skip
    assert f"With χ = ⊤: {n + gone + 6}." in text("D")


BLOCK_TABLES = {"A": ("letters", "eligibility"), "B": ("minimal", "traceability"),
                "C": ("letters", "eligibility"), "D": ("minimal", "traceability")}  # fmt: skip


def status(cell: str) -> str:
    """A block's status in the code's terms. B's "ext" and "inst" are bound, present blocks."""
    first = re.split(r"[ ,/(]", cell.replace("*", "").strip().lower())[0]
    return {"drop": "dropped", "dropped": "dropped", "null": "folded", "null-filled": "folded",
            "base": "base"}.get(first, "present")  # fmt: skip


@pytest.mark.parametrize("trial", BLOCK_TABLES)
def test_each_trial_s_block_tables_give_the_code_s_roles_tiers_order_and_statuses(trial):
    found, cur = [], []
    for line in [*text(trial).splitlines(), ""]:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        cells = cells[1:] if cells[0].isdigit() else cells
        if line.startswith("|") and cells[0] in RETIRED_BLOCKS:
            continue  # a row of the retired block is skipped, the table goes on
        if line.startswith("|") and current(cells[0]) in BLOCKS and len(cells) > 3:
            cur.append([current(cells[0]), *cells[1:]])
        elif cur:
            found, cur = [*found, cur], []
    assert len(found) == len(BLOCK_TABLES[trial])
    for rows, case in zip(found, BLOCK_TABLES[trial], strict=True):
        b = CASES[case]()
        code = {n: "dropped" if n in b.nulls else "folded" if n in b.folded else
                "base" if BLOCKS[n].tier is Tier.ABSTRACT else "present" for n in BLOCKS}  # fmt: skip
        assert [r[0] for r in rows] == list(BLOCKS), case
        assert [(r[1], r[2]) for r in rows] == [
            (x.role.value, x.tier.value) for x in BLOCKS.values()
        ]
        assert {r[0]: status(r[3]) for r in rows} == code, case


def test_a_planted_wrong_row_is_caught():
    rows = [(["W-19"], ["W-19", "observe.observation → state check.observation", "Positions", "C-K3"]),
            (["W-25"], ["W-25", "observe.positions → loss inputs.after", "Positions", "C-K4 rule"])]  # fmt: skip
    assert misread(rows) == ["W-19: type 'Positions'", "W-19: mark 'C-K3'",
                             "W-25: mark 'C-K4 rule'", "W-25: ends 'observe.positions → loss inputs.after'"]  # fmt: skip
    assert column([(["W-16"], ["W-16", "", "", "", "c"])], 4) == set()  # D's c is absent


def test_each_retired_name_is_still_read_in_the_frozen_trials_and_is_no_block_of_the_code():
    for old, new in RETIRED.items():
        assert any(re.search(rf"\| {old} \|", text(t)) for t in "ABCD"), f"{old}: a stale entry"
        assert old not in BLOCKS and new in BLOCKS, old
    ports = {
        p.name for b in byoo.BLOCKS for p in (*b.inputs, *b.outputs)
    }  # and each retired port and type
    types = {t.__name__ for t in byoo.TYPES}
    for old, new in RETIRED_PORTS.items():
        assert any(re.search(rf"\.{old}\b", text(t)) for t in "ABCD"), f"{old}: a stale entry"
        assert old not in ports and new in ports, old
    for old, new in RETIRED_TYPES.items():
        assert any(re.search(rf"\| {old} \|", text(t)) for t in "ABCD"), f"{old}: a stale entry"
        assert old not in types and new in types, old
