"""A game with two configured potentials, played against the metrics contract: rules on a move's expected change.

One case, ``site``, at the stage ``open``, with three variables ``v1`` to ``v3``. The three metrics ``m1`` to ``m3``
are each the value of one variable, so a move that sets the variables sets the change in each metric exactly. The
game configures two potentials, each a weighting over its metrics with nonnegative weights, so each is a function
from the metrics to the nonnegative reals (C-P3.8): ``P = m1 + m2`` and ``Q = 2 m2 + m3``.

Two admissibility rules are asked of a move's expected change in a potential:

- rule (i): admitted only if the expected change is nonpositive;
- rule (ii): admitted only if the expected change is at most minus a declared positive coefficient ``c`` times a
  declared positive scale ``s``. Here ``c = 0.5`` and ``s = 2.0``, so the bound is ``-1.0``. A change of zero, or one
  between the bound and zero, is refused; a change at the bound or below it is admitted.

Every expected verdict below comes from those two rules as stated, never from the code. The planted changes are
binary fractions, so the weighted sums are exact. A case that today's specification cannot write, or does not
enforce, is marked ``xfail(strict=True)`` with its gap: the contract clause and the symbol of ``spec/``.
"""

from __future__ import annotations

from collections.abc import Mapping

import pytest
from functional import base as ex
from functional.base import Act, Pos
from logical import components, oracles
from logical import declarations as decl

CASE = "site"
STAGE = "open"
VARIABLES = ("v1", "v2", "v3")
BEFORE = (4.0, 4.0, 4.0)
"""The variables' values the move starts from: each metric is 4."""
P = (1.0, 1.0, 0.0)
"""The first potential's weighting over m1 to m3."""
Q = (0.0, 2.0, 1.0)
"""The second potential's weighting over m1 to m3."""
POTENTIALS = {"P": P, "Q": Q}
C, S = 0.5, 2.0
"""Rule (ii)'s declared coefficient and scale: the bound on the expected change is -C * S = -1.0."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """Every move leaves the case open."""
    return Pos(STAGE)


def game(*rules: tuple[str, object], metrics: tuple[str, ...] = ("m1", "m2", "m3")):
    """The declaration: one write action per (name, rule), each setting v1 to v3 to its parameters."""
    actions = tuple(
        decl.Action(
            name,
            frozenset(VARIABLES),
            (STAGE,),
            decl.declares(*VARIABLES),
            rule=rule,
        )
        for name, rule in rules
    )
    part = decl.Metrics(tuple(decl.Metric(m, VARIABLES, eps=10.0) for m in metrics))
    return decl.GameDeclaration("potentials", actions, tau, {STAGE: set(VARIABLES)}, metric=part)


# each metric is its own variable's value
MEASURES = tuple(lambda cases, k=k: cases[CASE][k] for k in VARIABLES)
# each potential is a metric of its own: P and Q computed from the variables
AS_METRICS = (
    lambda cases: cases[CASE]["v1"] + cases[CASE]["v2"],
    lambda cases: 2 * cases[CASE]["v2"] + cases[CASE]["v3"],
)


def play(d, action: str, after: tuple[float, ...], measures=MEASURES):
    """One move through the contract's blocks (C-B5.10's estimate, then the rule): the verdict and the estimate."""
    positions = {CASE: Pos(STAGE)}
    seen = {(CASE, k): ex.Read(v, 1, "gauge", 0) for k, v in zip(VARIABLES, BEFORE, strict=True)}
    u = Act(action, CASE, dict(zip(VARIABLES, after, strict=True)))
    questions = oracles.questions_for(d, positions, seen, u)
    raw = components.oracle_calls(measures)({"questions": questions})["raw"]
    estimate = components.metric_evaluation(d)({"raw": raw})["estimate"]
    verdict = components.rule_check(d)({"move": u, "estimate": estimate})["verdict"]
    return verdict, estimate


def weighted(nu: tuple[float, ...], after: tuple[float, ...]) -> float:
    """The planted change in a potential: its weighting on the change in each metric (each metric is its variable)."""
    return sum(n * (a - b) for n, a, b in zip(nu, after, BEFORE, strict=True))


def admitted(verdict: ex.Ruling, action: str) -> bool:
    """Whether the verdict admits the move; a refusal must be the rule's own, naming the action."""
    if verdict.status == "allowed":
        return True
    assert verdict.kinds == ("improvement rule broken",)
    assert verdict.names == (action,)
    return False


