"""WP55-R5: every sentence or list item in the docs that says a command or tool draws or writes a picture carries
the picture, or a link to one of the three example pictures, in the same sentence or list item.

The pages are read outside code fences. A unit is a table row, a list item (with its continuation lines) or, in
running text, a sentence. A unit says "draws a picture" when it names `scat draw`, a call of `draw.<view>` or `.save(`
beside a picture noun, or says in words that something draws or writes a picture, a drawing, an image, a png or an svg. A unit carries the picture when it
holds an image or a link to `analysis.md#<view>-picture` or to one of the three `assets/*-case-study.png` files.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
PAGES = sorted([*DOCS.glob("*.md"), *DOCS.glob("reference/*.md")])

NOUN = re.compile(r"\b(pictures?|drawings?|images?|plots?|png|svg)\b", re.IGNORECASE)
NAMES_A_DRAWING_CALL = re.compile(r"scat draw|`draw\.\w+|\.save\(")
SAYS_DRAWS_IN_WORDS = re.compile(
    r"\bdraws?\b[^.]{0,60}\b(picture|drawing|image|plot|png|svg)\b"
    r"|\bwrites? (a|the|an|each)\b[^.]{0,30}\b(picture|drawing|image|png|svg)\b"
    r"|\bplots?\b[^.]{0,40}\b(png|svg)\b",
    re.IGNORECASE,
)


class _Says:
    @staticmethod
    def search(unit: str):
        if NAMES_A_DRAWING_CALL.search(unit) and NOUN.search(unit):
            return True
        return SAYS_DRAWS_IN_WORDS.search(unit)


SAYS_DRAWS = _Says()
CARRIES = re.compile(
    r"!\[|\]\([^)]*(analysis\.md)?#(fingerprint|layered|trace)-picture\)|\]\([^)]*-case-study\.png\)"
)
LIST_ITEM = re.compile(r"^\s*([-*]|\d+\.)\s")

# (page, start of the unit) -> why the unit carries no link. The four units below stand in pages that another unit
# owns (chat-path.md, reference/api.md); each is reported to the chief engineer to take a link, and its entry then goes.
EXEMPT: dict[tuple[str, str], str] = {
    (
        "chat-path.md",
        "The chat cannot apply a merge or a rename",
    ): "owner: chat-path unit; takes a picture link",
    (
        "chat-path.md",
        "A picture comes back in the chat and is not saved",
    ): "owner: chat-path unit; takes a picture link",
    (
        "reference/api.md",
        "To have the picture and the table from one query",
    ): "owner: reference unit; takes a link",
    (
        "reference/api.md",
        "| `.save(path)` | Writes the image",
    ): "owner: reference unit; a table cell, takes a link",
}


def _units(text: str):
    """Yield (unit, line number) outside code fences."""
    fenced, block, start = False, [], 0

    def flush():
        nonlocal block
        if block:
            joined = " ".join(b.strip() for b in block)
            if joined.lstrip().startswith("|") or LIST_ITEM.match(block[0]):
                yield joined, start
            else:
                for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z*\[`(])", joined):
                    yield sentence, start
        block = []

    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            yield from flush()
            fenced = not fenced
            continue
        if fenced:
            continue
        if not line.strip() or line.startswith("#"):
            yield from flush()
        elif LIST_ITEM.match(line) or line.lstrip().startswith("|"):
            yield from flush()
            block, start = [line], number
        else:
            if not block:
                start = number
            block.append(line)
    yield from flush()


def _found():
    for page in PAGES:
        name = str(page.relative_to(DOCS))
        for unit, number in _units(page.read_text(encoding="utf-8")):
            if SAYS_DRAWS.search(unit) and not CARRIES.search(unit):
                yield name, number, unit


def test_every_sentence_that_draws_a_picture_carries_the_picture():
    missing = [
        f"docs/{name}:{number}: {unit[:110]}"
        for name, number, unit in _found()
        if not any(name == page and unit.startswith(start) for (page, start) in EXEMPT)
    ]
    assert not missing, "\n".join(missing)


@pytest.mark.parametrize("key", list(EXEMPT))
def test_every_exemption_still_names_a_sentence_that_needs_it(key):
    page, start = key
    assert any(name == page and unit.startswith(start) for name, _, unit in _found())


def test_the_rule_sees_a_sentence_without_the_picture():
    sentence = "Run `uv run scat draw layered --out layered.png` to write the picture."
    assert SAYS_DRAWS.search(sentence) and not CARRIES.search(sentence)
    assert CARRIES.search("Run `scat draw layered` ([picture](analysis.md#layered-picture)).")
