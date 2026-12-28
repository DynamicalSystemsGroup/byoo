"""The binding seam and the emulated world (WP14d-U9, G4, D-4; R-10, R-17's clock sensor).

LR-40: one class, bound by one ``bind`` to whatever fills its sensors and actuators, unchanged: ``bind`` checks no
filling's type or origin, and an example's sensors and actuators rebind to a second source. LR-41: the emulated world supplies the disturbance apart from the sensors, so one sensor can be faulted
alone, and it drifts or departs from the declared writes by option. LR-43: a clock read is a sensor in ISO 8601,
and the custodian's clock sensor stamps each log envelope's time.
"""

from __future__ import annotations

import inspect
import re
from dataclasses import fields, is_dataclass, replace
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest
from functional import base as ex
from functional.base import Act, HeldState, Outcome, Permit, Pos, Read, Shock
from functional.evaluate import Evaluator
from functional.examples import letters as fx
from functional.examples import sensing as sx
from functional.model import UnfedInputError
from logical import binding as bd
from logical import components, listing
from logical.components import BASE
from logical.declarations import A_Y
from logical.examples import letters as ll
from logical.examples import sensing as ls
from support.faults import Bias, Dropout, Noise, Stuck
from support.world import NOT_WRITTEN, Actuator, Plant, Sensor, emulated_world

# The emulated world.


def test_the_plant_holds_the_true_state_with_a_token_per_record_that_moves_on_every_change():
    plant = Plant({("c1", "level"): 10.0})
    assert plant.record(("c1", "level")) == (10.0, 1)
    assert plant.record(("c1", "absent")) is None
    plant.put(("c1", "level"), 11.0)
    plant.put(("c2", "level"), 1.0)
    assert plant.record(("c1", "level")) == (11.0, 2) and plant.record(("c2", "level")) == (1.0, 1)
    assert plant.snapshot() == {("c1", "level"): (11.0, 2), ("c2", "level"): (1.0, 1)}
    assert plant.values() == {("c1", "level"): 11.0, ("c2", "level"): 1.0}
    plant.put(("c1", "level"), 11.0)  # a rewrite of the same value is a change of the record
    assert plant.record(("c1", "level"))[1] == 3


def test_the_disturbance_is_shock_and_by_default_the_plant_does_not_drift():
    plant = Plant({("c1", "level"): 10.0})
    quiet = plant.disturbance()
    assert quiet == Shock({}, "answer")
    loud = plant.disturbance(outside={("c1", "level"): 12.0}, disposition="no answer")
    assert loud == Shock({("c1", "level"): 12.0}, "no answer")
    assert plant.values()[("c1", "level")] == 10.0  # supplying a disturbance does not apply it


def test_the_plant_steps_by_the_dynamics_its_test_supplies_and_outside_change_wins_over_drift():
    seen = []

    def drift(values, t):
        seen.append(t)
        return {("c1", "level"): values[("c1", "level")] - 1.0}

    plant = Plant({("c1", "level"): 10.0}, dynamics=drift)
    first = plant.disturbance()
    assert first.change == {("c1", "level"): 9.0}
    plant.apply(first)
    second = plant.disturbance()
    assert second.change == {("c1", "level"): 8.0} and seen == [1, 2]
    over = plant.disturbance(outside={("c1", "level"): 50.0})
    assert over.change == {("c1", "level"): 50.0}


def test_writes_land_as_declared_by_default_and_a_deviation_departs_from_them():
    plant = Plant({("c1", "x"): 1})
    plant.write("c1", {"x": 2, "y": 3})
    assert plant.values() == {("c1", "x"): 2, ("c1", "y"): 3}
    off = Plant(
        {("c1", "x"): 1},
        deviation=lambda key, declared, current: declared + 100 if key[1] == "x" else declared,
    )
    off.write("c1", {"x": 2, "y": 3})
    assert off.values() == {("c1", "x"): 102, ("c1", "y"): 3}
    lost = Plant({("c1", "x"): 1}, deviation=lambda key, declared, current: NOT_WRITTEN)
    before = lost.record(("c1", "x"))
    lost.write("c1", {"x": 2})
    assert lost.record(("c1", "x")) == before  # a write that never reached the plant moves no token


# Sensors apart from the plant.


def test_a_sensor_reads_the_plant_through_a_view_and_returns_read_records():
    plant = Plant({("c1", "level"): 10.0})
    sensor = Sensor("gauge", plant)
    assert sensor.read(("c1", "level"), 4) == Read(10.0, 1, "gauge", 4)
    assert sensor.read(("c1", "absent"), 4) is None
    scaled = Sensor("gauge", plant, view=lambda p, k: (p.record(k)[0] * 2, p.record(k)[1]))
    assert scaled.read(("c1", "level"), 0).value == 20.0
    assert Sensor("g", plant, {"a": "level"}).read(("c1", "other"), 0) is None  # not its variable


def test_a_sensor_can_be_faulted_alone_and_the_emulated_world_drifts_by_default():
    """LR-41: one sensor faulted, the others keep the truth; the emulated world moves and departs by itself."""
    world = emulated_world({("c1", "level"): 10.0, ("c1", "mark"): "five"}, seed=3)
    a = Sensor("sensor a", world, {"reading_a": "level"})
    b = Sensor("sensor b", world, {"reading_b": "level"}).faulted(Bias(2.0))
    values = [world.values()[("c1", "level")]]
    for _ in range(4):
        world.apply(world.disturbance())  # no outside change: only the world's own drift
        values.append(world.values()[("c1", "level")])
    assert len(set(values)) == len(values)  # it moved between steps, with nothing written
    assert world.values()[("c1", "mark")] == "five"  # a record that is not a number does not move
    truth = values[-1]
    assert a.read(("c1", "reading_a"), 0).value == truth  # the others keep the truth
    assert b.read(("c1", "reading_b"), 0).value == truth + 2.0  # the faulted one alone is off
    world.write("c1", {"level": 50.0})  # the declared write: landed as another number
    assert world.values()[("c1", "level")] != 50.0
    assert abs(world.values()[("c1", "level")] - 50.0) <= 50.0 * 0.05
    still = Plant({("c1", "level"): 10.0})  # Plant itself stays exact
    still.apply(still.disturbance())
    still.write("c1", {"level": 50.0})
    assert still.values()[("c1", "level")] == 50.0


