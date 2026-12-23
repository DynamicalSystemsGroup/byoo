"""CC-6 (the derived aggregate; read-only by CC-9 / RR-67): the one aggregation the contract allows.

An item's derived status is the least advanced status of the records that assert it, in the order of the
status set the caller hands in; the item has the top status exactly when every asserting record has it; an
item no record asserts has no derived value. The value is computed on each call from the statuses given and
is stored nowhere, and this module offers no way to write it.
"""

from __future__ import annotations

from collections.abc import Iterable

from byoo.coupling.declaration import StatusSet
from byoo.coupling.kinds import refused
from byoo.shown import bounded_text, shown_list, shown_repr


def derive_status(order: StatusSet, asserting: Iterable[str]) -> str | None:
    """The least advanced status of `asserting` in `order`, or None when no record asserts the item.

    A status outside `order` is refused (ValueError), with the set named."""
    least: str | None = None
    try:
        statuses = iter(asserting)
    except TypeError as error:
        raise refused(error, "asserting", asserting, "which is not an iterable") from None
    for status in statuses:
        try:
            outside = status not in order
        except TypeError as error:
            raise refused(error, "the order", order, "which is not a status set") from None
        if outside:
            try:
                names = order.names
            except AttributeError as error:
                raise refused(error, "the order", order, "which is not a status set") from None
            raise ValueError(
                bounded_text(
                    f"status {shown_repr(status)} is not in the set {shown_list(names, '()')}"
                )
            )
        try:
            if least is None or order.rank(status) < order.rank(least):
                least = status
        except (AttributeError, TypeError) as error:
            raise refused(error, "the order", order, "which is not a status set") from None
    return least
