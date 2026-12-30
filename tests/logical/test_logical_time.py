"""R-17 (WP14d-U11): time is salient in one example, and byoo holds no clock (LR-42, LR-43).

The tank game (:mod:`logical.examples.tank`) declares time as domain variables: ``now`` (a clock read),
``entered_at`` (written by the entering action), ``deadline`` and ``interval`` (written at entry, so each run
varies them), and the physical ones, ``level``, ``inflow`` and ``outflow``. Its guards are named conditions over
the clock variable, its metric is on the time to overflow, and it holds no clock. Everything below runs over
the emulated world: it supplies the dynamics and the clock's source, the clock is a bound sensor
read through observation, and the custodian's clock sensor stamps the log. LR-43's binding-level test (the clock
sensor and the stamper on the letters game) is ``test_logical_binding.py``'s
``test_a_clock_read_is_a_sensor_in_iso_8601_and_the_envelope_time_is_the_custodians``; here the same is shown on
the tank.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest
from functional import base as ex
from functional.base import Act, HeldState, Who
from functional.evaluate import Evaluator
from logical import binding as bd
from logical import components
from logical.components import BASE
from logical.examples import tank as tk
from logical.slots import fills_only_slots
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

CASE = "t1"
START = "2026-12-26T09:00:00-05:00"
CUSTODIAN_TZ = timezone(timedelta(hours=9))
TOKENS = {"tok-valve_keeper": Who("valve_keeper", ("valve_keepers",))}


@dataclass
class Yard:
    """The rig's slots for the tank: the authority and the stores, in memory."""

    measures: tuple = tk.MEASURES
    entry: object = ex.entry
    """The entry factory the custodian gives the adapters: the stamper's, so what is stored carries the time."""
    store: list = field(default_factory=list)
    stores: dict = field(default_factory=lambda: {"tank log": []})

    def identify(self, i):
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = TOKENS.get(i["credential"])
        return {
            "actor": who,
            "verdict": ex.ALLOWED
            if who
            else ex.refused([("credential not verified", "credential")]),
        }

    def persist(self, i):
        z = tuple(self.entry(e) for e in i["events"])
        self.store.extend(z)
        return {"entries": z}

    def ledger_pipeline(self, i):
        out = []
        for e, payload, stores in i["payloads"]:
            out.append(z := self.entry(e, payload))
            for s in stores:
                self.stores[s].append(z)
        return {"entries": tuple(out)}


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
        """The level moves by the net rate over the time since the emulated world last moved."""
        dt = (self.at - self.last).total_seconds()
        self.last = self.at
        if not dt:
            return {}
        rate = values[(CASE, "inflow")] - values[(CASE, "outflow")]
        return {(CASE, "level"): values[(CASE, "level")] + rate * dt}

    def emulated(self):
        level, inflow, outflow = self.start
        state = {(CASE, "level"): level, (CASE, "inflow"): inflow, (CASE, "outflow"): outflow}
        return EmulatedWorld(state, dynamics=self.dynamics)


class Run:
    """One run: a world, the game bound to it, and the valve keeper's resolutions."""

    def __init__(self, decl=None, *, read_clock=True, **world):
        self.world = World(**world)
        self.emulated = self.world.emulated()
        self.decl = decl or tk.tank()
        self.clock = bd.clock_sensor(self.world.clock, "now")
        # the custodian's own clock sensor, apart from the one observation reads: the same instant, another offset
        self.stamper = bd.Stamper(bd.clock_sensor(lambda: self.world.at.astimezone(CUSTODIAN_TZ)))
        self.yard = Yard(entry=self.stamper.entry)
        gauge = Sensor(
            "gauge", self.emulated, {v: v for v in tk.WORLD_VARIABLES}, procedure="emulated read"
        )
        self.binding = emulated_bind(
            self.decl,
            [gauge, self.clock] if read_clock else [gauge],
            Actuator(
                self.decl,
                self.emulated,
                supply=lambda emulated, case, action, params: {"entered_at": self.clock.instant()},
            ),
            components.Custodian(self.yard.identify, self.yard.persist, self.yard.ledger_pipeline),
            oracle_calls=components.oracle_calls(self.yard.measures),
        )
        self.ev = Evaluator(self.binding, **BASE)
        self.x = {"world": {}, "held": HeldState({CASE: None})}

    def elapse(self, seconds):
        """The world moves by itself: time passes and the level follows, before the next resolution."""
        self.world.wait(seconds)
        self.emulated.apply(self.emulated.disturbance())

    def do(self, action, case=CASE, params=None, who="valve_keeper"):
        act = Act(action, case, params or {})
        request = {"credential": f"tok-{who}", "draft": act}
        i = {"request": request, "disturbance input": {"disturbance": self.emulated.disturbance()}}
        self.x, v = self.ev.resolve(self.x, i)
        return v

    def iso(self, seconds):
        return (datetime.fromisoformat(START) + timedelta(seconds=seconds)).isoformat()

    def start(self, deadline=120, interval=60):
        return self.do("start", params={"deadline": self.iso(deadline), "interval": interval})

    def take_reading(self):
        return self.do("a_y", case=None)["metric evaluation.metrics"].values[0]


