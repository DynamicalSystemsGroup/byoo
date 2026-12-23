"""The safe formatter of the base: how any text built from a value the base did not write is shown.

Every refusal, finding and reason of the base shows a caller's names and values through this module, so that no
text, built anywhere now or later, raises, runs a method of the value it shows, or is unbounded. It imports
nothing from byoo and only the standard library, so any package (the operating surface among them) may import it
without a cycle.

**What it never does.** No method of a value runs: not its `__str__`, `__repr__`, `__format__`, `__iter__`,
`__len__`, `__hash__` or `__eq__`, not its `__getattribute__`, and nothing of its class's metaclass (a type is
only ever compared by identity and read through `type`'s own descriptors). It never raises.

**What a text is.**

- `plain_text`: a plain `str` as it is; an `int`, `float`, `bool`, `None` as written (an int of more than 4300
  digits as ``an int of <N> digits``); `bytes` as ``repr`` writes them (``<N> bytes`` over 1000); a small `list`,
  `tuple` or `dict` of these as ``repr`` writes it (200 nodes, 2000 characters, 12 levels); an enumeration member
  whose enumeration keeps the standard text, as that text; for anything else, a subclass of a built-in kind and a
  set or frozenset included, the name of its type (a set's text would depend on the hash seed).
- Every text is **escaped for display**: every character `str.isprintable` rejects is written as Python's `ascii`
  writes it (``\\n``, ``\\t`` and ``\\r`` by those names, the C0 and C1 controls and DEL as ``\\x1b``, a space other
  than the ASCII one, the soft hyphen, the zero-width, bidirectional and other format controls, U+2028 and U+2029,
  lone surrogates, private-use, unassigned and tag code points as ``\\xa0``, ``\\u200b``, ``\\ud800``,
  ``\\U000e0001``); ordinary text, letters of any script, emoji and the backslash itself are left as they are. The
  backslash is not doubled, so the escaping is for display and is not a reversible encoding (``\\n`` the two
  characters and the newline are shown alike); it is idempotent, escaping an escaped text changes nothing.
- A bound counts the escaped text, and a cut never falls inside an escape sequence. A text of more than
  `TEXT_BOUND` (4000) characters is its first ones (up to `TEXT_SHOWN`, 3900) and ``... (first <K> shown, <N>
  characters)`` (`bounded_text`); a name of more than `NAME_SHOWN` (1000) characters is its first 1000 and
  ``... (<N> characters)`` (`shown_name`, and the name of a type, `type_name`); a list of names shows at most
  `ENTRIES` (1000) of them, then ``and <N> more``.
- A collection of names (`shown_names`, `joined`, `shown_list`, `sorted_names`) is read only if it is a plain
  `list`, `tuple`, `set`, `frozenset`, `dict` (its keys), a view of a dict, a `range` or a generator; anything
  else, a text or bytes included, is **one** name. A set is read in sorted order, so that the text is the same
  whatever the hash seed.
"""

from __future__ import annotations

import enum
import functools
import heapq
import itertools
import math
import re
import types
from collections.abc import Iterable

TEXT_BOUND = 4000
"""The most characters any text in a refusal, finding or reason holds."""
TEXT_SHOWN = TEXT_BOUND - 100
NAME_SHOWN = 1000
"""The most characters of a name (an action, an attachment, a parameter, a rule, a record, a type) shown whole."""
ENTRIES = 1000
"""The most entries a container keeps; the rest are counted in a last entry, ``and <N> more``."""
INT_DIGITS = 4300
"""An int with more decimal digits than this is shown as ``an int of <N> digits`` (Python's own limit)."""
LISTED = 50
"""The most names a text lists (the kinds a store accepts, the fields of a kind, the statuses a subject may take, the
heads of a history, the findings or records a refusal names): the rest are counted (``and <N> more``), so a text
does not grow with what it lists."""

_ALL = slice(None)
_TYPE_NAME = type.__dict__["__name__"]
_TYPE_MRO = type.__dict__["__mro__"]
_TYPE_DICT = type.__dict__["__dict__"]
_FALLBACK = "a value"


# ---- escaping ---------------------------------------------------------------------------------------------

