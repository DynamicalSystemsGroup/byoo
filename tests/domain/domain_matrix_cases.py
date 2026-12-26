"""The shape matrix of the domain registry and loader's call values (WP6b-A14f-3, the parent as oracle).

`CASES` is one public call of `byoo.domain` (`load_registry`, `Registry`, `run`, `Record`, `parse_declarations`,
`read_locality`, `load_domain`) with one shape of a value an honest caller may hand it, and the hostile ones: every
iterable kind, duck objects with an instance-attribute method, `Mock`, `MagicMock` and autospec objects, pairs, falsy
values, `str` kinds and subclasses of the standard kinds, str-enums, none, a file-like and bytes where a path is
taken. A case returns a plain summary of its result (never an object with an address in its text); it may raise.

The outcomes of the PARENT (dev at 7f012ff9, before this unit) over this matrix are recorded in
`data/domain_parent_outcomes.json` by `parent-differential` (`work-packages/briefs/parent-differential/`), which
runs this file against a scratch copy of the parent and against the head. `test_domain_parent_replay.py` replays
the record: a case the parent ACCEPTED gives the same result; a case the parent RAISED on a wrong value gives, in
`REASON`, one bounded reason that is also an error of the class the parent raised, and elsewhere the same class.
"""

from __future__ import annotations

import collections
import collections.abc
import enum
import io
import itertools
from collections import OrderedDict
from pathlib import Path
from types import MappingProxyType, SimpleNamespace
from unittest import mock

from rdflib import Graph, Namespace, URIRef

from byoo.domain import (
    Record,
    Registry,
    Rule,
    load_domain,
    load_registry,
    parse_declarations,
    read_locality,
    run,
)

HERE = Path(__file__).resolve().parent
SHELF = HERE / "data" / "shelf.ttl"
NS = Namespace("https://example.org/shelf#")
TIERS = ("advisory", "strict")
DOM = load_domain(SHELF, NS)
RULE = {
    "kind": "field-presence",
    "tier": "strict",
    "sense": "hard",
    "types": ["book"],
    "fields": ["title"],
}
DECL = {"rules": {"R-1": RULE}, "exceptions": {"x": "a reason"}}
INI = "[R-1]\nkind = field-presence\ntier = strict\nsense = hard\ntypes = book\nfields = title\n"
SCRATCH: Path | None = None
"""The folder of the two files the loader cases read (`write_scratch`): set for the session by the importer's
fixture, from `tmp_path_factory`; nothing is made when this module is imported."""


def write_scratch(folder: Path) -> None:
    """The files the loader cases read: a Turtle text that does not parse, and an empty one."""
    (folder / "bad.ttl").write_text("@prefix : <x .\n garbage ###")
    (folder / "empty.ttl").write_text("")


def scratch() -> Path:
    assert SCRATCH is not None, "the loader cases read their files from the fixture's folder"
    return SCRATCH


class Text(str):
    pass


class Tint(str, enum.Enum):
    STRICT = "strict"
    ADVISORY = "advisory"


class Plain(enum.Enum):
    A = "a"


class Format(str, enum.Enum):
    TURTLE = "turtle"
    PATH = str(Path(__file__).resolve().parent / "data" / "shelf.ttl")


class Held:
    """A class of the author's with `get` only (no `items`, no iteration)."""

    def __init__(self, held):
        self.held = held

    def get(self, key, default=None):
        return self.held.get(key, default)


class Keyed(collections.abc.Mapping):
    """A `Mapping` that is no `dict`."""

    def __init__(self, held):
        self.held = held

    def __getitem__(self, key):
        return self.held[key]

    def __iter__(self):
        return iter(self.held)

    def __len__(self):
        return len(self.held)


class MyRecord(Record):
    pass


def summary_registry(reg) -> tuple:
    rules = [
        (
            r.id,
            r.kind,
            r.tier,
            r.sense,
            tuple(r.types),
            tuple(r.fields),
            tuple(r.edge_types),
            r.note,
            r.count,
            r.locality,
            r.reach,
            r.locality_reason,
            r.locality_declared,
            r.existence_elsewhere,
        )
        for r in reg.rules.values()
    ]
    return ("registry", rules, sorted(reg.exceptions.items(), key=repr))


def summary_findings(found) -> tuple:
    return ("findings", [(f.rule, f.tier, f.sense, f.record, f.message, f.place) for f in found])


def summary_domain(dom) -> tuple:
    return (
        "domain",
        sorted(dom.record_types),
        sorted(dom.edge_types),
        [(rt.key, [f.key for f in rt.fields]) for rt in dom.record_types.values()],
    )


def loaded(declarations, domain=DOM, tiers=TIERS):
    return summary_registry(load_registry(declarations, domain, tiers))


def rule_with(**over):
    return {"rules": {"R-1": {**RULE, **over}}}


REG = load_registry({"rules": {"R-1": RULE}}, DOM, TIERS)
RECORDS = [
    Record("b1", "book", {"title": "t"}),
    Record("b2", "book", {}),
    Record("s1", "shelf", {}),
]
RULE_OBJ = Rule("R-1", "field-presence", "strict", "hard", ("book",), ("title",), ())


def ran(registry=REG, domain=DOM, records=None, **kw):
    return summary_findings(run(registry, domain, RECORDS if records is None else records, **kw))


def fresh_domain_stub():
    """A domain of the author's own: the two lookups the loader makes, nothing else (a duck)."""
    return SimpleNamespace(record_type=DOM.record_type, edge_type=DOM.edge_type)


