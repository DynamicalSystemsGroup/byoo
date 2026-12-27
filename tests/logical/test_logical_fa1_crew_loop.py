"""The crew in the loop (WP14d-U12, R-16, T-17; D-4's drifting, departing emulated world).

A scripted operator strategy runs over a simulator-bound run of the tuning rig (``logical.examples.tuning``): a class
with re-entry and no terminal stage, two conflicting losses, and an emulated world that drifts and departs from
declared writes. Each round the strategy

1. lets an interval pass (a read that carries the world's drift),
2. reads: the listing of its seat, which is its panel's values (CL-5, CL-3),
3. considers several alternative adjustments: the expected-loss execute, whose result returns on reply (W-54, CL-4),
4. chooses the one whose forecast nu^T Delta is least, and lands it as a write,
5. measures: ``a_y`` writes y, the loss after the landing.

The measured potential J = nu^T L follows the choice: it does not rise over the rounds for the strategy that follows
the considering result, and it does for a control that considers and then chooses at random, with a fixed seed.

Drift moves a record between a step's observation and its landing, so a permit that relied on it goes stale (spec 4.2).
The interval therefore passes in a read, whose permit relies on no record; a test shows the landing that does not.
Drift acts between rounds in this run, never on the landing's own step: an inform-only rule's estimate reads enter the
permit (spec 4.9, DEP-11), so ``adjust`` relies on the setting's record, and a world that drifts that record at every
index would stale every landing, a livelock of the actuator path. The physical level owns that remedy (a staleness
tolerance for continuous variables, or estimate reads kept out of the stale test for inform-only).
"""

from __future__ import annotations

import itertools
import random
from dataclasses import dataclass, field, replace
from pathlib import Path

import pytest
from functional import base as ex
from functional.base import PERMIT, Act, HeldState, Permit, Pos, Who
from logical import binding as bd
from logical import components, listing
from logical.declarations import A_Y
from logical.examples import tuning as tu
from logical.slots import fills_only_slots

SOURCE = Path(tu.__file__)
KEY = (tu.CASE, "setting")
TOKEN = "tok-operator"
START = 2.0
DRIFT = -0.6
CANDIDATE_STEPS = (-2.0, -1.0, -0.5, 0.5, 1.0, 2.0)
TOLERANCE = 0.05
"""How far a round's measured J may exceed the last round's: the departure's bound (5%) at the optimum, and the drift."""


@dataclass
class Rig:
    """The instance: its credential check, a custodian's slot. The class is :mod:`logical.examples.tuning`'s."""

    def identify(self, i):
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = Who("operator-1", (tu.ROLE,)) if i["credential"] == TOKEN else None
        refused = ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": PERMIT if who else refused}


class CountingActuator(bd.Actuator):
    """land, bound to the plant, counting the outcomes it answers."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.answers = []

    def land(self, i):
        out = super().land(i)
        self.answers.append(out["answer"] and out["answer"].kind)
        return out


def world(*, drift=True, depart=True, seed=7, state=None):
    return bd.emulated_world(
        {KEY: START} if state is None else state,
        drift=drift,
        depart=depart,
        rates={KEY: DRIFT},
        noise=0.2,
        fraction=0.05,
        seed=seed,
        lo=0.0,
    )


def potential(losses):
    return sum(n * v for n, v in zip(tu.NU, losses, strict=True))


class Run:
    """One simulator-bound run: the state, the steps taken, and what each of CL-3 to CL-5 carried."""

    def __init__(self, plant, decl=None, monkeypatch=None):
        self.plant = plant
        self.decl = decl or tu.tuning()
        self.actuator = CountingActuator(self.decl, plant)
        self.binding = bd.bind(
            self.decl,
            plant,
            [bd.Sensor("rig gauge", plant)],
            self.actuator,
            components.Custodian(Rig().identify),
            processors=components.oracle_calls(tu.ORACLES),
        )
        bd.assert_simulator(self.binding)
        self.x = {"world": plant.snapshot(), "held": HeldState({tu.CASE: Pos("holding")})}
        self.steps, self.listings, self.replies, self.processed = [], [], [], []
        if monkeypatch:
            real_eval, real_reply = listing.evaluate, components.reply

            def counted_eval(*a, **kw):
                out = real_eval(*a, **kw)
                self.listings.append(out)
                return out

            def counted_reply(i):
                self.replies.append(i)
                return real_reply(i)

            monkeypatch.setattr(listing, "evaluate", counted_eval)
            monkeypatch.setattr(components, "reply", counted_reply)

    def step(self, action, params=None, case=tu.CASE, *, tick=False, outside=None):
        """One step of the loop with the operator's credential; ``tick`` lets the world's drift reach it."""
        shock = self.plant.disturbance(outside=outside) if tick else ex.Shock()
        draft = Act(action, case, params or {})
        self.x, v = listing.run_with_listing(self.binding, self.x, TOKEN, draft, shock)
        self.steps.append((draft, v))
        return v

    # the operator's instruments and knobs

    def interval(self):
        """Time passes: a read carries the world's drift (the permit of a read relies on no record)."""
        return self.step("inspect", tick=True)

    def read_setting(self):
        """The setting on the seat's panel: the ``inspect`` row of the listing the reply returns."""
        v = self.step("inspect")
        row = next(r for r in v["reply.result"].listing.rows if r.action == "inspect")
        return row.rel["setting"].value

    def consider(self, settings):
        v = self.step(
            "consider",
            {"candidates": tuple(Act("adjust", tu.CASE, {"setting": s}) for s in settings)},
            case=None,
        )
        assert isinstance(v["decide.decision"], Permit)
        return v["reply.result"].processed.findings

    def adjust(self, setting, *, tick=False):
        return self.step("adjust", {"setting": setting}, tick=tick)

    def measure(self):
        v = self.step(A_Y, case=None)
        assert isinstance(v["decide.decision"], Permit)
        return v["decide.decision"].losses.values


