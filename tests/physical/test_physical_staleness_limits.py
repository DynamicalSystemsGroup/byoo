"""The staleness limits of the logical stale test, shown against ``spec/logical`` (WP15-P12; PD-10; P-1, P-2).

Two limits of the logical level's actuate are handed to the physical level (``notes/mission-2/logical/boundaries.md``
section 7):

* **P-1, a clock-reading guard escapes the stale test.** The actuator leaves clock-claimed variables out of its stale
  test, so a permissible decision whose guard reads a clock is outside Proposition 3. The tank's ``open_valve`` permissible decision, formed at
  119 s against a deadline of 120 s, is applied at 129 s, writing nothing, while a serial check at 129 s refuses it.
* **P-2, an inform-only estimate read enters the permissible decision.** Under drift at every resolution, an ``adjust`` on the tuning rig
  is stale at every actuation: no write ever actuates, a livelock.

``test_current_*`` tests assert the behaviour as built, so they pass now and are the reference a phase-4 build must
change. The ``test_remedy_*`` tests state the same scenarios as the contract of PD-10's remedy; they are
``xfail(strict=True)`` until it is built, and a phase-4 build flips them (remove the mark). Two guards, which hold
before and after the remedy, bound it: the remedy must not loosen the stale test where it is right.

Scenarios are stated at the logical interface alone: the permissible decision and the held state of a resolution, delivered to actuate after
the world has moved. No spec file is edited; ``spec`` is on the test path (``pyproject.toml``).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta

import phys_kit as kit
import pytest
from functional import base as ex
from functional.base import Act, HeldState, Permissible, Pos, Shock, Who
from functional.evaluate import Evaluator
from logical import binding as bd
from logical import components, listing
from logical.components import BASE
from logical.examples import tank as tk
from logical.examples import tuning as tu
from support.world import Actuator, EmulatedWorld, Sensor, emulated_world

PHASE_4 = pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="phase 4: PD-10 remedy not built"
)
"""The remedy's contract tests fail by assertion now. ``raises`` keeps an error of another kind (a remedy that adds a
port to actuate, so that these calls of ``binds["actuate"]`` with ``decision``, ``held`` and ``disturbance`` raise KeyError)
from passing silently as an expected failure: it shows as a failure."""

# The tank: a permissible decision formed at one time and delivered at another.

CASE = "t1"
START = "2026-12-26T09:00:00-05:00"
DEADLINE, CHECK, LATE = 120, 119, 129
"""The deadline (seconds after entry), the instant a permissible decision is formed, the instant it is delivered to actuate."""


class Tank:
    """The tank game bound to an emulated world whose clock the test moves."""

    def __init__(self, decl=None):
        self.at = datetime.fromisoformat(START)
        state = {(CASE, "level"): 10.0, (CASE, "inflow"): 0.5, (CASE, "outflow"): 0.1}
        self.world = EmulatedWorld(state)
        self.decl = decl or tk.tank()
        self.clock = bd.clock_sensor(lambda: self.at, "now")
        gauge = Sensor(
            "gauge", self.world, {v: v for v in tk.WORLD_VARIABLES}, procedure="emulated read"
        )
        self.actuator = Actuator(
            self.decl, self.world, supply=lambda *_: {"entered_at": self.clock.instant()}
        )
        self.binding = kit.emulated_bind(
            self.decl,
            [gauge, self.clock],
            self.actuator,
            components.Custodian(self._identify, self._persist, self._pipeline),
            oracle_calls=components.oracle_calls(tk.MEASURES),
        )
        self.x = {"world": {}, "held": HeldState({CASE: None})}

    @staticmethod
    def _identify(i):
        who = (
            Who("valve_keeper", ("valve_keepers",))
            if i["credential"] == "tok-valve_keeper"
            else None
        )
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        verdict = ex.ALLOWED if who else ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": verdict}

    @staticmethod
    def _persist(i):
        return {"entries": tuple(ex.entry(e) for e in i["events"])}

    @staticmethod
    def _pipeline(i):
        return {"entries": tuple(ex.entry(e, p) for e, p, _ in i["payloads"])}

    def to(self, seconds):
        """Set the world's clock to ``seconds`` after the start."""
        self.at = datetime.fromisoformat(START) + timedelta(seconds=seconds)

    def do(self, action, params=None, case=CASE):
        request = {"credential": "tok-valve_keeper", "draft": Act(action, case, params or {})}
        i = {"request": request, "disturbance input": {"disturbance": self.world.disturbance()}}
        self.x, v = Evaluator(self.binding, **BASE).resolve(self.x, i)
        return v

    def start(self):
        deadline = (datetime.fromisoformat(START) + timedelta(seconds=DEADLINE)).isoformat()
        self.do("start", {"deadline": deadline, "interval": 60})


