"""A reading carries its source, the sensor's declared procedure and the time the sensor took it (C-B1.5, C-B1.13).

A sensor with no declared procedure is refused at assembly, naming the sensor (the form of C-P3.3). A reading
returned without the time the sensor took it, or without its procedure, is a code failure of the adapter (C-B1.5): the
read raises, naming the sensor, and nothing enters the state of play. Every sensor supplies a time. The base checks no proof of a source (C-B1.9).
"""

from __future__ import annotations

from dataclasses import fields, replace
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
from contract_examples.fishery import CASE, START, Run, fishery, gauges
from functional.base import Act, HeldState, Pos, Read, instant
from logical import binding as bd
from logical.declarations import with_declared_reads
from logical.examples import sensing as ls
from support.world import EmulatedWorld, Sensor, resolution_instant

TAKEN = "2026-12-30T09:00:00-05:00"


def test_a_reading_holds_its_source_its_procedure_and_the_time_the_sensor_took_it():
    assert [f.name for f in fields(Read)] == [
        "value",
        "token",
        "source",
        "time",
        "procedure",
        "taken_at",
    ]


def test_a_sensor_declaring_no_procedure_is_refused_at_assembly_naming_it():
    world = EmulatedWorld({("c1", "level"): 1.0})
    bare = Sensor("bare gauge", world, {"reading_a": "level"}, procedure=None)
    with pytest.raises(ValueError, match=r"sensor 'bare gauge' declares no procedure \(C-B1.13\)"):
        bd.observation(ls.watch(), [bare], None)
    blank = Sensor("blank gauge", world, {"reading_a": "level"}, procedure="")
    with pytest.raises(ValueError, match="sensor 'blank gauge' declares no procedure"):
        bd.observation(ls.watch(), [blank], None)
    own = SimpleNamespace(name="own", claims=None, reports=None, sense=lambda k, n: None)
    with pytest.raises(ValueError, match="sensor 'own' declares no procedure"):
        bd.observation(ls.watch(), [own], None)


def test_a_kit_sensor_made_with_no_procedure_is_refused_naming_the_field_it_has_no_default():
    world = EmulatedWorld({("c1", "level"): 1.0})
    with pytest.raises(TypeError, match="procedure"):
        Sensor("x", world)  # type: ignore[call-arg]


def test_a_sensor_declaring_a_procedure_assembles_and_one_among_others_is_still_named():
    world = EmulatedWorld({("c1", "level"): 1.0})
    good = Sensor("good", world, {"reading_a": "level"}, procedure="float gauge")
    assert callable(bd.observation(ls.watch(), [good], None))
    bare = Sensor("bare", world, {"reading_b": "level"}, procedure=None)
    with pytest.raises(ValueError, match="sensor 'bare' declares no procedure"):
        bd.observation(ls.watch(), [good, bare], None)


def test_a_kit_sensor_supplies_the_time_of_the_emulated_resolution_or_its_own_clock():
    world = EmulatedWorld({("c1", "level"): 1.0})
    timed = Sensor("timed", world, {"reading_a": "level"}, procedure="float gauge")
    first, later = timed.read(("c1", "reading_a"), 5), timed.read(("c1", "reading_a"), 6)
    assert first.taken_at and later.taken_at > first.taken_at and first.time == 5
    clocked = Sensor(
        "clocked", world, {"reading_a": "level"}, procedure="float gauge", clock=lambda n: TAKEN
    )
    assert clocked.read(("c1", "reading_a"), 5).taken_at == TAKEN


class Omit:
    """A fault that makes the sensor a stub: each reading it returns omits ``field``."""

    def __init__(self, field, value=None):
        self.field, self.value = field, value

    def apply(self, key, record):
        return replace(record, **{self.field: self.value})


@pytest.mark.parametrize(
    ("field", "value", "what"),
    [
        ("taken_at", None, "the time it took it"),
        ("taken_at", "", "the time it took it"),
        ("procedure", None, "its procedure"),
        ("procedure", "", "its procedure"),
    ],
)
def test_a_reading_returned_without_its_time_or_procedure_is_a_code_failure_and_changes_nothing(
    field, value, what
):
    world = EmulatedWorld({(CASE, k): v for k, v in START.items()})
    sonar, trawl, tally = gauges(world)
    run = Run(sensors=[sonar.faulted(Omit(field, value)), trawl, tally])
    run.do("open_season")
    before = run.x
    with pytest.raises(
        ValueError, match=rf"sensor 'sonar' returned a reading without {what} \(C-B1.5\)"
    ):
        run.do("harvest", params={"haul": 1.0})
    assert run.x is before  # nothing entered the state of play


def test_a_clock_sensors_reading_carries_its_procedure_and_the_instant_it_took():
    clock = bd.ClockSensor(lambda: datetime(2026, 1, 1, tzinfo=UTC))
    got = clock.sense(("c1", "clock"), 3)
    assert got.procedure and got.taken_at == "2026-01-01T00:00:00+00:00" and got.time == 3


def test_the_observation_update_carries_source_procedure_and_time_into_the_state_of_play():
    run = Run()
    run.do("open_season")
    seen = run.do("harvest", params={"haul": 3.0})["observation.observation"]
    trawl = seen[(CASE, "stock_trawl")]
    stock = seen[(CASE, "stock")]  # the fact the update wrote from a gauge's reading
    assert (stock.source, stock.procedure, stock.taken_at) == (
        trawl.source,
        trawl.procedure,
        trawl.taken_at,
    )
    assert (stock.source, stock.procedure) == ("trawl", "net haul") and stock.taken_at


def test_the_base_checks_no_proof_of_a_source_a_second_sensor_may_carry_the_same_name():
    world = EmulatedWorld({(CASE, "stock"): 1.0})
    sonar, trawl, tally = gauges(world)
    twin = Sensor("sonar", world, {"extra": "stock"}, procedure="anything")
    assert callable(bd.observation(fishery(), [sonar, trawl, tally, twin], None))


def test_the_records_reading_adapter_gives_each_reading_a_procedure_and_a_time():
    decl = fishery()
    rig = lambda i: {"observation": {}}  # a rig whose sensor read nothing of its own
    sense = with_declared_reads(rig, decl, "records")
    i = {
        "move": Act("harvest", CASE, {"haul": 1.0}),
        "held": HeldState({CASE: Pos("open")}),
        "world": {(CASE, "stock"): (40.0, 1)},
    }
    seen = sense(i)["observation"]
    assert seen and all(isinstance(r, Read) for r in seen.values())
    assert all(r.procedure and r.taken_at for r in seen.values())


@pytest.mark.parametrize("n", [0, 59, 3600, 86_399, 86_400, 100_000, 10_000_000])
def test_a_resolutions_instant_is_a_valid_instant_for_any_index(n):
    got = datetime.fromisoformat(instant(n))
    assert got.utcoffset() is not None and got == datetime(2026, 1, 1, tzinfo=UTC) + timedelta(
        seconds=n
    )
    assert resolution_instant(n) == instant(n)  # the kit's time is the spec's, not a second one
