"""The crew in the loop (WP14d-U12, R-16, T-17; D-4's drifting, departing emulated world).

A scripted tuner strategy runs over a run of the tuning rig bound to the emulated world (``logical.examples.tuning``): a game
with re-entry and no terminal stage, two conflicting metrics, and an emulated world that drifts and departs from
declared writes. Each round the strategy

1. lets an interval pass (a read that carries the world's drift),
2. reads: its listing, which is its listed variables' values (CL-5, CL-3),
3. considers several alternative adjustments: the expected-metric execute, whose result returns on reply (W-54, CL-4),
4. chooses the one whose forecast nu^T Delta is least, and actuates it as a write,
5. measures: ``a_y`` writes y, the metric after the actuation.

The measured potential J = nu^T L follows the choice: it does not rise over the rounds for the strategy that follows
the considering result, and it does for a control that considers and then chooses at random, with a fixed seed.

Drift moves a record between a resolution's observation and its actuation, so a permissible decision that relied on it goes stale (spec 4.2).
The interval therefore passes in a read, whose permissible decision relies on no record; a test shows the actuation that does not.
Drift acts between rounds in this run, never on the actuation's own resolution: an inform-only rule's estimate reads enter the
permissible decision (spec 4.9, DEP-11), so ``adjust`` relies on the setting's record, and a world that drifts that record at every
index would stale every actuation, a livelock of the actuator path. The physical level owns that remedy (an acceptable range
for staleness in continuous variables, or estimate reads kept out of the stale test for inform-only).
"""

from __future__ import annotations

import itertools
import random
from dataclasses import dataclass, field, replace
from pathlib import Path

import pytest
from functional import base as ex
from functional.base import ALLOWED, Act, HeldState, Permissible, Pos, Who
from logical import components, listing
from logical.declarations import A_Y
from logical.examples import tuning as tu
from logical.slots import fills_only_slots
from support.harness import emulated_bind
from support.world import Actuator, Sensor, emulated_world

SOURCE = Path(tu.__file__)
KEY = (tu.CASE, "setting")
TOKEN = "tok-tuner"
START = 2.0
DRIFT = -0.6
CANDIDATE_INCREMENTS = (-2.0, -1.0, -0.5, 0.5, 1.0, 2.0)
ACCEPTABLE_RANGE = 0.05
"""How far a round's measured J may exceed the last round's: the departure's bound (5%) at the optimum, and the drift."""


@dataclass
class Rig:
    """The rig: its credential check, a custodian's slot. The game is :mod:`logical.examples.tuning`'s."""

    def identify(self, i):
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = Who("tuner-1", (tu.ROLE,)) if i["credential"] == TOKEN else None
        refused = ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": ALLOWED if who else refused}


def world(*, drift=True, depart=True, seed=7, state=None):
    return emulated_world(
        {KEY: START} if state is None else state,
        drift=drift,
        depart=depart,
        rates={KEY: DRIFT},
        noise=0.2,
        fraction=0.05,
        seed=seed,
        lo=0.0,
    )


def potential(metrics):
    return sum(n * v for n, v in zip(tu.NU, metrics, strict=True))


