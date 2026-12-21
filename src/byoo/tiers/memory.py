"""The in-memory stand-in for the waiver ledger (PC-29, CC-10). Holds records in a list; writes nothing.

Records list by `(at, id)`, a function of content, whatever the order they were appended in.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator

from byoo.tiers.waiver import Waiver


def _by_content(w: Waiver) -> tuple[str, str]:
    return (w.at, w.id)


class InMemoryLedger:
    def __init__(self, records: Iterable[Waiver] = ()):
        self._records: list[Waiver] = []
        self._ids: set[str] = set()
        for w in records:
            self.append(w)

    def append(self, waiver: Waiver) -> str:
        wid = waiver.id
        if wid not in self._ids:
            self._ids.add(wid)
            self._records.append(waiver)
            self._records.sort(key=_by_content)
        return wid

    def query(
        self, constraint: str | None = None, subject: str | None = None
    ) -> tuple[Waiver, ...]:
        return tuple(
            w
            for w in self._records
            if (constraint is None or w.constraint == constraint)
            and (subject is None or w.subject == subject)
        )

    def records(self) -> tuple[Waiver, ...]:
        return tuple(self._records)

    def __iter__(self) -> Iterator[Waiver]:
        return iter(self.records())
