"""An echo's cost is O(bound), and its text is exactly what it was (WP6b-1 A6c-4): the guard.

The old code escaped a whole text (a regex with a Python callback, one call per unsafe character) and cut it
afterwards. The new code cuts the input before it escapes it and counts the escaped length of the rest in C. The
text must not change by a character. This file keeps a copy of the OLD escape-and-cut logic as the oracle
(the cut, the marker and the entries written from the source at dev `0e141069`, the escaped set widened to
`str.isprintable` as the A6c-3 review asked; not imported from `byoo.shown`) and compares every public entry of
the formatter against it over a seeded corpus, the boundary grid of every bound, the escapes that land on and
just before a cut, a backslash followed by escape-like text at the cut, str subclasses and enumeration members.
It was green on the old code (the narrow set) and is green after the change. The cost is asserted in `test_shown_echo_cost.py`.

The seeded part is 20 000 cases under `BYOO_FULL=1` and 4 000 without it (`CASES`).
"""

from __future__ import annotations

import enum
import os
import random
import re
import time

import pytest
from shown_hostile import TRIPWIRE, HostileStr
from support.hostile import HOSTILE_TEXTS, combined

from byoo import shown

TEXT_BOUND, TEXT_SHOWN, NAME_SHOWN = 4000, 3900, 1000
CASES = 20_000 if os.environ.get("BYOO_FULL") == "1" else 4_000

# ---- the oracle: the old code, as it was at dev --------------------------------------------------------------

_LEGACY_ESCAPED = re.compile(
    "[\x00-\x1f\x7f-\x9f\u200e\u200f\u2028\u2029\u202a-\u202e\u2066-\u2069\ud800-\udfff]"
)
_OLD_SEQUENCE = re.compile(r"\\(?:[tnr]|x[0-9a-f]{2}|u[0-9a-f]{4}|U[0-9a-f]{8})")


def _legacy_escape_one(match):
    code = ord(match.group())
    short = {9: "\\t", 10: "\\n", 13: "\\r"}
    return short.get(code) or (f"\\x{code:02x}" if code < 0x100 else f"\\u{code:04x}")


def legacy_escape(text):
    """The escape before A6c-4: the narrow set (kept to show the text of that set is unchanged)."""
    return _LEGACY_ESCAPED.sub(_legacy_escape_one, text)


def old_escape(text):
    """The reference: every character `str.isprintable` rejects as `ascii` writes it (the parent's `_shown`)."""
    return "".join(c if str.isprintable(c) else ascii(c)[1:-1] for c in text)


def old_cut(text, k):
    for j in range(max(0, k - 9), k):
        if str.__getitem__(text, j) == "\\":
            found = _OLD_SEQUENCE.match(text, j)
            if found is not None and found.end() > k:
                return j
    return k


def old_is_shown_name(text, n):
    if not str.endswith(text, " characters)"):
        return False
    head = str.rfind(text, "... (", NAME_SHOWN - 9)
    if head < NAME_SHOWN - 9 or head > NAME_SHOWN:
        return False
    count = str.__getitem__(text, slice(head + 5, n - 12))
    return (
        len(count) <= 20
        and str.isdigit(count)
        and str.isascii(count)
        and int(count) > NAME_SHOWN
        and n == head + 5 + len(count) + 12
    )


def old_name_text(text, n):
    if n <= NAME_SHOWN or old_is_shown_name(text, n):
        return text
    return f"{str.__getitem__(text, slice(0, old_cut(text, NAME_SHOWN)))}... ({n} characters)"


def old_type_name(cls):
    text = old_escape(cls.__name__)
    return old_name_text(text, len(text))


def _old_enum_text(value):
    t = type(value)
    if issubclass(t, str) and t.__str__ is str.__str__:
        return str.__getitem__(value, slice(None))
    return f"{old_type_name(t)}.{value._name_}"


def old_plain_text(value):
    t = type(value)
    if t is str:
        return old_escape(value)
    if issubclass(t, enum.Enum):
        text = old_escape(_old_enum_text(value))
        return old_name_text(text, len(text))
    return old_type_name(t)


