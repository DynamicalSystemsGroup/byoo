"""The shape matrix of the coupling call values (WP6b-A14f-1): every public entry point of the coupling part handed
every shape of value an honest caller could hand it, and the hostile ones.

`CASES` maps a name to a function without arguments that makes one call and returns a plain outcome (or raises). The
file is run by two readers: `test_coupling_parent_matrix.py` (in process, against the outcomes recorded at the parent,
`matrix_a14f1_parent.json`) and the shared tool `work-packages/briefs/parent-differential/differential.py`, which
runs it on a scratch copy of the parent and on the head. It imports nothing of `tests`, so both can load it by path.

Entry points: `derive_status`, `StatusSet.rank` and `in`, `TierSet.stricter` and `in`, `CouplingError`,
`HypotheticalRefused`, `overlay`, `evaluate_as_if`, `Evaluator.evaluate` (findings, status_of, as_if), `check` and
`verify_couplings` (couplings, facts), `Evaluator(...)`, and the declaration classes built by hand.
"""

# ruff: noqa: PLC3002, PIE807, C417, PLE0643  (a matrix of one-line cases: the lambdas are the cases)

from __future__ import annotations

import collections
import enum
import hashlib
import itertools
import types
import unittest.mock as um
from collections import deque, namedtuple

from byoo.coupling import (
    Coupling,
    CouplingError,
    Evaluator,
    Facts,
    Finding,
    HypotheticalRefused,
    OwnConstraint,
    Reason,
    Rung,
    StatusSet,
    TierSet,
    check,
    derive_status,
    evaluate_as_if,
    overlay,
    verify_couplings,
)

TYPE = "plant"
STATUSES = ("seed", "sprout", "bud", "bloom")
FACTS = Facts(
    statuses={TYPE: StatusSet(STATUSES)},
    tiers=TierSet(("block", "flag", "note")),
    constraints={
        "c1": OwnConstraint("flag", "soft"),
        "c2": OwnConstraint("block", "hard"),
        "c3": OwnConstraint("note", "soft"),
    },
    derived=frozenset({"d1"}),
    written_by={"d1": ()},
)
TH = Coupling("th-c1", "threshold", "c1", TYPE, "c1 applies from bud", threshold="bud")
LD = Coupling(
    "ld-c3",
    "ladder",
    "c3",
    TYPE,
    "c3 is graded",
    ladder=(Rung("sprout", "note"), Rung("bloom", None)),
)
CPL = (TH, LD)
EV = Evaluator(CPL, FACTS)
ORDER = StatusSet(STATUSES)
RECORDED = {"r1": "bud", "r2": "sprout", "r3": "seed", "r4": "bloom"}
FINDINGS = [Finding("c1", "r1"), Finding("c3", "r2"), Finding("c2", "r3"), Finding("c1", "r4")]


class Tint(str, enum.Enum):
    """A str enumeration: a status, a constraint and a record id are members of it."""

    seed = "seed"
    bud = "bud"
    bloom = "bloom"
    c1 = "c1"
    c2 = "c2"
    c3 = "c3"
    r1 = "r1"
    r4 = "r4"
    block = "block"
    flag = "flag"


class SStr(str):
    """A str subclass that overrides what a str answers."""

    __hash__ = str.__hash__

    def __str__(self):
        return "other"

    def __repr__(self):
        return "'other'"


class EqStr(str):
    """A str subclass whose equality is its own."""

    __hash__ = str.__hash__

    def __eq__(self, other):
        return str.__eq__(self, other)


Pair = namedtuple("Pair", "record status")
Many = namedtuple("Many", "record status extra")


class Indexed:
    """A pair that is read by index and unpacks by index (no `__iter__`)."""

    def __init__(self, record, status):
        self._held = (record, status)

    def __getitem__(self, i):
        return self._held[i]


class Desk:
    """A finding whose two parts are properties."""

    constraint = property(lambda self: "c1")
    record = property(lambda self: "r1")


class SubFinding(Finding):
    pass


class Slotted:
    __slots__ = ("constraint", "record")

    def __init__(self, constraint, record):
        self.constraint, self.record = constraint, record


def named_long():
    """An instance of a class whose name is a million characters: every message of the interpreter that names the
    type of a value (not iterable, no attribute, not callable) holds it."""
    return type("N" * 10**6, (), {})()


def named_odd():
    """An instance of a class whose name holds a newline and an escape."""
    return type("T\nU\x1b[31m", (), {})()


def norm(value):
    """A plain, address-free form of an outcome."""
    if isinstance(value, um.NonCallableMock):
        return "<mock>"
    if type(value) is object:
        return "<object>"
    if isinstance(value, tuple):
        return tuple(norm(v) for v in value)
    if isinstance(value, list):
        return [norm(v) for v in value]
    return value


def graded(findings, status_of=RECORDED.get, **kw):
    return norm(EV.evaluate(findings, status_of, **kw))


def reasons_of(call):
    """The reasons of a refused declaration (data), or what the call returned."""
    try:
        return ("ok", call())
    except CouplingError as error:
        return (
            "refused",
            [str(r) for r in error.reasons] if len(error.reasons) < 40 else len(error.reasons),
        )


CASES: dict = {}


def case(name):
    def register(fn):
        CASES[name] = fn
        return fn

    return register


