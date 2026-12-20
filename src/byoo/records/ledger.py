"""The waiver ledger over a records store: an adapter from the Waiver kind to WP5c's `WaiverLedger`.

Structural: it imports nothing from `byoo.tiers`. The caller gives the class whose instances the ledger
returns (`waiver_type(constraint, subject, justification, by, at, expires)`), and a waiver given to it needs
`constraint`, `subject`, `justification`, `by`, `at`, `expires` and `id`. The field map is `record or scope`
= `subject`, `person` = `by`, `time given` = `at`, `expiry` = `expires`.

The record id of the store and the `id` a waiver reports are both functions of the waiver's content plus actor
and time; they are two names for one record, and `append` returns the waiver's own, as the interface says.

Order. Records held when the ledger first sees them are listed by `(at, id)`, the store's own order, the
same in every clone (a file's time is local and plays no part). A record this ledger appends is listed after
those it already lists, in the order appended. The order of appends is not kept in the store, so a ledger
opened afresh on the same files lists records of one instant by id, not in the order they were appended. A
caller that needs the order across a restart keeps `listing()` (the ids, in the order listed) and gives it
back as `order`. The contract suite needs exactly that and no more: `test_records_iterate_in_append_order`
(instants 3, 1, 2 appended to one ledger come back 3, 1, 2) holds in-process; the reopen test
(two same-instant records, appended, reopened) holds only through `order`.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Sequence
from typing import Any

from byoo.records.kinds import Record, Refused, normalise_instant
from byoo.records.store import RecordStore


class RecordLedger:
    def __init__(
        self,
        store: RecordStore,
        waiver_type: Callable[..., Any],
        order: Sequence[str] = (),
    ):
        self.store = store
        self._make = waiver_type
        self._order: list[str] = list(order)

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

    def listing(self) -> tuple[str, ...]:
        """The record ids in the order this ledger lists them (to give back as `order` after a restart)."""
        self._sync()
        return tuple(self._order)

    def __iter__(self) -> Iterator[Any]:
        return iter(self.records())

    def _sync(self) -> dict[str, Record]:
        held = {r.id: r for r in self.store.records() if r.kind == "Waiver" and r.get("by")}
        listed = set(self._order)
        new = [i for i in held if i not in listed]
        new.sort(key=lambda i: (held[i]["at"], i))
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
