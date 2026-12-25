"""Sizes the tests use, each written from the limit it tests, or named for the role of a size that tests no limit.

A bare number in a test says nothing about what it exceeds, and does not follow the limit when the limit moves. A test
that means a limit imports the product constant itself (`byoo.shown.TEXT_BOUND`, `byoo.shown.SORT_CAP`,
`byoo.bounded.NODES`, `byoo.step.canonical.INT_BITS`). This module holds only the sizes that two or more tests share
and that are no limit of their own: a text far past every bound, written as a multiple of the bound it is past, and the
helper that gives a size at, over or under a limit.
"""

from __future__ import annotations

from byoo import shown

FAR_OVER_TEXT = 250 * shown.TEXT_BOUND
"""A text, or a count, far past every shown bound (a million): the test builds it to see the bound hold, whatever the
bound is. 10**6."""

HUGE_TEXT = 10 * FAR_OVER_TEXT
"""A text of ten million: a size a test cannot hold many of, past every bound by far. 10**7."""

LONG_TEXT = 25 * shown.TEXT_BOUND
"""A long text (a hundred thousand), past every shown bound, small enough that a test can build many. 10**5."""

PAST_INT_DIGITS = 10 ** (shown.INT_DIGITS + 700)
"""A whole number of 5001 digits: past the digits `byoo.shown.INT_DIGITS` allows, and past the interpreter's own
limit (4300) for writing an int as text. 10**5000."""

PAST_INT_DIGITS_COUNT = shown.INT_DIGITS + 701
"""The number of digits of `PAST_INT_DIGITS`, as `byoo.shown` names it in a text (``an int of <N> digits``)."""

SHARED_PARTS_SEEDS = 50
"""The random seeds a test of shared parts draws its small values from, one case each: the first 50 of the sequence
the test draws (seeds 0 to 49), so the cases kept are a subset of the 300 there were. The fixed edge shapes beside
them are kept whole. The number is the chief engineer's prune choice of Thu 24 Dec 2026, 12:56, in the decisions
record of the test-suite audit: random seeds down to 50 per function, the fixed edge shapes kept."""


def over(limit: int, by: int = 1) -> int:
    """`limit` and `by` more: one past the limit by default, the limit itself at `by=0`, one under at `by=-1`."""
    return limit + by
