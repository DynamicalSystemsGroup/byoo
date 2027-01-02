"""The numbers of a trade study: its weights, its scores and totals, and its lead (a tie for it stated and verified).

The checks are in `trade_study_checks.py`. Here they run on every study file that exists (a study that does not yet
exist skips, naming it), and each is shown on a small planted study to fail on the fault it is for.
"""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import pytest
from trade_study_checks import (
    INDEX_REL,
    STUDY_IDS,
    breakpoints,
    draws,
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

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| X1 (50) | below 37.50, B leads; below 16.67, C leads |
| X2 (30) | above 41.67, B leads |
| X3 (20) | above 42.86, C leads |

- **Random weights** (20,000 draws, each weight exponential and normalised, seed 4): A 36.9%, B 27.7%, C 35.4%.
- **Cell shifts** (20,000 draws, each score shifted by -1, 0 or +1, clipped to 1 to 5, seed 4; a tie shares the draw): A 58.8%, B 33.5%, C 7.8%.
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
    for old, new in (
        ("A 36.9%, B 27.7%, C 35.4%", "A 25.0%, B 41.5%, C 33.5%"),
        ("A 58.8%, B 33.5%, C 7.8%", "A 38.1%, B 57.4%, C 4.5%"),
    ):
        text = swapped(text, old, new)
    head, rest = text.split("| Criterion (base)")
    return head + statement + "\n" + rest[rest.index("\n\n- **Random") :]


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


END_TIE = """## Criteria and weights

| Id | Criterion | Trace | Weight |
|---|---|---|---|
| X1 | first | a | 50 |
| X2 | second | b | 50 |

## Scores

| | A own | B tool |
|---|---|---|
| X1 | 5: r | 5: r |
| X2 | 3: r | 1: r |
| **Total** | **4.00** | **3.00** |

## Robustness

Method: Python `random`, seed 4.

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| X1 (50) | none in 0 to 100 (at 100, A and B tie at 5) |
| X2 (50) | none in 0 to 100 (at 0, A and B tie at 5) |

- **Random weights** (20,000 draws, seed 4): A 100.0%, B 0.0%.
- **Cell shifts** (20,000 draws, seed 4; a tie shares the draw): A 90.6%, B 9.4%.
"""


def test_gold_shares_by_the_fixed_procedure():
    """The counts of the generator named in the brief, taken once from a separate script."""
    st, _ = parse_study(GOLD)
    assert st is not None
    assert draws(st, 4, "weights") == [Fraction(7389), Fraction(5538), Fraction(7073)]
    assert [round(float(c / 200), 1) for c in draws(st, 4, "cells")] == [58.8, 33.5, 7.8]


def test_an_end_tie_stated_is_accepted():
    assert number_problems(END_TIE) == []


def test_planted_flip_point_off():
    assert has(
        number_problems(swapped(GOLD, "above 42.86", "above 48.86")), "criterion X3", "48.86"
    )


def test_planted_flip_off_by_two_in_the_last_digit():
    assert has(
        number_problems(swapped(GOLD, "below 37.50", "below 37.48")), "criterion X1", "37.48"
    )


def test_planted_flip_missing():
    text = swapped(GOLD, "| X3 (20) | above 42.86, C leads |", "| X3 (20) | none in 0 to 100 |")
    assert has(number_problems(text), "criterion X3", "flips the leader above 42.86", "states none")


def test_planted_flip_that_does_not_exist():
    text = swapped(
        GOLD,
        "| X2 (30) | above 41.67, B leads |",
        "| X2 (30) | above 41.67, B leads; below 10.00, C leads |",
    )
    assert has(number_problems(text), "criterion X2", "below 10.00", "none exists")


def test_planted_flip_names_the_wrong_leader():
    assert has(
        number_problems(swapped(GOLD, "above 42.86, C leads", "above 42.86, B leads")),
        "criterion X3",
        "names B",
        "computed C",
    )


def test_a_flip_in_a_sentence_is_read():
    text = swapped(GOLD, "| X3 (20) | above 42.86, C leads |", "| X3 (20) | none |")
    text += "\nCriterion X3 (third), above 42.86, where C leads.\n"
    assert number_problems(text) == []


def test_decimal_flip_points_use_three_decimals():
    text = GOLD
    for old, new in (("| 50 |", "| 0.50 |"), ("| 30 |", "| 0.30 |"), ("| 20 |", "| 0.20 |")):
        text = swapped(text, old, new)
    for old, new in (
        ("16.67", "0.167"),
        ("37.50", "0.375"),
        ("41.67", "0.417"),
        ("42.86", "0.429"),
    ):
        text = swapped(text, old, new)
    assert number_problems(text) == []
    assert number_problems(swapped(text, "0.429", "0.43")) == []
    assert has(number_problems(swapped(text, "0.429", "0.44")), "criterion X3", "0.44")


def test_planted_share_off():
    assert has(
        number_problems(swapped(GOLD, "A 36.9%", "A 39.9%")),
        "Random weights",
        "A states 39.9%",
    )


def test_planted_cell_share_off():
    assert has(
        number_problems(swapped(GOLD, "A 58.8%", "A 55.0%")), "Cell shifts", "A states 55.0%"
    )


def test_planted_other_seed_changes_the_figures():
    assert has(
        number_problems(swapped(GOLD, "seed 4): A 36.9%", "seed 5): A 36.9%")),
        "Random weights",
        "states",
    )


def test_planted_unstated_option_with_a_share():
    assert has(number_problems(swapped(GOLD, ", C 7.8%", "")), "Cell shifts", "C is not stated")


def test_planted_share_line_missing():
    text = swapped(GOLD, "- **Cell shifts**", "- **Something else**")
    assert has(number_problems(text), "Cell shifts", "no line stating its shares")


def test_a_line_with_no_draw_count_takes_20000():
    text = swapped(GOLD, "(20,000 draws, each weight", "(each weight")
    assert number_problems(text) == []


def test_planted_other_draw_count_is_checked():
    text = swapped(GOLD, "(20,000 draws, each weight", "(10,000 draws, each weight")
    assert has(number_problems(text), "Random weights")


def test_a_flip_one_unit_off_is_rounding():
    assert number_problems(swapped(GOLD, "above 42.86", "above 42.85")) == []
    assert number_problems(swapped(GOLD, "below 37.50", "below 37.49")) == []


def test_planted_flip_two_units_off():
    assert has(
        number_problems(swapped(GOLD, "above 42.86", "above 42.88")), "criterion X3", "42.88"
    )


def test_gold_crossings_by_hand():
    """X1 down: B passes A at 37.5 and C passes B at 16.67; X2 up: B at 41.67; X3 up: C at 42.86."""
    st, _ = parse_study(GOLD)
    assert st is not None
    assert breakpoints(st, 0) == [
        ("below", Fraction(50, 3), ["C"]),
        ("below", Fraction(75, 2), ["B"]),
    ]
    assert breakpoints(st, 1) == [("above", Fraction(125, 3), ["B"])]
    assert breakpoints(st, 2) == [("above", Fraction(300, 7), ["C"])]


def test_planted_missing_crossing():
    text = swapped(GOLD, "; below 16.67, C leads", "")
    assert has(number_problems(text), "criterion X1", "flips the leader below 16.67", "states none")


def test_planted_flip_off_by_more_than_half_a_unit():
    assert has(
        number_problems(swapped(GOLD, "above 42.86", "above 42.80")), "criterion X3", "42.80"
    )


def test_a_flip_to_fewer_decimals_within_a_unit_is_accepted():
    assert number_problems(swapped(GOLD, "above 42.86", "above 42.9")) == []


def test_a_share_to_a_whole_number_within_the_margin_is_accepted():
    assert number_problems(swapped(GOLD, "A 36.9%", "A 37%")) == []


def test_zero_percent_is_accepted():
    assert number_problems(swapped(END_TIE, "B 0.0%", "B 0%")) == []


def test_an_end_tie_that_changes_nothing_need_not_be_stated():
    text = swapped(END_TIE, "none in 0 to 100 (at 100, A and B tie at 5)", "none in 0 to 100")
    assert number_problems(text) == []


def test_planted_false_end_tie_stated():
    text = swapped(
        END_TIE,
        "none in 0 to 100 (at 0, A and B tie at 5)",
        "none in 0 to 100 (at 100, A and B tie at 3)",
    )
    assert has(number_problems(text), "criterion X2", "at 100", "A and B do not tie")


def test_planted_not_ranked_names_no_shared_decision():
    problems = number_problems(GOLD + "\n**Rec. A and B are not ranked.** Nothing more.\n")
    assert has(problems, "not ranked: the line names no shared decision")


def test_not_ranked_with_the_shared_core_named_is_accepted():
    assert number_problems(GOLD + "\nA and B are not ranked. They share this core.\n") == []


def test_not_ranked_with_no_dependency_in_the_recommendation_is_accepted():
    text = GOLD + "\nThe study does not rank them.\n"
    text += "\n## Recommendation\n\nEither costs no dependency.\n"
    assert number_problems(text) == []


def test_a_tie_at_an_end_of_a_sweep_in_prose_is_not_a_claim_about_the_base_lead():
    assert number_problems(swapped(GOLD, "Method:", "At 100, A and B tie. Method:")) == []


def test_a_tie_of_names_that_are_not_options_is_not_a_claim():
    assert number_problems(swapped(GOLD, "Method:", "Fast and slow tie. Method:")) == []


def test_a_tie_with_an_oxford_comma_is_read():
    assert has(
        number_problems(swapped(GOLD, "Method:", "A, B, and C tie; not ranked. Method:")),
        "states a tie of A, B, C",
    )


def test_planted_total_off_by_one_hundredth():
    assert has(number_problems(swapped(GOLD, "**3.70**", "**3.71**")), "totals", "A states 3.71")


def test_planted_near_tie_is_not_a_tie():
    text = tie_study("A and B tie.")
    for old, new in (
        ("| 50 |", "| 51 |"),
        ("| 30 |", "| 29 |"),
        ("**3.70** | **3.70**", "**3.73** | **3.71**"),
        ("**2.90**", "**2.89**"),
    ):
        text = swapped(text, old, new)
    assert has(number_problems(text), "states a tie of A, B", "computed leaders A")


def test_planted_weight_cell_that_is_not_a_number_is_a_problem_not_a_crash():
    assert has(number_problems(swapped(GOLD, "| 20 |", "| 20% |")), "numbers:", "20%")


def test_planted_score_cell_that_is_not_a_digit_is_a_problem_not_a_crash():
    assert has(
        number_problems(swapped(GOLD, "| 3: r | 3: r | 5: r |", "| n/a | 3: r | 5: r |")),
        "numbers:",
        "n/a",
    )


def test_a_total_to_one_decimal_is_held_to_one_decimal():
    assert number_problems(swapped(GOLD, "**3.70**", "**3.7**")) == []
    assert has(number_problems(swapped(GOLD, "**3.70**", "**3.8**")), "totals", "A states 3.8")


def test_shares_with_a_draw_count_in_brackets_are_all_read():
    text = swapped(
        GOLD,
        "A 36.9%, B 27.7%, C 35.4%",
        "A 36.9% (7,389 draws), B 27.7% (5,538 draws), C 35.4% (7,073 draws)",
    )
    assert number_problems(text) == []
    bad = swapped(text, "B 27.7%", "B 28.7%")
    assert has(number_problems(bad), "Random weights", "B states 28.7%")


def test_a_flip_sentence_with_a_decimal_in_its_brackets_is_read_and_checked():
    text = swapped(GOLD, "Method:", "Criterion X3 (third, base 0.20): above 42.86. Method:")
    assert number_problems(text) == []
    assert has(
        number_problems(swapped(text, "above 42.86.", "above 42.5.")), "criterion X3", "42.5"
    )


def test_a_study_with_no_seed_uses_seed_4():
    text = GOLD.replace(", seed 4", "").replace("seed 4", "")
    assert "seed" not in text
    assert number_problems(text) == []


def test_planted_share_off_by_fifteen_hundredths_fails():
    assert has(
        number_problems(swapped(GOLD, "A 36.9%", "A 37.05%")), "Random weights", "A states 37.05%"
    )
    assert number_problems(swapped(GOLD, "A 36.9%", "A 36.95%")) == []


def test_planted_total_cell_with_no_number_is_a_problem_not_a_crash():
    assert has(number_problems(swapped(GOLD, "**2.90**", "n/a")), "numbers:", "Total")


def weighted_373() -> str:
    """GOLD with the weights 51, 29 and 20, so A's true total is 3.73, B's 3.29 and C's 2.89."""
    text = GOLD
    for old, new in (
        ("| 50 |", "| 51 |"),
        ("| 30 |", "| 29 |"),
        ("**3.70** | **3.30** | **2.90**", "**3.73** | **3.29** | **2.89**"),
    ):
        text = swapped(text, old, new)
    return text


def test_a_total_is_held_to_its_stated_places_not_to_a_fixed_hundredth():
    text = weighted_373()
    assert [p for p in number_problems(text) if p.startswith("totals")] == []
    assert not [p for p in number_problems(swapped(text, "**3.73**", "**3.7**")) if "totals" in p]
    assert has(number_problems(swapped(text, "**3.73**", "**3.8**")), "totals", "A states 3.8")


def test_planted_ragged_tables_are_problems_not_crashes():
    short = swapped(GOLD, "| X3 | third | c | 20 |", "| X3 | third | c |")
    assert has(number_problems(short), "numbers:", "differ in width")
    long = swapped(GOLD, "| X1 | 5: r | 3: r | 2: r |", "| X1 | 5: r | 3: r | 2: r | 1: r |")
    assert has(number_problems(long), "numbers:", "differ in width")
    empty = swapped(GOLD, "| | A own | B tool | C other |", "| | A own | B tool | |")
    assert has(number_problems(empty), "numbers:", "differ in width")
    total = swapped(
        GOLD,
        "| **Total** | **3.70** | **3.30** | **2.90** |",
        "| **Total** | **3.70** | **3.30** |",
    )
    assert has(number_problems(total), "numbers:", "differ in width")


def test_planted_not_ranked_with_a_same_word_in_the_recommendation_is_red():
    text = (
        GOLD + "\nA and B are not ranked.\n\n## Recommendation\n\nPick A, it is the same price.\n"
    )
    assert has(number_problems(text), "not ranked: the line names no shared decision")
