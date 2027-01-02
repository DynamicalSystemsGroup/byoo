"""Two potentials at once (WP35-C4b, D-2; default 2): the potentials game with P and Q as its metrics.

``test_contract_potentials.py`` puts a move under two potentials in the one way today's forms allow: the
game's metrics are the potentials themselves, ``P = v1 + v2`` and ``Q = 2 v2 + v3``, and ``move`` carries
the elementwise rule, which binds every metric, so a move is admitted only if neither rises. The world,
the gauge, ``start`` and ``set`` are ``potentials.py``'s.
"""

from functional.evaluate import Evaluator
from game_app import Game
from logical import components
from logical import declarations as decl
from logical.components import BASE
from support.harness import emulated_bind
from support.world import Actuator

from sequences import potentials as pt

AS_METRICS = (
    lambda cases: cases[pt.CASE]["v1"] + cases[pt.CASE]["v2"],
    lambda cases: 2 * cases[pt.CASE]["v2"] + cases[pt.CASE]["v3"],
)


def declaration():
    """The test's ``game(("move", Rule("elementwise")), metrics=("P", "Q"))``, with ``start`` and ``set``."""
    writes = [
        decl.Action(
            name, frozenset(pt.VARIABLES), (pt.STAGE,), decl.declares(*pt.VARIABLES), rule=r
        )
        for name, r in (("move", decl.Rule("elementwise")), ("set", None))
    ]
    part = decl.Metrics(tuple(decl.Metric(m, pt.VARIABLES, eps=10.0) for m in ("P", "Q")))
    return decl.GameDeclaration(
        "two potentials",
        (decl.Action("start", at=(None,)), *writes),
        lambda action, at, p: pt.Pos(pt.STAGE),
        {pt.STAGE: set(pt.VARIABLES)},
        metric=part,
    )


class Run(pt.Run):
    """``potentials.Run`` with this declaration and the potentials as the measures."""

    def __init__(self):
        super().__init__()
        self.decl = declaration()
        binding = emulated_bind(
            self.decl,
            [
                pt.Sensor(
                    "gauge", self.world, {k: k for k in pt.VARIABLES}, procedure="gauge reading"
                )
            ],
            Actuator(self.decl, self.world),
            components.Custodian(pt.identify, None),
            oracle_calls=components.oracle_calls(AS_METRICS),
        )
        self.ev = Evaluator(binding, **BASE)


GAME = Game("two potentials", pt.CASE, Run, pt.estimated)
SEQUENCES = {
    "both": [
        ("start", {}),
        ("move", pt.to(3.0, 4.0, 4.0)),
        ("set", pt.to(4.0, 4.0, 4.0)),
        ("move", pt.to(3.0, 3.0, 4.0)),
        ("set", pt.to(4.0, 4.0, 4.0)),
        ("move", pt.to(4.0, 5.0, 2.0)),
        ("move", pt.to(3.0, 4.0, 5.0)),
    ],
}
