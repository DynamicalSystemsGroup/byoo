"""The waiver ledger over a records store: an adapter from the Waiver kind to WP5c's `WaiverLedger`.

Structural: it imports nothing from `byoo.tiers`. The caller gives the class whose instances the ledger
returns (`waiver_type(constraint, subject, justification, by, at, expires)`), and a waiver given to it needs
`constraint`, `subject`, `justification`, `by`, `at`, `expires` and `id`. The field map is `record or scope`
= `subject`, `person` = `by`, `time given` = `at`, `expiry` = `expires`.

The record id of the store and the `id` a waiver reports are both functions of the waiver's content plus actor
and time; they are two names for one record, and `append` returns the waiver's own, as the interface says.

Order: records this ledger appended come in the order appended; records it finds already held come ordered by
`at`, then by when this working copy got them, then id.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Any

from byoo.records.kinds import Record, Refused, normalise_instant
from byoo.records.store import RecordStore


class RecordLedger:
    def __init__(self, store: RecordStore, waiver_type: Callable[..., Any]):
        self.store = store
        self._make = waiver_type
        self._order: list[str] = []

    def append(self, waiver: Any) -> str:
        self._sync()
        fields = {
            "constraint": waiver.constraint,
            "subject": waiver.subject,
            "justification": waiver.justification,
            "by": waiver.by,
            "at": waiver.at,
            "expires": waiver.expires,
        }
        for name in ("at", "expires"):
            value = fields[name]
            if value is not None and normalise_instant(value) != value:
                raise Refused(
                    f"{value!r}",
                    f"Waiver field `{name}`",
                    "an instant in the UTC +00:00 form, to the second",
                )
        self.store.append("Waiver", **fields)
        self._sync()
        return waiver.id

    def query(self, constraint: str | None = None, subject: str | None = None) -> tuple[Any, ...]:
        return tuple(
            w
            for w in self.records()
            if (constraint is None or w.constraint == constraint)
            and (subject is None or w.subject == subject)
        )

    def records(self) -> tuple[Any, ...]:
        held = self._sync()
        return tuple(self._waiver(held[i]) for i in self._order)

    def __iter__(self) -> Iterator[Any]:
        return iter(self.records())

    def _sync(self) -> dict[str, Record]:
        held = {r.id: r for r in self.store.records() if r.kind == "Waiver" and r.get("by")}
        new = [i for i in held if i not in set(self._order)]
        arrival = self.store.arrivals()
        new.sort(key=lambda i: (held[i]["at"], arrival.get(i, 0), i))
        self._order = [i for i in self._order if i in held] + new
        return held

    def _waiver(self, record: Record) -> Any:
        return self._make(
            record["constraint"],
            record["subject"],
            record["justification"],
            record["by"],
            record["at"],
            record.get("expires"),
        )
