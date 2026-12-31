"""The numbers of a trade study: its weights, its scores and totals, and its lead (a tie for it stated and verified).

The checks are in `trade_study_checks.py`. Here they run on every study file that exists (a study that does not yet
exist skips, naming it), and each is shown on a small planted study to fail on the fault it is for.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from trade_study_checks import (
    INDEX_REL,
    STUDY_IDS,
    number_problems,
    parse_study,
    read,
    study_file,
    totals,
)

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("sid", STUDY_IDS)
def test_study_numbers(sid):
    path = study_file(ROOT, sid, read(ROOT / INDEX_REL))
    if path is None:
        pytest.skip(f"{sid}: no study file yet")
    assert number_problems(path.read_text(encoding="utf-8")) == []


def swapped(text: str, old: str, new: str) -> str:
    """`text` with `old` replaced once, which must be there."""
    assert old in text, old
    return text.replace(old, new, 1)


def has(problems: list[str], *words: str) -> bool:
    """Whether one problem holds every word."""
    return any(all(w in p for w in words) for p in problems)


GOLD = """# Trade study S9: a small one

## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| X1 | first | a | 50 |
| X2 | second | b | 30 |
| X3 | third | c | 20 |

## Scores

| | A own | B tool | C other |
|---|---|---|---|
| X1 | 5: r | 3: r | 2: r |
| X2 | 2: r | 4: r | 3: r |
| X3 | 3: r | 3: r | 5: r |
| **Total** | **3.70** | **3.30** | **2.90** |

## Robustness

Method: Python `random`, seed 4; a tie shares the draw.
"""


def tie_study(statement: str = "A and B tie; not ranked.") -> str:
    """The small study with scores that tie A and B at the base weights, stating `statement` for the tie."""
    text = GOLD
    for old, new in (
        ("| X1 | 5: r | 3: r | 2: r |", "| X1 | 5: r | 4: r | 2: r |"),
        ("| X2 | 2: r | 4: r | 3: r |", "| X2 | 2: r | 3: r | 3: r |"),
        ("| X3 | 3: r | 3: r | 5: r |", "| X3 | 3: r | 4: r | 5: r |"),
        ("**3.30**", "**3.70**"),
    ):
        text = swapped(text, old, new)
    return text + statement + "\n"


def test_gold_totals_by_hand():
    """A is (50*5 + 30*2 + 20*3) / 100 = 3.70, B 3.30 and C 2.90, worked by hand."""
    st, problems = parse_study(GOLD)
    assert problems == [] and st is not None
    assert [round(t, 2) for t in totals(st["w"], st["S"])] == [3.70, 3.30, 2.90]


def test_planted_numbers_baseline_is_clean():
    assert number_problems(GOLD) == []


def test_planted_total_off():
    assert has(number_problems(swapped(GOLD, "**3.30**", "**3.40**")), "totals", "B states 3.40")


def test_planted_weights_do_not_sum():
    assert has(number_problems(swapped(GOLD, "| 20 |", "| 25 |")), "weights sum to")


def test_planted_scores_rows_not_the_criteria():
    problems = number_problems(
        swapped(GOLD, "| X3 | 3: r | 3: r | 5: r |", "| X4 | 3: r | 3: r | 5: r |")
    )
    assert has(problems, "Scores rows must be the criteria's ids")


def test_decimal_weights_read_as_points():
    text = GOLD
    for old, new in (("| 50 |", "| 0.50 |"), ("| 30 |", "| 0.30 |"), ("| 20 |", "| 0.20 |")):
        text = swapped(text, old, new)
    assert number_problems(text) == []


def test_a_stated_tie_is_accepted():
    assert number_problems(tie_study()) == []


def test_a_stated_tie_of_three_is_verified():
    problems = number_problems(tie_study("A, B and C tie; not ranked."))
    assert has(problems, "states a tie of A, B, C", "computed leaders A, B")


def test_planted_tie_not_stated():
    problems = number_problems(tie_study("Nothing is said of the lead."))
    assert has(problems, "tie for the lead", "A, B", "does not say so")


def test_planted_false_tie_stated():
    problems = number_problems(tie_study("A and C tie; not ranked."))
    assert has(problems, "states a tie of A, C", "computed leaders A, B")


def test_planted_tie_stated_where_there_is_none():
    problems = number_problems(swapped(GOLD, "Method:", "A and B tie; not ranked. Method:"))
    assert has(problems, "states a tie of A, B", "computed leaders A")


def test_a_tie_at_an_end_of_a_sweep_is_not_a_claim_about_the_lead():
    row = "| Criterion (base) | Flip point of the leader (A) |\n|---|---|\n| X1 (50) | at 0, A and B tie; none in 0 to 100 |\n\nMethod:"
    assert number_problems(swapped(GOLD, "Method:", row)) == []
