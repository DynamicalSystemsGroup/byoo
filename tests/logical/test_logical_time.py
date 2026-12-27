"""R-17 (WP14d-U11): time is salient in one example, and byoo holds no clock (LR-42, LR-43).

The tank class (:mod:`logical.examples.tank`) declares time as domain variables: ``now`` (a clock read),
``entered_at`` (written by the entering action), ``deadline`` and ``interval`` (written at entry, so each run
varies them), and the physical ones, ``level``, ``inflow`` and ``outflow``. Its guards are named conditions over
the clock variable, its loss is on the time to overflow, and it holds no clock. Everything below runs in
simulator mode: the emulated world supplies the dynamics and the clock's source, the clock is a bound sensor
read through observe, and the custodian's clock sensor stamps the log. LR-43's binding-level test (the clock
sensor and the stamper on the letters class) is ``test_logical_binding.py``'s
``test_a_clock_read_is_a_sensor_in_iso_8601_and_the_envelope_time_is_the_custodians``; here the same is shown on
the tank.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest
from functional import base as ex
from functional.base import Act, HeldState, Who
from functional.evaluate import Evaluator
from logical import binding as bd
from logical import components
from logical.components import BASE
from logical.examples import tank as tk
from logical.slots import fills_only_slots

CASE = "t1"
START = "2026-12-26T09:00:00-05:00"
TOKENS = {"tok-ops": Who("ops", ("ops",))}


@dataclass
class Yard:
    """The instance's slots for the tank: the authority and the stores, in memory."""

    oracles: tuple = tk.ORACLES
    store: list = field(default_factory=list)
    stores: dict = field(default_factory=lambda: {"tank log": []})
    verbose: bool = True

    def identify(self, i):
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = TOKENS.get(i["credential"])
        return {
            "actor": who,
            "verdict": ex.PERMIT
            if who
            else ex.refused([("credential not verified", "credential")]),
        }

    def persist(self, i):
        z = tuple(ex.entry(e) for e in i["events"])
        self.store.extend(z)
        return {"entries": z}

    def logging_pipeline(self, i):
        out = []
        for e, payload, stores in i["payloads"]:
            out.append(z := ex.entry(e, payload))
            for s in stores:
                self.stores[s].append(z)
        return {"entries": tuple(out)}


class Timed(bd.Plant):
    """The plant, whose record of the clock variable carries the clock sensor's read count as its token.

    Land stale-tests each record a permit relied on against the plant's token, and the clock is no record of
    the plant (flagged: ``binding.Actuator`` would call every guard that reads a clock variable stale), so the
    emulated world answers for it here: the clock's record changes only when the clock is read again.
    """

    clock: bd.ClockSensor | None = None

    def record(self, key):
        if self.clock is not None and key[1] == self.clock.variable:
            return (None, self.clock.count)
        return super().record(key)


class World:
    """The emulated world: its own time (the clock's source, which byoo does not hold) and the tank's physics."""

    def __init__(self, start=START, inflow=0.5, outflow=0.1, level=10.0):
        self.at = datetime.fromisoformat(start)
        self.last = self.at
        self.start = (level, inflow, outflow)

    def clock(self):
        return self.at

    def wait(self, seconds):
        self.at += timedelta(seconds=seconds)

    def dynamics(self, values, t):
        """The level moves by the net rate over the time since the plant last moved."""
        dt = (self.at - self.last).total_seconds()
        self.last = self.at
        if not dt:
            return {}
        rate = values[(CASE, "inflow")] - values[(CASE, "outflow")]
        return {(CASE, "level"): values[(CASE, "level")] + rate * dt}

    def plant(self):
        level, inflow, outflow = self.start
        state = {(CASE, "level"): level, (CASE, "inflow"): inflow, (CASE, "outflow"): outflow}
        return Timed(state, dynamics=self.dynamics)