CASES: dict = {}


def case(name):
    def put(fn):
        CASES[name] = fn
        return fn

    return put


# ---- load_registry: the declarations ------------------------------------------------------------------------

DECLARATIONS = {
    "dict": lambda: DECL,
    "ordered dict": lambda: OrderedDict(DECL),
    "mapping proxy": lambda: MappingProxyType(DECL),
    "keyed mapping": lambda: Keyed(DECL),
    "nested mapping proxy": lambda: MappingProxyType(
        {
            "rules": MappingProxyType({"R-1": MappingProxyType(RULE)}),
            "exceptions": MappingProxyType({}),
        }
    ),
    "get only": lambda: Held(DECL),
    "instance get": lambda: SimpleNamespace(get=DECL.get),
    "magic mock": lambda: mock.MagicMock(),
    "mock": lambda: mock.Mock(),
    "autospec dict": lambda: mock.create_autospec(dict, instance=True),
    "empty dict": dict,
    "no rules": lambda: {"rules": {}},
    "rules none": lambda: {"rules": None},
    "rules list": lambda: {"rules": [RULE]},
    "rules text": lambda: {"rules": "R-1"},
    "rules int": lambda: {"rules": 5},
    "rules list of pairs": lambda: {"rules": [("R-1", RULE)]},
    "rules falsy list": lambda: {"rules": []},
    "rules falsy zero": lambda: {"rules": 0},
    "exceptions none": lambda: {"rules": {"R-1": RULE}, "exceptions": None},
    "exceptions list": lambda: {"rules": {"R-1": RULE}, "exceptions": ["x"]},
    "exceptions empty list": lambda: {"rules": {"R-1": RULE}, "exceptions": []},
    "exceptions empty text": lambda: {"rules": {"R-1": RULE}, "exceptions": ""},
    "exceptions text": lambda: {"rules": {"R-1": RULE}, "exceptions": "x"},
    "exceptions pairs": lambda: {"rules": {"R-1": RULE}, "exceptions": [("x", "a reason")]},
    "exceptions int": lambda: {"rules": {"R-1": RULE}, "exceptions": 7},
    "exception reason none": lambda: {"rules": {"R-1": RULE}, "exceptions": {"x": None}},
    "exception reason int": lambda: {"rules": {"R-1": RULE}, "exceptions": {"x": 4}},
    "exception reason text subclass": lambda: {
        "rules": {"R-1": RULE},
        "exceptions": {"x": Text("why")},
    },
    "exception name int": lambda: {"rules": {"R-1": RULE}, "exceptions": {3: "why"}},
    "exception used by kind": lambda: {
        "rules": {"R-1": {**RULE, "kind": "x"}},
        "exceptions": {"x": "why"},
    },
    "none": lambda: None,
    "int": lambda: 5,
    "text": lambda: "rules",
    "bytes": lambda: b"rules",
    "list": lambda: [("rules", {})],
    "set": lambda: {"rules"},
    "type": lambda: dict,
    "object": lambda: object(),
    "generator": lambda: (x for x in ()),
    "simple namespace": lambda: SimpleNamespace(rules=DECL["rules"]),
    "rule none": lambda: {"rules": {"R-1": None}},
    "rule int": lambda: {"rules": {"R-1": 5}},
    "rule text": lambda: {"rules": {"R-1": "kind"}},
    "rule list": lambda: {"rules": {"R-1": ["kind"]}},
    "rule list of pairs": lambda: {"rules": {"R-1": [("kind", "field-presence")]}},
    "rule set": lambda: {"rules": {"R-1": {"kind"}}},
    "rule bytes": lambda: {"rules": {"R-1": b"kind"}},
    "rule mapping proxy": lambda: {"rules": {"R-1": MappingProxyType(RULE)}},
    "rule keyed": lambda: {"rules": {"R-1": Keyed(RULE)}},
    "rule get only": lambda: {"rules": {"R-1": Held(RULE)}},
    "rule mock": lambda: {"rules": {"R-1": mock.MagicMock()}},
    "rule empty": lambda: {"rules": {"R-1": {}}},
    "rule id int": lambda: {"rules": {1: RULE}},
    "rule id tuple": lambda: {"rules": {("a", "b"): RULE}},
    "rule id text subclass": lambda: {"rules": {Text("R-1"): RULE}},
    "rule id str-enum": lambda: {"rules": {Tint.STRICT: RULE}},
    "rule id none": lambda: {"rules": {None: RULE}},
    "two rules one wrong kind": lambda: {"rules": {"R-1": RULE, "R-2": 5}},
    "two rules wrong then bad": lambda: {"rules": {"R-1": 5, "R-2": {**RULE, "kind": "zzz"}}},
    "two rules bad then wrong": lambda: {"rules": {"R-1": {**RULE, "kind": "zzz"}, "R-2": 5}},
}
for name, make in DECLARATIONS.items():
    CASES[f"declarations:{name}"] = lambda make=make: loaded(make())

# ---- load_registry: the domain and the tiers ------------------------------------------------------------------