def many(prefix, shapes, call):
    """One case for each shape: `call(shape)`. A set has no order the outcome could pin: its outcome is sorted."""
    for k, make in shapes.items():
        if k in ("set", "frozenset"):
            CASES[f"{prefix}:{k}"] = lambda make=make: sorted(map(repr, call(make())))
        else:
            CASES[f"{prefix}:{k}"] = lambda make=make: call(make())


# ---- iterables ----------------------------------------------------------------------------------------------
def iterables(items):
    items = list(items)
    return {
        "list": lambda: list(items),
        "tuple": lambda: tuple(items),
        "set": lambda: set(items),
        "frozenset": lambda: frozenset(items),
        "deque": lambda: deque(items),
        "generator": lambda: (x for x in items),
        "iterator": lambda: iter(items),
        "map": lambda: map(lambda x: x, items),
        "chain": lambda: itertools.chain(items, []),
        "dict keys": lambda: dict.fromkeys(items).keys(),
        "dict": lambda: dict.fromkeys(items),
        "str": lambda: "".join(map(str, items)),
        "bytes": lambda: b"seed",
        "none": lambda: None,
        "int": lambda: 5,
        "empty": lambda: [],
        "range": lambda: range(3),
        "long type name": named_long,
        "odd type name": named_odd,
    }


# ---- derive_status ------------------------------------------------------------------------------------------
many("derive:asserting", iterables(["bud", "seed", "bloom"]), lambda v: derive_status(ORDER, v))
many("derive:asserting-one", iterables(["bloom"]), lambda v: derive_status(ORDER, v))
STATUS_VALUES = {
    "str": "bud",
    "outside": "gone",
    "enum member": Tint.bud,
    "enum outside": Tint.c1,
    "str subclass": SStr("bud"),
    "eq str": EqStr("bud"),
    "int": 5,
    "none": None,
    "list": ["bud"],
    "dict": {"a": 1},
    "empty str": "",
    "long": "n" * 10**6,
    "newline": "a\nb",
    "bytes": b"bud",
    "object": object(),
}
for key, value in STATUS_VALUES.items():
    CASES[f"derive:one:{key}"] = lambda value=value: derive_status(ORDER, [value])
    CASES[f"derive:two:{key}"] = lambda value=value: derive_status(ORDER, ["sprout", value])
    CASES[f"derive:two-first:{key}"] = lambda value=value: derive_status(ORDER, [value, "sprout"])
    CASES[f"derive:never-asked:{key}"] = lambda value=value: derive_status(ORDER, [])
    CASES[f"derive:returned:{key}"] = lambda value=value: derive_status(
        StatusSet((value,)), [value]
    )


class DuckOrder:
    """An order that is no StatusSet but answers `in`, `rank` and `names`."""

    names = STATUSES

    def __contains__(self, status):
        return status in STATUSES

    def rank(self, status):
        return STATUSES.index(status)


class OnlyContains:
    def __contains__(self, status):
        return True


class OnlyRank:
    names = STATUSES

    def rank(self, status):
        return STATUSES.index(status)


class IterOrder:
    """An order that is iterable (so `in` works) but has no rank."""

    def __iter__(self):
        return iter(STATUSES)


class SubStatusSet(StatusSet):
    pass


ORDERS = {
    "status set": lambda: ORDER,
    "subclass": lambda: SubStatusSet(STATUSES),
    "list names": lambda: StatusSet(list(STATUSES)),
    "str names": lambda: StatusSet("seedsproutbud"),
    "set names": lambda: StatusSet(set(STATUSES)),
    "deque names": lambda: StatusSet(deque(STATUSES)),
    "generator names": lambda: StatusSet(s for s in STATUSES),
    "none names": lambda: StatusSet(None),
    "int names": lambda: StatusSet(5),
    "dict names": lambda: StatusSet(dict.fromkeys(STATUSES)),
    "empty names": lambda: StatusSet(()),
    "duck class": DuckOrder,
    "only contains": OnlyContains,
    "only rank": OnlyRank,
    "iterable no rank": IterOrder,
    "namespace": lambda: types.SimpleNamespace(names=STATUSES, rank=STATUSES.index),
    "mock": um.Mock,
    "magicmock": um.MagicMock,
    "autospec": lambda: um.create_autospec(StatusSet, instance=True),
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "seedbud",
    "list": lambda: list(STATUSES),
    "tuple": lambda: STATUSES,
    "dict": lambda: dict.fromkeys(STATUSES),
    "object": object,
    "long type name": named_long,
    "odd type name": named_odd,
}
for key, make in ORDERS.items():
    for label, asserting in (
        ("one", ["bud"]),
        ("many", ["bud", "seed"]),
        ("none", []),
        ("out", ["x"]),
    ):
        CASES[f"derive:order:{key}:{label}"] = lambda make=make, asserting=asserting: derive_status(
            make(), asserting
        )

