"""The waiver ledger over a records store: an adapter from the Waiver kind to WP5c's `WaiverLedger`.

Structural: it imports nothing from `byoo.tiers`. The caller gives the class whose instances the ledger
returns (`waiver_type(constraint, subject, justification, by, at, expires)`), and a waiver given to it needs
`constraint`, `subject`, `justification`, `by`, `at`, `expires` and `id`. The field map is `record or scope`
= `subject`, `person` = `by`, `time given` = `at`, `expiry` = `expires`.

The record id of the store and the `id` a waiver reports are both functions of the waiver's content plus actor
and time; they are two names for one record, and `append` returns the waiver's own, as the interface says.

Order. The ledger lists by `(at, id)` with the waiver's own `id` (the one `append` returns), as the contract
suite states since WP5c-F3. That is a function of the records' content: the same in every clone and after a
restart, whatever order the records were appended in and whatever times the files carry. The store itself
lists by `(at, record id)`; the two agree on `at` and can differ only among records of one instant, because the
two ids are different hashes (see `docs/records-store.md`). That is observable: `apply_waivers` takes the
latest waiver by `max` over the ledger's order, so among waivers of one instant it names the first listed, the
lowest waiver id, in every clone; a reader taking the last of `store.records()` could name another. Which
waiver counts is the ledger's answer (by waiver id); the store's listing is by record id; both are the same in
every clone.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Any

from byoo.records.kinds import Record, Refused, normalise_instant
from byoo.records.store import RecordStore
from byoo.shown import shown_name, shown_repr


class RecordLedger:
    def __init__(self, store: RecordStore, waiver_type: Callable[..., Any]):
        self.store = store
        self._make = waiver_type

    def append(self, waiver: Any) -> str:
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
                    f"{shown_repr(value)}",
                    f"Waiver field `{shown_name(name)}`",
                    "an instant in the UTC +00:00 form, to the second",
                )
        self.store.append("Waiver", **fields)
        return waiver.id

    def query(self, constraint: str | None = None, subject: str | None = None) -> tuple[Any, ...]:
        return tuple(
            w
            for w in self.records()
            if (constraint is None or w.constraint == constraint)
            and (subject is None or w.subject == subject)
        )

    def records(self) -> tuple[Any, ...]:
        """Every waiver, by `(at, the waiver's own id)`. A Waiver record with no person (`by`) is not a ledger entry."""
        made = (self._waiver(r) for r in self.store.records() if r.kind == "Waiver" and r.get("by"))
        return tuple(sorted(made, key=lambda w: (w.at, w.id)))

    def __iter__(self) -> Iterator[Any]:
        return iter(self.records())

    def _waiver(self, record: Record) -> Any:
        return self._make(
            record["constraint"],
            record["subject"],
            record["justification"],
            record["by"],
            record["at"],
            record.get("expires"),
        )