def old_bounded_text(value):
    text = old_plain_text(value)
    n = len(text)
    if n <= TEXT_BOUND:
        return text
    keep = old_cut(text, TEXT_SHOWN)
    return f"{text[:keep]}... (first {keep} shown, {n} characters)"


def old_shown_name(value):
    text = old_plain_text(value)
    return old_name_text(text, len(text))


def _old_quote(body):
    if "'" in body and '"' not in body:
        return f'"{body}"'
    return "'" + body.replace("'", "\\'") + "'"


def old_shown_repr(value):
    t = type(value)
    if t is str:
        return _old_quote(old_shown_name(value))
    if issubclass(t, enum.Enum):
        held = value._value_
        text = old_escape(f"<{old_type_name(t)}.{value._name_}: {old_shown_repr(held)}>")
        return old_name_text(text, len(text))
    return old_plain_text(value)


# ---- the entries, new against old -----------------------------------------------------------------------------

ENTRIES = (
    ("plain_text", shown.plain_text, old_plain_text),
    ("bounded_text", shown.bounded_text, old_bounded_text),
    ("shown_name", shown.shown_name, old_shown_name),
    ("shown_repr", shown.shown_repr, old_shown_repr),
    ("quoted", shown.quoted, lambda v: f"`{old_shown_name(v)}`"),
    ("shown_list", lambda v: shown.shown_list([v]), lambda v: f"[{old_shown_repr(v)}]"),
    ("shown_names", lambda v: shown.shown_names([v]), lambda v: f"`{old_shown_name(v)}`"),
    ("joined", lambda v: shown.joined([v]), old_shown_name),
)
NAME_ENTRIES = ENTRIES[2:]
TEXT_ENTRIES = ENTRIES[:2]


def same(value, entries=ENTRIES):
    for name, new, old in entries:
        got, want = new(value), old(value)
        assert got == want, (name, len(got), len(want))


# ---- the corpus ----------------------------------------------------------------------------------------------

CONTROLS = [chr(c) for c in range(0x20)] + [chr(c) for c in range(0x7F, 0xA0)]
WIDE = ["\u200e", "\u200f", "\u2028", "\u2029", *map(chr, range(0x202A, 0x202F))]
WIDE += [*map(chr, range(0x2066, 0x206A)), "\ud800", "\udbff", "\udc00", "\udfff", "\udabc"]
SHORT = ["\t", "\n", "\r"]
EXOTIC = [
    "\xa0",
    "\xad",
    "\u061c",
    "\u200b",
    "\ufeff",
    "\ue000",
    "\U000e0001",
    "\U0010ffff",
    "\u0378",
    "\u3000",
]
PRINTABLE = ["a", "Z", "0", " ", "~", "é", "ß", "日", "本", "ж", "😀", "\u200d", "\u00a0", "\ufeff"]
LOOKALIKE = [
    "\\n",
    "\\t",
    "\\r",
    "\\x1f",
    "\\x7f",
    "\\u2028",
    "\\ud800",
    "\\",
    "\\x",
    "\\u20",
    "\\\\",
]
ALPHABETS = {
    "printable": PRINTABLE,
    "controls": CONTROLS,
    "wide": WIDE,
    "short": SHORT,
    "exotic": EXOTIC,
    "lookalike": LOOKALIKE + ["a"],
    "mixed": PRINTABLE + CONTROLS + WIDE + SHORT + LOOKALIKE + EXOTIC,
    "light": ["a"] * 40 + CONTROLS[:3] + WIDE[:2] + LOOKALIKE[:3] + PRINTABLE[4:8],
}