class Run:
    """One run: a world, the class bound to it, and the operator's steps."""

    def __init__(self, decl=None, **world):
        self.world = World(**world)
        self.plant = self.world.plant()
        self.decl = decl or tk.tank()
        self.yard = Yard()
        self.clock = bd.clock_sensor(self.world.clock, "now")
        self.plant.clock = self.clock
        self.stamper = bd.Stamper(bd.clock_sensor(self.world.clock))
        gauge = bd.Sensor("gauge", self.plant, {v: v for v in tk.PLANT_VARIABLES})
        self.binding = bd.bind(
            self.decl,
            self.plant,
            [gauge, self.clock],
            bd.Actuator(
                self.decl,
                self.plant,
                supply=lambda plant, case, action, params: {"entered_at": self.clock.instant()},
            ),
            self.stamper.custodian(
                components.Custodian(
                    self.yard.identify, self.yard.persist, self.yard.logging_pipeline
                )
            ),
            processors=components.oracle_calls(self.yard.oracles),
        )
        self.ev = Evaluator(self.binding, **BASE)
        self.x = {"world": {}, "held": HeldState({CASE: None})}

    def elapse(self, seconds):
        """The world moves by itself: time passes and the level follows, before the next step."""
        self.world.wait(seconds)
        self.plant.apply(self.plant.disturbance())

    def do(self, action, case=CASE, params=None, who="ops"):
        act = Act(action, case, params or {})
        request = {"credential": f"tok-{who}", "draft": act}
        i = {"request": request, "disturbance input": {"disturbance": self.plant.disturbance()}}
        self.x, v = self.ev.step(self.x, i)
        return v

    def iso(self, seconds):
        return (datetime.fromisoformat(START) + timedelta(seconds=seconds)).isoformat()

    def start(self, deadline=120, interval=60):
        return self.do("start", params={"deadline": self.iso(deadline), "interval": interval})

    def measure(self):
        return self.do("a_y", case=None)["loss evaluation.losses"].values[0]


def refusal(v):
    """The refusals of a step as (kinds, names), over every check that refused; none for a permit."""
    d = v["decide.decision"]
    return tuple((kinds, names) for _, kinds, names in getattr(d, "refusals", ()))


def permitted(v):
    return isinstance(v["decide.decision"], ex.Permit)


# LR-42: time and rates are declared domain variables read by sensors.


def test_the_tank_example_reads_time_and_rates_as_declared_variables_and_afford_a_check_up_after_a_set_time():
    """LR-42, in one run: the clock advances, the level rises, the check-up and the deadline guard bite."""
    run = Run()
    bd.assert_simulator(run.binding)
    v = run.start(deadline=120, interval=60)
    assert v["land.answer"].kind == "landed"
    assert v["land.answer"].written == ("deadline", "entered_at", "interval")
    assert run.plant.values()[(CASE, "entered_at")] == START  # the entering action's declared write
    assert run.x["held"].sigma[CASE].stage == "filling"

    run.elapse(59)  # 59 s in the stage: not yet due
    seen = run.do("check_up")["observe.observation"]
    assert seen[(CASE, "now")].value == run.iso(59)
    assert refusal(run.do("check_up")) == ((("not permitted",), ("check_up_due",)),)
    assert run.x["held"].sigma[CASE].stage == "filling"  # a refusal moves no case
    run.elapse(1)  # exactly the interval: due
    v = run.do("check_up")
    assert permitted(v) and v["land.answer"].kind == "no write"
    assert run.x["held"].sigma[CASE].stage == "inspected"
    # the level rose by the net rate over the minute that passed: 10 + (0.5 - 0.1) * 60
    assert run.plant.values()[(CASE, "level")] == pytest.approx(34.0)

    run.elapse(61)  # 121 s: past the deadline set at entry
    assert refusal(run.do("open_valve")) == ((("not permitted",), ("past_deadline",)),)
    assert run.x["held"].sigma[CASE].stage == "inspected"
    assert run.plant.values()[(CASE, "level")] == pytest.approx(10.0 + 0.4 * 121)