DOMAINS = {
    "domain": lambda: DOM,
    "duck domain": fresh_domain_stub,
    "magic mock": lambda: mock.MagicMock(),
    "mock": lambda: mock.Mock(),
    "autospec": lambda: mock.create_autospec(type(DOM), instance=True),
    "none": lambda: None,
    "int": lambda: 5,
    "text": lambda: "domain",
    "dict": dict,
    "object": lambda: object(),
    "instance methods": lambda: SimpleNamespace(
        record_type=lambda t: None, edge_type=lambda e: None
    ),
    "record type only": lambda: SimpleNamespace(record_type=DOM.record_type),
}
for name, make in DOMAINS.items():
    CASES[f"domain:{name}:typed rule"] = lambda make=make: loaded({"rules": {"R-1": RULE}}, make())
    CASES[f"domain:{name}:no types"] = lambda make=make: loaded(
        rule_with(types=[], fields=[]), make()
    )
    CASES[f"domain:{name}:edge types"] = lambda make=make: loaded(
        rule_with(kind="edge-ends", types=[], fields=[], edge_types=["likes"]), make()
    )
    CASES[f"domain:{name}:completeness"] = lambda make=make: loaded(
        rule_with(kind="completeness-coverage", types=["book"], fields=[], count=1), make()
    )

TIER_SHAPES = {
    "tuple": lambda: TIERS,
    "list": lambda: list(TIERS),
    "set": lambda: set(TIERS),
    "frozenset": lambda: frozenset(TIERS),
    "dict": lambda: dict.fromkeys(TIERS),
    "keys view": lambda: dict.fromkeys(TIERS).keys(),
    "deque": lambda: collections.deque(TIERS),
    "range": lambda: range(3),
    "none": lambda: None,
    "empty tuple": lambda: (),
    "empty set": lambda: set(),
    "falsy zero": lambda: 0,
    "falsy text": lambda: "",
    "falsy false": lambda: False,
    "text": lambda: "strict",
    "text of tiers": lambda: "advisory strict",
    "bytes": lambda: b"strict",
    "int": lambda: 5,
    "float": lambda: 1.5,
    "generator": lambda: (t for t in TIERS),
    "iterator": lambda: iter(TIERS),
    "map": lambda: map(str, TIERS),
    "text subclass members": lambda: (Text("strict"), Text("advisory")),
    "str-enum members": lambda: (Tint.STRICT, Tint.ADVISORY),
    "plain enum members": lambda: (Plain.A,),
    "int members": lambda: (1, 2),
    "none member": lambda: (None, "strict"),
    "tuple member": lambda: (("strict",), "advisory"),
    "mapping proxy": lambda: MappingProxyType(dict.fromkeys(TIERS)),
    "magic mock": lambda: mock.MagicMock(),
    "object": lambda: object(),
    "simple namespace": lambda: SimpleNamespace(),
    "container only": lambda: SimpleNamespace(__contains__=lambda t: True),
}
for name, make in TIER_SHAPES.items():
    CASES[f"tiers:{name}"] = lambda make=make: loaded({"rules": {"R-1": RULE}}, DOM, make())

# ---- load_registry: the keys of a rule -------------------------------------------------------------------------

KEY_VALUES = {
    "list": lambda: ["book"],
    "tuple": lambda: ("book",),
    "set": lambda: {"book"},
    "frozenset": lambda: frozenset({"book"}),
    "text": lambda: "book",
    "empty text": lambda: "",
    "empty list": list,
    "empty tuple": lambda: (),
    "none": lambda: None,
    "zero": lambda: 0,
    "int": lambda: 5,
    "dict": lambda: {"book": 1},
    "empty dict": dict,
    "generator": lambda: (t for t in ["book"]),
    "iterator": lambda: iter(["book"]),
    "deque": lambda: collections.deque(["book"]),
    "keys view": lambda: {"book": 1}.keys(),
    "list with int": lambda: ["book", 5],
    "list with none": lambda: [None],
    "list with blank": lambda: [" "],
    "list padded": lambda: [" book "],
    "text subclass": lambda: Text("book"),
    "list of text subclass": lambda: [Text("book")],
    "list of str-enum": lambda: [Tint.STRICT],
    "bytes": lambda: b"book",
    "nested list": lambda: [["book"]],
    "undeclared": lambda: ["nowhere"],
    "mapping proxy": lambda: MappingProxyType({}),
    "magic mock": lambda: mock.MagicMock(),
    "get only": lambda: Held({}),
}
for key in ("types", "fields", "edge_types"):
    base = {"fields": {"types": ["book"], "fields": ["title"]}}.get(key, {})
    for name, make in KEY_VALUES.items():
        CASES[f"key {key}:{name}"] = lambda key=key, make=make, base=base: loaded(
            {"rules": {"R-1": {**RULE, **base, key: make()}}}
        )

SCALAR_VALUES = {
    "text": lambda: "strict",
    "padded": lambda: " strict ",
    "text subclass": lambda: Text("strict"),
    "str-enum": lambda: Tint.STRICT,
    "plain enum": lambda: Plain.A,
    "none": lambda: None,
    "int": lambda: 3,
    "float": lambda: 1.5,
    "bool": lambda: True,
    "list": lambda: ["strict"],
    "dict": lambda: {"strict": 1},
    "bytes": lambda: b"strict",
    "empty": lambda: "",
    "blank": lambda: "  ",
    "undeclared": lambda: "nonsense",
    "magic mock": lambda: mock.MagicMock(),
}
for key in ("kind", "tier", "sense", "note", "count", "locality", "existence"):
    for name, make in SCALAR_VALUES.items():
        CASES[f"key {key}:{name}"] = lambda key=key, make=make: loaded(rule_with(**{key: make()}))
