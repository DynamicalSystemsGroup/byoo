"""A subclass of a standard kind that is not a plain kind is refused; an exact one is held; plain kinds are read with no lookup.

The plain kinds are the mapping family (a mapping, an ordered mapping, a default mapping, a counter), a list, a tuple, a
set, a frozen set, a deque, a byte array, a text, a number, a float, bytes and a member of an enumeration of a text, a
number, a float or bytes: a value of a subclass of one of them is copied as the plain kind, read by the base type's own
operations (`test_step_state_subclasses.py`), and here each is also read with no lookup of an attribute on the value (a
subclass whose `__getattribute__` raises, as a trap): no method of it runs.

Every other standard kind (a fraction, a decimal, a complex number, a date, a time of day, a duration, an identifier, an
address, an interface or a block of addresses, a path) is held as it is when its type is exactly that kind, and a value of
a subclass of one is refused with a bounded reason ('not plain data'), by the type alone, in every entry of the port
(`copy`, `write_record`, `replace`, `scoped`, `json_copy`), the step (a trial and a landing, with the whole judge and the
region judge) and the store of the surface; the state held is as it was and no method of the value runs.
"""

from __future__ import annotations

import collections
import datetime
import decimal
import enum
import fractions
import ipaddress
import pathlib
import uuid

import pytest
from shelf_rdf import ONTOLOGY, OPERATIONS, REGISTRY, SEED, SHAPES, graph_of, name_of
from step_kit import make, req
from step_kit import put as put_request
from support import hostile
from support.hostile import CALLS, impostor

from byoo.process import Refusal, RefusalKind
from byoo.records.kinds import Refused
from byoo.shown import TEXT_BOUND
from byoo.step import (
    InMemoryTrialPort,
    Landing,
    RegionJudge,
    Request,
    Step,
    TrajectoryEntry,
    Trial,
    TrialCopy,
)
from byoo.step import state as state_module
from byoo.step import step as step_module
from byoo.step.state import plain_records
from byoo.step.step import json_copy

ARMED = [False]
ENTRY = TrajectoryEntry("put", "Kim", "keeper", None, "2026-12-23T00:00:00Z")


def trapped(self, name):
    if ARMED[0]:
        CALLS.append(name)
        raise RuntimeError(f"attribute {name} read")
    return object.__getattribute__(self, name)


def trap(base, name=None, **body):
    return type(name or f"Trap{base.__name__}", (base,), {"__getattribute__": trapped, **body})


class Meta(type):
    @property
    def __mro__(cls):
        CALLS.append("mro")
        raise RuntimeError("the bases were asked")


class Letters(str, enum.Enum):
    A = "a"
    __getattribute__ = trapped


class Whole(int, enum.Enum):
    A = 7
    __getattribute__ = trapped


class Fractional(float, enum.Enum):
    A = 1.5
    __getattribute__ = trapped


class Octets(bytes, enum.Enum):
    A = b"ab"
    __getattribute__ = trapped


class Pair(collections.namedtuple("Pair", "a b")):
    __getattribute__ = trapped


UTC = datetime.UTC


