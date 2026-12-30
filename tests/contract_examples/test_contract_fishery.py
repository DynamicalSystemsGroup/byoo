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


def test_f3_two_gauges_read_one_stock_under_two_variables_and_their_readings_differ_only_in_source():
    """The how: a reading holds value, token, source and time, so two procedures read alike but for the source's name."""
    assert [f.name for f in fields(Read)] == [
        "value",
        "token",
        "source",
        "time",
    ]  # no field for how
    run = opened()
    v = run.do("harvest", params={"haul": 3.0})
    seen = v["observation.observation"]
    sonar, trawl = seen[(CASE, "stock_sonar")], seen[(CASE, "stock_trawl")]
    assert (sonar.source, trawl.source) == ("sonar", "trawl")
    assert (sonar.value, sonar.token) == (trawl.value, trawl.token) == (40.0, 1)
    assert Read(sonar.value, sonar.token, "x", sonar.time) == Read(
        trawl.value, trawl.token, "x", trawl.time
    )


def test_f3_a_readings_time_is_the_resolution_index_not_a_time_at_the_sensor():
    """The when: the reading's time is the index of the resolution that read it; the world's change moves the token."""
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
        assert (
            second[key].token > first[key].token
        )  # the world's change shows in the token, not in a time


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
    over = opened(catch=10.5)  # half a fish over the quota: overcatch 0.5
    m = over.assessment()
    assert (m.values, m.within) == ((0.5,), (False,))


def test_f6_a_declared_range_decides_the_same_overcatch_otherwise():
    run = Run(fishery(eps=1.0), {**START, "catch": 10.5})
    run.do("open_season")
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
    assert {f.name for f in fields(Updates)} == {
        "moves",
        "forecast",
        "observation",
        "writes",
        "reads",
    }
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


def test_q1_the_quota_guard_reads_the_posterior_catch_so_a_haul_past_the_quota_is_refused():
    run = opened(catch=8.0)
    over = run.do("harvest", params={"haul": 4.0})  # 8 + 4 = 12 against a quota of 10
    assert refusal(over) == ((("not admissible",), ("under_quota",)),)
    assert run.world.values()[(CASE, "catch")] == 8.0  # refused: nothing was written
    within = run.do("harvest", params={"haul": 2.0})  # to 10, the quota
    assert within["actuate.move_result"].kind == "actuated"
    assert refusal(run.do("harvest", params={"haul": 1.0})) == (
        (("not admissible",), ("under_quota",)),
    )