CASES["key sense:hard"] = lambda: loaded(rule_with(sense="hard"))
CASES["key sense:soft"] = lambda: loaded(rule_with(sense="soft"))
for form in (
    "record",
    "neighbourhood 2",
    "neighbourhood",
    "neighbourhood 0",
    "neighbourhood x",
    "neighbourhood ٣",
    "global",
    "global: because",
    "global:",
    "record 3",
    "nowhere",
    "  record  ",
):
    CASES[f"locality form:{form}"] = lambda form=form: loaded(rule_with(locality=form))
for count in (1, 0, -1, "2", " 3 ", True, 2.0, 2.5, None, [1], "x"):
    CASES[f"count {count!r}"] = lambda count=count: loaded(
        rule_with(kind="completeness-coverage", fields=[], count=count)
    )
CASES["key unknown"] = lambda: loaded(rule_with(colour="red"))
CASES["key unknown int"] = lambda: loaded(rule_with(**{"": 1}))
CASES["key unknown non text"] = lambda: loaded({"rules": {"R-1": {**RULE, 5: "x"}}})
CASES["key unknown tuple"] = lambda: loaded({"rules": {"R-1": {**RULE, (1, 2): "x"}}})
CASES["key unknown none"] = lambda: loaded({"rules": {"R-1": {**RULE, None: "x"}}})
CASES["key unknown mixed"] = lambda: loaded({"rules": {"R-1": {**RULE, 5: "x", "a": 1}}})

# ---- parse_declarations ---------------------------------------------------------------------------------------

TEXTS = {
    "text": lambda: INI,
    "text subclass": lambda: Text(INI),
    "empty": lambda: "",
    "blank": lambda: "  \n",
    "comment only": lambda: "# nothing\n",
    "exceptions": lambda: (
        "[exceptions]\nx = a reason\n[R-1]\nkind = x\ntier = strict\nsense = hard\n"
    ),
    "lists": lambda: INI + "edge_types = likes, dislikes\n",
    "unknown option": lambda: INI + "colour = red\n",
    "multi line value": lambda: INI + "note = one\n  two\n",
    "twice": lambda: INI + INI,
    "exceptions twice": lambda: "[exceptions]\nx = a\n[exceptions]\ny = b\n",
    "twice in a comment": lambda: "# [R-1]\n" + INI + "# [R-1]\n",
    "no header": lambda: "kind = x\n",
    "no equals": lambda: "[a]\nk\n",
    "option twice": lambda: "[a]\nk = 1\nk = 2\n",
    "percent": lambda: "[a]\nk = 100%\n",
    "colon": lambda: "[a]\nk: v\n",
    "long line no equals": lambda: "[a]\n" + "k" * 100000 + "\n",
    "long line header": lambda: "k" * 100000 + " = 1\n",
    "unicode": lambda: "[é]\nkind = ü\n",
    "none": lambda: None,
    "int": lambda: 5,
    "bytes": lambda: INI.encode(),
    "bytearray": lambda: bytearray(INI.encode()),
    "list of lines": lambda: INI.splitlines(True),
    "tuple of lines": lambda: tuple(INI.splitlines(True)),
    "file like": lambda: io.StringIO(INI),
    "dict": dict,
    "generator": lambda: (line for line in INI.splitlines(True)),
    "object with splitlines": lambda: SimpleNamespace(splitlines=list),
    "path": lambda: Path("rules.ini"),
}
for name, make in TEXTS.items():
    CASES[f"parse:{name}"] = lambda make=make: parse_declarations(make())

# ---- read_locality ------------------------------------------------------------------------------------------

for name, v in {
    "record": "record",
    "neighbourhood": "neighbourhood 3",
    "global": "global: reason",
    "subclass": Text("record"),
    "str-enum": Tint.STRICT,
    "none": None,
    "int": 5,
    "bytes": b"record",
    "list": ["record"],
    "empty": "",
    "long head": "x" * 100000,
    "magic mock": mock.MagicMock(),
}.items():
    CASES[f"locality:{name}"] = lambda v=v: read_locality(v)

# ---- Registry and Record -----------------------------------------------------------------------------------

REGISTRIES = {
    "dicts": lambda: Registry({"R-1": RULE_OBJ}, {}),
    "mapping proxies": lambda: Registry(MappingProxyType({"R-1": RULE_OBJ}), MappingProxyType({})),
    "keyed": lambda: Registry(Keyed({"R-1": RULE_OBJ}), Keyed({})),
    "ordered": lambda: Registry(OrderedDict({"R-1": RULE_OBJ}), OrderedDict()),
    "rules none": lambda: Registry(None, {}),
    "rules list": lambda: Registry([RULE_OBJ], {}),
    "rules int": lambda: Registry(5, {}),
    "rules text": lambda: Registry("R-1", {}),
    "rules items only": lambda: Registry(SimpleNamespace(items=lambda: iter(()), values=list), {}),
    "rules magic mock": lambda: Registry(mock.MagicMock(), {}),
    "rule not a rule": lambda: Registry({"R-1": 5}, {}),
    "rule none": lambda: Registry({"R-1": None}, {}),
    "rule duck": lambda: Registry(
        {"R-1": SimpleNamespace(id="R-1", kind="field-presence", tier="strict", sense="hard",
                                types=("book",), fields=("title",), edge_types=(), note=None,
                                count=None, locality="global", reach=None, existence_elsewhere=False)},
        {},
    ),
    "rule duck mock": lambda: Registry({"R-1": mock.MagicMock()}, {}),
    "exceptions none": lambda: Registry({"R-1": RULE_OBJ}, None),
    "exceptions list": lambda: Registry({"R-1": RULE_OBJ}, ["x"]),
}  # fmt: skip
for name, make in REGISTRIES.items():
    CASES[f"registry tier_table:{name}"] = lambda make=make: {
        k: v if type(v) is str else type(v).__name__ for k, v in make().tier_table().items()
    }
    CASES[f"registry run:{name}"] = lambda make=make: ran(make())

