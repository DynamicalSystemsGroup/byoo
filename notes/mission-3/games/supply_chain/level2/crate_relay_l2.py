"""The crate relay at level 2, pragmatic: level 1's game with roles, guards, a metric and the emulated hookups
(WP40-G2.2; D-2, R-4, R-11).

A phase 3 design test, not phase 5's examples (R-9). It imports level 1's ``crate_relay`` and edits nothing in it:
the facts, the laws of motion, the order updates and the starting chain are level 1's. What it adds was written in
WP40-G2 (commit ``0886f6a07``) and cut by level 1; names and numbers are the designer's (``spike.md`` section 6).

Written against the contracts at these Versions (R-4): C-P1 0.8, C-P2 0.11, C-P3 0.8, C-P5 0.2 (``parts.md``);
C-K1 0.2, C-K2 0.7, C-K3 0.4, C-K4 0.7 (``couplings.md``); C-B1 0.8, C-B2 0.9, C-B4 0.2 (``bindings.md``); C-B5 0.25
(``adapter.md``).

What level 2 adds to level 1:

- **The roles** (C-P5, C-K1): one role per echelon, granted only its own order action; any role opens the chain,
  closes the week and assesses.
- **The guards** (C-P2): an echelon orders once a week (MUST); an order that lifts its inventory position, counting
  the supply line, past ``TARGET`` warns (SHOULD, on the posterior); the week closes only when every echelon has
  ordered (MUST); after the close no count is negative and every pipeline keeps its declared length (MUST, on the
  posterior). Level 1's total orders (none placed is none ordered, a second replaces the first) can no longer occur.
- **The metric** (C-P3, C-K3): the week's chain cost, ``HOLD`` tokens a crate-week held and ``OWE`` owed, kept as a
  fact the close writes and measured as the worst chain's, against ``COST_RANGE``.
- **The emulated hookups** (``spike.md`` section 5, R-9): four kit sensors over one stand-in world, one per source of
  record, the kit actuator placing the orders (H1), and a stand-in authority whose verified actors claim one
  echelon's role each (C-B4). No network call, no credential.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from types import MappingProxyType

import crate_relay as l1
from crate_relay import CHAIN, ECHELONS, STAGE, SUPPLIER, said
from functional import base
from functional.base import ALLOWED, Act, HeldState, Shock, Who
from functional.evaluate import Evaluator
from logical import components
from logical.binding import bind
from logical.components import BASE, Custodian
from logical.declarations import A_Y, Condition, GameDeclaration, Metric, Metrics, Roles, as_real
from support.world import Actuator, EmulatedWorld, Sensor

HOLD, OWE = 1, 3
"""Tokens per crate-week held and per crate-week owed (designer's: backlog three times holding)."""
TARGET = 60
"""The inventory position past which an order warns (designer's): the steady state at 10 a week stays under it."""
COST_RANGE = 90.0
"""The week's chain cost that is acceptable (designer's): the steady state at 6 a week costs 72."""
FACTS = (*l1.FACTS, "week_cost")
WRITTEN = l1.WRITTEN | {"week_cost"}
SHAPE = {**l1.SHAPE, "week_cost": int}
LAG = {k: len(v) for k, v in l1.start().items() if k in l1.PIPES}
"""Each pipeline's declared length in weeks, level 1's delays."""


def cost(s: Mapping) -> int:
    return sum(HOLD * s[f"{e}_stock"] + OWE * s[f"{e}_backlog"] for e in ECHELONS)


def start(demand: int = 6, stock: int = 18) -> dict:
    """Level 1's chain in flow equilibrium, with its week's cost."""
    s = l1.start(demand, stock)
    return s | {"week_cost": cost(s)}


def week_passes(state: Mapping, params: Mapping, time: int) -> dict:
    """Level 1's week of the laws of motion, and the week's cost of the counts it leaves."""
    out = l1.week_passes(state, params, time)
    return out | {"week_cost": cost(out)}


def prior(x: base.Belief, k: str) -> object:
    """A fact's observed value before the move (C-P2.6's prior), read through the sensors."""
    r = x.observation.get((x.case, k))
    if r is None:
        raise base.Unreadable(f"no reading of {k!r}")
    return r.value


def on_order(x: base.Belief, e: str) -> int:
    """The supply line: crates inbound, and what the supplier has in its mail and owes (the works: its production)."""
    line = sum(prior(x, f"{e}_inbound"))
    if e in SUPPLIER:
        line += sum(prior(x, f"{SUPPLIER[e]}_mail")) + prior(x, f"{SUPPLIER[e]}_backlog")
    return line


def _unordered(e: str) -> Condition:
    k = f"{e}_order"
    return Condition(f"{e}_unordered", lambda x: prior(x, k) is None, frozenset({k}))


def _within_target(e: str) -> Condition:
    """The inventory position after the order (on hand, less backlog, plus on order) stays within ``TARGET``."""
    reads = {f"{e}_stock", f"{e}_backlog", f"{e}_inbound"}
    reads |= {f"{SUPPLIER[e]}_mail", f"{SUPPLIER[e]}_backlog"} if e in SUPPLIER else set()

    def within(x: base.Belief) -> bool:
        net = prior(x, f"{e}_stock") - prior(x, f"{e}_backlog") + on_order(x, e)
        return net + x.after(f"{e}_order") <= TARGET

    return Condition(f"{e}_within_target", within, frozenset(reads), posterior=True)


def all_ordered(x: base.Belief) -> bool:
    return all(prior(x, f"{e}_order") is not None for e in ECHELONS)


def books_balance(x: base.Belief) -> bool:
    """Level 1's half (no count negative after the close) and every pipeline at its declared length."""
    return l1.books_balance(x) and all(len(x.after(k)) == n for k, n in LAG.items())


def chain_cost(cases: Mapping[str, Mapping[str, object]]) -> float | base.UnknownFact:
    """The measure: the week's chain cost, the worst over the chains; the unknown mark if a value is unobserved."""
    costs = [c.get("week_cost") for c in cases.values()]
    if None in costs or not costs:  # None never stands for an unknown fact (C-P2.6)
        return base.UnknownFact("no reading of 'week_cost'")
    return float(max(costs))


MU = {f"{e}-planner": frozenset({e}) for e in ECHELONS}
GRANTS = frozenset(
    {(e, f"order_{e}", STAGE) for e in ECHELONS}
    | {("*", "open_chain", None), ("*", "close_week", STAGE), ("*", A_Y, None)}
)
"""C-K1's grants: each echelon orders from its own supplier only; any role opens, closes the week, or assesses."""
GUARDS = {
    f"order_{e}": (("MUST", f"{e}_unordered"), ("SHOULD", f"{e}_within_target")) for e in ECHELONS
} | {"close_week": (("MUST", "all_ordered"), ("MUST", "books_balance"))}


def game() -> GameDeclaration:
    """Level 1's declaration, its actions guarded, with the new conditions, roles, metric and the costed close."""
    lower = l1.game()
    up, close = lower.updates, {"close_week": {"wr": WRITTEN}}
    actions = tuple(
        replace(a, guards=GUARDS[a.name], **close.get(a.name, {})) if a.name in GUARDS else a
        for a in lower.actions
    )
    conditions = (
        *(c(e) for c in (_unordered, _within_target) for e in ECHELONS),
        Condition("all_ordered", all_ordered, frozenset(f"{e}_order" for e in ECHELONS)),
        Condition("books_balance", books_balance, frozenset(FACTS), posterior=True),
    )
    updates = replace(
        up,
        moves={**up.moves, "week_passes": week_passes},
        writes={**up.writes, "week_passes": WRITTEN},
        reads={**up.reads, "week_passes": frozenset(FACTS)},
    )
    return replace(
        lower,
        actions=actions,
        scope={STAGE: WRITTEN},
        conditions=conditions,
        roles=Roles(MU, GRANTS),
        metric=Metrics((Metric("week_cost", ("week_cost",), as_real, COST_RANGE),)),
        sigma_reads="case",
        updates=updates,
        shape=SHAPE,
    )


# The emulated hookups (spike.md section 5): the authority, the sources of record, and the rig.

ACTORS = {e: Who(f"{e}-planner-1", (f"{e}-planner",)) for e in ECHELONS} | {
    "stranger": Who("stranger", ("public",))
}
SOURCES = {
    "order desk": ("purchase orders and acknowledgments", ("order", "mail"), ("week",)),
    "ship notices": ("ship notices and carrier scans", ("inbound",), ()),
    "stock ledger": ("stock ledger rows", ("stock", "backlog"), ("week_cost",)),
    "point of sale": ("sales rolled up per week", (), ("demand",)),
}
"""Each source of record (H2 to H7): its procedure, the echelon facts it gives, and the chain facts."""
EMPTY = MappingProxyType({})


def identify(request: Mapping) -> dict:
    """The stand-in authority (C-B4): a credential names a verified actor, or is refused."""
    if stop := base.ended(request["after"]):
        return {"actor": None, "verdict": stop}
    who = ACTORS.get(request["credential"])
    why = base.refused([("credential not verified", "credential")])
    return {"actor": who, "verdict": ALLOWED if who else why}


def sensors(world: EmulatedWorld, faults: Mapping | None = None) -> list[Sensor]:
    """One kit sensor per source of record, each with a fault from ``faults`` by name if given."""
    out = []
    for name, (procedure, own, chain) in SOURCES.items():
        reads = {k: k for k in FACTS if k in chain or k.partition("_")[2] in own}
        s = Sensor(name, world, reads, procedure=procedure)
        out.append(s.faulted(faults[name]) if name in (faults or {}) else s)
    return out


class Run:
    """One run: the stand-in world, the relay bound to its hookups, and the resolutions in order."""

    def __init__(self, chains: Mapping[str, dict] | None = None, faults: Mapping | None = None):
        chains = chains or {CHAIN: start()}
        self.world = EmulatedWorld({(c, k): v for c, s in chains.items() for k, v in s.items()})
        decl = game()
        bound = bind(
            decl,
            sensors(self.world, faults),
            Actuator(decl, self.world),
            Custodian(identify),
            oracle_calls=components.oracle_calls((chain_cost,)),
        )
        self._resolve = Evaluator(bound, **BASE).resolve
        self._state = {"world": self.world.snapshot(), "held": HeldState(dict.fromkeys(chains))}

    def _seen(self, who: str, draft: Act) -> dict:
        i = {"request": {"credential": who, "draft": draft}}
        i |= {"disturbance input": {"disturbance": Shock()}, "receipt input": {"receipts": ()}}
        self._state, seen = self._resolve(self._state, i)
        return seen

    def act(self, who: str, action: str, params: object = EMPTY, case: str | None = CHAIN):
        """One resolution of ``who``'s move; its reply."""
        return self._seen(who, Act(action, case, params))["reply.result"]

    def sell(self, crates: int, case: str = CHAIN) -> None:
        """The point of sale (H7): the customers' demand for the week changes, from outside the game."""
        self.world.apply(Shock({(case, "demand"): crates}))

    def assess(self, who: str = "shop"):
        """The assessment: the metric vector, each metric against its range; the reply if it is refused."""
        seen = self._seen(who, Act(A_Y, None, {}))
        reply = seen["reply.result"]
        return reply if reply.decision_state == "refused" else seen["metric evaluation.metrics"]

    def facts(self, case: str = CHAIN) -> dict:
        return l1.facts(self.world, case)


if __name__ == "__main__":
    run = Run()
    print("open the chain:", said(run.act("works", "open_chain")))
    print(
        "week demand | orders works hub depot shop | stock-backlog works hub depot shop | cost | warned | close"
    )
    for w in range(1, 21):
        if w == 4:
            run.sell(10)  # the customers' demand steps up, from outside
        f = run.facts()
        orders = {e: l1.policy(f, e) for e in ECHELONS}
        told = {e: said(run.act(e, f"order_{e}", {"crates": q})) for e, q in orders.items()}
        warned = " ".join(e for e, t in told.items() if t != "admitted and applied") or "-"
        close, f, y = said(run.act("shop", "close_week")), run.facts(), run.assess()
        net = " ".join(f"{f[f'{e}_stock'] - f[f'{e}_backlog']:5d}" for e in ECHELONS)
        placed = " ".join(f"{q:3d}" for q in orders.values())
        cost_ = f"{y.values[0]:4.0f}{'' if y.within[0] else '!'}"
        print(f"{w:4d} {f['demand']:6d} | {placed:>22} | {net} | {cost_:>5} | {warned} | {close}")
