"""The refusal of a `put` whose content is not text names the type of the content as the formatter shows a type
name: bounded and escaped, so a class named with a million characters, a newline or an escape gives a message
that is at most the bound and one printable line. (A class cannot be named with a NUL or a lone surrogate:
Python refuses the name, so those cases do not arise.) The names: one holding every other hostile part, then 10^6
characters (`combined`; the full set runs once at the formatter); an astral character, printable and shown
unchanged; and this file's own bidirectional controls, kept here."""

from __future__ import annotations

import re
import unicodedata

import pytest
from support.hostile import (
    HOSTILE_TEXTS,
    TAG,
    bypassed,
    combined,
    formatter_spy,
    shown_through_formatter,
)

from byoo.domain.guidance import Guidance
from byoo.shown import TEXT_BOUND, type_name


def routed(parts, text, given=None, also=()) -> bool:
    """Each part on its own holds `text` (or a short id the site built from it, `also`) only as the formatter
    returned it; and the first characters of the text as the caller gave it (`given`, by default `text`) stand in
    it only where the formatter returned them (the tag, a short id or prefix between), never raw or as `ascii` writes
    them. One part shows it. Call it while `formatter_spy` is on."""
    parts, forms = list(parts), (text, *also)
    short = (text if given is None else given)[:8]
    written = "".join(c if c.isprintable() else ascii(c)[1:-1] for c in short)
    traces = {short, ascii(short)[1:-1]} - {written}
    returned = re.compile(re.escape(TAG) + r"[\w:-]{0,12}" + re.escape(written))
    return all(
        any(not bypassed(p, f) for f in forms)
        and not any(t in p for t in traces)
        and p.count(written) == len(returned.findall(p))
        for p in parts
    ) and any(shown_through_formatter(p, f) for p in parts for f in forms)


BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")

NAMES = {
    "combined": combined("nul", "surrogate"),
    "bidi": "a\u202eb\u2066c\u200fd",
    "astral": HOSTILE_TEXTS["astral"],
}


def printable_line(text: str) -> bool:
    return not any(
        unicodedata.category(ch) in ("Cc", "Cs", "Zl", "Zp") or ch in BIDI for ch in text
    )


@pytest.mark.parametrize("label", NAMES)
def test_the_type_of_content_that_is_not_text_is_shown_bounded_on_one_line(label):
    content = type(NAMES[label], (), {})()
    with pytest.raises(TypeError) as e:
        Guidance().put("book", "guidance", content)
    text = str(e.value)
    assert text == f"content must be text, not {type_name(content)}"
    assert len(text) <= TEXT_BOUND
    assert printable_line(text)


def test_the_type_name_is_handed_to_the_formatter(monkeypatch):
    """The message holds the class's name as the formatter returned it (a class cannot be named with a NUL or a
    lone surrogate)."""
    name = NAMES["combined"]
    content = type(name, (), {})()
    formatter_spy(monkeypatch)
    with pytest.raises(TypeError) as e:
        Guidance().put("book", "guidance", content)
    assert routed([str(e.value)], name)


def test_the_message_for_an_ordinary_type_is_unchanged():
    with pytest.raises(TypeError) as e:
        Guidance().put("book", "guidance", b"bytes")
    assert str(e.value) == "content must be text, not bytes"