def forecast(finding):
    """nu^T Delta of a considered alternative."""
    return sum(n * d for n, d in zip(tu.NU, finding.value.delta, strict=True))


@dataclass
class Strategy:
    """A scripted operator strategy: round after round, read, consider, choose, land, measure."""

    follow: bool = True
    seed: int = 0
    chosen: list = field(default_factory=list)
    measured: list = field(default_factory=list)
    forecasts: list = field(default_factory=list)
    reads: list = field(default_factory=list)
    left: list = field(default_factory=list)

    def __post_init__(self):
        self.rng = random.Random(self.seed)

    def round(self, run):
        run.interval()
        setting = run.read_setting()
        self.reads.append(setting)
        settings = [max(0.0, setting + d) for d in CANDIDATE_STEPS]
        findings = run.consider(settings)
        if self.follow:
            best = min(findings, key=forecast)  # (c) choose by the result
            choice = best.act.params["setting"] if forecast(best) < 0 else None
            self.forecasts.append(forecast(best))
        else:  # the control considers, and then chooses at random
            choice = self.rng.choice(settings)
        self.chosen.append(choice)
        if choice is not None:
            run.adjust(choice)  # (d) land
        self.measured.append(potential(run.measure()))  # (e) the loss after it
        self.left.append(run.plant.values()[KEY])


def play(rounds, *, follow=True, seed=0, world_seed=7, gated=False, monkeypatch=None, **kw):
    run = Run(world(seed=world_seed, **kw), tu.tuning(gated=gated), monkeypatch)
    strategy = Strategy(follow, seed)
    for _ in range(rounds):
        strategy.round(run)
    return run, strategy


ROUNDS = 12

# The class and the world.


def test_the_tuning_class_fills_only_slots_and_has_re_entry_and_conflicting_losses():
    assert fills_only_slots(SOURCE.read_text(encoding="utf-8")) == []
    decl = tu.tuning()
    assert {a.name: a.kind for a in decl.actions} == {
        "adjust": "write",
        "hold": "write",
        "inspect": "read",
        "consider": "execute",
    }
    stages = {s for a in decl.actions for s in a.at if s}
    assert stages == set(tu.STAGES)
    for (
        stage
    ) in stages:  # no terminal stage: every stage affords an action that leaves or re-enters it
        for a in decl.actions:
            if a.kind == "write" and a.afforded_at(Pos(stage)):
                assert decl.tau(a.name, Pos(stage), {}).status == "open"
        assert any(a.kind == "write" and a.afforded_at(Pos(stage)) for a in decl.actions)
    assert (
        decl.tau("adjust", Pos("adjusting"), {}).stage == "adjusting"
    )  # re-entry: adjust loops back
    assert decl.tau("hold", Pos("adjusting"), {}).stage == "holding"
    assert decl.tau("adjust", Pos("holding"), {}).stage == "adjusting"
    # the losses conflict: a higher setting lowers one and raises the other
    low, high = [{tu.CASE: {"setting": s}} for s in (3.0, 6.0)]
    assert tu.speed_shortfall(high) < tu.speed_shortfall(low)
    assert tu.wear(high) > tu.wear(low)
    assert potential((tu.speed_shortfall({tu.CASE: {"setting": tu.OPTIMUM}}), 0.0)) < potential(
        (tu.speed_shortfall(low), tu.wear(low))
    )


