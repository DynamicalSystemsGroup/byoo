"""The emulated world as a thing in itself: its records, its disturbance, a sensor's view, the actuator's actuate.

What each test asserts is of ``support.world`` alone (the emulated world's records and tokens, the disturbance it supplies,
a sensor reading through a view, ``actuate`` against the emulated world, an emulated world that departs from the declared writes, and the
world's drift and departure by default). No test here binds, takes an observation or lists: those are the seam's, in
``tests/logical/test_logical_binding.py``.
"""

from __future__ import annotations

import pytest
from functional import base as ex
from functional.base import HeldState, MoveResult, Pos, Read, Shock
from logical.examples import sensing as ls
from logical.examples import tuning as tu

from support.faults import Bias
from support.harness import actuate, permissible
from support.world import (
    NOT_WRITTEN,
    Actuator,
    EmulatedWorld,
    Sensor,
    emulated_world,
    resolution_instant,
)

KEY = (tu.CASE, "setting")


# The emulated world.


def test_the_emulated_world_holds_the_true_state_with_a_token_per_record_that_moves_on_every_change():
    world = EmulatedWorld({("c1", "level"): 10.0})
    assert world.record(("c1", "level")) == (10.0, 1)
    assert world.record(("c1", "absent")) is None
    world.put(("c1", "level"), 11.0)
    world.put(("c2", "level"), 1.0)
    assert world.record(("c1", "level")) == (11.0, 2) and world.record(("c2", "level")) == (
        1.0,
        1,
    )
    assert world.snapshot() == {("c1", "level"): (11.0, 2), ("c2", "level"): (1.0, 1)}
    assert world.values() == {("c1", "level"): 11.0, ("c2", "level"): 1.0}
    world.put(("c1", "level"), 11.0)  # a rewrite of the same value is a change of the record
    assert world.record(("c1", "level"))[1] == 3


def test_the_disturbance_is_shock_and_by_default_the_emulated_world_does_not_drift():
    world = EmulatedWorld({("c1", "level"): 10.0})
    quiet = world.disturbance()
    assert quiet == Shock({}, "receipt")
    loud = world.disturbance(outside={("c1", "level"): 12.0}, disposition="no receipt")
    assert loud == Shock({("c1", "level"): 12.0}, "no receipt")
    assert world.values()[("c1", "level")] == 10.0  # supplying a disturbance does not apply it


def test_the_emulated_world_advances_by_the_dynamics_its_test_supplies_and_outside_change_wins_over_drift():
    seen = []

    def drift(values, t):
        seen.append(t)
        return {("c1", "level"): values[("c1", "level")] - 1.0}

    world = EmulatedWorld({("c1", "level"): 10.0}, dynamics=drift)
    first = world.disturbance()
    assert first.change == {("c1", "level"): 9.0}
    world.apply(first)
    second = world.disturbance()
    assert second.change == {("c1", "level"): 8.0} and seen == [1, 2]
    over = world.disturbance(outside={("c1", "level"): 50.0})
    assert over.change == {("c1", "level"): 50.0}


def test_writes_actuate_as_declared_by_default_and_a_deviation_departs_from_them():
    world = EmulatedWorld({("c1", "x"): 1})
    world.write("c1", {"x": 2, "y": 3})
    assert world.values() == {("c1", "x"): 2, ("c1", "y"): 3}
    off = EmulatedWorld(
        {("c1", "x"): 1},
        deviation=lambda key, declared, current: declared + 100 if key[1] == "x" else declared,
    )
    off.write("c1", {"x": 2, "y": 3})
    assert off.values() == {("c1", "x"): 102, ("c1", "y"): 3}
    lost = EmulatedWorld({("c1", "x"): 1}, deviation=lambda key, declared, current: NOT_WRITTEN)
    before = lost.record(("c1", "x"))
    lost.write("c1", {"x": 2})
    assert (
        lost.record(("c1", "x")) == before
    )  # a write that never reached the emulated world moves no token


