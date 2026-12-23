"""Pairs of states that are not the same state and once had the same version (the collision matrix of A18f).

`PAIRS` are (label, make_a, make_b): each side is a function that makes a fresh value (a cycle, a set and a deque are made
anew each time), and the two values hold different content. `sig` is an oracle written apart from the version: a
structure that names the kind of every part, so that two values are the same state exactly when their signatures are
equal. `random_value` draws values from a small vocabulary of the kinds that once collided.
"""

from __future__ import annotations

import datetime
import ipaddress
import pathlib
import random
import uuid
import zoneinfo
from collections import Counter, OrderedDict, defaultdict, deque
from decimal import Decimal
from fractions import Fraction


def _self():
    out: list = []
    out.append(out)
    return out


def _d1():
    d = {"k": {}}
    d["k"]["up"] = d
    return d


def _d2():
    d = {"k": {}}
    d["k"]["up"] = d["k"]
    return d


def _ab(second):
    a: dict = {}
    b: dict = {"a": a}
    a["b"] = b
    b["a"] = b if second else a
    return a


def _list_in_list_cycle():
    inner: list = []
    outer = [inner]
    inner.append(outer)
    return outer


def _list_cycle_on_itself():
    inner: list = []
    outer = [inner]
    inner.append(inner)
    return outer


def _tuple_cycle(up):
    inner: list = []
    outer = ({"k": inner},)
    inner.append(outer if up else inner)
    return outer


NOW = datetime.datetime(2026, 1, 2, 3, 4, 5)
KINDS = {
    "bytes": b"ab",
    "bytes empty": b"",
    "byte array": bytearray(b"ab"),
    "complex": 1 + 2j,
    "complex imaginary": 1j,
    "complex nan": complex(0, float("nan")),
    "decimal": Decimal(1),
    "decimal fraction": Decimal("1.50"),
    "fraction": Fraction(1, 2),
    "date": datetime.date(2026, 1, 2),
    "date and time": NOW,
    "date and time with a zone": NOW.replace(tzinfo=datetime.UTC),
    "time": datetime.time(1, 2),
    "duration": datetime.timedelta(1),
    "zone": datetime.UTC,
    "date and time with a database zone": NOW.replace(tzinfo=zoneinfo.ZoneInfo("UTC")),
    "uuid": uuid.UUID(int=1),
    "path": pathlib.PurePosixPath("a/b"),
    "windows path": pathlib.PureWindowsPath("a/b"),
    "address": ipaddress.ip_address("::1"),
    "address v4": ipaddress.ip_address("1.2.3.4"),
    "network": ipaddress.ip_network("10.0.0.0/8"),
    "interface": ipaddress.ip_interface("10.0.0.1/8"),
    "range": range(3),
    "range with a step": range(1, 9, 2),
    "slice": slice(1, 2),
    "ellipsis": ...,
    "not implemented": NotImplemented,
    "set": {1, 2},
    "set of a text": {"a"},
    "set of a text with a quote": {"it's"},
    "empty set": set(),
    "frozen set": frozenset({1, 2}),
    "empty frozen set": frozenset(),
    "deque": deque([1, 2]),
    "deque with a bound": deque([1], maxlen=3),
}
HELD_TEXT = {name: repr(value) for name, value in KINDS.items() if name not in ("deque",)}
HELD_TEXT["deque"] = "<deque [1, 2]>"
HELD_TEXT["deque with a bound"] = "<deque [1] maxlen=3>"


