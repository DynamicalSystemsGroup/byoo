"""EX-4 (test design 5.2): two sensors and an anomaly.

``logical.examples.sensing`` handles a surprising reading by its declarations alone. Bound to two sensors over one
variable of the emulated world, one sensor faulted alone (a bias, a stuck reading) changes which of ``confirm`` and ``reject`` the
game affords. A reading that changes is reported once, the domain event ``reading reported`` (C-K6), and the
process event ``flagged`` is logged with the position it left (C-K5).
"""

from __future__ import annotations

import phys_kit as kit
from functional.base import Pos
from functional.examples import sensing as fx
from logical.examples import sensing as ls
from support.faults import Bias, Stuck
from support.world import Actuator, EmulatedWorld, Sensor

CASE = "c1"
JUMP = {(CASE, "level"): 30.0}
ALIAS = {"reading_a": "level", "reading_b": "level"}


def post(fault=None):
    """The game over two sensors of one level, the second faulted if ``fault`` is given."""
    world = EmulatedWorld({(CASE, "level"): 10.0, (CASE, "accepted"): 10.0})
    a = Sensor(
        "sensor a",
        world,
        {"reading_a": "level"},
        reports="reading reported",
        procedure="emulated read",
    )
    b = Sensor(
        "sensor b",
        world,
        {"reading_b": "level"},
        reports="reading reported",
        procedure="emulated read",
    )
    record = Sensor("watch record", world, {"accepted": "accepted"}, procedure="emulated read")
    decl = ls.watch()
    actuator = Actuator(
        decl,
        world,
        alias=ALIAS,
        supply=lambda p, case, action, params: {"accepted": p.values()[(case, "level")]},
    )
    sensors = [a, b.faulted(fault) if fault else b, record]
    return kit.Run(
        decl, world, sensors, fx.TOKENS, {CASE: Pos("monitoring")}, actuator=actuator, log=True
    )


def to_corroborating(run):
    run.resolve(
        "wes", "accept", CASE, outside=JUMP
    )  # the level jumps as the acceptance actuates: stale
    run.resolve("wes", "flag", CASE)
    assert run.position(CASE).stage == "corroborating"
    return {r.action: r.verdict for r in run.rows("wes").rows}


@kit.covers(
    "part_domain", "part_process", "part_role", "c_k1", "c_k2", "kind_write", "emulated_bound"
)
def test_one_sensor_faulted_alone_changes_which_of_confirm_and_reject_the_game_affords():
    seen = {}
    for name, fault in {
        "both true": None,
        "one biased": Bias(3.0),
        "one stuck": Stuck(at=10.0),
    }.items():
        run = post(fault)
        verdicts = to_corroborating(run)
        seen[name] = {a: type(v).__name__ for a, v in verdicts.items()}
        reads = run.resolutions[-1][1]["observation.observation"]
        assert (
            reads[(CASE, "reading_a")].value == 30.0
        )  # the sensor that is not faulted keeps the truth
    assert seen["both true"] == {"confirm": "Permissible", "reject": "Refusal"}
    assert (
        seen["one biased"] == seen["one stuck"] == {"confirm": "Refusal", "reject": "Permissible"}
    )


@kit.covers(
    "part_domain",
    "part_process",
    "part_ledger",
    "part_role",
    "c_k1",
    "c_k2",
    "c_k5",
    "c_k6",
    "kind_write",
    "emulated_bound",
)
def test_a_changed_reading_is_reported_once_and_logged_and_the_flagged_event_logs_its_position():
    run = post()
    reported = lambda v: kit.event_kinds(v).count("reading reported")
    jumped = run.resolve("wes", "accept", CASE, outside=JUMP)
    assert (
        reported(jumped) == 0
    )  # the change arrives as the resolution actuates: the sensors look at it next
    after = run.resolve("wes", "flag", CASE)
    assert reported(after) == 2  # sensor a and sensor b each see the new level, once
    assert after["raise events.events"][-1].kind == "reading reported"
    quiet = run.resolve("wes", "confirm", CASE)
    assert reported(quiet) == 0  # no change since: nothing more is reported
    log = run.store.logs["watch log"]
    reads = [z for z in log if z.env.kind == "reading reported"]
    # C-K6: the logged tuple is derived from the observation: value, source and time of each reading
    assert [z.payload for z in reads] == [
        {"reading_a": (30.0, "sensor a", 1)},
        {"reading_b": (30.0, "sensor b", 1)},
    ]
    # C-K5: the process event is logged with the position it left
    (flagged,) = [z for z in log if z.env.kind == "flagged"]
    assert flagged.payload == {"from": Pos("monitoring")} and flagged.env.case == CASE
