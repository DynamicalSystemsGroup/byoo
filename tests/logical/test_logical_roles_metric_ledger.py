"""The base components for roles, the metric, the rule forms, events and the ledger, on a second small game.

The game is the tests' own (a ticket desk), made of declarations and test-only slots: no functional example
is reduced here. What it fixes is a behavioural specification: each scripted request has its decision, its
refusals, writes, events and entries asserted explicitly, so that the roles (union of claims, the role none,
grants by stage), the rules (elementwise, directional, inform only), the assessment, E_D reports, ``valid``,
a condition reading y, the ledger rules (sigma, observation_variables) and the sensor's reads are each held in place.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from functional import base as ex
from functional.base import Act, HeldState, MoveResult, Permissible, Pos, Read, Report, Shock, Who
from functional.evaluate import Evaluator
from logical import components
from logical.components import BASE
from logical.declarations import (
    Action,
    Condition,
    EventKind,
    GameDeclaration,
    LogRule,
    Metric,
    Metrics,
    Roles,
    Rule,
)

TOKENS = {
    "tok-ana": Who("ana", ("staff",)),
    "tok-lee": Who("lee", ("lead",)),
    "tok-dee": Who("dee", ("staff", "lead")),
    "tok-eve": Who("eve", ("lead", "staff")),
    "tok-zed": Who("zed", ("ghost",)),
}
MU = {"staff": {"agent"}, "lead": {"approver"}}
GRANTS = frozenset(
    {
        ("agent", "open", None),
        ("agent", "triage", "new"),
        ("agent", "escalate", "triaged"),
        ("approver", "close", "*"),
        ("approver", "reopen", "closed"),
        ("approver", "a_y", None),
    }
)
SCOPE = {"new": {"title", "severity"}, "triaged": {"severity"}, "closed": {"severity"}}


def tau(action, at, p):
    if action == "close":
        return Pos("closed", status="closed")
    return Pos("new") if action == "open" else Pos("triaged")


def severity_ok(p):
    return p.get("severity") in (1, 2, 3)


def severity_any(p):
    return p.get("severity") in (0, 1, 2, 3)


def severity_of(p):
    return {"severity": p["severity"]}


def maxed(p):
    return {"severity": 3}


def measured_ok(x):
    """y's first value (the severity total) is at most three; cannot be determined before an assessment."""
    return None if x.measured is None else x.measured[0][0] <= 3


def total_severity(cases):
    SEEN.append("severity")
    return sum(v["severity"] or 0 for v in cases.values())


def backlog(cases):
    SEEN.append("backlog")
    return sum(v["σ"] is not None and v["σ"].stage != "closed" for v in cases.values())


SEEN: list[str] = []
"""The measures' calls, to show none is made for a refused move."""


def ticket_desk(grants=GRANTS, mu=MU):
    actions = (
        Action(
            "open",
            frozenset({"title", "severity"}),
            (None,),
            lambda p: {**severity_of(p), "title": p["title"]},
            valid=severity_ok,
        ),
        Action(
            "triage",
            frozenset({"severity"}),
            ("new",),
            severity_of,
            valid=severity_ok,
            rule=Rule("elementwise"),
        ),
        Action("escalate", frozenset(), ("new", "triaged"), maxed, rule=Rule("inform only")),
        Action("close", frozenset(), ("triaged",), guards=(("MUST", "measured_ok"),)),
        Action(
            "reopen",
            frozenset({"severity"}),
            ("closed",),
            severity_of,
            valid=severity_any,
            rule=Rule("directional", (1.0, 3.0)),
        ),
    )
    return GameDeclaration(
        "ticket desk",
        actions,
        tau,
        SCOPE,
        (Condition("measured_ok", measured_ok, y=True),),
        roles=Roles(mu, grants),
        # severity: a declared bound of 3; backlog is exact (counted from the positions), so its range is zero
        metric=Metrics(
            (Metric("severity", ("severity",), eps=3), Metric("backlog", ("σ",), eps=0.0))
        ),
        ledger=(
            LogRule("decision", "decisions", ("move", "estimate")),
            LogRule("stage entered", "case log", ("stage",), sigma=True),
            LogRule("severity set", "case log", observation_variables=("title",)),
            LogRule("closed out", "case log", ("position",)),
        ),
        events=(
            EventKind("stage entered", stage=True, fields=("stage",)),
            EventKind("severity set", variable="severity", fields=("position",)),
            EventKind("closed out", action="close", fields=("position",)),
        ),
    )