def _text_pairs():
    for name, value in KINDS.items():
        text = HELD_TEXT[name]
        yield (f"{name} and its text", (lambda v=value: _fresh(v)), (lambda t=text: t))
        yield (
            f"the text of {name} and the text with one more angle bracket",
            (lambda t=text: t),
            (lambda t=text: "<" + t),
        )
        yield (
            f"{name} in a list and its text",
            (lambda v=value: [_fresh(v)]),
            (lambda t=text: [t]),
        )
        yield (
            f"{name} in a tuple and its text",
            (lambda v=value: (_fresh(v),)),
            (lambda t=text: (t,)),
        )
        yield (
            f"{name} as a value and its text",
            (lambda v=value: {"k": _fresh(v)}),
            (lambda t=text: {"k": t}),
        )
        if not isinstance(value, (set, bytearray, deque)):
            yield (f"{name} in a set and its text", (lambda v=value: {v}), (lambda t=text: {t}))
            yield (
                f"{name} in a set with another member and its text",
                (lambda v=value: {v, 7}),
                (lambda t=text: {t, 7}),
            )


def _fresh(value):
    if isinstance(value, set | bytearray):
        return value.copy()
    return deque(value, maxlen=value.maxlen) if isinstance(value, deque) else value


PAIRS = [
    ("a whole number key and a text key", lambda: {1: "a"}, lambda: {"1": "a"}),
    ("a float key and a text key", lambda: {1.0: "a"}, lambda: {"1.0": "a"}),
    ("a truth key and a text key", lambda: {True: "a"}, lambda: {"true": "a"}),
    ("a none key and a text key", lambda: {None: "a"}, lambda: {"null": "a"}),
    ("a whole number key and a float key", lambda: {1: "a"}, lambda: {1.0: "a"}),
    ("a whole number key and a truth key", lambda: {1: "a"}, lambda: {True: "a"}),
    ("a whole number key in a list", lambda: [{1: 2}], lambda: [{"1": 2}]),
    ("a whole number key below", lambda: {"x": {1: 2}}, lambda: {"x": {"1": 2}}),
    ("a tuple and a list", lambda: (1, 2), lambda: [1, 2]),
    ("an empty tuple and an empty list", lambda: (), list),
    ("a tuple in a mapping and a list", lambda: {"a": (1,)}, lambda: {"a": [1]}),
    ("a tuple in a list and a list", lambda: [(1, 2)], lambda: [[1, 2]]),
    ("a tuple in a tuple and a list in a tuple", lambda: ((1,),), lambda: ([1],)),
    ("a tuple of a tuple and a list", lambda: ((1,), 2), lambda: [(1,), 2]),
    (
        "a tuple and the mapping the tuple is written as",
        lambda: (1, 2),
        lambda: {"<tuple>": [1, 2]},
    ),
    (
        "a tuple and the mapping with one more angle bracket",
        lambda: {"<tuple>": [1]},
        lambda: {"<<tuple>": [1]},
    ),
    ("a tuple key and a text key", lambda: {(1, 2): "a"}, lambda: {"[1, 2]": "a"}),
    ("a tuple member and a text member", lambda: {(1, 2)}, lambda: {"[1, 2]"}),
    ("a set and a list", lambda: {1, 2}, lambda: [1, 2]),
    ("a deque and a list", lambda: deque([1, 2]), lambda: [1, 2]),
    ("a set and a frozen set", lambda: {1, 2}, lambda: frozenset({1, 2})),
    ("a set and a deque", lambda: {1, 2}, lambda: deque([1, 2])),
    ("a set of a decimal and of its text", lambda: {Decimal(1)}, lambda: {"Decimal('1')"}),
    ("a set of a fraction and of its text", lambda: {Fraction(1, 2)}, lambda: {"Fraction(1, 2)"}),
    ("a set of a frozen set and of its text", lambda: {frozenset({1})}, lambda: {"frozenset({1})"}),
    (
        "a set of a date and of its text",
        lambda: {datetime.date(2026, 1, 2)},
        lambda: {"datetime.date(2026, 1, 2)"},
    ),
    (
        "a set of a decimal and of the text of a decimal in a pair",
        lambda: {Decimal(1), 2},
        lambda: {"Decimal('1')", 2},
    ),
    (
        "a frozen set of a decimal and of its text",
        lambda: frozenset({Decimal(1)}),
        lambda: frozenset({"Decimal('1')"}),
    ),
    (
        "a set of a text with a quote and of a decimal",
        lambda: {"Decimal('1')"},
        lambda: {Decimal(1)},
    ),
    ("a bytes and a set of it", lambda: b"a", lambda: {b"a"}),
    ("a one and a float one", lambda: 1, lambda: 1.0),
    ("a one and a truth value", lambda: 1, lambda: True),
    ("a none and its name", lambda: None, lambda: "null"),
    ("a counter and a mapping", lambda: Counter(a=1), lambda: {"a": 1}),
    ("an empty counter and an empty mapping", lambda: Counter(), dict),
    ("an ordered mapping and a mapping", lambda: OrderedDict(a=1), lambda: {"a": 1}),
    ("an empty ordered mapping and an empty mapping", lambda: OrderedDict(), dict),
    ("a default mapping and a mapping", lambda: defaultdict(list, a=1), lambda: {"a": 1}),
    ("an empty default mapping and an empty mapping", lambda: defaultdict(list), dict),
    (
        "a default mapping with no factory and a mapping",
        lambda: defaultdict(None, a=1),
        lambda: {"a": 1},
    ),
    ("default mappings of two factories", lambda: defaultdict(list), lambda: defaultdict(dict)),
    (
        "a default mapping with a factory and with none",
        lambda: defaultdict(list),
        lambda: defaultdict(None),
    ),
    ("a counter and an ordered mapping", lambda: Counter(a=1), lambda: OrderedDict(a=1)),
    ("a counter and a default mapping", lambda: Counter(a=1), lambda: defaultdict(int, a=1)),
    (
        "an ordered mapping and a default mapping",
        lambda: OrderedDict(a=1),
        lambda: defaultdict(int, a=1),
    ),
    (
        "ordered mappings in two orders",
        lambda: OrderedDict([("a", 1), ("b", 2)]),
        lambda: OrderedDict([("b", 2), ("a", 1)]),
    ),
    (
        "a counter of whole number keys and of text keys",
        lambda: Counter({1: 1}),
        lambda: Counter({"1": 1}),
    ),
    ("a counter in a list and a mapping in a list", lambda: [Counter(a=1)], lambda: [{"a": 1}]),
    (
        "a counter as a value and a mapping with its tag",
        lambda: {"k": Counter(a=1)},
        lambda: {"k": {"<Counter>": {"a": 1}}},
    ),
    ("a mapping with a tag name and a tag", lambda: {"<Counter>": {"a": 1}}, lambda: Counter(a=1)),
    (
        "a mapping whose key is a tag and its escape",
        lambda: {"<Counter>": 1},
        lambda: {"<<Counter>": 1},
    ),
    (
        "a mapping whose key is the pairs tag and its escape",
        lambda: {"<pairs>": 1},
        lambda: {"<<pairs>": 1},
    ),
    ("a self holding mapping and a mapping that holds the one that holds it", _d1, _d2),
    (
        "a mapping in a cycle of two and one that holds itself",
        lambda: _ab(False),
        lambda: _ab(True),
    ),
    (
        "a list holding itself and a list holding a list that holds that list",
        _self,
        _list_in_list_cycle,
    ),
    (
        "a list in a list that holds the outer one and the inner one",
        _list_in_list_cycle,
        _list_cycle_on_itself,
    ),
    (
        "a cycle through a tuple to the tuple and to the list",
        lambda: _tuple_cycle(True),
        lambda: _tuple_cycle(False),
    ),
    ("a cycle marker without a depth and with one", lambda: "<a cycle>", lambda: "<a cycle 0>"),
    ("the marker of a cycle and its text", _self, lambda: ["<a cycle 0>"]),
    ("the marker of a cycle and its text, deeper", _d1, lambda: {"k": {"up": "<a cycle 1>"}}),
    (
        "the marker of a cycle and its text with one more angle bracket",
        lambda: "<a cycle 1>",
        lambda: "<<a cycle 1>",
    ),
    (
        "a mapping that holds itself and a text of the marker",
        lambda: _d2(),
        lambda: {"k": {"up": "<a cycle 0>"}},
    ),
    *_text_pairs(),
]