RULE_SHAPES = {
    "tuples": lambda: Rule("R-1", "field-presence", "strict", "hard", ("book",), ("title",), ()),
    "lists": lambda: Rule("R-1", "field-presence", "strict", "hard", ["book"], ["title"], []),
    "sets": lambda: Rule("R-1", "field-presence", "strict", "hard", {"book"}, {"title"}, set()),
    "frozensets": lambda: Rule(
        "R-1",
        "field-presence",
        "strict",
        "hard",
        frozenset({"book"}),
        frozenset({"title"}),
        frozenset(),
    ),
    "dict keys": lambda: Rule(
        "R-1", "field-presence", "strict", "hard", {"book": 1}, {"title": 1}, {}
    ),
    "text types": lambda: Rule("R-1", "field-presence", "strict", "hard", "book", ("title",), ()),
    "none types": lambda: Rule("R-1", "field-presence", "strict", "hard", None, ("title",), ()),
    "none fields": lambda: Rule("R-1", "field-presence", "strict", "hard", ("book",), None, ()),
    "int types": lambda: Rule("R-1", "field-presence", "strict", "hard", 5, ("title",), ()),
    "int fields": lambda: Rule("R-1", "field-presence", "strict", "hard", ("book",), 5, ()),
    "generator types": lambda: Rule(
        "R-1", "field-presence", "strict", "hard", (t for t in ("book",)), ("title",), ()
    ),
    "int kind": lambda: Rule("R-1", 5, "strict", "hard", ("book",), ("title",), ()),
    "none kind": lambda: Rule("R-1", None, "strict", "hard", ("book",), ("title",), ()),
    "unknown kind": lambda: Rule("R-1", "nowhere", "strict", "hard", ("book",), ("title",), ()),
    "int id": lambda: Rule(1, "field-presence", "strict", "hard", ("book",), ("title",), ()),
    "none id": lambda: Rule(None, "field-presence", "strict", "hard", ("book",), ("title",), ()),
    "int tier": lambda: Rule("R-1", "field-presence", 3, "hard", ("book",), ("title",), ()),
    "text subclass": lambda: Rule(
        Text("R-1"), Text("field-presence"), Text("strict"), Text("hard"), ("book",), ("title",), ()
    ),
    "str-enum tier": lambda: Rule(
        "R-1", "field-presence", Tint.STRICT, "hard", ("book",), ("title",), ()
    ),
    "magic mock fields": lambda: Rule(
        "R-1", "field-presence", "strict", "hard", ("book",), mock.MagicMock(), ()
    ),
}
for name, make in RULE_SHAPES.items():
    CASES[f"rule run:{name}"] = lambda make=make: ran(Registry({"R-1": make()}, {}))

RECORD_SHAPES = {
    "records": lambda: [Record("b1", "book", {"title": "t"}), Record("b2", "book", {})],
    "int id": lambda: [Record(5, "book", {"title": "t"}), Record(6, "book", {})],
    "none id": lambda: [Record(None, "book", {})],
    "tuple id": lambda: [Record(("a", 1), "book", {})],
    "text subclass id": lambda: [Record(Text("b1"), Text("book"), {})],
    "str-enum id": lambda: [Record(Tint.STRICT, "book", {})],
    "none type": lambda: [Record("b1", None, {})],
    "int type": lambda: [Record("b1", 5, {})],
    "none values": lambda: [Record("b1", "book", None)],
    "list values": lambda: [Record("b1", "book", [])],
    "text values": lambda: [Record("b1", "book", "title")],
    "int values": lambda: [Record("b1", "book", 5)],
    "mapping proxy values": lambda: [Record("b1", "book", MappingProxyType({"title": "t"}))],
    "keyed values": lambda: [Record("b1", "book", Keyed({"title": "t"}))],
    "get only values": lambda: [Record("b1", "book", Held({"title": "t"}))],
    "mock values": lambda: [Record("b1", "book", mock.MagicMock())],
    "values with a list": lambda: [Record("b1", "book", {"title": ["t"]})],
    "values blank": lambda: [Record("b1", "book", {"title": "  "})],
    "values int": lambda: [Record("b1", "book", {"title": 5})],
    "values none": lambda: [Record("b1", "book", {"title": None})],
    "subclass": lambda: [MyRecord("b1", "book", {}), MyRecord("b2", "book", {"title": "t"})],
    "duck": lambda: [SimpleNamespace(id="b1", type="book", values={})],
    "duck instance get": lambda: [
        SimpleNamespace(id="b1", type="book", values=SimpleNamespace(get=lambda f, d=None: None))
    ],
    "duplicate ids": lambda: [Record("b1", "book", {}), Record("b1", "book", {"title": "t"})],
    "none": lambda: None,
    "int": lambda: 5,
    "text": lambda: "b1",
    "bytes": lambda: b"b1",
    "dict of records": lambda: {"b1": Record("b1", "book", {})},
    "dict keys": lambda: {"b1": 1},
    "empty list": list,
    "empty tuple": lambda: (),
    "tuple": lambda: tuple(RECORDS),
    "deque": lambda: collections.deque(RECORDS),
    "generator": lambda: (r for r in RECORDS),
    "iterator": lambda: iter(RECORDS),
    "map": lambda: map(lambda r: r, RECORDS),  # noqa: C417
    "chain": lambda: itertools.chain(RECORDS),
    "list of int": lambda: [1, 2],
    "list of none": lambda: [None],
    "list of dicts": lambda: [{"id": "b1", "type": "book", "values": {}}],
    "list of pairs": lambda: [("b1", "book", {})],
    "mock record": lambda: [mock.MagicMock()],
    "autospec record": lambda: [mock.create_autospec(Record, instance=True)],
    "magic mock": lambda: mock.MagicMock(),
    "set of ids": lambda: {"b1"},
    "range": lambda: range(2),
}
for name, make in RECORD_SHAPES.items():
    CASES[f"records:{name}"] = lambda make=make: ran(records=make())