_SEQUENCE = re.compile(r"\\(?:[tnr]|x[0-9a-f]{2}|u[0-9a-f]{4}|U[0-9a-f]{8})")
_SHORT = {9: "\\t", 10: "\\n", 13: "\\r"}
# the characters met most, written by table; every other one `str.isprintable` rejects is found by `_exotic`
_UNSAFE = (
    *range(0x20),
    *range(0x7F, 0xA1),
    0xAD,
    0x200E,
    0x200F,
    0x2028,
    0x2029,
    *range(0x202A, 0x202F),
    *range(0x2066, 0x206A),
    *range(0xD800, 0xE000),
)


def _written(c: int) -> str:
    """The escape of the code point `c`, as `ascii` writes it."""
    if c < 0x100:
        return _SHORT.get(c) or f"\\x{c:02x}"
    return f"\\u{c:04x}" if c < 0x10000 else f"\\U{c:08x}"


_TABLE = {c: _written(c) for c in _UNSAFE}
_LATIN_UNSAFE = bytes(c for c in _UNSAFE if c < 0x100)
# the input a name reads: whole to its limit, the check of a name already shown, a cut
_NAME_KEEP = NAME_SHOWN + 40


@functools.cache
def _exotic() -> re.Pattern[str]:
    """A pattern for the characters not printable that the table does not hold (built once, from this
    interpreter's own idea of what is printable)."""
    runs: list[list[int]] = []
    for c in range(0x110000):
        if c not in _TABLE and not chr(c).isprintable():
            if runs and runs[-1][1] == c - 1:
                runs[-1][1] = c
            else:
                runs.append([c, c])
    return re.compile("[" + "".join(f"\\U{a:08x}-\\U{z:08x}" for a, z in runs) + "]")


def _escape(text: str) -> str:
    """`text` (an exact `str`) with every character `str.isprintable` rejects written as `ascii` writes it."""
    if str.isprintable(text):
        return text
    text = str.translate(text, _TABLE)
    if str.isprintable(text):
        return text
    return _exotic().sub(lambda m: _written(ord(m.group())), text)


def _astral(text: str) -> int:
    """How many characters of `text` are from U+10000 (two UTF-16 units each)."""
    return len(str.encode(text, "utf-16-le")) // 2 - len(text)


def _grown(text: str) -> int:
    """How many characters `_escape` adds to `text` (an exact `str`), counted in C and never written: a text up to
    Latin-1 by its bytes, any other in pieces so that no written piece is long."""
    try:
        raw = str.encode(text, "latin-1")
    except UnicodeEncodeError:
        step, grown = 1 << 16, 0
        for i in range(0, len(text), step):
            piece = str.__getitem__(text, slice(i, i + step))
            if not str.isprintable(piece):
                written = str.translate(piece, _TABLE)
                grown += len(written) - len(piece)
                if not str.isprintable(written):
                    kept = "".join(filter(str.isprintable, written))
                    high = _astral(written) - _astral(
                        kept
                    )  # not printable, from U+10000: ten characters
                    grown += 5 * (len(written) - len(kept) - high) + 9 * high
        return grown
    n = len(raw)
    other = n - len(bytes.translate(raw, None, _LATIN_UNSAFE))
    return 3 * other - 2 * (n - len(bytes.translate(raw, None, b"\t\n\r")))


def _head(value: object, keep: int) -> tuple[str, int]:
    """`plain_text(value)` and its length; of an exact `str` of more than `keep` characters only its first `keep`
    are escaped (so the cost is the bound's, not the input's) and the length is counted: the escaped head is the
    first characters of the whole text, at least `keep` of them, which is all a bound reads."""
    if type(value) is not str:
        text = plain_text(value)
        return text, str.__len__(text)
    try:
        n = str.__len__(value)
        if n <= keep:
            text = _escape(value)
            return text, str.__len__(text)
        return _escape(str.__getitem__(value, slice(0, keep))), n + _grown(value)
    except Exception:  # noqa: BLE001 (the formatter never raises)
        return _FALLBACK, len(_FALLBACK)