class Desk:
    """The tests' own slots: authority, adapters, systems of record, measures and stores in memory."""

    def __init__(self, decl, reports=(), afforded=True):
        self.decl, self.reports, self.afforded = decl, reports, afforded
        self.store, self.stores = [], {}

    def identify(self, i):
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = TOKENS.get(i["credential"])
        verdict = ex.ALLOWED if who else ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": verdict}

    def observation(self, i):
        u, held, world = i["move"], i["held"], i["world"]
        if u is None or ex.ended(i["after"]):
            return dict.fromkeys(("positions", "observation", "last", "afforded", "reports"))
        keys = {(u.case, k) for k in self.decl.reads(u.action, u.params)}
        if u.action == "a_y" or self.decl.action(u.action).rule:
            keys |= {(c, k) for c in held.sigma for k in self.decl.metric.variables}
        obs = {
            k: Read(*world[k], "desk", held.n, "desk register")
            for k in sorted(keys, key=str)
            if k in world
        }
        out = {"positions": dict(held.sigma), "observation": obs, "reports": self.reports}
        return out | {"afforded": self.afforded or u.action != "reopen", "last": held.y}

    def actuate(self, i):
        d, shock, world = i["decision"], i["disturbance"], dict(i["world"])
        for key, value in shock.change.items():
            world[key] = (value, world.get(key, (None, 0))[1] + 1)
        if not isinstance(d, Permissible):
            return {"move_result": None, "world": world}
        u = d.move
        writes = self.decl.writes(u.action, u.params)
        for k, value in writes.items():
            world[(u.case, k)] = (value, world.get((u.case, k), (None, 0))[1] + 1)
        kind = "actuated" if writes or u.action == "a_y" else "no write"
        return {"move_result": MoveResult(kind, tuple(sorted(writes))), "world": world}

    def persist(self, i):
        z = tuple(ex.entry(e) for e in i["events"])
        self.store.extend(z)
        return {"entries": z}

    def pipeline(self, i):
        entries = []
        for e, payload, stores in i["payloads"]:
            entries.append(z := ex.entry(e, payload))
            for s in stores:
                self.stores.setdefault(s, []).append(z)
        return {"entries": tuple(entries)}

    def evaluator(self):
        cust = components.Custodian(self.identify, self.persist, self.pipeline)
        return Evaluator(
            components.board(
                self.decl,
                sensors=self.observation,
                actuators=self.actuate,
                oracle_calls=components.oracle_calls((total_severity, backlog)),
                custodian=cust,
            ),
            **BASE,
        )


def ask(who, action, case, params=None, shock=None):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": shock or Shock()},
    }


def play(desk, moves, cases=("c1", "c2")):
    """The values of every resolution of the moves from the empty desk."""
    ev, x, out = desk.evaluator(), {"world": {}, "held": HeldState(dict.fromkeys(cases))}, []
    for m in moves:
        shock = m[-1] if isinstance(m[-1], Shock) else None
        x, v = ev.resolve(x, ask(*(m[:-1] if shock else m), shock=shock))
        out.append(v)
    return out, x


def refused(v, check=None):
    """The refusals of a resolution's decision as (check, kinds, names), of one check or all; none for a permissible decision."""
    d = v["decide.decision"]
    return [] if isinstance(d, Permissible) else [r for r in d.refusals if check in (None, r[0])]


NOT_ROLE = "not permissible to the role"
OPEN = ("ana", "open", "c1", {"title": "Printer", "severity": 3})
HOLD = ("ana", "triage", "c1", {"severity": 3})  # triaged, severity unchanged
LOWER = ("ana", "triage", "c1", {"severity": 2})
TAKE_READING = ("lee", "a_y", None)
CLOSE = ("lee", "close", "c1")
REOPEN0 = ("lee", "reopen", "c1", {"severity": 0})
CLOSED = [OPEN, HOLD, TAKE_READING, CLOSE]  # severity 3 within acceptable range 3, then closed


