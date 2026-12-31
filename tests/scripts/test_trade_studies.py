"""The trade studies and the design record's index keep one form, and this reads it.

The checks are in `trade_study_checks.py`. Here they run on the real index and on every study file that exists (a
check of a study that does not yet exist skips, naming the study), and each is shown on a small planted tree to
fail on the fault it is for.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from trade_study_checks import (
    CONTRACTS_REL,
    HEADINGS,
    INDEX_REL,
    RESEARCH_REL,
    STUDIES_REL,
    STUDY_IDS,
    contract_problems,
    form_problems,
    physical_problems,
    q4_problems,
    read,
    research_problems,
    sight_problems,
    skeleton_problems,
    study_file,
)

ROOT = Path(__file__).resolve().parents[2]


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
