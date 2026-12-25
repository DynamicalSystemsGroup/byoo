"""The port holds plain data and nothing else: any other value is refused at the port, and no method of it runs.

A state is plain data by this port's convention, and a trial copy "may be changed freely" (`TrialPort.copy`). A copy
that shares a value it does not copy lets a trial change the state it was made from, and a copy made by asking each
value to copy itself (`copy.deepcopy`) runs methods the author wrote. So the records the port copies, writes and keeps
are of these kinds only: a mapping, a list, a tuple, a set, a frozen set, a deque and a byte array of exactly those
kinds (copied, parts shared inside the value staying shared, a list that holds itself holding its copy), and the
immutable standard kinds, held as they are (a text, a number, a truth value, none, bytes, a date or a time, a
duration, a zone, a range, a slice of whole numbers, an address, a path, a unique identifier, a fraction, a decimal,
`...`). Any other value (an object of the author's class, a subclass of a standard kind, a time with a zone of the
author's, a kind of any other name) is refused at the port, with a bounded reason on one line, and the state is
unchanged: `copy`, `replace`, `write_record`, `TrialCopy.scoped`, `json_copy` raise `Refused` and the step returns it
as the refusal `DECLARATION_UNMET` (a trial and a landing, over a state that holds one or when the operation writes
one). A kind is told by the exact type of the value, never by a question to the value.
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
from step_kit import make, req
from step_kit import put as put_request

from byoo.process import Refusal, RefusalKind
from byoo.records.kinds import Refused
from byoo.shown import TEXT_BOUND
from byoo.step import InMemoryTrialPort, TrajectoryEntry, TrialCopy
from byoo.step import state as state_module
from byoo.step import step as step_module
from byoo.step.step import json_copy

CALLS: list[str] = []


def loud(name):
    def method(self, *a, **k):
        CALLS.append(name)
        raise RuntimeError(f"{name} ran")

    return method


class Loud:
    """An object of the author's class whose every method of interest records that it ran."""

    __deepcopy__ = loud("deepcopy")
    __copy__ = loud("copy")
    __reduce_ex__ = loud("reduce_ex")
    __reduce__ = loud("reduce")
    __eq__ = loud("eq")
    __repr__ = loud("repr")
    __str__ = loud("str")
    __bool__ = loud("bool")
    __getstate__ = loud("getstate")

    def __hash__(self):
        CALLS.append("hash")
        return 7

    @property
    def __class__(self):
        CALLS.append("class")
        return Loud


class LoudText(str):
    __eq__ = loud("eq")
    __repr__ = loud("repr")
    __str__ = loud("str")
    __reduce_ex__ = loud("reduce_ex")

    def __hash__(self):
        CALLS.append("hash")
        return 7


class LoudInt(int):
    __repr__ = loud("repr")
    __reduce_ex__ = loud("reduce_ex")


class LoudList(list):
    __iter__ = loud("iter")
    __reduce_ex__ = loud("reduce_ex")


class LoudDict(dict):
    items = loud("items")
    __iter__ = loud("iter")
    __reduce_ex__ = loud("reduce_ex")


class LoudSet(set):
    __iter__ = loud("iter")
    __reduce_ex__ = loud("reduce_ex")


class LoudTuple(tuple):
    __iter__ = loud("iter")
    __reduce_ex__ = loud("reduce_ex")


class Colour(enum.StrEnum):
    RED = "red"


class Zone(datetime.tzinfo):
    def utcoffset(self, when):
        CALLS.append("utcoffset")
        return datetime.timedelta(0)


class Meta(type):
    def __eq__(cls, other):
        CALLS.append("metaclass eq")
        return False

    def __hash__(cls):
        CALLS.append("metaclass hash")
        return 1


class OfMeta(metaclass=Meta):
    pass


class Money(decimal.Decimal):
    pass


