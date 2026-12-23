"""Stub of the bounded-text helper (the red commit of WP6b-A6c-2a): every public name exists and answers wrongly."""

from __future__ import annotations

from collections.abc import Iterable

TEXT_BOUND = 0
TEXT_SHOWN = 0
NAME_SHOWN = 0
ENTRIES = 0
NODES = 0
DEPTH = 0
INT_BITS = 0
INT_DIGITS = 0
REFUSAL_BYTES = 0


def type_name(value: object) -> str:
    return ""


def int_text(value: int) -> str:
    return ""


def plain_text(value: object) -> str:
    return ""


def bounded_text(value: object) -> str:
    return ""


def shown_name(value: object) -> str:
    return ""


def quoted(value: object) -> str:
    return ""


def shown_repr(value: object) -> str:
    return ""


def shown_names(names: Iterable[object], sep: str = " or ", limit: int = ENTRIES) -> str:
    return ""


def joined(names: Iterable[object], sep: str = ", ", limit: int = ENTRIES) -> str:
    return ""


def shown_list(values: Iterable[object], brackets: str = "[]", limit: int = ENTRIES) -> str:
    return ""


def sorted_names(values: Iterable[object]) -> list[object]:
    return []
