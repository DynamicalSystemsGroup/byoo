"""A hypothetical-status source with no recorded source refuses a record other than the substituted one with a
`KeyError` whose key is the record as the formatter shows it: one bounded printable line, whatever the record
is, and the same in every process (a set's text must not depend on the hash seed). The hostile records below
are each shown through `shown_name`; an ordinary id keeps its text. The texts: one holding every hostile part
(`combined`; the full set runs once at the formatter), and two of this file's own, kept here: two C1 controls,
and three bidirectional controls."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import unicodedata

import pytest
from support.hostile import combined

from byoo import shown as formatter
from byoo.coupling import overlay
from byoo.shown import TEXT_BOUND, shown_name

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


class Loud:
    """An instance whose every method that would show it raises (its equality is the built-in one: the source
    compares a record with the substituted one before it reads anything)."""

    def __repr__(self):
        raise RuntimeError("repr ran")

    __str__ = __format__ = __repr__


def printable_line(text: str) -> bool:
    return not any(
        unicodedata.category(ch) in ("Cc", "Cs", "Zl", "Zp") or ch in BIDI for ch in text
    )


CASES = {
    "combined": combined,
    "c1": lambda: "a\x85b\x9fc",
    "bidi": lambda: "a\u202eb\u2066c\u200fd",
    "list of 10^6": lambda: ["x"] * 10**6,
    "set": lambda: {"alpha", "beta", "gamma", "delta", "epsilon"},
    "instance, class name of 10^6": lambda: type("C" * 10**6, (), {})(),
    "instance whose methods raise": lambda: Loud(),
    "int": lambda: 7,
    "bytes": lambda: b"ab\x00c",
    "None": lambda: None,
}


def refused(record):
    with pytest.raises(KeyError) as e:
        overlay(None, "rec", "bud")(record)
    return e.value


@pytest.mark.parametrize("label", CASES)
def test_the_key_of_the_refusal_is_one_bounded_printable_line_as_shown(label):
    record = CASES[label]()
    e = refused(record)
    (key,) = e.args
    assert isinstance(key, str), type(key)
    assert key == shown_name(record)
    assert len(key) <= TEXT_BOUND
    assert printable_line(key)
    assert len(str(e)) <= 2 * TEXT_BOUND
    assert printable_line(str(e))


def test_the_key_hands_the_record_to_the_formatter(monkeypatch):
    """The key is the record as the formatter returned it: a key written by code of its own fails here."""
    record = combined()
    mark = tagging_spy(monkeypatch, record)
    (key,) = refused(record).args
    assert echoed(mark, [key])


def test_an_ordinary_id_keeps_its_text_and_the_substituted_record_still_answers():
    assert refused("rec-7").args == ("rec-7",)
    assert str(refused("rec-7")) == "'rec-7'"
    assert overlay(None, "rec", "bud")("rec") == "bud"
    assert overlay(lambda r: "seed", "rec", "bud")("other") == "seed"


def test_the_key_of_a_set_is_the_same_in_every_hash_seed():
    code = (
        "from byoo.coupling import overlay\n"
        "try:\n"
        "    overlay(None, 'rec', 'bud')({'alpha', 'beta', 'gamma', 'delta', 'epsilon'})\n"
        "except KeyError as e:\n"
        "    print(repr(e.args[0]))\n"
    )
    outs = set()
    for seed in "0123":
        done = subprocess.run(
            [sys.executable, "-c", code],
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
            env={**os.environ, "PYTHONHASHSEED": seed},
        )
        assert done.returncode == 0, done.stderr
        outs.add(done.stdout)
    assert outs == {repr(shown_name({"a"})) + "\n"}
