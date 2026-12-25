"""A time or a date and time is held with a zone that is none, exactly `timezone` or exactly `ZoneInfo`, and refused for any other.

A date and time (`datetime`) or a time of day (`time`) of exactly its kind is plain data when its zone is none, exactly
`datetime.timezone` or exactly `zoneinfo.ZoneInfo` (a zone the standard library names and that holds no code of the
author's): it is held as it is, with the zone it has, by every entry of the port (`copy`, `write_record`, `replace`,
`scoped`, `json_copy`) and of the step (a trial and a landing, with the whole judge and with the region judge). Any other
zone (a subclass of `ZoneInfo`, a zone of the author's, one of another library) is refused, with a bounded reason that
names the ZONE ('a time zone of kind X, which is not plain data') and not the date and time, and no method of the zone
runs: its kind is read from its type alone.
"""

from __future__ import annotations

import datetime
import zoneinfo

import pytest
from shelf_rdf import ONTOLOGY, OPERATIONS, REGISTRY, SEED, SHAPES, graph_of, name_of
from step_kit import make, req
from step_kit import put as put_request
from test_step_state_exotic_subclasses import ARMED, CALLS, armed, shown, state_of, trap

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
from byoo.step.step import json_copy

ENTRY = TrajectoryEntry("put", "Kim", "keeper", None, "2026-12-23T00:00:00Z")
PARIS = zoneinfo.ZoneInfo("Europe/Paris")
FIXED = datetime.timezone(datetime.timedelta(hours=2))
EDIT = Request(
    "edit",
    "Kim",
    "keeper",
    {},
    {"set": {"e": {"type": "book", "on": "s2", "title": "E", "status": "open"}}},
)


class Author(datetime.tzinfo):
    def utcoffset(self, when):
        CALLS.append("utcoffset")
        raise RuntimeError("utcoffset ran")

    def dst(self, when):
        return None

    def tzname(self, when):
        return "A"


Hostile = trap(zoneinfo.ZoneInfo, utcoffset=lambda self, when: CALLS.append("utcoffset"))

ACCEPTED = {
    "none": None,
    "a fixed offset": FIXED,
    "utc": datetime.UTC,
    "a named zone": PARIS,
    "the zone utc": zoneinfo.ZoneInfo("UTC"),
}
REFUSED = {
    "a subclass of a named zone": lambda: Hostile("UTC"),
    "a zone of the author's": Author,
    "a zone of the author's that is a subclass of a fixed offset's kind": lambda: trap(Author)(),
}
KINDS = {
    "a date and time": lambda zone: datetime.datetime(2026, 1, 1, 7, 5, fold=1, tzinfo=zone),
    "a time of day": lambda zone: datetime.time(7, 5, fold=1, tzinfo=zone),
}


@pytest.fixture(autouse=True)
def clean():
    ARMED[0] = False
    del CALLS[:]
    yield
    ARMED[0] = False
    del CALLS[:]


def landing_state(value):
    return state_of([value, {"k": value}])


@pytest.mark.parametrize("zone", ACCEPTED.values(), ids=ACCEPTED)
@pytest.mark.parametrize("kind", KINDS)
def test_a_value_with_such_a_zone_is_held_as_it_is_by_every_entry_of_the_port(kind, zone):
    value = KINDS[kind](zone)
    port = InMemoryTrialPort(stage="", records=landing_state(value))
    got = armed(port.copy)
    assert isinstance(got, TrialCopy), shown(got)
    note = got.records["b1"]["note"]
    assert note[0] == value and note[0].tzinfo is zone and note[1]["k"] is note[0]
    other = InMemoryTrialPort(stage="", records={})
    assert armed(other.write_record, "b9", {"type": "book", "note": [value]}) is None
    assert other.records["b9"]["note"][0] == value and other.records["b9"]["note"][0].tzinfo is zone
    again = InMemoryTrialPort(stage="", records={})
    result = armed(
        again.replace, TrialCopy("t", {"b9": {"type": "book", "note": [value]}}), (), ENTRY
    )
    assert result is None and again.records["b9"]["note"][0].tzinfo is zone
    scoped = armed(TrialCopy("", state_of([value])).scoped, {})
    assert isinstance(scoped, dict) and scoped["b1"]["note"][0] == value
    copied = armed(json_copy, state_of([value]))
    assert isinstance(copied, dict) and copied["b1"]["note"][0].tzinfo is zone
    assert CALLS == []


