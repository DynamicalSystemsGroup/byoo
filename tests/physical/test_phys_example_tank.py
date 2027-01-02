"""EX-6 (test design 5.2): the tank, in which time is salient.

``logical.examples.tank`` declares time as domain variables and holds no clock of its own: the clock is a sensor read
through observation, in ISO 8601, over a source the world injects. The deadline guard allows ``open_valve`` before the
deadline and refuses it after; the time-to-threshold metric responds to the written ``outflow``.
"""

from __future__ import annotations

from datetime import datetime, timedelta

import phys_kit as kit
from functional.base import Who
from logical import binding as bd
from logical.examples import tank as tk
from support.world import Actuator, EmulatedWorld, Sensor

CASE = "t1"
START = datetime.fromisoformat("2026-12-26T09:00:00-05:00")
DEADLINE = 120  # seconds after the start
TOKENS = {"tok-valve_keeper": Who("valve_keeper", ("valve_keepers",))}


class Yard:
    """The tank bound to a world with a clock the test moves."""

    def __init__(self):
        self.now = START
        state = {(CASE, "level"): 10.0, (CASE, "inflow"): 0.5, (CASE, "outflow"): 0.1}
        self.world = EmulatedWorld(state)
        self.clock = bd.clock_sensor(lambda: self.now, "now")
        gauge = Sensor(
            "gauge", self.world, {v: v for v in tk.WORLD_VARIABLES}, procedure="emulated read"
        )
        decl = tk.tank()
        supply = lambda world, case, action, params: {"entered_at": self.clock.instant()}
        self.run = kit.Run(
            decl, self.world, [gauge, self.clock], TOKENS, {CASE: None},
            actuator=Actuator(decl, self.world, supply=supply), measures=tk.MEASURES, log=True,
        )  # fmt: skip

    def started(self):
        deadline = (START + timedelta(seconds=DEADLINE)).isoformat()
        self.run.resolve("valve_keeper", "start", CASE, {"deadline": deadline, "interval": 60})
        return self

    def at(self, seconds):
        self.now = START + timedelta(seconds=seconds)
        return self


@kit.covers("part_domain", "part_process", "c_k2", "kind_write", "emulated_bound", "time_salient")
def test_the_clock_is_a_sensor_read_through_observation_in_iso_8601_and_the_game_declares_none():
    yard = Yard().started()
    yard.at(100)
    probe = yard.run.resolve("valve_keeper", "open_valve", CASE, {"outflow": 0.5})
    now = probe["observation.observation"][(CASE, "now")]
    assert now.source == "clock" and datetime.fromisoformat(now.value) == START + timedelta(
        seconds=100
    )
    assert datetime.fromisoformat(now.value).utcoffset() == timedelta(
        hours=-5
    )  # an instant with its offset
    assert (CASE, "now") not in yard.world.values()  # the emulated world holds no such record
    decl = yard.run.decl
    assert {a.name for a in decl.actions} == {
        "start",
        "check_up",
        "open_valve",
    }  # no action reads or sets a clock
    assert not any(
        "now" in written for written in decl.scope.values()
    )  # no stage lets `now` be written
    assert {c.name: c.reads for c in decl.conditions}["past_deadline"] == frozenset(
        {"now", "deadline"}
    )


@kit.covers(
    "part_domain",
    "part_process",
    "part_role",
    "c_k1",
    "c_k2",
    "kind_write",
    "emulated_bound",
    "time_salient",
)
def test_the_deadline_guard_allows_open_valve_before_the_deadline_and_refuses_it_after():
    before = Yard().started().at(DEADLINE - 1)
    permissible = before.run.resolve("valve_keeper", "open_valve", CASE, {"outflow": 0.5})
    assert kit.permissible(permissible) and kit.actuated(permissible) == "applied"
    assert permissible["actuate.move_result"].written
    after = Yard().started().at(DEADLINE + 1)
    refused = after.run.resolve("valve_keeper", "open_valve", CASE, {"outflow": 0.5})
    assert kit.refusals(refused) == (("state check", ("not admissible",), ("past_deadline",)),)
    assert after.world.values()[(CASE, "outflow")] == 0.1  # nothing was written
    assert after.run.position(CASE).stage == "filling"


@kit.covers(
    "part_metric", "part_ledger", "c_k3", "c_k5", "kind_write", "emulated_bound", "time_salient"
)
def test_the_time_to_threshold_metric_responds_to_the_written_outflow_and_the_decision_is_logged():
    yard = Yard().started().at(30)
    take_reading = lambda: yard.run.resolve("valve_keeper", "a_y")["decide.decision"].metrics.values
    assert tk.tank().metric.metrics[0].eps == tk.T_REQUIRED / 10  # the margin the process tolerates
    # 90 left at a net 0.4 a second: 225 s to overflow of 300 required
    assert take_reading() == (75.0,)
    assert yard.run.resolve("valve_keeper", "a_y")["decide.decision"].metrics.within == (False,)
    yard.run.resolve(
        "valve_keeper", "open_valve", CASE, {"outflow": 0.5}
    )  # the net rate falls to nothing
    assert take_reading() == (0.0,)
    assert yard.run.resolve("valve_keeper", "a_y")["decide.decision"].metrics.within == (True,)
    log = yard.run.store.logs["tank log"]
    kinds = [z.env.kind for z in log]
    assert "decision" in kinds  # C-K5: the process events the game declares are logged ...
    (entered,) = [
        z for z in log if z.env.kind == "stage entered" and z.payload["stage"] == "draining"
    ]
    assert entered.env.case == CASE and "from" in entered.payload  # ... with the position they left


@kit.covers("part_metric", "c_k3", "kind_write", "emulated_bound", "time_salient")
def test_a_shortfall_between_zero_and_the_tolerated_margin_is_within_the_range():
    yard = Yard().started().at(30)
    yard.run.resolve(
        "valve_keeper", "open_valve", CASE, {"outflow": 0.18}
    )  # net 0.32: 281.25 s to overflow
    m = yard.run.resolve("valve_keeper", "a_y")["decide.decision"].metrics
    assert m.values == (18.75,)  # strictly between 0 and the tolerated margin of 30
    assert m.within == (True,)
