"""The bound of a refusal: `bound` limits any value a refusal or finding carries to what a person can read.

The numbers of the text and of a list's entries are `byoo.shown`'s (`TEXT_BOUND`, `ENTRIES`) and the texts are
shown as its formatter shows them; the numbers of the whole are defined here (`NODES`, `DEPTH`, `INT_BITS`,
`REFUSAL_BYTES`). This module imports `byoo.shown` and nothing else of byoo.

**What `bound` does to a value** (the detail of a refusal): a text is cut; bytes and bytearrays are ``<N> bytes``;
an int subclass, a float subclass and a str subclass become the plain value; a container (a dict, list, tuple, set
or frozenset, or a subclass of one) keeps its first `ENTRIES` entries and names the rest; a dataclass is read
through its class's fields and `object.__getattribute__` and, when a field changes, rebuilt with `object.__new__`
and `object.__setattr__` (its own `__init__`, `__post_init__` and `__getattribute__` never run); a namedtuple is
rebuilt with `tuple.__new__` (never its `_make`); a class is read through its class dictionaries, never through
its metaclass. A set or frozenset of at most `ENTRIES` entries stays as it is; a larger one keeps its least
`ENTRIES` in the formatter's order, the same whatever the hash seed. An enumeration member of an int kind is
charged by its digits, as an int is, and a huge one is shown by its bits. In a key position (a dict's key, a set's
element) only a text, a number, a truth value, none, an enum member whose class keeps the standard hash and
equality of its kind, and a tuple or frozenset of these survive; anything else is its type's name (a hostile
`__hash__` or `__eq__` never runs), and keys that come out equal are told apart (``... #2``).
Anything else is left as it is, charged 8 bytes, and never inspected. What is left out is named by a last entry
``and <N> more`` (a `_More`, a `str` the next pass recognises; so is a last entry of a list, tuple or dict that
reads exactly so, which is what a JSON round trip makes of it), so that bounding what is already bounded changes
nothing: `bound(bound(x)) == bound(x)`, and a `Refusal` rebuilt from its own fields is equal to it. A whole
refusal holds at most `REFUSAL_BYTES` (52000) UTF-8 bytes as JSON writes it (compact separators, no ASCII escapes:
a `"` or `\\` and the control characters `\\b \\f \\n \\r \\t` two bytes, any other control character and a lone
surrogate six), charged exactly (see `bound_refusal`).
"""

from __future__ import annotations

import dataclasses
import enum
import heapq
import re
from typing import Any

from byoo.shown import (
    _ALL,
    _FALLBACK,
    ENTRIES,
    TEXT_BOUND,
    TEXT_SHOWN,
    _cut,
    _digits,
    _found,
    _sort_key,
    bounded_text,
    plain_text,
    type_name,
)

NODES = 10_000
"""The most nodes (values and containers) one refusal's detail holds."""
DEPTH = 100
"""The deepest nesting one refusal's detail keeps; what is deeper is named."""
INT_BITS = 13_288
"""An int of more bits than this is shown as ``an int of <N> bits`` (it has about 4000 digits)."""
REFUSAL_BYTES = 52_000
"""What one refusal may hold in all, in UTF-8 bytes as JSON writes it (compact, without ASCII escapes), against
one budget shared in order by its found, where, required, cause and detail: never more, markers included."""
MARKER_COUNT_DIGITS = 18
"""The most digits of the count in a last entry ``and <N> more`` that is read again as the marker of what was left
out: a bound that keeps the marker's text bounded. It is harmless, because a count the bound writes is a container's
length, which memory keeps far below 10**18 (at even 8 bytes an entry, 10**18 entries would need 8 EB). Its basis is
the ACE's ruling of 24 Dec 2026, written here for the first time: it was not stated when e9126c22 brought it in."""

