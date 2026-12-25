"""A last entry is read as the marker of what was left out only when it is a count the bound writes: no 0, no leading zero.

The clause pinned (`byoo.bounded`, the module's docstring): what is left out of a container is named by a last entry
``and <N> more``, N the number of entries left out, and a last entry of a list, tuple or dict that reads exactly so is
read again as that marker, so that bounding what is already bounded changes nothing; any other short text is left as
it is. N counts what was left out, so the bound never writes ``and 0 more`` (nothing was left out, and no marker is
written) nor a count with a leading zero: such a last entry is a text of the author's, kept as it is, and it adds
nothing to the count of what is left out.

A count is read as a marker only up to `MARKER_COUNT_DIGITS` digits (the ACE's ruling of 24 Dec 2026, in the
constant's docstring): a longer one is a text of the author's, the one entry past `ENTRIES` that is left out.

Each row is a value and the exact `repr` of its bound copy: a short one whose first entry the bound changes, or one
of `ENTRIES` entries and a last count, so that a marker read again and a text left out give different texts.
"""

from __future__ import annotations

import pytest
from support.pins import pin_table, told

from byoo.bounded import bound
from byoo.shown import ENTRIES

ONE_BYTE = b"x"
"""A first entry the bound changes (bytes are ``<N> bytes``), so that the container is rebuilt and not given back as it
was: an unchanged container is given back whole, whatever its last entry."""
SHOWN = "1 bytes"
"""`ONE_BYTE` as the bound shows it."""

CASES = {
    "a last list entry 'and 0 more': never written, kept as a text": (
        [ONE_BYTE, "and 0 more"],
        repr([SHOWN, "and 0 more"]),
    ),
    "a last list entry 'and 01 more': a leading zero, never written, kept as a text": (
        [ONE_BYTE, "and 01 more"],
        repr([SHOWN, "and 01 more"]),
    ),
    "a last tuple entry 'and 0 more': never written, kept as a text": (
        (ONE_BYTE, "and 0 more"),
        repr((SHOWN, "and 0 more")),
    ),
    "a last dict key 'and 01 more' with no value: a leading zero, never written, kept as a key": (
        {"a": ONE_BYTE, "and 01 more": None},
        repr({"a": SHOWN, "and 01 more": None}),
    ),
}

KEPT = list(range(ENTRIES))
"""As many entries as a container keeps, each one the bound leaves as it is."""
RULED_DIGITS = 18
"""`byoo.bounded.MARKER_COUNT_DIGITS` as the ACE ruled it on 24 Dec 2026, written from the ruling and not read from the
constant, so that a change to the constant is seen here."""
LONGEST = 10**RULED_DIGITS - 1
"""The greatest count of `RULED_DIGITS` digits."""
PAST = 10**RULED_DIGITS
"""The least count of one digit more."""

CASES |= {
    "a last entry whose count has MARKER_COUNT_DIGITS (18) digits: read again as the marker, its count kept": (
        [*KEPT, f"and {LONGEST} more"],
        repr([*KEPT, f"and {LONGEST} more"]),
    ),
    "a last entry whose count has MARKER_COUNT_DIGITS + 1 (19) digits: a text, the one entry left out": (
        [*KEPT, f"and {PAST} more"],
        repr([*KEPT, "and 1 more"]),
    ),
}


@pytest.mark.parametrize(("fn", "given", "expected"), pin_table(told(bound), CASES))
def test_a_last_entry_is_a_marker_only_as_the_bound_writes_one(fn, given, expected):
    assert fn(given) == expected
