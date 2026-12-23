"""A status the port holds that is not a plain text is refused as a status, before it is refused as a value.

A status is a declared name (AX-4), and the base refuses one that is not exactly a `str` with its own text (`which is
not exactly a str`, naming the record, the value shown as the formatter shows any value). The port holds plain data
only and refuses any other value, so a status that is an enumeration member, a text of a subclass or an object of the
author's own kind would be met first by that refusal ('not plain data'). The status is the offender the base knows
best, so it comes first: a status the port holds (or a copy to land holds, or a record to write holds) that the port
would refuse for its kind is refused with the base's text for a status, byte for byte the text
`status_kind_refusal` gives, through the port (`copy`, `write_record`, `replace`, `TrialCopy.scoped`) and the step (a
trial and a landing); a field that is not the status holding such a value is still refused as 'not plain data'. A
status that is plain data but no text (a number, a list) stays what it was: asked only of the records a request names.
"""

from __future__ import annotations

import enum

import pytest
from step_kit import make, req
from step_kit import put as put_request

from byoo.process import Refusal, RefusalKind
from byoo.process.refusal import status_kind_refusal
from byoo.records.kinds import Refused
from byoo.step import InMemoryTrialPort, Landing, TrajectoryEntry, Trial, TrialCopy

CALLS: list[str] = []


class Probe:
    def __repr__(self):
        CALLS.append("repr")
        return "probe"

    def __eq__(self, other):
        CALLS.append("eq")
        return False

    def __hash__(self):
        CALLS.append("hash")
        return 1

    def __reduce_ex__(self, protocol):
        CALLS.append("reduce_ex")
        raise RuntimeError("reduction ran")


class Colour(enum.Enum):
    RED = "open"


class Text(str):
    pass


Named = enum.StrEnum("Named", {"OPEN": "open"})

