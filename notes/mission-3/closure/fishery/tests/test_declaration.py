"""WP36-E1a: the extended fishery's declaration, in process and with no node; each test names its clause."""

from dataclasses import fields, replace

import declaration as d
import pytest
from functional import base as ex
from functional.base import Pos
from logical import oracles
from logical.declarations import A_Y, Condition, Metric, Metrics, Roles, Rule, Updates, as_real

DECL = d.extended()
ROW = {"stock": 60.0, "catch": 0.0, "quota": 30.0}


def cases(**changed):
    """Every case at ``ROW``, with the facts of the cases named changed."""
    return {c: ROW | changed.get(c, {}) for c in d.CASES}


# World model (C-K2, C-K3; S1)


def test_records_gauges_and_tokens():
    assert set(d.RECORDS) == {(c, k) for c in d.CASES for k in d.FACTS}
    assert len(d.CASES) > 1 and set(d.TOKENS.values()) == {1}
    gauged = {v for reads, _ in d.GAUGES.values() for v in reads}
    assert {v for reads, _ in d.GAUGES.values() for v in reads.values()} <= set(d.FACTS)
    assert all(proc for _, proc in d.GAUGES.values())
    observed = {k for c in DECL.conditions for k in c.reads}
    assert observed <= gauged and set(d.ALIAS) <= gauged


def test_c_k2_3_conditions_observe_declared_kinds():
    """The declaration meets C-K2.3; spec/ refuses no plant (E1a-G2)."""
    named = {n for a in DECL.actions for _, n in a.guards}
    for c in DECL.conditions:
        assert c.name in named and c.reads and c.reads <= d.KINDS


def test_c_k2_1_the_coupling_names_no_role_metric_or_trigger():
    """The declaration meets C-K2.1; spec/ refuses no plant (E1a-G2)."""
    metrics = {m.name for m in DECL.metric.metrics}
    names = {k for c in DECL.conditions for k in c.reads} | set().union(*DECL.scope.values())
    assert not names & (set(d.ROLES) | metrics)


def test_c_k2_5_writes_lie_within_each_stage_scope():
    assert DECL.scope["closed"] == set()
    wide = Updates(
        {**DECL.updates.moves},
        DECL.updates.forecast,
        DECL.updates.observation,
        {**DECL.updates.writes, "restock": frozenset({"stock", "quota"})},
        DECL.updates.reads,
    )
    acts = tuple(
        replace(a, wr=frozenset({"stock", "quota"})) if a.name == "restock" else a
        for a in DECL.actions
    )
    with pytest.raises(ValueError, match="beyond the scope of step 'open'"):
        replace(DECL, actions=acts, updates=wide)


def test_c_k3_1_to_c_k3_3_every_measure_input_is_bound_to_a_declared_kind():
    """The declaration meets C-K3.1 to C-K3.3; spec/ refuses no plant (E1a-G2)."""
    assert DECL.metric.metrics
    stages = {"open", "closed"}
    for m in DECL.metric.metrics:
        assert set(m.beta) <= set(d.FACTS)
        assert not set(m.beta) & (stages | {a.name for a in DECL.actions} | set(d.ROLES))


# Metrics (C-P3; S3)


def test_c_p3_3_each_metric_is_compared_with_its_range():
    """Unique names: the declaration meets C-P3.3; spec/ refuses no plant (E1a-G2)."""
    names = [m.name for m in DECL.metric.metrics]
    assert names == ["overcatch", "depletion"] and len(set(names)) == len(names)
    with pytest.raises(ValueError, match="C-P3.3: the metric 'x'"):
        Metric("x", ("stock",))
    inside = d.metrics(DECL, cases(shoal={"stock": 17.0}))
    assert inside.values == (0.0, 3.0) and inside.within == (True, True)
    outside = d.metrics(DECL, cases(cove={"catch": 32.0}, shoal={"stock": 10.0}))
    assert outside.values == (2.0, 10.0) and outside.within == (False, False)


def test_c_k3_6_the_estimate_from_one_binding_with_the_move_update():
    now = cases()
    after = d.after(DECL, now, "harvest", "shoal", {"haul": 45.0})
    assert after["shoal"] == {"stock": 15.0, "catch": 45.0, "quota": 30.0}
    est = d.metrics(DECL, now, after)
    assert est.l_hat == (15.0, 5.0) and est.delta == (15.0, 5.0)


def test_gap_e1a_g1_spec_estimates_an_update_move_with_no_change():
    """C-K3.6: spec/'s as-if belief takes only the parameter-declared values, never the move update (G-3's reading).

    Elementwise and directional rules admit such a move, and a fourth-form rule refuses it (a zero change, C-P3.5).
    """
    obs = {("bay", k): ex.Read(v, 1, "tally", 0) for k, v in ROW.items()}
    u = ex.Act("harvest", "bay", {"haul": 45.0})
    q = oracles.questions_for(DECL, {"bay": Pos("open")}, obs, u)
    assert q.as_if == q.now  # where d.after gives the haul's change


def test_c_p3_5_several_rules_each_with_its_own_weighting():
    d.check_rules(DECL)
    assert d.rules_for(DECL, "harvest") == ("overcatch_guard", "stock_guard", "shown")
    assert d.rules_for(DECL, "restock") == ("recovery", "shown")
    assert d.rules_for(DECL, "survey") == ()  # a read is a query, not a move (C-K4)
    assert d.RULES["recovery"].settle_first and d.RULES["recovery"].judge_in_order
    delta = (0.0, 5.0)  # the estimate above, less its overcatch
    held = {n: d.holds(d.RULES[n], delta) for n in d.rules_for(DECL, "harvest")}
    assert held == {"overcatch_guard": True, "stock_guard": False, "shown": True}
    assert [d.holds(d.RULES["recovery"], (0.0, x)) for x in (-2.0, -1.0, -0.75, 0.0)] == [
        True,
        True,
        False,
        False,
    ]


