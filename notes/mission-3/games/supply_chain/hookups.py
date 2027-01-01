"""The crate relay's emulated hookups and its rig (WP40-G2; R-9, default 6): no network call, no credential.

Each hookup is a kind from ``spike.md`` section 5, emulated with the kit's own sensor and actuator over one emulated
world that holds the true state of every chain:

- H1, placing an order: the kit's actuator writes the order to the order desk, and its move result is the receipt;
- H1 and H2 read back: the **order desk** (purchase orders placed, orders in each supplier's mail, the week);
- H3 to H5: the **ship notices** (crates on the road and in production);
- H6: the **stock ledger** (on hand, owed, and the week's cost as the ledger values it);
- H7: the **point of sale** (the customers' demand at the shop), which the world changes from outside.

The authority stands in for C-B4: each credential gives a verified actor whose claim maps to one echelon's role.
The rig plays the moves in process on the base filling (default 2), as ``tests/closure/test_null_filling.py`` does.
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

import declaration as d
from functional import base as ex
from functional.base import ALLOWED, HeldState, Shock, Who
from functional.evaluate import Evaluator
from logical import components
from logical.components import BASE
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

CHAIN = "relay"
ACTORS = {e: Who(f"{e}-planner-1", (f"{e}-planner",)) for e in d.ECHELONS} | {
    "stranger": Who("stranger", ("public",))
}
SOURCES = {
    "order desk": ("purchase orders and acknowledgments", ("order", "mail"), ("week",)),
    "ship notices": ("ship notices and carrier scans", ("inbound",), ()),
    "stock ledger": ("stock ledger rows", ("stock", "backlog"), ("week_cost",)),
    "point of sale": ("sales rolled up per week", (), ("demand",)),
}
"""Each sensor's source: its procedure, the echelon facts it reads, and the chain facts."""
EMPTY = MappingProxyType({})


def identify(i: Mapping) -> dict:
    """The authority: a credential names a verified actor, or is refused."""
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = ACTORS.get(i["credential"])
    why = ex.refused([("credential not verified", "credential")])
    return {"actor": who, "verdict": ALLOWED if who else why}


def sensors(world: EmulatedWorld) -> list[Sensor]:
    out = []
    for name, (procedure, own, chain) in SOURCES.items():
        reads = {k: k for k in d.FACTS if k in chain or k.partition("_")[2] in own}
        out.append(Sensor(name, world, reads, procedure=procedure))
    return out


class Run:
    """One run: the emulated world, the relay bound to its hookups, and the resolutions in order."""

    def __init__(self, chains: Mapping[str, dict] | None = None) -> None:
        chains = chains or {CHAIN: d.start()}
        self.decl = d.relay()
        self.world = EmulatedWorld({(c, k): v for c, s in chains.items() for k, v in s.items()})
        bound = emulated_bind(
            self.decl,
            sensors(self.world),
            Actuator(self.decl, self.world),
            components.Custodian(identify, None),
            oracle_calls=components.oracle_calls(d.MEASURES),
        )
        self.ev = Evaluator(bound, **BASE)
        self.x = {"world": {}, "held": HeldState(dict.fromkeys(chains))}

    def act(self, who: str, action: str, params: object = EMPTY, case: str | None = CHAIN):
        """One resolution of ``who``'s draft; its reply."""
        i = {
            "request": {"credential": who, "draft": ex.Act(action, case, params)},
            "disturbance input": {"disturbance": Shock()},
            "receipt input": {"receipts": ()},
        }
        self.x, v = self.ev.resolve(self.x, i)
        return v["reply.result"]

    def sell(self, crates: int, case: str = CHAIN) -> None:
        """The point of sale: the customers' demand for the week changes, from outside the game."""
        self.world.apply(Shock({(case, "demand"): crates}))

    def assess(self):
        self.x, v = self.ev.resolve(
            self.x,
            {
                "request": {"credential": "shop", "draft": ex.Act(d.A_Y, None, {})},
                "disturbance input": {"disturbance": Shock()},
                "receipt input": {"receipts": ()},
            },
        )
        return v["metric evaluation.metrics"]

    def facts(self, case: str = CHAIN) -> dict:
        return {k: v for (c, k), v in self.world.values().items() if c == case}


def said(reply: ex.Reply) -> tuple:
    """What a reply says: refused, with its first refusal's kind and name, or the decision and the move's state."""
    if isinstance(reply.decision, ex.Refusal):
        _, kinds, names = reply.decision.refusals[0]
        return ("refused", kinds[0], names[0] if names else None)
    return (reply.decision_state, reply.move_result.kind)