def test_a_sensor_faulted_alone_other_sensors_keep_reading_the_truth():
    plant = Plant({("c1", "level"): 10.0}, dynamics=lambda v, t: {("c1", "level"): 10.0 + t})
    a = Sensor("sensor a", plant, {"reading_a": "level"})
    b = Sensor("sensor b", plant, {"reading_b": "level"})
    bad = b.faulted(Bias(3.0))
    assert b.fault is None and bad.fault is not None  # the fault is a copy: b is not changed
    for _ in range(3):
        plant.apply(plant.disturbance())  # the plant drifts on its own
    truth = plant.values()[("c1", "level")]
    assert truth == 13.0
    assert a.read(("c1", "reading_a"), 1).value == truth
    assert bad.read(("c1", "reading_b"), 1).value == truth + 3.0
    assert (
        b.read(("c1", "reading_b"), 1).value == truth
    )  # the unfaulted original still reads the truth
    assert plant.values()[("c1", "level")] == truth  # a sensor's fault never reaches the plant
    # two sensors read one plant variable from different sources, and each keeps its own source
    assert a.read(("c1", "reading_a"), 1).source == "sensor a"
    assert bad.read(("c1", "reading_b"), 1).source == "sensor b"


def test_the_fault_kinds():
    plant = Plant({("c1", "v"): 1.0})
    key = ("c1", "v")
    fixed = Sensor("s", plant).faulted(Stuck())
    assert fixed.read(key, 0).value == 1.0
    plant.put(key, 5.0)
    held = fixed.read(key, 1)
    assert (
        held.value == 1.0 and held.token == 1
    )  # a stuck sensor keeps its old record, token and all
    pinned = Sensor("s", plant).faulted(Stuck(at=7.0))
    assert pinned.read(key, 2).value == 7.0
    assert Sensor("s", plant).faulted(Dropout()).read(key, 0) is None
    assert Sensor("s", plant).faulted(Dropout(rate=0.0)).read(key, 0).value == 5.0
    with pytest.raises(ValueError):
        Dropout(rate=1.5)
    with pytest.raises(TypeError):
        Sensor("s", Plant({key: "text"})).faulted(Bias(1.0)).read(key, 0)


def test_noise_is_seeded_and_reproducible():
    plant = Plant({("c1", "v"): 1.0})
    key = ("c1", "v")

    def draws(seed):
        s = Sensor("s", plant).faulted(Noise(0.5, seed=seed))
        return [s.read(key, n).value for n in range(4)]

    assert draws(3) == draws(3) and draws(3) != draws(4)
    assert all(v != 1.0 for v in draws(3))
    assert Noise(0.0, seed=1).apply(key, Read(2.0, 1, "s", 0)).value == 2.0


def test_a_variable_two_sensors_both_claim_is_refused_at_bind_time():
    plant = Plant({("c1", "v"): 1.0})
    a, b = Sensor("a", plant, {"x": "v"}), Sensor("b", plant, {"x": "v"})
    with pytest.raises(ValueError, match="x"):
        bd.bind(ls.watch(), [a, b], Actuator(ls.watch(), plant), CUSTODIAN())


# The actuator, land bound to the plant.


def CUSTODIAN():
    post = sx.Post()
    return components.Custodian(post.identify, None, post.logging_pipeline)


def land(actuator, decision, held=None, shock=None, world=None):
    return actuator.land(
        {
            "decision": decision,
            "held": held or HeldState({"c1": Pos("monitoring")}),
            "disturbance": shock or Shock(),
            "world": world or {},
        }
    )


def permit(action="accept", case="c1", tokens=None, positions=None, index=None):
    reads = {"positions": positions or {case: Pos("monitoring")}, "tokens": tokens or {}}
    if index is not None:
        reads["index"] = index
    return Permit(Act(action, case, {}), reads)