LENGTHS = sorted(
    {
        *range(6),
        NAME_SHOWN - 10,
        NAME_SHOWN - 9,
        NAME_SHOWN - 6,
        NAME_SHOWN - 5,
        NAME_SHOWN - 1,
        NAME_SHOWN,
        NAME_SHOWN + 1,
        NAME_SHOWN + 5,
        NAME_SHOWN + 6,
        TEXT_SHOWN - 1,
        TEXT_SHOWN,
        TEXT_SHOWN + 1,
        TEXT_SHOWN + 5,
        TEXT_SHOWN + 6,
        TEXT_BOUND - 1,
        TEXT_BOUND,
        TEXT_BOUND + 1,
        TEXT_BOUND + 5,
        TEXT_BOUND + 6,
        4 * TEXT_BOUND,
        100_000,
    }
)


def _grid_id(case):
    return f"{case[0]}-{case[1]}"


GRID = [(alpha, n) for alpha in ALPHABETS for n in LENGTHS]


@pytest.mark.parametrize("case", GRID, ids=_grid_id)
def test_the_boundary_grid_of_every_alphabet_and_length_is_the_old_text(case):
    alpha, n = case
    value = _text_of(random.Random(f"{alpha}-{n}"), alpha, n)
    same(value, ENTRIES)


HOSTILE = {**HOSTILE_TEXTS, "combined": combined()}


@pytest.mark.parametrize("label", HOSTILE)
def test_every_hostile_text_is_the_old_text_on_one_printable_bounded_line(label):
    """The full set of hostile texts, run once here: a site that shows a caller's text runs one combined text and
    checks that it went through this formatter (the routing checks beside each site)."""
    value = HOSTILE[label]
    same(value, ENTRIES)
    for name, new, _old in ENTRIES:
        got = new(value)
        assert got.isprintable(), (name, ascii(got[:200]))
        assert name == "plain_text" or len(got) <= TEXT_BOUND, (name, len(got))


def _text_of(rng, alpha, n):
    return "".join(rng.choices(ALPHABETS[alpha], k=n))


def _seeded(seed):
    """One seeded case: a mix of alphabets of a length at, under or over a bound."""
    rng = random.Random(seed)
    bound = rng.choice((NAME_SHOWN, TEXT_SHOWN, TEXT_BOUND, 60))
    n = max(0, bound + rng.randint(-12, 12)) if rng.random() < 0.8 else rng.randint(0, 40)
    parts = []
    while sum(map(len, parts)) < n:
        alpha = rng.choice(tuple(ALPHABETS))
        parts.append(_text_of(rng, alpha, rng.randint(1, 30)))
    return "".join(parts)[:n]


def test_the_seeded_corpus_is_the_old_text():
    for seed in range(CASES):
        value = _seeded(seed)
        if len(value) > 2500 or seed % 3 == 0:
            same(value, TEXT_ENTRIES if len(value) > 2500 else ENTRIES)
        else:
            same(value, NAME_ENTRIES)


# ---- escapes on the cut, and just before it ------------------------------------------------------------------

ESCAPERS = [
    "\x00",
    "\x1b",
    "\x7f",
    "\x85",
    "\t",
    "\n",
    "\r",
    "\u2028",
    "\u202e",
    "\u2069",
    "\ud800",
    "\udfff",
    "\xa0",
    "\xad",
    "\ue000",
    "\U000e0001",
    "\U0010ffff",
    "\u061c",
]


def _on_the_cut(bound):
    out = []
    for escaper in ESCAPERS:
        for lead in range(bound - 9, bound + 3):
            out.append("a" * lead + escaper + "b" * 12)
            out.append("a" * lead + escaper * 4 + "tail")
            out.append("é" * lead + escaper + "日" * 8)
    return out


@pytest.mark.parametrize("bound", [NAME_SHOWN, TEXT_SHOWN, TEXT_BOUND])
def test_an_escape_on_or_just_before_the_cut_is_cut_as_before(bound):
    for value in _on_the_cut(bound):
        same(value)


