"""An exact counter is held as a counter; a subclass of one is a plain mapping; a named tuple is a tuple.

A counter (`collections.Counter`) of exactly that kind is a standard container with no method of the author's to run: the
port copies it as a counter (equal, new, sharing nothing with the original), by every entry of the port (`copy`,
`write_record`, `replace`, `scoped`, `json_copy`) and of the step (a trial and a landing, with the whole judge and with the
region judge). A subclass of a counter is a subclass of a plain kind and is copied as the plain mapping, as any subclass
is; a named tuple is a subclass of a tuple of the author's making and is copied as a tuple.
"""

from __future__ import annotations

import collections

import pytest
from shelf_rdf import ONTOLOGY, OPERATIONS, REGISTRY, SEED, SHAPES, graph_of, name_of
from step_kit import make
from step_kit import put as put_request
from test_step_state_exotic_subclasses import ARMED, CALLS, armed, shown, state_of, trap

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
from byoo.step.step import json_copy

ENTRY = TrajectoryEntry("put", "Kim", "keeper", None, "2026-12-23T00:00:00Z")
PLACES = {
    "a field": lambda v: v,
    "a list member": lambda v: [1, v],
    "a mapping value": lambda v: {"deep": {"k": v}},
    "a tuple member": lambda v: (v,),
    "five levels down": lambda v: {"a": [({"b": [v]},)]},
}
EDIT = Request(
    "edit",
    "Kim",
    "keeper",
    {},
    {"set": {"e": {"type": "book", "on": "s2", "title": "E", "status": "open"}}},
)


@pytest.fixture(autouse=True)
def clean():
    ARMED[0] = False
    del CALLS[:]
    yield
    ARMED[0] = False
    del CALLS[:]


def dig(note, place):
    return {
        "a field": lambda n: n,
        "a list member": lambda n: n[1],
        "a mapping value": lambda n: n["deep"]["k"],
        "a tuple member": lambda n: n[0],
        "five levels down": lambda n: n["a"][0][0]["b"][0],
    }[place](note)


@pytest.mark.parametrize("place", PLACES)
def test_an_exact_counter_is_copied_as_a_counter_by_every_entry_of_the_port(place):
    original = collections.Counter("aab")
    port = InMemoryTrialPort(stage="", records=state_of(PLACES[place](original)))
    got = armed(port.copy)
    assert isinstance(got, TrialCopy), shown(got)
    out = dig(got.records["b1"]["note"], place)
    assert type(out) is collections.Counter and out == original and out is not original
    out["z"] = 9
    assert "z" not in original and "z" not in dig(port.records["b1"]["note"], place)
    other = InMemoryTrialPort(stage="", records={})
    assert (
        armed(other.write_record, "b9", {"type": "book", "note": PLACES[place](original)}) is None
    )
    assert type(dig(other.records["b9"]["note"], place)) is collections.Counter
    again = InMemoryTrialPort(stage="", records={})
    copy = TrialCopy("t", {"b9": {"type": "book", "note": PLACES[place](original)}})
    assert armed(again.replace, copy, (), ENTRY) is None
    assert type(dig(again.records["b9"]["note"], place)) is collections.Counter
    scoped = armed(TrialCopy("", state_of(PLACES[place](original))).scoped, {})
    assert type(dig(scoped["b1"]["note"], place)) is collections.Counter
    copied = armed(json_copy, state_of(PLACES[place](original)))
    assert type(dig(copied["b1"]["note"], place)) is collections.Counter and CALLS == []


@pytest.mark.parametrize("place", PLACES)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_a_step_over_a_state_that_holds_a_counter_keeps_it_a_counter(entry, place):
    port = InMemoryTrialPort(stage="", records=state_of(PLACES[place](collections.Counter("aab"))))
    step, _ = make(port=port)
    got = armed(
        getattr(step, entry), put_request({"b2": {"type": "book", "title": "T", "colour": "c"}})
    )
    assert isinstance(got, Trial if entry == "trial" else Landing), shown(got)
    assert type(dig(port.records["b1"]["note"], place)) is collections.Counter
    records = {name: dict(rec) for name, rec in SEED.items()}
    records["a"]["note"] = PLACES[place](collections.Counter("aab"))
    region_port = InMemoryTrialPort(stage="", records=records)
    judge = RegionJudge(REGISTRY, SHAPES, graph_of, name_of=name_of)
    region = Step(ONTOLOGY, region_port, operations=OPERATIONS, judge=judge)
    got = armed(getattr(region, entry), EDIT)
    assert isinstance(got, Trial if entry == "trial" else Landing), shown(got)
    assert type(dig(region_port.records["a"]["note"], place)) is collections.Counter
    assert CALLS == []


def test_a_landing_whose_operation_writes_a_counter_lands_a_counter():
    def write(copy, params):
        copy.records["b3"] = {
            "type": "book",
            "title": "T",
            "colour": "c",
            "note": collections.Counter(a=2),
        }

    step, port = make()
    step.operations["put"] = write
    got = step.land(put_request({}))
    assert isinstance(got, Landing), shown(got)
    assert type(port.records["b3"]["note"]) is collections.Counter
    assert port.records["b3"]["note"] == {"a": 2}


@pytest.mark.parametrize("place", PLACES)
def test_a_subclass_of_a_counter_is_copied_as_a_plain_mapping(place):
    value = trap(collections.Counter)(a=2)
    port = InMemoryTrialPort(stage="", records=state_of(PLACES[place](value)))
    got = armed(port.copy)
    assert isinstance(got, TrialCopy), shown(got)
    out = dig(got.records["b1"]["note"], place)
    assert type(out) is dict and out == {"a": 2} and CALLS == []


@pytest.mark.parametrize("place", PLACES)
def test_a_named_tuple_is_copied_as_a_tuple(place):
    value = collections.namedtuple("Pair", "a b")(1, 2)
    port = InMemoryTrialPort(stage="", records=state_of(PLACES[place](value)))
    got = port.copy()
    out = dig(got.records["b1"]["note"], place)
    assert type(out) is tuple and out == (1, 2)