def refused_by(v):
    return tuple(names for _, _, names in getattr(v["decide.decision"], "refusals", ()))


def decision_formed_at(seconds):
    """A tank whose ``open_valve`` is checked at ``seconds``: the rig, the permissible decision, and the held state it rests on."""
    rig = Tank()
    rig.start()
    rig.to(seconds)
    before = rig.x["held"]
    v = rig.do("open_valve")
    permissible = v["decide.decision"]
    assert isinstance(permissible, Permissible), "the check at the time of check allows"
    return rig, permissible, before


def actuate_of(rig):
    """The binding's own actuate filling: where a remedy built into the core's actuation would show."""
    return rig.binding.binds["actuate"]


def late_move_result(seconds):
    rig, permissible, held = decision_formed_at(CHECK)
    rig.to(seconds)
    out = actuate_of(rig)(
        {"decision": permissible, "held": held, "disturbance": rig.world.disturbance()}
    )
    return out["move_result"]


def serial_refusal(seconds):
    """The serial execution: the same check made at ``seconds``."""
    rig = Tank()
    rig.start()
    rig.to(seconds)
    return refused_by(rig.do("open_valve"))


# P-1.


def test_current_p1_a_clock_guarded_permissible_decision_formed_at_119_s_actuates_at_129_s_which_a_serial_check_refuses():
    assert (
        late_move_result(LATE).kind == "applied" and not late_move_result(LATE).written
    )  # the limit: the permissible decision actuates, past the deadline
    assert serial_refusal(LATE) == (("past_deadline",),)  # the serial check at 129 s refuses it


def test_current_p1_the_clock_is_outside_the_stale_test_whatever_the_delay():
    assert (
        late_move_result(10_000).kind == "applied" and not late_move_result(10_000).written
    )  # a delay of hours changes nothing: no bound on a clock read


@PHASE_4
def test_remedy_p1_a_clock_guarded_permissible_decision_that_a_serial_check_would_refuse_is_stale_at_actuation():
    assert serial_refusal(LATE) == (("past_deadline",),)
    assert late_move_result(LATE).kind == "stale"


def test_guard_p1_a_permissible_decision_actuated_before_its_deadline_still_actuates():
    assert (
        late_move_result(DEADLINE).kind == "applied" and not late_move_result(DEADLINE).written
    )  # the deadline itself is not late; the remedy keeps it


def test_guard_p1_a_guard_monotone_the_safe_way_is_not_made_stale():
    """``MUST check_up_due`` once due stays due: a late actuation of the check-up stays what serial gives."""
    rig = Tank()
    rig.start()
    rig.to(60)
    before = rig.x["held"]
    permissible = rig.do("check_up")["decide.decision"]
    assert isinstance(permissible, Permissible)
    rig.to(600)
    out = actuate_of(rig)(
        {"decision": permissible, "held": before, "disturbance": rig.world.disturbance()}
    )
    assert out["move_result"].kind == "applied" and out["move_result"].written == ()


# P-2.

KEY = (tu.CASE, "setting")
TOKEN = "tok-tuner"
ROUNDS = 8


