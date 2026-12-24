"""A typed integer is read only from the one text the records port writes for it: plain hexadecimal, as written.

The clause pinned (`byoo.step.records_port`, unit A7 round 5, `docs/records-store.md`): an integer of more than
`_SMALL_BITS` bits is written as `{"int": "<hex>"}`, its hexadecimal as `format(value, "x")` writes it (lower case, no
leading zero, a `-` before a negative one), and a typed integer that is not plain hexadecimal is not a tagged value
(`docs/records-store.md` lists what is refused; `tests/step/test_records_port_content.py` holds the refusal of `0x10`, `1_0`, `zz`, the empty text and a number, as a
`StoreError` on read). A leading zero or an upper-case digit is a second text for an integer that already has one, so
it is refused the same way: one integer, one text.

Each row is the text of the `int` tag and the exact outcome of reading it (`_untag`, the port's reader of tagged JSON):
the integer, or the refusal by its kind and wording.
"""

from __future__ import annotations

import pytest
from support.pins import pin_table, told

from byoo.step.records_port import _SMALL_BITS, _untag

LEAST = 1 << _SMALL_BITS
"""The least integer written in hexadecimal (one bit more than `_SMALL_BITS`)."""
WRITTEN = format(LEAST, "x")
LETTERED = LEAST + 0xAB
"""An integer written in hexadecimal whose text holds letters (`...ab`)."""
NOT_TAGGED = "ValueError: an object that is not a tagged value: ['int']"


def read_int(text: str) -> int:
    return _untag({"int": text})


CASES = {
    "the written text of the least integer written in hex: read": (WRITTEN, repr(LEAST)),
    "the written text of its negative: read": ("-" + WRITTEN, repr(-LEAST)),
    "a leading zero before the written text: a second text for one integer, refused": (
        "0" + WRITTEN,
        NOT_TAGGED,
    ),
    "a leading zero, 01: refused": ("01", NOT_TAGGED),
    "zero alone, 0: never written, refused": ("0", NOT_TAGGED),
    "negative zero, -0: never written, refused": ("-0", NOT_TAGGED),
    "an upper-case digit, A: refused": ("A", NOT_TAGGED),
    "a plus sign, +1: refused": ("+1", NOT_TAGGED),
    "a leading space: refused": (" 1", NOT_TAGGED),
    "a written text with letters: read": (format(LETTERED, "x"), repr(LETTERED)),
    "the same text in upper case: a second text for one integer, refused": (
        format(LETTERED, "X"),
        NOT_TAGGED,
    ),
}


@pytest.mark.parametrize(("fn", "given", "expected"), pin_table(told(read_int), CASES))
def test_a_typed_integer_is_read_only_from_its_written_hex(fn, given, expected):
    assert fn(given) == expected
