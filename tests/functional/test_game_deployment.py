"""The synthetic game rig (R-10): section 6's reading exercised on a shared work queue.

Each test is named for what it shows, so that the functional requirements can cite it (D-4). Section
6.7's conditions are asserted as diagnostics of a run (the conditions held, and here is what
followed), never as a guarantee of the game; a run whose conditions fail still evaluates.
"""

import random
from itertools import pairwise

import pytest
from functional.base import BASE, Act, Permissible
from functional.evaluate import Evaluator
from functional.examples import game as g
from support.hookup import drop, keep, own

ZERO = (0, 0, 0)
WORKER, REVIEWER = frozenset({"worker"}), frozenset({"reviewer"})


def test_the_deployment_supplies_every_analysis_datum_of_section_6_5():
    floor = g.Floor()
    data = floor.analysis_data()
    assert tuple(data) == g.ANALYSIS_DATA  # the ten data, in section 6.5's order
    roles = {a: r for a, (_, r) in data["players"].items()}  # claims, so ρ and the player types
    assert roles == {"ana": WORKER, "bo": WORKER, "cy": REVIEWER}
    assert data["strategies"] is g.better_replies
    world = data["world dynamics"]  # each datum is the object that acts in the run
    assert world["outside change"] == floor.law and world["K_ext"] == g.K == ("defects",)
    assert world["declared_writes"] == floor.declared_writes and world["actuate"] == floor.actuate
    assert world["dispositions"] == "answer" and data["affordance"] == frozenset()
    shock = g.Floor(outside=1).law(g.x0()["world"], random.Random(0))
    ((key, value),) = shock.change.items()  # one more defect on one record, within K_ext
    assert value == g.x0()["world"][key][0] + 1 and shock.disposition == "answer"
    assert data["weights"] == g.LAMBDA and all(nu == g.LAMBDA for nu in g.NU.values())
    q = {"stages": {"c1": "review"}, "defects": {"c1": 2}}
    assert [o(q) for o in data["measure behaviour"]] == [1, 1, 2]  # functions of their inputs
    assert data["interleaving"] == {"psi": g.uniform, "lag": 0, "every": 4, "seed": 0}
    assert data["initial state"] == g.x0() and g.potential(g.ex_metrics(g.x0())) == 22
    assert data["persistence"] == {"persisting hookup bound": True, "N_B": ()}
    _, out = Evaluator(floor.binding(), **BASE).resolve(g.x0(), g.ask("ana", Act("take", "c1")))
    seen = {k: (r.value, r.token) for k, r in out["observation.observation"].items()}
    assert data["observer's fidelity"] == floor.observation and seen == g.x0()["world"]  # exact
    assert out["observation.afforded"] is True


@pytest.mark.parametrize(("bind", "bound"), [(keep, True), (own, True), (drop, False)])
def test_the_persisting_hookup_datum_follows_the_binding_the_evaluation_uses(bind, bound):
    floor = g.Floor()
    data = floor.analysis_data(bind(floor.binding(), floor))
    assert data["persistence"] == {"persisting hookup bound": bound, "N_B": ()}
    assert tuple(data) == g.ANALYSIS_DATA


def test_a_default_call_of_the_analysis_data_equals_one_with_the_floor_s_own_binding():
    floor = g.Floor()
    assert floor.analysis_data() == floor.analysis_data(floor.binding())


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_with_exact_estimates_and_nu_equal_to_lambda_the_residual_is_zero_and_the_potential_falls(
    seed,
):
    p = g.play(g.Floor(seed=seed))
    windows = g.windows(p.record)
    assert len(windows) >= 3 and all(w.residual == ZERO for w in windows)  # Proposition 7 (a)
    assert any(w.expected != ZERO for w in windows)
    assert all(g.potential(w.expected) >= 0 for w in windows)  # Proposition 7 (b)
    measured = [g.potential(L) for L, _ in g.measured(p.record)]
    assert measured == sorted(measured, reverse=True) and measured[0] == 22 and measured[-1] == 0
    assert g.measured(p.record) == g.measured_from_replies(p)  # events and replies agree


def test_the_analysis_reads_the_run_s_own_record_and_gives_the_same_numbers_with_the_hookup_unbound(
    monkeypatch,
):
    bound = g.play(g.Floor(seed=1))
    own = g.Floor.binding
    monkeypatch.setattr(g.Floor, "binding", lambda self: drop(own(self)))
    unbound = g.play(g.Floor(seed=1))
    assert bound.floor.store and unbound.floor.store == []  # nothing is persisted on the second run
    assert unbound.record == bound.record  # the events the resolutions raised, whole
    assert (
        g.measured(unbound.record) == g.measured(bound.record) == g.measured_from_replies(unbound)
    )
    assert g.windows(unbound.record) == g.windows(bound.record) and g.windows(unbound.record)
    assert g.diagnose(unbound).failed == () and unbound.record == tuple(bound.floor.store)