def _lookalikes_at(bound):
    out = []
    for seq in ("\\n", "\\x1f", "\\u2028", "\\t", "\\r", "\\ud800", "\\x7f", "\\", "\\\\n"):
        for lead in range(bound - 8, bound + 3):
            out.append("a" * lead + seq + "z" * 10)
            out.append("a" * lead + seq + "\x01" * 3 + "z" * 5)
            out.append("\x01" * (lead // 4) + "a" * (lead - lead // 4) + seq + "z" * 6)
    return out


@pytest.mark.parametrize("bound", [NAME_SHOWN, TEXT_SHOWN, TEXT_BOUND])
def test_a_backslash_and_escape_like_text_at_the_cut_is_cut_as_before(bound):
    for value in _lookalikes_at(bound):
        same(value)


def test_an_all_control_an_all_printable_and_the_empty_and_one_character_texts():
    for value in ("", "a", "\n", "\x00", "\ud800", "é", "\\", "\\n"):
        same(value)
    for n in (1, 5, 6, 7, 250, 667, 668, 1000, 1001, 4000, 4001, 5000):
        for ch in ("\x01", "\u2028", "\ud800", "a", "\t", "\x85", "😀"):
            same(ch * n)


def test_a_name_that_is_already_shown_is_shown_unchanged_as_before():
    for n in (1001, 1002, 5000, 100_000):
        for ch in ("a", "\x01", "é"):
            once = shown.shown_name(ch * n)
            assert once == old_shown_name(ch * n)
            assert shown.shown_name(once) == old_shown_name(once) == once
            assert shown.joined([once]) == once


# ---- subclasses and enumeration members ----------------------------------------------------------------------


class Plain(str):
    pass


class Long(str):
    pass


def test_a_subclass_of_str_is_shown_by_its_type_name_and_runs_nothing():
    TRIPWIRE.reset()
    for n in (3, 1000, 5000):
        for value in (HostileStr("\x01" * n), Plain("a" * n), Long("\u2028" * n)):
            same(value)
    assert TRIPWIRE.count == 0


def _long_named(name):
    return type(name, (), {})


@pytest.mark.parametrize("n", [3, 999, 1000, 1001, 1005, 5000])
def test_the_name_of_a_type_is_shown_as_before(n):
    for ch in ("a", "\x01", "\u2028", "é"):
        cls = _long_named("A" + ch * n)
        assert shown.type_name(cls()) == old_type_name(cls)
        assert shown.shown_name(cls()) == old_shown_name(cls())
        assert shown.bounded_text(cls()) == old_bounded_text(cls())


def _str_enum(value):
    return enum.StrEnum("Kind", {"A": value})["A"]


def _plain_enum(member, value):
    return enum.Enum("E\x01" + "n" * 30, {member: value})[member]


@pytest.mark.parametrize("n", [0, 1, 999, 1000, 1001, 1005, 3999, 4000, 4001, 5000, 20000])
def test_the_members_of_enumerations_are_shown_as_before(n):
    for ch in ("a", "\x01", "\u2028", "\ud800", "\t"):
        value = ch * n
        member = _str_enum(value)
        same(member)
        plain = _plain_enum("M" + "x" * min(n, 400), value)
        same(plain)


# ---- the ordinary echo is no dearer --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("new", "old"),
    [(shown.shown_name, old_shown_name), (shown.bounded_text, old_bounded_text)],
    ids=["shown_name", "bounded_text"],
)
def test_an_ordinary_short_text_takes_the_same_fast_path_and_costs_no_more(new, old):
    ordinary = "an ordinary echo text"
    calls = 10**6

    def run(fn):
        start = time.perf_counter()
        for _ in range(calls):
            fn(ordinary)
        return time.perf_counter() - start

    new_best = old_best = float("inf")
    for _ in range(5):
        old_best = min(old_best, run(old))
        new_best = min(new_best, run(new))
    assert new(ordinary) is ordinary
    assert new_best <= 1.3 * old_best, (new_best, old_best)


def test_the_text_of_the_narrow_set_is_what_it_was_before_the_set_was_widened():
    rng = random.Random("legacy")
    pool = CONTROLS + WIDE + SHORT + LOOKALIKE + ["a", "Z", " ", "é", "日", "😀"]
    for _ in range(300):
        value = "".join(rng.choices(pool, k=rng.randint(0, 200)))
        assert shown.plain_text(value) == legacy_escape(value) == old_escape(value)
