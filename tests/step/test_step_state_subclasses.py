"""A subclass of a plain kind is held as the plain kind, read by the base type's own operations.

A state is plain data, and a value of a subclass of a plain kind (a mapping, a list, a tuple, a set, a frozen set, a
deque, a byte array, a text, a number, bytes, a decimal, a fraction, a date, a time, a duration, an identifier, a path,
or a member of an enumeration of one of those) is its plain value with a name of the author's: the port holds it as the
plain kind. The copy is a fresh exact value (`dict`, `str`, `int` ...), read by the base type's own operation
(`dict.items`, `list.__iter__`, `str.__getitem__`, `int.__int__` ...), so no method the subclass defines runs; the
state the copy was made from is not shared with it, and what the subclass held as its own instance state (attributes
beside the value) is not kept. The version of a state that holds one is the version of its plain value: the same text
as the version of the state with the plain kind in its place, and as that of its copy. A value of no plain kind (an
object of the author's class, a time with a zone of the author's) is still refused, and so is a subclass that holds
such a value as a member, a value or a key; a status that is not exactly a text is still refused as a status.
"""

from __future__ import annotations

import collections
import datetime
import decimal
import enum
import fractions
import pathlib
import uuid

import pytest
from step_kit import make, req
from step_kit import put as put_request

from byoo.process import Refusal
from byoo.records.kinds import Refused
from byoo.step import InMemoryTrialPort, Landing, TrajectoryEntry, Trial, TrialCopy
from byoo.step.state import state_version
from byoo.step.step import json_copy

CALLS: list[str] = []
METHODS = [
    "__iter__",
    "__len__",
    "__getitem__",
    "__contains__",
    "__eq__",
    "__ne__",
    "__lt__",
    "__repr__",
    "__str__",
    "__bool__",
    "__format__",
    "__deepcopy__",
    "__copy__",
    "__reduce_ex__",
    "__reduce__",
    "__getstate__",
    "__int__",
    "__index__",
    "__float__",
    "__bytes__",
    "__add__",
    "items",
    "keys",
    "values",
    "get",
]


def loud(name):
    def method(self, *a, **k):
        CALLS.append(name)
        raise RuntimeError(f"{name} ran")

    return method


def subclass(base, hashable=True, skip=()):
    """A subclass of `base` whose every method of interest records that it ran and raises."""
    body = {m: loud(m) for m in METHODS if m not in skip}
    body["__class__"] = property(lambda self: (CALLS.append("class"), base)[1])
    if hashable:

        def __hash__(self):
            CALLS.append("hash")
            return base.__hash__(self)

        body["__hash__"] = __hash__
    return type(f"Loud{base.__name__}", (base,), body)


def raw_dict(v):
    return dict(dict.items(v))