def test_land_stale_tests_tokens_positions_and_the_measurement_index_then_writes():
    plant = Plant({("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0})
    act = Actuator(ls.watch(), plant, supply=lambda p, case, action, params: {"accepted": 12.0})
    ok = land(act, permit(tokens={("c1", "reading_a"): 1}))
    assert ok["answer"] == Outcome("landed", ("accepted",))
    assert plant.values()[("c1", "accepted")] == 12.0
    stale = land(act, permit(tokens={("c1", "reading_a"): 9}))
    assert stale["answer"] == Outcome("stale")
    moved = land(act, permit(positions={"c1": Pos("corroborating")}))
    assert moved["answer"] == Outcome("stale")
    indexed = land(act, permit(index={"y": 3}), held=HeldState({"c1": Pos("monitoring")}, None, 5))
    assert indexed["answer"] == Outcome("stale")
    assert land(act, permit("flag"))["answer"] == Outcome("no write")  # flag writes nothing


def test_a_clock_variable_takes_no_part_in_the_stale_test_and_an_ordinary_one_still_does():
    """A clock is no record of the world: reading it advances its token, so a guard on it never goes stale."""
    plant = Plant({("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0})
    clock = bd.clock_sensor(lambda: datetime(2026, 12, 26, 9, tzinfo=UTC))
    act = Actuator(ls.watch(), plant, supply=lambda p, case, action, params: {"accepted": 12.0})
    reading = Sensor("plant", plant, {"reading_a": "reading_a"})
    bound = bd.bind(ls.watch(), [reading, clock], act, CUSTODIAN())
    act = bound.binds["land"].__self__  # bind works on its own copy, the one that knows the clocks
    for _ in range(3):
        clock.read(0)  # the count is 3, and the plant holds no record of "clock"
    held = {("c1", "clock"): clock.count, ("c1", "reading_a"): 1}
    assert land(act, permit(tokens=held))["answer"] == Outcome("landed", ("accepted",))
    plant.put(("c1", "reading_a"), 13.0)  # an outside change of an ordinary variable
    assert land(act, permit(tokens=held))["answer"] == Outcome("stale")
    only_clock = {("c1", "clock"): clock.count}
    assert land(act, permit(tokens=only_clock))["answer"] == Outcome("landed", ("accepted",))


def test_land_applies_outside_change_first_so_a_write_never_overwrites_it_and_reports_the_world():
    plant = Plant({("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0})
    act = Actuator(ls.watch(), plant, supply=lambda *a: {"accepted": 12.0})
    out = land(
        act, permit(tokens={("c1", "reading_a"): 1}), shock=Shock({("c1", "reading_a"): 40.0})
    )
    assert out["answer"] == Outcome("stale")  # the change moved the token the permit relied on
    assert out["world"] == plant.snapshot() and plant.values()[("c1", "reading_a")] == 40.0
    nope = land(act, permit(), shock=Shock({("c1", "accepted"): 1.0}, "no answer"))
    assert nope["answer"] == Outcome("cannot be determined")
    assert (
        plant.values()[("c1", "accepted")] == 1.0
    )  # outside change lands even when the systems are silent
    assert land(act, ex.Refusal(None, ()))["answer"] is None


def test_the_actuator_reports_landed_while_a_departing_plant_holds_another_value():
    plant = Plant(
        {("c1", "reading_a"): 12.0, ("c1", "accepted"): 10.0},
        deviation=lambda key, declared, current: current,  # the plant never takes the write
    )
    act = Actuator(ls.watch(), plant, supply=lambda *a: {"accepted": 12.0})
    out = land(act, permit(tokens={("c1", "reading_a"): 1}))
    assert out["answer"] == Outcome("landed", ("accepted",))
    assert plant.values()[("c1", "accepted")] == 10.0  # the world departed from the declared write


# The seam.


def sensing_parts(*, bias=None, stuck_b=None, drop_b=False):
    plant = Plant({("c1", "level"): 10.0, ("c1", "accepted"): 10.0})
    alias = {"reading_a": "level", "reading_b": "level"}
    a = Sensor("sensor a", plant, {"reading_a": "level"}, reports="reading reported")
    b = Sensor("sensor b", plant, {"reading_b": "level"}, reports="reading reported")
    if bias is not None:
        b = b.faulted(Bias(bias))
    if stuck_b is not None:
        b = b.faulted(Stuck(at=stuck_b))
    if drop_b:
        b = b.faulted(Dropout())
    record = Sensor("watch record", plant, {"accepted": "accepted"})
    decl = ls.watch()
    act = Actuator(
        decl,
        plant,
        alias=alias,
        supply=lambda p, case, action, params: {"accepted": p.values()[(case, "level")]},
    )
    post = sx.Post()
    custodian = components.Custodian(post.identify, None, post.logging_pipeline)
    return plant, post, bd.bind(decl, [a, b, record], act, custodian)


def ask(action, shock=None, who="wes", case="c1", params=None):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": shock or Shock()},
    }


def run(binding, plant, script):
    ev = Evaluator(binding, **BASE)
    x = {"world": plant.snapshot(), "held": HeldState({"c1": Pos("monitoring")})}
    out = []
    for action, outside in script:
        x, v = ev.step(x, ask(action, plant.disturbance(outside=outside)))
        out.append(v)
    return x, out


JUMP = {("c1", "level"): 30.0}
ANOMALY = [("accept", JUMP), ("flag", None), ("confirm", None)]


def kinds(v):
    d = v["decide.decision"]
    return d.refusals[0][1] if isinstance(d, ex.Refusal) else ("permit",)


def test_an_unfaulted_pair_of_sensors_corroborates_and_confirm_lands():
    plant, _, b = sensing_parts()
    x, vs = run(b, plant, ANOMALY)
    assert vs[0]["land.answer"].kind == "stale"  # the jump arrives while accept is landing
    assert vs[1]["land.answer"].kind == "no write" and x["held"].sigma["c1"].stage == "monitoring"
    assert vs[2]["land.answer"] == Outcome("landed", ("accepted",))
    assert plant.values()[("c1", "accepted")] == 30.0


def test_a_biased_sensor_alone_fails_corroboration_and_the_declarations_refuse_confirm():
    plant, _, b = sensing_parts(bias=3.0)
    x, vs = run(b, plant, [*ANOMALY[:2], ("confirm", None), ("reject", None)])
    assert vs[1]["land.answer"].kind == "no write"
    assert vs[2]["decide.decision"].refusals[0][1] == ("not permitted",)
    assert vs[2]["decide.decision"].refusals[0][2] == ("corroborated",)
    assert vs[2]["land.answer"] is None and plant.values()[("c1", "accepted")] == 10.0
    assert vs[3]["land.answer"].kind == "no write" and x["held"].sigma["c1"].stage == "monitoring"
    assert isinstance(vs[3]["decide.decision"], Permit)
    seen = vs[2]["observe.observation"]
    assert seen[("c1", "reading_a")].value == 30.0  # sensor a kept reading the truth
    assert (
        seen[("c1", "reading_b")].value == 33.0 and seen[("c1", "reading_b")].source == "sensor b"
    )


def test_a_stuck_sensor_alone_contradicts_the_other_and_reject_is_what_the_class_affords():
    plant, _, b = sensing_parts(stuck_b=10.0)
    x, vs = run(b, plant, [*ANOMALY[:2], ("confirm", None), ("reject", None)])
    assert vs[2]["decide.decision"].refusals[0][2] == ("corroborated",)
    # reject is permitted on the contradiction, but the stuck sensor's record keeps its old token, so the
    # systems' stale test refuses the landing: the case waits at corroborating
    assert isinstance(vs[3]["decide.decision"], Permit) and vs[3]["land.answer"].kind == "stale"
    assert x["held"].sigma["c1"].stage == "corroborating"


def test_a_dropout_of_one_sensor_leaves_corroboration_undetermined_and_the_class_says_so():
    plant, _, b = sensing_parts(drop_b=True)
    _, vs = run(b, plant, [*ANOMALY[:2], ("confirm", None)])
    refusal = vs[2]["decide.decision"].refusals[0]
    assert refusal[1] == ("cannot be determined",) and refusal[2] == ("corroborated",)
    assert ("c1", "reading_b") not in vs[2]["observe.observation"]


def test_reporting_sensors_raise_the_classs_reading_reported_once_per_change():
    plant, post, b = sensing_parts()
    _, vs = run(b, plant, [("accept", None), ("accept", JUMP), ("accept", None)])
    kinds_ = [[e.kind for e in v["raise events.events"]] for v in vs]
    assert "reading reported" not in kinds_[0]
    assert kinds_[2].count("reading reported") == 2  # sensor a and sensor b each see the new level
    logged = [z for z in post.stores["watch log"] if z.env.kind == "reading reported"]
    assert {tuple(z.payload) for z in logged} == {("reading_a",), ("reading_b",)}


# The seam.


def test_bind_leaves_the_callers_actuator_alone_and_each_bind_keeps_its_own_clocks():
    plant = Plant({("c1", "level"): 1.0})
    decl = ls.watch()
    act = Actuator(decl, plant)
    now = lambda: datetime(2026, 1, 1, tzinfo=UTC)
    c1, c2 = bd.ClockSensor(now, "t1"), bd.ClockSensor(now, "t2")
    b1 = bd.bind(decl, [c1], act, CUSTODIAN())
    b2 = bd.bind(decl, [c2], act, CUSTODIAN())
    assert act.clocks == frozenset()
    assert b1.binds["land"].__self__.clocks == {"t1"}
    assert b2.binds["land"].__self__.clocks == {"t2"}


def test_an_emulated_world_is_bound_through_the_harness_as_any_plant(emulated_bind):
    decl = ls.watch()
    world = emulated_world({("c1", "level"): 10.0})
    binding = emulated_bind(decl, [Sensor("s", world)], Actuator(decl, world), CUSTODIAN())
    assert binding.decl is decl


def test_every_test_module_that_binds_goes_through_the_emulated_harness():
    """Collection-time guard: a module that calls ``bd.bind(`` also uses the harness's ``emulated_bind``."""
    here = Path(__file__).parent
    binds = re.compile(r"\b(?:bd|binding)\.bind\(")
    bare = []
    for path in sorted(here.glob("test_*.py")):
        text = path.read_text(encoding="utf-8")
        if binds.search(text) and "emulated_bind" not in text:
            bare.append(path.name)
    assert not bare, f"binds with no emulated harness: {bare}"


# A second source, the class unchanged (R-10).


class LedgerPlant(Plant):
    """A second source of another representation: an append-only ledger, a record's token its entry's number."""

    def __init__(self, state=None, **kw):
        self.ledger = []
        super().__init__(state, **kw)

    def record(self, key):
        for n in range(len(self.ledger) - 1, -1, -1):
            if self.ledger[n][0] == key:
                return self.ledger[n][1], 1000 + 7 * n
        return None

    def put(self, key, value):
        self.ledger.append((key, value))

    def held(self):
        return tuple(dict.fromkeys(k for k, _ in self.ledger))


def letters_binding(plant, decl=None, *, verbose=True):
    decl = decl or ll.letters()
    office = fx.Office(verbose=verbose)
    sensor = Sensor("letters", plant)
    binding = bd.bind(
        decl,
        [sensor],
        Actuator(decl, plant),
        components.Custodian(
            office.identify, office.persist if verbose else None, office.logging_pipeline
        ),
        processors=components.oracle_calls(office.oracles),
        afforded=lambda u: u.action != "open" or bool(u.params.get("request")),
    )
    return office, decl, binding


FULL = {"purpose": "Why", "evidence": "What", "commitment": "How"}
OPEN = ("rae", "open", "c1", {"request": "A letter for a grant"})
TO_SIGNING = [
    OPEN,
    ("rae", "submit", "c1"),
    ("dov", "write", "c1", {"draft": FULL}),
    ("dov", "finish", "c1"),
]
SIGN = ("sol", "sign", "c1", {"signature": "S. O. L."})
MEASURE = ("sol", "a_y", None)
SCRIPTS = {
    "to sent": [*TO_SIGNING, SIGN, MEASURE, ("sol", "send", "c1")],
    "send blocked until measured": [*TO_SIGNING, ("sol", "send", "c1"), SIGN, MEASURE],
    "outside change": [*TO_SIGNING, MEASURE, (*MEASURE, {}, Shock({("c1", "request"): "Amended"}))],
    "a stale landing": [*TO_SIGNING[:3], ("dov", "finish", "c1", {}, Shock({("c1", "draft"): {}}))],
    "silent systems": [OPEN, ("rae", "submit", "c1", {}, Shock(disposition="no answer")), OPEN],
    "refusals": [
        ("rae", "open", "c9", {"request": "R"}),
        ("rae", "open", "c1", {"request": ""}),
        OPEN,
    ],
}


def lask(who, action, case, params=None, shock=None):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": shock or Shock()},
    }


def untoken(v):
    """A value with every record token zeroed: what is left is the source's representation-free content."""
    if isinstance(v, Read):
        return replace(v, token=0)
    if isinstance(
        v, ex.Entry
    ):  # the hash and id cover the tokens in the payload, so they follow them
        return (replace(v.env, id="", hash=""), untoken(v.payload))
    if is_dataclass(v) and not isinstance(v, type):
        return replace(v, **{f.name: untoken(getattr(v, f.name)) for f in fields(v) if f.init})
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            if k == "tokens":
                out[k] = dict.fromkeys(x, 0)
            elif (
                isinstance(k, tuple)
                and isinstance(x, tuple)
                and len(x) == 2
                and isinstance(x[1], int)
            ):
                out[k] = (untoken(x[0]), 0)  # a world's (value, token)
            else:
                out[k] = untoken(x)
        return out
    if isinstance(v, tuple):
        return tuple(untoken(x) for x in v)
    return v


def drive(script, reference, plant, binding):
    """The functional-instance board and the plant-bound one, side by side: each step's every port."""
    a, b = Evaluator(reference, **BASE), Evaluator(binding, **BASE)
    x = y = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
    steps = []
    for move in script:
        move, shock = (
            (list(move[:-1]), move[-1]) if isinstance(move[-1], Shock) else (list(move), None)
        )
        x, vx = a.step(x, lask(*move, shock=shock))
        sent = plant.disturbance(
            outside=shock and shock.change, disposition=shock.disposition if shock else "answer"
        )
        y, vy = b.step(y, lask(*move, shock=sent))
        steps.append((x, vx, y, vy))
        assert {k: v[0] for k, v in x["world"].items()} == plant.values()
    return steps


@pytest.mark.parametrize("name", SCRIPTS)
def test_the_default_plant_gives_the_functional_instances_every_value(name):
    """R-10: the emulated world bound apart gives the same decisions, writes, events and entries."""
    decl = ll.letters()
    ref = fx.Office()
    plant = Plant({})
    office, _, binding = letters_binding(plant, decl)
    for x, vx, y, vy in drive(SCRIPTS[name], ll.board(ref, decl), plant, binding):
        assert vx == vy and x == y
    assert office.store == ref.store and office.stores == ref.stores


@pytest.mark.parametrize("name", SCRIPTS)
def test_an_examples_sensors_and_actuators_rebind_to_a_second_source_with_the_class_unchanged(name):
    """LR-40: a second, differently represented source; the same ClassDecl object; the same results."""
    decl = ll.letters()
    ref = fx.Office()
    plant = LedgerPlant()
    office, same_decl, binding = letters_binding(plant, decl)
    assert same_decl is decl and binding.decl is decl
    steps = drive(SCRIPTS[name], ll.board(ref, decl), plant, binding)
    for x, vx, y, vy in steps:
        assert untoken(vx) == untoken(vy)
        assert [e.kind for e in vx["raise events.events"]] == [
            e.kind for e in vy["raise events.events"]
        ]
        assert vx["land.answer"] == vy["land.answer"]
    assert len(office.store) == len(ref.store) and len(office.store) > 0
    assert [untoken(z.payload) for z in office.store] == [untoken(z.payload) for z in ref.store]
    assert [z.env.kind for z in office.store] == [z.env.kind for z in ref.store]
    assert {k: [untoken(z.payload) for z in zs] for k, zs in office.stores.items()} == {
        k: [untoken(z.payload) for z in zs] for k, zs in ref.stores.items()
    }


def test_the_second_source_numbers_tokens_otherwise_and_the_class_is_unchanged():
    one, two = Plant({}), LedgerPlant()
    for p in (one, two):
        p.put(("c1", "request"), "r")
    assert one.record(("c1", "request"))[1] != two.record(("c1", "request"))[1]
    assert ll.letters() is not ll.letters()  # the test is of one declaration object, bound twice
    decl = ll.letters()
    bound = [letters_binding(p, decl)[2] for p in (one, two)]
    assert bound[0].decl is bound[1].decl is decl


# Time is a sensor.


class Emulated:
    """A deterministic emulated clock: each read is a tick later, at a fixed offset."""

    def __init__(self, start="2026-12-26T09:00:00-05:00", tick=30):
        self.now = datetime.fromisoformat(start)
        self.tick = timedelta(seconds=tick)
        self.reads = 0

    def __call__(self):
        out = self.now + self.tick * self.reads
        self.reads += 1
        return out


def test_a_clock_read_is_a_sensor_in_iso_8601_and_the_envelope_time_is_the_custodians():
    """LR-43: ISO 8601 with offset, from an injected source; the custodian's stamper times each envelope."""
    clock = bd.clock_sensor(Emulated())
    first, second = clock.read(3), clock.read(4)
    assert first == Read("2026-12-26T09:00:00-05:00", 1, "clock", 3)
    assert second == Read("2026-12-26T09:00:30-05:00", 2, "clock", 4)
    assert datetime.fromisoformat(first.value).utcoffset() == timedelta(hours=-5)
    utc = bd.clock_sensor(lambda: datetime(2026, 12, 26, 14, 0, tzinfo=UTC)).read(0).value
    assert utc == "2026-12-26T14:00:00+00:00"
    with pytest.raises(ValueError, match="offset"):
        bd.clock_sensor(lambda: datetime(2026, 12, 26, 14, 0)).read(0)  # no offset, no instant
    # byoo has no clock of its own: a clock with no source cannot be made
    with pytest.raises(TypeError):
        bd.clock_sensor()
    assert clock.sense(("c1", "clock"), 7).source == "clock" and clock.sense(("c1", "v"), 7) is None

    clock = bd.clock_sensor(Emulated())
    stamper = bd.Stamper(clock)
    office = fx.Office()
    custodian = stamper.custodian(
        components.Custodian(office.identify, office.persist, office.logging_pipeline)
    )
    plant = Plant({})
    decl = ll.letters()
    binding = bd.bind(
        decl,
        [Sensor("letters", plant)],
        Actuator(decl, plant),
        custodian,
        processors=components.oracle_calls(office.oracles),
    )
    ev = Evaluator(binding, **BASE)
    x = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
    x, v = ev.step(x, lask("rae", "open", "c1", {"request": "R"}, plant.disturbance()))
    persisted, logged = v["verbose persistence.entries"], v["logging pipeline.entries"]
    assert persisted and logged
    times = [z.env.time for z in (*persisted, *logged)]
    assert all(datetime.fromisoformat(t).utcoffset() is not None for t in times)
    start = datetime.fromisoformat("2026-12-26T09:00:00-05:00")
    # each envelope stamped at its own read of the clock: the first read, the second, and so on
    assert sorted(times) == [
        (start + timedelta(seconds=30 * j)).isoformat() for j in range(len(times))
    ]
    assert all(ex.intact(z) for z in (*persisted, *logged))  # the hash and id cover the time
    tampered = replace(
        persisted[0], env=replace(persisted[0].env, time="2000-01-01T00:00:00+00:00")
    )
    assert not ex.intact(tampered)
    assert len(stamper.entries) == len(times) and all(
        z in stamper.entries for z in (*persisted, *logged)
    )
    # the stamp changes only the time (and so the hash and id): the content is the instance's own
    plain = office.store[0]
    assert (persisted[0].payload, persisted[0].env.kind, persisted[0].env.n) == (
        plain.payload,
        plain.env.kind,
        plain.env.n,
    )
    assert not hasattr(plain.env, "time")  # the instance's own store keeps its unstamped copy


def test_a_stamper_bound_to_a_clock_with_another_offset_stamps_that_offset():
    tz = timezone(timedelta(hours=9))
    stamper = bd.Stamper(bd.clock_sensor(lambda: datetime(2026, 1, 2, 3, 4, 5, tzinfo=tz)))
    z = ex.entry(ex.Event("decision", None, 0, None, None, {}))
    assert stamper.stamp(z).env.time == "2026-01-02T03:04:05+09:00"


def test_the_binding_module_defines_no_clock_of_its_own():
    spec = Path(bd.__file__).parent
    support = Path(__file__).resolve().parents[1] / "support"
    for path in (
        spec / "binding.py",
        spec / "clock.py",
        support / "faults.py",
        support / "world.py",
    ):
        text = path.read_text(encoding="utf-8")
        assert "datetime.now" not in text and "time.time" not in text and "utcnow" not in text, (
            path.name
        )


def _reduced(binding):
    """What a reduction gives, or the error it raises: blocks, wire ends, cross wire ends."""
    ends = lambda w: (w.source.name, w.source_port, w.target.name, w.target_port)
    try:
        step = binding.reduce()
    except UnfedInputError as err:
        return "unfed", str(err)
    return (
        [b.name for b in step.blocks],
        sorted(ends(w) for w in step.wires),
        sorted(ends(w) for w in step.cross),
    )


def _functional_bindings():
    """Functional bindings with nulls, folded slots, off couplings and (planted) unfed inputs."""
    from dataclasses import replace as rep

    from functional import byoo
    from functional import model as m
    from functional.examples import eligibility, game

    minimal = byoo.minimal()
    held = m.Filling(
        byoo.STEP,
        "held",
        byoo.full().filling.fills | {"rule check": m.NullFill("permit")},
        (),
        ("C-K4:rule",),
    )

    def without(wires):
        step = rep(byoo.STEP, wires=tuple(w for k, w in byoo.WIRES.items() if k not in wires))
        return m.Binding(
            m.Filling(step, "cut", minimal.filling.fills, ("role", "metric", "logging")),
            "cut",
            minimal.binds,
        )

    decide_proposal = [
        k
        for k, w in byoo.WIRES.items()
        if w.target.name == "decide" and w.target_port == "proposal"
    ]
    return {
        "full": byoo.full(),
        "minimal": minimal,
        "minimal quiet": byoo.minimal(verbose=False),
        "minimal, C-K2 null": byoo.minimal(verbose=False, null_couplings=("C-K2",)),
        "a coupling held null with a folded rule check": m.Binding(held, "held", byoo.full().binds),
        "letters": fx.Office().binding(),
        "letters quiet": fx.Office(verbose=False).binding(),
        "eligibility": eligibility.Board().binding(),
        "game": game.Floor(verbose=False).binding(),
        "state check unfed": without({"W-18"}),
        "decide.proposal unfed": without(decide_proposal),
    }


@pytest.mark.parametrize("name", sorted(_functional_bindings()))
def test_the_loop_binding_reduce_agrees_with_the_functional_one_on_nulls_folds_and_unfed_inputs(
    name,
):
    from logical import step

    old = _functional_bindings()[name]
    mine = step.LoopBinding(old.filling, old.by, old.binds)
    assert _reduced(mine) == _reduced(old)
    if name.endswith("unfed"):
        assert _reduced(old)[0] == "unfed"


def test_the_loop_binding_reduce_agrees_with_the_functional_one_but_for_the_loop_fed_ports(
    monkeypatch,
):
    from logical import step

    ends = lambda w: (w.source.name, w.source_port, w.target.name, w.target_port)
    office = fx.Office().binding()  # functional's own binding: no loop-fed port in it
    mine = step.LoopBinding(office.filling, office.by, office.binds)
    old, new = office.reduce(), mine.reduce()
    assert {ends(w) for w in old.wires} == {ends(w) for w in new.wires}
    assert [b.name for b in old.blocks] == [b.name for b in new.blocks]
    # the one difference is the loop-fed test: functional refuses the full class, and so does the loop's
    # once LOOP_FED is emptied, with the same message
    full = step.full()
    with pytest.raises(UnfedInputError) as functional:
        super(step.LoopBinding, full).reduce()
    monkeypatch.setattr(step, "LOOP_FED", frozenset())
    with pytest.raises(UnfedInputError) as loop:
        full.reduce()
    assert str(functional.value) == str(loop.value) and "reply.listing" in str(loop.value)


def _memory(sensors):
    """Every memory of the sensors, compared generically: vars, with each fault's vars and generator state."""
    out = []
    for s in sensors:
        state = {k: dict(v) if isinstance(v, dict) else v for k, v in vars(s).items()}
        fault = state.pop("fault", None)
        out.append((state, None if fault is None else _state_of(fault)))
    return out


def _state_of(obj):
    return {
        k: (v.getstate() if hasattr(v, "getstate") else dict(v) if isinstance(v, dict) else v)
        for k, v in vars(obj).items()
    }


def _observe_inputs():
    return {
        "proposal": Act("accept", "c1", {}),
        "held": HeldState({"c1": Pos("holding")}),
        "after": ex.PERMIT,
    }


def test_every_simulator_binds_an_observe_with_an_apart_fill():
    _, _, sim = sensing_parts()
    assert callable(sim.binds["observe"].apart)


def test_apart_reads_as_the_fill_does_and_leaves_the_originals_memories_untouched():
    plant = Plant({("c1", "level"): 10.0, ("c1", "accepted"): 10.0})
    now = lambda: datetime(2026, 12, 26, 9, tzinfo=UTC)
    decl = ls.watch()
    for fault in (Stuck(), Bias(1.0), Dropout(0.5, seed=3), Noise(0.5, seed=4)):
        s = Sensor("s", plant, {"reading_a": "level"}).faulted(fault)
        fill = bd.observe(decl, [s], None)
        before = _memory([s])
        twin = fill.apart()
        got = [twin(_observe_inputs()) for _ in range(3)]
        assert _memory([s]) == before, type(fault).__name__
        again = [fill(_observe_inputs()) for _ in range(3)]
        assert got == again, type(fault).__name__  # same values, so the copies began equal
    clock = bd.clock_sensor(now, "clock")
    fill = bd.observe(decl, [Sensor("s", plant, {"reading_a": "level"}), clock], None)
    before = _memory([clock])
    fill.apart()(_observe_inputs())
    assert _memory([clock]) == before and clock.count == 0
    assert callable(fill.apart().apart)  # an apart fill has its own apart


def test_apart_does_not_deepcopy_a_clock_source_holding_a_lock():
    import threading

    class Source:
        def __init__(self):
            self.lock = threading.Lock()

        def now(self):
            return datetime(2026, 12, 26, 9, tzinfo=UTC)

    clock = bd.clock_sensor(Source().now, "clock")
    twin = bd.observe(ls.watch(), [clock], None).apart()
    assert callable(twin)
    plain = SimpleNamespace(name="x", claims=None, news=lambda n: [])
    assert not hasattr(bd.observe(ls.watch(), [plain], None), "apart")  # no copy to read through


def test_the_copy_of_a_sensor_has_its_own_memory():
    plant = Plant({("c1", "level"): 10.0})
    now = lambda: datetime(2026, 12, 26, 9, tzinfo=UTC)
    s = Sensor("s", plant, {"reading_a": "level"}, reports="reading reported")
    clock = bd.clock_sensor(now, "clock")
    for original in (s, clock):
        before = _memory([original])
        twin = original.apart()
        assert twin is not original and twin.plant is original.plant
        twin.sense(("c1", "reading_a" if original is s else "clock"), 1)
        twin.news(1)
        assert _memory([original]) == before


def test_a_sensor_whose_fault_cannot_be_deep_copied_is_refused_when_it_is_copied():
    import threading

    class Locked:
        def __init__(self):
            self.lock = threading.Lock()

        def apply(self, key, record):
            return record

    plant = Plant({("c1", "level"): 1.0})
    sensor = Sensor("gauge", plant).faulted(Locked())
    with pytest.raises(ValueError, match="cannot be deep-copied"):
        sensor.apart()
    with pytest.raises(ValueError, match="cannot be deep-copied"):
        bd.observe(ls.watch(), [sensor], None).apart()


def test_the_listing_refuses_a_sensor_whose_fault_cannot_be_deep_copied_and_moves_no_memory():
    """The refusal is at the listing's first read, not at ``bind``: the binding is made, the listing is not."""
    import threading

    class Locked:
        def __init__(self):
            self.lock = threading.Lock()

        def apply(self, key, record):
            return record

    plant = Plant({("c1", "level"): 10.0, ("c1", "accepted"): 10.0})
    sensors = [
        Sensor("sensor a", plant, {"reading_a": "level"}, reports="reading reported").faulted(
            Locked()
        ),
        Sensor("sensor b", plant, {"reading_b": "level"}, reports="reading reported"),
        Sensor("watch record", plant, {"accepted": "accepted"}),
    ]
    decl = ls.watch()
    binding = bd.bind(decl, sensors, Actuator(decl, plant), CUSTODIAN())  # no refusal here
    x = {"world": plant.snapshot(), "held": HeldState({"c1": Pos("monitoring")})}
    before = _memory(sensors)
    with pytest.raises(ValueError, match="cannot be deep-copied"):
        listing.evaluate(binding, x, "tok-wes")
    assert _memory(sensors) == before


# One binding: any filling that offers what observe and land use.


class DictWorld:
    """A world as a plain dict, ``(case, variable) -> (value, token)``: nothing of the kit."""

    def __init__(self):
        self.records = {}

    def put(self, key, value):
        self.records[key] = (value, self.records.get(key, (None, 0))[1] + 1)

    def snapshot(self):
        return dict(self.records)


class DictSensor:
    """A hand-written sensor: it offers what observe uses (claims, name, news, sense, reports) and no copy."""

    reports = None

    def __init__(self, world, name="letters", claims=None):
        self.world, self.name, self._claims, self.looks = world, name, claims, 0

    @property
    def claims(self):
        return self._claims

    def sense(self, key, n):
        self.looks += 1
        got = self.world.records.get(key)
        return None if got is None else Read(got[0], got[1], self.name, n)

    def news(self, n):
        return []


class DictSensorApart(DictSensor):
    """The same sensor, offering the optional copy of itself: its own memory, the world shared."""

    def apart(self):
        twin = DictSensorApart(self.world, self.name, self._claims)
        twin.looks = self.looks
        return twin


class DictActuator:
    """A hand-written actuator: it offers ``land`` alone (no ``clocks``, no plant)."""

    def __init__(self, decl, world):
        self.decl, self.world = decl, world

    def land(self, i):
        d, shock = i["decision"], i["disturbance"]
        for key, value in shock.change.items():
            self.world.put(key, value)
        if not isinstance(d, Permit):
            return {"answer": None, "world": self.world.snapshot()}
        u = d.proposal
        a = self.decl.action(u.action)
        names = a.written(u.params) if a and self.decl.coupled else frozenset()
        values = dict(self.decl.writes(u.action, u.params))
        for name in sorted(names):
            self.world.put((u.case, name), values[name])
        kind = "landed" if names or u.action == A_Y else "no write"
        return {"answer": Outcome(kind, tuple(sorted(names))), "world": self.world.snapshot()}


def standin_letters(sensor_class):
    """The letters class bound over hand-written fillings: (world, sensor, binding)."""
    decl, office, world = ll.letters(), fx.Office(), DictWorld()
    sensor = sensor_class(world)
    binding = bd.bind(
        decl,
        [sensor],
        DictActuator(decl, world),
        components.Custodian(office.identify, office.persist, office.logging_pipeline),
        processors=components.oracle_calls(office.oracles),
        afforded=lambda u: u.action != "open" or bool(u.params.get("request")),
    )
    return world, sensor, binding


def opened(binding):
    """The state and values after the letters class's first step: rae opens case c1."""
    ev = Evaluator(binding, **BASE)
    x = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
    return ev.step(x, lask("rae", "open", "c1", {"request": "A letter for a grant"}, Shock()))


@pytest.mark.parametrize("sensor_class", [DictSensor, DictSensorApart])
def test_a_hand_written_sensor_and_actuator_are_bound_the_game_runs_and_its_listing_reads(
    sensor_class,
):
    """R-2: fillings that are not the kit's, with or without the optional copy; the listing is the kit's."""
    assert not issubclass(sensor_class, Sensor | bd.ClockSensor)
    world, _, binding = standin_letters(sensor_class)
    x, v = opened(binding)
    assert v["land.answer"] == Outcome("landed", ("request",))
    assert (
        world.records[("c1", "request")][0] == "A letter for a grant"
    )  # the declared write landed
    shown = listing.evaluate(binding, x, "tok-rae")
    assert ("submit", "c1") in {(r.action, r.case) for r in shown.rows}  # what rae may do next
    _, _, kit_binding = letters_binding(Plant({}))
    kit_x, _ = opened(kit_binding)
    assert shown == listing.evaluate(
        kit_binding, kit_x, "tok-rae"
    )  # the same, whatever fills the sensors


def standin_sensing(sensor_class):
    """The sensing class over hand-written fillings, one sensor to a variable: (sensors, binding, state)."""
    decl, post, world = ls.watch(), sx.Post(), DictWorld()
    for key, value in {("c1", "level"): 10.0, ("c1", "accepted"): 10.0}.items():
        world.put(key, value)
    for var in ("reading_a", "reading_b"):
        world.put(("c1", var), 10.0)
    sensors = [
        sensor_class(world, name, frozenset(claims))
        for name, claims in (("a", ["reading_a"]), ("b", ["reading_b"]), ("record", ["accepted"]))
    ]
    binding = bd.bind(
        decl,
        sensors,
        DictActuator(decl, world),
        components.Custodian(post.identify, None, post.logging_pipeline),
    )
    return (
        sensors,
        binding,
        {"world": world.snapshot(), "held": HeldState({"c1": Pos("monitoring")})},
    )


def test_a_listing_reads_through_a_copy_when_the_sensor_offers_one_and_as_given_when_it_does_not():
    apart, with_apart, x_a = standin_sensing(DictSensorApart)
    plain, without, x_p = standin_sensing(DictSensor)
    assert listing.evaluate(with_apart, x_a, "tok-wes").rows  # the listing has rows to read for
    assert listing.evaluate(without, x_p, "tok-wes").rows
    assert [s.looks for s in apart] == [
        0,
        0,
        0,
    ]  # read apart: the original sensors were never looked at
    assert sum(s.looks for s in plain) > 0  # no copy to read through: the filling is read as given


def test_observe_offers_apart_only_when_every_sensor_offers_one():
    decl, world = ls.watch(), DictWorld()
    only_a, only_b = frozenset({"reading_a"}), frozenset({"reading_b"})
    assert not hasattr(bd.observe(decl, [DictSensor(world)], None), "apart")
    assert callable(bd.observe(decl, [DictSensorApart(world)], None).apart)
    both = [DictSensorApart(world, "a", only_a), DictSensorApart(world, "b", only_b)]
    assert callable(bd.observe(decl, both, None).apart)
    mixed = [DictSensorApart(world, "a", only_a), DictSensor(world, "b", only_b)]
    assert not hasattr(bd.observe(decl, mixed, None), "apart")
    kit = Sensor("k", Plant({}), {"reading_a": "level"})
    assert not hasattr(bd.observe(decl, [kit, DictSensor(world, "b", only_b)], None), "apart")


def test_bind_checks_no_type_of_a_filling_and_takes_the_actuators_land_as_land():
    decl, plant = ls.watch(), Plant({("c1", "level"): 1.0})

    class Faking(Sensor):  # a subclass of the kit's: not refused
        def read(self, key, n):
            return Read(99.0, 1, "faking", n)

    class Overriding(Actuator):  # an overridden land: not refused
        def land(self, i):
            return {"answer": None, "world": {}}

    assert isinstance(
        bd.bind(decl, [Faking("s", plant)], Overriding(decl, plant), CUSTODIAN()), bd.Bound
    )
    foreign = SimpleNamespace(
        name="foreign", claims=None, reports=None, sense=lambda k, n: None, news=lambda n: []
    )
    actuator = SimpleNamespace(land=lambda i: {"answer": None, "world": {}})
    bound = bd.bind(decl, (foreign,), actuator, CUSTODIAN())
    assert bound.binds["land"] is actuator.land
    assert bd.bind(decl, [], actuator, CUSTODIAN()).binds["land"] is actuator.land  # none, even


def test_bind_has_one_form_and_a_binding_carries_neither_a_mode_nor_a_seal():
    parameters = list(inspect.signature(bd.bind).parameters)
    assert parameters == ["decl", "sensors", "actuators", "custodian", "processors", "afforded"]
    assert {f.name for f in fields(bd.Bound)} == {f.name for f in fields(components.Declared)}


def test_the_clock_exclusion_is_set_on_a_copy_only_for_an_actuator_that_has_clocks():
    decl, plant = ls.watch(), Plant({("c1", "level"): 1.0})
    clock = bd.ClockSensor(lambda: datetime(2026, 1, 1, tzinfo=UTC), "t1")
    kit = Actuator(decl, plant)
    landed_by = bd.bind(decl, [clock], kit, CUSTODIAN()).binds["land"].__self__
    assert landed_by is not kit and landed_by.clocks == {"t1"} and kit.clocks == frozenset()
    plain = DictActuator(decl, DictWorld())
    assert not hasattr(plain, "clocks")
    bound = bd.bind(decl, [clock], plain, CUSTODIAN())
    assert bound.binds["land"].__self__ is plain  # a general actuator is never copied or touched
    assert not hasattr(plain, "clocks")


def test_emulated_bind_refuses_a_stand_in_and_binds_the_kits_own(emulated_bind):
    decl, plant = ls.watch(), Plant({("c1", "level"): 1.0})
    kit_sensor, kit_actuator = (
        Sensor("s", plant, {"reading_a": "level"}),
        Actuator(decl, plant),
    )
    clock = bd.ClockSensor(lambda: datetime(2026, 1, 1, tzinfo=UTC))
    assert isinstance(emulated_bind(decl, [kit_sensor, clock], kit_actuator, CUSTODIAN()), bd.Bound)

    class Faking(Sensor):
        pass

    class Overriding(Actuator):
        def land(self, i):
            return {"answer": None, "world": {}}

    world = DictWorld()
    refused = [
        ([DictSensor(world)], kit_actuator),  # a sensor that is not the kit's
        ([Faking("s", plant)], kit_actuator),  # a subclass of the kit's sensor
        ([kit_sensor], DictActuator(decl, world)),  # an actuator that is not the kit's
        ([kit_sensor], Overriding(decl, plant)),  # a land that is not the kit's
        ([kit_sensor], kit_actuator.land),  # a function is no actuator
    ]
    for sensors, actuator in refused:
        with pytest.raises(AssertionError):
            emulated_bind(decl, sensors, actuator, CUSTODIAN())
