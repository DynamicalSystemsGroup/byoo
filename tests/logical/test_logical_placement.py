"""R-18 on the placement guide (D-11, LR-44): each common rule is a game that fills only its slots.

Each common rule of ``notes/mission-2/logical/placement.md`` is a game of ``logical.examples.placement`` built from
declarations alone (GameDeclaration: actions, grants, conditions, metrics, log rules, event kinds), bound to the emulated
world (:class:`~support.world.EmulatedWorld`, sensors, an actuator), and run through the board to show what the
rule does. The guide's code blocks are the source of those games, and its table is checked against what each
game declares. Person-level separation of duty is listed with its reason.
"""

from __future__ import annotations

import inspect
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest
from functional import base as ex
from functional.base import ALLOWED, Act, HeldState, Permissible, Pos, Who
from functional.evaluate import Evaluator
from logical import binding as bd
from logical import components
from logical.components import BASE
from logical.examples import placement as px
from logical.slots import fills_only_slots
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "notes/mission-2/logical/placement.md"
CONCEPTUAL = ROOT / "notes/mission-2/functional/conceptual.md"

# The rig: an authority, a store for the ledger pipeline and an emulated world, in memory.


class Rig:
    """A game bound over the emulated world: people with claims and optional measures, supply, sensors."""

    def __init__(self, decl, state, stage, people, *, measures=(), supply=None, sensors=None):
        self.decl, self.world, self.stores = decl, EmulatedWorld(state), {}
        self.claims = {f"tok-{n}": Who(n, tuple(c)) for n, c in people.items()}
        sensing = (
            sensors(self.world)
            if sensors
            else [Sensor("world", self.world, procedure="emulated read")]
        )
        act = Actuator(decl, self.world, supply=supply)
        pipe = self.pipeline if decl.ledger is not None else None
        self.stamper = bd.Stamper(bd.clock_sensor(lambda: datetime(2026, 12, 26, 9, tzinfo=UTC)))
        custodian = components.Custodian(self.identify, pipe)
        custodian = self.stamper.custodian(custodian) if pipe else custodian
        oracle_calls = components.oracle_calls(tuple(measures)) if decl.metric else None
        self.binding = emulated_bind(decl, sensing, act, custodian, oracle_calls=oracle_calls)
        self.ev = Evaluator(self.binding, **BASE)
        self.x = {"world": self.world.snapshot(), "held": HeldState({"c1": Pos(stage)})}

    def identify(self, i):
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = self.claims.get(i["credential"])
        verdict = ALLOWED if who else ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": verdict}

    def pipeline(self, i):
        out = []
        for e, payload, stores in i["payloads"]:
            out.append(z := ex.entry(e, payload))
            for s in stores:
                self.stores.setdefault(s, []).append(z)
        return {"entries": tuple(out)}

    def resolve(self, who, action, case="c1", params=None, outside=None):
        """One resolution; returns the decision as ``"permissible"`` or its refusals, and the actuation's kind."""
        req = {"credential": f"tok-{who}", "draft": Act(action, case, params or {})}
        shock = self.world.disturbance(outside)
        inputs = {
            "request": req,
            "disturbance input": {"disturbance": shock},
            "receipt input": {"receipts": ()},
        }
        self.x, v = self.ev.resolve(self.x, inputs)
        d, move_result = v["decide.decision"], v["actuate.move_result"]
        refusals = () if isinstance(d, Permissible) else d.refusals
        verdict = (
            "permissible"
            if isinstance(d, Permissible)
            else tuple((check, kind) for check, kinds, _ in refusals for kind in kinds)
        )
        self.written = move_result.written if move_result else None  # what the move wrote
        return verdict, move_result and move_result.kind

    @property
    def stage(self):
        return self.x["held"].sigma["c1"].stage

    def value(self, var):
        return self.world.values()[("c1", var)]


