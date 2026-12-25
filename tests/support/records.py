"""The expected whole sets of a record's ids, read from the record itself (not a test module).

Stub: gives no ids yet.
"""

from __future__ import annotations

from pathlib import Path


def declared_ids(path: Path, prefix: str) -> frozenset[str]:
    return frozenset()


def table_ids(text: str, prefix: str) -> frozenset[str]:
    return frozenset()
