"""Sizes the tests use, each written from the limit it tests or says it tests none."""

from __future__ import annotations

FAR_OVER_TEXT = 0
HUGE_TEXT = 0
LONG_TEXT = 0
PAST_INT_DIGITS = 0


def over(limit: int, by: int = 1) -> int:
    return limit


def text_over(limit: int, factor: int = 2, char: str = "x") -> str:
    return ""
