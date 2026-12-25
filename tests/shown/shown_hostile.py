"""The hostile-value generator of the bounded-text property test (WP6b-1 A6c; ACE 22 Dec 13:27).

`HOSTILE` maps a label to a function that builds one value fit to break an unbounded, raising or method-running
text: strings of a million characters (control characters, lone surrogates, astral and right-to-left text), ints of
a hundred thousand digits, floats that are not numbers, bytes, nesting a hundred thousand deep, containers of a
million entries, cyclic structures, dataclasses and namedtuples whose methods raise or run, subclasses of `str` and
`int`, colliding long keys, and objects whose `repr` sleeps or allocates. Every method of every hostile class
ticks `TRIPWIRE` first: a test asserts that building a text from a value ran none of them (`TRIPWIRE.count`).

`NAMES` is the part fit to stand where a producer wants a name or a text (a `str`, long, odd, or a `str` subclass
whose methods tick the tripwire): the declarations of an ontology hold names, not objects.

A package adds its own hostile values with `register_hostile(label, build, name_like=False)`; the surface's unit
registers its cases beside the base's, through `tests/shown/shown_registry.py`.
"""

from __future__ import annotations

import collections
import dataclasses
import datetime
import decimal
import enum
import fractions
import pathlib
import time
from collections.abc import Callable
from typing import Any

from byoo.shown import INT_DIGITS

N_LONG = 1_000_000
PAST_INT = 10 ** (INT_DIGITS + 700)  # more digits than `byoo.shown.INT_DIGITS` allows (5001)


class _Tripwire:
    """Counts every method of a hostile object that ran."""

    def __init__(self) -> None:
        self.count = 0
        self.names: list[str] = []

    def tick(self, name: str) -> None:
        self.count += 1
        if len(self.names) < 20:
            self.names.append(name)

    def reset(self) -> None:
        self.count = 0
        self.names.clear()


TRIPWIRE = _Tripwire()


def _ticking(cls: type, *names: str) -> type:
    """`cls` with each of the methods `names` ticking the tripwire and then raising."""
    for name in names:

        def method(self, *a, _name=name, **k):
            TRIPWIRE.tick(f"{cls.__name__}.{_name}")
            raise RuntimeError(f"a hostile {_name} ran")

        setattr(cls, name, method)
    return cls


class HostileStr(str):
    """A `str` whose text methods tick the tripwire and raise: the ones a text is built or cut with (`str`, `repr`,
    `format`, a slice). Its hash, equality, truth and length are the text's, as a name's must be to be held and
    tested in a declaration; a declaration's own logic may use those."""


_ticking(
    HostileStr,
    "__str__",
    "__repr__",
    "__format__",
    "__getitem__",
)


class HostileInt(int):
    pass


_ticking(
    HostileInt,
    "__repr__",
    "__str__",
    "__format__",
    "__index__",
    "__int__",
    "__add__",
    "__eq__",
    "__hash__",
)


class HostileFloat(float):
    pass


_ticking(HostileFloat, "__repr__", "__str__", "__format__", "__float__", "__eq__", "__hash__")


REPR_SLEEP = 9
"""Seconds the repr of `SleepyRepr` sleeps: above every scaled limit that is to catch a call of it, at every factor
up to `budgets.FACTOR_LIMIT` (`test_shown_helper.py`'s `seconds(2)` is 8 at 4)."""


class SleepyRepr:
    """An object whose repr sleeps (so a text that asked for it would be slow)."""

    def __repr__(self) -> str:
        TRIPWIRE.tick("SleepyRepr.__repr__")
        time.sleep(REPR_SLEEP)
        return "z"

    __str__ = __repr__


class AllocatingRepr:
    def __repr__(self) -> str:
        TRIPWIRE.tick("AllocatingRepr.__repr__")
        return "x" * (10**8)

    __str__ = __repr__


class RaisingEq:
    def __hash__(self) -> int:
        TRIPWIRE.tick("RaisingEq.__hash__")
        return 1

    def __eq__(self, other: object) -> bool:
        TRIPWIRE.tick("RaisingEq.__eq__")
        raise RuntimeError("eq")


