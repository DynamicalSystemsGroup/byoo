"""The reference measure of the bounded-text tests: how many UTF-8 bytes a value takes written as compact JSON
without ASCII escapes (`json.dumps(..., ensure_ascii=False, separators=(",", ":"))`, a lone surrogate counted as its
six-byte escape), written independently of `byoo.shown` so that a wrong charge there is caught here.

A dataclass is written as the mapping of its fields; a set as a list; an enum member as its value if it is a text
as its digits if it is an int and as an eight-byte atom otherwise; any other object as an eight-byte atom (the base never inspects it: the
surface shows its type's name). Used by the accounting tests and the property test.
"""

from __future__ import annotations

import dataclasses
import enum
import json
from typing import Any


def text_size(s: str) -> int:
    raw = json.dumps(s, ensure_ascii=False)
    lone = sum(1 for ch in s if 0xD800 <= ord(ch) <= 0xDFFF)
    return len(raw.encode("utf-8", "surrogatepass")) + 3 * lone


def value_size(x: Any, depth: int = 0) -> int:
    t = type(x)
    assert depth < 400
    if x is None:
        return 4
    if t is bool:
        return 4 if x else 5
    if isinstance(x, enum.Enum):
        if isinstance(x, str):
            return text_size(str.__getitem__(x, slice(None)))
        return len(int.__repr__(x)) if isinstance(x, int) else 8
    if isinstance(x, str):
        return text_size(str.__getitem__(x, slice(None)))
    if isinstance(x, int):
        return len(str(int.__add__(x, 0)))
    if isinstance(x, float):
        return len(json.dumps(float.__mul__(x, 1.0)))
    if isinstance(x, dict):
        pairs = [value_size(k, depth + 1) + 1 + value_size(v, depth + 1) for k, v in dict.items(x)]
        return 2 + sum(pairs) + max(len(pairs) - 1, 0)
    if isinstance(x, (list, tuple, set, frozenset)):
        base = next(b for b in (list, tuple, set, frozenset) if isinstance(x, b))
        items = [value_size(v, depth + 1) for v in base.__iter__(x)]
        return 2 + sum(items) + max(len(items) - 1, 0)
    if dataclasses.is_dataclass(type(x)) and not isinstance(x, type):
        fields = dataclasses.fields(type(x))
        parts = [
            text_size(f.name) + 1 + value_size(object.__getattribute__(x, f.name), depth + 1)
            for f in fields
        ]
        return 2 + sum(parts) + max(len(parts) - 1, 0)
    return 8


def nodes(x: Any, depth: int = 0) -> int:
    """Strings, other values and containers in `x` (a dict's key and value each one, a dataclass's fields one each)."""
    assert depth < 400
    if isinstance(x, dict):
        return 1 + sum(nodes(k, depth + 1) + nodes(v, depth + 1) for k, v in dict.items(x))
    if isinstance(x, (list, tuple, set, frozenset)):
        base = next(b for b in (list, tuple, set, frozenset) if isinstance(x, b))
        return 1 + sum(nodes(v, depth + 1) for v in base.__iter__(x))
    if (
        dataclasses.is_dataclass(type(x))
        and not isinstance(x, type)
        and not isinstance(x, enum.Enum)
    ):
        return 1 + sum(
            nodes(object.__getattribute__(x, f.name), depth + 1)
            for f in dataclasses.fields(type(x))
        )
    return 1


def refusal_size(r: Any) -> int:
    """The refusal's found, where, required, cause and detail, as one budget counts them (the frame of the JSON
    object around them, about a hundred bytes, is not in it)."""
    return (
        text_size(r.found)
        + text_size(r.where)
        + text_size(r.required)
        + (4 if r.cause is None else text_size(r.cause))
        + value_size(r.detail)
    )


def json_utf8(r: Any) -> int:
    """The whole refusal as the surface might write it: kind and the five parts in a JSON object, in UTF-8 bytes."""
    return refusal_size(r) + len(
        json.dumps(
            {"kind": str(r.kind), "found": 1, "where": 1, "required": 1, "cause": 1, "detail": 1},
            separators=(",", ":"),
        )
    )
