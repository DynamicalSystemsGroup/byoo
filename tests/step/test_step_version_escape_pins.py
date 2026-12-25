"""The version text tells a set-shaped text by each quoted member's characters and by a member's `b` (FW-38, issue #20).

The clause pinned (`byoo.step.state._esc`): a text of an author's that has the shape of the `repr` of a kind the version
writes by its `repr` (a set among them) gets one more `<` in front, so that no data has the version of another by
looking like it; other text is as it was. A quoted member of a set's `repr` is a quote, a run of characters each plain
(not the quote, not a backslash) or escaped (a backslash and any one character), and the same quote; a member of a
byte string is that run after a `b`. So an escaped quote does not close the member, a backslash escapes the character
after it whatever it is, and `{b'a'}` is the `repr` of a set of one byte string.

Each row is a text held under one key, and the exact version text of that state: the JSON text of `{"k": <text>}`, the
text with or without the one `<`. The possessive match of a member (`*+`) is pinned by memory, in
`tests/surface/test_layer_call_peak.py`.
"""

from __future__ import annotations

import pytest
from support.pins import pin_table

from byoo.step.state import version_text


def under_a_key(text: str) -> str:
    return version_text({"k": text})


QUOTED_MEMBER = {
    "double quote, escaped quote, no closing quote: not a set's repr, as it was": (
        r'{"a\"}',
        r'{"k": "{\"a\\\"}"}',
    ),
    "single quote, escaped quote, no closing quote: not a set's repr, as it was": (
        r"{'a\'}",
        r"""{"k": "{'a\\'}"}""",
    ),
    "double quote, escaped quote then the closing quote: a set's repr, told": (
        r'{"a\""}',
        r'{"k": "<{\"a\\\"\"}"}',
    ),
    "single quote, escaped quote then the closing quote: a set's repr, told": (
        r"{'a\''}",
        r"""{"k": "<{'a\\''}"}""",
    ),
    "double quote, a trailing escaped backslash: a set's repr, told": (
        r'{"a\\"}',
        r'{"k": "<{\"a\\\\\"}"}',
    ),
    "single quote, a trailing escaped backslash: a set's repr, told": (
        r"{'a\\'}",
        r"""{"k": "<{'a\\\\'}"}""",
    ),
}

BYTES_MEMBER = {
    "a set of one single-quoted byte string: a set's repr, told": (
        r"{b'a'}",
        r"""{"k": "<{b'a'}"}""",
    ),
    "a set of one double-quoted byte string: a set's repr, told": (
        r'{b"a"}',
        r'{"k": "<{b\"a\"}"}',
    ),
}


@pytest.mark.parametrize(("fn", "given", "expected"), pin_table(under_a_key, QUOTED_MEMBER))
def test_a_quoted_member_is_read_by_its_plain_and_escaped_characters(fn, given, expected):
    assert fn(given) == expected


@pytest.mark.parametrize(("fn", "given", "expected"), pin_table(under_a_key, BYTES_MEMBER))
def test_a_member_that_is_a_byte_string_is_read_after_its_b(fn, given, expected):
    assert fn(given) == expected
