"""The values a call of the rule registry is handed by hand: a value of the wrong kind at any place of a call gets one
bounded reason (a `DeclarationError` or a `ValueError` of printable lines, none longer than the bound) and no method of
the value runs; a `TypeError`, an `AttributeError`, a `configparser` error, an unbounded text or a tick of a method of
the value is a failure.

The calls and their places: `parse_declarations` (the text), `load_registry` (the mapping, its `rules`, each rule and
each of its keys, its `exceptions`, the domain, the tiers), `Registry`, `Rule` and `Record` made by hand and read by
`run`, `run` (the registry, the records, the supplied checks and what they answer, `tier_of` and what it answers),
`read_locality`, `DeclarationError`, `Refusal` and `Finding`, and `load_domain` (its source, namespace and format). A
value of a str kind (a subclass of `str`, a member of a str enumeration) is read as its plain characters and is not
wrong. The author's own hostile objects (a mapping whose `items` raises) are not here: they raise their own exception.
"""

from __future__ import annotations

import enum
from pathlib import Path

import pytest
from rdflib import Namespace

from byoo.domain import (
    DeclarationError,
    Finding,
    Record,
    Refusal,
    Registry,
    Rule,
    load_domain,
    load_registry,
    parse_declarations,
    read_locality,
    run,
)
from byoo.shown import TEXT_BOUND

CALLS: list[str] = []


class Probe:
    """A value of no kind any place here holds (it is no iterable): every method of it that runs is recorded."""

    def _ran(name):
        def method(self, *a):
            CALLS.append(name)
            return {"__bool__": True, "__len__": 1, "__hash__": 1, "__eq__": False}.get(name, name)

        return method

    __repr__ = _ran("__repr__")
    __str__ = _ran("__str__")
    __format__ = _ran("__format__")
    __hash__ = _ran("__hash__")
    __eq__ = _ran("__eq__")
    __bool__ = _ran("__bool__")
    __len__ = _ran("__len__")
    __lt__ = _ran("__lt__")
    del _ran


class HostileText(str):
    """A subclass of `str` (a str kind: read as its plain characters) whose own methods raise."""

    def _ran(name):
        def method(self, *a):
            CALLS.append(name)
            raise RuntimeError(f"the {name} of a name ran")

        return method

    __eq__ = _ran("__eq__")
    __ne__ = _ran("__ne__")
    __repr__ = _ran("__repr__")
    __str__ = _ran("__str__")
    __format__ = _ran("__format__")
    __hash__ = str.__hash__
    del _ran


class Colour(enum.Enum):
    RED = "red"


class Tint(str, enum.Enum):
    RED = "red"


HOSTILE = {
    "none": lambda: None,
    "int": lambda: 5,
    "float": lambda: 1.5,
    "bytes": lambda: b"x",
    "empty list": list,
    "list of int": lambda: [5],
    "tuple of int": lambda: (5,),
    "list of probe": lambda: [Probe()],
    "empty dict": dict,
    "dict of int": lambda: {"a": 5},
    "dict int key": lambda: {5: "a"},
    "empty set": lambda: set(),
    "set of int": lambda: {5},
    "a type": lambda: int,
    "object": lambda: object(),
    "probe": lambda: Probe(),
    "hostile str": lambda: HostileText("x"),
    "surrogate": lambda: "\ud800",
    "big str": lambda: "x" * 10**6,
    "big list": lambda: list(range(10**5)),
    "enum": lambda: Colour.RED,
    "str enum": lambda: Tint.RED,
    "str": lambda: "zz",
}

ROWS: dict[str, tuple] = {}
SKIP: dict[str, object] = {}

UNHASHABLE = (
    "empty list",
    "list of int",
    "list of probe",
    "empty dict",
    "dict of int",
    "dict int key",
    "empty set",
    "set of int",
    "big list",
    "probe",
)  # a value that cannot be a key of a dict, or ticks when it is made one: not the call's to judge


def add(name, params, call, doc=(), returns_reasons=False, skip=()):
    ROWS[name] = (params, call, doc)
    SKIP[name] = skip


def ps(**kw):
    return kw


def line_problem(text):
    for line in text.split("\n"):
        if len(line) > TEXT_BOUND + 4 or not line.isprintable():
            return f"a line of {len(line)} characters, printable {line.isprintable()}"
    return None