def test_the_expected_reduction_counts_only_the_estimates_of_actuated_actions():
    floor = g.Floor()
    ev, x = Evaluator(floor.binding(), **BASE), g.x0()
    moves = [
        ("cy", Act(g.A_Y)),
        ("ana", Act("take", "c2")),
        ("ana", Act("fix", "c2", {"defects": 2})),
    ]
    resolutions = []
    for actor, u in [*moves, ("bo", Act("submit", "c2")), ("cy", Act(g.A_Y))]:
        x, values = ev.resolve(x, g.ask(actor, u))
        resolutions.append(values)
    record = g.record(resolutions)
    rule_refused = [z for z in record if z.env.kind == "refusal" and z.env.n == 2]
    assert rule_refused and rule_refused[0].payload["decision"].refusals[0][0] == "rule check"
    (w,) = g.windows(record)  # the refused fix's estimate (+2 defects) is left out
    assert w.expected == (2, -1, 0) and w.residual == ZERO


def test_finite_improvement_held_and_better_replies_reached_an_admissible_equilibrium():
    p = g.play(g.Floor())
    assert len(g.reachable(p.floor)) == 100  # finitely many states, so finitely many values of J
    d = g.diagnose(p)
    assert d.failed == ()  # the conditions held, and what followed:
    assert d.followed == dict.fromkeys(d.followed, True)  # descent, then no improving move
    assert g.improving(p.floor, p.trajectory[-1]) == []  # an admissible-local minimiser of J
    assert len(p.floor.store) == sum(
        len(v["raise events.events"]) for v in p.resolutions
    )  # listings: none
    assert g.potential(g.ex_metrics(p.trajectory[-1])) == 0  # here also global; not claimed


def test_a_bad_game_stops_at_a_rest_point_of_its_rule_that_is_not_an_admissible_equilibrium():
    p = g.play(g.Floor(queue=g.WorkQueue(nu=dict.fromkeys(g.TAU, (-1, -1, -1)))))
    assert p.trajectory[-1]["held"].sigma == g.x0()["held"].sigma  # it runs, and nothing moves
    d = g.diagnose(p)
    assert d.failed == ("directional rules with ν = λ",)
    assert d.followed["rest point under the rule"] and not d.followed["admissible equilibrium"]
    assert ("ana", Act("take", "c1")) in g.improving(p.floor, p.trajectory[-1])  # in U_α; J falls


def test_with_outside_change_the_residual_appears_the_potential_rises_and_the_run_still_evaluates():
    p = g.play(g.Floor(outside=0.5))
    assert any(s.change for s in p.shocks) and len(p.resolutions) == len(p.trajectory) - 1
    assert any(w.residual != ZERO for w in g.windows(p.record))
    measured = [g.potential(L) for L, _ in g.measured(p.record)]
    assert any(b > a for a, b in pairwise(measured))  # the measured potential rose
    d = g.diagnose(p)
    assert {"no outside change raises J∘ex", "λᵀRes_j ≤ 0 in every window"} <= set(d.failed)
    assert not d.followed["J∘ex non-increasing"]


def test_with_stale_listings_moves_are_wasted_yet_the_conditions_hold_and_no_residual_appears():
    p = g.play(g.Floor(lag=2))
    assert max(p.ages) == 2 and 0 in p.ages[3:]  # stale listings, and fresh ones after a refusal
    assert any(not isinstance(v["decide.decision"], Permissible) for v in p.resolutions)
    d = g.diagnose(p)
    assert d.failed == () and d.weakened["wasted moves"] > 0  # 6.7's weakening, not a failure
    assert d.followed["admissible equilibrium"]
    assert all(w.residual == ZERO for w in g.windows(p.record))


def test_marden_s_dynamics_condition_holds_on_the_reachable_states_and_fails_under_outside_change():
    floor = g.Floor()
    states = g.reachable(floor)
    assert list(g.marden(floor, states)) == []
    *_, before, after = next(g.marden(floor, states, g.defect_on("c2")))
    assert after > before