def fresh(**kw):
    SEEN.clear()
    return Desk(ticket_desk(**kw))


# Roles: rho is the union of mu over the claims; Gamma grants by name and stage.


@pytest.mark.parametrize("who", ["dee", "eve"])
def test_a_role_is_the_union_over_every_claim_whatever_their_order(who):
    out, _ = play(
        fresh(), [OPEN, (who, "triage", "c1", {"severity": 3}), TAKE_READING, (who, "close", "c1")]
    )
    assert out[1]["role assignment.roles"] == frozenset({"agent", "approver"})
    assert refused(out[1]) == [] and refused(out[3]) == []  # an agent's grant and an approver's


def test_each_role_alone_holds_only_its_grants_and_an_unmapped_claim_holds_no_role():
    out, _ = play(
        fresh(),
        [
            OPEN,
            ("lee", "triage", "c1", {"severity": 1}),
            ("zed", "triage", "c1", {"severity": 1}),
            ("ana", "a_y", None),
        ],
    )
    assert out[1]["role assignment.roles"] == frozenset({"approver"})
    assert refused(out[1], "role check") == [("role check", (NOT_ROLE,), ("triage",))]
    assert out[2]["role assignment.roles"] == frozenset()
    assert refused(out[2], "role check") == [("role check", (NOT_ROLE,), ("triage",))]
    assert refused(out[3], "role check") == [("role check", (NOT_ROLE,), ("a_y",))]


def test_a_grant_is_for_a_stage_and_a_star_is_for_every_stage():
    out, _ = play(fresh(), [OPEN, ("ana", "escalate", "c1"), HOLD, ("ana", "escalate", "c1")])
    # escalate is afforded at new and at triaged, granted at triaged only
    assert refused(out[1], "role check") == [("role check", (NOT_ROLE,), ("escalate",))]
    assert refused(out[1], "state check") == []
    assert refused(out[3]) == []
    # open is granted where there is no case yet (stage none), not at a case that exists
    out, _ = play(fresh(), [OPEN, OPEN])
    assert refused(out[1], "role check") == [("role check", (NOT_ROLE,), ("open",))]
    # reopen is granted at closed: permissible there, and not once the case is back at triaged
    out, _ = play(fresh(), [*CLOSED, REOPEN0, ("lee", "reopen", "c1", {"severity": 0})])
    assert refused(out[4], "role check") == []
    assert refused(out[5], "role check") == [("role check", (NOT_ROLE,), ("reopen",))]
    # close is granted at every stage
    desk = fresh(
        grants=frozenset(
            {
                ("approver", "close", "*"),
                ("agent", "open", None),
                ("agent", "triage", "new"),
                ("approver", "a_y", None),
            }
        )
    )
    out, _ = play(desk, [OPEN, HOLD, TAKE_READING, CLOSE])
    assert refused(out[3]) == []


def test_a_grant_for_another_action_does_not_allow_this_one():
    out, _ = play(fresh(grants=frozenset({("agent", "open", None)})), [OPEN, HOLD])
    assert refused(out[0]) == []
    assert refused(out[1], "role check") == [("role check", (NOT_ROLE,), ("triage",))]


def test_the_assessment_is_granted_at_no_case_and_its_role_check_reads_no_position():
    out, _ = play(fresh(), [OPEN, TAKE_READING, ("ana", "a_y", None), HOLD])
    assert refused(out[1]) == [] and out[1]["role check.verdict"].reads == {}
    assert refused(out[2], "role check") == [("role check", (NOT_ROLE,), ("a_y",))]
    assert out[3]["role check.verdict"].reads == {"positions": {"c1": Pos("new")}}


def test_under_the_empty_roles_slot_every_actor_holds_the_one_role_none():
    desk = fresh(grants=frozenset({("none", "open", None)}), mu=None)
    out, _ = play(
        desk,
        [
            ("zed", "open", "c1", {"title": "T", "severity": 1}),
            ("ana", "triage", "c1", {"severity": 1}),
        ],
    )
    assert out[0]["role assignment.roles"] == frozenset({"none"})
    assert refused(out[0]) == []
    assert refused(out[1], "role check") == [("role check", (NOT_ROLE,), ("triage",))]


