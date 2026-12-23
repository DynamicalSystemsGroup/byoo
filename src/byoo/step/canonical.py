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
- a mapping that is not a `dict` is refused (its own methods would have to be called): pass a dict;
- a part held in several places (one list in many places: a DAG) is copied once, by identity, and the copy keeps
  the sharing; the walk answers as the walk of every place would (the same copy, the same first problem in the
  same order), a part met again deeper than it was first met being read at the depth it is met at (its height
  is kept), and a cycle through a shared part being a cycle. Everything after the boundary reads the copy as a
  tree (the canonical JSON of the parameters, the tagged JSON of a landed content, the equality of records, the
  hash of a key), which no copy can make linear, so a value whose tree holds more than `SHARING_EXTRA` (100000)
  values beyond those it holds once is refused, after the walk found no other problem; a value with no part held
  twice is never refused for its size.

Anything else (another kind, a plain `Enum` or `Flag` member, a generator, a cycle, a value too deep or too
long, or any error raised while copying) is `Uncopyable`; the step refuses it with `DECLARATION_UNMET`.
"""

from __future__ import annotations

import enum
import math
from collections.abc import Mapping
from typing import Any

from byoo.process.refusal import shown_name

CONTENT_DEPTH = 200
"""How deeply a content or a parameter may nest containers (a list, tuple, set, frozenset or dict counts one)."""
INT_BITS = 14284
"""The most bits an integer of a content may have (`abs(n).bit_length()`; about 4300 decimal digits)."""
PARAM_INT_BITS = 2126
"""The most bits an integer of a parameter may have: at most 640 decimal digits (canonical JSON, any limit)."""

SHARING_EXTRA = 100_000
"""The most values a value's tree may hold beyond those it holds once (parts held in several places)."""

HOLDS_ITSELF = "a value that holds itself"
TOO_DEEP = f"a value nested too deeply (more than {CONTENT_DEPTH} levels)"
TOO_LONG = "a number too long to write as text"
KEY_NOT_TEXT = "a mapping with a key that is not a text"
KEYS_COLLIDE = "a mapping whose keys are equal once copied"
ELEMENTS_COLLIDE = "a set whose elements are equal once copied"
UNHASHABLE = "a set element or mapping key that holds a list or dict"
SHARING_TOO_WIDE = (
    f"a value with parts held in several places, whose copy would hold more than {SHARING_EXTRA} values "
    "beyond those it holds once"
)
RAISED = "a value that raised an error when read"
NAN_KEY = "a NaN in a mapping key or a set element (it does not read back as itself)"

_NAME = type.__dict__["__name__"]


class Uncopyable(Exception):
    """`found` says what cannot be copied; when `names_field` is set, the refusal puts the field's name first."""

    def __init__(self, found: str, *, names_field: bool = False):
        super().__init__(found)
        self.found = found
        self.names_field = names_field

    def found_at(self, field: str) -> str:
        """The refusal's text for a value given in `field` (e.g. "attachment `note`")."""
        return f"{field}: {self.found}" if self.names_field else self.found


KIND_NAME_LENGTH = 80


def _kind_name(t: type) -> str:
    """The kind's own name, read through `type` (no method of the kind runs), at most 80 characters shown."""
    try:
        name = str.__str__(_NAME.__get__(t, type))
    except Exception:  # noqa: BLE001
        return "an unnamed kind"
    return name if len(name) <= KIND_NAME_LENGTH else name[:KIND_NAME_LENGTH] + "..."


_LIST, _TUPLE, _SET, _FROZENSET, _DICT = range(5)


class Budget:
    """What the copies of one request hold beyond those they hold once, summed over its canonical calls."""

    def __init__(self) -> None:
        self.extra = 0
        self.hashed = 0

    @property
    def over(self) -> bool:
        return False