# name -> (subclass instance maker, the plain value it is, its plain kind, mutable, hashable)
KINDS = {
    "a mapping": (lambda: subclass(dict, False)(a=1, b=[2]), {"a": 1, "b": [2]}, dict, True, False),
    "a list": (lambda: subclass(list, False)([1, [2]]), [1, [2]], list, True, False),
    "a tuple": (lambda: subclass(tuple)((1, (2,))), (1, (2,)), tuple, False, True),
    "a set": (lambda: subclass(set, False)({1, 2}), {1, 2}, set, True, False),
    "a frozen set": (
        lambda: subclass(frozenset)(frozenset({1, 2})),
        frozenset({1, 2}),
        frozenset,
        False,
        True,
    ),
    "a deque": (
        lambda: subclass(collections.deque, False)([1, 2], maxlen=4),
        collections.deque([1, 2], maxlen=4),
        collections.deque,
        True,
        False,
    ),
    "a byte array": (
        lambda: subclass(bytearray, False)(b"ab"),
        bytearray(b"ab"),
        bytearray,
        True,
        False,
    ),
    "a text": (lambda: subclass(str)("open"), "open", str, False, True),
    "a whole number": (lambda: subclass(int)(7), 7, int, False, True),
    "a float": (lambda: subclass(float)(1.5), 1.5, float, False, True),
    "bytes": (lambda: subclass(bytes)(b"ab"), b"ab", bytes, False, True),
    "a decimal": (
        lambda: subclass(decimal.Decimal)("1.50"),
        decimal.Decimal("1.50"),
        decimal.Decimal,
        False,
        True,
    ),
    "a fraction": (
        lambda: subclass(fractions.Fraction)(1, 3),
        fractions.Fraction(1, 3),
        fractions.Fraction,
        False,
        True,
    ),
    "a date": (
        lambda: subclass(datetime.date)(2026, 12, 23),
        datetime.date(2026, 12, 23),
        datetime.date,
        False,
        True,
    ),
    "a time of day": (
        lambda: subclass(datetime.datetime)(2026, 12, 23, 7, 5, tzinfo=datetime.UTC),
        datetime.datetime(2026, 12, 23, 7, 5, tzinfo=datetime.UTC),
        datetime.datetime,
        False,
        True,
    ),
    "a duration": (
        lambda: subclass(datetime.timedelta)(seconds=90),
        datetime.timedelta(seconds=90),
        datetime.timedelta,
        False,
        True,
    ),
    "an identifier": (lambda: subclass(uuid.UUID)(int=5), uuid.UUID(int=5), uuid.UUID, False, True),
    "a path": (
        lambda: subclass(pathlib.PurePosixPath, skip=("__str__",))("a/b"),
        pathlib.PurePosixPath("a/b"),
        pathlib.PurePosixPath,
        False,
        True,
    ),
}


class Letters(enum.StrEnum):
    BOOK = "book"


class Number(enum.IntEnum):
    SEVEN = 7


KINDS["a member of a text enumeration"] = (lambda: Letters.BOOK, "book", str, False, True)
KINDS["a member of a number enumeration"] = (lambda: Number.SEVEN, 7, int, False, True)

PLACES = {
    "a field": (lambda v: v, False),
    "a list member": (lambda v: [1, v], False),
    "a mapping value": (lambda v: {"deep": {"k": v}}, False),
    "a tuple member": (lambda v: (v,), False),
    "a mapping key": (lambda v: {v: 1}, True),
    "a set member": (lambda v: {v}, True),
    "five levels down": (lambda v: {"a": [({"b": [v]},)]}, False),
}
CASES = [
    pytest.param(k, p, id=f"{k} as {p}")
    for k in KINDS
    for p, (_, needs_hash) in PLACES.items()
    if KINDS[k][4] or not needs_hash
]
ENTRY = TrajectoryEntry("put", "Kim", "keeper", None, "2026-12-23T00:00:00Z")


@pytest.fixture(autouse=True)
def clean():
    del CALLS[:]
    yield
    del CALLS[:]


def caught(fn, *args):
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


def shown(value):
    return f"{type(value).__name__}: {getattr(value, 'found', '')}"[:200]


def build(kind, place, plain=False):
    make_value, expected, *_ = KINDS[kind]
    leaf = expected if plain else make_value()
    # a plain value that is mutable is copied, so that the expected structure shares nothing with the held one
    return PLACES[place][0](leaf)


def kinds_in(value, found=None):
    """The exact types of every part of `value` (an exact container is walked; anything else is a leaf)."""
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


def no_subclass(value, kind):
    seen = kinds_in(value)
    plain = KINDS[kind][2]
    return not any(t.__name__.startswith("Loud") or t in (Letters, Number) for t in seen) and (
        plain in seen
    )


def held_in(kind, place):
    book = {"type": "book", "title": "A title", "note": build(kind, place)}
    del CALLS[:]
    return InMemoryTrialPort(stage="", records={"b1": book})


def expected_record(kind, place):
    return {"type": "book", "title": "A title", "note": build(kind, place, plain=True)}


# ---- every entry copies it as the plain kind, with no method of it run


