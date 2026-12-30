"""Route choice: travellers load shared routes, and a move is admitted only if it does not raise the mover's own cost.

Three travellers, each a case with one variable, its ``route`` (``r1`` or ``r2``). A route's cost rises with its
load, the travellers on it, so the cases interact through shared variables. There is one metric for each traveller,
its cost, and one move for each traveller (``move_a``, ``move_b``, ``move_c``) whose rule is directional with the
weights nu set to one at the mover's metric and zero elsewhere: the rule reads only the mover's own change in cost.
There are no roles, ledger, playbooks or couplings.

The two variants differ in the measures only. In the *exact* variant every traveller's cost is the load of its route,
and the potential ``phi`` (the sum over routes of load * (load + 1) / 2) changes by exactly the mover's change in
cost. In the *ordinal* variant traveller ``k`` scales the load by its own weight, so that the sign of the mover's
change in cost is the sign of the change in ``phi`` and the size is not. ``phi`` is the game's own: the contract
declares no potential, so it is written here, from the metrics' inputs, and never handed to the contract.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

from functional import base as ex
from functional.base import Act, Pos
from logical import components, oracles
from logical.declarations import Action, GameDeclaration, Metric, Metrics, Rule, declares

TRAVELLERS = ("a", "b", "c")
ROUTES = ("r1", "r2")
STAGE = "choosing"
EXACT = (1, 1, 1)
"""The weights of the exact variant: a traveller's cost is the load of its route."""
ORDINAL = (1, 2, 3)
"""The weights of the ordinal variant: a traveller's cost is its weight times the load."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: every move leaves the traveller choosing."""
    return Pos(STAGE)


VALUES = declares("route")
"""Each move declares the route it is given."""


def _valid(p: Mapping[str, object]) -> bool:
    return p.get("route") in ROUTES


def load(cases: Mapping[str, Mapping[str, object]], route: object) -> int:
    """The travellers on ``route`` in the cases."""
    return sum(1 for v in cases.values() if v["route"] == route)


def phi(routes: Mapping[str, str]) -> int:
    """The potential of a choice of routes: the sum over routes of load * (load + 1) / 2."""
    loads = [list(routes.values()).count(r) for r in ROUTES]
    return sum(n * (n + 1) // 2 for n in loads)


def declaration() -> GameDeclaration:
    """The declarations, the same for both variants: only the measures differ."""
    actions = tuple(
        Action(
            f"move_{t}",
            frozenset({"route"}),
            (STAGE,),
            VALUES,
            valid=_valid,
            rule=Rule("directional", tuple(float(u == t) for u in TRAVELLERS)),
        )
        for t in TRAVELLERS
    )
    # exact: computed from the state itself, so the range is zero
    metrics = Metrics(tuple(Metric(f"cost {t}", ("route",), eps=0.0) for t in TRAVELLERS))
    return GameDeclaration(
        "route choice", actions, tau, {STAGE: {"route"}}, metric=metrics, sigma_reads="all"
    )


def measures(weights: tuple[int, ...]) -> tuple[Callable[[Mapping], int], ...]:
    """The measures a rig is given: traveller k's cost is its weight times the load of its own route."""

    def cost(t: str, w: int) -> Callable[[Mapping], int]:
        return lambda cases: w * load(cases, cases[t]["route"])

    return tuple(cost(t, w) for t, w in zip(TRAVELLERS, weights, strict=True))


def play(
    routes: Mapping[str, str], mover: str, case: str, route: str, weights: tuple[int, ...]
) -> tuple[ex.Ruling, ex.Estimated | ex.Ruling]:
    """One move through the contract's blocks: the rule's verdict and the estimate it read.

    ``mover`` names the action (``move_<mover>``), ``case`` the traveller it moves to ``route``.
    """
    d = declaration()
    positions = {t: Pos(STAGE) for t in TRAVELLERS}
    seen = {
        (t, "route"): ex.Read(r, 1, "registry", 0, "registry lookup") for t, r in routes.items()
    }
    u = Act(f"move_{mover}", case, {"route": route})
    questions = oracles.questions_for(d, positions, seen, u)
    raw = components.oracle_calls(measures(weights))({"questions": questions})["raw"]
    estimate = components.metric_evaluation(d)({"raw": raw})["estimate"]
    verdict = components.rule_check(d)({"move": u, "estimate": estimate})["verdict"]
    return verdict, estimate
