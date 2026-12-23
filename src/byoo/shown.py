"""The safe formatter of the base: how any text built from a value the base did not write is shown.

Every refusal, finding and reason of the base shows a caller's names and values through this module, so that no
text, built anywhere now or later, raises, runs a method of the value it shows, or is unbounded. It imports
nothing from byoo and only the standard library, so any package (the operating surface among them) may import it
without a cycle. The bounds, in one place (WP6b-1, the rulings of 22 Dec):

- a text over `TEXT_BOUND` (4000) characters is shown as its first `TEXT_SHOWN` (3900) and
  ``... (first 3900 shown, <N> characters)``;
- a name is shown whole up to `NAME_SHOWN` (1000) characters, else its first 1000 and ``... (<N> characters)``;
- a list of names shows at most `ENTRIES` (1000) of them, then ``and <N> more``;
- the numbers `NODES` (10000), `DEPTH` (100), `INT_BITS` (13288) and `REFUSAL_BYTES` (52000) are those
  of `byoo.bounded`, which bounds a refusal's detail and the whole refusal against them.

**The safe formatter** (`plain_text`) never raises and never runs a method of the value: the text of a value of
an exact built-in kind (`str`, `int`, `float`, `bool`, `None`, `bytes`; and a small `list`, `tuple`, `dict`, `set`
or `frozenset` of these, as ``repr`` writes it, while it is within 200 nodes, 2000 characters and 12 levels); the
member's text for a member of an enumeration that keeps the standard `__str__`; for anything else, a subclass of
a built-in kind included, the name of its type (so a `__str__`, `__repr__`, `__format__`, `__getattribute__`,
`__hash__` or `__eq__` of the value's own is never called). An int over 4300 digits is ``an int of <N> digits``.
A list nested 100000 deep is the text ``list``: nothing recurses.
"""

from __future__ import annotations

import enum
import math
from collections.abc import Iterable, Iterator

TEXT_BOUND = 4000
"""The most characters any text in a refusal, finding or reason holds."""
TEXT_SHOWN = TEXT_BOUND - 100
NAME_SHOWN = 1000
"""The most characters of a name (an action, an attachment, a parameter, a rule, a record, a type) shown whole."""
ENTRIES = 1000
"""The most entries a container keeps; the rest are counted in a last entry, ``and <N> more``."""
NODES = 10_000
DEPTH = 100
INT_BITS = 13_288
INT_DIGITS = 4300
"""An int with more decimal digits than this is shown as ``an int of <N> digits`` (Python's own limit)."""
REFUSAL_BYTES = 52_000
"""What one refusal may hold in all, in UTF-8 bytes as JSON writes it (compact, without ASCII escapes), against
one budget shared in order by its found, where, required, cause and detail: never more, markers included."""

_ALL = slice(None)
_TYPE_NAME = type.__dict__["__name__"]
_FALLBACK = "a value"


# ---- the safe formatter -----------------------------------------------------------------------------------


def type_name(value: object) -> str:
    """The name of `value`'s type (never raises)."""
    try:
        return _TYPE_NAME.__get__(type(value))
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


_PLAIN_CHARS = (
    2 * NAME_SHOWN
)  # the text of a plain list, tuple, set or mapping is shown whole up to this many characters
_PLAIN_NODES = 200
_PLAIN_DEPTH = 12


class _NotPlain(Exception):
    """A value that is not plain data of the exact built-in kinds, or too big to show whole."""


def _plain_repr(value: object, depth: int, left: list[int]) -> str:
    """What `repr` shows of plain data (exact `str`, `int`, `float`, `bool`, `None`, `list`, `tuple`, `set`,
    `frozenset`, `dict`), built without any method of a value but the built-in kinds'. `left` holds the characters
    and the nodes still allowed; a value that does not fit, or is anything else, raises `_NotPlain`."""
    left[1] -= 1
    if left[1] < 0 or depth > _PLAIN_DEPTH:
        raise _NotPlain
    t = type(value)
    if t is str:
        text = str.__repr__(value) if str.__len__(value) <= left[0] else None
        if text is None:
            raise _NotPlain
    elif value is None:
        text = "None"
    elif t is bool:
        text = "True" if value else "False"
    elif t is int:
        if int.bit_length(value) > 200:
            raise _NotPlain
        text = int.__repr__(value)
    elif t is float:
        text = float.__repr__(value)
    elif t is bytes:
        if bytes.__len__(value) > NAME_SHOWN:
            raise _NotPlain
        text = bytes.__repr__(value)
    elif t in (list, tuple, set, frozenset, dict):
        base: type = t
        if base is dict:
            parts = [
                f"{_plain_repr(k, depth + 1, left)}: {_plain_repr(v, depth + 1, left)}"
                for k, v in dict.items(value)  # type: ignore[call-overload]
            ]
        else:
            parts = [_plain_repr(x, depth + 1, left) for x in base.__iter__(value)]  # type: ignore[attr-defined]
        body = ", ".join(parts)
        if base is list:
            text = f"[{body}]"
        elif base is tuple:
            text = f"({body},)" if len(parts) == 1 else f"({body})"
        elif base is dict:
            text = f"{{{body}}}"
        elif not parts:
            text = "set()" if base is set else "frozenset()"
        else:
            text = f"{{{body}}}" if base is set else f"frozenset({{{body}}})"
    else:
        raise _NotPlain
    left[0] -= str.__len__(text)
    if left[0] < 0:
        raise _NotPlain
    return text


_ENUM_STRS = frozenset(
    {c.__str__ for c in (enum.Enum, enum.StrEnum, enum.IntEnum, enum.Flag, enum.IntFlag)}
)


