"""The escaped set is as wide as `str.isprintable` (WP6b-1 A6c-4, the A6c-3 review's addition).

Every character `str.isprintable()` rejects is written as Python's `ascii` writes it (`\\xa0`, `\\u200b`,
`\\U000e0001`), whatever the text's length, and any other character is left as it is. The reference is the parent's
`step.scopes._shown` (at 07bfeb32: each character of the first 1000 as itself when printable, else
`ascii(c)[1:-1]`), copied here. A character the narrower set missed (a no-break space, a soft hyphen, a zero-width
space, a byte-order mark, a private-use or unassigned code point, the Arabic letter mark) was shown raw by the head.
"""

from __future__ import annotations

import pytest

from byoo import shown

EXPLICIT = [
    0xA0,  # no-break space
    0xAD,  # soft hyphen
    0x61C,  # Arabic letter mark
    0x378,  # unassigned
    0x1680,  # ogham space mark
    0x2000,
    0x200B,  # zero-width space
    0x200D,  # zero-width joiner
    0x2060,
    0x2065,  # unassigned, between format characters
    0x3000,  # ideographic space
    0xFEFF,  # byte-order mark
    0xFFF9,
    0xE000,  # private use
    0xF8FF,
    0xFFFE,
    0xE0001,  # a tag
    0xF0000,  # plane 15 private use
    0x10FFFF,
]


def parent_shown(text: str) -> str:
    """The parent's text of a name of at most 1000 characters (what `scopes._shown` wrote)."""
    return "".join(c if str.isprintable(c) else ascii(c)[1:-1] for c in text)


@pytest.mark.parametrize("code", EXPLICIT, ids=lambda c: f"U+{c:04X}")
def test_a_listed_character_is_written_as_an_escape_by_every_entry(code):
    ch = chr(code)
    want = parent_shown(ch)
    assert want != ch
    text = "a" + ch + "b"
    assert shown.shown_name(text) == "a" + want + "b"
    assert shown.plain_text(text) == "a" + want + "b"
    assert shown.bounded_text(text) == "a" + want + "b"
    assert shown.shown_repr(text) == f"'a{want}b'"
    assert shown.shown_list([text]) == f"['a{want}b']"
    assert shown.joined([text]) == "a" + want + "b"


@pytest.mark.parametrize("code", EXPLICIT, ids=lambda c: f"U+{c:04X}")
def test_a_listed_character_past_the_cut_is_escaped_and_counted(code):
    ch = chr(code)
    want = parent_shown(ch)
    tail = "z" + ch * 3
    long_name = "a" * 1200 + tail
    n = 1200 + len("z" + want * 3)
    assert shown.shown_name(long_name) == "a" * 1000 + f"... ({n} characters)"
    long_text = "a" * 5000 + tail
    n = 5000 + len("z" + want * 3)
    assert shown.bounded_text(long_text) == "a" * 3900 + f"... (first 3900 shown, {n} characters)"


def test_no_character_the_parent_escaped_is_raw_in_the_head_over_every_code_point():
    step = 100  # at most 100 * 10 = 1000 escaped characters: a name is shown whole
    for start in range(0, 0x110000, step):
        text = "".join(map(chr, range(start, min(start + step, 0x110000))))
        got = shown.shown_name(text)
        want = parent_shown(text)
        assert len(want) <= 1000
        assert got == want, hex(start)


def test_over_every_code_point_the_two_texts_are_exactly_equal_one_by_one():
    bad = [c for c in range(0x110000) if shown.plain_text(chr(c)) != parent_shown(chr(c))]
    assert bad == []


def test_an_escape_of_ten_characters_is_never_cut_through_and_a_shown_name_is_shown_unchanged():
    ch = "\U000e0001"
    esc = "\\U000e0001"
    for lead in range(1000 - 12, 1000 + 2):
        text = "a" * lead + ch + "b" * 40
        got = shown.shown_name(text)
        head = got[: got.index("... (")]
        assert all(head[-k:] != esc[:k] for k in range(1, len(esc)))
        assert shown.shown_name(got) == got
    for lead in range(3900 - 12, 3900 + 2):
        got = shown.bounded_text("a" * lead + ch + "b" * 400)
        head = got[: got.index("... (first")]
        assert all(head[-k:] != esc[:k] for k in range(1, len(esc)))