# ---- StatusSet / TierSet -------------------------------------------------------------------------------------
NAMES_SHAPES = {
    "tuple": lambda: STATUSES,
    "list": lambda: list(STATUSES),
    "set": lambda: set(STATUSES),
    "frozenset": lambda: frozenset(STATUSES),
    "str": lambda: "seed sprout bud bloom",
    "deque": lambda: deque(STATUSES),
    "dict": lambda: dict.fromkeys(STATUSES),
    "namedtuple": lambda: collections.namedtuple("N", "a b c d")(*STATUSES),
    "generator": lambda: (s for s in STATUSES),
    "iterator": lambda: iter(STATUSES),
    "range": lambda: range(4),
    "none": lambda: None,
    "int": lambda: 5,
    "empty": lambda: (),
    "bytes": lambda: b"seed",
    "long tuple": lambda: tuple(f"s{k}" for k in range(5000)),
    "str subclass names": lambda: (SStr("seed"), SStr("bud")),
    "enum names": lambda: (Tint.seed, Tint.bud),
    "mixed": lambda: ("seed", 5, None, ["x"]),
    "object": object,
    "mock": um.MagicMock,
    "long type name": named_long,
    "odd type name": named_odd,
}
PROBES = {
    "member": "bud",
    "second": "sprout",
    "non-member": "gone",
    "enum member": Tint.bud,
    "enum non-member": Tint.c1,
    "str subclass": SStr("bud"),
    "eq str": EqStr("bud"),
    "int": 5,
    "none": None,
    "list": ["bud"],
    "dict": {},
    "empty": "",
    "long": "n" * 10**6,
    "newline": "a\nb",
    "bytes": b"bud",
    "object": object(),
    "tuple": ("bud",),
    "long type name": named_long(),
    "odd type name": named_odd(),
}
for nk, nmake in NAMES_SHAPES.items():
    for pk, probe in PROBES.items():
        CASES[f"statusset:in:{nk}:{pk}"] = lambda nmake=nmake, probe=probe: (
            probe in StatusSet(nmake())
        )
        CASES[f"statusset:rank:{nk}:{pk}"] = lambda nmake=nmake, probe=probe: StatusSet(
            nmake()
        ).rank(probe)
        CASES[f"tierset:in:{nk}:{pk}"] = lambda nmake=nmake, probe=probe: probe in TierSet(nmake())
        CASES[f"tierset:stricter:{nk}:{pk}"] = lambda nmake=nmake, probe=probe: TierSet(
            nmake()
        ).stricter(probe, "bloom")
        CASES[f"tierset:stricter-b:{nk}:{pk}"] = lambda nmake=nmake, probe=probe: TierSet(
            nmake()
        ).stricter("seed", probe)
CASES["statusset:rank:long list names"] = lambda: StatusSet([f"s{k}" for k in range(5000)]).rank(
    "s4999"
)
CASES["statusset:equal"] = lambda: (
    StatusSet(("a",)) == StatusSet(("a",)),
    StatusSet(("a",)) == TierSet(("a",)),
)
CASES["statusset:frozen"] = lambda: setattr(StatusSet(("a",)), "names", ())
CASES["statusset:hashed"] = lambda: hash(StatusSet(("a",))) == hash(StatusSet(("a",)))
CASES["statusset:unhashable names hashed"] = lambda: hash(StatusSet(["a"]))
CASES["ownconstraint:any values"] = lambda: (
    OwnConstraint(5, None),
    OwnConstraint(["a"], {}),
    OwnConstraint("a"),
)
CASES["tierset:any values"] = lambda: (TierSet(None), TierSet(5), TierSet(object).names is object)

# ---- CouplingError / Reason ----------------------------------------------------------------------------------
R1 = Reason("RR-1", "found one", "somewhere", "something")


def error_data(make_reasons):
    error = CouplingError(make_reasons())
    return (
        len(error.reasons),
        error.reasons == tuple(error.reasons),
        str(error) if len(str(error)) < 4000 else "long",
    )


REASON_SHAPES = {
    "list": lambda: [R1, R1],
    "tuple": lambda: (R1,),
    "set": lambda: {R1},
    "generator": lambda: (r for r in [R1, R1]),
    "iterator": lambda: iter([R1]),
    "deque": lambda: deque([R1]),
    "empty list": lambda: [],
    "empty tuple": lambda: (),
    "empty generator": lambda: iter(()),
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "abc",
    "bytes": lambda: b"ab",
    "dict": lambda: {"a": 1},
    "list of str": lambda: ["a", "b"],
    "list of int": lambda: [5, 6],
    "list of none": lambda: [None],
    "list of empty str": lambda: [""],
    "list of mixed": lambda: [R1, "plain", 5, None, ("t",), ["l"]],
    "one reason one empty": lambda: [R1, ""],
    "sstr reason": lambda: [Reason(SStr("RR-3"), "f", "w", "r")],
    "enum reason": lambda: [Reason(Tint.bud, "f", "w", "r")],
    "mock": um.MagicMock,
    "object": object,
    "newline": lambda: ["a\nb", "c"],
    "long type name": named_long,
    "odd type name": named_odd,
}
for k, make in REASON_SHAPES.items():
    CASES[f"couplingerror:{k}"] = lambda make=make: error_data(make)
for n in (999, 1000, 1001, 5000):
    CASES[f"couplingerror:{n} reasons"] = lambda n=n: len(
        CouplingError(
            Reason("RR-1", f"found {k}", "somewhere", "something") for k in range(n)
        ).reasons
    )
    CASES[f"couplingerror:{n} ints"] = lambda n=n: len(CouplingError([5] * n).reasons)
    CASES[f"couplingerror:{n} dicts"] = lambda n=n: len(
        CouplingError([{"a": k} for k in range(n)]).reasons
    )