def test_proposition_6_each_player_s_utility_change_is_the_potential_change():
    ev = Evaluator(g.Floor().binding(), **BASE)
    x, _ = ev.resolve(g.x0(), g.ask("ana", Act("take", "c2")))
    menu = [*g.menu(WORKER, x, g.WorkQueue().grants), Act("approve", "c2"), Act(g.A_Y), None]
    phi = [g.phi(ev, x, "ana", u) for u in menu]
    utility = {(b, k): g.utility(ev, x, "ana", u, b) for b in g.ACTORS for k, u in enumerate(menu)}
    for b in g.ACTORS:  # the identity 6.4 states: common utilities, so J ∘ ex is exact
        for i in range(len(menu)):
            assert all(utility[b, k] - utility[b, i] == phi[i] - phi[k] for k in range(len(menu)))
    none = g.successor(ev, x, "ana", None)
    assert g.successor(ev, x, "ana", Act("approve", "c2")) == none  # (a) outside U_α
    assert g.successor(ev, x, "ana", Act("fix", "c2", {"defects": 2})) == none  # (a) rule refused
    assert phi[-2] == phi[-1]  # (b) the assessment is neutral
    gains = set()
    for i, u in enumerate(menu[:-3]):  # (c) under exactness, the estimate predicts the deviation
        _, out = ev.resolve(x, g.ask("ana", u))
        if out["actuate.move_result"] and out["actuate.move_result"].kind in g.ACTUATED:
            gains.add(g.potential(out["metric evaluation.estimate"][1]))
            assert g.potential(out["metric evaluation.estimate"][1]) == phi[i] - phi[-1]
    assert gains == {-2, -1, 0}  # take, submit (waiting counts), and a fix that changes nothing


def test_an_assessment_s_permissible_decision_carries_the_assessment_s_reads_and_actuate_stale_tests_them():
    ev, x = Evaluator(g.Floor().binding(), **BASE), g.x0()
    _, out = ev.resolve(x, g.ask("cy", Act(g.A_Y)))
    d, metrics = out["decide.decision"], out["metric evaluation.metrics"]
    assert isinstance(d, Permissible) and metrics.within == (
        False,
        True,
        False,
    )  # none waits: ε = 0
    assert set(metrics.reads["tokens"]) == set(x["world"])  # the assessment read every record
    # DEP-11: the permissible decision carries them, so they persist
    for key, value in metrics.reads.items():
        assert value.items() <= d.reads[key].items()
    key = next(iter(x["world"]))  # an outside change to one record it read, before actuation
    _, out = ev.resolve(x, g.ask("cy", Act(g.A_Y), g.Shock({key: x["world"][key][0] + 1})))
    assert out["actuate.move_result"].kind == "stale"


def test_an_actuation_event_carries_the_move_result_and_the_case_s_new_position():
    x, out = Evaluator(g.Floor().binding(), **BASE).resolve(g.x0(), g.ask("ana", Act("take", "c1")))
    actuation = [e for e in out["raise events.events"] if e.kind == "actuation"]
    assert [e.payload for e in actuation] == [
        {
            "move_result": out["actuate.move_result"],
            "position": x["held"].sigma["c1"],
        }  # σ⁺_c (spec 2.4)
    ]
    assert x["held"].sigma["c1"].stage == "doing"


def test_a_grant_of_the_assessment_at_no_case_lets_only_that_role_measure():
    grants = {t for t in g.GRANTS if t[1] != g.A_Y} | {("reviewer", g.A_Y, None)}  # a_y at ∅
    ev = Evaluator(g.Floor(queue=g.WorkQueue(grants=frozenset(grants))).binding(), **BASE)
    for actor, ok in [("cy", True), ("ana", False)]:  # cy reviews; ana works
        _, out = ev.resolve(g.x0(), g.ask(actor, Act(g.A_Y)))
        assert isinstance(out["decide.decision"], Permissible) is ok, actor
        assert (out["role check.verdict"].status == "allowed") is ok


def test_a_non_default_grant_set_changes_the_menu_and_the_better_replies_with_the_role_check():
    no_take = frozenset(t for t in g.GRANTS if t[1] != "take")  # workers may no longer take
    x, floor = g.x0(), g.Floor(queue=g.WorkQueue(grants=no_take))
    assert any(u.action == "take" for u in g.menu(WORKER, x, g.WorkQueue().grants))
    assert not any(u.action == "take" for u in g.menu(WORKER, x, no_take))
    default = g.better_replies(g._quiet(g.Floor()), x, "ana")
    assert default and all(u.action == "take" for u in default)  # on x0 only taking helps
    assert g.better_replies(g._quiet(floor), x, "ana") == []  # the analysis reads the game's Γ


def test_a_star_role_grant_puts_the_action_on_a_declared_role_s_menu_and_not_an_actor_without_a_role():
    only_star = frozenset({("*", "take", "*")})
    x = g.x0()
    assert any(u.action == "take" for u in g.menu(WORKER, x, only_star))
    assert any(u.action == "take" for u in g.menu(REVIEWER, x, only_star))
    assert g.menu(frozenset(), x, only_star) == []
