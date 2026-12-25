"""The full set of hostile texts at the surface's formatter, `forms.shown`, and what it escapes beside `byoo.shown`.

The sites that show a caller's text (`test_echo_bounded`) run one combined hostile text and one printable text,
and check that the text went through `forms`; every hostile text runs once here. Each is shown in backquotes as
one printable line within its room: the characters `str.isprintable` rejects (and the backquote and backslash)
written as escapes, every other character as it is, and a text longer than the room by its head and its length.
The two formatters bound and cut a text by rules of their own; the characters each writes as an escape agree.
"""

from __future__ import annotations

import re
import sys

import pytest
from byoo_surface import forms
from support.hostile import HOSTILE_TEXTS, combined

from byoo import shown

GRID = {
    **HOSTILE_TEXTS,
    "combined": combined(),
    "combined without a NUL": combined("nul"),
    "combined without a NUL or a lone surrogate": combined("nul", "surrogate"),
}
"""Every hostile text, and the combined texts the sites run."""
ROOMS = {"text": forms.SHOWN, "name": forms.NAME_SHOWN}
_ESCAPE = re.compile(r"\\(x[0-9a-f]{2}|u[0-9a-f]{4}|U[0-9a-f]{8}|[nrt`\\])")
_SHORT = {"n": "\n", "r": "\r", "t": "\t", "`": "`", "\\": "\\"}
_LONGEST = len(f"\\U{sys.maxunicode:08x}")
"""The longest escape: a head stops short of its room by less than one."""


def read_back(written: str) -> str:
    """The characters a written text stands for: each escape read as the character it writes."""
    return _ESCAPE.sub(lambda m: _SHORT.get(m.group(1)) or chr(int(m.group(1)[1:], 16)), written)


@pytest.mark.parametrize("room", ROOMS)
@pytest.mark.parametrize("label", GRID)
def test_every_hostile_text_is_shown_as_one_printable_line_within_its_room(label, room):
    text, most = GRID[label], ROOMS[room]
    got = forms.shown(text, most)
    assert got.isprintable() and len(got) <= shown.TEXT_BOUND, ascii(got[:200])
    assert got[0] == got[-1] == "`", ascii(got[:200])
    written, cut, tail = got[1:-1].partition("... (first ")
    taken = len(read_back(written))
    assert len(written) <= most
    assert read_back(written) == text[:taken]
    kept = "".join(c for c in text[:taken] if c.isprintable() and c not in "`\\")
    assert _ESCAPE.sub("", written) == kept, ascii(written[:200])
    if cut:
        assert tail == f"{taken} shown, {len(text)} characters)", tail
        assert taken < len(text) and most - len(written) < _LONGEST
    else:
        assert taken == len(text)


@pytest.mark.parametrize("label", GRID)
def test_the_two_formatters_escape_the_same_characters(label):
    """Their lengths and bounds differ by design (`forms.shown` cuts at its room, `byoo.shown` at its own bound,
    and quotes a text in backquotes): what is compared is which characters of the text each writes as an
    escape."""
    chars = sorted(set(GRID[label]))
    by_forms = [c for c in chars if forms.shown(c) != f"`{c}`"]
    by_shown = [c for c in chars if shown.bounded_text(c) != c]
    assert by_forms == by_shown, (ascii(by_forms), ascii(by_shown))
