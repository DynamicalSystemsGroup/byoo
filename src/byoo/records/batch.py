"""An all-or-nothing append of several records to one store (PC-31's atomic apply, over WP5d's store).

`append_together(store, records)` appends each record in order, as `RecordStore.append_record` does (each
checked against the store and the records appended before it, so a record may name one appended earlier in
the same call). If any append fails, the files this call wrote are taken away again before the failure is
raised, so the store holds what it held before. Only files this call created are taken away: a record that
was already held is left alone, and no record that was ever held is edited or removed. A reader in another
process between two writes of one call could see part of it; the store's own reads in this process cannot.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from byoo.records.kinds import Record, build, holds
from byoo.records.store import SUFFIX, RecordStore


def append_together(store: RecordStore, records: Sequence[Record]) -> tuple[Record, ...]:
    """Append every record or none; returns the records as held."""
    written: list[Path] = []
    out: list[Record] = []
    try:
        for record in records:
            made = build(store.declaration.registry, record.kind, record.fields)
            path = store.directory / f"{made.id}{SUFFIX}"
            fresh = not holds(Path.exists, path)
            out.append(store.append_record(record))
            if fresh and holds(Path.exists, path):
                written.append(path)
    except BaseException:
        for path in reversed(written):
            path.unlink(missing_ok=True)
        raise
    return tuple(out)


__all__ = ["append_together"]