class Run:
    """One run over the emulated world: the state, the resolutions taken, and what each of CL-3 to CL-5 carried."""

    def __init__(self, world, decl=None, monkeypatch=None):
        self.world = world
        self.decl = decl or tu.tuning()
        self.actuator = Actuator(self.decl, world)
        self.move_result_kinds = []
        self.binding = emulated_bind(
            self.decl,
            [Sensor("rig gauge", world, procedure="emulated read")],
            self.actuator,
            components.Custodian(Rig().identify),
            oracle_calls=components.oracle_calls(tu.MEASURES),
        )
        self.x = {"world": world.snapshot(), "held": HeldState({tu.CASE: Pos("holding")})}
        self.resolutions, self.listings, self.replies, self.processed = [], [], [], []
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

    def resolve(self, action, params=None, case=tu.CASE, *, tick=False, outside=None):
        """One resolution of the loop with the tuner's credential; ``tick`` lets the world's drift reach it."""
        shock = self.world.disturbance(outside=outside) if tick else ex.Shock()
        draft = Act(action, case, params or {})
        self.x, v = listing.run_with_listing(self.binding, self.x, TOKEN, draft, shock)
        self.resolutions.append((draft, v))
        out = v["actuate.move_result"]
        self.move_result_kinds.append(
            out and out.kind
        )  # the kinds are actuate's move results, read off the resolution's port
        return v

    # the tuner's listing

    def interval(self):
        """Time passes: a read carries the world's drift (the permissible decision of a read relies on no record)."""
        return self.resolve("inspect", tick=True)

    def read_setting(self):
        """The setting among the listed variables: the ``inspect`` row of the listing the reply returns."""
        v = self.resolve("inspect")
        row = next(r for r in v["reply.result"].listing.rows if r.action == "inspect")
        return row.rel["setting"].value

    def consider(self, settings):
        v = self.resolve(
            "consider",
            {"candidates": tuple(Act("adjust", tu.CASE, {"setting": s}) for s in settings)},
            case=None,
        )
        assert isinstance(v["decide.decision"], Permissible)
        return v["reply.result"].processed.answers

    def adjust(self, setting, *, tick=False):
        return self.resolve("adjust", {"setting": setting}, tick=tick)

    def take_reading(self):
        v = self.resolve(A_Y, case=None)
        assert isinstance(v["decide.decision"], Permissible)
        return v["decide.decision"].metrics.values


def forecast(answer):
    """nu^T Delta of a considered alternative."""
    return sum(n * d for n, d in zip(tu.NU, answer.value.delta, strict=True))


@dataclass
class Strategy:
    """A scripted tuner strategy: round after round, read, consider, choose, actuate, measure."""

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
        settings = [max(0.0, setting + d) for d in CANDIDATE_INCREMENTS]
        answers = run.consider(settings)
        if self.follow:
            best = min(answers, key=forecast)  # (c) choose by the result
            choice = best.act.params["setting"] if forecast(best) < 0 else None
            self.forecasts.append(forecast(best))
        else:  # the control considers, and then chooses at random
            choice = self.rng.choice(settings)
        self.chosen.append(choice)
        if choice is not None:
            run.adjust(choice)  # (d) actuate
        self.measured.append(potential(run.take_reading()))  # (e) the metric after it
        self.left.append(run.world.values()[KEY])


def play(rounds, *, follow=True, seed=0, world_seed=7, gated=False, monkeypatch=None, **kw):
    run = Run(world(seed=world_seed, **kw), tu.tuning(gated=gated), monkeypatch)
    strategy = Strategy(follow, seed)
    for _ in range(rounds):
        strategy.round(run)
    return run, strategy


ROUNDS = 12

# The game and the world.


def test_the_tuning_game_fills_only_slots_and_has_re_entry_and_conflicting_metrics():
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
    # the metrics conflict: a higher setting lowers one and raises the other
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


# The run.


def test_the_run_is_bound_over_the_emulated_world_and_actuated_writes_depart_from_the_declared_ones():
    run, strategy = play(3)
    written = [m for _, v in run.resolutions if (m := v["actuate.move_result"]) and m.written]
    assert written  # the strategy did write adjustments
    assert any(c is not None for c in strategy.chosen)
    # the emulated world took the declared setting only within the bound: re-run the last actuation alone
    emulated = world(seed=11, drift=False)
    solo = Run(emulated)
    solo.adjust(5.0)
    assert emulated.values()[KEY] != 5.0 and abs(emulated.values()[KEY] - 5.0) <= 0.25