CASES["record fields:id"] = lambda: (Record("b1", "book", {}).id, Record("b1", "book", {}).type)
CASES["record frozen"] = lambda: setattr(Record("b1", "book", {}), "id", "x")
CASES["record equal"] = lambda: Record("b1", "book", {}) == Record("b1", "book", {})
CASES["record positional few"] = lambda: Record("b1", "book")
CASES["record mock"] = lambda: type(Record(mock.Mock(), mock.Mock(), mock.Mock())).__name__

# ---- run: registry, domain, checks, tier_of -----------------------------------------------------------------

RUN_REGISTRIES = {
    "registry": lambda: REG,
    "subclass": lambda: type("MyRegistry", (Registry,), {})(REG.rules, REG.exceptions),
    "duck": lambda: SimpleNamespace(rules=REG.rules, exceptions=REG.exceptions),
    "duck rules only": lambda: SimpleNamespace(rules=REG.rules),
    "mock": lambda: mock.MagicMock(),
    "mock rules": lambda: SimpleNamespace(rules=mock.MagicMock()),
    "autospec": lambda: mock.create_autospec(Registry, instance=True),
    "none": lambda: None,
    "int": lambda: 5,
    "text": lambda: "R-1",
    "dict": lambda: dict(REG.rules),
    "list of rules": lambda: [RULE_OBJ],
    "empty registry": lambda: Registry({}, {}),
    "rule from unknown kind": lambda: Registry(
        {"R-1": Rule("R-1", "nowhere", "strict", "hard")}, {}
    ),
}
for name, make in RUN_REGISTRIES.items():
    CASES[f"run registry:{name}"] = lambda make=make: ran(registry=make())

RUN_DOMAINS = {
    "domain": lambda: DOM,
    "duck": fresh_domain_stub,
    "none": lambda: None,
    "int": lambda: 5,
    "mock": lambda: mock.MagicMock(),
    "text": lambda: "domain",
}
VALUE_REGISTRY = load_registry(
    {
        "rules": {
            "R-1": {**RULE, "kind": "value-in-set", "fields": ["genre"]},
            "R-2": {**RULE, "kind": "reference-resolves", "fields": ["shelf"]},
        }
    },
    DOM,
    TIERS,
)
for name, make in RUN_DOMAINS.items():
    CASES[f"run domain:{name}:presence"] = lambda make=make: ran(domain=make())
    CASES[f"run domain:{name}:sets"] = lambda make=make: ran(
        registry=VALUE_REGISTRY, domain=make(), records=[Record("b1", "book", {"genre": "x"})]
    )

CHECK = lambda rule, domain, records: [("b1", "mine")]
CHECKS = {
    "none": lambda: None,
    "dict": lambda: {"R-1": CHECK},
    "empty dict": dict,
    "mapping proxy": lambda: MappingProxyType({"R-1": CHECK}),
    "keyed": lambda: Keyed({"R-1": CHECK}),
    "get only": lambda: Held({"R-1": CHECK}),
    "get only empty": lambda: Held({}),
    "instance get": lambda: SimpleNamespace(get={"R-1": CHECK}.get),
    "magic mock": lambda: mock.MagicMock(),
    "mock": lambda: mock.Mock(),
    "falsy list": list,
    "falsy tuple": lambda: (),
    "falsy zero": lambda: 0,
    "falsy text": lambda: "",
    "falsy false": lambda: False,
    "falsy set": lambda: set(),
    "falsy bytes": lambda: b"",
    "truthy text": lambda: "R-1",
    "truthy list": lambda: [CHECK],
    "truthy int": lambda: 3,
    "truthy object": lambda: object(),
    "dict with none": lambda: {"R-1": None},
    "dict with falsy": lambda: {"R-1": 0},
    "dict with empty text": lambda: {"R-1": ""},
    "dict with empty list": lambda: {"R-1": []},
    "dict with text": lambda: {"R-1": "check"},
    "dict with int": lambda: {"R-1": 3},
    "dict with list": lambda: {"R-1": [CHECK]},
    "dict with object": lambda: {"R-1": object()},
    "dict with mock": lambda: {"R-1": mock.MagicMock(return_value=[])},
    "dict with autospec": lambda: {"R-1": mock.create_autospec(CHECK)},
    "dict with other id": lambda: {"R-9": CHECK},
    "dict with class": lambda: {"R-1": type("C", (), {"__call__": lambda s, r, d, rs: [("b1", "c")]})()},
    "dict with partial": lambda: {"R-1": __import__("functools").partial(CHECK)},
}  # fmt: skip
for name, make in CHECKS.items():
    CASES[f"checks:{name}"] = lambda make=make: ran(checks=make())

