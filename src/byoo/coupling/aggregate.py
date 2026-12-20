"""CC-6 (the derived aggregate; read-only by CC-9 / RR-67): the one aggregation the contract allows.

An item's derived status is the least advanced status of the records that assert it, in the order of the
status set the caller hands in; the item has the top status exactly when every asserting record has it; an
item no record asserts has no derived value. The value is computed on each call from the statuses given and
is stored nowhere, and this module offers no way to write it.
"""

from __future__ import annotations

from collections.abc import Iterable

from byoo.coupling.declaration import StatusSet


def derive_status(order: StatusSet, asserting: Iterable[str]) -> str | None:
    """The least advanced status of `asserting` in `order`, or None when no record asserts the item.

    A status outside `order` is refused (ValueError), with the set named."""
    least: str | None = None
    for status in asserting:
        if status not in order:
            raise ValueError(f"status {status!r} is not in the set {order.names!r}")
        if least is None or order.rank(status) < order.rank(least):
            least = status
    return least