def total(cases):
    """The rig's measure: the first bound variable's value, summed over the held cases."""
    return sum(next(iter(v.values())) for v in cases.values())


ROLE = ("role check", "not permissible to the role")
GUARD = ("state check", "not admissible")
UNDECIDED = ("state check", "cannot be determined")
NOT_AFFORDED = ("state check", "not afforded")
APPLIED = ("permissible", "applied")

# Who verifies and who validates.


@pytest.mark.parametrize("validator", ["human", "agent"])
def test_machines_verify_by_a_guard_and_validate_is_granted_to_the_game_s_choice(validator):
    people = {"hal": ["people"], "bot": ["bots"]}
    rig = Rig(px.verification(validator), {("c1", "body"): ""}, "prepared", people)
    assert GUARD in rig.resolve("bot", "verify")[0]  # the machine's check refuses an empty body
    rig.world.put(("c1", "body"), "text")
    assert ROLE in rig.resolve("hal", "verify")[0]  # a person is not granted verify
    assert rig.resolve("bot", "verify") == APPLIED and rig.written == () and rig.stage == "verified"
    ok, no = ("hal", "bot") if validator == "human" else ("bot", "hal")
    assert ROLE in rig.resolve(no, "validate")[0]
    assert rig.resolve(ok, "validate") == APPLIED and rig.written == () and rig.stage == "validated"


def test_the_two_validation_games_differ_in_the_one_grant_alone():
    human, agent = px.verification("human"), px.verification("agent")
    assert human.roles.grants ^ agent.roles.grants == {
        ("human", "validate", "*"),
        ("agent", "validate", "*"),
    }
    assert human.actions == agent.actions and human.conditions == agent.conditions


# Separation of concerns and four eyes, between roles.


def test_separation_of_concerns_each_role_holds_the_action_of_its_own_stage_alone():
    decl = px.concerns()
    held = {r: {(n, s) for g, n, s in decl.roles.grants if g == r} for r, _, _ in decl.roles.grants}
    assert held == {
        "writer": {("draft", "drafting")},
        "editor": {("review", "reviewing")},
        "printer": {("publish", "publishing")},
    }
    people = {"wes": ["writers"], "ed": ["editors"], "pat": ["printers"]}
    rig = Rig(decl, {("c1", "text"): ""}, "drafting", people)
    for who, action in [("ed", "review"), ("pat", "publish"), ("ed", "draft")]:
        assert ROLE in rig.resolve(who, action)[0]  # not their concern
    for who, action, stage in [
        ("wes", "draft", "reviewing"),
        ("ed", "review", "publishing"),
        ("pat", "publish", "published"),
    ]:
        assert rig.resolve(who, action) == APPLIED and rig.written == () and rig.stage == stage


def test_four_eyes_between_roles_the_role_that_prepares_cannot_approve_the_case():
    decl = px.four_eyes()
    holds = {r: {n for g, n, _ in decl.roles.grants if g == r} for r, _, _ in decl.roles.grants}
    assert holds == {"preparer": {"prepare"}, "approver": {"approve"}}
    rig = Rig(decl, {("c1", "terms"): "x"}, "new", {"pru": ["preparers"], "abe": ["approvers"]})
    assert ROLE in rig.resolve("abe", "prepare")[0]
    assert (
        rig.resolve("pru", "prepare") == APPLIED and rig.written == () and rig.stage == "prepared"
    )
    assert ROLE in rig.resolve("pru", "approve")[0]  # the preparing role cannot approve
    assert (
        rig.resolve("abe", "approve") == APPLIED and rig.written == () and rig.stage == "approved"
    )