CASES["couplingerror:is a value error"] = lambda: isinstance(CouplingError([R1]), ValueError)
CASES["couplingerror:long reason"] = lambda: len(CouplingError(["x" * 10**6]).reasons)
CASES["couplingerror:reason parts long"] = lambda: len(
    CouplingError([Reason("RR-1", "f" * 10**6, "w", "r")]).reasons
)
CASES["reason:str of an sstr id"] = lambda: str(Reason(SStr("RR-3"), "f", "w", "r"))
CASES["reason:str of an enum id"] = lambda: str(Reason(Tint.bud, "f", "w", "r"))
CASES["reason:str"] = lambda: str(R1)
CASES["reason:non-str parts"] = lambda: str(Reason(5, 6, 7, 8))

# ---- HypotheticalRefused / overlay -----------------------------------------------------------------------------
REFUSED_SHAPES = {
    "reason": lambda: R1,
    "str": lambda: "refused",
    "int": lambda: 5,
    "none": lambda: None,
    "list": lambda: [R1],
    "mock": um.MagicMock,
    "object": object,
    "empty str": lambda: "",
    "newline": lambda: "a\nb",
    "sstr": lambda: SStr("x"),
}
for k, make in REFUSED_SHAPES.items():
    if k not in ("mock", "object"):
        CASES[f"refused:{k}"] = lambda make=make: (lambda r: (norm(r.reason), str(r)))(
            HypotheticalRefused(make())
        )
CASES["refused:mock"] = lambda: type(HypotheticalRefused(um.MagicMock()).reason).__name__
CASES["refused:object"] = lambda: type(HypotheticalRefused(object()).reason).__name__
CASES["refused:long str"] = lambda: HypotheticalRefused("x" * 10**6).reason == "x" * 10**6
CASES["refused:long reason"] = lambda: HypotheticalRefused(
    Reason("RR", "f" * 10**6, "w", "r")
).reason.found[:10]
CASES["refused:is a value error"] = lambda: isinstance(HypotheticalRefused(R1), ValueError)

SOURCES = {
    "dict get": lambda: RECORDED.get,
    "lambda": lambda: lambda r: "sprout",
    "dict getitem": lambda: RECORDED.__getitem__,
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "bud",
    "dict": lambda: dict(RECORDED),
    "mock": lambda: um.Mock(return_value="bud"),
    "magicmock": lambda: um.MagicMock(return_value="bud"),
    "mock side effect": lambda: um.Mock(side_effect=lambda r: "seed"),
    "mock raising": lambda: um.Mock(side_effect=TypeError("its own")),
    "mock raising key": lambda: um.Mock(side_effect=KeyError("its own")),
    "class instance": lambda: type("S", (), {"__call__": lambda self, r: "bud"})(),
    "namespace": lambda: types.SimpleNamespace(),
    "autospec fn": lambda: um.create_autospec(lambda r: "bud"),
    "raises": lambda: lambda r: 1 / 0,
    "raises type": lambda: lambda r: (_ for _ in ()).throw(TypeError("own")),
    "len": lambda: len,
    "returns enum": lambda: lambda r: Tint.bud,
    "returns sstr": lambda: lambda r: SStr("bud"),
    "returns eqstr": lambda: lambda r: EqStr("bud"),
    "returns outside": lambda: lambda r: "gone",
    "returns none": lambda: lambda r: None,
    "returns list": lambda: lambda r: ["bud"],
    "returns int": lambda: lambda r: 5,
    "returns long": lambda: lambda r: "n" * 10**6,
    "long type name": named_long,
    "odd type name": named_odd,
}
RECORDS = {
    "same": "r1",
    "other": "r2",
    "enum": Tint.r1,
    "sstr": SStr("r1"),
    "int": 5,
    "none": None,
    "list": ["r1"],
    "long": "r" * 10**6,
}
for sk, smake in SOURCES.items():
    for rk, rec in RECORDS.items():
        CASES[f"overlay:{sk}:{rk}"] = lambda smake=smake, rec=rec: norm(
            overlay(smake(), "r1", "bloom")(rec)
        )
        CASES[f"overlay:made-only:{sk}"] = lambda smake=smake: callable(
            overlay(smake(), "r1", "bloom")
        )
for rk, rec in RECORDS.items():
    for stk, st in {
        "str": "bud",
        "enum": Tint.bud,
        "int": 5,
        "none": None,
        "list": ["x"],
        "sstr": SStr("bud"),
    }.items():
        CASES[f"overlay:record:{rk}:{stk}"] = lambda rec=rec, st=st: norm(
            overlay(None, rec, st)(rec)
        )
        CASES[f"overlay:record-other:{rk}:{stk}"] = lambda rec=rec, st=st: norm(
            overlay(None, rec, st)("zz")
        )