def test_the_tuning_setting_is_valid_only_from_zero_and_the_shortfall_is_zero_above_the_target():
    assert tu._valid({"setting": 0}) and tu._valid({"setting": 4.5})
    assert not tu._valid({"setting": -1}) and not tu._valid({"setting": True})
    assert not tu._valid({"setting": "5"}) and not tu._valid({})
    above = {tu.CASE: {"setting": tu.TARGET + 3.0}}
    assert tu.speed_shortfall(above) == 0.0
    assert tu.speed_shortfall({tu.CASE: {"setting": tu.TARGET}}) == 0.0
    assert tu.speed_shortfall({tu.CASE: {"setting": tu.TARGET - 1.0}}) == 1.0


def test_the_stand_down_hold_is_afforded_only_while_adjusting():
    decl = tu.tuning()
    hold = decl.action("hold")
    assert hold.afforded_at(Pos("adjusting")) and not hold.afforded_at(Pos("holding"))
    assert decl.action("adjust").afforded_at(Pos("holding"))  # the others are afforded at both


def test_the_emulated_world_drifts_and_departs_by_default_and_a_plant_alone_is_exact():
    plant = bd.emulated_world({KEY: 5.0})  # defaults: both on
    assert plant.dynamics is not None and plant.deviation is not None
    quiet = bd.Plant({KEY: 5.0})
    assert quiet.dynamics is None and quiet.deviation is None
    assert quiet.disturbance().change == {}
    quiet.write(tu.CASE, {"setting": 6.0})
    assert quiet.values()[KEY] == 6.0  # exact, as before
    assert bd.emulated_world({KEY: 5.0}, drift=False).dynamics is None
    assert bd.emulated_world({KEY: 5.0}, depart=False).deviation is None
    moved = plant.disturbance().change[KEY]
    assert moved != 5.0  # the default drift is visible
    plant.write(tu.CASE, {"setting": 6.0})
    assert plant.values()[KEY] != 6.0 and abs(plant.values()[KEY] - 6.0) <= 0.05 * 6.0


def test_drifting_is_seeded_moves_numbers_by_rate_and_noise_and_respects_the_floor():
    a, b = (bd.drifting({KEY: -1.0}, noise=0.3, seed=4) for _ in range(2))
    values = {
        KEY: 5.0,
        (tu.CASE, "label"): "text",
        (tu.CASE, "flag"): True,
        (tu.CASE, "other"): 1.0,
    }
    one = a(values, 1)
    assert one == b(values, 1) and set(one) == {KEY}  # seeded; only the named numeric record moves
    assert one != bd.drifting({KEY: -1.0}, noise=0.3, seed=5)(values, 1)
    assert a(values, 2) != one  # a new draw each step
    assert bd.drifting({KEY: -1.0}, noise=0.0)(values, 1) == {KEY: 4.0}
    assert bd.drifting({KEY: -9.0}, noise=0.0, lo=0.0)(values, 1) == {KEY: 0.0}
    every = bd.drifting(0.5, noise=0.0)(values, 1)
    assert set(every) == {KEY, (tu.CASE, "other")} and every[KEY] == 5.5  # one rate, every number


def test_departing_is_bounded_seeded_and_leaves_what_is_not_a_number_as_declared():
    dev = bd.departing(0.1, seed=3)
    got = [dev(KEY, 10.0, None) for _ in range(200)]
    assert (
        all(9.0 <= g <= 11.0 for g in got)
        and len(set(got)) > 100
        and min(got) < 9.5
        and max(got) > 10.5
    )
    again = bd.departing(0.1, seed=3)
    assert got[:5] == [again(KEY, 10.0, None) for _ in range(5)]  # seeded
    assert dev(KEY, "text", None) == "text" and dev(KEY, True, None) is True
    only = bd.departing(0.5, variables={"other"})
    assert only(KEY, 10.0, None) == 10.0
    with pytest.raises(ValueError):
        bd.departing(-0.1)


# The run.