# the values the port refuses: name -> (a function that makes one, whether it can be a key or a set member)
HOSTILE = {
    "an object of the author's class": (Loud, True),
    "a plain object": (object, True),
    "a time with a zone of the author's kind": (
        lambda: datetime.datetime(2026, 12, 23, tzinfo=Zone()),
        True,
    ),
    "an object of a kind with a metaclass of the author's": (OfMeta, True),
}
PLACES = {
    "a field": (lambda v: {"note": v()}, False),
    "a list": (lambda v: {"note": [1, v()]}, False),
    "a tuple": (lambda v: {"note": (v(),)}, False),
    "a mapping value": (lambda v: {"note": {"deep": {"k": v()}}}, False),
    "a deque": (lambda v: {"note": collections.deque([[v()]])}, False),
    "a set": (lambda v: {"note": {v()}}, True),
    "a mapping key": (lambda v: {"note": {v(): 1}}, True),
    "the status": (lambda v: {"status": v()}, False),
}
CASES = [
    pytest.param(h, p, id=f"{hn} as {pn}")
    for hn, (h, hashable) in HOSTILE.items()
    for pn, (p, needs_hash) in PLACES.items()
    if hashable or not needs_hash
]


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


def held_by(value_of, place):
    """A shelf holding book `b1` with the value in `place`; the value is made, then the record of calls cleared."""
    book = {"type": "book", "title": "A title", "colour": "red", **place(value_of)}
    del CALLS[:]
    return InMemoryTrialPort(stage="", records={"b1": book})


def shown(value):
    """What a failed assertion says of a value: its kind and, for an exception or a refusal, its first line."""
    return f"{type(value).__name__}: {getattr(value, 'found', '')}"[:200]


def one_line(text):
    return isinstance(text, str) and 0 < len(text) <= TEXT_BOUND and "\n" not in text


def bounded(err):
    assert isinstance(err, Refused), shown(err)
    assert all(one_line(p) for p in (err.found, err.where, err.required)), (
        err.found,
        err.where,
        err.required,
    )
    assert len(str(err)) <= TEXT_BOUND


ENTRY = TrajectoryEntry("put", "Kim", "keeper", None, "2026-12-23T00:00:00Z")


# ---- the port refuses every value that is not plain data, and runs no method of it


@pytest.mark.parametrize(("value", "place"), CASES)
def test_the_port_refuses_to_copy_a_state_that_holds_such_a_value(value, place):
    port = held_by(value, place)
    held = port.records["b1"]
    bounded(caught(port.copy))
    assert port.records["b1"] is held
    assert CALLS == []


@pytest.mark.parametrize(("value", "place"), CASES)
def test_the_port_refuses_to_write_a_record_that_holds_such_a_value(value, place):
    port = InMemoryTrialPort(stage="", records={"b1": {"type": "book", "title": "T"}})
    record = {"type": "book", "title": "A title", **place(value)}
    del CALLS[:]
    bounded(caught(port.write_record, "b9", record))
    assert set(port.records) == {"b1"}
    assert CALLS == []


@pytest.mark.parametrize(("value", "place"), CASES)
def test_the_port_refuses_a_replacement_whose_copy_holds_such_a_value_and_changes_nothing(
    value, place
):
    port = InMemoryTrialPort(stage="s", records={"b1": {"type": "book", "title": "T"}})
    record = {"type": "book", "title": "A title", **place(value)}
    copy = TrialCopy("t", {"b1": {"type": "book", "title": "T2"}, "b9": record})
    del CALLS[:]
    bounded(caught(port.replace, copy, (), ENTRY))
    assert (port.stage, port.records) == ("s", {"b1": {"type": "book", "title": "T"}})
    assert port.trajectory() == () and port.process_records() == ()
    assert CALLS == []


@pytest.mark.parametrize(("value", "place"), CASES)
def test_the_records_of_a_scope_of_a_copy_that_holds_such_a_value_are_refused(value, place):
    record = {"type": "book", "title": "A title", **place(value)}
    copy = TrialCopy("", {"b1": record})
    del CALLS[:]
    bounded(caught(copy.scoped, {}))
    assert CALLS == []