def _named(text: str) -> str:
    """`text` (an exact `str`) as a name: escaped, and whole up to `NAME_SHOWN` characters, else its first ones."""
    return _name_text(*_head(text, _NAME_KEEP))


def _cut(text: str, k: int) -> int:
    """The least `k` at most the given one at which `text` may be cut: not inside an escape sequence."""
    for j in range(max(0, k - 9), k):
        if str.__getitem__(text, j) == "\\":
            found = _SEQUENCE.match(text, j)
            if found is not None and found.end() > k:
                return j
    return k


# ---- the names of types -----------------------------------------------------------------------------------


def _name_text(text: str, n: int) -> str:
    """An (escaped) name of `n` characters: whole up to `NAME_SHOWN`, else its first ones and its length."""
    if n <= NAME_SHOWN or (n <= NAME_SHOWN + 37 and _is_shown_name(text, n)):
        return text
    return f"{str.__getitem__(text, slice(0, _cut(text, NAME_SHOWN)))}... ({n} characters)"


def type_name(value: object) -> str:
    """The name of `value`'s type, escaped and bounded as a name (never raises, runs nothing of the type)."""
    try:
        return _named(str.__getitem__(_TYPE_NAME.__get__(type(value)), _ALL))
    except Exception:  # noqa: BLE001 (a type whose name cannot be read)
        return _FALLBACK


def _digits(value: int) -> int:
    """The number of decimal digits of an int, without turning it into text."""
    a = int.__abs__(value)
    if a == 0:
        return 1
    n = int(math.log10(a))
    if a >= 10 ** (n + 1):
        n += 1
    elif a < 10**n:
        n -= 1
    return n + 1


def int_text(value: int) -> str:
    """An int's text, or ``an int of <N> digits`` past `INT_DIGITS` (decided here, not by the interpreter)."""
    bits = int.bit_length(value)
    if bits > 14_000:  # 4300 digits is 14284 bits: below it no count is needed
        digits = _digits(value)
        if digits > INT_DIGITS:
            return f"an int of {digits} digits"
    try:
        return int.__repr__(value)
    except ValueError:  # the interpreter's own limit was set lower than ours
        return f"an int of {_digits(value)} digits"


# ---- plain data -------------------------------------------------------------------------------------------

_PLAIN_CHARS = (
    2 * NAME_SHOWN
)  # the text of a plain list, tuple or dict is shown whole up to this many characters
_PLAIN_NODES = 200
_PLAIN_DEPTH = 12
_PLAIN_BITS = 200


class _NotPlain(Exception):
    """A value that is not plain data of the exact built-in kinds, or too big to show whole."""


def _plain_repr(value: object, depth: int, left: list[int]) -> str:
    """What `repr` shows of plain data (exact `str`, `int`, `float`, `bool`, `None`, `bytes`, `list`, `tuple`,
    `dict`), built without any method of a value but the built-in kinds'. `left` holds the characters and the
    nodes still allowed; a value that does not fit, or is anything else, raises `_NotPlain`."""
    left[1] -= 1
    if left[1] < 0 or depth > _PLAIN_DEPTH:
        raise _NotPlain
    t = type(value)
    if t is str:
        if str.__len__(value) > left[0]:  # type: ignore[arg-type]
            raise _NotPlain
        text = str.__repr__(value)  # type: ignore[arg-type]
    elif value is None:
        text = "None"
    elif t is bool:
        text = "True" if value else "False"
    elif t is int:
        if int.bit_length(value) > _PLAIN_BITS:  # type: ignore[arg-type]
            raise _NotPlain
        text = int.__repr__(value)  # type: ignore[arg-type]
    elif t is float:
        text = float.__repr__(value)  # type: ignore[arg-type]
    elif t is bytes:
        if bytes.__len__(value) > NAME_SHOWN:  # type: ignore[arg-type]
            raise _NotPlain
        text = bytes.__repr__(value)  # type: ignore[arg-type]
    elif t is list or t is tuple or t is dict:
        if t is dict:
            parts = [
                f"{_plain_repr(k, depth + 1, left)}: {_plain_repr(v, depth + 1, left)}"
                for k, v in dict.items(value)  # type: ignore[call-overload]
            ]
        else:
            parts = [_plain_repr(x, depth + 1, left) for x in t.__iter__(value)]  # type: ignore[attr-defined]
        body = ", ".join(parts)
        if t is list:
            text = f"[{body}]"
        elif t is tuple:
            text = f"({body},)" if len(parts) == 1 else f"({body})"
        else:
            text = f"{{{body}}}"
        left[0] -= len(text) - sum(len(p) for p in parts)  # the brackets and separators only
        if left[0] < 0:
            raise _NotPlain
        return text
    else:
        raise _NotPlain
    left[0] -= len(text)
    if left[0] < 0:
        raise _NotPlain
    return text