def test_the_run_is_simulator_bound_and_landed_writes_depart_from_the_declared_ones():
    run, strategy = play(3)
    bd.assert_simulator(run.binding)
    assert run.binding.mode == "simulator" and run.binding.real_source is None
    landed = [a for a in run.actuator.answers if a == "landed"]
    assert landed  # the strategy did land adjustments
    assert any(c is not None for c in strategy.chosen)
    # the plant took the declared setting only within the bound: re-run the last landing alone
    plant = world(seed=11, drift=False)
    solo = Run(plant)
    solo.adjust(5.0)
    assert plant.values()[KEY] != 5.0 and abs(plant.values()[KEY] - 5.0) <= 0.25


def test_the_world_drifts_between_rounds_with_no_adjustment_and_the_loss_moves():
    run = Run(world())
    series = []
    for _ in range(3):  # a crew that does nothing but look and measure (before the floor at 0)
        run.interval()
        series.append(run.measure())
    shortfall, wear = zip(*series, strict=True)
    assert list(shortfall) == sorted(shortfall) and len(set(shortfall)) == len(shortfall)  # rising
    assert list(wear) == sorted(wear, reverse=True) and len(set(wear)) == len(wear)  # falling
    j = [potential(s) for s in series]
    assert j[-1] > j[0]  # from below the optimum, drift down only costs: the potential rises
    assert not [
        d for d, _ in run.steps if d.action == "adjust"
    ]  # no adjustment: the drift alone moved it
    still = Run(world(drift=False))
    for _ in range(3):
        still.interval()
    assert still.plant.values()[KEY] == START  # with the drift off the world holds


def test_a_landing_on_a_drifting_step_is_stale_so_the_interval_passes_in_a_read():
    run = Run(world(depart=False))
    run.consider([5.0])
    v = run.adjust(5.0, tick=True)  # the drift reaches the very step that lands
    assert run.actuator.answers[-1] == "stale"
    assert isinstance(v["decide.decision"], Permit)
    assert run.plant.values()[KEY] != 5.0  # nothing was written; only the drift moved the world
    run.adjust(5.0)  # on a quiet step the same landing goes through
    assert run.actuator.answers[-1] == "landed" and run.plant.values()[KEY] == 5.0


def test_inform_only_is_a_staleness_gate_because_the_estimates_reads_enter_the_permit():
    """MAJOR 4: with no rule the landing on a drifting step goes through; under inform only it goes stale."""
    ruled = Run(world(depart=False))
    v = ruled.adjust(5.0, tick=True)
    assert v["decide.decision"].reads["tokens"] == {
        KEY: 1
    }  # the estimate reads the setting's record
    assert ruled.actuator.answers[-1] == "stale"
    bare = tu.tuning()
    bare = replace(
        bare,
        actions=tuple(replace(a, rule=None) if a.name == "adjust" else a for a in bare.actions),
    )
    open_ = Run(world(depart=False), bare)
    v = open_.adjust(5.0, tick=True)
    assert v["decide.decision"].reads["tokens"] == {}  # no rule, no estimate reads
    assert open_.actuator.answers[-1] == "landed"


# The measured loss follows the choice.


def test_the_measured_potential_does_not_rise_when_the_strategy_follows_the_considering_result():
    _, mine = play(ROUNDS, follow=True)
    j = mine.measured
    assert all(b <= a + TOLERANCE for a, b in itertools.pairwise(j)), j
    assert (
        j[-1]
        < potential(
            (
                tu.speed_shortfall({tu.CASE: {"setting": START}}),
                tu.wear({tu.CASE: {"setting": START}}),
            )
        )
        - 0.8
    )
    assert max(j) - min(j) < 1.0 and abs(j[-1] - 7.5) < 0.1  # it settles at the optimum's potential
    assert all(f < 0 for f in mine.forecasts[:1])  # it began by landing what the forecast promised
    assert mine.chosen[0] is not None and mine.chosen[0] > START
    # the drift is visible between rounds: each round reads a setting other than the one the last left
    assert all(r != left for r, left in zip(mine.reads[1:], mine.left, strict=False))
    assert sum(r < left for r, left in zip(mine.reads[1:], mine.left, strict=False)) >= ROUNDS - 3


@pytest.mark.parametrize("seed", range(5))
def test_a_strategy_that_ignores_the_considering_result_does_worse_than_one_that_follows(seed):
    _, mine = play(ROUNDS, follow=True)
    _, control = play(ROUNDS, follow=False, seed=seed)
    assert sum(control.measured) / ROUNDS > sum(mine.measured) / ROUNDS + 0.3
    assert control.chosen != mine.chosen  # the choice differs from the one made with the result
    assert max(b - a for a, b in itertools.pairwise(control.measured)) > TOLERANCE
    assert control.measured[-1] > mine.measured[-1]


