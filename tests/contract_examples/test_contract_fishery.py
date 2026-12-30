"""The fishery played against the contracts: a reading's how and when (F3), a metric range's default (F6) and who owns
the laws of motion (Q1).

Each test pins what the contract does today and passes; a correction of the contract is what turns one red.
"""

from __future__ import annotations

from dataclasses import fields

import pytest
from functional.base import Change, Pos, Read
from logical import binding as bd
from logical.declarations import GameDeclaration, Metric, Updates
from support.world import EmulatedWorld, Sensor

from contract_examples.fishery import CASE, START, Run, fishery, gauges, sensed_twice, tau


def refusal(v):
    """The refusals of a resolution as (kinds, names); none for a permissible decision."""
    d = v["decide.decision"]
    return tuple((kinds, names) for _, kinds, names in getattr(d, "refusals", ()))


def opened(**start) -> Run:
    run = Run(state={**START, **start})
    run.do("open_season")
    return run


# F3: a reading's how and when.


def test_f3_bind_refuses_two_sensors_claiming_one_variable():
    """The claim check holds: one declared variable has one sensor."""
    with pytest.raises(ValueError, match="'stock_sonar' is claimed by two sensors, 'a' and 'b'"):
        sensed_twice()
    world = EmulatedWorld({(CASE, "stock"): 1.0})
    with pytest.raises(ValueError, match="claims every variable, and another sensor is bound"):
        bd.observation(fishery(), [gauges(world)[0], Sensor("all", world)], None)


def test_f3_two_gauges_read_one_stock_under_two_variables_and_their_readings_differ_in_procedure_and_time():
    """The how and the when: two gauges of one stock read alike in value and token, and differ in source, procedure and time."""
    assert [f.name for f in fields(Read)] == [
        "value",
        "token",
        "source",
        "time",
        "procedure",
        "taken_at",
    ]
    run = opened()
    v = run.do("harvest", params={"haul": 3.0})
    seen = v["observation.observation"]
    sonar, trawl = seen[(CASE, "stock_sonar")], seen[(CASE, "stock_trawl")]
    assert (sonar.source, trawl.source) == ("sonar", "trawl")
    assert (sonar.value, sonar.token) == (trawl.value, trawl.token) == (40.0, 1)
    assert (sonar.procedure, trawl.procedure) == ("echo sounding", "net haul")
    assert sonar.taken_at != trawl.taken_at and None not in (sonar.taken_at, trawl.taken_at)
    assert sonar.time == trawl.time  # the resolution that read them is one


def test_f3_a_readings_time_is_the_time_the_sensor_took_it_beside_the_resolution_index():
    """The when: the sensor's time moves with each reading it takes; the index is the resolution's, and the token the world's."""
    run = opened()
    first = run.do("harvest", params={"haul": 1.0})["observation.observation"]
    n_first = run.x["held"].n - 1  # the index the resolution had
    run.grow()
    second = run.do("harvest", params={"haul": 1.0})["observation.observation"]
    n_second = run.x["held"].n - 1
    assert n_second > n_first
    for key in [(CASE, "stock_sonar"), (CASE, "stock_trawl")]:
        assert first[key].time == n_first and second[key].time == n_second
        assert isinstance(first[key].time, int)
        assert second[key].taken_at > first[key].taken_at  # the sensor's own time, later
        assert second[key].token > first[key].token  # the world's change, in the token


# F6: a metric range's silent default.


def test_f6_a_metric_declared_with_no_range_has_eps_zero_and_is_not_refused():
    metric = fishery().metric.metrics[0]
    assert metric.eps == 0.0
    assert Metric("m", ("catch",)).eps == 0.0