# name -> (make a value of a subclass, the plain value it is) for the plain kinds
PLAIN = {
    "a mapping": (lambda: trap(dict)(a=1, b=[2]), {"a": 1, "b": [2]}),
    "an ordered mapping": (lambda: trap(collections.OrderedDict)(a=1, b=2), {"a": 1, "b": 2}),
    "a default mapping": (lambda: trap(collections.defaultdict)(list, a=[1]), {"a": [1]}),
    "a counter": (lambda: trap(collections.Counter)(a=2), {"a": 2}),
    "a list": (lambda: trap(list)([1, [2]]), [1, [2]]),
    "a tuple": (lambda: trap(tuple)((1, (2,))), (1, (2,))),
    "a named tuple": (lambda: Pair(1, 2), (1, 2)),
    "a set": (lambda: trap(set)({1, 2}), {1, 2}),
    "a frozen set": (lambda: trap(frozenset)({1, 2}), frozenset({1, 2})),
    "a deque": (
        lambda: trap(collections.deque)([1, 2], maxlen=4),
        collections.deque([1, 2], maxlen=4),
    ),
    "a byte array": (lambda: trap(bytearray)(b"ab"), bytearray(b"ab")),
    "a text": (lambda: trap(str)("open"), "open"),
    "a whole number": (lambda: trap(int)(7), 7),
    "a float": (lambda: trap(float)(1.5), 1.5),
    "bytes": (lambda: trap(bytes)(b"ab"), b"ab"),
    "a text enumeration member": (lambda: Letters.A, "a"),
    "a number enumeration member": (lambda: Whole.A, 7),
    "a float enumeration member": (lambda: Fractional.A, 1.5),
    "a bytes enumeration member": (lambda: Octets.A, b"ab"),
}
HASHABLE = {
    "a mapping": 0,
    "an ordered mapping": 0,
    "a default mapping": 0,
    "a counter": 0,
    "a list": 0,
    "a set": 0,
}
UNHASHABLE = set(HASHABLE) | {"a deque", "a byte array"}

# the other standard kinds: name -> (make a value of exactly the kind, make one of a subclass: `support.hostile`'s, a
# trap every attribute of which raises when read)
EXACT = {
    "a fraction": lambda: fractions.Fraction(1, 3),
    "a decimal": lambda: decimal.Decimal("1.50"),
    "a complex number": lambda: complex(1, 2),
    "a time with a zone": lambda: datetime.datetime(2026, 12, 23, 7, 5, tzinfo=UTC),
    "a time without a zone": lambda: datetime.datetime(2026, 12, 23, 7, 5, fold=1),
    "a date": lambda: datetime.date(2026, 12, 23),
    "a time of day": lambda: datetime.time(7, 5, fold=1),
    "a duration": lambda: datetime.timedelta(1, 2, 3),
    "an identifier": lambda: uuid.UUID(int=5),
    "an IPv4 address": lambda: ipaddress.IPv4Address("10.1.0.0"),
    "an IPv6 address": lambda: ipaddress.IPv6Address("fe80::5"),
    "a block of addresses": lambda: ipaddress.IPv4Network("10.1.0.0/16"),
    "a block whose initialiser holds another address first": lambda: ipaddress.IPv4Network(
        "10.1.0.0/16"
    ),
    "an interface": lambda: ipaddress.IPv4Interface("10.1.0.5/16"),
    "an IPv6 interface with a scope": lambda: ipaddress.IPv6Interface("fe80::5%eth0/64"),
    "a path": lambda: pathlib.PurePosixPath("a/b"),
    "a path of the other flavour": lambda: pathlib.PureWindowsPath("a/b"),
}


def unarmed(name):
    """The catalogue's value, its trap unarmed until the test arms it (the catalogue arms it once built)."""
    value = impostor(name)
    hostile.ARMED[0] = False
    return value


EXOTIC = {name: (exact, lambda name=name: unarmed(name)) for name, exact in EXACT.items()}
PLACES = {
    "a field": lambda v: v,
    "a list member": lambda v: [1, v],
    "a mapping value": lambda v: {"deep": {"k": v}},
    "a tuple member": lambda v: (v,),
    "a mapping key": lambda v: {v: 1},
    "a set member": lambda v: {v},
    "five levels down": lambda v: {"a": [({"b": [v]},)]},
}
NEEDS_HASH = {"a mapping key", "a set member"}


@pytest.fixture(autouse=True)
def clean():
    ARMED[0] = hostile.ARMED[0] = (
        False  # a trap, this file's or the catalogue's, raises only when armed
    )
    del CALLS[:]
    yield
    ARMED[0], hostile.ARMED[0] = False, True  # the catalogue's traps are armed between tests

    del CALLS[:]


def caught(fn, *args):
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


def shown(value):
    return f"{type(value).__name__}: {getattr(value, 'found', '')}"[:200]


