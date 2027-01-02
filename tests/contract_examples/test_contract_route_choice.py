"""Route choice played against the metrics contract: which potential, exact or ordinal (Q6); the three rules.

Each test says what the contract does today. The potential ``phi`` is the game's own (``route_choice.phi``): the
contract declares none, so every comparison with it is made here.
"""

from __future__ import annotations

import itertools
from dataclasses import fields

import pytest
from functional import base as ex
from logical import declarations as decl

from contract_examples.route_choice import (
    EXACT,
    ORDINAL,
    ROUTES,
    TRAVELLERS,
    declaration,
    phi,
    play,
)

STATES = [dict(zip(TRAVELLERS, rs, strict=True)) for rs in itertools.product(ROUTES, repeat=3)]


def moves():
    """Every state, with each traveller moved to each route, as (state, traveller, route, state after)."""
    for state, t, r in itertools.product(STATES, TRAVELLERS, ROUTES):
        yield state, t, r, {**state, t: r}


def sign(x):
    return (x > 0) - (x < 0)


def own(weights, state, t, r):
    """The contract's verdict and the mover's own change in cost, for traveller ``t`` moving itself to ``r``."""
    verdict, estimate = play(state, t, t, r, weights)
    return verdict, estimate.delta[TRAVELLERS.index(t)]


def test_q6_exact_variant_each_movers_change_in_cost_equals_the_potentials_change():
    for state, t, r, after in moves():
        _, delta = own(EXACT, state, t, r)
        assert delta == phi(after) - phi(state)


def test_q6_ordinal_variant_signs_agree_and_sizes_do_not():
    sizes_differ = False
    for state, t, r, after in moves():
        _, delta = own(ORDINAL, state, t, r)
        d_phi = phi(after) - phi(state)
        assert sign(delta) == sign(d_phi)
        sizes_differ |= delta != d_phi
    assert sizes_differ


def test_q6_the_contract_admits_exactly_the_moves_that_do_not_raise_the_movers_cost_in_both_variants():
    admitted = {}
    for name, weights in (("exact", EXACT), ("ordinal", ORDINAL)):
        admitted[name] = set()
        for state, t, r, _ in moves():
            verdict, delta = own(weights, state, t, r)
            assert (verdict.status == "allowed") == (delta <= 0)
            if verdict.status == "allowed":
                admitted[name].add((tuple(state.items()), t, r))
            else:
                assert verdict.names == (f"move_{t}",)
                assert verdict.kinds == ("improvement rule broken",)
    assert admitted["exact"] == admitted["ordinal"]  # the contract does not tell the variants apart
    assert 0 < len(admitted["exact"]) < len(list(moves()))  # and the rule refuses some moves


def test_q6_nothing_in_the_declarations_or_the_estimate_names_a_potential():
    declared = (decl.GameDeclaration, decl.Metrics, decl.Metric, decl.Rule, decl.Action)
    names = {f.name for cls in declared for f in fields(cls)} | set(ex.Estimated._fields)
    assert not [n for n in names if "potential" in n or "phi" in n]
    assert [f.name for f in fields(decl.Metric)] == ["name", "beta", "cond", "eps"]
    assert declaration().metric.metrics[0].cond is decl.nonneg  # a range for a metric, and no more


def test_q6_a_move_that_leaves_the_movers_cost_unchanged_is_admitted_in_both_variants():
    state = {
        "a": "r1",
        "b": "r1",
        "c": "r2",
    }  # a moves from a load of 2 to a route that will hold 2
    for weights in (EXACT, ORDINAL):
        verdict, delta = own(weights, state, "a", "r2")
        assert delta == 0 and verdict.status == "allowed"
        assert phi({**state, "a": "r2"}) == phi(state)


def test_q6_a_move_is_judged_on_the_traveller_its_action_names_and_not_the_one_it_moves():
    state = {"a": "r1", "b": "r1", "c": "r2"}
    for weights in (EXACT, ORDINAL):
        verdict, estimate = play(state, "a", "b", "r2", weights)  # move_a, applied to b's case
        assert estimate.delta[TRAVELLERS.index("a")] < 0  # a gains by b's leaving the route
        assert estimate.delta[TRAVELLERS.index("b")] == 0  # b, the one moved, does not gain
        assert verdict.status == "allowed"  # and nothing ties move_a to a's case


def test_q6_best_response_play_ends_with_the_potential_falling_in_both_variants():
    for weights in (EXACT, ORDINAL):
        state = {"a": "r1", "b": "r1", "c": "r1"}
        potentials = [phi(state)]
        while True:
            better = [
                (t, r)
                for t, r in itertools.product(TRAVELLERS, ROUTES)
                if own(weights, state, t, r)[1] < 0
            ]
            if not better:
                break
            t, r = better[0]
            assert own(weights, state, t, r)[0].status == "allowed"
            state = {**state, t: r}
            potentials.append(phi(state))
        assert all(b < a for a, b in itertools.pairwise(potentials))
        assert len(potentials) > 1
        assert all(
            own(weights, state, t, r)[1] >= 0 for t, r in itertools.product(TRAVELLERS, ROUTES)
        )


def test_a_rule_outside_the_three_is_refused_naming_its_form():
    """C-K4.3: the rule is one of the three forms built, elementwise, directional or inform only (C-P3.5's fourth
    is not); a misspelt form is refused, not read as inform only."""
    for wrong in ("elementwize", "fourth"):
        outside = rf"C-K4\.3: the rule form '{wrong}' is not built"
        with pytest.raises(ValueError, match=outside):
            decl.Rule(wrong)
    for form in ("elementwise", "directional", "inform only"):
        assert decl.Rule(form).form == form
