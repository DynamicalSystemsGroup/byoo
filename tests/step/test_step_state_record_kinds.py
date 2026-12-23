"""A record that is a subclass of a mapping is read as the mapping is: its status is asked too; and a default mapping may
have any plain kind of the standard library as its default.

The port holds a record of a subclass of `dict` as a plain `dict` (read by `dict.items`, running none of its methods), and
a status in it that is not exactly a `str` is refused as a status first, in the base's own text, as for a record of
exactly `dict` (`test_step_state_status_first.py`). The mapping of the records itself may be such a subclass as well.
A default mapping is held with its default when that is a plain kind the standard library has (a list, a mapping, a set,
a number, a text, a deque, an ordered mapping, a counter, a byte array, a decimal ...), and refused for any default that is
a kind of the author's.
"""

from __future__ import annotations

import collections
import decimal
import enum
import fractions

import pytest
from step_kit import make, req

from byoo.process import Refusal, RefusalKind
from byoo.process.refusal import status_kind_refusal
from byoo.records.kinds import Refused
from byoo.step import InMemoryTrialPort, TrajectoryEntry, TrialCopy

CALLS: list[str] = []


def loud(name):
    def method(self, *a, **k):
        CALLS.append(name)
        raise RuntimeError(f"{name} ran")

    return method


class LoudRecord(dict):
    items = loud("items")
    get = loud("get")
    keys = loud("keys")
    values = loud("values")
    __iter__ = loud("iter")
    __getitem__ = loud("getitem")
    __contains__ = loud("contains")
    __len__ = loud("len")
    __eq__ = loud("eq")
    __reduce_ex__ = loud("reduce_ex")


class LoudRecords(LoudRecord):
    pass


class Text(str):
    __str__ = loud("str")
    __eq__ = loud("eq")


class Colour(enum.Enum):
    RED = "open"


Named = enum.StrEnum("Named", {"OPEN": "open"})

STATUSES = {
    "a subclass of str": lambda: Text("open"),
    "an enum member": lambda: Colour.RED,
    "a member of a str enum": lambda: Named.OPEN,
}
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


def expected(value):
    got = status_kind_refusal(value, "the status of record `b1`")
    assert got is not None
    return got


def record(status):
    return LoudRecord(type="book", title="A title", colour="red", status=status)


@pytest.mark.parametrize("make_status", STATUSES.values(), ids=STATUSES)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_the_status_of_a_record_that_is_a_subclass_of_a_mapping_is_asked(entry, make_status):
    status = make_status()
    port = InMemoryTrialPort(stage="", records={"b1": record(status)})
    step, _ = make(port=port)
    got = caught(getattr(step, entry), req("look"))
    assert isinstance(got, Refusal), type(got).__name__
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert got == expected(status)
    assert CALLS == []


@pytest.mark.parametrize("make_status", STATUSES.values(), ids=STATUSES)
def test_the_status_of_a_record_in_a_mapping_of_records_of_a_subclass_is_asked(make_status):
    status = make_status()
    port = InMemoryTrialPort(stage="", records=LoudRecords(b1=record(status)))
    err = caught(port.copy)
    assert isinstance(err, Refused), type(err).__name__
    assert err.refusal == expected(status)
    assert CALLS == []


@pytest.mark.parametrize("entry", ("trial", "land"))
def test_a_record_that_is_a_subclass_of_a_mapping_with_a_plain_status_is_held_as_a_mapping(entry):
    copy = caught(InMemoryTrialPort(stage="", records=LoudRecords(b1=record("open"))).copy)
    assert isinstance(copy, TrialCopy), type(copy).__name__
    assert type(copy.records) is dict and type(copy.records["b1"]) is dict
    assert copy.records["b1"]["status"] == "open"
    step, _ = make(port=InMemoryTrialPort(stage="", records={"b1": record("open")}))
    assert not isinstance(caught(getattr(step, entry), req("look")), Exception)
    assert CALLS == []


# ---- the defaults of a default mapping

STANDARD = [
    list,
    dict,
    set,
    frozenset,
    tuple,
    int,
    float,
    str,
    bytes,
    bool,
    complex,
    collections.deque,
    collections.OrderedDict,
    collections.Counter,
    collections.defaultdict,
    bytearray,
    decimal.Decimal,
    fractions.Fraction,
]


@pytest.mark.parametrize("factory", STANDARD, ids=lambda f: f.__name__)
def test_a_default_mapping_whose_default_is_a_plain_kind_of_the_standard_library_is_copied(factory):
    port = InMemoryTrialPort(
        stage="", records={"b1": {"type": "book", "note": collections.defaultdict(factory, k=1)}}
    )
    got = caught(port.copy)
    assert isinstance(got, TrialCopy), f"{type(got).__name__}: {getattr(got, 'found', '')}"[:200]
    copied = got.records["b1"]["note"]
    assert copied.default_factory is factory and copied == {"k": 1}
    assert copied is not port.records["b1"]["note"]