ANSWERS = {
    "list of tuples": lambda rule, d, rs: [("b1", "m")],
    "list of lists": lambda rule, d, rs: [["b1", "m"]],
    "triples": lambda rule, d, rs: [("b1", "m", "title")],
    "long tuple": lambda rule, d, rs: [("b1", "m", "title", "extra")],
    "short tuple": lambda rule, d, rs: [("b1",)],
    "empty tuple": lambda rule, d, rs: [()],
    "generator": lambda rule, d, rs: (x for x in [("b1", "m")]),
    "iterator": lambda rule, d, rs: iter([("b1", "m")]),
    "tuple": lambda rule, d, rs: (("b1", "m"),),
    "set of tuples": lambda rule, d, rs: {("b1", "m")},
    "deque": lambda rule, d, rs: collections.deque([("b1", "m")]),
    "item deque": lambda rule, d, rs: [collections.deque(["b1", "m"])],
    "item generator": lambda rule, d, rs: [(x for x in ["b1", "m"])],
    "item set": lambda rule, d, rs: [{"b1"}],
    "item dict": lambda rule, d, rs: [{"b1": 1, "m": 2}],
    "item text": lambda rule, d, rs: ["b1m"],
    "item long text": lambda rule, d, rs: ["b1" + "x" * 10000],
    "item int": lambda rule, d, rs: [5],
    "item none": lambda rule, d, rs: [None],
    "item bytes": lambda rule, d, rs: [b"b1"],
    "item namespace": lambda rule, d, rs: [SimpleNamespace()],
    "item range": lambda rule, d, rs: [range(2)],
    "empty": lambda rule, d, rs: [],
    "none": lambda rule, d, rs: None,
    "int": lambda rule, d, rs: 5,
    "text": lambda rule, d, rs: "b1m",
    "dict": lambda rule, d, rs: {"b1": "m"},
    "mapping proxy": lambda rule, d, rs: MappingProxyType({"b1": "m"}),
    "bytes": lambda rule, d, rs: b"b1",
    "object": lambda rule, d, rs: object(),
    "magic mock": lambda rule, d, rs: mock.MagicMock(),
    "unknown record": lambda rule, d, rs: [("zz", "m")],
    "unknown record long": lambda rule, d, rs: [("z" * 100000, "m")],
    "int record id": lambda rule, d, rs: [(5, "m")],
    "none record id": lambda rule, d, rs: [(None, "m")],
    "unhashable record id": lambda rule, d, rs: [(["b1"], "m")],
    "text subclass id": lambda rule, d, rs: [(Text("b1"), "m")],
    "str-enum id": lambda rule, d, rs: [(Tint.STRICT, "m")],
    "message none": lambda rule, d, rs: [("b1", None)],
    "message int": lambda rule, d, rs: [("b1", 5)],
    "message long": lambda rule, d, rs: [("b1", "m" * 100000)],
    "place int": lambda rule, d, rs: [("b1", "m", 5)],
    "raises": lambda rule, d, rs: (_ for _ in ()).throw(RuntimeError("the author's")),
    "raises key": lambda rule, d, rs: (_ for _ in ()).throw(KeyError("the author's")),
    "raises type": lambda rule, d, rs: (_ for _ in ()).throw(TypeError("the author's")),
    "raises attribute": lambda rule, d, rs: (_ for _ in ()).throw(AttributeError("the author's")),
}
for name, answer in ANSWERS.items():
    CASES[f"answer:{name}"] = lambda answer=answer: ran(checks={"R-1": answer})
CASES["answer:lazy generator that raises"] = lambda: ran(
    checks={"R-1": lambda r, d, rs: (x for x in [("b1", "m"), 1 / 0])}
)

TIER_OF = {
    "none": lambda: None,
    "keeps": lambda: lambda rule, rec: rule.tier,
    "drops": lambda: lambda rule, rec: None,
    "lowers": lambda: lambda rule, rec: "advisory",
    "text subclass": lambda: lambda rule, rec: Text("advisory"),
    "str-enum": lambda: lambda rule, rec: Tint.ADVISORY,
    "int": lambda: lambda rule, rec: 3,
    "empty text": lambda: lambda rule, rec: "",
    "tuple": lambda: lambda rule, rec: ("strict",),
    "mock": lambda: mock.MagicMock(return_value="advisory"),
    "mock none": lambda: mock.MagicMock(return_value=None),
    "autospec": lambda: mock.create_autospec(lambda rule, rec: "advisory", return_value="advisory"),
    "class instance": lambda: type("T", (), {"__call__": lambda s, rule, rec: "advisory"})(),
    "text": lambda: "advisory",
    "int value": lambda: 5,
    "falsy": lambda: 0,
    "empty list": list,
    "dict": dict,
    "object": lambda: object(),
    "raises": lambda: lambda rule, rec: 1 / 0,
    "wrong arity": lambda: lambda rule: "advisory",
}
for name, make in TIER_OF.items():
    CASES[f"tier_of:{name}"] = lambda make=make: ran(tier_of=make())
CASES["tier_of:not called when no findings"] = lambda: ran(records=[], tier_of="advisory")

# ---- run: the rules a registry holds ------------------------------------------------------------------------

