"""Route choice and its sequences (WP35-C3, D-2; default 2).

The game is drawn from ``tests/contract_examples/route_choice.py`` by reading it, not importing it:
three travellers, each a case with one fact, its route; a route's cost is its load; one directional
rule per traveller's move, weighted at the mover's own cost (C-P3.5, C-K4.7). The contract example
plays the blocks alone; here the game is bound to the emulated world (a registry the sensor reads, the
kit's actuator, and a custodian who allows every draft) so that it resolves through the evaluator as
the driver needs. ``EXACT`` is the exact variant; ``route_ordinal.py`` plays the same calls under the
ordinal weights.

``rules`` starts with every traveller on r1 and reaches: a move that lowers the mover's cost, one of
zero change (admitted under the directional form), one that raises it (refused as improvement rule
broken, naming the move), a move judged on the traveller its action names and not the one it moves,
a case the rig does not hold (refused at its index, C-B5.6, C-B5.7), and, last, a route outside the
two (entry's malformed draft, C-B5.29) and an action no one declares.
"""

from functional import base as ex
from functional.base import Pos, Who
from functional.evaluate import Evaluator
from game_app import Game
from logical import components
from logical.components import BASE
from logical.declarations import Action, GameDeclaration, Metric, Metrics, Rule, declares
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

TRAVELLERS, ROUTES, STAGE = ("a", "b", "c"), ("r1", "r2"), "choosing"
EXACT, ORDINAL = (1, 1, 1), (1, 2, 3)
START = dict.fromkeys(TRAVELLERS, "r1")


def _load(cases, route):
    return sum(1 for v in cases.values() if v["route"] == route)


def declaration():
    """The declarations of both variants, as ``route_choice.declaration()`` builds them."""
    actions = tuple(
        Action(
            f"move_{t}",
            frozenset({"route"}),
            (STAGE,),
            declares("route"),
            valid=lambda p: p.get("route") in ROUTES,
            rule=Rule("directional", tuple(float(u == t) for u in TRAVELLERS)),
        )
        for t in TRAVELLERS
    )
    metrics = Metrics(tuple(Metric(f"cost {t}", ("route",), eps=0.0) for t in TRAVELLERS))
    return GameDeclaration(
        "route choice",
        actions,
        lambda action, at, p: Pos(STAGE),
        {STAGE: {"route"}},
        metric=metrics,
        sigma_reads="all",
    )


def measures(weights):
    """Traveller k's cost: its weight times the load of its own route."""
    return tuple(
        (lambda cases, t=t, w=w: w * _load(cases, cases[t]["route"]))
        for t, w in zip(TRAVELLERS, weights, strict=True)
    )


def identify(i):
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    return {"actor": Who("traveller"), "verdict": ex.ALLOWED}


def run_of(weights):
    """A fresh run of the game under ``weights``, in the ``Run`` form the driver takes."""

    class Run:
        def __init__(self):
            self.decl = declaration()
            self.world = EmulatedWorld({(t, "route"): r for t, r in START.items()})
            registry = Sensor("registry", self.world, procedure="registry lookup")
            binding = emulated_bind(
                self.decl,
                [registry],
                Actuator(self.decl, self.world),
                components.Custodian(identify, None),
                oracle_calls=components.oracle_calls(measures(weights)),
            )
            self.ev = Evaluator(binding, **BASE)
            self.x = {"world": {}, "held": ex.HeldState({t: Pos(STAGE) for t in TRAVELLERS})}

        def grow(self):
            """The registry has no motion of its own."""

    return Run


def reading(v):
    """The mover's own change in cost, from the estimate its rule read; none where none ran."""
    estimate, act = v.get("metric evaluation.estimate"), v["request.draft"]
    if not isinstance(estimate, ex.Estimated) or not act.action.startswith("move_"):
        return None
    return estimate.delta[TRAVELLERS.index(act.action[-1])]


GAME = Game("route choice", "a", run_of(EXACT), reading)
SEQUENCES = {
    "rules": [
        ("move_a", {"params": {"route": "r2"}}),
        ("move_b", {"case": "b", "params": {"route": "r2"}}),
        ("move_c", {"case": "c", "params": {"route": "r2"}}),
        ("move_a", {"case": "b", "params": {"route": "r1"}}),
        ("move_c", {"case": "c", "params": {"route": "r2"}}),
        ("move_a", {"case": "d", "params": {"route": "r1"}}),
        ("move_b", {"case": "b", "params": {"route": "r3"}}),
        ("move_d", {"case": "a", "params": {"route": "r1"}}),
    ],
}