def refusal(v):
    """The refusals of a resolution as (kinds, names), over every check that refused; none for a permissible decision."""
    d = v["decide.decision"]
    return tuple((kinds, names) for _, kinds, names in getattr(d, "refusals", ()))


def permissible(v):
    return isinstance(v["decide.decision"], ex.Permissible)


# LR-42: time and rates are declared domain variables read by sensors.


def test_the_tank_example_reads_time_and_rates_as_declared_variables_and_afford_a_check_up_after_a_set_time():
    """LR-42, in one run: the clock advances, the level rises, the check-up and the deadline guard bite."""
    run = Run()
    v = run.start(deadline=120, interval=60)
    assert v["actuate.move_result"].kind == "applied"
    assert v["actuate.move_result"].written == ("deadline", "entered_at", "interval")
    assert (
        run.emulated.values()[(CASE, "entered_at")] == START
    )  # the entering action's declared write
    assert run.x["held"].sigma[CASE].stage == "filling"

    run.elapse(59)  # 59 s in the stage: not yet due
    seen = run.do("check_up")["observation.observation"]
    assert seen[(CASE, "now")].value == run.iso(59)
    assert refusal(run.do("check_up")) == ((("not admissible",), ("check_up_due",)),)
    assert run.x["held"].sigma[CASE].stage == "filling"  # a refusal moves no case
    run.elapse(1)  # exactly the interval: due
    v = run.do("check_up")
    assert (
        permissible(v)
        and v["actuate.move_result"].kind == "applied"
        and v["actuate.move_result"].written == ()
    )
    assert run.x["held"].sigma[CASE].stage == "inspected"
    # the level rose by the net rate over the minute that passed: 10 + (0.5 - 0.1) * 60
    assert run.emulated.values()[(CASE, "level")] == pytest.approx(34.0)

    run.elapse(61)  # 121 s: past the deadline set at entry
    assert refusal(run.do("open_valve")) == ((("not admissible",), ("past_deadline",)),)
    assert run.x["held"].sigma[CASE].stage == "inspected"
    assert run.emulated.values()[(CASE, "level")] == pytest.approx(10.0 + 0.4 * 121)


def test_the_deadline_guard_allows_the_action_before_the_deadline_and_refuses_it_after():
    early, late = Run(), Run()
    for run in (early, late):
        run.start(deadline=120)
    early.elapse(119)
    late.elapse(121)
    ok, no = early.do("open_valve"), late.do("open_valve")
    assert (
        permissible(ok)
        and ok["actuate.move_result"].kind == "applied"
        and ok["actuate.move_result"].written == ()
    )
    assert early.x["held"].sigma[CASE].stage == "draining"
    assert refusal(no) == ((("not admissible",), ("past_deadline",)),)
    assert late.x["held"].sigma[CASE].stage == "filling"
    at = Run()
    at.start(deadline=120)
    at.elapse(120)  # the deadline itself is not late: the action must not be taken after it
    assert permissible(at.do("open_valve"))


def test_the_check_up_is_afforded_by_its_guard_alone_not_before_the_stage_is_entered():
    run = Run()
    assert refusal(run.do("check_up"))  # no stage yet: refused
    run.start()
    run.elapse(60)
    assert permissible(run.do("check_up"))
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
    assert permissible(short.do("check_up"))
    assert refusal(long.do("check_up")) == ((("not admissible",), ("check_up_due",)),)
    assert short.binding.decl is long.binding.decl is decl  # one game, bound to two clocks