CASES["run:no checker"] = lambda: ran(
    registry=Registry({"R-1": Rule("R-1", "nowhere", "strict", "hard")}, {})
)
CASES["run:checker supplied for a recorded exception"] = lambda: ran(
    registry=Registry({"R-1": Rule("R-1", "x", "strict", "hard")}, {"x": "why"}),
    checks={"R-1": CHECK},
)
CASES["run:records one rule many"] = lambda: ran(
    registry=load_registry(
        {
            "rules": {
                "R-1": RULE,
                "R-2": {**RULE, "kind": "identity-unique", "fields": ["title"]},
                "R-3": {**RULE, "kind": "completeness-coverage", "fields": [], "count": 1},
            }
        },
        DOM,
        TIERS,
    ),
    records=[Record("b1", "book", {"title": "t"}), Record("b2", "book", {"title": "t"})],
)

# ---- load_domain ---------------------------------------------------------------------------------------------

SOURCES = {
    "path": lambda: SHELF,
    "str path": lambda: str(SHELF),
    "text subclass path": lambda: Text(str(SHELF)),
    "str-enum path": lambda: Format.PATH,
    "graph": lambda: Graph().parse(SHELF, format="turtle"),
    "graph subclass": lambda: type("G", (Graph,), {})().parse(SHELF, format="turtle"),
    "bytes io": lambda: io.BytesIO(SHELF.read_bytes()),
    "string io": lambda: io.StringIO(SHELF.read_text()),
    "bytes": lambda: SHELF.read_bytes(),
    "bytes of a path": lambda: str(SHELF).encode(),
    "turtle text": lambda: SHELF.read_text(),
    "empty path": lambda: scratch() / "empty.ttl",
    "missing": lambda: scratch() / "no-such-file.ttl",
    "missing str": lambda: "/no/such/file.ttl",
    "directory": scratch,
    "name too long": lambda: "/" + "x" * 5000,
    "bad turtle": lambda: scratch() / "bad.ttl",
    "empty text": lambda: "",
    "none": lambda: None,
    "int": lambda: 5,
    "float": lambda: 1.5,
    "list": lambda: [str(SHELF)],
    "dict": dict,
    "object": lambda: object(),
    "magic mock": lambda: mock.MagicMock(),
    "simple namespace": lambda: SimpleNamespace(read=lambda: ""),
    "fspath object": lambda: type("P", (), {"__fspath__": lambda s: str(SHELF)})(),
    "url": lambda: "no-such-scheme://host/x.ttl",
}
for name, make in SOURCES.items():
    CASES[f"load_domain source:{name}"] = lambda make=make: summary_domain(load_domain(make(), NS))

NAMESPACES = {
    "namespace": lambda: NS,
    "str": lambda: str(NS),
    "uri ref": lambda: URIRef(str(NS)),
    "text subclass": lambda: Text(str(NS)),
    "other namespace": lambda: Namespace("https://example.org/other#"),
    "empty": lambda: "",
    "none": lambda: None,
    "int": lambda: 5,
    "bytes": lambda: str(NS).encode(),
    "list": lambda: [str(NS)],
    "long": lambda: "x" * 100000,
    "object": lambda: object(),
    "magic mock": lambda: mock.MagicMock(),
}
for name, make in NAMESPACES.items():
    CASES[f"load_domain ns:{name}"] = lambda make=make: summary_domain(load_domain(SHELF, make()))

FORMATS = {
    "turtle": lambda: "turtle",
    "ttl": lambda: "ttl",
    "text subclass": lambda: Text("turtle"),
    "str-enum": lambda: Format.TURTLE,
    "xml": lambda: "xml",
    "n3": lambda: "n3",
    "nt": lambda: "nt",
    "json-ld": lambda: "json-ld",
    "unknown": lambda: "nonsense",
    "empty": lambda: "",
    "none": lambda: None,
    "int": lambda: 5,
    "bytes": lambda: b"turtle",
    "list": lambda: ["turtle"],
    "long": lambda: "x" * 100000,
    "object": lambda: object(),
}
for name, make in FORMATS.items():
    CASES[f"load_domain fmt:{name}"] = lambda make=make: summary_domain(
        load_domain(SHELF, NS, make())
    )


def _opened(mode, **kw):
    with open(SHELF, mode, **kw) as handle:
        return summary_domain(load_domain(handle, NS))


CASES["load_domain source:file like text"] = lambda: _opened("r", encoding="utf-8")
CASES["load_domain source:file like binary"] = lambda: _opened("rb")
CASES["load_domain graph ignores fmt"] = lambda: summary_domain(
    load_domain(Graph().parse(SHELF, format="turtle"), NS, 5)
)
CASES["load_domain ns defaults"] = lambda: summary_domain(load_domain(SHELF, NS))
CASES = MappingProxyType(CASES)  # filled once, by the registrations above: a later one raises

# The cases the parent RAISED on, that stay raising the class the parent raised (the text only bounded): an error the
# author's own function raised, a hand-made rule or record whose own attributes are of the wrong kind where a base
# checker reads them (the checker is an internal helper), a dataclass's own error, and a library's own error.
LEFT = (
    "answer:raises",
    "answer:lazy generator that raises",
    "tier_of:raises",
    "rule run:",
    "run domain:",
    "records:int values",
    "records:list values",
    "records:none values",
    "records:text values",
    "records:autospec record",
    "run registry:autospec",
    "record frozen",
    "record positional few",
    "load_domain",
)
# The parent's classes of a value of the wrong kind, that become one bounded reason (a `DeclarationError`) of the
# same class at the head
WRONG_KIND = ("AttributeError", "TypeError", "KeyError", "ValueError")