def test_person_level_separation_of_duty_cannot_be_expressed_one_person_may_hold_both_roles():
    """R-18's exception: permission reads roles, never the actor (CON-11), so four eyes between persons fails."""
    rig = Rig(px.four_eyes(), {("c1", "terms"): "x"}, "new", {"pat": ["preparers", "approvers"]})
    assert rig.resolve("pat", "prepare") == APPLIED and rig.written == ()
    assert (
        rig.resolve("pat", "approve") == APPLIED and rig.written == () and rig.stage == "approved"
    )  # the same person, both eyes
    # nothing a game declares can see the actor: a condition reads the belief, which holds none
    assert set(ex.Belief.__dataclass_fields__) == {
        "case",
        "positions",
        "observation",
        "measured",
        "actuation",
        "forecast",
        "params",
        "posterior",
        "unknown",
    }  # the move's parameters and its posterior state: nothing about the actor


# Deadlines and check-ups: time is a sensor.

DUE, EARLY, LATE = (
    "2026-12-26T17:00:00-05:00",
    "2026-12-26T09:00:00-05:00",
    "2026-12-26T18:00:00-05:00",
)
LAST = "2026-12-25T09:00:00-05:00"
NEXT_DAY = "2026-12-27T09:00:00-05:00"


class Now:
    """The emulated world's time, the clock sensor's source: a test moves it."""

    def __init__(self, at):
        self.at = datetime.fromisoformat(at)

    def __call__(self):
        return self.at


def clocked(now=EARLY):
    """The deadline game with its clock bound as a sensor (the world holds no clock variable)."""
    source = Now(now)
    clock = bd.clock_sensor(source)
    state = {("c1", "due"): DUE, ("c1", "last_check"): LAST}
    sensors = lambda world: [
        clock,
        Sensor(
            "world", world, {"due": "due", "last_check": "last_check"}, procedure="emulated read"
        ),
    ]
    supply = lambda world, case, action, params: {"last_check": clock.instant()}
    rig = Rig(px.deadline(), state, "open", {"wes": []}, supply=supply, sensors=sensors)
    rig.source = source
    return rig


def test_a_deadline_guards_completion_and_affords_escalation_by_a_clock_read():
    rig = clocked()
    assert GUARD in rig.resolve("wes", "escalate")[0]  # not yet overdue
    assert rig.resolve("wes", "complete") == APPLIED and rig.written == () and rig.stage == "done"
    late = clocked(LATE)
    assert GUARD in late.resolve("wes", "complete")[0]
    assert (
        late.resolve("wes", "escalate") == APPLIED
        and late.written == ()
        and late.stage == "escalated"
    )


def test_a_check_up_falls_due_a_day_after_the_last_and_is_refused_until_then():
    rig = clocked()
    assert rig.resolve("wes", "check up") == APPLIED and rig.written and rig.stage == "open"
    assert rig.value("last_check") == EARLY  # the check-up wrote the instant it read
    assert GUARD in rig.resolve("wes", "check up")[0]
    rig.source.at = datetime.fromisoformat(NEXT_DAY)
    assert rig.resolve("wes", "check up") == APPLIED and rig.value("last_check") == NEXT_DAY


# Corroborating a surprise, by the pattern of logical.examples.sensing.


def corroborating(a, b, accepted=10.0):
    state = {("c1", "reading_a"): a, ("c1", "reading_b"): b, ("c1", "accepted"): accepted}
    sensors = lambda world: [
        Sensor("sensor a", world, {"reading_a": "reading_a"}, procedure="emulated read"),
        Sensor("sensor b", world, {"reading_b": "reading_b"}, procedure="emulated read"),
        Sensor("record", world, {"accepted": "accepted"}, procedure="emulated read"),
    ]
    return Rig(px.corroboration(), state, "monitoring", {"wes": []}, sensors=sensors)


