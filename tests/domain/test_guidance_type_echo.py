"""The refusal of a `put` whose content is not text names the type of the content as the formatter shows a type
name: bounded and escaped, so a class named with a million characters, a newline or an escape gives a message
that is at most the bound and one printable line. (A class cannot be named with a lone surrogate: Python
refuses the name, so that case does not arise.)"""

from __future__ import annotations

import unicodedata

import pytest
from support.hostile import combined, formatter_spy, shown_through_formatter

from byoo.domain.guidance import Guidance
from byoo.shown import TEXT_BOUND, type_name

BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")

NAMES = {
    "long": "n" * 10**6,
    "newline": "a\nb",
    "esc": "a\x1bb",
    "bidi": "a\u202eb\u2066c\u200fd",
    "c1": "a\x85b",
    "astral": "a\U0001f600b",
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
    """The class's name reaches `byoo.shown` (a class cannot be named with a NUL or a lone surrogate)."""
    name = combined("nul", "surrogate")
    content = type(name, (), {})()
    seen = formatter_spy(monkeypatch)
    with pytest.raises(TypeError):
        Guidance().put("book", "guidance", content)
    assert shown_through_formatter(seen, name)


def test_the_message_for_an_ordinary_type_is_unchanged():
    with pytest.raises(TypeError) as e:
        Guidance().put("book", "guidance", b"bytes")
    assert str(e.value) == "content must be text, not bytes"