EVALUATORS = {
    "evaluator": lambda: EV,
    "namespace": lambda: types.SimpleNamespace(
        evaluate=lambda f, s, *, as_if: ("seen", as_if, list(f))
    ),
    "mock": um.Mock,
    "magicmock": um.MagicMock,
    "autospec": lambda: um.create_autospec(Evaluator, instance=True),
    "class with method": lambda: type(
        "E", (), {"evaluate": lambda self, f, s, *, as_if: ("cls", as_if)}
    )(),
    "classmethod": lambda: type(
        "E", (), {"evaluate": classmethod(lambda cls, f, s, *, as_if: ("cm", as_if))}
    )(),
    "staticmethod": lambda: type(
        "E", (), {"evaluate": staticmethod(lambda f, s, *, as_if: ("sm", as_if))}
    )(),
    "getattr only": lambda: type(
        "E", (), {"__getattr__": lambda self, n: lambda f, s, *, as_if: ("ga", n)}
    )(),
    "evaluate raises": lambda: types.SimpleNamespace(evaluate=lambda f, s, *, as_if: 1 / 0),
    "evaluate raises type": lambda: types.SimpleNamespace(evaluate=lambda f, s, *, as_if: [][0].x),
    "evaluate not callable": lambda: types.SimpleNamespace(evaluate=5),
    "evaluate wrong signature": lambda: types.SimpleNamespace(evaluate=lambda: None),
    "evaluator subclass": lambda: type("Sub", (Evaluator,), {})(CPL, FACTS),
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "evaluate",
    "list": list,
    "object": object,
    "class": lambda: Evaluator,
    "long type name": named_long,
    "odd type name": named_odd,
}
for ek, emake in EVALUATORS.items():
    CASES[f"as_if:evaluator:{ek}"] = lambda emake=emake: norm(
        evaluate_as_if(emake(), FINDINGS, RECORDED.get, "r1", "bloom")
    )
    CASES[f"as_if:evaluator-empty:{ek}"] = lambda emake=emake: norm(
        evaluate_as_if(emake(), [], None, "r1", "bloom")
    )
many(
    "as_if:findings",
    iterables(FINDINGS),
    lambda v: norm(evaluate_as_if(EV, v, RECORDED.get, "r1", "bloom")),
)
for sk, smake in SOURCES.items():
    CASES[f"as_if:source:{sk}"] = lambda smake=smake: norm(
        evaluate_as_if(EV, FINDINGS, smake(), "r1", "bloom")
    )
for rk, rec in RECORDS.items():
    for stk, st in {
        "str": "bloom",
        "outside": "gone",
        "enum": Tint.bloom,
        "enum outside": Tint.c1,
        "int": 5,
        "none": None,
        "list": ["bloom"],
        "dict": {},
        "sstr": SStr("bloom"),
        "eqstr": EqStr("bloom"),
        "long": "n" * 10**6,
    }.items():
        CASES[f"as_if:pair:{rk}:{stk}"] = lambda rec=rec, st=st: norm(
            evaluate_as_if(EV, FINDINGS, RECORDED.get, rec, st)
        )
        CASES[f"as_if:pair-nolaw:{rk}:{stk}"] = lambda rec=rec, st=st: norm(
            evaluate_as_if(EV, [Finding("c2", "r1")], None, rec, st)
        )

# ---- Evaluator.evaluate --------------------------------------------------------------------------------------
many("evaluate:findings", iterables(FINDINGS), lambda v: graded(v))
many(
    "evaluate:findings-nolaw",
    iterables([Finding("c2", "r1"), Finding("c2", "r2")]),
    lambda v: graded(v, None),
)
many(
    "evaluate:findings-with-as-if", iterables(FINDINGS), lambda v: graded(v, as_if=("r1", "bloom"))
)
many("evaluate:findings-one-shot-no-status", iterables(FINDINGS), lambda v: graded(v, None))

