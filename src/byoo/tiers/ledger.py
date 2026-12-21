"""The waiver ledger interface (WP5c R-14): the four capabilities and no others.

Elements held: the append-only record of a waiver (PC-29), which a ledger never edits or removes, and the
store behind the report filter that is not a coupling (CC-10).

1. append one record, whole (idempotent for a record with the same id);
2. query by constraint and by record or scope;
3. iterate in `(at, id)` order, a function of content that does not depend on append history;
4. round trip: what is read back equals what was appended, field for field, across a restart.

There is no call that edits or removes a record. A store (WP5d's, the in-memory stand-in) satisfies this
and passes `tests/tiers/ledger_contract.py`. The store does not read a clock and checks no permission.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Protocol, runtime_checkable

if TYPE_CHECKING:
    from byoo.tiers.waiver import Waiver


@runtime_checkable
class WaiverLedger(Protocol):
    def append(self, waiver: Waiver) -> str:
        """Add the record and return its id. A record whose id is already held is not added again."""
        ...

    def query(
        self, constraint: str | None = None, subject: str | None = None
    ) -> tuple[Waiver, ...]:
        """The records matching each argument given, in `(at, id)` order."""
        ...

    def records(self) -> tuple[Waiver, ...]:
        """Every record, in `(at, id)` order."""
        ...

    def __iter__(self) -> Iterator[Waiver]: ...