_ENUM_REPRS = frozenset(
    {c.__repr__ for c in (enum.Enum, enum.StrEnum, enum.IntEnum, enum.Flag, enum.IntFlag)}
)


def plain_text(value: object) -> str:
    """`value`'s text, whatever it is: never raises, never runs a method of `value` (see the module's docstring).

    The text of a value of an exact built-in kind (`str`, `int`, `float`, `bool`, `None`, `bytes`, and a small
    `list`, `tuple`, `dict`, `set` or `frozenset` of these, as `repr` writes it); the member's text for a member
    of an enumeration that keeps the standard `__str__`; for anything else, a subclass of a built-in kind
    included, the name of its type."""
    try:
        t = type(value)
        if t is str:
            return value  # type: ignore[return-value]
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
            return str(value) if t.__str__ in _ENUM_STRS else type_name(value)
        if t in (list, tuple, set, frozenset, dict):
            try:
                return _plain_repr(value, 0, [_PLAIN_CHARS, _PLAIN_NODES])
            except (_NotPlain, RecursionError):
                pass
        elif t is bytearray:
            return f"{bytearray.__len__(value)} bytes"  # type: ignore[arg-type]
        return type_name(value)
    except Exception:  # noqa: BLE001 (the formatter never raises)
        return _FALLBACK


def bounded_text(value: object) -> str:
    """The text of `value`, itself when at most `TEXT_BOUND` characters, else its first `TEXT_SHOWN` and its length."""
    text = plain_text(value)
    n = str.__len__(text)
    if n <= TEXT_BOUND:
        return text
    return f"{str.__getitem__(text, slice(0, TEXT_SHOWN))}... (first {TEXT_SHOWN} shown, {n} characters)"


def shown_name(value: object) -> str:
    """A name as a text shows it: whole up to `NAME_SHOWN` characters, else its first ones and its length."""
    text = plain_text(value)
    n = str.__len__(text)
    if n <= NAME_SHOWN or _is_shown_name(text, n):
        return text
    return f"{str.__getitem__(text, slice(0, NAME_SHOWN))}... ({n} characters)"


def _is_shown_name(text: str, n: int) -> bool:
    """Whether `text` is a name already shown by `shown_name` (its first `NAME_SHOWN` characters, then the length
    of the whole), so that showing it again changes nothing."""
    if not str.endswith(text, " characters)"):
        return False
    head = str.rfind(text, "... (", NAME_SHOWN)
    if head != NAME_SHOWN:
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


def shown_repr(value: object) -> str:
    """What ``!r`` would show of a name or a plain value, bounded and safe: a text in quotes (its first
    `NAME_SHOWN` characters), a number, a truth value or none as written, anything else its type's name."""
    try:
        t = type(value)
        if t is str:
            return str.__repr__(shown_name(value))
        if issubclass(t, enum.Enum):
            return repr(value) if t.__repr__ in _ENUM_REPRS else type_name(value)
        return plain_text(value)
    except Exception:  # noqa: BLE001
        return _FALLBACK


def shown_names(names: Iterable[object], sep: str = " or ", limit: int = ENTRIES) -> str:
    """Names each in backticks, joined by `sep`: at most `limit` of them, then ``and <N> more``."""
    shown: list[str] = []
    rest = 0
    for name in _iterate(names):
        if len(shown) < limit:
            shown.append(quoted(name))
        else:
            rest += 1
    text = sep.join(shown)
    return f"{text} and {rest} more" if rest else text


def joined(names: Iterable[object], sep: str = ", ", limit: int = ENTRIES) -> str:
    """Names joined by `sep`, each shown as `shown_name` shows it: at most `limit` of them, then ``and <N> more``.
    A value that is not a collection of names is its own text (`plain_text`)."""
    try:
        shown: list[str] = []
        rest = 0
        for name in _iterate(names):
            if len(shown) < limit:
                shown.append(shown_name(name))
            else:
                rest += 1
    except Exception:  # noqa: BLE001 (not iterable: shown as the value it is)
        return shown_name(names)
    text = sep.join(shown)
    return f"{text} and {rest} more" if rest else text


def shown_list(values: Iterable[object], brackets: str = "[]", limit: int = ENTRIES) -> str:
    """What ``repr`` of a list (or a tuple, with ``"()"``) of names shows, each name as `shown_repr` shows it: at
    most `limit` entries, then ``and <N> more``. A value that is not a collection is its own text."""
    try:
        shown: list[str] = []
        rest = 0
        for value in _iterate(values):
            if len(shown) < limit:
                shown.append(shown_repr(value))
            else:
                rest += 1
    except Exception:  # noqa: BLE001
        return shown_name(values)
    if rest:
        shown.append(f"and {rest} more")
    body = ", ".join(shown)
    if brackets == "()" and len(shown) == 1 and not rest:
        body += ","
    return f"{brackets[0]}{body}{brackets[1]}"


def sorted_names(values: Iterable[object]) -> list[object]:
    """`values` in the order ``sorted`` gives when they are all texts, else texts first by their text and the rest
    by the name of their type (a list of mixed kinds never raises). Never runs a method of a value."""
    try:
        items = list(_iterate(values))
        if all(type(v) is str for v in items):
            return sorted(items)  # type: ignore[type-var]
        return sorted(items, key=lambda v: (type(v) is not str, plain_text(v)))
    except Exception:  # noqa: BLE001
        return []


def _iterate(values: Iterable[object]) -> Iterator[object]:
    t = type(values)
    for base in (tuple, list, frozenset, set, dict):
        if issubclass(t, base):
            return iter(base.__iter__(values))  # type: ignore[attr-defined]
    return iter(values)