def canonical(value: Any, *, params: bool = False, budget: Budget | None = None) -> Any:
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
    # a container met again is not walked again: its copy, its height (the levels it nests, itself one) and its
    # places (the values its copy holds when every place is counted) are kept by identity, with the container
    # itself (so that its identity stays its own)
    done: dict[int, tuple[Any, int, int, Any]] = {}
    once = 1  # the values the value holds once: the root, and each element of each container copied
    wide = False
    kept: list[tuple[int, int, int]] = []  # the root's (index, height, places)
    # a visit: (False, value, depth, sink, subs, index); a build: (True, (shape, items, subs, id, value), ...)
    # where `subs` collects (index, height, places) of the containers an element list holds
    stack: list[tuple[bool, Any, int, list[Any], list[tuple[int, int, int]], int]] = [
        (False, root, 1, holder, kept, 0)
    ]
    while stack:
        build, value, depth, sink, subs, index = stack.pop()
        if build:
            shape, items, own, ident, original = value
            path.discard(ident)
            try:
                built = _built(shape, items, own, params)
            except _TooWide:
                wide, built = True, _PLACEHOLDER[shape]
            height = 1 + max((h for _, h, _ in own), default=0)
            places = len(items) + 1 + sum(p - 1 for _, _, p in own)
            done[ident] = (built, height, places, original)
            once += len(items)
            sink[index] = built
            subs.append((index, height, places))
            continue
        t = type(value)
        if value is None or t is bool:
            sink[index] = value
            continue
        scalar = _scalar_base(t, params)
        if scalar is not None:
            plain = value if t is scalar else _scalar_subclass(value, t, scalar)
            if scalar is int and plain.bit_length() > bits:
                raise Uncopyable(TOO_LONG)
            sink[index] = plain
            continue
        ident = id(value)
        if ident in path:  # (the kind of a container on the path has been read)
            raise Uncopyable(HOLDS_ITSELF)
        met = done.get(ident)
        if met is not None:
            built, height, places, _ = met
            if depth + height - 1 > CONTENT_DEPTH:  # the bound is read where the part is met
                raise Uncopyable(TOO_DEEP)
            sink[index] = built
            subs.append((index, height, places))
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
        if depth > CONTENT_DEPTH:
            raise Uncopyable(TOO_DEEP)
        path.add(ident)
        items: list[Any] = [None] * len(elements)
        own: list[tuple[int, int, int]] = []
        stack.append((True, (shape, items, own, ident, value), depth, sink, subs, index))
        for i in range(len(elements) - 1, -1, -1):
            stack.append((False, elements[i], depth + 1, items, own, i))
    if wide or (kept and kept[0][2] - once > SHARING_EXTRA):
        raise Uncopyable(SHARING_TOO_WIDE)
    return holder[0]


_SCALARS: tuple[tuple[type, Any], ...] = (
    (int, int.__int__),
    (float, float.__float__),
    (str, str.__str__),
    (bytes, bytes.__bytes__),
)
_ENUM_READ = dict(_SCALARS)


def _scalar_base(t: type, params: bool) -> type | None:
    """The plain scalar kind `t` is or derives from (bytes only in a content), else None."""
    for base, _ in _SCALARS:
        if issubclass(t, base) and not (params and base is bytes):
            return base
    return None


def kind_name(t: type) -> str:
    """A kind's own name, read through `type` (no method of the kind runs), at most 80 characters shown."""
    return _kind_name(t)


def _article(base: type) -> str:
    return "an" if _kind_name(base)[:1] in "aeiou" else "a"


def scalar_subclass_refusal(t: type, base: type) -> str | None:
    """For a proper subclass `t` of the plain scalar kind `base` (at any level: a name, a value, a nested element,
    a key, a parameter), the refusal's text without the field; None only for an `IntEnum` or `StrEnum` member,
    which lands as its base value. Such a subclass can carry what its base kind cannot hold (an rdflib `Literal`
    carries a language and a datatype), so it is refused rather than read as its base. No method of `t` runs."""
    if issubclass(t, enum.IntEnum | enum.StrEnum):
        return None
    return (
        f"{_article(base)} {_kind_name(base)} subclass (kind {_kind_name(t)}): pass the plain value and encode a "
        "term's language and datatype explicitly"
    )


