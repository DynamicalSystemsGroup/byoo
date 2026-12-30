"""The comparison of a rename's diff: two texts are equal once each swap of the table's words is one token.

The words of one row of the rename table share a token: ``deployment`` and ``rig``; ``measurement`` and
``assessment``; ``fitting``, ``plugin`` and ``adapter``; ``trajectory`` and ``realisation``; ``step`` and
``resolution``. A whole word, with an ``a`` or ``an`` before it, is read as that row's token, in the singular or
the plural, so a diff that only swaps the words (and fixes the article) leaves the two texts equal, and a diff that
changes anything else does not. Not compared: line breaks and all whitespace (indentation and spaces inside strings included), and letter case
of the swapped words. Whitespace is ignored so that a formatter's reflow is no change; a strict line-by-line run
over the unit found one difference only, the `LoopBinding(...)` reflow in `spec/logical/resolution.py`. An identifier such as ``deployment_x`` is no whole word, so it is not swapped.

The code names of section 9 are the exception, and only the two rows they belong to (``measurement`` and
``fitting``). A name is split into words at underscores, capitals and digits, as the identifier check splits it
(``scripts/check_vocabulary.py``), and each word of those two rows is read as that row's token (``FITTINGS`` and
``ADAPTERS``, ``measurement_case`` and ``assessment_case``); an ``a_`` or ``an_`` before such a word in a name is
dropped (``test_a_measurement`` and ``test_an_assessment``). The other rows keep whole words only, so
``deployment_x`` and ``land_step`` are never swapped.
"""

from __future__ import annotations

import difflib
import re

ROWS = {
    "D": ("deployment", "rig"),
    "A": ("measurement", "assessment"),
    "F": ("fitting", "plugin", "adapter"),
    "T": ("trajectory", "realisation", "realization"),
    "S": ("step", "resolution"),
}


def _forms() -> dict[str, str]:
    """Every singular and plural form of the table's words, and the token it reads as."""
    forms: dict[str, str] = {}
    for token, words in ROWS.items():
        for word in words:
            singular = word
            plural = word[:-1] + "ies" if word.endswith("y") else word + "s"
            forms[singular] = token
            forms[plural] = token.lower()
    return forms


FORMS = _forms()
_WORD = re.compile(
    r"(?<![A-Za-z0-9_])(?:an?\s+)?("
    + "|".join(sorted(FORMS, key=len, reverse=True))
    + r")(?![A-Za-z0-9_])",
    re.IGNORECASE,
)


_NAME = re.compile(r"[A-Za-z0-9_]*(?:_|[a-z][A-Z])[A-Za-z0-9_]*")
_PIECE = re.compile(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|[0-9]+|_+|[^A-Za-z0-9_]")
_ARTICLE = re.compile(r"(?:(?<=^)|(?<=_))an?_(?=\x00)")
_NAME_ROWS = {t: w for t, w in FORMS.items() if w in "AaFf"}


def _name(match: re.Match[str]) -> str:
    """A name (one with an underscore or a capital inside) with each word of section 9's two rows as its token."""
    pieces = [
        f"\x00{_NAME_ROWS[p.lower()]}\x00" if p.lower() in _NAME_ROWS else p
        for p in _PIECE.findall(match.group(0))
    ]
    return _ARTICLE.sub("", "".join(pieces))


def normalise(text: str) -> str:
    """The text with each whole word of the table, and the article before it, read as its row's token."""
    text = _NAME.sub(_name, text)
    return _WORD.sub(lambda m: f"\x00{FORMS[m.group(1).lower()]}\x00", text)


def swap_problems(old: str, new: str) -> list[str]:
    """The lines at which the new text differs from the old by more than the table's swaps (none: only swaps)."""
    a, b = normalise(old), normalise(new)
    if "".join(a.split()) == "".join(
        b.split()
    ):  # a line that the formatter joins or splits is no change
        return []
    a, b = a.splitlines(), b.splitlines()
    problems = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            problems.append(f"line {i1 + 1}: {a[i1:i2]!r} became {b[j1:j2]!r}")
    return problems


def reordered_problems(old: str, new: str) -> list[str]:
    """As ``swap_problems``, for a file whose sorted list moved a renamed entry: the same lines in any order.

    The lines (stripped) of the two normalised texts are compared as sets with counts, so a line added or lost is
    still found; only the order is free. Used for the files that ``test_vocabulary_renames.REORDERED`` names."""
    a = sorted(ln.strip() for ln in normalise(old).splitlines() if ln.strip())
    b = sorted(ln.strip() for ln in normalise(new).splitlines() if ln.strip())
    return [] if a == b else [f"{len(a)} lines became {len(b)}, or differ beyond order"]
