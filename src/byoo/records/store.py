"""The append-only store, one file per record (stub)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from byoo.records.kinds import Declaration, Record


class RecordStore:
    def __init__(self, directory: Path, declaration: Declaration | None = None, **kwargs):
        raise NotImplementedError

    def append(self, kind: str, /, **fields) -> Record:
        raise NotImplementedError

    def records(self) -> tuple[Record, ...]:
        raise NotImplementedError

    def __iter__(self) -> Iterator[Record]:
        raise NotImplementedError