def kinds_in(value, found=None):
    found = set() if found is None else found
    t = type(value)
    found.add(t)
    if t is dict:
        for k, v in dict.items(value):
            kinds_in(k, found)
            kinds_in(v, found)
    elif t in (list, tuple, set, frozenset, collections.deque):
        for m in t.__iter__(value):
            kinds_in(m, found)
    return found


def exact_kinds(value):
    return not any(
        t.__name__.startswith(("Trap", "Net", "Pair")) or t in (Letters, Whole, Fractional, Octets)
        for t in kinds_in(value)
    )


def armed(fn, *args):
    ARMED[0] = hostile.ARMED[0] = True
    del CALLS[:]
    try:
        return caught(fn, *args)
    finally:
        ARMED[0] = hostile.ARMED[0] = False


def state_of(note):
    return {"b1": {"type": "book", "title": "A title", "colour": "red", "note": note}}


def refused_with_a_bounded_reason(err):
    assert isinstance(err, Refused), shown(err)
    assert "not plain data" in err.found
    assert all(
        0 < len(p) <= TEXT_BOUND and "\n" not in p for p in (err.found, err.where, err.required)
    )


# ---- the plain kinds: no lookup of an attribute on the value

PLAIN_CASES = [
    pytest.param(k, p, id=f"{k} as {p}")
    for k in PLAIN
    for p in PLACES
    if not (p in NEEDS_HASH and k in UNHASHABLE)
]


def plain_state(kind, place, plain=False):
    make_value, expected = PLAIN[kind]
    return PLACES[place](expected if plain else make_value())


@pytest.mark.parametrize(("kind", "place"), PLAIN_CASES)
def test_a_plain_kind_is_read_with_no_lookup_of_an_attribute_on_the_value(kind, place):
    note = plain_state(kind, place)
    port = InMemoryTrialPort(stage="", records=state_of(note))
    want = state_of(plain_state(kind, place, plain=True))
    got = armed(port.copy)
    assert isinstance(got, TrialCopy), shown(got)
    assert got.records == want and exact_kinds(got.records)
    assert CALLS == []
    record = {"type": "book", "note": plain_state(kind, place)}
    other = InMemoryTrialPort(stage="", records={})
    assert armed(other.write_record, "b9", record) is None
    assert (
        other.records["b9"] == want["b1"] | {"title": None}
        or other.records["b9"]["note"] == want["b1"]["note"]
    )
    assert exact_kinds(other.records["b9"]) and CALLS == []
    scoped = armed(TrialCopy("", state_of(plain_state(kind, place))).scoped, {})
    assert isinstance(scoped, dict) and exact_kinds(scoped) and CALLS == []
    copied = armed(json_copy, state_of(plain_state(kind, place)))
    assert isinstance(copied, dict) and exact_kinds(copied) and CALLS == []
    version = armed(port.version)
    assert isinstance(version, str) and len(version) == 64 and CALLS == []


@pytest.mark.parametrize(("kind", "place"), PLAIN_CASES)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_the_step_over_a_plain_kind_is_read_with_no_lookup_of_an_attribute_on_the_value(
    entry, kind, place
):
    port = InMemoryTrialPort(stage="", records=state_of(plain_state(kind, place)))
    step, _ = make(port=port)
    got = armed(
        getattr(step, entry), put_request({"b2": {"type": "book", "title": "T", "colour": "c"}})
    )
    assert isinstance(got, Trial if entry == "trial" else Landing), shown(got)
    assert CALLS == []


# ---- every other standard kind: held as it is when exact, refused when a subclass

EXOTIC_CASES = [pytest.param(k, p, id=f"{k} as {p}") for k in EXOTIC for p in PLACES]
# each entry is tried with one of them; every one is tried at the shared copy (`plain_records`), which they all ask
KEPT = [c for c in EXOTIC_CASES if c.id == "a decimal as five levels down"]