def test_entered_at_is_a_declared_domain_write_actuated_by_the_stage_entry():
    decl = tk.tank()
    start = decl.action("start")
    assert "entered_at" in start.written({}) and "entered_at" in decl.scope["filling"]
    assert (
        decl.action("check_up").written({}) == frozenset()
    )  # nothing else writes the stage's time
    run = Run()
    run.world.wait(5)
    before = run.emulated.record((CASE, "entered_at"))
    assert before is None
    v = run.start()
    after = run.emulated.record((CASE, "entered_at"))
    assert after[0] == run.iso(5) and "entered_at" in v["actuate.move_result"].written
    assert datetime.fromisoformat(after[0]).utcoffset() == timedelta(hours=-5)
    assert any(
        e.kind == "entry stamped" for e in v["raise events.events"]
    )  # E_D: an actuated write of it


# The clock is a sensor: the game declares none.


def test_clocks_are_read_through_observation_like_any_sensor_in_iso_8601_canonical_form():
    run = Run()
    run.start()
    reads = []
    for seconds in (7, 11, 13):
        run.elapse(seconds)
        reads.append(run.do("check_up")["observation.observation"][(CASE, "now")])
    assert [r.source for r in reads] == ["clock"] * 3  # a sensor of observation, like the gauge
    assert [r.token for r in reads] == sorted({r.token for r in reads})  # each read a new record
    for r, seconds in zip(reads, (7, 18, 31), strict=True):
        at = datetime.fromisoformat(r.value)
        assert at.utcoffset() is not None  # an instant with its offset
        assert at.isoformat() == r.value  # and in the canonical spelling
        assert r.value == run.iso(seconds)
    assert {r.source for r in run.do("check_up")["observation.observation"].values()} >= {
        "clock",
        "gauge",
    }


def test_a_clock_with_no_offset_is_no_instant_and_the_run_refuses_to_proceed():
    run = Run()
    run.start()
    run.clock.source = lambda: datetime(2026, 12, 26, 9, 1)  # naive: not ISO 8601 with offset
    with pytest.raises(ValueError, match="offset"):
        run.do("check_up")


def stored(run):
    """Every entry the rig's stores hold: its persistence store and each named store."""
    return [*run.yard.store, *(z for log in run.yard.stores.values() for z in log)]


def test_every_entry_the_custodian_stores_carries_the_custodians_time_and_is_intact():
    run = Run()
    run.start()
    run.elapse(60)
    v = run.do("check_up")
    entries = (*v["verbose persistence.entries"], *v["ledger pipeline.entries"])
    assert entries and run.yard.store and run.yard.stores["tank log"]
    for z in stored(run):  # what reaches the store, not a copy of it
        assert datetime.fromisoformat(z.env.time).utcoffset() is not None
        assert ex.intact(z)
    for z in entries:
        assert z in stored(run)
    # the time is the custodian's clock sensor's (+09:00), not the observation clock's (-05:00)
    seen = v["observation.observation"][(CASE, "now")].value
    assert seen.endswith("-05:00")
    last = max(stored(run), key=lambda z: datetime.fromisoformat(z.env.time))
    assert last.env.time.endswith("+09:00")
    assert datetime.fromisoformat(last.env.time) == datetime.fromisoformat(run.iso(60))
    assert {datetime.fromisoformat(z.env.time) for z in stored(run)} == {
        datetime.fromisoformat(run.iso(0)),
        datetime.fromisoformat(run.iso(60)),
    }
    assert {z.env.id for z in run.stamper.entries} == {z.env.id for z in stored(run)}
    stale = ex.entry(ex.Event("decision", None, 0, None, None, {}))
    assert not hasattr(stale.env, "time")  # a functional entry made without the factory has none


def test_a_tank_with_its_clock_sensor_dropped_is_undetermined_not_permissible():
    run = Run(read_clock=False)
    run.start()
    run.elapse(600)  # long past any interval
    v = run.do("check_up")
    assert not permissible(v)
    assert (CASE, "now") not in v["observation.observation"]
    assert refusal(v) and all(kinds == ("cannot be determined",) for kinds, _ in refusal(v)), (
        refusal(v)
    )
    assert run.x["held"].sigma[CASE].stage == "filling"


def belief(**values):
    obs = {(CASE, k): ex.Read(v, 1, "s", 0, "fixture lookup") for k, v in values.items()}
    return SimpleNamespace(case=CASE, observation=obs)