@pytest.mark.parametrize(
    "plant, match",
    [
        ({"rules": {"wide": Rule("directional", (1.0, 0.0, 1.0))}}, "'wide' names an absent"),
        ({"entries": {"harvest": ("nothing",)}}, "undeclared rule 'nothing'"),
        ({"entries": {"trawling": ("stock_guard",)}}, "undeclared action 'trawling'"),
        ({"entries": {"survey": ("stock_guard",)}}, "'survey' is a read"),
        ({"entries": {"harvest": ("shown",)}}, "'shown' is universal and named"),
        ({"universal": ("nothing",)}, "undeclared rule 'nothing'"),
    ],
)
def test_c_p3_5_and_c_k4_3_a_malformed_rule_or_binding_is_refused(plant, match):
    with pytest.raises(ValueError, match=match):
        d.check_rules(DECL, **plant)


def test_c_p3_5_a_fourth_form_rule_needs_a_positive_coefficient_and_scale():
    for c, s in ((0.0, 2.0), (0.5, 0.0)):
        with pytest.raises(ValueError, match="'bad'"):
            d.FourthForm("bad", (0.0, 1.0), c, s)


# Roles (C-P5, C-K1; S4)


def test_c_p5_1_and_c_p5_3_the_roles_are_declared_and_mapped():
    assert d.ROLES and len(set(d.ROLES)) == len(d.ROLES)
    assert set().union(*DECL.roles.mu.values()) == set(d.ROLES)


def test_c_p5_2_the_roles_part_holds_no_identity():
    assert [f.name for f in fields(Roles)] == ["mu", "grants"]
    assert not set(d.ACTORS) & set(DECL.roles.mu)


def test_the_roles_each_actor_holds():
    held = {s: d.roles_of(d.actor(s)) for s in d.ACTORS}
    assert held == {
        "warden": {"warden"},
        "skipper-1": {"skipper"},
        "skipper-2": {"skipper"},
        "scientist": {"assessor"},
        "harbour-master": {"warden", "assessor"},
        "visitor": set(),
    }


def test_c_k1_3_every_action_has_a_declared_grant():
    DECL.check_grants()
    granted = {name for _, name, _ in DECL.roles.grants}
    assert granted == {a.name for a in DECL.actions} | {A_Y}
    for grant in (("captain", "harvest", "open"), ("warden", "fly", "open")):
        bad = replace(DECL, roles=Roles(DECL.roles.mu, DECL.roles.grants | {grant}))
        with pytest.raises(ValueError, match="C-K1: grant"):
            bad.check_grants()


@pytest.mark.parametrize(
    "actor, action, stage, allowed",
    [
        ("skipper-1", "harvest", "open", True),
        ("skipper-1", "harvest", "closed", False),  # C-K1.4: the grant names its stage
        ("warden", "open_season", None, True),
        ("skipper-1", "open_season", None, False),
        ("scientist", "restock", "open", True),  # C-K1.5: a grant with no role
        ("visitor", "restock", "open", False),  # C-P5.3: an actor mapped to no role
        ("skipper-2", "survey", "open", False),  # C-K1.7: a read granted to some roles
        ("scientist", "survey", "closed", True),
        ("warden", "survey", "closed", True),
        ("warden", "survey", "open", False),
        ("harbour-master", A_Y, None, True),
        ("skipper-1", A_Y, None, False),
    ],
)
def test_c_k1_5_and_c_p5_4_role_membership_of_role_action_stage(actor, action, stage, allowed):
    assert DECL.holds(d.roles_of(d.actor(actor)), action, stage) is allowed


def _guarded(reads):
    cond = (*DECL.conditions, Condition("planted", lambda x: True, frozenset(reads)))
    acts = tuple(
        replace(a, guards=(*a.guards, ("MUST", "planted"))) if a.name == "harvest" else a
        for a in DECL.actions
    )
    return replace(DECL, conditions=cond, actions=acts)


def _metrics(*more):
    return replace(DECL, metric=Metrics((*DECL.metric.metrics, *more)))


def _weighting():
    rule = Rule("directional", (1.0, 0.0, 1.0))
    acts = tuple(replace(a, rule=rule) if a.name == "harvest" else a for a in DECL.actions)
    return replace(DECL, actions=acts)


@pytest.mark.parametrize(
    "plant",
    [
        lambda: _guarded({"tide"}),  # an undeclared kind (C-K2.3)
        lambda: _guarded({"warden"}),  # a role name (C-K2.1)
        lambda: _guarded(()),  # nothing observed (C-K2.3)
        lambda: _metrics(Metric("tide", ("tide",), as_real, 0.0)),  # C-K3.3
        lambda: _metrics(Metric("overcatch", ("stock",), as_real, 0.0)),  # C-P3.3
        _weighting,  # C-P3.5
    ],
)
def test_gap_e1a_g2_spec_assembles_malformed_conditions_metrics_and_weightings(plant):
    """E1a-G2: spec/ assembles each plant, which the contracts refuse at assembly."""
    plant().check_grants()