def test_a_surprising_reading_is_not_accepted_until_a_second_sensor_corroborates_it():
    rig = corroborating(30.0, 10.0)
    assert GUARD in rig.resolve("wes", "accept", params={"accepted": 30.0})[0]
    assert (
        rig.resolve("wes", "flag") == APPLIED and rig.written == () and rig.stage == "corroborating"
    )
    assert GUARD in rig.resolve("wes", "confirm", params={"accepted": 30.0})[0]  # b still says 10
    rig.world.put(("c1", "reading_b"), 29.5)  # the second sensor now agrees
    assert rig.resolve("wes", "confirm", params={"accepted": 30.0}) == APPLIED and rig.written
    assert rig.stage == "monitoring" and rig.value("accepted") == 30.0


def test_a_plausible_reading_is_accepted_and_needs_no_corroboration():
    rig = corroborating(12.0, 12.0)
    assert GUARD in rig.resolve("wes", "flag")[0]
    assert rig.resolve("wes", "accept", params={"accepted": 12.0}) == APPLIED and rig.written
    assert rig.value("accepted") == 12.0


# Budgets and quality targets: a metric with its acceptable range, read through C-K4's condition.


def test_a_measured_metric_above_the_budget_blocks_the_spend_action_until_it_is_measured_within():
    rig = Rig(px.budget(), {("c1", "spent"): 150.0}, "open", {"amy": []}, measures=[total])
    spend = lambda to: rig.resolve("amy", "spend", params={"spent": to})
    assert "y" in rig.decl.rel(
        "spend"
    )  # C-K4: the guard reads the assessment, so a new one stales it
    assert UNDECIDED in spend(160.0)[0]  # nothing measured yet
    assert rig.resolve("amy", "a_y", case=None) == APPLIED  # L = 150, over the cap of 100
    assert GUARD in spend(160.0)[0]
    rig.world.put(("c1", "spent"), 60.0)  # the world changes, so the last assessment is stale
    assert GUARD in spend(70.0)[0]  # the gate reads the last assessment, not the world
    assert rig.resolve("amy", "a_y", case=None) == APPLIED
    assert spend(130.0) == APPLIED and rig.value("spent") == 130.0
    assert rig.resolve("amy", "a_y", case=None) == APPLIED
    assert GUARD in spend(140.0)[0]  # budget exhausted once measured


def test_a_quality_target_gates_shipping_on_the_measured_defects_and_rework_may_not_worsen_them():
    rig = Rig(px.quality(), {("c1", "defects"): 5.0}, "open", {"qua": []}, measures=[total])
    take_reading = lambda: rig.resolve("qua", "a_y", case=None)
    assert "y" in rig.decl.rel("ship") and "y" not in rig.decl.rel("rework")
    assert take_reading() == APPLIED and GUARD in rig.resolve("qua", "ship")[0]
    assert rig.resolve("qua", "rework", params={"defects": 7.0}) == (
        (("rule check", "improvement rule broken"),),
        None,
    )
    assert rig.resolve("qua", "rework", params={"defects": 1.0}) == APPLIED and rig.written
    assert GUARD in rig.resolve("qua", "ship")[0]  # the last assessment still says 5
    assert (
        take_reading() == APPLIED
        and rig.resolve("qua", "ship") == APPLIED
        and rig.written == ()
        and rig.stage == "shipped"
    )


# Audit trails: a ledger rule persists exactly the named kinds.


def test_the_audit_trail_persists_exactly_the_named_kinds_with_actor_and_time():
    rig = Rig(px.audit_trail(), {("c1", "note"): ""}, "new", {"ann": ["clerks"]})
    rig.resolve("ann", "close")  # refused: not afforded at new
    rig.resolve("ann", "file", params={"note": "n"})
    rig.resolve("ann", "close")
    kinds = [z.env.kind for z in rig.stores["audit"]]
    assert kinds == [
        "decision",
        "refusal",
        "decision",
        "stage entered",
        "decision",
        "stage entered",
    ]
    raised = {"decision", "refusal", "actuation", "stage entered", "noted"}
    assert raised - set(kinds) == {"actuation", "noted"}  # raised, never named, never persisted
    assert {z.env.actor.subject for z in rig.stores["audit"]} == {"ann"}
    entered = [z.payload for z in rig.stores["audit"] if z.env.kind == "stage entered"]
    assert entered == [
        {"stage": "filed", "from": Pos("new")},
        {"stage": "closed", "from": Pos("filed")},
    ]
    assert len(rig.stamper.entries) == 6 and all(z.env.time for z in rig.stamper.entries)