FINDING_SHAPES = {
    "finding": lambda: Finding("c1", "r1"),
    "finding subclass": lambda: SubFinding("c1", "r1"),
    "namedtuple": lambda: namedtuple("F", "constraint record")("c1", "r1"),
    "namedtuple more": lambda: namedtuple("F", "constraint record extra")("c1", "r1", 5),
    "namespace": lambda: types.SimpleNamespace(constraint="c1", record="r1"),
    "namespace extra": lambda: types.SimpleNamespace(constraint="c1", record="r1", other=5),
    "properties": Desk,
    "slots": lambda: Slotted("c1", "r1"),
    "class attributes": lambda: type("F", (), {"constraint": "c1", "record": "r1"})(),
    "class itself": lambda: type("F", (), {"constraint": "c1", "record": "r1"}),
    "mock": lambda: um.Mock(constraint="c1", record="r1"),
    "magicmock": lambda: um.MagicMock(constraint="c1", record="r1"),
    "mock bare": um.Mock,
    "magicmock bare": um.MagicMock,
    "autospec": lambda: um.create_autospec(Finding, instance=True),
    "tuple": lambda: ("c1", "r1"),
    "list": lambda: ["c1", "r1"],
    "dict": lambda: {"constraint": "c1", "record": "r1"},
    "str": lambda: "c1",
    "none": lambda: None,
    "int": lambda: 5,
    "only constraint": lambda: types.SimpleNamespace(constraint="c1"),
    "only record": lambda: types.SimpleNamespace(record="r1"),
    "only constraint nolaw": lambda: types.SimpleNamespace(constraint="c2"),
    "no attributes": types.SimpleNamespace,
    "enum constraint": lambda: Finding(Tint.c1, "r1"),
    "enum record": lambda: Finding("c1", Tint.r1),
    "enum both": lambda: Finding(Tint.c1, Tint.r1),
    "sstr constraint": lambda: Finding(SStr("c1"), "r1"),
    "sstr record": lambda: Finding("c1", SStr("r1")),
    "eqstr constraint": lambda: Finding(EqStr("c1"), "r1"),
    "unknown constraint": lambda: Finding("zz", "r1"),
    "int constraint": lambda: Finding(5, "r1"),
    "none constraint": lambda: Finding(None, "r1"),
    "list constraint": lambda: Finding(["c1"], "r1"),
    "tuple constraint": lambda: Finding(("c1",), "r1"),
    "long constraint": lambda: Finding("c" * 10**6, "r1"),
    "newline constraint": lambda: Finding("a\nb", "r1"),
    "int record": lambda: Finding("c1", 5),
    "none record": lambda: Finding("c1", None),
    "list record": lambda: Finding("c1", ["r1"]),
    "unknown record": lambda: Finding("c1", "zz"),
    "long record": lambda: Finding("c1", "r" * 10**6),
    "nolaw int record": lambda: Finding("c2", 5),
    "raising property": lambda: type(
        "F", (), {"constraint": property(lambda s: 1 / 0), "record": "r1"}
    )(),
    "attribute error property": lambda: type(
        "F", (), {"constraint": property(lambda s: s.nope), "record": "r1"}
    )(),
    "long type name": named_long,
    "odd type name": named_odd,
    "long type name constraint": lambda: Finding(named_long(), "r1"),
    "long type name record": lambda: Finding("c1", named_long()),
}
for fk, fmake in FINDING_SHAPES.items():
    CASES[f"evaluate:finding:{fk}"] = lambda fmake=fmake: graded([fmake()])
    CASES[f"evaluate:finding-as-if:{fk}"] = lambda fmake=fmake: graded(
        [fmake()], as_if=("r1", "bloom")
    )
    CASES[f"evaluate:finding-nosource:{fk}"] = lambda fmake=fmake: graded([fmake()], None)
    CASES[f"evaluate:finding-after-good:{fk}"] = lambda fmake=fmake: graded(
        [Finding("c2", "r3"), fmake()]
    )
    CASES[f"evaluate:finding-nolaw-source-int:{fk}"] = lambda fmake=fmake: graded([fmake()], 5)

for sk, smake in SOURCES.items():
    CASES[f"evaluate:source:{sk}"] = lambda smake=smake: graded(FINDINGS, smake())
    CASES[f"evaluate:source-nolaw:{sk}"] = lambda smake=smake: graded(
        [Finding("c2", "r1")], smake()
    )
    CASES[f"evaluate:source-asif-first:{sk}"] = lambda smake=smake: graded(
        FINDINGS, smake(), as_if=("r1", "bloom")
    )
    CASES[f"evaluate:source-asif-all:{sk}"] = lambda smake=smake: graded(
        [Finding("c1", "r1")], smake(), as_if=("r1", "bud")
    )

PAIRS = {
    "tuple": lambda: ("r1", "bloom"),
    "list": lambda: ["r1", "bloom"],
    "deque": lambda: deque(["r1", "bloom"]),
    "namedtuple": lambda: Pair("r1", "bloom"),
    "indexed": lambda: Indexed("r1", "bloom"),
    "iterator": lambda: iter(["r1", "bloom"]),
    "generator": lambda: (x for x in ["r1", "bloom"]),
    "dict": lambda: {"r1": 1, "bloom": 2},
    "dict keys": lambda: {"r1": 1, "bloom": 2}.keys(),
    "str of two": lambda: "ab",
    "str of three": lambda: "abc",
    "bytes of two": lambda: b"ab",
    "triple": lambda: ("r1", "bloom", "x"),
    "single": lambda: ("r1",),
    "empty": lambda: (),
    "namedtuple triple": lambda: Many("r1", "bloom", 5),
    "int": lambda: 5,
    "str": lambda: "r1",
    "object": object,
    "mock": um.MagicMock,
    "mock plain": um.Mock,
    "range": lambda: range(2),
    "map": lambda: map(str, ["r1", "bloom"]),
    "tuple outside": lambda: ("r1", "gone"),
    "tuple enum": lambda: ("r1", Tint.bloom),
    "tuple enum outside": lambda: ("r1", Tint.c1),
    "tuple sstr": lambda: (SStr("r1"), SStr("bloom")),
    "tuple eqstr": lambda: (EqStr("r1"), EqStr("bloom")),
    "tuple enum record": lambda: (Tint.r1, "bloom"),
    "tuple unhashable status": lambda: ("r1", ["bloom"]),
    "tuple dict status": lambda: ("r1", {}),
    "tuple none status": lambda: ("r1", None),
    "tuple int status": lambda: ("r1", 5),
    "tuple none record": lambda: (None, "bloom"),
    "tuple list record": lambda: (["r1"], "bloom"),
    "tuple other record": lambda: ("zz", "bloom"),
    "tuple long status": lambda: ("r1", "n" * 10**6),
    "tuple long record": lambda: ("r" * 10**6, "bloom"),
    "tuple newline status": lambda: ("r1", "a\nb"),
    "long type name": named_long,
    "odd type name": named_odd,
    "tuple long type status": lambda: ("r1", named_long()),
}
for pk, pmake in PAIRS.items():
    CASES[f"evaluate:as_if:{pk}"] = lambda pmake=pmake: graded(FINDINGS, as_if=pmake())
    CASES[f"evaluate:as_if-first-law:{pk}"] = lambda pmake=pmake: graded(
        [Finding("c1", "r1")], as_if=pmake()
    )
    CASES[f"evaluate:as_if-other-record:{pk}"] = lambda pmake=pmake: graded(
        [Finding("c1", "r2")], as_if=pmake()
    )
    CASES[f"evaluate:as_if-nolaw:{pk}"] = lambda pmake=pmake: graded(
        [Finding("c2", "r1")], None, as_if=pmake()
    )
    CASES[f"evaluate:as_if-empty:{pk}"] = lambda pmake=pmake: graded([], None, as_if=pmake())
    CASES[f"evaluate:as_if-no-source:{pk}"] = lambda pmake=pmake: graded(
        [Finding("c1", "r2")], None, as_if=pmake()
    )
