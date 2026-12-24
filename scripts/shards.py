"""The test shards: the one list that the sharded gate (scripts/gate-shards.sh) and CI read.

Stub: the selections are not yet written.
"""

from __future__ import annotations

SHARDS: dict[str, dict[str, list[str]]] = {}


def names(table=SHARDS) -> list[str]:
    return []


def args(name: str, table=SHARDS) -> list[str]:
    return []


def test_files(root) -> list[str]:
    return []


def check(root, table=SHARDS) -> list[str]:
    return ["not written"]


def coverage(root, table=SHARDS, omit=()) -> tuple[bool, list[str]]:
    return True, []