@pytest.mark.parametrize(("value", "place"), CASES)
def test_the_step_copy_of_records_that_hold_such_a_value_is_refused(value, place):
    records = {"b1": {"type": "book", "title": "A title", **place(value)}}
    del CALLS[:]
    bounded(caught(json_copy, records))
    assert CALLS == []


# ---- the step returns the refusal, over a state that holds one and when its operation writes one


@pytest.mark.parametrize(("value", "place"), CASES)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_the_step_refuses_over_a_state_that_holds_such_a_value(entry, value, place):
    port = held_by(value, place)
    step, _ = make(port=port)
    before = (port.stage, port.records["b1"])
    got = caught(getattr(step, entry), req("look"))
    assert isinstance(got, Refusal), shown(got)
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert all(one_line(p) for p in (got.found, got.where, got.required))
    assert (port.stage, port.records["b1"]) == before
    assert port.trajectory() == ()
    assert CALLS == []


@pytest.mark.parametrize("value", [v for v, _ in HOSTILE.values()], ids=list(HOSTILE))
def test_the_step_refuses_a_landing_whose_operation_writes_such_a_value_and_changes_nothing(value):
    def write(copy, params):
        copy.records["b2"] = {"type": "book", "title": "T", "colour": "c", "note": value()}

    step, port = make()
    step.operations["put"] = write
    before = {n: dict(r) for n, r in port.records.items()}
    del CALLS[:]
    got = caught(step.land, put_request({}))
    assert isinstance(got, Refusal), shown(got)
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert all(one_line(p) for p in (got.found, got.where, got.required))
    assert port.records == before and port.trajectory() == ()
    assert CALLS == []


def test_a_trial_cannot_change_an_object_the_state_holds():
    class Counter:
        def __init__(self):
            self.n = 0

    held = Counter()
    port = InMemoryTrialPort(
        stage="", records={"b1": {"type": "book", "title": "T", "colour": "c", "note": held}}
    )

    def bump(copy, params):
        copy.records["b1"]["note"].n += 1

    step, _ = make(port=port)
    step.operations["put"] = bump
    for entry in ("trial", "land"):
        got = caught(getattr(step, entry), put_request({}))
        assert isinstance(got, Refusal), (entry, shown(got))
        assert held.n == 0
    assert port.records["b1"]["note"] is held


# ---- each entry judges the value at the one shared copy (`plain_copy`), never by a check of its own

SITES = {
    "copy": lambda rec: InMemoryTrialPort(stage="", records={"b1": rec}).copy(),
    "write_record": lambda rec: InMemoryTrialPort(stage="", records={}).write_record("b9", rec),
    "replace": lambda rec: InMemoryTrialPort(stage="s", records={}).replace(
        TrialCopy("t", {"b9": rec}), (), ENTRY
    ),
    "scoped": lambda rec: TrialCopy("", {"b1": rec}).scoped({}),
    "json_copy": lambda rec: json_copy({"b1": rec}),
    "trial": lambda rec: make(port=InMemoryTrialPort(stage="", records={"b1": rec}))[0].trial(
        req("look")
    ),
    "land": lambda rec: make(port=InMemoryTrialPort(stage="", records={"b1": rec}))[0].land(
        req("look")
    ),
}


@pytest.mark.parametrize("site", SITES)
def test_each_entry_hands_a_value_that_is_no_plain_data_to_the_shared_copy(site, monkeypatch):
    value = HOSTILE["an object of the author's class"][0]()
    record = {"type": "book", "title": "A title", **PLACES["a mapping key"][0](lambda: value)}
    del CALLS[:]
    seen = []
    real = state_module.plain_copy

    def spy(v, *args, **kwargs):
        seen.append(v)
        return real(v, *args, **kwargs)

    for module in (state_module, step_module):
        monkeypatch.setattr(module, "plain_copy", spy)
    caught(SITES[site], record)
    assert any(v is value for v in seen), site
    assert CALLS == []