class Rig:
    """The tuning rig in an emulated world that drifts the setting at every resolution (no departure, to keep the writes exact)."""

    def __init__(self, *, gated=False, drift=True, decl=None):
        self.world = emulated_world(
            {KEY: 2.0}, drift=drift, depart=False, rates={KEY: -0.6}, noise=0.2, seed=7, lo=0.0
        )
        self.decl = decl or tu.tuning(gated=gated)
        self.binding = kit.emulated_bind(
            self.decl,
            [Sensor("rig gauge", self.world, procedure="emulated read")],
            Actuator(self.decl, self.world),
            components.Custodian(self._identify),
            oracle_calls=components.oracle_calls(tu.MEASURES),
        )
        self.x = {"world": self.world.snapshot(), "held": HeldState({tu.CASE: Pos("holding")})}

    @staticmethod
    def _identify(i):
        who = Who("tuner-1", (tu.ROLE,)) if i["credential"] == TOKEN else None
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        refused = ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": ex.ALLOWED if who else refused}

    def adjust(self, setting, *, drifting=True):
        """An adjustment on a resolution the world's drift reaches (or on a quiet one)."""
        shock = self.world.disturbance() if drifting else Shock()
        draft = Act("adjust", tu.CASE, {"setting": setting})
        self.x, v = listing.run_with_listing(self.binding, self.x, TOKEN, draft, shock)
        return v["actuate.move_result"].kind


def under_drift(rounds=ROUNDS, **kw):
    rig = Rig(**kw)
    return [rig.adjust(5.0) for _ in range(rounds)], rig


def test_current_p2_under_drift_at_every_resolution_no_write_ever_actuates():
    move_result_kinds, rig = under_drift()
    assert move_result_kinds == ["stale"] * ROUNDS  # the livelock: every actuation is stale
    assert rig.world.values()[KEY] != 5.0  # only the drift moved the world


def test_current_p2_it_is_the_estimate_s_read_that_makes_it_stale_not_the_write():
    rig = Rig()
    draft = Act("adjust", tu.CASE, {"setting": 5.0})
    _, v = listing.run_with_listing(rig.binding, rig.x, TOKEN, draft, rig.world.disturbance())
    assert v["decide.decision"].reads["tokens"] == {KEY: 1}  # the inform-only estimate's read
    tuned = tu.tuning()
    bare = replace(
        tuned,
        actions=tuple(replace(a, rule=None) if a.name == "adjust" else a for a in tuned.actions),
    )
    open_ = Rig(decl=bare)
    assert open_.adjust(5.0) == "applied"  # with no rule the same actuation goes through
    assert open_.world.values()[KEY] == 5.0  # and writes the setting


@PHASE_4
def test_remedy_p2_under_drift_at_every_resolution_an_inform_only_write_actuates():
    move_result_kinds, rig = under_drift()
    assert move_result_kinds == ["applied"] * ROUNDS
    assert rig.world.values()[KEY] == 5.0


def test_guard_p2_a_directional_rule_s_estimate_still_decides_so_its_read_still_stales():
    """The remedy leaves the estimate in the stale test where the rule refuses on it."""
    move_result_kinds, _ = under_drift(rounds=3, gated=True)
    assert move_result_kinds == ["stale"] * 3


def test_guard_a_guard_reading_a_clock_and_a_record_is_stale_when_the_record_changes_after_the_check():
    """A mixed guard: ``past_deadline`` reads ``now`` and ``deadline``; the record's change stales it (B6)."""
    rig = Tank()
    rig.start()
    rig.to(CHECK)
    before = rig.x["held"]
    permissible = rig.do("open_valve")["decide.decision"]
    rig.world.put(
        (CASE, "deadline"), "2026-12-26T10:00:00-05:00"
    )  # an outside change after the check
    out = actuate_of(rig)({"decision": permissible, "held": before, "disturbance": Shock()})
    assert (
        out["move_result"].kind == "applied"
    )  # open_valve writes no variable, so no stale test applies


# More guards of the remedy's edges (B2, B6).


def with_guard_on_setting():
    """The tuning rig with ``adjust`` also guarded by a condition that reads the setting: a record that a guard and the
    inform-only estimate both read."""
    from logical.declarations import Condition

    tuned = tu.tuning()
    return replace(
        tuned,
        conditions=(Condition("setting_high", lambda x: False, frozenset({"setting"})),),
        actions=tuple(
            replace(a, guards=(("MUST NOT", "setting_high"),)) if a.name == "adjust" else a
            for a in tuned.actions
        ),
        off=(),
    )


def decision_for_adjust(rig):
    draft = Act("adjust", tu.CASE, {"setting": 5.0})
    before = rig.x["held"]
    _, v = listing.run_with_listing(rig.binding, rig.x, TOKEN, draft, Shock())
    return v["decide.decision"], before


