"""The head holds to the parent over the shape matrix of the tiers part (WP6b-A14f-2).

`tiers_matrix_cases.py` runs every public call of `byoo.tiers` with every shape of value an honest caller could hand it
(every kind of iterable, duck objects whose methods are instance attributes, `Mock`, `MagicMock` and autospec
collaborators, partial ducks, falsy and str-kind values, `None`) and the hostile ones; `tiers_matrix_parent.json` holds
what the revision before this unit answered to each (`python tiers_matrix_cases.py` run on a copy of that revision).
The rule, case by case:

- where the parent answered, the head gives the same answer: the same value of the same kind, and the same state;
- where the parent raised, the head raises a subclass of the class the parent raised, so that every `except` that
  caught it still does, and what it raises for a value of the wrong kind (an `AttributeError` or a `TypeError` of the
  parent) is also a `ValueError`, as every other reason of the package is, with one bounded printable line of text that
  names the kind of the value and never its own text;
- a record the ledger could not take (one with no time, or a time that cannot be ordered with the held ones) leaves
  the ledger as it was: the parent had added it before it failed.
"""

from __future__ import annotations

import builtins
import json
import unicodedata
from pathlib import Path

import pytest
from tiers_matrix_cases import CASES, LAST

from byoo.shown import TEXT_BOUND

PARENT = json.loads((Path(__file__).parent / "tiers_matrix_parent.json").read_text())
BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
KEPT = ["int", 1]
# the ledger held one record; the parent had added the one it could not read, the head holds what it held
STATE_KEPT = {
    "ledger.append:autospec",
    "ledger.append:duck-id-only",
    "ledger.append:duck-none-at",
    "ledger.append:magicmock",
    "ledger.append:mock",
}


def one_line(text: str) -> bool:
    return len(text) <= TEXT_BOUND and not any(
        unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") or c in BIDI for c in text
    )


def test_the_matrix_is_the_one_the_parent_was_recorded_on():
    assert set(CASES) == set(PARENT)
    assert len(CASES) > 1500


@pytest.mark.parametrize("name", sorted(PARENT))
def test_the_head_answers_as_the_parent_did(name):
    was = PARENT[name]
    got = CASES[name]()
    if was[0] == "ok":
        assert got == was
        return
    assert got[0] == "raised", f"the parent raised {was[1]} and the head answered {got}"
    exc = LAST[0]
    before = getattr(builtins, was[1])
    assert isinstance(exc, before), f"{type(exc).__name__} is not a {was[1]}"
    assert got[2] == (KEPT if name in STATE_KEPT else was[2])
    message = exc.args[0] if isinstance(exc, KeyError) and exc.args else str(exc)
    assert isinstance(message, str)
    assert one_line(message), f"a message of {len(message)} characters, or not one printable line"
    if before in (AttributeError, TypeError):
        assert isinstance(exc, ValueError)
