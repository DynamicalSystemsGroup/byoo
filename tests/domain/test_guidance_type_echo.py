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
from support.hostile import HOSTILE_TEXTS, combined

from byoo import shown as formatter
from byoo.domain.guidance import Guidance
from byoo.shown import TEXT_BOUND, type_name

# A stand-in for the shared spy that tags what the formatter returns, until it is in tests/support/hostile.py.
TAG = "\u2983"


def tagging_spy(monkeypatch, text):
    """From now on each text the formatter escapes that holds the first characters of `text` comes back behind
    `TAG`. The result is what an echo place holds where the formatter showed `text`: the tag, then those characters
    as escaped (a short id the site built from the text may stand between them, as in `th-<text>`)."""
    real, head = formatter._escape, text[:8]
    monkeypatch.setattr(formatter, "_escape", lambda t: TAG + real(t) if head in t else real(t))
    return TAG + real(head)


def echoed(mark, texts) -> bool:
    """The name is in the texts, and each time as the formatter returned it (the tag before it): no text writes it
    by code of its own beside a place that shows it."""
    texts = list(texts)
    bare = mark[len(TAG) :]
    shown = re.compile(re.escape(TAG) + r"[\w-]{0,8}" + re.escape(bare))
    return any(shown.search(t) for t in texts) and all(
        t.count(bare) == len(shown.findall(t)) for t in texts
    )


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
    mark = tagging_spy(monkeypatch, name)
    with pytest.raises(TypeError) as e:
        Guidance().put("book", "guidance", content)
    assert echoed(mark, [str(e.value)])


def test_the_message_for_an_ordinary_type_is_unchanged():
    with pytest.raises(TypeError) as e:
        Guidance().put("book", "guidance", b"bytes")
    assert str(e.value) == "content must be text, not bytes"
