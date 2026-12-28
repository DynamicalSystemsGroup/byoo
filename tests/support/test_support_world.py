"""The emulated world as a thing in itself: its records, its disturbance, a sensor's view, the actuator's actuate.

What each test asserts is of ``support.world`` alone (the emulated world's records and tokens, the disturbance it supplies,
a sensor reading through a view, ``actuate`` against the emulated world, an emulated world that departs from the declared writes, and the
world's drift and departure by default). No test here binds, takes an observation or lists: those are the seam's, in
``tests/logical/test_logical_binding.py``.
"""

from __future__ import annotations

from functional import base as ex
from functional.base import HeldState, MoveResult, Pos, Read, Shock
from logical.examples import sensing as ls
from logical.examples import tuning as tu

from support.faults import Bias
from support.harness import actuate, permit
from support.world import NOT_WRITTEN, Actuator, EmulatedWorld, Sensor, emulated_world

KEY = (tu.CASE, "setting")


# The emulated world.


def test_the_emulated_world_holds_the_true_state_with_a_token_per_record_that_moves_on_every_change():
    emulated = EmulatedWorld({("c1", "level"): 10.0})
    assert emulated.record(("c1", "level")) == (10.0, 1)
    assert emulated.record(("c1", "absent")) is None
    emulated.put(("c1", "level"), 11.0)
    emulated.put(("c2", "level"), 1.0)
    assert emulated.record(("c1", "level")) == (11.0, 2) and emulated.record(("c2", "level")) == (
        1.0,
        1,
    )
    assert emulated.snapshot() == {("c1", "level"): (11.0, 2), ("c2", "level"): (1.0, 1)}
    assert emulated.values() == {("c1", "level"): 11.0, ("c2", "level"): 1.0}
    emulated.put(("c1", "level"), 11.0)  # a rewrite of the same value is a change of the record
    assert emulated.record(("c1", "level"))[1] == 3


def test_the_disturbance_is_shock_and_by_default_the_emulated_world_does_not_drift():
    emulated = EmulatedWorld({("c1", "level"): 10.0})
    quiet = emulated.disturbance()
    assert quiet == Shock({}, "answer")
    loud = emulated.disturbance(outside={("c1", "level"): 12.0}, disposition="no answer")
    assert loud == Shock({("c1", "level"): 12.0}, "no answer")
    assert emulated.values()[("c1", "level")] == 10.0  # supplying a disturbance does not apply it


def test_the_emulated_world_advances_by_the_dynamics_its_test_supplies_and_outside_change_wins_over_drift():
    seen = []

    def drift(values, t):
        seen.append(t)
        return {("c1", "level"): values[("c1", "level")] - 1.0}

    emulated = EmulatedWorld({("c1", "level"): 10.0}, dynamics=drift)
    first = emulated.disturbance()
    assert first.change == {("c1", "level"): 9.0}
    emulated.apply(first)
    second = emulated.disturbance()
    assert second.change == {("c1", "level"): 8.0} and seen == [1, 2]
    over = emulated.disturbance(outside={("c1", "level"): 50.0})
    assert over.change == {("c1", "level"): 50.0}


def test_writes_actuate_as_declared_by_default_and_a_deviation_departs_from_them():
    emulated = EmulatedWorld({("c1", "x"): 1})
    emulated.write("c1", {"x": 2, "y": 3})
    assert emulated.values() == {("c1", "x"): 2, ("c1", "y"): 3}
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
    emulated = EmulatedWorld({("c1", "level"): 10.0})
    sensor = Sensor("gauge", emulated)
    assert sensor.read(("c1", "level"), 4) == Read(10.0, 1, "gauge", 4)
    assert sensor.read(("c1", "absent"), 4) is None
    scaled = Sensor("gauge", emulated, view=lambda p, k: (p.record(k)[0] * 2, p.record(k)[1]))
    assert scaled.read(("c1", "level"), 0).value == 20.0
    assert (
        Sensor("g", emulated, {"a": "level"}).read(("c1", "other"), 0) is None
    )  # not its variable