def test_f6_the_default_range_decides_within_only_at_zero():
    """Played: a catch at the quota is within; one fish over the quota is not, whatever the game meant by acceptable."""
    exact = opened(catch=9.0)
    exact.do("harvest", params={"haul": 1.0})  # catch 10, the quota: overcatch 0
    m = exact.assessment()
    assert (m.values, m.within) == ((0.0,), (True,))
    over = opened(catch=9.0)
    over.do("harvest", params={"haul": 1.5})  # catch 10.5: overcatch 0.5
    m = over.assessment()
    assert (m.values, m.within) == ((0.5,), (False,))


def test_f6_a_declared_range_decides_the_same_overcatch_otherwise():
    run = Run(fishery(eps=1.0), {**START, "catch": 9.0})
    run.do("open_season")
    run.do("harvest", params={"haul": 1.5})
    m = run.assessment()
    assert (m.values, m.within) == ((0.5,), (True,))


# Q1: the laws of motion's owner.


def test_q1_the_stocks_regrowth_is_the_games_forecast_and_reaches_no_fact_of_the_world():
    run = Run(fishery(forecasting=True))
    run.do("open_season")
    v = run.do("harvest", params={"haul": 3.0})
    ask = v["decide.decision"].reads["forecasts"]["stock_recovers"]
    assert ask == Change("forecast", CASE, {"stock": pytest.approx(52.0)}, 1)  # 40 + 0.5 * 40 * 0.6
    assert run.world.values()[(CASE, "stock")] == 37.0  # the forecast reached no fact
    before = run.world.values()[(CASE, "stock")]
    run.grow()  # the world regrows by its own dynamics, between resolutions
    assert run.world.values()[(CASE, "stock")] == pytest.approx(
        before + 0.5 * before * (1 - before / 100.0)
    )
    assert run.x["held"].sigma[CASE] == Pos("open")
    quiet = Run()  # no condition asks for it: no forecast is on the reads
    quiet.do("open_season")
    assert "forecasts" not in quiet.do("harvest", params={"haul": 3.0})["decide.decision"].reads


def test_q1_the_declaration_names_three_updates_and_tau_moves_stages_only():
    """The function slots of the declaration: `tau` gives a stage, and the world model's updates give the facts."""
    callable_fields = {f.name for f in fields(GameDeclaration) if "Callable" in str(f.type)}
    assert callable_fields == {
        "tau"
    }  # the position map is still the one function slot of the declaration
    assert {f.name for f in fields(Updates)} == {"moves", "forecast", "observation", "writes"}
    run = opened()
    before = run.x["held"].sigma[CASE]
    run.grow()
    assert (
        tau("harvest", before, {"haul": 1.0}) == before
    )  # a stage from an action and a position, whatever the stock
    updates = fishery().updates
    assert set(updates.moves) == {"harvest"} and updates.forecast and updates.observation


def test_q1_what_a_harvest_does_to_the_stock_is_declared_by_its_move_update():
    decl = fishery()
    assert decl.action("harvest").update == "harvest"
    assert decl.writes("harvest", {"haul": 3.0}, {"stock": 40.0, "catch": 0.0}, 1) == {
        "catch": 3.0,
        "stock": 37.0,
    }
    run = opened()
    v = run.do("harvest", params={"haul": 3.0})
    done = v["actuate.move_result"]
    assert done.written == ("catch", "stock")
    assert done.changes == (Change("move", CASE, {"catch": 3.0, "stock": 37.0}, 1),)
    assert (
        run.world.values()[(CASE, "stock")] == 37.0 and run.world.values()[(CASE, "catch")] == 3.0
    )


def test_q1_the_quota_guard_bounds_a_running_total_and_the_harvest_may_overshoot_it():
    run = opened(catch=8.0)
    assert (
        run.do("harvest", params={"haul": 4.0})["actuate.move_result"].kind == "actuated"
    )  # 8 < 10, to 12
    again = run.do("harvest", params={"haul": 1.0})
    assert refusal(again) == ((("not admissible",), ("under_quota",)),)
    assert run.world.values()[(CASE, "catch")] == 12.0
