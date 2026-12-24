"""A last entry is read as the marker of what was left out only when it is a count the bound writes: no 0, no leading zero.

The clause pinned (`byoo.bounded`, the module's docstring): what is left out of a container is named by a last entry
``and <N> more``, N the number of entries left out, and a last entry of a list, tuple or dict that reads exactly so is
read again as that marker, so that bounding what is already bounded changes nothing; any other short text is left as
it is. N counts what was left out, so the bound never writes ``and 0 more`` (nothing was left out, and no marker is
written) nor a count with a leading zero: such a last entry is a text of the author's, kept as it is, and it adds
nothing to the count of what is left out.

Each row is a value whose first entry the bound changes and the exact `repr` of its bound copy.

The length of a count read as a marker (at most 18 digits in the pattern, `{0,17}` after the first) is not pinned here:
neither the docstring nor a named product constant states it, and the docstring's ``and <N> more`` reads as a count of
any length.
"""

from __future__ import annotations

import pytest
from support.pins import pin_table, told

from byoo.bounded import bound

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


@pytest.mark.parametrize(("fn", "given", "expected"), pin_table(told(bound), CASES))
def test_a_last_entry_is_a_marker_only_as_the_bound_writes_one(fn, given, expected):
    assert fn(given) == expected