# ---- enumeration members ----------------------------------------------------------------------------------

_ENUM_STR = enum.Enum.__dict__["__str__"]
_ENUM_REPR = enum.Enum.__dict__["__repr__"]
_STR_STR = str.__dict__["__str__"]
_INT_STR = int.__dict__["__repr__"]


def _found(t: type, name: str) -> object:
    """What `name` is in the class dictionaries of `t` and its bases, in order, and read as `type` reads them:
    no metaclass method and no descriptor runs."""
    for c in _TYPE_MRO.__get__(t):
        held = _TYPE_DICT.__get__(c)
        if name in held:
            return held[name]
    return None


def _member_name(value: object) -> str:
    return str.__getitem__(object.__getattribute__(value, "_name_"), _ALL)


def _enum_text(value: object, t: type) -> str:
    """The text of an enumeration member whose class keeps the standard `__str__` (``Class.NAME``, or the value
    of a text or int enumeration); the type's name for any other."""
    std = _found(t, "__str__")
    if std is _STR_STR and issubclass(t, str):
        return str.__getitem__(value, _ALL)  # type: ignore[arg-type]
    if std is _INT_STR and issubclass(t, int):
        return int_text(value)  # type: ignore[arg-type]
    if std is _ENUM_STR:
        return f"{type_name(value)}.{_member_name(value)}"
    return type_name(value)


def _enum_repr(value: object, t: type) -> str:
    if _found(t, "__repr__") is not _ENUM_REPR:
        return type_name(value)
    held = object.__getattribute__(value, "_value_")
    return f"<{type_name(value)}.{_member_name(value)}: {shown_repr(held)}>"


# ---- the formatter ----------------------------------------------------------------------------------------


def plain_text(value: object) -> str:
    """`value`'s text, whatever it is: escaped for display, never raises, never runs a method of `value` (see the
    module's docstring). A plain `str` is its whole text (`bounded_text` and `shown_name` bound it); the text
    of everything else is bounded by what it is made of."""
    try:
        t = type(value)
        if t is str:
            return _escape(value)  # type: ignore[arg-type]
        if value is None:
            return "None"
        if t is bool:
            return "True" if value else "False"
        if t is int:
            return int_text(value)  # type: ignore[arg-type]
        if t is float:
            return float.__repr__(value)  # type: ignore[arg-type]
        if t is bytes:
            n = bytes.__len__(value)  # type: ignore[arg-type]
            return f"{n} bytes" if n > NAME_SHOWN else bytes.__repr__(value)  # type: ignore[arg-type]
        if issubclass(t, enum.Enum):
            return _named(_enum_text(value, t))
        if t is list or t is tuple or t is dict:
            try:
                return _escape(_plain_repr(value, 0, [_PLAIN_CHARS, _PLAIN_NODES]))
            except (_NotPlain, RecursionError):
                pass
        elif t is bytearray:
            return f"{bytearray.__len__(value)} bytes"  # type: ignore[arg-type]
        return type_name(value)
    except Exception:  # noqa: BLE001 (the formatter never raises)
        return _FALLBACK


def bounded_text(value: object) -> str:
    """The text of `value` (`plain_text`), itself when at most `TEXT_BOUND` characters, else its first ones (at
    most `TEXT_SHOWN`, never cut inside an escape) and its length."""
    if type(value) is str and len(value) <= TEXT_BOUND:  # the common text: no cut, no count
        text = _escape(value)
        if len(text) <= TEXT_BOUND:
            return text
    text, n = _head(value, TEXT_BOUND)
    if n <= TEXT_BOUND:
        return text
    keep = _cut(text, TEXT_SHOWN)
    return f"{str.__getitem__(text, slice(0, keep))}... (first {keep} shown, {n} characters)"