def test_each_configured_potential_is_nonnegative_on_every_planted_state():
    states = [BEFORE, *(after for _, after, _, _ in RULE_I), *(after for _, after, _, _ in RULE_II)]
    for nu in POTENTIALS.values():
        assert all(n >= 0 for n in nu)
        assert all(sum(n * v for n, v in zip(nu, state, strict=True)) >= 0 for state in states)


# --- rule (i): admitted only if the expected change is nonpositive ----------------------------------

# (potential, the variables after the move, the change in that potential, admitted)
RULE_I = [
    ("P", (3.0, 4.0, 4.0), -1.0, True),
    ("P", (5.0, 3.0, 4.0), 0.0, True),
    ("P", (4.0, 5.0, 4.0), 1.0, False),
    ("Q", (4.0, 4.0, 3.0), -1.0, True),
    ("Q", (4.0, 5.0, 2.0), 0.0, True),
    ("Q", (9.0, 4.0, 5.0), 1.0, False),
]


@pytest.mark.parametrize(("potential", "after", "change", "expected"), RULE_I)
def test_rule_i_admits_a_move_exactly_when_its_change_in_the_potential_is_nonpositive(
    potential, after, change, expected
):
    nu = POTENTIALS[potential]
    assert weighted(nu, after) == change  # the planted case is what it says
    d = game(("move", decl.Rule("directional", nu)))
    verdict, estimate = play(d, "move", after)
    assert estimate.delta == tuple(a - b for a, b in zip(after, BEFORE, strict=True))
    assert admitted(verdict, "move") is expected


def test_rule_i_under_each_potential_is_a_fact_of_the_action_that_names_it():
    d = game(("move_p", decl.Rule("directional", P)), ("move_q", decl.Rule("directional", Q)))
    after = (4.0, 5.0, 2.0)  # P rises by 1, Q is unchanged
    assert not admitted(play(d, "move_p", after)[0], "move_p")
    assert admitted(play(d, "move_q", after)[0], "move_q")


# --- rule (i) under two potentials at once ------------------------------------------------------------

# (the variables after the move, the change in P, the change in Q, admitted: neither potential rises)
BOTH = [
    ((3.0, 4.0, 4.0), -1.0, 0.0, True),
    ((3.0, 3.0, 4.0), -2.0, -2.0, True),
    ((4.0, 5.0, 2.0), 1.0, 0.0, False),
    ((3.0, 4.0, 5.0), -1.0, 1.0, False),
]


@pytest.mark.xfail(
    strict=True,
    raises=AttributeError,
    reason="gap: C-K4's interface names one improvement rule for each action, and "
    "spec/logical/declarations.py::Action.rule holds one Rule; two rules given to one action are not read "
    "as rules (spec/logical/oracles.py::rule_holds reads rule.form)",
)
@pytest.mark.parametrize(("after", "change_p", "change_q", "expected"), BOTH)
def test_rule_i_under_both_potentials_at_once_admits_a_move_only_if_neither_rises(
    after, change_p, change_q, expected
):
    assert (weighted(P, after), weighted(Q, after)) == (change_p, change_q)
    both = (decl.Rule("directional", P), decl.Rule("directional", Q))
    d = game(("move", both))
    assert admitted(play(d, "move", after)[0], "move") is expected