@pytest.mark.parametrize("kind", EXOTIC)
def test_a_value_of_exactly_an_other_standard_kind_is_held_as_it_is(kind):
    value = EXOTIC[kind][0]()
    port = InMemoryTrialPort(stage="", records=state_of([value, {"k": value}]))
    got = armed(port.copy)
    assert isinstance(got, TrialCopy), shown(got)
    note = got.records["b1"]["note"]
    assert note[0] is value and note[1]["k"] is value
    assert CALLS == []


@pytest.mark.parametrize(("kind", "place"), KEPT)
def test_the_port_refuses_a_subclass_of_an_other_standard_kind(kind, place):
    note = PLACES[place](EXOTIC[kind][1]())
    port = InMemoryTrialPort(stage="s", records=state_of(note))
    held = dict(port.records["b1"])
    refused_with_a_bounded_reason(armed(port.copy))
    other = InMemoryTrialPort(stage="s", records=state_of("plain"))
    refused_with_a_bounded_reason(
        armed(other.write_record, "b9", {"type": "book", "note": PLACES[place](EXOTIC[kind][1]())})
    )
    assert list(other.records) == ["b1"] and other.records["b1"]["note"] == "plain"
    copy = TrialCopy("t", {**state_of("plain"), "b9": {"type": "book", "note": note}})
    refused_with_a_bounded_reason(armed(other.replace, copy, (), ENTRY))
    assert other.stage == "s" and other.trajectory() == () and list(other.records) == ["b1"]
    refused_with_a_bounded_reason(armed(TrialCopy("", state_of(note)).scoped, {}))
    refused_with_a_bounded_reason(armed(json_copy, state_of(note)))
    assert port.records["b1"] == held and CALLS == []


@pytest.mark.parametrize(("kind", "place"), KEPT)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_the_step_refuses_a_state_that_holds_a_subclass_of_an_other_standard_kind(
    entry, kind, place
):
    port = InMemoryTrialPort(stage="", records=state_of(PLACES[place](EXOTIC[kind][1]())))
    step, _ = make(port=port)
    held = dict(port.records["b1"])
    got = armed(getattr(step, entry), req("look"))
    assert isinstance(got, Refusal), shown(got)
    assert got.kind is RefusalKind.DECLARATION_UNMET and "not plain data" in got.found
    assert port.records["b1"] == held and port.trajectory() == () and CALLS == []


@pytest.mark.parametrize(("kind", "place"), EXOTIC_CASES)
def test_the_shared_copy_refuses_every_subclass_of_an_other_standard_kind(kind, place):
    note = PLACES[place](EXOTIC[kind][1]())
    refused_with_a_bounded_reason(armed(plain_records, state_of(note), {}, "the records"))
    assert CALLS == []


@pytest.mark.parametrize("kind", EXOTIC)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_the_region_judge_refuses_a_state_that_holds_a_subclass_of_an_other_standard_kind(
    entry, kind
):
    records = {name: dict(rec) for name, rec in SEED.items()}
    records["a"]["note"] = EXOTIC[kind][1]()
    port = InMemoryTrialPort(stage="", records=records)
    judge = RegionJudge(REGISTRY, SHAPES, graph_of, name_of=name_of)
    step = Step(ONTOLOGY, port, operations=OPERATIONS, judge=judge)
    edit = Request(
        "edit",
        "Kim",
        "keeper",
        {},
        {"set": {"e": {"type": "book", "on": "s2", "title": "E", "status": "open"}}},
    )
    got = armed(getattr(step, entry), edit)
    assert isinstance(got, Refusal), shown(got)
    assert got.kind is RefusalKind.DECLARATION_UNMET and "not plain data" in got.found
    assert "e" not in port.records and port.trajectory() == () and CALLS == []


# ---- each entry judges the kind at the one shared copy (`plain_copy`), never by a check of its own