@pytest.mark.parametrize(("kind", "place"), CASES)
def test_the_port_copies_a_state_that_holds_a_subclass_as_the_plain_kind(kind, place):
    port = held_in(kind, place)
    got = caught(port.copy)
    assert isinstance(got, TrialCopy), shown(got)
    assert no_subclass(got.records["b1"], kind)
    assert got.records["b1"] == expected_record(kind, place)
    assert CALLS == []


@pytest.mark.parametrize(("kind", "place"), CASES)
def test_the_port_writes_a_record_that_holds_a_subclass_as_the_plain_kind(kind, place):
    port = InMemoryTrialPort(stage="", records={})
    record = {"type": "book", "note": build(kind, place)}
    del CALLS[:]
    assert caught(port.write_record, "b9", record) is None
    assert no_subclass(port.records["b9"], kind)
    assert port.records["b9"] == {"type": "book", "note": build(kind, place, plain=True)}
    assert CALLS == []


@pytest.mark.parametrize(("kind", "place"), CASES)
def test_the_port_replaces_its_state_by_a_copy_that_holds_a_subclass_as_the_plain_kind(kind, place):
    port = InMemoryTrialPort(stage="s", records={"b1": {"type": "book", "title": "T"}})
    record = {"type": "book", "title": "A title", "note": build(kind, place)}
    copy = TrialCopy("t", {"b1": {"type": "book", "title": "T"}, "b9": record})
    del CALLS[:]
    assert caught(port.replace, copy, (), ENTRY) is None
    assert port.stage == "t" and len(port.trajectory()) == 1
    assert no_subclass(port.records["b9"], kind)
    assert port.records["b9"] == expected_record(kind, place)
    assert CALLS == []


@pytest.mark.parametrize(("kind", "place"), CASES)
def test_the_records_of_a_scope_and_the_steps_copy_hold_the_plain_kind(kind, place):
    record = {"type": "book", "title": "A title", "note": build(kind, place)}
    del CALLS[:]
    scoped = caught(TrialCopy("", {"b1": record}).scoped, {})
    assert isinstance(scoped, dict), shown(scoped)
    assert no_subclass(scoped["b1"], kind) and scoped["b1"] == expected_record(kind, place)
    copied = caught(json_copy, {"b1": record})
    assert isinstance(copied, dict), shown(copied)
    assert no_subclass(copied["b1"], kind) and copied["b1"] == expected_record(kind, place)
    assert CALLS == []


@pytest.mark.parametrize(("kind", "place"), CASES)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_the_step_answers_over_a_state_that_holds_a_subclass(entry, kind, place):
    port = held_in(kind, place)
    step, _ = make(port=port)
    got = caught(
        getattr(step, entry), put_request({"b2": {"type": "book", "title": "T", "colour": "c"}})
    )
    assert isinstance(got, Trial if entry == "trial" else Landing), shown(got)
    if entry == "land":
        assert no_subclass(port.records["b1"], kind)
        assert port.records["b1"] == expected_record(kind, place)
    assert CALLS == []


@pytest.mark.parametrize(("kind", "place"), CASES)
def test_a_landing_whose_operation_writes_a_subclass_lands_it_as_the_plain_kind(kind, place):
    def write(copy, params):
        copy.records["b3"] = {
            "type": "book",
            "title": "T",
            "colour": "c",
            "note": build(kind, place),
        }

    step, port = make()
    step.operations["put"] = write
    got = caught(step.land, put_request({}))
    assert isinstance(got, Landing), shown(got)
    assert no_subclass(port.records["b3"], kind)
    assert port.records["b3"]["note"] == build(kind, place, plain=True)
    assert CALLS == []


# ---- the version of such a state is the version of its plain value


@pytest.mark.parametrize(("kind", "place"), CASES)
def test_the_version_of_a_state_that_holds_a_subclass_is_the_version_of_its_plain_value(
    kind, place
):
    port = held_in(kind, place)
    got = caught(port.version)
    assert isinstance(got, str) and len(got) == 64, shown(got)
    plain = InMemoryTrialPort(stage="", records={"b1": expected_record(kind, place)})
    assert got == plain.version()
    copied = caught(port.copy)
    assert isinstance(copied, TrialCopy), shown(copied)
    assert state_version(copied.stage, copied.records) == got
    assert CALLS == []