def test_the_deadline_guard_permits_the_action_before_the_deadline_and_refuses_it_after():
    early, late = Run(), Run()
    for run in (early, late):
        run.start(deadline=120)
    early.elapse(119)
    late.elapse(121)
    ok, no = early.do("open_valve"), late.do("open_valve")
    assert permitted(ok) and ok["land.answer"].kind == "no write"
    assert early.x["held"].sigma[CASE].stage == "draining"
    assert refusal(no) == ((("not permitted",), ("past_deadline",)),)
    assert late.x["held"].sigma[CASE].stage == "filling"
    at = Run()
    at.start(deadline=120)
    at.elapse(120)  # the deadline itself is not late: the action must not be taken after it
    assert permitted(at.do("open_valve"))


def test_the_check_up_is_afforded_by_its_guard_alone_not_before_the_stage_is_entered():
    run = Run()
    assert refusal(run.do("check_up"))  # no stage yet: refused
    run.start()
    run.elapse(60)
    assert permitted(run.do("check_up"))
    assert refusal(run.do("check_up"))[0][0] == (
        "not afforded",
    )  # once inspected, no second check-up


def test_the_check_up_interval_and_the_deadline_are_the_runs_to_vary():
    """Contextual and varied: the same declarations, a different interval and a different offset."""
    decl = tk.tank()
    short = Run(decl, start="2026-12-26T14:00:00+00:00")
    long = Run(decl)
    short.start(interval=10)
    long.start(interval=600)
    for run in (short, long):
        run.elapse(30)
    assert permitted(short.do("check_up"))
    assert refusal(long.do("check_up")) == ((("not permitted",), ("check_up_due",)),)
    assert short.binding.decl is long.binding.decl is decl  # one class, bound to two clocks


def test_entered_at_is_a_declared_domain_write_landed_by_the_stage_entry():
    decl = tk.tank()
    start = decl.action("start")
    assert "entered_at" in start.written({}) and "entered_at" in decl.scope["filling"]
    assert (
        decl.action("check_up").written({}) == frozenset()
    )  # nothing else writes the stage's time
    run = Run()
    run.world.wait(5)
    before = run.plant.record((CASE, "entered_at"))
    assert before is None
    v = run.start()
    after = run.plant.record((CASE, "entered_at"))
    assert after[0] == run.iso(5) and "entered_at" in v["land.answer"].written
    assert datetime.fromisoformat(after[0]).utcoffset() == timedelta(hours=-5)
    assert any(
        e.kind == "entry stamped" for e in v["raise events.events"]
    )  # E_D: a landed write of it


# The clock is a sensor: the class declares none.


def test_clocks_are_read_through_observe_like_any_sensor_in_iso_8601_canonical_form():
    run = Run()
    run.start()
    reads = []
    for seconds in (7, 11, 13):
        run.elapse(seconds)
        reads.append(run.do("check_up")["observe.observation"][(CASE, "now")])
    assert [r.source for r in reads] == ["clock"] * 3  # a sensor of observe, like the gauge
    assert [r.token for r in reads] == sorted({r.token for r in reads})  # each read a new record
    for r, seconds in zip(reads, (7, 18, 31), strict=True):
        at = datetime.fromisoformat(r.value)
        assert at.utcoffset() is not None  # an instant with its offset
        assert at.isoformat() == r.value  # and in the canonical spelling
        assert r.value == run.iso(seconds)
    assert {r.source for r in run.do("check_up")["observe.observation"].values()} >= {
        "clock",
        "gauge",
    }


def test_a_clock_with_no_offset_is_no_instant_and_the_run_refuses_to_proceed():
    run = Run()
    run.start()
    run.clock.source = lambda: datetime(2026, 12, 26, 9, 1)  # naive: not ISO 8601 with offset
    with pytest.raises(ValueError, match="offset"):
        run.do("check_up")


def test_the_custodians_clock_sensor_stamps_the_log_envelopes_with_the_worlds_time():
    run = Run()
    run.start()
    run.elapse(60)
    v = run.do("check_up")
    entries = (*v["verbose persistence.entries"], *v["logging pipeline.entries"])
    assert entries
    for z in entries:
        assert datetime.fromisoformat(z.env.time).utcoffset() is not None
        assert z.env.time == run.iso(60)  # the instant of the step, from the clock sensor
        assert ex.intact(z)
    assert {z.env.time for z in run.stamper.entries} >= {run.iso(0), run.iso(60)}
    assert not hasattr(run.yard.store[0].env, "time")  # the instance's own copy is unstamped


