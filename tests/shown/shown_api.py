"""The base's bounded-text helper (`byoo.shown`) and the bound of a detail (`byoo.bounded`), reached lazily (WP6b-1 A6c).

A test imports the helper through this module, so that a helper that is missing (or wrong) fails the test that
asks for it and not the collection of every test of the directory. The numbers are written out here, from the
ACE's rulings of 22 Dec (13:27, 13:38, 13:43): `test_shown_helper.py` asserts the helper holds exactly these.
"""

from __future__ import annotations

import importlib
from typing import Any

TEXT_BOUND = 4000  # a text over this is cut
TEXT_SHOWN = (
    3900  # and shown as this many characters, then ``... (first 3900 shown, N characters)``
)
NAME_SHOWN = 1000  # a name is whole up to this, else its first 1000 and ``... (N characters)``
ENTRIES = 1000  # a container keeps this many entries, then ``and N more``
NODES = 10_000
DEPTH = 100
INT_BITS = 13_288
INT_DIGITS = 4300
REFUSAL_BYTES = 52_000  # a refusal, as JSON in UTF-8, is at most this


def helper() -> Any:
    return importlib.import_module("byoo.shown")


class _Lazy:
    def __getattr__(self, name: str) -> Any:
        return getattr(helper(), name)


shown = _Lazy()


def bounded_module() -> Any:
    return importlib.import_module("byoo.bounded")


def bound(*args: Any, **kwargs: Any) -> Any:
    return bounded_module().bound(*args, **kwargs)


def bounded_text(*args: Any, **kwargs: Any) -> Any:
    return helper().bounded_text(*args, **kwargs)


def plain_text(*args: Any, **kwargs: Any) -> Any:
    return helper().plain_text(*args, **kwargs)


def quoted(*args: Any, **kwargs: Any) -> Any:
    return helper().quoted(*args, **kwargs)


def shown_name(*args: Any, **kwargs: Any) -> Any:
    return helper().shown_name(*args, **kwargs)


def shown_names(*args: Any, **kwargs: Any) -> Any:
    return helper().shown_names(*args, **kwargs)


def shown_repr(*args: Any, **kwargs: Any) -> Any:
    return helper().shown_repr(*args, **kwargs)


class Raised:
    """What `attempt` returns in place of a result when the call raised: a test compares it, so a call that raises
    fails the assertion on its result and not with the error."""

    def __init__(self, error: BaseException) -> None:
        self.error = f"{type(error).__name__}: {error}"

    def __repr__(self) -> str:
        return f"Raised({self.error})"

    def __eq__(self, other: object) -> bool:
        return False


def attempt(fn: Any, *args: Any, **kwargs: Any) -> Any:
    try:
        return fn(*args, **kwargs)
    except Exception as error:  # noqa: BLE001 (the test compares the result)
        return Raised(error)