# Sensors apart from the emulated world.


def test_a_sensor_reads_the_emulated_world_through_a_view_and_returns_read_records():
    world = EmulatedWorld({("c1", "level"): 10.0})
    sensor = Sensor("gauge", world, procedure="emulated read")
    assert sensor.read(("c1", "level"), 4) == Read(
        10.0, 1, "gauge", 4, "emulated read", resolution_instant(4)
    )
    assert sensor.read(("c1", "absent"), 4) is None
    scaled = Sensor(
        "gauge",
        world,
        view=lambda p, k: (p.record(k)[0] * 2, p.record(k)[1]),
        procedure="emulated read",
    )
    assert scaled.read(("c1", "level"), 0).value == 20.0
    assert (
        Sensor("g", world, {"a": "level"}, procedure="emulated read").read(("c1", "other"), 0)
        is None
    )  # not its variable


def test_a_sensor_can_be_faulted_alone_and_the_emulated_world_drifts_by_default():
    """LR-41: one sensor faulted, the others keep the truth; the emulated world moves and departs by itself."""
    world = emulated_world({("c1", "level"): 10.0, ("c1", "mark"): "five"}, seed=3)
    a = Sensor("sensor a", world, {"reading_a": "level"}, procedure="emulated read")
    b = Sensor("sensor b", world, {"reading_b": "level"}, procedure="emulated read").faulted(
        Bias(2.0)
    )
    values = [world.values()[("c1", "level")]]
    for _ in range(4):
        world.apply(world.disturbance())  # no outside change: only the world's own drift
        values.append(world.values()[("c1", "level")])
    assert len(set(values)) == len(values)  # it moved at each advance, with nothing written
    assert world.values()[("c1", "mark")] == "five"  # a record that is not a number does not move
    truth = values[-1]
    assert a.read(("c1", "reading_a"), 0).value == truth  # the others keep the truth
    assert b.read(("c1", "reading_b"), 0).value == truth + 2.0  # the faulted one alone is off
    world.write("c1", {"level": 50.0})  # the declared write: actuated as another number
    assert world.values()[("c1", "level")] != 50.0
    assert abs(world.values()[("c1", "level")] - 50.0) <= 50.0 * 0.05
    still = EmulatedWorld({("c1", "level"): 10.0})  # EmulatedWorld itself stays exact
    still.apply(still.disturbance())
    still.write("c1", {"level": 50.0})
    assert still.values()[("c1", "level")] == 50.0


# The actuator, actuate bound to the emulated world.