def test_a_sensor_can_be_faulted_alone_and_the_emulated_world_drifts_by_default():
    """LR-41: one sensor faulted, the others keep the truth; the emulated world moves and departs by itself."""
    world = emulated_world({("c1", "level"): 10.0, ("c1", "mark"): "five"}, seed=3)
    a = Sensor("sensor a", world, {"reading_a": "level"})
    b = Sensor("sensor b", world, {"reading_b": "level"}).faulted(Bias(2.0))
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


def test_actuate_stale_tests_tokens_positions_and_the_measurement_index_then_writes():
    emulated = EmulatedWorld({("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0})
    act = Actuator(ls.watch(), emulated, supply=lambda p, case, action, params: {"accepted": 12.0})
    ok = actuate(act, permit(tokens={("c1", "reading_a"): 1}))
    assert ok["move_result"] == MoveResult("actuated", ("accepted",))
    assert emulated.values()[("c1", "accepted")] == 12.0
    stale = actuate(act, permit(tokens={("c1", "reading_a"): 9}))
    assert stale["move_result"] == MoveResult("stale")
    moved = actuate(act, permit(positions={"c1": Pos("corroborating")}))
    assert moved["move_result"] == MoveResult("stale")
    indexed = actuate(
        act, permit(index={"y": 3}), held=HeldState({"c1": Pos("monitoring")}, None, 5)
    )
    assert indexed["move_result"] == MoveResult("stale")
    assert actuate(act, permit("flag"))["move_result"] == MoveResult(
        "no write"
    )  # flag writes nothing


def test_actuate_applies_outside_change_first_so_a_write_never_overwrites_it_and_reports_the_world():
    emulated = EmulatedWorld({("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0})
    act = Actuator(ls.watch(), emulated, supply=lambda *a: {"accepted": 12.0})
    out = actuate(
        act, permit(tokens={("c1", "reading_a"): 1}), shock=Shock({("c1", "reading_a"): 40.0})
    )
    assert out["move_result"] == MoveResult(
        "stale"
    )  # the change moved the token the permit relied on
    assert out["world"] == emulated.snapshot() and emulated.values()[("c1", "reading_a")] == 40.0
    nope = actuate(act, permit(), shock=Shock({("c1", "accepted"): 1.0}, "no answer"))
    assert nope["move_result"] == MoveResult("cannot be determined")
    assert (
        emulated.values()[("c1", "accepted")] == 1.0
    )  # outside change arrives even when the systems are silent
    assert actuate(act, ex.Refusal(None, ()))["move_result"] is None


def test_the_actuator_reports_actuated_while_a_departing_emulated_world_holds_another_value():
    emulated = EmulatedWorld(
        {("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0},
        deviation=lambda key, declared, current: (
            current
        ),  # the emulated world never takes the write
    )
    act = Actuator(ls.watch(), emulated, supply=lambda *a: {"accepted": 12.0})
    out = actuate(act, permit(tokens={("c1", "reading_a"): 1}))
    assert out["move_result"] == MoveResult("actuated", ("accepted",))
    assert (
        emulated.values()[("c1", "accepted")] == 10.0
    )  # the world departed from the declared write


# The defaults of the emulated world.


def test_the_emulated_world_drifts_and_departs_by_default_and_an_emulated_world_alone_is_exact():
    emulated = emulated_world({KEY: 5.0})  # defaults: both on
    assert emulated.dynamics is not None and emulated.deviation is not None
    quiet = EmulatedWorld({KEY: 5.0})
    assert quiet.dynamics is None and quiet.deviation is None
    assert quiet.disturbance().change == {}
    quiet.write(tu.CASE, {"setting": 6.0})
    assert quiet.values()[KEY] == 6.0  # exact, as before
    assert emulated_world({KEY: 5.0}, drift=False).dynamics is None
    assert emulated_world({KEY: 5.0}, depart=False).deviation is None
    moved = emulated.disturbance().change[KEY]
    assert moved != 5.0  # the default drift is visible
    emulated.write(tu.CASE, {"setting": 6.0})
    assert emulated.values()[KEY] != 6.0 and abs(emulated.values()[KEY] - 6.0) <= 0.05 * 6.0