def problem(row, param, label):
    """None when the call with `label`'s value at `param` is as the unit says, else what is wrong with it."""
    params, call, doc = ROWS[row]
    kw = {k: f() for k, f in params.items()}
    kw[param] = HOSTILE[label]()
    CALLS.clear()
    try:
        call(**kw)
        exc = None
    except Exception as e:  # noqa: BLE001
        exc = e
    if CALLS:
        return f"methods of the value ran: {CALLS[:4]}"
    if exc is None:
        return None
    if not any(c.__name__ in doc for c in type(exc).__mro__):
        return f"raised {type(exc).__name__}: {str(exc)[:120]!r}"
    first = exc.args[0] if isinstance(exc, KeyError) and exc.args else None
    if issubclass(type(first), str):
        if type(first) is not str:
            return f"the key of the miss is a {type(first).__name__}, not a plain str"
        msg = first
    else:
        msg = str(exc)
    return line_problem(msg)


SHELF = "https://example.org/shelf#"
DOM_PATH = Path(__file__).resolve().parent / "data" / "shelf.ttl"
DOM = load_domain(DOM_PATH, Namespace(SHELF))
TIERS = ("advisory", "strict")


SHELF = "https://example.org/shelf#"
DOM = load_domain(DOM_PATH, Namespace(SHELF))
TIERS = ("advisory", "strict")


def good(**over):
    r = {
        "kind": "field-presence",
        "tier": "strict",
        "sense": "hard",
        "types": ["book"],
        "fields": ["title"],
    }
    r.update(over)
    return {k: v for k, v in r.items() if v is not None}


REG = lambda: load_registry({"rules": {"R-1": good()}}, DOM, tiers=TIERS)
add(
    "domain.parse_declarations",
    ps(text=lambda: "[R-1]\nkind = field-presence\n"),
    lambda text: parse_declarations(text),
    doc=("DeclarationError", "ValueError"),
)
add(
    "domain.load_registry",
    ps(declarations=lambda: {"rules": {"R-1": good()}}, domain=lambda: DOM, tiers=lambda: TIERS),
    lambda declarations, domain, tiers: load_registry(declarations, domain, tiers),
    doc=("DeclarationError", "ValueError"),
)
add(
    "domain.load_registry(rules value)",
    ps(x=lambda: None),
    lambda x: load_registry({"rules": {"R-1": good()} if x is None else x}, DOM, tiers=TIERS),
    doc=("DeclarationError", "ValueError"),
)
add(
    "domain.load_registry(rule)",
    ps(x=good),
    lambda x: load_registry({"rules": {"R-1": x}}, DOM, tiers=TIERS),
    doc=("DeclarationError", "ValueError"),
)
add(
    "domain.load_registry(rule id)",
    ps(x=lambda: "R-1"),
    lambda x: load_registry({"rules": {x: good()}}, DOM, tiers=TIERS),
    doc=("DeclarationError", "ValueError"),
    skip=UNHASHABLE,
)
add(
    "domain.load_registry(exceptions)",
    ps(x=dict),
    lambda x: load_registry({"rules": {"R-1": good()}, "exceptions": x}, DOM, tiers=TIERS),
    doc=("DeclarationError", "ValueError"),
)
add(
    "domain.load_registry(exception reason)",
    ps(x=lambda: "r"),
    lambda x: load_registry({"rules": {"R-1": good()}, "exceptions": {"k": x}}, DOM, tiers=TIERS),
    doc=("DeclarationError", "ValueError"),
)
BASE = {
    "kind": "field-presence",
    "tier": "strict",
    "sense": "hard",
    "types": ["book"],
    "fields": ["title"],
    "edge_types": [],
    "note": "n",
    "count": None,
    "locality": "record",
    "existence": None,
}
for key in BASE:
    add(
        f"domain.load_registry(rule.{key})",
        ps(x=lambda _k=key: BASE[_k]),
        lambda x, _k=key: load_registry({"rules": {"R-1": good(**{_k: x})}}, DOM, tiers=TIERS),
        doc=("DeclarationError", "ValueError"),
    )