def shown_name(value: object) -> str:
    """A name as a text shows it: whole up to `NAME_SHOWN` characters, else its first ones and its length."""
    if type(value) is str and len(value) <= NAME_SHOWN:  # the common name: no cut, no count
        text = _escape(value)
        if len(text) <= NAME_SHOWN:
            return text
    return _name_text(*_head(value, _NAME_KEEP))


def _is_shown_name(text: str, n: int) -> bool:
    """Whether `text` is a name already shown by `shown_name` (its first `NAME_SHOWN` characters or a few fewer,
    when the cut moved back from an escape, then the length of the whole), so that showing it again changes
    nothing."""
    if not str.endswith(text, " characters)"):
        return False
    head = str.rfind(text, "... (", NAME_SHOWN - 9)
    if head < NAME_SHOWN - 9 or head > NAME_SHOWN:
        return False
    count = str.__getitem__(text, slice(head + 5, n - 12))
    return (
        len(count) <= 20
        and str.isdigit(count)
        and str.isascii(count)
        and int(count) > NAME_SHOWN
        and n == head + 5 + len(count) + 12
    )


def quoted(value: object) -> str:
    """A name in backticks, shown as `shown_name` shows it."""
    return f"`{shown_name(value)}`"


def _quote(body: str) -> str:
    """`body` in the quotes `repr` would choose (single, or double when it holds a single quote and no double)."""
    if "'" in body and '"' not in body:
        return f'"{body}"'
    return "'" + body.replace("'", "\\'") + "'"


def shown_repr(value: object) -> str:
    """What ``!r`` would show of a name or a plain value, bounded and safe: a text in quotes (as a name, its first
    `NAME_SHOWN` characters), a number, a truth value or none as written, a member of an enumeration as its
    ``repr`` when the enumeration keeps the standard one, anything else its type's name."""
    try:
        t = type(value)
        if t is str:
            return _quote(shown_name(value))
        if issubclass(t, enum.Enum):
            return _named(_enum_repr(value, t))
        return plain_text(value)
    except Exception:  # noqa: BLE001 (the formatter never raises)
        return _FALLBACK


# ---- collections of names ---------------------------------------------------------------------------------

_VIEWS = (type({}.keys()), type({}.values()), type({}.items()))


def _sort_key(value: object) -> tuple[bool, str, str]:
    if type(value) is str:  # equal texts are the same name: nothing to break a tie by
        return (False, value, "")  # type: ignore[arg-type]
    return (True, plain_text(value), shown_repr(value))


SORT_CAP = 100_000
"""The most names `sorted_names` reads; what is beyond is named by a last entry."""
_WALK_CAP = 1_000_000
"""The most entries read of a generator; one that goes on is named ``and more``, without a count."""
_UNCOUNTED = -1


def _more_text(rest: int) -> str:
    return "and more" if rest < 0 else f"and {rest} more"


