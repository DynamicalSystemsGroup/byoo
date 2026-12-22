"""The canonical plain copy of a content or a parameter: the one form everything after the step's boundary reads.

`canonical(value, params=...)` rebuilds `value` from builtin values only, or raises `Uncopyable` saying what it
found. It dispatches on the exact type (`type(x)`, never `x.__class__`), and reads a subclass of a plain kind
through the base type's own C-level operations (`str.__str__`, `int.__int__`, `float.__float__`,
`bytes.__bytes__`, `list.__iter__`, `tuple.__iter__`, `set.__iter__`, `frozenset.__iter__`, `dict.items`), so no
method a subclass defines is ever called: a subclass lands as its base kind. The walk is iterative (an explicit
stack), and its bounds are enforced while copying:

- a content is none, a truth value, an integer, a float, a text, bytes, or a list, tuple, set, frozenset or
  dict of these (a dict's keys of any of these kinds, themselves copied the same way); a parameter is the same
  without bytes, sets and frozensets, and a dict's keys are texts (parameters are kept as canonical JSON, SN-15);
- containers nest at most `CONTENT_DEPTH` (200) deep, and no container holds itself;
- an integer of a content has at most `INT_BITS` (14284) bits, about 4300 decimal digits; an integer of a
  parameter at most `PARAM_INT_BITS` (2126) bits, at most 640 decimal digits, which canonical JSON writes and
  reads under any setting of the interpreter's digit limit (whose smallest setting is 640);
- a dict whose keys, or a set whose elements, become equal once copied is refused (the copy would lose one);
- a NaN in a dict key or a set element is refused: NaN is not equal to itself, so two NaN keys are two keys in
  memory, while JSON reads every NaN back as one value and the records port would give back one key;
- a mapping that is not a `dict` is refused (its own methods would have to be called): pass a dict.

Anything else (another kind, a plain `Enum` or `Flag` member, a generator, a cycle, a value too deep or too
long, or any error raised while copying) is `Uncopyable`; the step refuses it with `DECLARATION_UNMET`.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

CONTENT_DEPTH = 200
"""How deeply a content or a parameter may nest containers (a list, tuple, set, frozenset or dict counts one)."""
INT_BITS = 14284
"""The most bits an integer of a content may have (`abs(n).bit_length()`; about 4300 decimal digits)."""
PARAM_INT_BITS = 2126
"""The most bits an integer of a parameter may have: at most 640 decimal digits (canonical JSON, any limit)."""

HOLDS_ITSELF = "a value that holds itself"
TOO_DEEP = f"a value nested too deeply (more than {CONTENT_DEPTH} levels)"
TOO_LONG = "a number too long to write as text"
KEY_NOT_TEXT = "a mapping with a key that is not a text"
KEYS_COLLIDE = "a mapping whose keys are equal once copied"
ELEMENTS_COLLIDE = "a set whose elements are equal once copied"
UNHASHABLE = "a set element or mapping key that holds a list or dict"
RAISED = "a value that raised an error when read"
NAN_KEY = "a NaN in a mapping key or a set element (it does not read back as itself)"

_NAME = type.__dict__["__name__"]


class Uncopyable(Exception):
    def __init__(self, found: str):
        super().__init__(found)
        self.found = found


def _kind_name(t: type) -> str:
    try:
        return str.__str__(_NAME.__get__(t, type))
    except Exception:  # noqa: BLE001
        return "an unnamed kind"


_LIST, _TUPLE, _SET, _FROZENSET, _DICT = range(5)


def canonical(value: Any, *, params: bool = False) -> Any:
    """The canonical plain copy of `value` (see the module), or `Uncopyable`."""
    try:
        return _copy(value, params)
    except Uncopyable:
        raise
    except Exception:  # noqa: BLE001 (any failure while copying is a value that cannot be copied)
        raise Uncopyable(RAISED) from None


def _copy(root: Any, params: bool) -> Any:
    bits = PARAM_INT_BITS if params else INT_BITS
    holder: list[Any] = [None]
    path: set[int] = set()
    # a visit: (False, value, depth, sink, index); a build: (True, (shape, items, id), depth, sink, index)
    stack: list[tuple[bool, Any, int, list[Any], int]] = [(False, root, 1, holder, 0)]
    while stack:
        build, value, depth, sink, index = stack.pop()
        if build:
            shape, items, ident = value
            path.discard(ident)
            sink[index] = _built(shape, items, params)
            continue
        t = type(value)
        if value is None or t is bool:
            sink[index] = value
            continue
        if issubclass(t, int):
            n = value if t is int else int.__int__(value)
            if n.bit_length() > bits:
                raise Uncopyable(TOO_LONG)
            sink[index] = n
            continue
        if issubclass(t, float):
            sink[index] = value if t is float else float.__float__(value)
            continue
        if issubclass(t, str):
            sink[index] = value if t is str else str.__str__(value)
            continue
        if not params and issubclass(t, bytes):
            sink[index] = value if t is bytes else bytes.__bytes__(value)
            continue
        if issubclass(t, dict):
            shape = _DICT
            elements = [x for pair in dict.items(value) for x in pair]
        elif issubclass(t, list):
            shape, elements = _LIST, list(list.__iter__(value))
        elif issubclass(t, tuple):
            shape, elements = _TUPLE, list(tuple.__iter__(value))
        elif not params and issubclass(t, frozenset):
            shape, elements = _FROZENSET, list(frozenset.__iter__(value))
        elif not params and issubclass(t, set):
            shape, elements = _SET, list(set.__iter__(value))
        elif issubclass(t, Mapping):
            raise Uncopyable(f"a mapping that is not a dict (kind {_kind_name(t)}): pass a dict")
        else:
            raise Uncopyable(f"a value of kind {_kind_name(t)}")
        ident = id(value)
        if ident in path:
            raise Uncopyable(HOLDS_ITSELF)
        if depth > CONTENT_DEPTH:
            raise Uncopyable(TOO_DEEP)
        path.add(ident)
        items: list[Any] = [None] * len(elements)
        stack.append((True, (shape, items, ident), depth, sink, index))
        for i in range(len(elements) - 1, -1, -1):
            stack.append((False, elements[i], depth + 1, items, i))
    return holder[0]


def _built(shape: int, items: list[Any], params: bool) -> Any:
    """A container of copied items (exact builtins only, so hashing and comparing them is safe)."""
    if shape == _LIST:
        return items
    if shape == _TUPLE:
        return tuple(items)
    try:
        if shape == _DICT:
            keys = items[0::2]
            if any(_holds_nan(k) for k in keys):
                raise Uncopyable(NAN_KEY)
            if params and any(type(k) is not str for k in keys):
                raise Uncopyable(KEY_NOT_TEXT)
            out = dict(zip(keys, items[1::2], strict=True))
            if len(out) != len(keys):
                raise Uncopyable(KEYS_COLLIDE)
            return out
        if any(_holds_nan(x) for x in items):
            raise Uncopyable(NAN_KEY)
        made = frozenset(items) if shape == _FROZENSET else set(items)
    except TypeError:
        raise Uncopyable(UNHASHABLE) from None
    if len(made) != len(items):
        raise Uncopyable(ELEMENTS_COLLIDE)
    return made


def _holds_nan(value: Any) -> bool:
    """Whether a copied key or element is, or holds, a NaN (a key is a scalar, a tuple or a frozenset)."""
    stack = [value]
    while stack:
        x = stack.pop()
        t = type(x)
        if t is float and math.isnan(x):
            return True
        if t is tuple or t is frozenset:
            stack.extend(x)
    return False


__all__ = ["CONTENT_DEPTH", "INT_BITS", "PARAM_INT_BITS", "Uncopyable", "canonical"]
