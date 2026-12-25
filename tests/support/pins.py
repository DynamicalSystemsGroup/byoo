"""Pin tables: each row one input and the exact text a function gives for it, or the exact refusal it raises.

A pin holds an alternative or an escape of a product pattern at its edge (an escaped quote, a trailing backslash, a
leading zero, a length at the bound and one past it), so that a change to the pattern that no other test sees changes a
pinned text. Each expected text is written from the pattern's contract by name (its docstring, the record that set it,
the standard it follows), never read from the code under test; a row's id names the edge and the clause it holds.

    @pytest.mark.parametrize(("fn", "given", "expected"), pin_table(told(f), {"id": (given, expected)}))
    def test_...(fn, given, expected):
        assert fn(given) == expected
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import pytest


def told(fn: Callable[[Any], Any]) -> Callable[[Any], str]:
    """`fn` as a function to a text: its result as `repr` writes it, or the exception it raises as
    ``<kind>: <message>`` (a refusal is pinned by its exact wording, as a result is)."""

    def text(given: Any) -> str:
        try:
            return repr(fn(given))
        except Exception as err:  # noqa: BLE001 (any refusal is the pinned outcome, by its kind and wording)
            return f"{type(err).__name__}: {err}"

    return text


def pin_table(fn: Callable[[Any], str], cases: Mapping[str, tuple[Any, str]]) -> list[Any]:
    """One `pytest.param(fn, given, expected, id=id)` per case: `cases` maps the id that names the edge to the input
    and the exact text `fn` gives for it."""
    return [pytest.param(fn, given, expected, id=name) for name, (given, expected) in cases.items()]