# ---- the reason names the kind and is bounded


def test_the_reason_names_the_kind_of_the_value_and_says_what_a_state_holds():
    port = held_by(Loud, PLACES["a list"][0])
    err = caught(port.copy)
    assert isinstance(err, Refused), shown(err)
    assert "`Loud`" in err.found
    assert "plain" in err.required or "text" in err.required


@pytest.mark.parametrize("name", ["N" * 5000, "a\nb\x1b[31mc", "é" * 50])
def test_the_name_of_the_kind_is_shown_bounded_and_on_one_line(name):
    kind = type(name, (), {})
    err = caught(held_by(kind, PLACES["a field"][0]).copy)
    bounded(err)


# ---- the kinds a state holds are held as they are, and equal to what was put

SHARED = {
    "bytes": b"ab\x00",
    "a complex number": 1 + 2j,
    "a decimal": decimal.Decimal("1.50"),
    "a fraction": fractions.Fraction(3, 7),
    "a date": datetime.date(2026, 12, 23),
    "a time of day with no zone": datetime.datetime(2026, 12, 23, 7, 5),
    "a time in utc": datetime.datetime(2026, 12, 23, 7, 5, tzinfo=datetime.UTC),
    "a time of day": datetime.time(7, 5, tzinfo=datetime.UTC),
    "a duration": datetime.timedelta(seconds=90),
    "a zone": datetime.timezone(datetime.timedelta(hours=2)),
    "a range": range(2, 9, 3),
    "a slice": slice(1, None, 2),
    "an identifier": uuid.UUID(int=5),
    "a path": pathlib.PurePosixPath("a/b"),
    "an address": ipaddress.ip_address("10.0.0.1"),
    "a network": ipaddress.ip_network("10.0.0.0/8"),
    "an ellipsis": ...,
    "a text": "é",
    "a whole number": 10**30,
    "a float": 1.5,
    "a truth value": True,
    "none": None,
}


@pytest.mark.parametrize("name", SHARED)
def test_an_immutable_standard_kind_is_held_as_it_is(name):
    value = SHARED[name]
    port = InMemoryTrialPort(
        stage="", records={"b1": {"type": "book", "v": value, "n": [value], "m": {"k": (value,)}}}
    )
    got = caught(port.copy)
    assert isinstance(got, TrialCopy), shown(got)
    assert got.records["b1"]["v"] is value
    assert got.records["b1"]["n"][0] is value
    assert got.records["b1"]["m"]["k"][0] is value
    assert got.records["b1"]["n"] is not port.records["b1"]["n"]
    port.write_record("b2", {"type": "book", "v": value})
    assert port.records["b2"]["v"] is value


# ---- a default mapping is held with a default of a plain kind only


def test_a_default_mapping_whose_default_is_an_object_of_the_authors_is_refused():
    class Factory:
        def __call__(self):
            CALLS.append("called")
            return 1

    port = InMemoryTrialPort(
        stage="", records={"b1": {"type": "book", "note": collections.defaultdict(Factory())}}
    )
    bounded(caught(port.copy))
    port = InMemoryTrialPort(
        stage="", records={"b1": {"type": "book", "note": collections.defaultdict(Loud)}}
    )
    bounded(caught(port.copy))
    assert CALLS == []


@pytest.mark.parametrize("factory", [list, dict, set, int, str, tuple, None])
def test_a_default_mapping_whose_default_is_a_plain_kind_is_copied_with_it(factory):
    port = InMemoryTrialPort(
        stage="", records={"b1": {"type": "book", "note": collections.defaultdict(factory, k=1)}}
    )
    got = caught(port.copy)
    assert isinstance(got, TrialCopy), shown(got)
    copied = got.records["b1"]["note"]
    assert copied.default_factory is factory and copied == {"k": 1}
    assert copied is not port.records["b1"]["note"]
