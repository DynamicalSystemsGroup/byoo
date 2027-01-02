"""The seam's numbers (WP42-W1, D-1): the finiteness check (base defect 34), a declared name and a comparable version."""

import math

import pytest
from logical.clock import duration_iso

from byoo.values import comparable, finite, is_name

HUGE = 10**400


def test_the_overflow_site_spec_keeps_raises_where_its_docstring_promises_a_value_error():
    with pytest.raises(OverflowError):
        math.isfinite(HUGE)
    with pytest.raises(OverflowError):  # spec/logical/clock.py, not edited (default 10)
        duration_iso(HUGE)


@pytest.mark.parametrize("value", [HUGE, -HUGE, 2**1024, math.inf, -math.inf, math.nan])
def test_a_number_past_float_range_or_not_finite_is_answered_false_never_raised(value):
    assert finite(value) is False


@pytest.mark.parametrize("value", [0, -3, 2**1023, 1.5, -0.0, 1e308])
def test_a_finite_int_or_float_is_finite(value):
    assert finite(value) is True


@pytest.mark.parametrize("value", [True, "1", None, 1j, [1], type("F", (float,), {})(1.0)])
def test_a_value_not_exactly_an_int_or_float_is_not_a_finite_number(value):
    assert finite(value) is False


def test_a_declared_name_is_exact_nonempty_text():
    assert is_name("harvest")
    for value in ("", 1, None, b"x", ("x",), type("S", (str,), {})("x")):
        assert not is_name(value)


def test_a_comparable_version_is_an_int_or_a_nonempty_tuple_of_ints():  # default 15
    for value in (1, 0, (1,), (1, 2, 0), 2**63 - 1, (-(2**63),)):
        assert comparable(value)
    for value in ("1", "1.0", 1.0, True, (), (1, "2"), (1, True), [1, 2], None):
        assert not comparable(value)


def test_a_version_part_outside_64_bit_signed_is_not_comparable():  # the ACE's bound
    for value in (2**63, -(2**63) - 1, (1, 2**63), HUGE):
        assert not comparable(value)