def test_actuate_stale_tests_tokens_positions_and_the_assessment_index_then_writes():
    world = EmulatedWorld({("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0})
    act = Actuator(ls.watch(), world, supply=lambda p, case, action, params: {"accepted": 12.0})
    ok = actuate(act, permissible(tokens={("c1", "reading_a"): 1}))
    assert ok["move_result"] == MoveResult("applied", ("accepted",))
    assert world.values()[("c1", "accepted")] == 12.0
    stale = actuate(act, permissible(tokens={("c1", "reading_a"): 9}))
    assert stale["move_result"] == MoveResult("stale")
    moved = actuate(act, permissible(positions={"c1": Pos("corroborating")}))
    assert moved["move_result"] == MoveResult("stale")
    indexed = actuate(
        act, permissible(index={"y": 3}), held=HeldState({"c1": Pos("monitoring")}, None, 5)
    )
    assert indexed["move_result"] == MoveResult("stale")
    assert actuate(act, permissible("flag"))["move_result"] == MoveResult(
        "applied"
    )  # flag writes nothing


def test_actuate_applies_outside_change_first_so_a_write_never_overwrites_it_and_reports_the_world():
    world = EmulatedWorld({("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0})
    act = Actuator(ls.watch(), world, supply=lambda *a: {"accepted": 12.0})
    out = actuate(
        act, permissible(tokens={("c1", "reading_a"): 1}), shock=Shock({("c1", "reading_a"): 40.0})
    )
    assert out["move_result"] == MoveResult(
        "stale"
    )  # the change moved the token the permissible decision relied on
    assert out["world"] == world.snapshot() and world.values()[("c1", "reading_a")] == 40.0
    nope = actuate(act, permissible(), shock=Shock({("c1", "accepted"): 1.0}, "no receipt"))
    assert nope["move_result"] == MoveResult("queued")
    assert (
        world.values()[("c1", "accepted")] == 1.0
    )  # outside change arrives even when the systems of record are silent
    assert actuate(act, ex.Refusal(None, ()))["move_result"] is None


def test_the_actuator_reports_actuated_while_a_departing_emulated_world_holds_another_value():
    world = EmulatedWorld(
        {("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0},
        deviation=lambda key, declared, current: (
            current
        ),  # the emulated world never takes the write
    )
    act = Actuator(ls.watch(), world, supply=lambda *a: {"accepted": 12.0})
    out = actuate(act, permissible(tokens={("c1", "reading_a"): 1}))
    assert out["move_result"] == MoveResult("applied", ("accepted",))
    assert world.values()[("c1", "accepted")] == 10.0  # the world departed from the declared write


def test_a_supply_that_raises_or_gives_no_mapping_answers_cannot_be_determined_and_writes_nothing():
    def raises(*a):
        raise RuntimeError("the system of record failed")

    for supply in (raises, lambda *a: None, lambda *a: ["accepted"]):  # C-B1.14: no receipt made up
        world = EmulatedWorld({("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0})
        out = actuate(Actuator(ls.watch(), world, supply=supply), permissible())
        assert out == {"move_result": MoveResult("queued"), "world": world.snapshot()}
        assert world.record(("c1", "accepted")) == (10.0, 1)  # the case is unwritten

    def interrupted(*a):
        raise KeyboardInterrupt

    world = EmulatedWorld({("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0})
    with pytest.raises(KeyboardInterrupt):  # a BaseException is not the system of record's answer
        actuate(Actuator(ls.watch(), world, supply=interrupted), permissible())


def test_a_supply_whose_mapping_lacks_a_declared_value_raises_and_writes_nothing():
    world = EmulatedWorld({("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0})
    with pytest.raises(LookupError, match="nothing supplies"):  # wiring, not an answer
        actuate(Actuator(ls.watch(), world, supply=lambda *a: {"other": 1.0}), permissible())
    assert world.record(("c1", "accepted")) == (10.0, 1)


def test_a_supply_that_writes_then_raises_returns_the_live_world():
    def writes_then_raises(world, *a):
        world.put(("c1", "reading_a"), 13.0)
        raise RuntimeError("the system of record failed midway")

    world = EmulatedWorld({("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0})
    out = actuate(Actuator(ls.watch(), world, supply=writes_then_raises), permissible())
    assert out == {"move_result": MoveResult("queued"), "world": world.snapshot()}  # not stale


# The defaults of the emulated world.


def test_the_emulated_world_drifts_and_departs_by_default_and_an_emulated_world_alone_is_exact():
    world = emulated_world({KEY: 5.0})  # defaults: both on
    assert world.dynamics is not None and world.deviation is not None
    quiet = EmulatedWorld({KEY: 5.0})
    assert quiet.dynamics is None and quiet.deviation is None
    assert quiet.disturbance().change == {}
    quiet.write(tu.CASE, {"setting": 6.0})
    assert quiet.values()[KEY] == 6.0  # exact, as before
    assert emulated_world({KEY: 5.0}, drift=False).dynamics is None
    assert emulated_world({KEY: 5.0}, depart=False).deviation is None
    moved = world.disturbance().change[KEY]
    assert moved != 5.0  # the default drift is visible
    world.write(tu.CASE, {"setting": 6.0})
    assert world.values()[KEY] != 6.0 and abs(world.values()[KEY] - 6.0) <= 0.05 * 6.0