def test_the_directional_gate_refuses_a_choice_that_ignores_the_forecast_and_so_holds_the_potential():
    run, control = play(ROUNDS, follow=False, seed=1, gated=True)
    refused = [
        v
        for d, v in run.steps
        if d.action == "adjust" and not isinstance(v["decide.decision"], Permit)
    ]
    assert refused  # the rule refused adjustments whose nu^T Delta was positive
    assert all(r["decide.decision"].refusals[0][0] == "rule check" for r in refused)
    j = control.measured
    ungated = play(ROUNDS, follow=False, seed=1)[1].measured
    assert sum(j) < sum(
        ungated
    )  # the same choices, less loss: the gate stopped the harmful landings


# CL-3 to CL-5 are exercised.


def test_each_cycle_shows_the_order_interval_read_consider_land_measure():
    run, mine = play(4)
    actions = [d.action for d, _ in run.steps]
    cycle = ["inspect", "inspect", "consider", "adjust", A_Y]
    landed = sum(c is not None for c in mine.chosen)
    assert landed >= 2
    i = 0
    for choice in mine.chosen:
        want = cycle if choice is not None else [a for a in cycle if a != "adjust"]
        assert actions[i : i + len(want)] == want
        i += len(want)
    assert i == len(actions)


def test_the_listing_the_operator_reads_is_its_own_the_result_returns_on_reply_and_the_loop_feeds_back(
    monkeypatch,
):
    run, mine = play(5, monkeypatch=monkeypatch)
    steps = run.steps
    # CL-5 and CL-3: listing evaluation ran once per step and the reply carried the actor's own rows
    assert len(run.listings) == len(steps)
    assert all(rows.actor == Who("operator-1", (tu.ROLE,)) for rows in run.listings)
    permitted = [v for _, v in steps if isinstance(v["decide.decision"], Permit)]
    assert len(permitted) == len(steps)
    assert all(v["reply.result"].listing.actor.subject == "operator-1" for v in permitted)
    assert [r.n for r in run.listings] == list(range(len(steps)))  # each at the index of its step
    # CL-4: the considering result came back on reply's processed port, on the permit only
    considered = [i for i in run.replies if i.get("processed") is not None]
    assert len(considered) == sum(d.action == "consider" for d, _ in steps) == 5
    assert all(len(i["processed"].findings) == len(CANDIDATE_STEPS) for i in considered)
    assert sum(getattr(v["reply.result"], "processed", None) is not None for _, v in steps) == 5
    # the landed action and the measurement fed back
    adjusted = sum(c is not None for c in mine.chosen)
    assert (
        run.actuator.answers.count("landed") == adjusted + 5
    )  # the adjustments, and each measurement
    measures = [n for n, (d, _) in enumerate(steps) if d.action == A_Y]
    assert len(measures) == 5 and run.x["held"].y[1] == measures[-1]
    assert run.x["held"].y[0] is not None
    # the next round's listing reflects the new held state: the last measurement, the position, the setting
    before = run.plant.record(KEY)
    run.interval()
    rows = run.listings[-1].rows
    y_row = next(r for r in rows if r.action == A_Y)
    assert y_row.rel["y"] == run.x["held"].y and y_row.rel["y"][1] == measures[-1]
    seen = next(r for r in rows if r.action == "inspect").rel["setting"]
    assert (
        seen.value,
        seen.token,
    ) == before  # the setting the landing left, as the sensor reads it
    assert (
        run.listings[-1].n == len(steps) - 1 and run.x["held"].sigma[tu.CASE].stage == "adjusting"
    )


def test_the_considering_result_names_each_alternative_and_equals_the_formula():
    run = Run(world(depart=False, drift=False))
    findings = run.consider([4.0, 5.0, 8.0])
    for f in findings:
        s = f.act.params["setting"]
        now = {tu.CASE: {"setting": START}}
        then = {tu.CASE: {"setting": s}}
        want = (
            tu.speed_shortfall(then) - tu.speed_shortfall(now),
            tu.wear(then) - tu.wear(now),
        )
        assert f.value.delta == pytest.approx(want)
        assert f.ruling.status == "permit"  # inform only: the rule reads Delta and permits
    best = min(findings, key=forecast)
    assert best.act.params["setting"] == 5.0 and forecast(best) < 0  # J(5) = 5 + 2.5 is least
    assert run.plant.values()[KEY] == START  # considering writes nothing to the world
    assert run.x["held"].y is None  # and no processor result is written as a measurement (I-1)