add(
    "domain.load_registry(types entry)",
    ps(x=lambda: "book"),
    lambda x: load_registry({"rules": {"R-1": good(types=[x])}}, DOM, tiers=TIERS),
    doc=("DeclarationError", "ValueError"),
)
add(
    "domain.load_registry(rules extra key)",
    ps(x=lambda: "note"),
    lambda x: load_registry({"rules": {"R-1": {**good(), x: 1}}}, DOM, tiers=TIERS),
    doc=("DeclarationError", "ValueError"),
    skip=UNHASHABLE,
)
add(
    "domain.read_locality",
    ps(value=lambda: "record"),
    lambda value: read_locality(value),
    doc=("DeclarationError", "ValueError"),
)
add(
    "domain.Registry.tier_table",
    ps(rules=lambda: REG().rules, exceptions=dict),
    lambda rules, exceptions: Registry(rules, exceptions).tier_table(),
    doc=("ValueError",),
)
add(
    "domain.Rule()",
    ps(
        id=lambda: "R-1",
        kind=lambda: "field-presence",
        tier=lambda: "strict",
        sense=lambda: "hard",
        types=lambda: ("book",),
        fields=lambda: ("title",),
        edge_types=lambda: (),
    ),
    lambda **kw: run(Registry({"R-1": Rule(**kw)}, {}), DOM, [Record("b1", "book", {})]),
    doc=("ValueError", "LookupError"),
)
RECS = lambda: [Record("b1", "book", {})]
add(
    "domain.run",
    ps(registry=REG, domain=lambda: DOM, records=RECS, checks=lambda: None, tier_of=lambda: None),
    lambda **kw: run(**kw),
    doc=("ValueError", "LookupError"),
    skip={"tier_of": ("a type",), "checks": ("a type",)},
)
add(
    "domain.run(record)",
    ps(x=lambda: Record("b1", "book", {})),
    lambda x: run(REG(), DOM, [x]),
    doc=("ValueError", "LookupError"),
)
add(
    "domain.Record()",
    ps(id=lambda: "b1", type=lambda: "book", values=dict),
    lambda **kw: run(REG(), DOM, [Record(**kw)]),
    doc=("ValueError", "LookupError"),
)
add(
    "domain.run(check result)",
    ps(x=lambda: [("b1", "m")]),
    lambda x: run(REG(), DOM, RECS(), checks={"R-1": lambda rule, d, r: x}),
    doc=("ValueError", "LookupError"),
)
add(
    "domain.run(tier_of result)",
    ps(x=lambda: "strict"),
    lambda x: run(REG(), DOM, RECS(), tier_of=lambda rule, rec: x),
    doc=("ValueError", "LookupError"),
)
add(
    "domain.Refusal()",
    ps(place=lambda: "p", reason=lambda: "r", required=lambda: "q"),
    lambda **kw: str(Refusal(**kw)),
    doc=("ValueError",),
)
add(
    "domain.DeclarationError()",
    ps(refusals=lambda: [Refusal("p", "r", "q")]),
    lambda refusals: str(DeclarationError(refusals)),
    doc=("ValueError",),
)
add(
    "domain.Finding()",
    ps(
        rule=lambda: "r",
        tier=lambda: "t",
        sense=lambda: "hard",
        record=lambda: "x",
        message=lambda: "m",
        place=lambda: "p",
    ),
    lambda **kw: Finding(**kw),
    doc=("ValueError",),
)
add(
    "domain.load_domain",
    ps(source=lambda: DOM_PATH, ns=lambda: SHELF, fmt=lambda: "turtle"),
    lambda source, ns, fmt: load_domain(source, ns, fmt),
    doc=("ValueError",),
)


def skipped(row, param):
    skip = SKIP[row]
    return skip.get(param, ()) if isinstance(skip, dict) else skip


CELLS = [
    (r, p, h)
    for r, (pms, _c, _d) in ROWS.items()
    for p in pms
    for h in HOSTILE
    if h not in skipped(r, p)
]


@pytest.mark.parametrize(
    ("row", "param", "label"), CELLS, ids=[f"{r}|{p}|{h}" for r, p, h in CELLS]
)
def test_a_value_of_the_wrong_kind_is_one_bounded_reason_and_none_of_its_methods_run(
    row, param, label
):
    assert problem(row, param, label) is None


@pytest.mark.parametrize("row", list(ROWS))
def test_the_call_of_each_row_with_the_values_it_is_meant_for_is_accepted(row):
    params, call, _doc = ROWS[row]
    call(**{k: f() for k, f in params.items()})
