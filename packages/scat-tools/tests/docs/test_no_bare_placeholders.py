"""A bare `<lowercase-word>` in docs prose is read as an HTML tag and vanishes from the built page.

Placeholders belong in code spans or fenced blocks.
"""

import re
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2] / "docs"
FENCE = re.compile(r"^(```|~~~).*?^\1", re.MULTILINE | re.DOTALL)
SPAN = re.compile(r"(`+).+?\1", re.DOTALL)
BARE = re.compile(r"<[a-z][a-z0-9_-]*>")


def test_no_bare_placeholder_outside_code():
    found = []
    for page in sorted(DOCS.rglob("*.md")):
        text = SPAN.sub("", FENCE.sub("", page.read_text(encoding="utf-8")))
        found += [f"{page.relative_to(DOCS)}: {m}" for m in BARE.findall(text)]
    assert not found, found
