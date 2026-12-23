"""CC-6 (the derived aggregate; read-only by CC-9 / RR-67): the one aggregation the contract allows.

An item's derived status is the least advanced status of the records that assert it, in the order of the
status set the caller hands in; the item has the top status exactly when every asserting record has it; an
item no record asserts has no derived value. The value is computed on each call from the statuses given and
is stored nowhere, and this module offers no way to write it.
"""

from __future__ import annotations

from collections.abc import Iterable

from byoo.coupling.declaration import StatusSet
from byoo.coupling.kinds import read, want
from byoo.kinds_of import str_kind_text
from byoo.shown import bounded_text, shown_list, shown_repr


def derive_status(order: StatusSet, asserting: Iterable[str]) -> str | None:
    """The least advanced status of `asserting` in `order`, or None when no record asserts the item.

    A status outside `order` is refused (ValueError), with the set named."""
    want(order, StatusSet, "the order", "a status set")
    least: str | None = None
    for status in read(asserting, "asserting"):
        if status not in order:
            raise ValueError(
                bounded_text(
                    f"status {shown_repr(status)} is not in the set {shown_list(order.names, '()')}"
                )
            )
        if least is None or order.rank(status) < order.rank(least):
            least = str_kind_text(status)
    return least