CASES["evaluate:as_if none"] = lambda: graded(FINDINGS, as_if=None)
CASES["evaluate:as_if falsy"] = lambda: graded(FINDINGS, as_if=())
CASES["evaluate:as_if falsy list"] = lambda: graded(FINDINGS, as_if=[])
CASES["evaluate:as_if falsy zero"] = lambda: graded(FINDINGS, as_if=0)
CASES["evaluate:as_if falsy empty str"] = lambda: graded(FINDINGS, as_if="")

CASES["evaluate:findings 5000"] = lambda: len(
    EV.evaluate([Finding("c1", "r1")] * 5000, RECORDED.get)
)
CASES["evaluate:findings 5000 nolaw"] = lambda: len(EV.evaluate([Finding("c2", "r1")] * 5000))
CASES["evaluate:call counts"] = lambda: (
    lambda calls: (graded(FINDINGS, lambda r: calls.append(r) or RECORDED[r]), calls)
)([])
CASES["evaluate:returns a tuple"] = lambda: type(EV.evaluate([])).__name__
CASES["evaluate:no arguments but findings"] = lambda: graded([Finding("c2", "r1")])
CASES["evaluate:status_of keyword"] = lambda: norm(EV.evaluate(FINDINGS, status_of=RECORDED.get))
CASES["evaluate:subclass of evaluator"] = lambda: norm(
    type("Sub", (Evaluator,), {})(CPL, FACTS).evaluate(FINDINGS, RECORDED.get)
)

# ---- check / verify_couplings / Evaluator(...) ------------------------------------------------------------------
COUPLING_SHAPES = {
    "tuple": lambda: CPL,
    "list": lambda: list(CPL),
    "generator": lambda: (c for c in CPL),
    "set": lambda: set(CPL),
    "deque": lambda: deque(CPL),
    "none": lambda: None,
    "int": lambda: 5,
    "str": lambda: "abc",
    "dict": lambda: {TH.id: TH},
    "empty tuple": lambda: (),
    "empty list": lambda: [],
    "one": lambda: TH,
    "list of ints": lambda: [5, 6],
    "list of ints 5000": lambda: [5] * 5000,
    "list of dicts 5000": lambda: [{"a": k} for k in range(5000)],
    "list of couplings 5000": lambda: [TH] * 5000,
    "mixed": lambda: [TH, 5, None, "x", LD],
    "long type name": named_long,
    "odd type name": named_odd,
    "long type entry": lambda: [named_long()],
    "subclass": lambda: [
        type("C", (Coupling,), {})("a", "threshold", "c1", TYPE, "r", threshold="bud")
    ],
    "namespace entry": lambda: [types.SimpleNamespace(id="a")],
    "mock entry": lambda: [um.MagicMock()],
    "duplicate": lambda: [TH, TH],
    "bad kind": lambda: [Coupling("a", "other", "c1", TYPE, "r")],
    "enum names": lambda: [Coupling(Tint.c1, "threshold", "c1", TYPE, "r", threshold="bud")],
    "sstr name": lambda: [Coupling(SStr("a"), "threshold", "c1", TYPE, "r", threshold="bud")],
    "ladder not tuple": lambda: [
        Coupling("a", "ladder", "c3", TYPE, "r", ladder=[Rung("sprout", "note")])
    ],
    "ladder none": lambda: [Coupling("a", "ladder", "c3", TYPE, "r", ladder=None)],
    "ladder 5000 bad": lambda: [Coupling("a", "ladder", "c3", TYPE, "r", ladder=tuple([5] * 5000))],
    "long names": lambda: [
        Coupling("a" * 10**6, "threshold", "c" * 10**6, TYPE, "r", threshold="b" * 10**6)
    ],
}
FACTS_SHAPES = {
    "facts": lambda: FACTS,
    "none": lambda: None,
    "dict": lambda: {},
    "int": lambda: 5,
    "namespace": lambda: types.SimpleNamespace(**FACTS.__dict__),
    "facts subclass": lambda: type("F2", (Facts,), {})(**FACTS.__dict__),
    "mock": um.MagicMock,
    "statuses none": lambda: Facts(None, FACTS.tiers, FACTS.constraints),
    "statuses list": lambda: Facts([], FACTS.tiers, FACTS.constraints),
    "statuses mapping proxy": lambda: Facts(
        types.MappingProxyType(FACTS.statuses), FACTS.tiers, FACTS.constraints
    ),
    "statuses names list": lambda: Facts(
        {TYPE: StatusSet(list(STATUSES))}, FACTS.tiers, FACTS.constraints
    ),
    "statuses names set": lambda: Facts(
        {TYPE: StatusSet(set(STATUSES))}, FACTS.tiers, FACTS.constraints
    ),
    "statuses names none": lambda: Facts({TYPE: StatusSet(None)}, FACTS.tiers, FACTS.constraints),
    "tiers list": lambda: Facts(
        FACTS.statuses, TierSet(["block", "flag", "note"]), FACTS.constraints
    ),
    "tiers none": lambda: Facts(FACTS.statuses, None, FACTS.constraints),
    "constraints none": lambda: Facts(FACTS.statuses, FACTS.tiers, None),
    "constraints 5000 bad": lambda: Facts(FACTS.statuses, FACTS.tiers, {k: 5 for k in range(5000)}),
    "derived list": lambda: Facts(FACTS.statuses, FACTS.tiers, FACTS.constraints, ["d1"]),
    "derived generator": lambda: Facts(
        FACTS.statuses, FACTS.tiers, FACTS.constraints, (d for d in ["d1"])
    ),
    "derived str": lambda: Facts(FACTS.statuses, FACTS.tiers, FACTS.constraints, "d1"),
    "derived 5000 bad": lambda: Facts(FACTS.statuses, FACTS.tiers, FACTS.constraints, [5] * 5000),
    "written_by none": lambda: Facts(
        FACTS.statuses, FACTS.tiers, FACTS.constraints, frozenset(), None
    ),
    "written_by written": lambda: Facts(
        FACTS.statuses, FACTS.tiers, FACTS.constraints, frozenset({"d1"}), {"d1": ("act",)}
    ),
}
for ck, cmake in COUPLING_SHAPES.items():
    CASES[f"check:couplings:{ck}"] = lambda cmake=cmake: reasons_of(lambda: check(cmake(), FACTS))
    CASES[f"verify:couplings:{ck}"] = lambda cmake=cmake: (
        lambda r: len(r) if len(r) > 40 else [str(x) for x in r]
    )(verify_couplings(cmake(), FACTS))
    CASES[f"evaluator:couplings:{ck}"] = lambda cmake=cmake: reasons_of(
        lambda: type(Evaluator(cmake(), FACTS)).__name__
    )
