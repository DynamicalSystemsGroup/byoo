"""The sizes (`tests/support/sizes.py`): each constant is the literal it replaced and is written from the limit it
exceeds, so that a test built on it follows the limit when the limit moves; `over` and `text_over` are the limit plus
a margin, and a text of that length."""

from __future__ import annotations

import pytest
from support import sizes

from byoo import shown


@pytest.mark.parametrize(
    ("name", "old_literal", "derived"),
    [
        pytest.param("FAR_OVER_TEXT", 10**6, 250 * shown.TEXT_BOUND, id="FAR_OVER_TEXT"),
        pytest.param("HUGE_TEXT", 10**7, 2500 * shown.TEXT_BOUND, id="HUGE_TEXT"),
        pytest.param("LONG_TEXT", 100_000, 25 * shown.TEXT_BOUND, id="LONG_TEXT"),
        pytest.param(
            "PAST_INT_DIGITS", 10**5000, 10 ** (shown.INT_DIGITS + 700), id="PAST_INT_DIGITS"
        ),
        pytest.param(
            "PAST_INT_DIGITS_COUNT", 5001, shown.INT_DIGITS + 701, id="PAST_INT_DIGITS_COUNT"
        ),
    ],
)
def test_each_constant_is_its_old_literal_and_is_derived_from_its_limit(name, old_literal, derived):
    value = getattr(sizes, name)
    assert value == old_literal
    assert value == derived


def test_the_text_constants_are_far_past_every_shown_bound():
    for value in (sizes.LONG_TEXT, sizes.FAR_OVER_TEXT, sizes.HUGE_TEXT):
        assert value > 20 * shown.TEXT_BOUND


def test_the_int_constant_has_more_digits_than_the_limit_allows():
    assert sizes.PAST_INT_DIGITS > 10**shown.INT_DIGITS


def test_the_count_of_digits_is_the_digits_of_the_int_constant():
    assert sizes.PAST_INT_DIGITS == 10 ** (sizes.PAST_INT_DIGITS_COUNT - 1)
    assert sizes.PAST_INT_DIGITS_COUNT > shown.INT_DIGITS


@pytest.mark.parametrize(
    ("limit", "by", "expected"),
    [(4000, 1, 4001), (4000, 0, 4000), (4000, -1, 3999), (100_000, 5, 100_005)],
)
def test_over_is_the_limit_plus_the_margin(limit, by, expected):
    assert sizes.over(limit, by) == expected


def test_over_defaults_to_one_past_the_limit():
    assert sizes.over(shown.TEXT_BOUND) == shown.TEXT_BOUND + 1


@pytest.mark.parametrize(
    ("limit", "factor", "char", "expected_length"),
    [(128, 2, "x", 256), (128, 1, "y", 128), (10, 3, "ab", 60)],
)
def test_text_over_is_the_char_repeated_limit_times_factor(limit, factor, char, expected_length):
    text = sizes.text_over(limit, factor, char)
    assert text == char * (limit * factor)
    assert len(text) == expected_length


def test_text_over_defaults_to_twice_the_limit_of_x():
    assert sizes.text_over(shown.TEXT_BOUND) == "x" * (2 * shown.TEXT_BOUND)
