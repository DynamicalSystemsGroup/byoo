"""The board and the boundaries, read from their records (WP14d, D-1 and D-2).

``notes/mission-2/logical/board.md`` and ``boundaries.md`` each hold one yaml block, the machine-checkable
table. They are read from the repository, found from this file.
"""

from __future__ import annotations

import re
from pathlib import Path
from types import MappingProxyType
from typing import Any, NamedTuple

import yaml

ROOT = Path(__file__).resolve().parents[2]
RECORDS = ROOT / "notes" / "mission-2" / "logical"

KINDS = ("policy", "sensor", "actuator", "processor", "custodian", "unassigned")
"""The kinds of slot, as board.md names them."""

CLASSIFICATIONS = ("soldered", "component", "slot")
"""The three classifications of a block."""

BOUNDARIES = ("operators", "world", "command", "custodian")
"""The four boundaries of boundaries.md."""


class Entry(NamedTuple):
    """One block's row of the board."""

    classification: str
    kind: str
    tier: str


def _yaml(name: str) -> Any:
    text = (RECORDS / name).read_text(encoding="utf-8")
    return yaml.safe_load(re.search(r"```yaml\n(.*?)```", text, re.DOTALL).group(1))


_ROWS = _yaml("board.md")
ROWS = tuple(r["block"] for r in _ROWS)
"""The board's block names, in the record's order (a block named twice shows here)."""

BOARD = MappingProxyType(
    {r["block"]: Entry(r["classification"], r["kind"], r["tier"]) for r in _ROWS}
)
"""Block name to its classification, kind and tier."""

_B = _yaml("boundaries.md")
ITEMS = tuple(i for key in ("items", "closed_loop", "fa1_surface") for i in _B[key])
"""Every row of the boundaries' yaml: item, kind (block, port or store) and boundary."""

BOUNDARY = MappingProxyType({i["item"]: i["boundary"] for i in ITEMS})
"""Item (a block, a port as ``block.port``, or a store) to its boundary."""