for fk, fmake in FACTS_SHAPES.items():
    CASES[f"check:facts:{fk}"] = lambda fmake=fmake: reasons_of(lambda: check(CPL, fmake()))
    CASES[f"check:facts-empty:{fk}"] = lambda fmake=fmake: reasons_of(lambda: check((), fmake()))
    CASES[f"verify:facts:{fk}"] = lambda fmake=fmake: (
        lambda r: len(r) if len(r) > 40 else [str(x) for x in r]
    )(verify_couplings(CPL, fmake()))
    CASES[f"evaluator:facts:{fk}"] = lambda fmake=fmake: reasons_of(
        lambda: type(Evaluator(CPL, fmake())).__name__
    )
CASES["check:returns none"] = lambda: check(CPL, FACTS)
CASES["check:5000 ints reasons"] = lambda: reasons_of(lambda: check([5] * 5000, FACTS))
CASES["check:5000 dicts reasons"] = lambda: reasons_of(
    lambda: check([{"a": k} for k in range(5000)], FACTS)
)
CASES["check:1000 ints reasons"] = lambda: reasons_of(lambda: check([5] * 1000, FACTS))
CASES["check:1001 ints reasons"] = lambda: reasons_of(lambda: check([5] * 1001, FACTS))
CASES["check:999 ints reasons"] = lambda: reasons_of(lambda: check([5] * 999, FACTS))
CASES["check:5000 bad rungs"] = lambda: reasons_of(
    lambda: check(
        [Coupling("a", "ladder", "c3", TYPE, "r", ladder=tuple(Rung(5, 6) for _ in range(5000)))],
        FACTS,
    )
)
CASES["evaluator:duplicate threshold"] = lambda: reasons_of(
    lambda: Evaluator([TH, Coupling("th2", "threshold", "c1", TYPE, "r", threshold="seed")], FACTS)
)
CASES["evaluator:different status types"] = lambda: reasons_of(
    lambda: Evaluator(
        [TH, Coupling("ld1", "ladder", "c1", "other", "r", ladder=())],
        Facts(
            {TYPE: StatusSet(STATUSES), "other": StatusSet(("a",))}, FACTS.tiers, FACTS.constraints
        ),
    )
)


def _plain(fn):
    """A case whose outcome is address-free (a mock is named, not shown by its address) and short (the digest and
    the length stand for an outcome of more than 400 characters)."""

    def run():
        result = norm(fn())
        text = repr(result)
        if len(text) > 400:
            return ("long", len(text), hashlib.sha1(text.encode("utf-8", "replace")).hexdigest())
        return result

    return run


CASES = {name: _plain(fn) for name, fn in CASES.items()}