def sig(v):
    """What `v` is, kind by kind, as a structure whose equality is the equality of states (an oracle for the version)."""
    t = type(v)
    if t is dict:
        return ("dict", frozenset((sig(k), sig(m)) for k, m in v.items()))
    if t is Counter:
        return ("Counter", frozenset((sig(k), sig(m)) for k, m in v.items()))
    if t is OrderedDict:
        return ("OrderedDict", tuple((sig(k), sig(m)) for k, m in v.items()))
    if t is defaultdict:
        name = None if v.default_factory is None else v.default_factory.__name__
        return ("defaultdict", name, frozenset((sig(k), sig(m)) for k, m in v.items()))
    if t is list or t is tuple or t is deque:
        return (t.__name__, tuple(sig(m) for m in v), getattr(v, "maxlen", None))
    if t is set or t is frozenset:
        return (t.__name__, frozenset(sig(m) for m in v))
    if t is float:
        return ("float", repr(v))
    if t is str or t is int or t is bool or v is None:
        return (t.__name__, v)
    return (t.__name__, repr(v))


TEXTS = (
    "a",
    "1",
    "null",
    "true",
    "1.0",
    "<tuple>",
    "<Counter>",
    "<pairs>",
    "<a cycle 0>",
    "<deque [1]>",
    "{1}",
    "{'a'}",
    "set()",
    "b'a'",
    "(1+2j)",
    "Decimal('1')",
    "frozenset({1})",
    "datetime.date(2026, 1, 2)",
    "Ellipsis",
    "[1]",
)
LEAVES = (
    *TEXTS,
    *(f"<{t}" for t in TEXTS[5:]),
    0,
    1,
    2,
    True,
    False,
    None,
    1.0,
    1.5,
    b"a",
    1j,
    Decimal(1),
    Fraction(1, 2),
    datetime.date(2026, 1, 2),
    range(2),
    ...,
)


