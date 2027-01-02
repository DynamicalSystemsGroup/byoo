"""WP36-K2: the closure table read as data; every stand-in and every in-part row cites its phase 4 item.

Each row of ``closure/README.md``'s table whose status holds a stand-in cites, in the row, an item of
``notes/mission-3/design/candidate.md`` section 4: a base defect by number, an N item, or a named input
(the ACE, ``WP36-decisions.md``, Fri 01 Jan 2027, 19:07, 19:11 and 23:45); so does each row whose status
reads in part, and each Not run list in a row, for what it does not run (23:51; N6). No row cites a
number the section does not list. It starts no node and needs no pin.
"""

import re
from pathlib import Path

import pytest

CLOSURE = Path(__file__).resolve().parents[2]
README = CLOSURE / "README.md"
CANDIDATE = CLOSURE.parents[0] / "design" / "candidate.md"
STATUSES = ("working", "working in part", "stand-in in part", "stand-in", "missing")
NAMED = ("G-N2", "C-K4.3", "M7d", "F-4", "O-21", "C-B5.38", "C8h", "clock item")
STANDS_IN = re.compile(r"stand-in|stands in")
DEFECTS = re.compile(r"base defects? (\d+(?:(?:, with |, | and )\d+)*)")
N_ITEM = re.compile(r"(?<![\w-])N(\d+)\b")
O_ITEM = re.compile(r"(?<![\w-])O-\d+\b")
CLAUSE = re.compile(r"C-[PKB]\d+\.\d+")
NOT_RUN = re.compile(r"not run\b.*?(?=\. [A-Z]|$)", re.IGNORECASE | re.DOTALL)


def table(text: str) -> list[list[str]]:
    """The table's rows under ``## The table``, each its six cells, header and rule left out."""
    body = text.split("## The table", 1)[1].split("\n\n", 2)[1]
    rows = [[c.strip() for c in line.strip().strip("|").split("|")] for line in body.splitlines()]
    return rows[2:]


def section_4(text: str) -> dict[str, set[str]]:
    """Section 4's items: base defect numbers, N numbers and the named inputs it holds."""
    part = text.split("## 4.", 1)[1].split("\n## 5.", 1)[0]
    return {
        "defects": set(re.findall(r"^(\d+)\. \*\*", part, re.MULTILINE)),
        "n": set(re.findall(r"^- \*\*N(\d+)\.", part, re.MULTILINE)),
        "named": {name for name in NAMED if name in part} | set(O_ITEM.findall(part)),
    }


def token(name: str, text: str) -> bool:
    """Whether ``name`` stands in ``text`` as a whole token: WF-4 is not F-4, nor C-K4.30 C-K4.3."""
    return re.search(rf"(?<![\w-]){re.escape(name)}(?![\w]|[.-]\d)", text) is not None


def cited(cell: str, clauses: bool = True) -> dict[str, set[str]]:
    """What a cell cites: base defect numbers, N numbers and named inputs, clause ids only if ``clauses``."""
    defects = {n for group in DEFECTS.findall(cell) for n in re.findall(r"\d+", group)}
    named = {n for n in NAMED if token(n, cell) and (clauses or not CLAUSE.fullmatch(n))}
    named |= set(O_ITEM.findall(cell))
    return {"defects": defects, "n": set(N_ITEM.findall(cell)), "named": named}


def faults(rows: list[list[str]], items: dict[str, set[str]]) -> list[str]:
    """Each row citing a number section 4 lacks, or holding a stand-in and citing none of its items."""
    found = []
    for row in rows:
        part, status = row[0], row[4]
        cites = cited(status)
        for kind in ("defects", "n"):
            for n in sorted(cites[kind] - items[kind]):
                found.append(f"{part}: cites {kind} {n}, not in section 4")
        if STANDS_IN.search(status) and not any(cites[k] & items[k] for k in cites):
            found.append(f"{part}: a stand-in citing no section 4 item")
        elif "in part" in status and not any(cites[k] & items[k] for k in cites):
            found.append(f"{part}: in part, citing no section 4 item")
        for unrun in NOT_RUN.findall(status):
            if not any(cited(unrun, clauses=False)[k] & items[k] for k in cites):
                found.append(f"{part}: a Not run list citing no section 4 item")
    return found


@pytest.fixture(scope="module")
def items():
    return section_4(CANDIDATE.read_text())


@pytest.fixture(scope="module")
def rows():
    return table(README.read_text())


def test_section_4_lists_base_defects_1_to_36_and_the_n_items(items):
    assert items["defects"] == {str(n) for n in range(1, 37)}
    assert items["n"] == {"1", "2", "3", "4", "5", "6"}
    assert set(NAMED) <= items["named"]


def test_every_row_has_six_cells_and_a_known_status(rows):
    assert len(rows) == 41
    for row in rows:
        assert len(row) == 6, row[0]
        assert row[4].startswith(STATUSES), row[0]


def test_every_stand_in_and_in_part_row_cites_its_phase_4_item(rows, items):
    assert faults(rows, items) == []


def test_the_counts_line_is_the_rows_recounted(rows):
    longest = sorted(STATUSES, key=len, reverse=True)
    status = [next(s for s in longest if row[4].startswith(s)) for row in rows]
    want = "; ".join(f"{s} {status.count(s)}" for s in STATUSES)
    assert f"Counts now, of {len(rows)} rows: {want} (" in README.read_text()


@pytest.mark.parametrize(
    ("status", "fault"),
    [
        ("stand-in: no live account (N1)", None),
        ("stand-in in part (base defect 33, with 13)", None),
        ("working in part; the rest stands in on block time (the clock item)", None),
        ("stand-in: held beside the declaration", "a stand-in citing no section 4 item"),
        ("stand-in: no form in `spec/` (base defect 37)", "cites defects 37, not in section 4"),
        ("stand-in: by design (N9)", "cites n 9, not in section 4"),
        (
            "working: through the node (base defects 19 and 40)",
            "cites defects 40, not in section 4",
        ),
        ("working in part: not run, C-P1.5 (base defect 33)", None),
        ("working in part: not run, C-P1.5", "in part, citing no section 4 item"),
        ("working in part (N1). Not run: C-P1.5", "a Not run list citing no section 4 item"),
        ("working in part (N1). Not run: C-P1.5 (N6). Also a, b", None),
        ("stand-in: held as WF-4 reads", "a stand-in citing no section 4 item"),
        (
            "working in part (N1). Not run: C-K4.3's refusals",
            "a Not run list citing no section 4 item",
        ),
        ("working in part: as WP37-N9 reads, beside G-N7", "in part, citing no section 4 item"),
    ],
)
def test_a_row_citing_nothing_or_a_number_not_in_the_list_fails(items, status, fault):
    found = faults([["P", "", "", "", status, ""]], items)
    assert found == [] if fault is None else f"P: {fault}" in found
