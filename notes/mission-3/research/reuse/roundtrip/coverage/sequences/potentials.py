"""The potentials game and its sequences (WP35-C4, D-2; default 2): estimates, and the rules they serve.

The game is drawn from ``tests/contract_examples/test_contract_potentials.py`` by reading it, not by
importing it: one case, ``site``, at the stage ``open``, with the variables ``v1`` to ``v3``, each 4 at the
start; the metrics ``m1`` to ``m3``, each its own variable's value, with an acceptable range of 10; and
two potentials, ``P = m1 + m2`` and ``Q = 2 m2 + m3``. Each write action sets the variables it is given
to its parameters, so a move's estimate is exactly the change it asks for. The actions are the test's
``move`` (rule (i) under P) and ``move_q`` (under Q), with ``start``, which opens the case, ``set``, which
no rule binds, and ``inform``, under the inform-only form, added so a sequence can play.

What measures each metric stands in for the test's oracle and answers from its inputs alone (C-B2.7):
the variable's value, except that it raises at 66 (a code failure) and times out at 77 (cannot be
determined); a negative value is a malformed measure output (C-B2.4).
"""

from functional import base as ex
from functional.base import Pos, Who
from functional.evaluate import Evaluator
from game_app import Game
from logical import components
from logical import declarations as decl
from logical.components import BASE
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

from sequences.coupled_gate import kinds

CASE, STAGE = "site", "open"
VARIABLES = ("v1", "v2", "v3")
START = dict.fromkeys(VARIABLES, 4.0)
P, Q = (1.0, 1.0, 0.0), (0.0, 2.0, 1.0)
FAULTS = {66.0: RuntimeError("broken"), 77.0: TimeoutError("late")}
"""The values at which what measures raises, and what it raises."""


def measure(k):
    def m(cases):
        v = cases[CASE][k]
        if v in FAULTS:
            raise FAULTS[v]
        return v

    return m


RULES = {
    "move": decl.Rule("directional", P),
    "move_q": decl.Rule("directional", Q),
    "inform": decl.Rule("inform only"),
    "set": None,
}


def declaration():
    """The test's ``game(("move", rule i under P), ("move_q", under Q))``, with ``start``, ``set`` and ``inform``."""
    writes = [
        decl.Action(name, frozenset(VARIABLES), (STAGE,), decl.declares(*VARIABLES), rule=rule)
        for name, rule in RULES.items()
    ]
    part = decl.Metrics(tuple(decl.Metric(f"m{i + 1}", VARIABLES, eps=10.0) for i in range(3)))
    return decl.GameDeclaration(
        "potentials",
        (decl.Action("start", at=(None,)), *writes),
        lambda action, at, p: Pos(STAGE),
        {STAGE: set(VARIABLES)},
        metric=part,
    )


def identify(i):
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    return {"actor": Who("planner"), "verdict": ex.ALLOWED}


class Run:
    """One run: the emulated world, one gauge over the variables, the game bound to it, the evaluator."""

    def __init__(self):
        self.decl = declaration()
        self.world = EmulatedWorld({(CASE, k): v for k, v in START.items()})
        sensor = Sensor("gauge", self.world, {k: k for k in VARIABLES}, procedure="gauge reading")
        binding = emulated_bind(
            self.decl,
            [sensor],
            Actuator(self.decl, self.world),
            components.Custodian(identify, None),
            oracle_calls=components.oracle_calls(tuple(measure(k) for k in VARIABLES)),
        )
        self.ev = Evaluator(binding, **BASE)
        self.x = {"world": {}, "held": ex.HeldState({CASE: None})}

    def grow(self):
        self.world.apply(self.world.disturbance())


def _g(x):
    return f"{x:g}"


def estimated(v):
    """The kinds (as the coupled gate shows them), then the estimate's change in each metric, or none."""
    est = v.get("metric evaluation.estimate")
    delta = getattr(est, "delta", None)
    shown = [kinds(v) or "", "" if delta is None else ",".join(map(_g, delta))]
    return " ".join(s for s in shown if s) or None


def to(*after):
    return {"params": dict(zip(VARIABLES, after, strict=True))}


GAME = Game("potentials", CASE, Run, estimated)
SEQUENCES = {
    "estimates": [
        ("move", to(5.0, 4.0, 4.0)),
        ("start", {}),
        ("set", to(5.0, 4.0, 4.0)),
        ("move", to(4.0, 4.0, 4.0)),
        ("move", to(4.0, 6.0, 4.0)),
        ("move", to(4.0, 4.0, -1.0)),
        ("move", to(4.0, 4.0, 66.0)),
        ("move", to(4.0, 4.0, 77.0)),
        ("inform", to(4.0, 4.0, 66.0)),
        ("move_q", to(4.0, 4.0, 3.0)),
        ("set", to(4.0, 4.0, 4.0)),
        ("move_q", to(4.0, 4.0, 3.0)),
    ],
    "rules": [
        ("start", {}),
        ("move", to(3.0, 4.0, 4.0)),
        ("move", to(4.0, 3.0, 4.0)),
        ("move", to(4.0, 4.0, 4.0)),
        ("move_q", to(4.0, 3.0, 5.0)),
        ("move_q", to(4.0, 3.0, 3.0)),
        ("set", to(4.0, 4.0, 4.0)),
        ("move", to(4.0, 5.0, 2.0)),
        ("move_q", to(4.0, 5.0, 2.0)),
        ("inform", to(5.0, 6.0, 3.0)),
    ],
}