# ---- the copy shares nothing with the state, and keeps no state of the subclass

MUTABLE = [k for k, v in KINDS.items() if v[3]]


@pytest.mark.parametrize("kind", MUTABLE)
def test_changing_the_copy_of_a_subclass_changes_nothing_the_state_holds(kind):
    value = KINDS[kind][0]()
    port = InMemoryTrialPort(stage="", records={"b1": {"type": "book", "note": value}})
    before = {
        "a mapping": lambda: raw_dict(value),
        "a list": lambda: list(list.__iter__(value)),
        "a set": lambda: set(set.__iter__(value)),
        "a deque": lambda: list(collections.deque.__iter__(value)),
        "a byte array": lambda: bytes(bytearray.__getitem__(value, slice(None))),
    }[kind]
    held = before()
    del CALLS[:]
    copied = port.copy().records["b1"]["note"]
    {
        "a mapping": lambda: copied.update(z=1),
        "a list": lambda: copied.append(9),
        "a set": lambda: copied.add(9),
        "a deque": lambda: copied.append(9),
        "a byte array": lambda: copied.append(0),
    }[kind]()
    assert before() == held
    assert port.records["b1"]["note"] is value
    assert CALLS == []


def test_what_a_subclass_holds_beside_its_value_is_not_kept():
    value = subclass(dict, False)(a=1)
    value.extra = "state of the subclass"
    got = caught(InMemoryTrialPort(stage="", records={"b1": {"note": value}}).copy)
    assert isinstance(got, TrialCopy), shown(got)
    copied = got.records["b1"]["note"]
    assert type(copied) is dict and copied == {"a": 1}
    assert not hasattr(copied, "extra")


def test_a_text_enumeration_member_written_as_a_record_type_lands_as_its_plain_value():
    def write(copy, params):
        copy.records["n"] = {"type": Letters.BOOK, "title": "T", "colour": "c"}

    step, port = make()
    step.operations["put"] = write
    got = caught(step.land, put_request({}))
    assert isinstance(got, Landing), shown(got)
    assert type(port.records["n"]["type"]) is str and port.records["n"]["type"] == "book"


# ---- a value of no plain kind is still refused, in a subclass as anywhere


class Plain:
    pass


@pytest.mark.parametrize(
    "holder",
    [
        lambda v: subclass(dict, False)(a=v),
        lambda v: subclass(list, False)([v]),
        lambda v: subclass(tuple)((v,)),
        lambda v: subclass(set)({v}),
        lambda v: subclass(frozenset)(frozenset({v})),
        lambda v: subclass(dict, False)({v: 1}),
        lambda v: subclass(collections.deque, False)([v]),
    ],
    ids=[
        "a mapping value",
        "a list",
        "a tuple",
        "a set",
        "a frozen set",
        "a mapping key",
        "a deque",
    ],
)
def test_a_subclass_that_holds_an_object_of_the_authors_class_is_refused_for_that_member(holder):
    value = holder(Plain())
    port = InMemoryTrialPort(stage="", records={"b1": {"type": "book", "note": value}})
    del CALLS[:]
    err = caught(port.copy)
    assert isinstance(err, Refused), shown(err)
    assert "`Plain`" in err.found
    step, _ = make(port=port)
    for entry in ("trial", "land"):
        got = caught(getattr(step, entry), req("look"))
        assert isinstance(got, Refusal) and "not plain data" in got.found, shown(got)
    assert CALLS == []


def test_a_time_with_a_zone_of_the_authors_kind_in_a_subclass_of_a_time_is_refused():
    class Zone(datetime.tzinfo):
        def utcoffset(self, when):
            CALLS.append("utcoffset")
            return datetime.timedelta(0)

    value = subclass(datetime.datetime)(2026, 12, 23, tzinfo=Zone())
    port = InMemoryTrialPort(stage="", records={"b1": {"type": "book", "note": value}})
    del CALLS[:]
    assert isinstance(caught(port.copy), Refused)
    assert CALLS == []