def _scalar_subclass(value: Any, t: type, base: type) -> Any:
    refused = scalar_subclass_refusal(t, base)
    if refused is not None:
        raise Uncopyable(refused, names_field=True)
    return _ENUM_READ[base](value)  # an IntEnum or StrEnum member, read through its base type


class _TooWide(Exception):
    """What `_built` raises for keys or elements whose hashing would read too many places."""


_PLACEHOLDER = {_DICT: {}, _SET: set(), _FROZENSET: frozenset()}
"""What stands for a mapping or a set whose keys or elements are too wide to hash: the walk goes on, so that a
problem found later in the walk of every place is still the first one, and the value is refused at its end."""


def _built(shape: int, items: list[Any], subs: list[tuple[int, int, int]], params: bool) -> Any:
    """A container of copied items (exact builtins only, so hashing and comparing them is safe). `subs` are the
    (index, height, places) of the containers among the items."""
    if shape == _LIST:
        return items
    if shape == _TUPLE:
        return tuple(items)
    try:
        if shape == _DICT:
            keys = items[0::2]
            if _holds_nan(keys):
                raise Uncopyable(NAN_KEY)
            if params and any(type(k) is not str for k in keys):
                raise Uncopyable(KEY_NOT_TEXT)
            _check_hash_load(items, subs, 2)
            out = dict(zip(keys, items[1::2], strict=True))
            if len(out) != len(keys):
                raise Uncopyable(KEYS_COLLIDE)
            return out
        if _holds_nan(items):
            raise Uncopyable(NAN_KEY)
        _check_hash_load(items, subs, 1)
        made = frozenset(items) if shape == _FROZENSET else set(items)
    except TypeError:
        raise Uncopyable(UNHASHABLE) from None
    if len(made) != len(items):
        raise Uncopyable(ELEMENTS_COLLIDE)
    return made


def _check_hash_load(items: list[Any], subs: list[tuple[int, int, int]], step: int) -> None:
    """Hashing a key or an element reads every place of it, as the tree it is; refuse (`_TooWide`) the ones whose
    places are more than `SHARING_EXTRA` beyond those they hold once, taken together. The walk of what they hold
    is made only when their places are that many."""
    hashed = [(i, p) for i, _, p in subs if i % step == 0]
    total = sum(p for _, p in hashed)
    if total <= SHARING_EXTRA:
        return
    once = len(hashed)
    seen: set[int] = set()
    stack = [items[i] for i, _ in hashed]
    while stack:
        x = stack.pop()
        if id(x) in seen:
            continue
        seen.add(id(x))
        once += 2 * len(x) if type(x) is dict else len(x)
        stack.extend(_containers_in(x))
    if total - once > SHARING_EXTRA:
        raise _TooWide


def _containers_in(x: Any) -> list[Any]:
    parts = [y for kv in x.items() for y in kv] if type(x) is dict else list(x)
    return [y for y in parts if type(y) in _CONTAINERS]


_CONTAINERS = (list, tuple, set, frozenset, dict)


def _holds_nan(values: list[Any]) -> bool:
    """Whether a copied key or element is, or holds, a NaN (a key is a scalar, a tuple or a frozenset); each
    tuple or frozenset held in several places is read once."""
    stack = list(values)
    seen: set[int] = set()
    while stack:
        x = stack.pop()
        t = type(x)
        if t is float and math.isnan(x):
            return True
        if (t is tuple or t is frozenset) and id(x) not in seen:
            seen.add(id(x))
            stack.extend(x)
    return False


__all__ = [
    "CONTENT_DEPTH",
    "INT_BITS",
    "KEYS_COLLIDE",
    "PARAM_INT_BITS",
    "Uncopyable",
    "canonical",
    "kind_name",
    "scalar_subclass_refusal",
    "shown_name",
]
