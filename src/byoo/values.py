"""The values a declaration carries, read by ``type`` alone so that no method of the author's runs (WP42, D-1).

:func:`finite` is the finiteness check every number a declaration carries goes through (ranges, a rule's coefficient
and scale, starting values), and later packages reuse it (C-B2.4). ``math.isfinite(10**400)`` raises
``OverflowError`` (base defect 34), so an ``int``'s bit length is read first and its conversion guarded. The module
imports only the standard library, so any part may import it.
"""

from __future__ import annotations

import math

__all__ = ["comparable", "finite", "is_name"]

_FLOAT_BITS = 1024
"""An ``int`` of more bits than this is past float range; one of this many may still round past it."""


def finite(value: object) -> bool:
    """Whether `value` is exactly an ``int`` within float range or a finite ``float``; never raises.

    ``False`` for an ``int`` past float range, an infinity, NaN, a ``bool``, a subclass and any other kind.
    """
    kind = type(value)
    if kind is int:
        if int.bit_length(value) > _FLOAT_BITS:  # read before any conversion
            return False
        try:
            return math.isfinite(value)
        except OverflowError:  # an int of 1024 bits that rounds past the largest float
            return False
    return kind is float and math.isfinite(value)


def is_name(value: object) -> bool:
    """Whether `value` is a declared name: exactly a ``str`` (no subclass, whose methods the author may change), not
    empty."""
    return type(value) is str and value != ""


def comparable(value: object) -> bool:
    """Whether `value` is a comparable version: exactly an ``int``, or a non-empty ``tuple`` of exact ``int``
    (C-P1.6; default 15). A text, a float, a ``bool`` and a list are not comparable."""
    if type(value) is int:
        return True
    return type(value) is tuple and len(value) > 0 and all(type(part) is int for part in value)