# The state check: positions afford, the systems of record afford, scope, a condition reading y.


def test_an_action_is_afforded_by_its_position_and_by_the_systems_of_record():
    out, _ = play(fresh(), [OPEN, ("ana", "triage", "c2", {"severity": 1})])
    assert refused(out[1], "state check") == [
        ("state check", ("not afforded",), ("triage",))
    ]  # c2 unstarted
    out, _ = play(fresh(), [*CLOSED, REOPEN0])
    assert refused(out[4]) == []
    out, _ = play(Desk(ticket_desk(), afforded=False), [*CLOSED, REOPEN0])
    assert refused(out[4], "state check") == [("state check", ("not afforded",), ("reopen",))]


def test_a_condition_reading_y_cannot_be_determined_before_an_assessment_and_reads_its_index():
    out, x = play(fresh(), [OPEN, HOLD, CLOSE, TAKE_READING, CLOSE])
    assert refused(out[2], "state check") == [
        ("state check", ("cannot be determined",), ("measured_ok",))
    ]
    assert out[2]["state check.verdict"].reads["index"] == {"y": None}
    assert refused(out[4]) == [] and x["held"].sigma["c1"].stage == "closed"
    assert out[4]["state check.verdict"].reads["index"] == {
        "y": 3
    }  # the assessment's resolution index
    assert [("index" in out[i]["state check.verdict"].reads) for i in (0, 1)] == [False, False]


def test_a_measured_total_over_the_limit_refuses_the_close_as_not_admissible():
    out, _ = play(
        fresh(),
        [OPEN, HOLD, ("ana", "open", "c2", {"title": "U", "severity": 2}), TAKE_READING, CLOSE],
    )
    assert out[3]["metric evaluation.metrics"].values == (5, 2)
    assert refused(out[4]) == [("state check", ("not admissible",), ("measured_ok",))]


def test_valid_makes_a_draft_with_bad_parameter_values_malformed():
    out, _ = play(
        fresh(),
        [
            ("ana", "open", "c1", {"title": "T", "severity": 7}),
            ("ana", "open", "c1", {"title": "T", "severity": 1, "x": 1}),
            ("ana", "open", "c1", {"title": "T", "severity": 1}),
        ],
    )
    assert refused(out[0]) == [("intake", ("malformed draft",), ("open",))]
    assert refused(out[1]) == [("intake", ("malformed draft",), ("open",))]
    assert refused(out[2]) == []


def test_a_write_beyond_the_stages_scope_is_not_admissible():
    narrow = replace(ticket_desk(), scope={**SCOPE, "triaged": set()})
    out, _ = play(Desk(narrow), [OPEN, HOLD, ("ana", "escalate", "c1")])
    assert refused(out[2], "state check") == [("state check", ("not admissible",), ("severity",))]


# The metric: estimates, the three rule forms, the assessment.


def test_an_elementwise_rule_allows_no_change_and_refuses_a_rise():
    out, _ = play(fresh(), [OPEN, HOLD])
    est = out[1]["metric evaluation.estimate"]
    assert est.l_hat == (3, 1) and est.delta == (0, 0)  # nothing changes: allowed
    assert refused(out[1]) == []
    out, _ = play(fresh(), [("ana", "open", "c1", {"title": "T", "severity": 1}), HOLD])
    assert out[1]["metric evaluation.estimate"].delta == (2, 0)
    assert refused(out[1]) == [("rule check", ("improvement rule broken",), ("triage",))]
    assert out[1]["rule check.verdict"].reads == out[1]["metric evaluation.estimate"].reads
    assert out[1]["rule check.verdict"].reads["tokens"] == {
        ("c1", "severity"): 1,
        ("c2", "severity"): 0,
    }