STATUSES = {
    "an enum member": lambda: Colour.RED,
    "a subclass of str": lambda: Text("open"),
    "a member of a str enum": lambda: Named.OPEN,
    "an object of the author's class": Probe,
    "a list that holds an object of the author's class": lambda: ["open", Probe()],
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


def expected(value, name="b1"):
    got = status_kind_refusal(value, f"the status of record `{name}`")
    assert got is not None
    return got


def held(status, **more):
    book = {"type": "book", "title": "A title", "colour": "red", "status": status, **more}
    return InMemoryTrialPort(stage="", records={"b1": book})


@pytest.mark.parametrize("make_status", STATUSES.values(), ids=STATUSES)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_the_step_refuses_a_held_status_with_the_texts_of_a_status_refusal(entry, make_status):
    status = make_status()
    step, _ = make(port=held(status))
    got = caught(getattr(step, entry), req("drop", record="b1"))
    assert isinstance(got, Refusal), type(got).__name__
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert got == expected(status)
    assert CALLS == []


@pytest.mark.parametrize("make_status", STATUSES.values(), ids=STATUSES)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_a_held_status_is_refused_as_a_status_when_the_request_names_no_record_too(
    entry, make_status
):
    status = make_status()
    step, _ = make(port=held(status))
    got = caught(getattr(step, entry), req("look"))
    assert isinstance(got, Refusal), type(got).__name__
    assert got == expected(status)
    assert CALLS == []


@pytest.mark.parametrize("make_status", STATUSES.values(), ids=STATUSES)
@pytest.mark.parametrize("field_first", (True, False))
def test_a_status_comes_first_whatever_the_order_of_the_fields_and_what_else_the_record_holds(
    field_first, make_status
):
    status = make_status()
    other = {"note": Probe()}
    book = {"type": "book", "title": "T"}
    book.update({**other, "status": status} if field_first else {"status": status, **other})
    port = InMemoryTrialPort(stage="", records={"b1": book})
    step, _ = make(port=port)
    got = caught(step.trial, req("drop", record="b1"))
    assert got == expected(status)
    assert CALLS == []


@pytest.mark.parametrize("entry", ("trial", "land"))
def test_a_field_that_is_not_the_status_holding_such_a_value_is_refused_as_not_plain_data(entry):
    step, _ = make(port=held("open", note=Probe()))
    got = caught(getattr(step, entry), req("drop", record="b1"))
    assert isinstance(got, Refusal), type(got).__name__
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert "not plain data" in got.found and "not exactly a str" not in got.found
    assert CALLS == []


@pytest.mark.parametrize("make_status", STATUSES.values(), ids=STATUSES)
def test_the_port_refuses_a_held_status_as_a_status(make_status):
    status = make_status()
    err = caught(held(status).copy)
    assert isinstance(err, Refused), type(err).__name__
    assert err.refusal == expected(status)
    assert CALLS == []


@pytest.mark.parametrize("make_status", STATUSES.values(), ids=STATUSES)
def test_the_port_refuses_to_write_a_record_whose_status_is_such_a_value_as_a_status(make_status):
    status = make_status()
    port = InMemoryTrialPort(stage="", records={})
    err = caught(port.write_record, "b9", {"type": "book", "status": status})
    assert isinstance(err, Refused), type(err).__name__
    assert err.refusal == expected(status, "b9")
    assert port.records == {}
    assert CALLS == []


@pytest.mark.parametrize("make_status", STATUSES.values(), ids=STATUSES)
def test_the_port_refuses_a_replacement_whose_copy_holds_such_a_status_as_a_status(make_status):
    status = make_status()
    port = InMemoryTrialPort(stage="", records={"b1": {"type": "book", "title": "T"}})
    copy = TrialCopy(
        "", {"b1": {"type": "book", "title": "T"}, "b9": {"type": "book", "status": status}}
    )
    err = caught(port.replace, copy, (), ENTRY)
    assert isinstance(err, Refused), type(err).__name__
    assert err.refusal == expected(status, "b9")
    assert set(port.records) == {"b1"}
    assert CALLS == []


@pytest.mark.parametrize("make_status", STATUSES.values(), ids=STATUSES)
def test_the_step_refuses_a_landing_whose_operation_writes_such_a_status_as_a_status(make_status):
    def write(copy, params):
        copy.records["b3"] = {"type": "book", "title": "T", "colour": "c", "status": make_status()}

    step, port = make()
    step.operations["put"] = write
    got = caught(step.land, put_request({}))
    assert isinstance(got, Refusal), type(got).__name__
    assert got.kind is RefusalKind.DECLARATION_UNMET and "the status of record `b3`" in got.found
    assert "not exactly a str" in got.found
    assert set(port.records) == {"b1", "b2"}
    assert CALLS == []


@pytest.mark.parametrize("make_status", STATUSES.values(), ids=STATUSES)
def test_the_records_of_a_scope_of_a_copy_that_holds_such_a_status_are_refused_as_a_status(
    make_status,
):
    status = make_status()
    copy = TrialCopy("", {"b1": {"type": "book", "status": status}})
    err = caught(copy.scoped, {})
    assert isinstance(err, Refused), type(err).__name__
    assert err.refusal == expected(status)
    assert CALLS == []


@pytest.mark.parametrize("status", [5, ["open"], {"open": 1}, 1.5, b"open"], ids=repr)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_a_plain_status_that_is_no_text_is_asked_only_of_the_records_a_request_names(entry, status):
    port = InMemoryTrialPort(
        stage="",
        records={
            "b1": {"type": "book", "title": "T", "colour": "c"},
            "b2": {"type": "book", "title": "T", "colour": "c", "status": status},
        },
    )
    step, _ = make(port=port)
    got = caught(
        getattr(step, entry), put_request({"b3": {"type": "book", "title": "T", "colour": "c"}})
    )
    assert isinstance(got, Trial if entry == "trial" else Landing), type(got).__name__
    named = caught(getattr(step, entry), req("drop", record="b2"))
    assert isinstance(named, Refusal) and "not exactly a str" in named.found