@dataclasses.dataclass(frozen=True)
class DcGetattr:
    a: object = "x" * 5000
    b: object = 1

    def __getattribute__(self, name: str) -> Any:
        TRIPWIRE.tick("DcGetattr.__getattribute__")
        raise RuntimeError("getattribute")


ARMED = {"on": False}
"""The hostile `__post_init__` and `__new__` act only while armed, so that a test can build its value first."""


@dataclasses.dataclass
class DcPostInit:
    a: object = "x" * 5000

    def __post_init__(self) -> None:
        if ARMED["on"]:
            TRIPWIRE.tick("DcPostInit.__post_init__")
            time.sleep(3)


@dataclasses.dataclass(frozen=True)
class DcEqRepr:
    a: object = "y" * 5000

    def __repr__(self) -> str:
        TRIPWIRE.tick("DcEqRepr.__repr__")
        raise RuntimeError("repr")

    def __eq__(self, other: object) -> bool:
        TRIPWIRE.tick("DcEqRepr.__eq__")
        raise RuntimeError("eq")

    __hash__ = None  # type: ignore[assignment]


class NtMakeRaises(collections.namedtuple("NtMakeRaises", "a b")):
    @classmethod
    def _make(cls, iterable: Any) -> Any:
        TRIPWIRE.tick("NtMakeRaises._make")
        raise RuntimeError("_make")

    def __repr__(self) -> str:
        TRIPWIRE.tick("NtMakeRaises.__repr__")
        raise RuntimeError("repr")


class TupleCustomNew(tuple):
    def __new__(cls, a: Any, b: Any):
        if ARMED["on"]:
            TRIPWIRE.tick("TupleCustomNew.__new__")
        return super().__new__(cls, (a, b))


class HostileList(list):
    def __iter__(self):
        TRIPWIRE.tick("HostileList.__iter__")
        raise RuntimeError("iter")

    def __len__(self) -> int:
        TRIPWIRE.tick("HostileList.__len__")
        raise RuntimeError("len")


class HostileDict(dict):
    def items(self):
        TRIPWIRE.tick("HostileDict.items")
        raise RuntimeError("items")

    def __iter__(self):
        TRIPWIRE.tick("HostileDict.__iter__")
        raise RuntimeError("iter")

    def __len__(self) -> int:
        TRIPWIRE.tick("HostileDict.__len__")
        raise RuntimeError("len")


class Color(enum.Enum):
    RED = "r"


def _nest(kind: str, depth: int) -> Any:
    x: Any = [] if kind == "list" else {}
    for _ in range(depth):
        x = [x] if kind == "list" else {"k": x}
    return x


def _cycle_list() -> Any:
    a: list[Any] = ["x" * 5000]
    a.append(a)
    return a


def _cycle_dict() -> Any:
    d: dict[Any, Any] = {"k" * 5000: 1}
    d["self"] = d
    return d


def _cycle_dc() -> Any:
    @dataclasses.dataclass
    class Node:
        a: object = "n" * 5000
        nxt: object = None

    n = Node()
    n.nxt = [n]
    return n


LONG = "L" * N_LONG
ODD = 'a\x00b\x1b\x7f\u202e\u2028\ud800\U0001f600\u0301"\\\n' * 100_000