# Quarantine with re-entry (19:45).


def test_a_quarantined_case_affords_only_release_which_a_reviewer_holds_and_a_cleared_cause_allows():
    people = {"wo": ["workers"], "mo": ["monitors"], "re": ["reviewers"]}
    rig = Rig(px.quarantine(), {("c1", "output"): "", ("c1", "cause"): ""}, "active", people)
    assert rig.resolve("wo", "work", params={"output": "o"}) == APPLIED and rig.written
    assert rig.resolve("mo", "quarantine", params={"cause": "bad batch"}) == APPLIED and rig.written
    assert rig.stage == "quarantined"
    held = [("wo", "work", {"output": "o"}), ("mo", "quarantine", {"cause": "c"})]
    for who, action, params in held:  # granted, but the process affords neither here
        assert NOT_AFFORDED in rig.resolve(who, action, params=params)[0]
    assert ROLE in rig.resolve("re", "work", params={"output": "o"})[0]
    assert ROLE in rig.resolve("mo", "release")[0]  # a monitor cannot re-enter the case
    assert GUARD in rig.resolve("re", "release")[0]  # the cause is still held
    rig.world.put(("c1", "cause"), "")
    assert rig.resolve("re", "release") == APPLIED and rig.written == () and rig.stage == "active"
    assert rig.resolve("wo", "work", params={"output": "p"}) == APPLIED and rig.written


def test_a_quarantine_cause_is_unguarded_non_empty_a_game_s_choice():
    """Nothing in the game requires the cause to be non-empty: an empty one quarantines, and is already cleared."""
    people = {"mo": ["monitors"], "re": ["reviewers"]}
    rig = Rig(px.quarantine(), {("c1", "output"): "", ("c1", "cause"): ""}, "active", people)
    assert not [g for a in rig.decl.actions if a.name == "quarantine" for g in a.guards]
    assert rig.resolve("mo", "quarantine", params={"cause": ""}) == APPLIED and rig.written
    assert rig.stage == "quarantined"
    assert (
        rig.resolve("re", "release") == APPLIED and rig.written == () and rig.stage == "active"
    )  # the empty cause is cleared at once


def spied(decl, calls):
    """The game with each condition's function replaced by one that records what it is given."""

    def spy(c):
        def fn(*args, **kw):
            calls.append((c.name, args, kw))
            return c.fn(*args, **kw)

        return replace(c, fn=fn)

    return replace(decl, conditions=tuple(spy(c) for c in decl.conditions))


def test_a_condition_s_fn_receives_only_a_belief_and_nothing_of_the_actor():
    """C-K2: a condition reads the belief (case, positions, observation, assessment); no actor, roles or draft."""
    calls = []
    people = {"hal": ["people"], "bot": ["bots"]}
    rig = Rig(spied(px.verification("human"), calls), {("c1", "body"): "x"}, "prepared", people)
    assert rig.resolve("bot", "verify") == APPLIED and rig.written == ()
    rig = Rig(
        spied(px.quarantine(), calls),
        {("c1", "output"): "", ("c1", "cause"): ""},
        "quarantined",
        {"re": ["reviewers"]},
    )
    assert rig.resolve("re", "release") == APPLIED and rig.written == ()
    assert {name for name, _, _ in calls} == {"consistent", "cleared"}
    for name, args, kw in calls:
        assert kw == {} and len(args) == 1 and isinstance(args[0], ex.Belief), name
        belief = args[0]
        assert not any(isinstance(v, ex.Who) for v in vars(belief).values()), name
        assert not hasattr(belief, "actor") and not hasattr(belief, "roles"), name