def test_the_estimate_applies_tau_and_the_declared_values_to_the_as_if_belief():
    out, _ = play(fresh(), [OPEN, LOWER])
    est = out[1]["metric evaluation.estimate"]
    assert est.l_hat == (2, 1) and est.delta == (
        -1,
        0,
    )  # severity 3 to 2; new and triaged both count
    out, _ = play(fresh(), [*CLOSED, REOPEN0])
    est = out[4]["metric evaluation.estimate"]
    assert est.l_hat == (0, 1) and est.delta == (-3, 1)  # severity 3 to 0, and the ticket reopens
    assert "positions" in est.reads  # a metric reading sigma brings the positions into the reads


def test_a_directional_rule_weighs_the_change_by_nu_and_is_not_the_elementwise_one():
    out, _ = play(fresh(), [*CLOSED, ("lee", "reopen", "c1", {"severity": 1})])
    assert out[4]["metric evaluation.estimate"].delta == (-2, 1)  # 1 * -2 + 3 * 1 = 1 > 0
    assert refused(out[4]) == [("rule check", ("improvement rule broken",), ("reopen",))]
    out, _ = play(fresh(), [*CLOSED, REOPEN0])
    assert out[4]["metric evaluation.estimate"].delta == (-3, 1)  # 1 * -3 + 3 * 1 = 0: allowed
    assert refused(out[4]) == []
    out, _ = play(fresh(), [*CLOSED, ("lee", "reopen", "c1", {"severity": 3})])
    assert out[4]["metric evaluation.estimate"].delta == (0, 1)  # a rise only in the second
    assert refused(out[4]) == [("rule check", ("improvement rule broken",), ("reopen",))]


def test_an_inform_only_rule_always_allows_with_the_estimate_shown():
    out, _ = play(
        fresh(),
        [
            ("ana", "open", "c1", {"title": "T", "severity": 1}),
            ("ana", "triage", "c1", {"severity": 1}),
            ("ana", "escalate", "c1"),
        ],
    )
    assert out[2]["metric evaluation.estimate"].delta == (
        2,
        0,
    )  # a rise that elementwise would refuse
    assert refused(out[2]) == [] and out[2]["rule check.verdict"].status == "allowed"


def test_no_measure_is_called_for_a_move_the_state_check_refused_and_the_rule_is_not_evaluated():
    out, _ = play(fresh(), [OPEN, ("ana", "triage", "c2", {"severity": 1})])
    assert SEEN == []  # open has no rule; the refused triage asked for no estimate
    v = out[1]
    assert v["measure inputs.questions"] is None and v["metric evaluation.estimate"] is None
    assert v["rule check.verdict"].status == "not evaluated"
    assert v["rule check.verdict"].kinds == ("an earlier check refused",)
    assert [r[0] for r in refused(v)] == [
        "role check",
        "state check",
    ]  # the rule check is not evaluated
    SEEN.clear()
    play(fresh(), [OPEN, LOWER])
    assert SEEN == ["severity", "backlog"] * 2  # the belief and the as-if belief, each metric


def test_the_assessment_is_within_each_acceptable_range_inclusive_and_actuates_with_its_index():
    out, x = play(fresh(), [OPEN, LOWER, TAKE_READING])
    m = out[2]["metric evaluation.metrics"]
    assert m.values == (2, 1) and m.within == (True, False)  # severity 2 <= 3; backlog 1 > 0
    assert x["held"].y == ((2, 1), 2)
    out, _ = play(fresh(), [OPEN, TAKE_READING])
    assert out[1]["metric evaluation.metrics"].values == (3, 1)
    assert out[1]["metric evaluation.metrics"].within == (
        True,
        False,
    )  # severity at the acceptable range: within
    assert kinds(out[1]) == ["decision", "measurement"]


def test_a_cond_that_gives_none_refuses_as_a_malformed_measure_output():
    desk = fresh()
    ev = Evaluator(
        components.board(
            desk.decl,
            sensors=desk.observation,
            actuators=desk.actuate,
            oracle_calls=components.oracle_calls((lambda cases: -1, backlog)),
            custodian=components.Custodian(desk.identify, desk.persist, desk.pipeline),
        ),
        **BASE,
    )
    x = {"world": {}, "held": HeldState({"c1": None})}
    x, v = ev.resolve(x, ask(*OPEN))
    x, v = ev.resolve(x, ask(*HOLD))
    assert refused(v) == [("rule check", ("malformed measure output",), ("severity",))]
    assert x["held"].sigma["c1"] == Pos("new")  # nothing actuated