def test_the_world_drifts_between_rounds_with_no_adjustment_and_the_metric_moves():
    run = Run(world())
    series = []
    for _ in range(3):  # a crew that does nothing but look and measure (before the floor at 0)
        run.interval()
        series.append(run.take_reading())
    shortfall, wear = zip(*series, strict=True)
    assert list(shortfall) == sorted(shortfall) and len(set(shortfall)) == len(shortfall)  # rising
    assert list(wear) == sorted(wear, reverse=True) and len(set(wear)) == len(wear)  # falling
    j = [potential(s) for s in series]
    assert j[-1] > j[0]  # from below the optimum, drift down only costs: the potential rises
    assert not [
        d for d, _ in run.resolutions if d.action == "adjust"
    ]  # no adjustment: the drift alone moved it
    still = Run(world(drift=False))
    for _ in range(3):
        still.interval()
    assert still.world.values()[KEY] == START  # with the drift off the world holds


def test_an_actuation_on_a_drifting_resolution_is_stale_so_the_interval_passes_in_a_read():
    run = Run(world(depart=False))
    run.consider([5.0])
    v = run.adjust(5.0, tick=True)  # the drift reaches the very resolution that actuates
    assert run.move_result_kinds[-1] == "stale"
    assert isinstance(v["decide.decision"], Permissible)
    assert run.world.values()[KEY] != 5.0  # nothing was written; only the drift moved the world
    run.adjust(5.0)  # on a quiet resolution the same actuation goes through
    assert run.move_result_kinds[-1] == "applied" and run.world.values()[KEY] == 5.0


def test_inform_only_is_a_staleness_gate_because_the_estimates_reads_enter_the_permissible_decision():
    """MAJOR 4: with no rule the actuation on a drifting resolution goes through; under inform only it goes stale."""
    ruled = Run(world(depart=False))
    v = ruled.adjust(5.0, tick=True)
    assert v["decide.decision"].reads["tokens"] == {
        KEY: 1
    }  # the estimate reads the setting's record
    assert ruled.move_result_kinds[-1] == "stale"
    bare = tu.tuning()
    bare = replace(
        bare,
        actions=tuple(replace(a, rule=None) if a.name == "adjust" else a for a in bare.actions),
    )
    open_ = Run(world(depart=False), bare)
    v = open_.adjust(5.0, tick=True)
    assert v["decide.decision"].reads["tokens"] == {}  # no rule, no estimate reads
    assert open_.move_result_kinds[-1] == "applied"
    assert open_.resolutions[-1][1]["actuate.move_result"].written


# The measured metric follows the choice.


def test_the_measured_potential_does_not_rise_when_the_strategy_follows_the_considering_result():
    _, mine = play(ROUNDS, follow=True)
    j = mine.measured
    assert all(b <= a + ACCEPTABLE_RANGE for a, b in itertools.pairwise(j)), j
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
    assert all(
        f < 0 for f in mine.forecasts[:1]
    )  # it began by actuating what the forecast promised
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
    assert max(b - a for a, b in itertools.pairwise(control.measured)) > ACCEPTABLE_RANGE
    assert control.measured[-1] > mine.measured[-1]


def test_the_directional_gate_refuses_a_choice_that_ignores_the_forecast_and_so_holds_the_potential():
    run, control = play(ROUNDS, follow=False, seed=1, gated=True)
    refused = [
        v
        for d, v in run.resolutions
        if d.action == "adjust" and not isinstance(v["decide.decision"], Permissible)
    ]
    assert refused  # the rule refused adjustments whose nu^T Delta was positive
    assert all(r["decide.decision"].refusals[0][0] == "rule check" for r in refused)
    j = control.measured
    ungated = play(ROUNDS, follow=False, seed=1)[1].measured
    assert sum(j) < sum(
        ungated
    )  # the same choices, a lower metric: the gate stopped the harmful actuations


# CL-3 to CL-5 are exercised.