_STD_HASH = (enum.Enum.__dict__["__hash__"], str.__dict__["__hash__"], int.__dict__["__hash__"])
_STD_EQ = (object.__dict__["__eq__"], str.__dict__["__eq__"], int.__dict__["__eq__"])
_MARKER = re.compile(rf"and [1-9][0-9]{{0,{MARKER_COUNT_DIGITS - 1}}} more")
_ESCAPED_SHORT = frozenset('"\\\b\f\n\r\t')
_NESTED = "a value nested too deeply, or holding itself, not shown"
_NOT_SHOWN = "... (not shown)"


# ---- the exact cost of a text, as JSON writes it ----------------------------------------------------------


def _cost(ch: str) -> int:
    o = ord(ch)
    if ch in _ESCAPED_SHORT:
        return 2
    if o < 0x20:
        return 6
    if o < 0x80:
        return 1
    if o < 0x800:
        return 2
    if 0xD800 <= o <= 0xDFFF:
        return 6
    return 3 if o < 0x10000 else 4


def json_bytes(text: str) -> int:
    """The UTF-8 bytes JSON writes for the string `text` (quotes included): the unit the budget is kept in."""
    if text.isascii() and text.isprintable() and '"' not in text and "\\" not in text:
        return 2 + str.__len__(text)
    return 2 + sum(_cost(ch) for ch in str.__iter__(text))


def _fit(text: str, room: int, total: int) -> str | None:
    """`text` cut to what `room` bytes hold, as ``<head>... (first <K> shown, <N> characters)``, or None."""
    k_room = room - 2 - len(f"... (first {TEXT_BOUND} shown, {total} characters)")
    if k_room < 0:
        return _NOT_SHOWN if room >= json_bytes(_NOT_SHOWN) else None
    keep = 0
    for ch in str.__iter__(text):
        k_room -= _cost(ch)
        if k_room < 0:
            break
        keep += 1
    keep = _cut(text, keep)
    head = str.__getitem__(text, slice(0, keep))
    return f"{head}... (first {keep} shown, {total} characters)"


class _More(str):
    """The last entry of a container that was cut, ``and <N> more``; the next pass recognises it by its type."""

    __slots__ = ()

    def count(self) -> int:  # type: ignore[override]
        try:
            return int(str.__getitem__(self, slice(4, str.index(self, " more"))))
        except Exception:  # noqa: BLE001 (a marker that cannot be read counts nothing)
            return 0


class _Budget:
    """What one refusal may still hold: UTF-8 bytes of JSON and nodes, less what open containers have reserved
    for the last entry (``and <N> more``) they may yet need."""

    __slots__ = ("bytes", "nodes", "res_bytes", "res_nodes")

    def __init__(self, size: int = REFUSAL_BYTES, nodes: int = NODES) -> None:
        self.bytes = size
        self.nodes = nodes
        self.res_bytes = 0
        self.res_nodes = 0

    def room(self) -> int:
        return self.bytes - self.res_bytes

    def nodes_room(self) -> int:
        return self.nodes - self.res_nodes


class _NoRoom:
    __slots__ = ()


_NO_ROOM = _NoRoom()


def _more_text(rest: int) -> str:
    return f"and {rest} more"


def _need(rest: int, dict_: bool, after_entries: bool) -> int:
    """What the last entry ``and <rest> more`` of a container costs when there is a rest: its separator (after
    an entry), the text, and for a dict the colon and ``null``; nothing when nothing is left out."""
    if rest <= 0:
        return 0
    return (1 if after_entries else 0) + json_bytes(_more_text(rest)) + (5 if dict_ else 0)


