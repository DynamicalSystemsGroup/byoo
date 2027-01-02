"""The values a declaration carries, read by ``type`` alone so that no method of the author's runs (WP42, D-1).

:func:`finite` is the finiteness check every number a declaration carries goes through (ranges, a rule's coefficient
and scale, starting values), and later packages reuse it (C-B2.4). ``math.isfinite(10**400)`` raises
``OverflowError`` (base defect 34), so the conversion is guarded. The module
imports only the standard library, so any part may import it.
"""

from __future__ import annotations

import math

__all__ = ["comparable", "finite", "is_name"]


def finite(value: object) -> bool:
    """Whether `value` is exactly an ``int`` within float range or a finite ``float``; never raises.

    ``False`` for an ``int`` past float range, an infinity, NaN, a ``bool``, a subclass and any other kind.
    """
    kind = type(value)
    if kind is int:
        try:
            return math.isfinite(value)
        except OverflowError:  # an int past float range: not finite (firm3's ``_amount``)
            return False
    return kind is float and math.isfinite(value)


def is_name(value: object) -> bool:
    """Whether `value` is a declared name: exactly a ``str`` (no subclass, whose methods the author may change), not
    empty."""
    return type(value) is str and value != ""


def comparable(value: object) -> bool:
    """Whether `value` is a comparable version: exactly an ``int``, or a non-empty ``tuple`` of exact ``int``
    (C-P1.6; default 15), each 64-bit signed (the ACE). A text, a float, a ``bool`` and a list are not."""
    parts = value if type(value) is tuple else (value,)
    return len(parts) > 0 and all(type(p) is int and -(2**63) <= p < 2**63 for p in parts)
