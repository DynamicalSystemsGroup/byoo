"""A corpus of ordinary states for the version tests (the reviewer's probe `corpus.py` of the A18b review, made a helper).

`named()` are hand-made states whose version never depended on the identity of a value, on the order a set was filled
in or on the interpreter's hash seed (sets here hold whole numbers of one digit): each is held as a record's `note`, and
its version is pinned at 07bfeb32, the commit before the version text was first changed. `later()` are states that
commit raised for, pinned at the head the version text was changed from (2819af2d); `tuple_keys()` have a tuple key,
whose text may change; `seeded()` are 300 random states pinned at 07bfeb32.
"""

from __future__ import annotations

import collections
import datetime
import decimal
import fractions
import ipaddress
import pathlib
import random
import uuid

from support import sizes


def _cycle():
    out: list = [1]
    out.append(out)
    return {"c": out}


def named():
    return {
        "empty": {},
        "nested": {"a": {"b": [1, (2, 3), {"c": None}]}},
        "digit sets": {"s": {1, 2, 3}, "f": frozenset({5, 7}), "e": set(), "ef": frozenset()},
        "numbers": {
            "i": 1,
            "b": True,
            "f": 1.5,
            "nan": float("nan"),
            "inf": float("inf"),
            "ninf": -float("inf"),
            "neg0": -0.0,
            "big": 10**4000,
            "big2": -(10**4200),
            "c": 1 + 2j,
        },
        "unicode": {"é": "ü\u2028\U0001f600", "\x00": "\x1b"},
        "bytes": {"b": b"\x00\xff", "ba": bytearray(b"ab")},
        "dates": {
            "d": datetime.date(2026, 1, 2),
            "dt": datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=datetime.UTC),
            "t": datetime.time(1, 2),
            "td": datetime.timedelta(1),
        },
        "standard kinds": {
            "d": decimal.Decimal("1.50"),
            "fr": fractions.Fraction(1, 3),
            "u": uuid.UUID(int=7),
            "p": pathlib.PurePosixPath("a/b"),
            "ip": ipaddress.ip_address("::1"),
            "r": range(3),
            "sl": slice(1, 2),
        },
        "int keys": {1: "a", 2: "b", 10: "c"},
        "float keys": {1.5: 1, 2.5: 2},
        "truth keys": {True: 1, False: 2},
        "none key": {None: 1},
        "ordered": {"o": collections.OrderedDict(b=1, a=2)},
        "default": {"d": collections.defaultdict(list, k=[1])},
        "ellipsis": {"e": ...},
    }


def later():
    """States the commit before raised for (07bfeb32): their versions are pinned at the head the version text was changed
    from (2819af2d), where a key JSON cannot write, mixed keys and a list that holds itself were given a text."""
    return {
        "cycle": _cycle(),
        "mixed keys": {1: "a", "b": 2},
        "int keys beside a text key of the record": {"type": "x", 1: "a"},
        "huge whole number key": {sizes.PAST_INT_DIGITS: 1},
        "huge whole number": [sizes.PAST_INT_DIGITS, {"n": -(sizes.PAST_INT_DIGITS)}],
    }


def tuple_keys():
    """States with a tuple key, whose text may differ from the head's in a mapping that has whole-number keys."""
    return {
        "tuple keys": {(1, 2): "a", (0,): "b"},
        "tuple key beside plain keys": {"x": {"k": 1}, (1, 2): 0},
        "tuple keys of texts": {("a", "b"): 1, ("a",): 2},
    }


def _gen(rnd, depth=0):
    k = rnd.randrange(8)
    if depth > 3 or k < 3:
        return rnd.choice([1, "x", None, 1.5, True, b"b", (1, 2)])
    if k == 3:
        return [_gen(rnd, depth + 1) for _ in range(rnd.randrange(4))]
    if k == 4:
        return {
            rnd.choice(["a", "b", "c", "d"]): _gen(rnd, depth + 1) for _ in range(rnd.randrange(4))
        }
    if k == 5:
        return tuple(_gen(rnd, depth + 1) for _ in range(3))
    if k == 6:
        return {rnd.choice([1, 2, 3]): _gen(rnd, depth + 1) for _ in range(rnd.randrange(3))}
    return {1, 2}


def seeded(seed=1, n=300):
    rnd = random.Random(seed)
    return [{"x": _gen(rnd)} for _ in range(n)]