def test_instants_with_different_offsets_compare_as_instants():
    """Entered at -05:00, now at +09:00: 23:01:00+09:00 is 09:00:00-05:00 plus one minute."""
    entered = "2026-12-26T09:00:00-05:00"
    due = belief(now="2026-12-26T23:01:00+09:00", entered_at=entered, interval=60)
    early = belief(now="2026-12-26T23:00:59+09:00", entered_at=entered, interval=60)
    assert tk.check_up_due(due) is True and tk.check_up_due(early) is False
    by = belief(now="2026-12-26T23:00:00+09:00", deadline=entered)
    after = belief(now="2026-12-26T23:00:01+09:00", deadline=entered)
    assert tk.past_deadline(by) is False and tk.past_deadline(after) is True
    # no offset is stripped: read as the wall clocks they show, the answer would be a different one
    wall = belief(now="2026-12-26T09:01:00+09:00", entered_at=entered, interval=60)
    assert tk.check_up_due(wall) is False  # 14 hours before it, as instants


def test_a_condition_with_an_input_unobserved_is_undetermined_not_true_or_false():
    full = {"now": "2026-12-26T09:05:00-05:00", "entered_at": START, "interval": 60}
    assert tk.check_up_due(belief(**full)) is True
    for missing in full:
        assert tk.check_up_due(belief(**{k: v for k, v in full.items() if k != missing})) is None
        assert tk.check_up_due(belief(**full | {missing: None})) is None
    both = {"now": "2026-12-26T09:05:00-05:00", "deadline": START}
    assert tk.past_deadline(belief(**both)) is True
    for missing in both:
        assert tk.past_deadline(belief(**{k: v for k, v in both.items() if k != missing})) is None
        assert tk.past_deadline(belief(**both | {missing: None})) is None


def test_an_entry_the_factory_stamped_is_not_stamped_again_by_the_wrapping_fill_and_the_clock_reads_once():
    reads = []

    def source():
        reads.append(1)
        return datetime(2026, 12, 26, 9, tzinfo=UTC)

    stamper = bd.Stamper(bd.clock_sensor(source))
    event = ex.Event("decision", None, 0, None, None, {})
    wrapped = stamper.stamped(lambda i: {"entries": (stamper.entry(event),)})
    (z,) = wrapped({})["entries"]
    assert len(reads) == 1 and z.env.time == "2026-12-26T09:00:00+00:00" and ex.intact(z)
    assert stamper.entries == (z,)
    legacy = stamper.stamped(lambda i: {"entries": (ex.entry(event),)})({})["entries"][0]
    assert len(reads) == 2 and legacy.env.time and ex.intact(legacy) and len(stamper.entries) == 2


# LR-42: the metric on time to the threshold.


def test_the_time_to_threshold_metric_is_measured_and_changes_with_the_rate():
    metrics = {}
    for inflow in (0.5, 1.0):
        run = Run(inflow=inflow)
        run.start()
        run.elapse(60)
        metrics[inflow] = run.take_reading()
    # level 34 at 0.4/s: 165 s to overflow, 135 s short of the 300 s required; level 64 at 0.9/s: 40 s
    assert metrics[0.5] == pytest.approx(135.0)
    assert metrics[1.0] == pytest.approx(260.0)
    assert metrics[1.0] > metrics[0.5]


def test_the_metric_grows_as_the_level_rises_and_is_zero_where_it_cannot_overflow():
    run = Run()
    run.start()
    run.elapse(30)
    first = run.take_reading()
    run.elapse(60)
    assert run.take_reading() > first  # time passes, the level rises, the margin shrinks
    drained = Run(inflow=0.1, outflow=0.5)
    drained.start()
    drained.elapse(30)
    assert drained.take_reading() == 0.0  # the tank is emptying: no overflow, no shortfall
    level = Run(inflow=0.3, outflow=0.3)  # balanced: the level holds, and holds no shortfall
    level.start()
    level.elapse(30)
    assert level.take_reading() == 0.0 and level.emulated.values()[(CASE, "level")] == 10.0