# The guide: its code is the games' source, its table is what the games declare, and it lists what cannot be.

COMMON_RULES = {
    "verification": (px.consistent, px.verification),
    "concerns": (px.concerns,),
    "four_eyes": (px.four_eyes,),
    "deadline": (px.overdue, px.checkup_due, px.deadline),
    "corroboration": (px.surprising, px.corroborated, px.corroboration),
    "budget": (px.within_budget, px.budget),
    "quality": (px.meets_target, px.quality),
    "audit_trail": (px.audit_trail,),
    "quarantine": (px.cleared, px.quarantine),
}
DECLS = {
    "verification": px.verification("human"),
    "concerns": px.concerns(),
    "four_eyes": px.four_eyes(),
    "deadline": px.deadline(),
    "corroboration": px.corroboration(),
    "budget": px.budget(),
    "quality": px.quality(),
    "audit_trail": px.audit_trail(),
    "quarantine": px.quarantine(),
}


def source(key):
    return "\n\n".join(inspect.getsource(f) for f in COMMON_RULES[key]).rstrip()


def parts_of(d):
    """The parts and couplings a game's declarations fill: the guide's columns, read off the GameDeclaration."""
    parts = ["process"] + ["domain"] * bool(d.conditions or d.scope)
    parts += (
        ["role"] * bool(d.roles) + ["metric"] * bool(d.metric) + ["ledger"] * (d.ledger is not None)
    )
    k = (
        ["C-K1"] * bool(d.roles)
        + ["C-K2"] * bool(d.conditions or d.scope)
        + ["C-K3"] * bool(d.metric)
    )
    k += ["C-K4"] * bool(any(c.y for c in d.conditions) or any(a.rule for a in d.actions))
    k += ["C-K5"] * bool(d.ledger and any(r.sigma for r in d.ledger))
    k += ["C-K6"] * bool(d.ledger and any(r.observation_variables for r in d.ledger))
    return parts, k


def table():
    """The guide's table, by the game function of each row (``-`` for a common rule that cannot be expressed)."""
    section = GUIDE.read_text(encoding="utf-8").split("\n## Table\n")[1].split("\n## 1.")[0]
    rows = [
        [c.strip() for c in line.strip().strip("|").split("|")]
        for line in section.splitlines()
        if line.startswith("| ") and not line.startswith("| Common rule") and "---" not in line
    ]
    return {r[2].strip("`"): r for r in rows}


def test_each_placed_rule_is_expressed_by_filling_only_its_named_slots_or_listed_with_its_reason():
    rows = table()
    assert set(rows) == set(COMMON_RULES) | {"-"}
    for key in COMMON_RULES:
        assert fills_only_slots(source(key)) == [], (
            key
        )  # the game fills slots and writes no block, wire or type
        assert rows[key][1] == "yes", key
        parts, couplings = parts_of(DECLS[key])
        assert rows[key][3].split(", ") == parts, key
        assert rows[key][4].split(", ") == (couplings or ["-"]), key
    (listed,) = [r for k, r in rows.items() if k == "-"]
    assert listed[1] == "no" and "person-level separation of duty" in listed[0]
    guide = GUIDE.read_text(encoding="utf-8")
    assert "CON-11" in listed[5] and "CON-11 | Roles lump actors" in CONCEPTUAL.read_text(
        encoding="utf-8"
    )
    assert "conceptual.md" in guide


def test_the_examples_module_as_a_whole_defines_no_block_body_wire_or_port_type():
    assert fills_only_slots(Path(px.__file__).read_text(encoding="utf-8")) == []


def test_the_guide_s_code_blocks_are_the_source_of_the_test_games():
    guide = GUIDE.read_text(encoding="utf-8")
    for key in COMMON_RULES:
        assert f"<!-- code: {key} -->\n```python\n{source(key)}\n```\n" in guide, key