def random_value(rnd: random.Random, depth: int = 0, hashable: bool = False):
    k = rnd.randrange(14 if depth < 3 else 2)
    if k < 2:
        return rnd.choice(LEAVES)
    if k < 4:
        n = rnd.randrange(3)
        return tuple(random_value(rnd, depth + 1, hashable) for _ in range(n))
    if k < 6 and not hashable:
        return [random_value(rnd, depth + 1) for _ in range(rnd.randrange(3))]
    if k < 8 and not hashable:
        items = [(_key(rnd, depth), random_value(rnd, depth + 1)) for _ in range(rnd.randrange(3))]
        kind = rnd.choice([dict, dict, Counter, OrderedDict, "default list", "default none"])
        if kind == "default list":
            return defaultdict(list, items)
        if kind == "default none":
            return defaultdict(None, items)
        return Counter(dict(items)) if kind is Counter else kind(items)
    if k < 10:
        return frozenset(_leaf_or_tuple(rnd, depth) for _ in range(rnd.randrange(3)))
    if k < 12 and not hashable:
        return {_leaf_or_tuple(rnd, depth) for _ in range(rnd.randrange(3))}
    if not hashable:
        return deque(
            (random_value(rnd, depth + 1) for _ in range(rnd.randrange(3))),
            maxlen=rnd.choice([None, 4]),
        )
    return rnd.choice(LEAVES)


def _leaf_or_tuple(rnd, depth):
    return random_value(rnd, depth + 2, True)


def _key(rnd, depth):
    return rnd.choice([*TEXTS, 0, 1, 1.0, True, None, (1,), (), frozenset({1})])