def test_each_cycle_shows_the_order_interval_read_consider_actuate_measure():
    run, mine = play(4)
    actions = [d.action for d, _ in run.resolutions]
    cycle = ["inspect", "inspect", "consider", "adjust", A_Y]
    actuated = sum(c is not None for c in mine.chosen)
    assert actuated >= 2
    i = 0
    for choice in mine.chosen:
        want = cycle if choice is not None else [a for a in cycle if a != "adjust"]
        assert actions[i : i + len(want)] == want
        i += len(want)
    assert i == len(actions)


def test_the_listing_the_tuner_reads_is_its_own_the_result_returns_on_reply_and_the_loop_feeds_back(
    monkeypatch,
):
    run, mine = play(5, monkeypatch=monkeypatch)
    resolutions = run.resolutions
    # CL-5 and CL-3: listing evaluation ran once per resolution and the reply carried the actor's own rows
    assert len(run.listings) == len(resolutions)
    assert all(rows.actor == Who("tuner-1", (tu.ROLE,)) for rows in run.listings)
    permissible_resolutions = [
        v for _, v in resolutions if isinstance(v["decide.decision"], Permissible)
    ]
    assert len(permissible_resolutions) == len(resolutions)
    assert all(
        v["reply.result"].listing.actor.subject == "tuner-1" for v in permissible_resolutions
    )
    assert [r.n for r in run.listings] == list(
        range(len(resolutions))
    )  # each at the index of its resolution
    # CL-4: the considering result came back on reply's processed port, on the permissible decision only
    considered = [i for i in run.replies if i.get("processed") is not None]
    assert len(considered) == sum(d.action == "consider" for d, _ in resolutions) == 5
    assert all(len(i["processed"].answers) == len(CANDIDATE_INCREMENTS) for i in considered)
    assert (
        sum(getattr(v["reply.result"], "processed", None) is not None for _, v in resolutions) == 5
    )
    # the adjusting action and the assessment fed back
    adjusted = sum(c is not None for c in mine.chosen)
    results = [(d, v["actuate.move_result"]) for d, v in resolutions]
    assert all(m.kind == "applied" for _, m in results)
    assert (
        sum(bool(m.written) or d.action == A_Y for d, m in results) == adjusted + 5
    )  # the adjustments, and each assessment, are what the moves wrote or measured
    take_reading_indexes = [n for n, (d, _) in enumerate(resolutions) if d.action == A_Y]
    assert len(take_reading_indexes) == 5 and run.x["held"].y[1] == take_reading_indexes[-1]
    assert run.x["held"].y[0] is not None
    # the next round's listing reflects the new held state: the last assessment, the position, the setting
    before = run.world.record(KEY)
    run.interval()
    rows = run.listings[-1].rows
    y_row = next(r for r in rows if r.action == A_Y)
    assert y_row.rel["y"] == run.x["held"].y and y_row.rel["y"][1] == take_reading_indexes[-1]
    seen = next(r for r in rows if r.action == "inspect").rel["setting"]
    assert (
        seen.value,
        seen.token,
    ) == before  # the setting the actuation left, as the sensor reads it
    assert (
        run.listings[-1].n == len(resolutions) - 1
        and run.x["held"].sigma[tu.CASE].stage == "adjusting"
    )


def test_the_considering_result_names_each_alternative_and_equals_the_formula():
    run = Run(world(depart=False, drift=False))
    answers = run.consider([4.0, 5.0, 8.0])
    for answer in answers:
        s = answer.act.params["setting"]
        now = {tu.CASE: {"setting": START}}
        then = {tu.CASE: {"setting": s}}
        want = (
            tu.speed_shortfall(then) - tu.speed_shortfall(now),
            tu.wear(then) - tu.wear(now),
        )
        assert answer.value.delta == pytest.approx(want)
        assert answer.ruling.status == "allowed"  # inform only: the rule reads Delta and allows
    best = min(answers, key=forecast)
    assert best.act.params["setting"] == 5.0 and forecast(best) < 0  # J(5) = 5 + 2.5 is least
    assert run.world.values()[KEY] == START  # considering writes nothing to the world
    assert run.x["held"].y is None  # and no oracle result is written as an assessment (I-1)