@pytest.mark.parametrize("zone", ACCEPTED.values(), ids=ACCEPTED)
@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_a_step_over_a_state_with_such_a_zone_answers_with_the_whole_judge_and_the_region_judge(
    entry, kind, zone
):
    value = KINDS[kind](zone)
    step, _ = make(port=InMemoryTrialPort(stage="", records=landing_state(value)))
    got = armed(
        getattr(step, entry), put_request({"b2": {"type": "book", "title": "T", "colour": "c"}})
    )
    assert isinstance(got, Trial if entry == "trial" else Landing), shown(got)
    records = {name: dict(rec) for name, rec in SEED.items()}
    records["a"]["note"] = value
    port = InMemoryTrialPort(stage="", records=records)
    judge = RegionJudge(REGISTRY, SHAPES, graph_of, name_of=name_of)
    region = Step(ONTOLOGY, port, operations=OPERATIONS, judge=judge)
    got = armed(getattr(region, entry), EDIT)
    assert isinstance(got, Trial if entry == "trial" else Landing), shown(got)
    assert CALLS == []


def refused_for_its_zone(err, zone):
    assert isinstance(err, Refused), shown(err)
    assert "a time zone of kind" in err.found and "not plain data" in err.found
    assert (
        type(zone).__name__ in err.found
        and "`datetime`" not in err.found
        and "`time`" not in err.found
    )
    assert all(
        0 < len(p) <= TEXT_BOUND and "\n" not in p for p in (err.found, err.where, err.required)
    )


@pytest.mark.parametrize("make_zone", REFUSED.values(), ids=REFUSED)
@pytest.mark.parametrize("kind", KINDS)
def test_a_value_with_any_other_zone_is_refused_for_its_zone_by_every_entry_of_the_port(
    kind, make_zone
):
    zone = make_zone()
    value = KINDS[kind](zone)
    port = InMemoryTrialPort(stage="s", records=landing_state(value))
    refused_for_its_zone(armed(port.copy), zone)
    other = InMemoryTrialPort(stage="s", records=state_of("plain"))
    refused_for_its_zone(armed(other.write_record, "b9", {"type": "book", "note": [value]}), zone)
    copy = TrialCopy("t", {**state_of("plain"), "b9": {"type": "book", "note": [value]}})
    refused_for_its_zone(armed(other.replace, copy, (), ENTRY), zone)
    assert other.stage == "s" and list(other.records) == ["b1"] and other.trajectory() == ()
    refused_for_its_zone(armed(TrialCopy("", state_of([value])).scoped, {}), zone)
    refused_for_its_zone(armed(json_copy, state_of([value])), zone)
    assert CALLS == []


@pytest.mark.parametrize("make_zone", REFUSED.values(), ids=REFUSED)
@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("entry", ("trial", "land"))
def test_a_step_refuses_a_state_with_any_other_zone_for_its_zone(entry, kind, make_zone):
    zone = make_zone()
    value = KINDS[kind](zone)
    port = InMemoryTrialPort(stage="", records=landing_state(value))
    step, _ = make(port=port)
    got = armed(getattr(step, entry), req("look"))
    assert isinstance(got, Refusal), shown(got)
    assert got.kind is RefusalKind.DECLARATION_UNMET and "a time zone of kind" in got.found
    records = {name: dict(rec) for name, rec in SEED.items()}
    records["a"]["note"] = value
    region_port = InMemoryTrialPort(stage="", records=records)
    judge = RegionJudge(REGISTRY, SHAPES, graph_of, name_of=name_of)
    region = Step(ONTOLOGY, region_port, operations=OPERATIONS, judge=judge)
    got = armed(getattr(region, entry), EDIT)
    assert isinstance(got, Refusal), shown(got)
    assert "a time zone of kind" in got.found
    assert "e" not in region_port.records and region_port.trajectory() == () and CALLS == []