def test_opening_the_valve_writes_the_outflow_so_the_metric_responds_to_the_actuation():
    """MINOR 5: the tank drains by the valve keeper's action; without it J is constant in every action."""
    run = Run()  # filling at 0.5, draining at 0.1: the margin shrinks
    run.start(deadline=120)
    run.elapse(30)
    before = run.take_reading()
    assert before > 0.0
    v = run.do("open_valve", params={"outflow": 0.9})
    assert permissible(v) and v["actuate.move_result"].kind == "applied"
    assert v["actuate.move_result"].written == ("outflow",)
    assert run.emulated.values()[(CASE, "outflow")] == 0.9  # the emulated world honours the write
    assert run.x["held"].sigma[CASE].stage == "draining"
    assert (
        run.take_reading() < before
    )  # the metric changed with the action: the tank is now emptying
    assert run.take_reading() == 0.0


@pytest.mark.parametrize("bad", ["x", -1.0, True, None, float("nan")])
def test_a_malformed_outflow_is_refused_and_a_good_one_or_none_still_behaves(bad):
    run = Run()
    run.start(deadline=120)
    v = run.do("open_valve", params={"outflow": bad})
    assert not permissible(v) and "malformed draft" in str(v["decide.decision"])
    assert run.emulated.values()[(CASE, "outflow")] == 0.1  # nothing written
    assert run.x["held"].sigma[CASE].stage == "filling"
    ok = run.do("open_valve", params={"outflow": 0.9})
    assert permissible(ok) and ok["actuate.move_result"].kind == "applied"
    assert ok["actuate.move_result"].written


def test_open_valve_with_no_outflow_is_permissible_and_writes_nothing():
    run = Run()
    run.start(deadline=120)
    v = run.do("open_valve")
    assert (
        permissible(v)
        and v["actuate.move_result"].kind == "applied"
        and v["actuate.move_result"].written == ()
    )


def test_the_measure_is_a_pure_function_over_readings():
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
    support = Path(__file__).resolve().parents[1] / "support"
    for path in (
        SPEC / "binding.py",
        SPEC / "clock.py",
        support / "faults.py",
        support / "world.py",
    ):
        text = path.read_text(encoding="utf-8")
        assert not re.search(
            r"datetime\.(now|utcnow|today)|time\.(time|monotonic)|date\.today", text
        )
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


def test_the_game_declares_no_clock_of_its_own():
    text = SOURCE.read_text(encoding="utf-8")
    assert not re.search(r"datetime\.(now|utcnow|today)|time\.(time|monotonic)|date\.today", text)
    # the clock enters as the declared variable ``now``, which only a bound sensor supplies
    assert "now" in tk.tank().condition("check_up_due").reads
    assert "now" in tk.tank().condition("past_deadline").reads
    assert "now" not in tk.tank().action("start").written({})


# A duration's canonical form: ISO 8601.


def test_a_duration_has_one_canonical_iso_8601_form_and_parses_back():
    cases = {0: "PT0S", 45: "PT45S", 60: "PT1M", 90: "PT1M30S", 3600: "PT1H", 3661: "PT1H1M1S"}
    for seconds, text in cases.items():
        assert bd.duration_iso(seconds) == text
        assert bd.parse_duration(text) == seconds
    assert bd.duration_iso(0.5) == "PT0.5S" and bd.parse_duration("PT0.5S") == 0.5
    assert bd.duration_iso(36 * 3600) == "PT36H"
    assert bd.parse_duration("P1DT2H") == 93600 and bd.parse_duration("P2D") == 172800
    assert bd.parse_duration("PT1H30M") == 5400 and bd.parse_duration("PT2M0.25S") == 120.25
    for seconds in (0, 1, 59, 61, 3599, 86400, 1234.5):
        assert bd.parse_duration(bd.duration_iso(seconds)) == seconds


@pytest.mark.parametrize(
    "text",
    ["", "P", "PT", "45", "45S", "PT45", "P1Y", "P1M", "P1W", "PT-5S", "P1DT", "pt45s", "PT1.S"],
)
def test_a_text_that_is_no_duration_of_a_fixed_length_is_refused(text):
    with pytest.raises(ValueError):
        bd.parse_duration(text)


@pytest.mark.parametrize("bad", [-1, float("nan"), float("inf"), True, "45"])
def test_a_length_that_is_no_duration_is_refused(bad):
    with pytest.raises(ValueError):
        bd.duration_iso(bad)


def test_the_tank_interval_can_be_given_in_the_canonical_form():
    assert datetime.fromisoformat(START) + timedelta(seconds=bd.parse_duration("PT45S")) == (
        datetime.fromisoformat("2026-12-26T09:00:45-05:00")
    )