@pytest.mark.parametrize(("after", "change_p", "change_q", "expected"), BOTH)
def test_both_potentials_at_once_hold_today_when_each_is_declared_as_a_metric_under_the_elementwise_form(
    after, change_p, change_q, expected
):
    """The one way today's forms put a move under two potentials: the game's metrics are the potentials themselves,
    and the elementwise rule binds every metric, so the game can then have no metric outside them."""
    d = game(("move", decl.Rule("elementwise")), metrics=("P", "Q"))
    verdict, estimate = play(d, "move", after, AS_METRICS)
    assert estimate.delta == (change_p, change_q)
    assert admitted(verdict, "move") is expected


# --- rule (ii): admitted only if the expected change is at most -C * S ------------------------------

# (potential, the variables after the move, the change in that potential, admitted)
RULE_II = [
    ("P", (2.0, 4.0, 4.0), -2.0, True),
    ("P", (2.75, 4.0, 4.0), -1.25, True),  # just inside the bound
    ("P", (3.0, 4.0, 4.0), -1.0, True),  # at the bound
    ("P", (3.25, 4.0, 4.0), -0.75, False),  # just outside the bound
    ("P", (5.0, 3.0, 4.0), 0.0, False),
    ("P", (4.0, 5.0, 4.0), 1.0, False),
    ("Q", (4.0, 4.0, 2.75), -1.25, True),  # just inside the bound
    ("Q", (4.0, 4.0, 3.25), -0.75, False),  # just outside the bound
    ("Q", (4.0, 5.0, 2.0), 0.0, False),
    ("Q", (9.0, 4.0, 5.0), 1.0, False),
]


def coefficient_rule(nu: tuple[float, ...]) -> decl.Rule:
    """Rule (ii) in the form this check asks for: the weighting nu, with the declared coefficient and scale."""
    return decl.Rule("directional with coefficient", nu, coefficient=C, scale=S)  # type: ignore[call-arg]


@pytest.mark.xfail(
    strict=True,
    raises=TypeError,
    reason="gap: C-P3.5 and C-K4.3 allow three forms (elementwise, directional, inform only) and no fourth, and "
    "admit a change of zero; spec/logical/declarations.py::Rule has no coefficient or scale and "
    "spec/logical/declarations.py::FORMS no strict form, so rule (ii) cannot be written",
)
@pytest.mark.parametrize(("potential", "after", "change", "expected"), RULE_II)
def test_rule_ii_admits_a_move_exactly_when_its_change_is_at_most_minus_the_coefficient_times_the_scale(
    potential, after, change, expected
):
    nu = POTENTIALS[potential]
    assert weighted(nu, after) == change
    d = game(("move", coefficient_rule(nu)))
    assert admitted(play(d, "move", after)[0], "move") is expected


def test_rule_ii_is_not_rule_i_on_the_planted_cases():
    """The two rules differ exactly on the changes from the bound (exclusive) to zero (inclusive)."""
    differ = [change for _, _, change, ok in RULE_II if ok != (change <= 0)]
    assert differ == [-0.75, 0.0, -0.75, 0.0]


# --- a rule outside the three forms ---------------------------------------------------------------------


@pytest.mark.xfail(
    strict=True,
    reason="gap: C-K4.3 refuses a rule outside the three forms, naming it; spec/logical/declarations.py::Rule "
    "and spec/logical/declarations.py::GameDeclaration accept any form",
)
def test_a_rule_outside_the_three_forms_is_refused_at_assembly():
    with pytest.raises(ValueError, match="strict"):
        game(("move", decl.Rule("strict", P)))


def test_today_a_rule_outside_the_three_forms_admits_a_move_that_raises_the_potential():
    """Pins today: rule_holds reads a form it does not know as inform only, so the move is admitted."""
    d = game(("move", decl.Rule("strict", P)))
    after = (4.0, 5.0, 4.0)
    assert weighted(P, after) == 1.0
    assert play(d, "move", after)[0].status == "allowed"