# Events and the ledger.


def kinds(v):
    return [e.kind for e in v["raise events.events"]]


def test_events_follow_their_triggers_a_variable_only_when_it_was_written():
    out, _ = play(fresh(), [OPEN, HOLD, TAKE_READING, CLOSE])
    assert kinds(out[0]) == ["decision", "actuation", "stage entered", "severity set"]
    assert kinds(out[1]) == ["decision", "actuation", "stage entered", "severity set"]
    assert kinds(out[3]) == [
        "decision",
        "actuation",
        "stage entered",
        "closed out",
    ]  # close writes nothing
    esc, _ = play(fresh(), [OPEN, HOLD, ("ana", "escalate", "c1")])
    assert kinds(esc[2]) == [
        "decision",
        "actuation",
        "severity set",
    ]  # triaged to triaged: no stage entered
    refusal, _ = play(fresh(), [OPEN, ("ana", "triage", "c2", {"severity": 1})])
    assert kinds(refusal[1]) == ["decision", "refusal"]
    who = out[0]["raise events.events"][0]
    assert (who.actor, who.roles, who.n) == (TOKENS["tok-ana"], frozenset({"agent"}), 0)


def test_a_reported_outside_change_is_an_event_without_actor_or_roles():
    report = Report("severity moved", "c1", {"severity": 2})
    out, _ = play(Desk(ticket_desk(), reports=(report,)), [OPEN])
    e = out[0]["raise events.events"][-1]
    assert (e.kind, e.case, e.actor, e.roles, e.reported) == (
        "severity moved",
        "c1",
        None,
        None,
        True,
    )
    assert e.payload == {"severity": 2} and e.n == 0
    assert kinds(out[0]) == [
        "decision",
        "actuation",
        "stage entered",
        "severity set",
        "severity moved",
    ]


def test_the_log_rules_give_their_fields_the_prior_position_and_the_reading():
    desk = fresh()
    out, _ = play(desk, [OPEN, LOWER, TAKE_READING, CLOSE])
    pay = [{e.kind: p for e, p, _ in v["ledger rules.payloads"]} for v in out]
    assert set(pay[0]) == {
        "decision",
        "stage entered",
        "severity set",
    }  # no actuation rule, no closed out
    assert set(pay[0]["decision"]) == {"move", "estimate"}
    assert pay[0]["stage entered"] == {"stage": "new", "from": None}  # sigma before the resolution
    assert pay[1]["stage entered"] == {"stage": "triaged", "from": Pos("new")}
    assert pay[0]["severity set"] == {
        "position": Pos("new"),
        "title": None,
    }  # not yet written when read
    assert pay[1]["severity set"] == {
        "position": Pos("triaged"),
        "title": "Printer",
    }  # the value, not its token
    assert pay[3]["closed out"] == {"position": Pos("closed", status="closed")}
    log = [(z.env.kind, tuple(z.payload)) for z in desk.stores["case log"]]
    assert log[:3] == [
        ("stage entered", ("stage", "from")),
        ("severity set", ("position", "title")),
        ("stage entered", ("stage", "from")),
    ]
    assert [z.env.kind for z in desk.stores["decisions"]] == ["decision"] * 4
    assert [e.kind for v in out for e in v["raise events.events"]][:4] == [
        "decision",
        "actuation",
        "stage entered",
        "severity set",
    ]


def test_the_sensor_reads_what_a_log_rule_reads_only_where_its_event_can_fire():
    d = ticket_desk()
    assert "title" in d.reads("open", {"title": "T", "severity": 1})
    assert "title" in d.reads("triage", {"severity": 1}) and "title" in d.reads("triage")
    assert "title" not in d.reads(
        "close"
    )  # writes nothing: its variable-triggered event cannot fire
    assert "title" not in d.reads("a_y")  # the assessment raises no E_P event
    assert "title" in d.reads()
    assert "title" in replace(
        d, ledger=(LogRule("decision", "s", observation_variables=("title",)),)
    ).reads("a_y")