def _range_items(values: range, limit: int | None) -> tuple[list[object], int]:
    """The first `limit` of a range and how many more: counted from its start, stop and step, never walked."""
    start, stop, step = (
        range.start.__get__(values),
        range.stop.__get__(values),
        range.step.__get__(values),
    )
    n = max(0, (stop - start + step - (1 if step > 0 else -1)) // step)
    shown = n if limit is None else min(n, limit)
    return [start + i * step for i in range(shown)], n - shown


def _is_view(t: type) -> bool:
    return any(t is v for v in _VIEWS)  # identity: a type's own `==` is the metaclass's to define


def _items(values: object, limit: int | None) -> tuple[list[object], int]:
    """The names of `values`: at most `limit` of them (all when none), and how many more there are. A plain
    list, tuple, set, frozenset, dict (its keys), dict view, range or generator is read; anything else is one
    name. A set is read in sorted order; every sized collection and a range are counted by their length and read
    only as far as `limit`; a generator is read to `_WALK_CAP` entries (the rest, uncounted, is -1)."""
    t = type(values)
    try:
        if t is set or t is frozenset:
            n = t.__len__(values)  # type: ignore[attr-defined]
            if limit is None or n <= limit:
                return sorted(t.__iter__(values), key=_sort_key), 0  # type: ignore[attr-defined]
            return heapq.nsmallest(limit, t.__iter__(values), key=_sort_key), n - limit  # type: ignore[attr-defined]
        if t is range:
            return _range_items(values, limit)  # type: ignore[arg-type]
        if t is list or t is tuple or t is dict or _is_view(t):
            n = t.__len__(values)  # type: ignore[attr-defined]
            it = dict.__iter__(values) if t is dict else iter(values)  # type: ignore[call-overload,arg-type]
            head = list(itertools.islice(it, limit))
            return head, 0 if limit is None else max(n - limit, 0)
        if t is not types.GeneratorType:
            return [values], 0
        out: list[object] = []
        rest = 0
        for item in iter(values):  # type: ignore[call-overload]
            if limit is None or len(out) < limit:
                out.append(item)
            else:
                rest += 1
            if rest + len(out) >= _WALK_CAP:
                return out, _UNCOUNTED
        return out, rest
    except Exception:  # noqa: BLE001 (a collection that cannot be read is one name)
        return [values], 0


def shown_names(names: Iterable[object], sep: str = " or ", limit: int = ENTRIES) -> str:
    """Names each in backticks, joined by `sep`: at most `limit` of them, then ``and <N> more``."""
    shown, rest = _items(names, limit)
    text = sep.join(quoted(name) for name in shown)
    return f"{text} {_more_text(rest)}" if rest else text


def joined(names: Iterable[object], sep: str = ", ", limit: int = ENTRIES) -> str:
    """Names joined by `sep`, each shown as `shown_name` shows it: at most `limit` of them, then ``and <N> more``.
    A value that is not a collection is one name."""
    shown, rest = _items(names, limit)
    text = sep.join(shown_name(name) for name in shown)
    return f"{text} {_more_text(rest)}" if rest else text


def shown_list(values: Iterable[object], brackets: str = "[]", limit: int = ENTRIES) -> str:
    """What ``repr`` of a list (or a tuple, with ``"()"``) of names shows, each name as `shown_repr` shows it: at
    most `limit` entries, then ``and <N> more``. A value that is not a collection is a list of one."""
    shown, rest = _items(values, limit)
    parts = [shown_repr(value) for value in shown]
    if rest:
        parts.append(_more_text(rest))
    body = ", ".join(parts)
    if brackets == "()" and len(parts) == 1 and not rest:
        body += ","
    return f"{brackets[0]}{body}{brackets[1]}"


def sorted_names(values: Iterable[object]) -> list[object]:
    """The names of `values` in one fixed order: every text (an exact `str`) first, by the text itself as `sorted`
    orders texts; then every other value, by its text as `plain_text` writes it (a number as its digits, so
    ``[10, 2, 9]`` stays in that order; anything not plain by its type's name), ties broken by `shown_repr`.
    The order is the same for the same values whatever the hash seed and whatever else is in the list, so that a
    text built from it is. Names are nearly always texts. A value that is not a collection is a list of one.
    At most `SORT_CAP` names are read, whatever the input (the first of a list, tuple, dict, dict view, range or
    generator in its own order; the least of a set in the formatter's order), and when there are more the list
    ends with one more entry that says so: ``and <N> more`` when the input is sized, ``and more`` when it is not
    (a generator that went on). That entry is a text and sorts nowhere: it is always last. A caller that needs
    every item must not use this function: it is for the names of a message, not for data."""
    items, rest = _items(values, SORT_CAP)
    if rest:
        return [*_sorted(items), _more_text(rest)]
    return _sorted(items)


def _sorted(items: list[object]) -> list[object]:
    try:
        if all(type(v) is str for v in items):
            return sorted(items)  # type: ignore[type-var]
        return sorted(items, key=_sort_key)
    except Exception:  # noqa: BLE001 (not sortable by the texts: the order given)
        return items
