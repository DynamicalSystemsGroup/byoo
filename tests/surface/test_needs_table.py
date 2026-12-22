"""The needs file's table keeps its seven columns in every row (`docs/surface/needs.md`): a `|` inside a cell
must be escaped (`\\|`), or the row splits and a reader or a renderer misplaces its cells."""

from __future__ import annotations

import re

from surface_kit import ROOT

NEEDS = ROOT / "docs" / "surface" / "needs.md"


def cells(row: str) -> list[str]:
    """The cells of a Markdown table row, an escaped `\\|` kept inside its cell."""
    return [c.strip() for c in re.split(r"(?<!\\)\|", row.strip())[1:-1]]


def test_a_row_with_an_unescaped_bar_has_the_wrong_number_of_cells():
    assert len(cells("| a | b \\| c | d |")) == 3
    assert len(cells("| a | b | c | d |")) == 4


def test_every_row_of_the_needs_table_has_seven_cells():
    text = NEEDS.read_text()
    table = text[text.index("## The needs") : text.index("## Candidates for an amendment")]
    rows = [line for line in table.splitlines() if line.startswith("| SN-")]
    assert len(rows) >= 20
    for row in rows:
        assert len(cells(row)) == 7, (row[:12], len(cells(row)))