SITES = {
    "copy": lambda note: InMemoryTrialPort(stage="", records=state_of(note)).copy(),
    "write_record": lambda note: InMemoryTrialPort(stage="", records={}).write_record(
        "b9", {"type": "book", "note": note}
    ),
    "replace": lambda note: InMemoryTrialPort(stage="s", records=state_of("plain")).replace(
        TrialCopy("t", {"b9": {"type": "book", "note": note}}), (), ENTRY
    ),
    "scoped": lambda note: TrialCopy("", state_of(note)).scoped({}),
    "json_copy": lambda note: json_copy(state_of(note)),
    "trial": lambda note: make(port=InMemoryTrialPort(stage="", records=state_of(note)))[0].trial(
        req("look")
    ),
    "land": lambda note: make(port=InMemoryTrialPort(stage="", records=state_of(note)))[0].land(
        req("look")
    ),
}


def handed_to_the_shared_copy(monkeypatch, value, call):
    """Whether `call()` hands `value` to `plain_copy` (as the state module and the step look it up)."""
    seen = []
    real = state_module.plain_copy

    def spy(v, *args, **kwargs):
        seen.append(v)
        return real(v, *args, **kwargs)

    for module in (state_module, step_module):
        monkeypatch.setattr(module, "plain_copy", spy)
    caught(call)
    return any(v is value for v in seen)


@pytest.mark.parametrize("site", SITES)
def test_each_entry_hands_a_subclass_of_an_other_standard_kind_to_the_shared_copy(
    site, monkeypatch
):
    value = EXOTIC["a decimal"][1]()
    note = PLACES["five levels down"](value)
    assert handed_to_the_shared_copy(monkeypatch, value, lambda: SITES[site](note)), site


# ---- what each other pins: the copy of a plain kind keeps what the plain kind holds


def test_an_ordered_mapping_keeps_its_order_after_a_key_is_moved():
    for make_value in (collections.OrderedDict, trap(collections.OrderedDict)):
        value = make_value(a=1, b=2, c=3)
        value.move_to_end("a")
        got = InMemoryTrialPort(stage="", records=state_of(value)).copy().records["b1"]["note"]
        assert type(got) is collections.OrderedDict and list(got) == ["b", "c", "a"]


def test_a_deque_keeps_its_bound_and_a_default_mapping_its_default():
    for make_value in (collections.deque, trap(collections.deque)):
        got = InMemoryTrialPort(stage="", records=state_of(make_value([1, 2], maxlen=4))).copy()
        note = got.records["b1"]["note"]
        assert type(note) is collections.deque and note.maxlen == 4 and list(note) == [1, 2]
    for make_value in (collections.defaultdict, trap(collections.defaultdict)):
        got = InMemoryTrialPort(stage="", records=state_of(make_value(list, a=[1]))).copy()
        note = got.records["b1"]["note"]
        assert type(note) is collections.defaultdict and note.default_factory is list


DEFAULT_NAMES = ["list", "dict", "Counter", "OrderedDict", "set", "int"]


@pytest.mark.parametrize("name", DEFAULT_NAMES[:1])  # the port with one; the shared copy with each
def test_a_default_that_is_a_class_of_the_authors_with_the_name_of_a_standard_one_is_refused(name):
    factory = type(name, (), {})
    port = InMemoryTrialPort(stage="", records=state_of(collections.defaultdict(factory, a=1)))
    refused_with_a_bounded_reason(armed(port.copy))
    assert CALLS == []


@pytest.mark.parametrize("name", DEFAULT_NAMES)
def test_the_shared_copy_refuses_a_default_of_the_authors_with_the_name_of_a_standard_one(name):
    records = state_of(collections.defaultdict(type(name, (), {}), a=1))
    refused_with_a_bounded_reason(armed(plain_records, records, {}, "the records"))
    assert CALLS == []


@pytest.mark.parametrize("base", [dict, list, str, int, float, bytes, set, tuple])
def test_the_bases_of_a_subclass_of_a_plain_kind_are_not_asked_of_its_metaclass(base):
    value = Meta("Asked", (base,), {})()
    got = armed(InMemoryTrialPort(stage="", records=state_of(value)).copy)
    assert isinstance(got, TrialCopy), shown(got)
    assert type(got.records["b1"]["note"]) is base and CALLS == []