NAMES: dict[str, Callable[[], str]] = {
    "a million characters": lambda: LONG,
    "a million control characters": lambda: "\x01" * N_LONG,
    "a million NULs": lambda: "\x00" * N_LONG,
    "a million lone surrogates": lambda: "\ud800" * (N_LONG // 4),
    "a million astral characters": lambda: "\U0001f600" * (N_LONG // 4),
    "a million right-to-left characters": lambda: "\u05d0\u202e" * (N_LONG // 2),
    "a million quotes and backslashes": lambda: '"\\' * (N_LONG // 2),
    "odd mixed": lambda: ODD,
    "4001 characters": lambda: "a" * 4001,
    "1001 characters": lambda: "n" * 1001,
    "empty": lambda: "",
    "a short name with a control character": lambda: "ab\x01cd",
    "a short name with a newline and a tab": lambda: "line\nbreak\ttab",
    "250 characters with NULs": lambda: "nul\x00" * 50,
    "a short name with bidi marks": lambda: "rtl\u202e\u2066name\u2069",
    "a short name with a lone surrogate": lambda: "s\ud800x",
    "1000 control characters": lambda: "\x01" * 1000,
    "2000 control characters": lambda: "\x01" * 2000,
    "a str subclass": lambda: HostileStr("sub"),
    "a long str subclass": lambda: HostileStr("s" * (50_000)),
}

HOSTILE: dict[str, Callable[[], Any]] = {
    **NAMES,
    "an int of 100000 digits": lambda: 10**100_000,
    "an int of 5000 digits": lambda: PAST_INT,
    "a negative int of 5000 digits": lambda: -(PAST_INT),
    "an int of 13000 bits": lambda: (1 << 13000) - 1,
    "an int of 100000 bits": lambda: 1 << 100_000,
    "an int subclass": lambda: HostileInt(7),
    "a huge int subclass": lambda: HostileInt(PAST_INT),
    "nan": lambda: float("nan"),
    "inf": lambda: float("inf"),
    "-inf": lambda: float("-inf"),
    "a float subclass": lambda: HostileFloat(1.5),
    "none": lambda: None,
    "true": lambda: True,
    "bytes of 10 MB": lambda: b"\xff" * 10_000_000,
    "bytearray of 10 MB": lambda: bytearray(10_000_000),
    "memoryview": lambda: memoryview(b"abc" * 1000),
    "nested list 100000 deep": lambda: _nest("list", 100_000),
    "nested dict 100000 deep": lambda: _nest("dict", 100_000),
    "nested list 101 deep": lambda: _nest("list", 101),
    "a million-entry list": lambda: ["e"] * N_LONG,
    "a million-entry dict": lambda: {f"k{i}": i for i in range(N_LONG)},
    "a million-entry set": lambda: {f"e{i}" for i in range(N_LONG)},
    "a million-entry tuple": lambda: tuple(range(N_LONG)),
    "a million empty lists": lambda: [[] for _ in range(N_LONG)],
    "a thousand lists of a thousand": lambda: [
        [f"a{i}.{j}" for j in range(1000)] for i in range(1000)
    ],
    "long strings in a list": lambda: ["z" * 3999] * 1000,
    "5000 ints of 13000 bits": lambda: [(1 << 13000) - 1 - i for i in range(5000)],
    "a cyclic list": _cycle_list,
    "a cyclic dict": _cycle_dict,
    "a cyclic dataclass": _cycle_dc,
    "colliding long keys": lambda: {"k" * 5000 + "1": 1, "k" * 5000 + "2": 2},
    "colliding long keys (same head and length)": lambda: {
        "h" * 3900 + "a" * 200: 1,
        "h" * 3900 + "b" * 200: 2,
    },
    "a dataclass whose __getattribute__ raises": lambda: DcGetattr(),
    "a dataclass whose __post_init__ sleeps": lambda: DcPostInit(),
    "a dataclass whose __eq__ and __repr__ raise": lambda: DcEqRepr(),
    "a namedtuple whose _make raises": lambda: NtMakeRaises("x" * 5000, 1),
    "a tuple subclass with its own __new__": lambda: TupleCustomNew("x" * 5000, 1),
    "a list subclass whose iteration raises": lambda: HostileList(["x" * 5000]),
    "a dict subclass whose items raise": lambda: HostileDict(a="x" * 5000),
    "an object whose repr sleeps": lambda: SleepyRepr(),
    "an object whose repr allocates 100 MB": lambda: AllocatingRepr(),
    "a dict with a key whose __eq__ raises": lambda: {RaisingEq(): 1, "a": "x" * 5000},
    "a set holding such an object": lambda: {RaisingEq(), "x" * 5000},
    "an enum member": lambda: Color.RED,
    "a tuple key with a long text": lambda: {("x" * 5000, 1): 1},
    "hostile str subclasses as dict keys": lambda: {HostileStr("k" * 5000): HostileStr("v" * 5000)},
    "a class (not an instance)": lambda: DcEqRepr,
    "a complex number": lambda: complex(1e308, -1e308),
    "a frozenset": lambda: frozenset({"x" * 5000, 1}),
    "a range": lambda: range(10**18),
    "a slice": lambda: slice("x" * 5000, None),
    "a Decimal": lambda: decimal.Decimal("1E+999999"),
    "a Fraction": lambda: fractions.Fraction(PAST_INT, 3),
    "a datetime": lambda: datetime.datetime(2020, 1, 1, tzinfo=datetime.UTC),
    "a path": lambda: pathlib.PurePosixPath("p" * 5000),
    "a function": lambda: lambda: "x" * 5000,
    "an exception instance": lambda: ValueError("x" * 5000),
    "a generator": lambda: (c * 5000 for c in "ab"),
    "a plain object": lambda: object(),
    "Ellipsis": lambda: ...,
    "NotImplemented": lambda: NotImplemented,
    "bytes of 5000": lambda: b"\xff" * 5000,
    "a tuple of texts": lambda: ("t" * 3000, "u" * 3000),
    "dict keys": lambda: {"k" * 5000: 1, "j" * 5000: 2}.keys(),
    "dict values": lambda: {1: "v" * 5000, 2: "w" * 5000}.values(),
    "dict items": lambda: {"k" * 5000: "v" * 5000}.items(),
}

NAME_LIKE = set(NAMES)


DECLARATION = [
    *NAMES,
    "an int of 100000 digits",
    "an int of 5000 digits",
    "a negative int of 5000 digits",
    "an int of 13000 bits",
    "an int of 100000 bits",
    "nan",
    "inf",
    "-inf",
    "none",
    "true",
    "bytes of 10 MB",
    "an enum member",
]
"""The hostile values of a declaration (a pairing author's, read by the assembly checks and the registry): the
texts of every awkward kind, and the scalars that could stand where a name should. Not objects whose hash or
equality raises: a declaration that holds one is not a text a check can be asked to bound."""


def register_hostile(label: str, build: Callable[[], Any], *, name_like: bool = False) -> None:
    """Add a hostile value (a package's own) to the generator; `name_like` puts it among the names."""
    if label in HOSTILE:
        raise ValueError(f"a hostile value {label!r} is already registered")
    HOSTILE[label] = build
    if name_like:
        NAMES[label] = build  # type: ignore[assignment]
        NAME_LIKE.add(label)


def canon(x: Any, depth: int = 0) -> Any:
    """A comparable, method-free picture of a bounded value (a NaN equals a NaN; a hostile object is its identity),
    for asserting that bounding twice is bounding once: reads fields through `object.__getattribute__`, never a
    method of the value."""
    t = type(x)
    if depth > 150:
        return ("deep",)
    if x is None or t in (bool, int):
        return ("v", t.__name__, x)
    if issubclass(t, enum.Enum):
        return ("enum", t.__name__, id(x))
    if issubclass(t, str):
        name = (
            "str" if t.__name__ == "_More" else t.__name__
        )  # the last entry of a cut container is a plain text
        return ("str", name, str.__getitem__(x, slice(None)))
    if issubclass(t, float):
        return ("float", float.__repr__(x))
    if issubclass(t, int):
        return ("int", t.__name__, int.__add__(x, 0))
    if issubclass(t, dict):
        return (
            "dict",
            t.__name__,
            tuple((canon(k, depth + 1), canon(v, depth + 1)) for k, v in dict.items(x)),
        )
    if issubclass(t, (list, tuple)):
        base = list if issubclass(t, list) else tuple
        return ("seq", t.__name__, tuple(canon(v, depth + 1) for v in base.__iter__(x)))
    if issubclass(t, (set, frozenset)):
        base = set if issubclass(t, set) else frozenset
        return (
            "set",
            t.__name__,
            tuple(sorted(repr(canon(v, depth + 1)) for v in base.__iter__(x))),
        )
    if hasattr(t, "__dataclass_fields__") and not issubclass(t, type):
        fields = dataclasses.fields(t)
        return (
            "dc",
            t.__name__,
            tuple(canon(object.__getattribute__(x, f.name), depth + 1) for f in fields),
        )
    return ("atom", id(x))