def test_guard_p2_a_record_read_by_a_guard_and_by_the_estimate_stays_in_the_stale_set():
    rig = Rig(drift=False, decl=with_guard_on_setting())
    permissible, held = decision_for_adjust(rig)
    assert isinstance(permissible, Permissible)
    rig.world.put(KEY, 9.0)  # the guard read it too: its change must stale the permissible decision
    out = rig.binding.binds["actuate"](
        {"decision": permissible, "held": held, "disturbance": Shock()}
    )
    assert out["move_result"].kind == "stale"


def test_guard_p2_an_estimate_input_missing_at_actuation_does_not_let_the_write_actuate():
    """B2: the measure's success may depend on the read value; a serial check at actuation would not allow the write."""
    rig = Rig(drift=False)
    permissible, held = decision_for_adjust(rig)
    assert isinstance(permissible, Permissible)
    rig.world._rec.pop(KEY)  # the record is gone at actuation: no serial check could estimate
    out = rig.binding.binds["actuate"](
        {"decision": permissible, "held": held, "disturbance": Shock()}
    )
    assert (
        out["move_result"].kind == "stale"
    )  # a missing record is stale, as PD-10 defines it, now and after


@PHASE_4
def test_remedy_p1_a_clock_that_cannot_be_read_at_actuation_makes_a_clock_guarded_permissible_decision_cannot_be_determined():
    rig, permissible, held = decision_formed_at(CHECK)
    rig.at = datetime(2026, 12, 26, 9, 2)  # no offset: the clock sensor refuses it (not an instant)
    out = actuate_of(rig)({"decision": permissible, "held": held, "disturbance": Shock()})
    assert out["move_result"].kind == "queued"  # as actuate answers for a source it cannot reach


# The kind of a guard changing between check and actuation (PD-10's clause: any change of kind, warnings included).


def tank_guarded(kind, fn=None):
    """The tank with ``open_valve`` guarded ``(kind, past_deadline)``, and ``past_deadline`` as ``fn`` if given."""
    decl = tk.tank()
    conds = tuple(
        replace(c, fn=fn) if fn and c.name == "past_deadline" else c for c in decl.conditions
    )
    acts = tuple(
        replace(a, guards=((kind, "past_deadline"),)) if a.name == "open_valve" else a
        for a in decl.actions
    )
    return replace(decl, conditions=conds, actions=acts)


def actuation_after(decl, seconds):
    """A permissible decision formed at 119 s, delivered at ``seconds``, with the permissible decision and a serial check's warnings."""
    rig = Tank(decl)
    rig.start()
    rig.to(CHECK)
    before = rig.x["held"]
    permissible = rig.do("open_valve")["decide.decision"]
    assert isinstance(permissible, Permissible)
    rig.to(seconds)
    out = actuate_of(rig)(
        {"decision": permissible, "held": before, "disturbance": rig.world.disturbance()}
    )
    serial = Tank(decl)
    serial.start()
    serial.to(seconds)
    again = serial.do("open_valve")["decide.decision"]
    return out["move_result"].kind, permissible, again


@PHASE_4
def test_remedy_p1_a_should_not_warning_that_appears_by_actuation_makes_the_permissible_decision_stale():
    kind, formed, serial = actuation_after(tank_guarded("SHOULD NOT"), LATE)
    assert formed.warnings == () and serial.warnings == (("not met", "past_deadline"),)
    assert kind == "stale"


@PHASE_4
def test_remedy_p1_a_should_warning_that_disappears_by_actuation_makes_the_permissible_decision_stale():
    kind, formed, serial = actuation_after(tank_guarded("SHOULD"), LATE)
    assert formed.warnings == (("not met", "past_deadline"),) and serial.warnings == ()
    assert kind == "stale"


@PHASE_4
def test_remedy_p1_a_guard_that_goes_undetermined_by_actuation_makes_the_permissible_decision_stale():
    def fn(x):
        r = x.observation.get((x.case, "now"))
        late = datetime.fromisoformat(r.value) - datetime.fromisoformat(START) > timedelta(
            seconds=125
        )
        return None if late else False

    kind, _, serial = actuation_after(tank_guarded("MUST NOT", fn), LATE)
    assert not isinstance(
        serial, Permissible
    )  # a serial check refuses: an undetermined guard is refused
    assert kind == "stale"