# LR-42: the loss on time to the threshold.


def test_the_time_to_threshold_loss_is_measured_and_changes_with_the_rate():
    losses = {}
    for inflow in (0.5, 1.0):
        run = Run(inflow=inflow)
        run.start()
        run.elapse(60)
        losses[inflow] = run.measure()
    # level 34 at 0.4/s: 165 s to overflow, 135 s short of the 300 s required; level 64 at 0.9/s: 40 s
    assert losses[0.5] == pytest.approx(135.0)
    assert losses[1.0] == pytest.approx(260.0)
    assert losses[1.0] > losses[0.5]


def test_the_loss_grows_as_the_level_rises_and_is_zero_where_it_cannot_overflow():
    run = Run()
    run.start()
    run.elapse(30)
    first = run.measure()
    run.elapse(60)
    assert run.measure() > first  # time passes, the level rises, the margin shrinks
    drained = Run(inflow=0.1, outflow=0.5)
    drained.start()
    drained.elapse(30)
    assert drained.measure() == 0.0  # the tank is emptying: no overflow, no shortfall
    level = Run(inflow=0.3, outflow=0.3)  # balanced: the level holds, and holds no shortfall
    level.start()
    level.elapse(30)
    assert level.measure() == 0.0 and level.plant.values()[(CASE, "level")] == 10.0


def test_the_loss_oracle_is_a_pure_function_over_observed_values():
    case = {"level": 34.0, "inflow": 0.5, "outflow": 0.1}
    assert tk.time_short({CASE: case}) == pytest.approx(135.0)
    assert tk.time_short({CASE: case}) == tk.time_short({CASE: dict(case)})
    assert tk.time_short({CASE: case | {"level": 100.0}}) == tk.T_REQUIRED  # already full
    assert tk.time_short({CASE: case | {"level": None}}) is None  # unobserved: no value
    assert tk.time_short(
        {CASE: case, "t2": case | {"level": 64.0, "inflow": 1.0}}
    ) == pytest.approx(260.0)


# R-3: the reduced example fills only slots. R-17: byoo holds no clock.

SOURCE = Path(tk.__file__)
SPEC = Path(__file__).resolve().parents[2] / "spec" / "logical"


def imported(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            names.add((node.module or "").split(".")[0])
    return names


def test_the_reduced_example_fills_only_slots():
    assert fills_only_slots(SOURCE.read_text(encoding="utf-8")) == []


def test_byoos_components_and_declarations_import_neither_time_nor_datetime():
    for name in ("components.py", "declarations.py"):
        assert not imported(SPEC / name) & {"time", "datetime"}, name


def test_byoos_binding_takes_its_clock_source_from_its_caller():
    text = (SPEC / "binding.py").read_text(encoding="utf-8")
    assert not re.search(r"datetime\.(now|utcnow|today)|time\.(time|monotonic)|date\.today", text)
    with pytest.raises(TypeError):
        bd.clock_sensor()  # no source, no clock
    assert (
        bd.clock_sensor(lambda: datetime(2026, 1, 1, tzinfo=UTC)).read(0).value.endswith("+00:00")
    )
    assert (
        bd.clock_sensor(lambda: datetime(2026, 1, 1, tzinfo=timezone(timedelta(hours=2))))
        .read(0)
        .value
        == "2026-01-01T00:00:00+02:00"
    )


def test_the_class_declares_no_clock_of_its_own():
    text = SOURCE.read_text(encoding="utf-8")
    assert not re.search(r"datetime\.(now|utcnow|today)|time\.(time|monotonic)|date\.today", text)
    # the clock enters as the declared variable ``now``, which only a bound sensor supplies
    assert "now" in tk.tank().condition("check_up_due").reads
    assert "now" in tk.tank().condition("past_deadline").reads
    assert "now" not in tk.tank().action("start").written({})