def _bits_cost(value: int) -> int:
    try:
        return len(int.__repr__(value))
    except ValueError:
        return -(-int.bit_length(value) * 30103 // 100000) + 2


def _float_cost(value: float) -> int:
    """JSON's text of a float: `NaN`, `Infinity`, `-Infinity`, else its repr."""
    text = float.__repr__(value)
    return {"nan": 3, "inf": 8, "-inf": 9}.get(text, len(text))


def _text(value: Any, t: type, b: _Budget) -> Any:
    """A str (or subclass): the text, cut to `TEXT_BOUND` and to the room left, charged; else `_NO_ROOM`."""
    text = value if t is str else str.__getitem__(value, _ALL)
    n = str.__len__(text)
    if n > TEXT_BOUND:
        text = f"{str.__getitem__(text, slice(0, TEXT_SHOWN))}... (first {TEXT_SHOWN} shown, {n} characters)"
    size = json_bytes(text)
    if size > b.room():
        cut = _fit(
            text if n <= TEXT_BOUND else str.__getitem__(text, slice(0, TEXT_SHOWN)), b.room(), n
        )
        if cut is None:
            return _NO_ROOM
        text, size = cut, json_bytes(cut)
    if b.nodes_room() < 1:
        return _NO_ROOM
    b.bytes -= size
    b.nodes -= 1
    return value if t is str and text is value else text


def _shown_text(text: str, b: _Budget) -> Any:
    """A short text that replaces a value, charged (or `_NO_ROOM`)."""
    size = json_bytes(text)
    if size > b.room() or b.nodes_room() < 1:
        return _NO_ROOM
    b.bytes -= size
    b.nodes -= 1
    return text


def _charge(b: _Budget, size: int) -> bool:
    """Take `size` bytes and one node if they fit; else take nothing."""
    if size > b.room() or b.nodes_room() < 1:
        return False
    b.bytes -= size
    b.nodes -= 1
    return True


def _walk(value: Any, depth: int, path: frozenset[int], b: _Budget, key: bool = False) -> Any:
    t = type(value)
    if t is str:
        return _text(value, t, b)
    if depth > DEPTH and not issubclass(t, str):
        return _shown_text(_NESTED, b)
    if issubclass(t, enum.Enum):
        if key and not _hashes_plainly(t):
            return _shown_text(type_name(value), b)
        if issubclass(t, str):
            size = json_bytes(str.__getitem__(value, _ALL))
        elif issubclass(t, int):
            bits = int.bit_length(value)
            if bits > INT_BITS:
                return _shown_text(f"an int of {bits} bits", b)
            size = _bits_cost(value)
            if size > b.room():
                return _shown_text(f"an int of {_digits(value)} digits", b)
        else:
            size = 8
        return value if _charge(b, size) else _NO_ROOM
    if issubclass(t, str):
        return _text(value, t, b)
    if value is None or t is bool:
        return value if _charge(b, 4 if value is None or value is True else 5) else _NO_ROOM
    if issubclass(t, int):
        bits = int.bit_length(value)
        if bits > INT_BITS:
            return _shown_text(f"an int of {bits} bits", b)
        size = _bits_cost(value)
        if size > b.room():
            return _shown_text(f"an int of {_digits(value)} digits", b)
        if not _charge(b, size):
            return _NO_ROOM
        return value if t is int else int.__add__(value, 0)
    if issubclass(t, float):
        f = value if t is float else float.__mul__(value, 1.0)
        return f if _charge(b, _float_cost(f)) else _NO_ROOM
    if issubclass(t, bytes):
        return _shown_text(f"{bytes.__len__(value)} bytes", b)
    if issubclass(t, bytearray):
        return _shown_text(f"{bytearray.__len__(value)} bytes", b)
    if issubclass(t, memoryview):
        return _shown_text(f"{memoryview.nbytes.__get__(value)} bytes", b)
    isdict = issubclass(t, dict)
    base = next((c for c in (list, tuple, frozenset, set) if issubclass(t, c)), None)
    is_dc = (
        base is None
        and not isdict
        and type(_found(t, "__dataclass_fields__")) is dict
        and not issubclass(t, type)
    )
    if not (isdict or base is not None or is_dc):
        if key:
            return _shown_text(type_name(value), b)
        return value if _charge(b, 8) else _NO_ROOM  # left as it is, never inspected
    if id(value) in path:
        return _shown_text(_NESTED, b)
    inner = path | {id(value)}
    if is_dc:
        if key:
            return _shown_text(type_name(value), b)
        return _dataclass(value, t, depth, inner, b)
    if key and base not in (tuple, frozenset):
        return _shown_text(type_name(value), b)
    return _container(value, t, isdict, base, depth, inner, b, key)


def _hashes_plainly(t: type) -> bool:
    """Whether the enumeration `t` keeps the standard hash and equality of its kind (so that using a member as a
    key runs no method of the user's)."""
    h, e = _found(t, "__hash__"), _found(t, "__eq__")
    return any(h is x for x in _STD_HASH) and any(e is x for x in _STD_EQ)


def _dc_names(t: type) -> list[str]:
    """The names of the fields of the dataclass `t`, read from its class dictionaries as `dataclasses.fields` reads
    them but without a metaclass method (a field is what is neither a class variable nor an init-only one)."""
    held = _found(t, "__dataclass_fields__")
    return [
        object.__getattribute__(f, "name")
        for f in dict.values(held)  # type: ignore[arg-type]
        if object.__getattribute__(f, "_field_type") is dataclasses._FIELD
    ]


def _dataclass(value: Any, t: type, depth: int, path: frozenset[int], b: _Budget) -> Any:
    try:
        names = _dc_names(t)
        olds = [object.__getattribute__(value, n) for n in names]
    except Exception:  # noqa: BLE001 (a dataclass whose fields cannot be read is shown by its type's name)
        return _shown_text(type_name(value), b)
    if b.room() < 2 or b.nodes_room() < 1 + len(names):
        return _NO_ROOM
    snap = (b.bytes, b.nodes)
    b.bytes -= 2
    b.nodes -= 1
    news: list[Any] = []
    for i, old in enumerate(olds):
        b.bytes -= (
            json_bytes(names[i]) + 1 + (1 if i else 0)
        )  # the name, quoted, its colon and its comma
        new = _walk(old, depth + 1, path, b)
        if new is _NO_ROOM:
            new = _shown_text(_NOT_SHOWN, b)
        if (
            new is _NO_ROOM or b.bytes < b.res_bytes
        ):  # it does not fit, even with its fields not shown
            b.bytes, b.nodes = snap
            return _NO_ROOM
        news.append(new)
    if all(a is c for a, c in zip(olds, news, strict=True)):
        return value
    try:
        out = object.__new__(t)
        try:
            held = object.__getattribute__(value, "__dict__")
        except AttributeError:
            held = None
        if held is not None:
            dict.update(object.__getattribute__(out, "__dict__"), held)
        for name, new in zip(names, news, strict=True):
            object.__setattr__(out, name, new)
        return out
    except Exception:  # noqa: BLE001 (not rebuilt without its constructor: shown by its fields)
        return dict(zip(names, news, strict=True))


def _ordered(cls: type) -> Any:
    """The way to read a set or frozenset: in the formatter's order and at most `ENTRIES` + 1 entries (the one
    past them tells there are more), so that what is kept of a set is the same whatever the hash seed."""

    def read(value: Any) -> Any:
        n = cls.__len__(value)  # type: ignore[attr-defined]
        if n <= ENTRIES + 1:
            return iter(sorted(cls.__iter__(value), key=_sort_key))  # type: ignore[attr-defined]
        return iter(heapq.nsmallest(ENTRIES + 1, cls.__iter__(value), key=_sort_key))  # type: ignore[attr-defined]

    return read


def _left_out(item: Any, isdict: bool, last: bool, ordered: bool) -> int | None:
    """What a container's last entry says is left out of it, or None if the entry is not such a marker: our own
    `_More` anywhere, or, in a list, tuple or dict, a last entry that is exactly the text ``and <N> more`` (what
    a JSON round trip makes of one, so that bounding it again changes nothing)."""
    m = item[0] if isdict else item
    if isdict and item[1] is not None:
        return None
    if type(m) is _More:
        return m.count()
    if last and ordered and type(m) is str and _MARKER.fullmatch(m):
        return int(str.__getitem__(m, slice(4, -5)))
    return None


def _container(
    value: Any,
    t: type,
    isdict: bool,
    base: type | None,
    depth: int,
    path: frozenset[int],
    b: _Budget,
    key: bool,
) -> Any:
    cls: Any = dict if isdict else base
    n = cls.__len__(value)
    items = cls.items if isdict else (_ordered(cls) if base in (set, frozenset) else cls.__iter__)
    carried = markers = 0
    ordered = base not in (set, frozenset)
    if n <= ENTRIES + 1:  # only our own output is this small: look for its last entry
        for i, item in enumerate(items(value)):
            said = _left_out(item, isdict, i == n - 1, ordered)
            if said is not None:
                markers += 1
                carried += said
    real = n - markers
    total = real + carried
    mn = 2 if isdict else 1  # the nodes of the last entry
    # What is kept back for the last entry: after each kept entry there is room for ``and <rest> more``.
    if 2 + _need(total, isdict, False) > b.room() or b.nodes_room() < 1 + (mn if total else 0):
        return _NO_ROOM
    b.bytes -= 2
    b.nodes -= 1
    elem_key = key or base in (set, frozenset)
    out: list[Any] = []
    seen: set[Any] = set()
    changed = key and t is not cls
    taken = 0
    held = (0, 0)
    try:
        for i, item in enumerate(items(value)):
            if markers and _left_out(item, isdict, i == n - 1, ordered) is not None:
                continue
            if taken >= ENTRIES:
                break
            sep = 1 if out else 0
            nxt = (_need(total - taken - 1, isdict, True), mn if total - taken - 1 > 0 else 0)
            b.res_bytes += nxt[0] - held[0]
            b.res_nodes += nxt[1] - held[1]
            held = nxt
            if b.room() < sep + 1 or b.nodes_room() < 1:
                break
            snap = (b.bytes, b.nodes)
            b.bytes -= sep
            if isdict:
                nk = _walk(item[0], depth + 1, path, b, True)
                if nk is _NO_ROOM:
                    b.bytes, b.nodes = snap
                    break
                b.bytes -= 1
                nv = _walk(item[1], depth + 1, path, b)
                if nv is _NO_ROOM:
                    b.bytes, b.nodes = snap
                    break
                if nk in seen:
                    told = _told_apart(nk, seen)
                    extra = json_bytes(told) - _key_cost(nk)
                    if extra > b.room():
                        b.bytes, b.nodes = snap
                        break
                    b.bytes -= extra
                    nk = told
                seen.add(nk)
                out.append((nk, nv))
                changed = changed or nk is not item[0] or nv is not item[1]
            else:
                nx = _walk(item, depth + 1, path, b, elem_key)
                if nx is _NO_ROOM:
                    b.bytes, b.nodes = snap
                    break
                out.append(nx)
                changed = changed or nx is not item
            taken += 1
    finally:
        b.res_bytes -= held[0]
        b.res_nodes -= held[1]
    rest = real - taken + carried
    if not changed and rest == carried:
        return value
    if rest:
        text = _More(_more_text(rest))
        if isdict and text in seen:
            text = _More(_told_apart(text, seen))
        b.bytes -= (1 if out else 0) + json_bytes(text) + (5 if isdict else 0)
        b.nodes -= 2 if isdict else 1
        out.append((text, None) if isdict else text)
    if isdict:
        return dict(out)
    if base is tuple:
        if not rest and not key and _found(t, "_fields") is not None:
            return tuple.__new__(t, out)
        return tuple(out)
    return base(out)  # type: ignore[misc,operator]


def _key_cost(k: Any) -> int:
    """The bytes a surviving key was charged (a text, a number, a truth value, none, an enum member, or a tuple
    or frozenset of these)."""
    t = type(k)
    if k is None or t is bool:
        return 4 if k is None or k is True else 5
    if issubclass(t, enum.Enum):
        if issubclass(t, str):
            return json_bytes(str.__getitem__(k, _ALL))
        return _bits_cost(k) if issubclass(t, int) else 8
    if issubclass(t, str):
        return json_bytes(k)
    if issubclass(t, int):
        return _bits_cost(k)
    if issubclass(t, float):
        return _float_cost(k)
    base = tuple if issubclass(t, tuple) else frozenset
    parts = [_key_cost(x) for x in base.__iter__(k)]
    return 2 + sum(parts) + max(len(parts) - 1, 0)


def _told_apart(k: Any, seen: set[Any]) -> str:
    """A key that came out equal to one already kept, told apart by a number (``... #2``)."""
    text = k if issubclass(type(k), str) else plain_text(k)
    n = 2
    while f"{text} #{n}" in seen:
        n += 1
    return f"{text} #{n}"


# ---- the public entries ------------------------------------------------------------------------------------


def bound(value: Any, size: int = REFUSAL_BYTES, nodes: int = NODES) -> Any:
    """`value` bounded as described in the module's docstring, against its own budget of `size` bytes and `nodes`
    nodes (the defaults are the refusal's)."""
    try:
        out = _walk(value, 0, frozenset(), _Budget(size, nodes))
    except Exception:  # noqa: BLE001 (the bound never raises)
        return _FALLBACK
    return "and 1 more" if out is _NO_ROOM else out


def _texts(
    b: _Budget, parts: tuple[object, ...], after: int, plain_upto: int = 0
) -> list[str | None]:
    """The texts `parts` (a none stays a none), each bounded and all against `b`, in order; `after` bytes are kept
    back for what is to follow. A member of a text enumeration shown whole stays that member, except in the first
    `plain_upto` parts, which are always plain texts."""
    out: list[str | None] = []
    for i, part in enumerate(parts):
        # the least the texts after this one hold (an empty text two bytes, a none four), and what follows
        later = sum(4 if x is None else 2 for x in parts[i + 1 :]) + after
        if part is None:
            b.bytes -= 4
            out.append(None)
            continue
        text = bounded_text(part)
        whole = text
        b.res_bytes += later
        if json_bytes(text) > b.room():
            cut = _fit(text, b.room(), str.__len__(plain_text(part)))
            text = cut if cut is not None else ""
        b.res_bytes -= later
        b.bytes -= json_bytes(text)
        t = type(part)
        # a member of a text enumeration that is shown whole stays the member (a cause a pairing names)
        keeps = (
            i >= plain_upto and text is whole and issubclass(t, enum.Enum) and issubclass(t, str)
        )
        out.append(part if keeps else text)  # type: ignore[arg-type]
    return out


def bound_texts(*parts: object) -> tuple[str | None, ...]:
    """Texts bounded together, as one refusal's are: each a `str` of at most `TEXT_BOUND` characters (a member of a
    text enumeration shown whole stays that member; a none stays a none), and all of them at most `REFUSAL_BYTES`
    UTF-8 bytes as JSON writes them, the later ones cut to what the earlier left. The choke point of a reason, a finding or a refusal that holds texts and nothing else."""
    return tuple(_texts(_Budget(), parts, 0))


def bound_fields(obj: object, *names: str) -> None:
    """Bound, in place, the text fields `names` of `obj` (a frozen dataclass's `__post_init__` calls this): each
    becomes a `str` of at most `TEXT_BOUND` characters (a member of a text enumeration shown whole stays that
    member; a none stays a none), all together at most
    `REFUSAL_BYTES` bytes as JSON. A field already within bounds is left as it is, the very same object."""
    olds = [object.__getattribute__(obj, n) for n in names]
    news = bound_texts(*olds)
    for name, old, new in zip(names, olds, news, strict=True):
        if new is not old and not (type(old) is str and old == new):
            object.__setattr__(obj, name, new)


def bound_refusal(
    found: object, where: object, required: object, cause: object, detail: object
) -> tuple[str, str, str, str | None, Any]:
    """The five parts of a refusal, bounded against one budget shared in this order: the four texts (each a plain
    `str`, `cause` or none), then the detail. The whole, written as JSON in UTF-8, is at most `REFUSAL_BYTES`."""
    b = _Budget()
    texts = _texts(
        b, tuple("None" if x is None else x for x in (found, where, required)) + (cause,), 20, 3
    )  # 20: the least the detail holds; found, where and required are plain texts
    try:
        out = _walk(detail, 0, frozenset(), b)
    except Exception:  # noqa: BLE001 (the bound never raises)
        out = _FALLBACK
    if out is _NO_ROOM:
        out = _More("and 1 more")
    return texts[0], texts[1], texts[2], texts[3], out  # type: ignore[return-value]
