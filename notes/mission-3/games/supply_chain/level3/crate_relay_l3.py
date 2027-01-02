"""The crate relay at level 3, exhaustive: level 2's game with a timekeeper, what each role may see, an account per
echelon, the amplification measure over a window, the order-up-to coupling, the playbook and six hookups (WP40-G2.3;
D-2, R-4, R-11).

A phase 3 design test, not phase 5's examples (R-9). It imports level 2's ``crate_relay_l2``, and through it level
1, and edits nothing in either. Names and numbers are the designer's (``spike.md`` section 6) unless a source is named.

Written against the contracts at these Versions (R-4): C-P1 0.8, C-P2 0.11, C-P3 0.8, C-P4 0.11, C-P5 0.2, C-P6 0.1
(``parts.md``); C-K1 0.2, C-K2 0.7, C-K3 0.4, C-K4 0.8, C-K5 0.3, C-K6 0.3, C-K7 0.5 (``couplings.md``); C-B1 0.8,
C-B2 0.9, C-B3 0.11, C-B4 0.2 (``bindings.md``); C-B5 0.25 (``adapter.md``).

What level 3 adds: the week advances by the move of a clock role, the timekeeper (the spike's open question 1); a
week's orders still commute, so no sequencing rule is declared (default 2). Each echelon is granted a read of its
books, and each action's relevant information is narrowed to them (C-K1, C-B5.3); ``game(shared_demand=True)`` is
the variant sharing the shop's demand (after LPW-SMR and CDRS). The ledger keeps an account per echelon and a
chain record (C-P4, C-K5, C-K6). The amplification measure reads a window the close keeps as a fact (after CDKS,
p. 8). The order-up-to rule (CDKS, p. 9) is a coupling (C-K7). The playbook is after MM-24 (pp. 17 and 18). The
supplier's acknowledgments (H2), carrier scans (H4) and the works' production events (H5) are sources of their own.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from statistics import pstdev

import crate_relay as l1
import crate_relay_l2 as l2
from crate_relay import CHAIN, ECHELONS, STAGE, SUPPLIER, said
from crate_relay_l2 import HOLD, OWE
from functional import base
from functional.base import ALLOWED, HeldState, Who
from functional.evaluate import Evaluator
from logical import components, listing
from logical import declarations as dl
from logical.binding import bind
from logical.components import BASE, Custodian
from support.world import Actuator, EmulatedWorld, Sensor

WINDOW, AMP_RANGE = 8, 2.0
"""The weeks of orders the measure reads, and the acceptable amplification (designer's)."""
DESIRED, SLACK = 18, 4
"""The order-up-to rule's crates on hand beyond lead-time demand, and how far an order may stray (designer's)."""
LEAD = {e: l1.PRODUCE_DELAY if e == "works" else l1.ORDER_DELAY + l1.SHIP_DELAY for e in ECHELONS}
UPSTREAM = ("shop", "depot", "hub", "works")
FACTS = (*l2.FACTS, "order_window")
WRITTEN = l2.WRITTEN | {"order_window"}
SHAPE = {**l2.SHAPE, "order_window": tuple}


def start(demand: int = 6, stock: int = 18) -> dict:
    """Level 2's chain in flow equilibrium, with a window of steady weeks: the demand, then each order, shop first."""
    return l2.start(demand, stock) | {"order_window": ((demand,) * 5,) * WINDOW}


def week_passes(state: Mapping, params: Mapping, time: int) -> dict:
    """Level 2's week, and the window moved on by the week's demand and orders."""
    row = (state["demand"], *(state[f"{e}_order"] for e in UPSTREAM))
    window = (*state["order_window"], row)[-WINDOW:]
    return l2.week_passes(state, params, time) | {"order_window": window}


UPDATE = {"moves": week_passes, "writes": WRITTEN, "reads": frozenset(FACTS)}
"""The close's move update, its writes and its reads, in place of level 2's (C-P1.9)."""


def _whole(v: object) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _pipe(v: object) -> bool:
    return isinstance(v, tuple) and all(map(_whole, v))


def window_kept(w: object) -> bool:
    """A window of the declared form: ``WINDOW`` weeks, each the demand and four orders, whole numbers."""
    rows = w if isinstance(w, tuple) else ()
    return len(rows) == WINDOW and all(_pipe(r) and len(r) == 5 for r in rows)


def books_balance(x: base.Belief) -> bool:
    """Level 2's books, and the window the close keeps of its declared form."""
    return l2.books_balance(x) and window_kept(x.after("order_window"))


def amplification(cases: Mapping[str, Mapping[str, object]]) -> float | base.UnknownFact:
    """The measure: over each chain's window, the largest ratio of an echelon's order spread to its customer's; a
    customer's spread under one crate counts as one (designer's), so a steady demand gives a finite ratio."""
    windows = [c.get("order_window") for c in cases.values()]
    if not windows or not all(map(window_kept, windows)):  # a malformed read: unknown
        return base.UnknownFact("no reading of 'order_window' of its declared form")
    try:
        spreads = [[pstdev(col) for col in zip(*w, strict=True)] for w in windows]
    except OverflowError:  # counts too large to measure: unknown, not a fault (C-P2.6)
        return base.UnknownFact("a count in 'order_window' too large to measure")
    return max(s[i + 1] / max(s[i], 1.0) for s in spreads for i in range(4))


def potential(values: tuple[float, ...]) -> float:
    """The chain's potential (C-P3.8): the week's chain cost, the metric every player shares; nonnegative."""
    return values[0]


def incoming(e: str) -> str:
    """The fact holding what an echelon's customer asks of it: the shop's demand, or the echelon's mail."""
    return "demand" if e == "shop" else f"{e}_mail"


def books(e: str) -> frozenset[str]:
    """What an echelon may see: its counts and order, what its customer asks, the week, and its supply line. The
    supplier's mail and backlog hold this echelon's orders alone, in a serial chain, so they are its own record."""
    own = {f"{e}_{k}" for k in ("stock", "backlog", "inbound", "order")} | {incoming(e), "week"}
    line = {f"{SUPPLIER[e]}_{k}" for k in ("mail", "backlog")} if e in SUPPLIER else set()
    return frozenset(own | line)


def up_to(e: str):
    """What answers for the coupling: whether the order strays at most ``SLACK`` crates from the order-up-to rule's,
    which is what the customer asks plus the gap between the desired position (lead-time demand and ``DESIRED``)
    and the position (on hand, less backlog, plus the supply line)."""

    def answer(f: Mapping[str, object]) -> bool | dl.Undetermined:
        if unknown := [v for v in f.values() if isinstance(v, dl.Undetermined)]:
            return unknown[0]  # an unknown fact never counts as false (C-K7.3)
        if not all(schema(k)(v) for k, v in f.items()) or f[incoming(e)] == ():
            return dl.Undetermined("a fact outside its schema, or an empty mail")
        asks = f[incoming(e)] if e == "shop" else f[incoming(e)][0]
        line = sum(f[f"{e}_inbound"])
        if e in SUPPLIER:
            line += sum(f[f"{SUPPLIER[e]}_mail"]) + f[f"{SUPPLIER[e]}_backlog"]
        rule = max(0, asks * (1 + LEAD[e]) + DESIRED - f[f"{e}_stock"] + f[f"{e}_backlog"] - line)
        return abs(f[f"{e}_order"] - rule) <= SLACK

    return answer


def schema(k: str):
    """A fact's schema for the coupling: a pipeline of whole numbers, or a whole number."""
    return _pipe if k.endswith(("_inbound", "_mail")) else _whole


def coupling(e: str) -> dl.Coupling:
    """The order-up-to rule as a coupling (C-K7): it reads the echelon's books, each fact with its schema."""
    facts = {k: schema(k) for k in books(e) - {"week"}}
    answers = lambda v: isinstance(v, bool | dl.Undetermined)
    return dl.Coupling(f"{e}_order_up_to", f"{e}_near_rule", facts, answers, up_to(e))


TEXTS = (
    "Count the supply line: before ordering, add up what is on the road, in the mail and owed to you, and order"
    + " only the gap left. It has run its course when your orders settle near what you are asked.",
    "Do not over-react: a shortfall you have ordered against is on its way, so order it once. Judge it by whether"
    + " your stock comes back toward its target without swinging past it.",
)
PLAYS = tuple(dl.Play(t, stage=STAGE) for t in TEXTS)
"""The playbook (C-P6), after the two rules Senge drew from the game (MM-24, pp. 17 and 18), in byoo's words."""
MU = {**l2.MU, "timekeeper": frozenset({"timekeeper"})}
GRANTS = frozenset(
    {(e, f"{a}_{e}", STAGE) for e in ECHELONS for a in ("order", "books")}
    | {("timekeeper", "open_chain", None), ("timekeeper", "close_week", STAGE), ("*", dl.A_Y, None)}
)
"""C-K1's grants: each echelon orders from its supplier and reads its books; the timekeeper opens the chain and
closes the week; any role assesses."""


def _ledger() -> tuple[tuple[dl.LogRule, ...], tuple[dl.EventKind, ...]]:
    """An account per echelon: its orders (C-K5) and the counts each close read (C-K6); the chain record (C-P4.2)."""
    events, rules = [], [dl.LogRule("refusal", "chain record", ("decision",))]
    for e in ECHELONS:
        counts = (f"{e}_stock", f"{e}_backlog", "week")
        events += [dl.EventKind(f"{e}_ordered", action=f"order_{e}", fields=("crates",))]
        events += [dl.EventKind(f"{e}_counted", variable=f"{e}_stock")]
        rules += [dl.LogRule(f"{e}_ordered", f"{e} account", ("crates",))]
        rules += [dl.LogRule(f"{e}_counted", f"{e} account", (), observation_variables=counts)]
    return (*rules, dl.LogRule("measurement", "chain record", ("y",))), tuple(events)


def game(shared_demand: bool = False) -> dl.GameDeclaration:
    """Level 2's declaration with the timekeeper, the books, the window, the ledger, the coupling and the playbook;
    ``shared_demand``: every echelon also sees the shop's demand (the variant)."""
    lower = l2.game()
    seen = {e: books(e) | {dl.SIGMA} | ({"demand"} if shared_demand else set()) for e in ECHELONS}
    rel = {f"order_{e}": seen[e] for e in ECHELONS}
    rel["close_week"] = frozenset({dl.SIGMA, "week", *(f"{e}_order" for e in ECHELONS)})
    near = {f"order_{e}": (("SHOULD", f"{e}_near_rule"),) for e in ECHELONS}
    wr = {"close_week": {"wr": WRITTEN}}
    actions = tuple(
        replace(a, guards=a.guards + near.get(a.name, ()), rel=rel[a.name], **wr.get(a.name, {}))
        if a.name in rel
        else a
        for a in lower.actions
    )
    reads = tuple(dl.Action(f"books_{e}", at=(STAGE,), kind="read", rel=seen[e]) for e in ECHELONS)
    near_rule = (  # the coupling answers each, and its function is never called (C-P2.5)
        dl.Condition(f"{e}_near_rule", lambda x: True, books(e) - {"week"}, posterior=True)
        for e in ECHELONS
    )
    conditions = (
        *(c for c in lower.conditions if c.name != "books_balance"),
        dl.Condition("books_balance", books_balance, frozenset(FACTS), posterior=True),
        *near_rule,
    )
    ledger, events = _ledger()
    up, amp = lower.updates, dl.Metric("amplification", ("order_window",), dl.as_real, AMP_RANGE)
    updates = {k: {**getattr(up, k), "week_passes": v} for k, v in UPDATE.items()}
    return replace(
        lower,
        actions=(*actions, *reads),
        scope={STAGE: WRITTEN},
        conditions=conditions,
        roles=dl.Roles(MU, GRANTS),
        metric=dl.Metrics((*lower.metric.metrics, amp)),
        ledger=ledger,
        events=events,
        updates=replace(up, **updates),
        shape=SHAPE,
        playbook=PLAYS,
        couplings=tuple(coupling(e) for e in ECHELONS),
    )


# The emulated hookups (spike.md section 5): the authority, six sources of record, and the rig with its ledger.

ACTORS = {**l2.ACTORS, "timekeeper": Who("timekeeper-1", ("timekeeper",))}
SOURCES = {
    "order desk": (
        "purchase orders placed",
        {f"{e}_order" for e in ECHELONS} | {"week", "order_window"},
    ),
    "acknowledgments": (
        "purchase order acknowledgments: accepted, filled in part, backordered",
        {k for k in l1.FACTS if k.endswith(("_mail", "_backlog"))},
    ),
    "carrier scans": ("carrier shipment status per scan", {f"{e}_inbound" for e in SUPPLIER}),
    "visibility events": ("the works' production steps as events", {"works_inbound"}),
    "stock ledger": ("stock ledger rows", {f"{e}_stock" for e in ECHELONS} | {"week_cost"}),
    "point of sale": ("sales rolled up per week", {"demand"}),
}
"""Each source of record (H1 to H7): its procedure and the facts it gives."""


def identify(request: Mapping) -> dict:
    """The stand-in authority (C-B4): level 2's actors and the timekeeper; any other credential is refused."""
    if stop := base.ended(request["after"]):
        return {"actor": None, "verdict": stop}
    who, why = ACTORS.get(request["credential"]), [("credential not verified", "credential")]
    return {"actor": who, "verdict": ALLOWED if who else base.refused(why)}


def sensors(world: EmulatedWorld, faults: Mapping | None = None) -> list[Sensor]:
    """One kit sensor per source of record, each with a fault from ``faults`` by name if given."""
    out = [
        Sensor(n, world, {k: k for k in sorted(f)}, procedure=p) for n, (p, f) in SOURCES.items()
    ]
    return [s.faulted(faults[s.name]) if s.name in (faults or {}) else s for s in out]


class Run(l2.Run):
    """Level 2's run with level 3's game, sources and authority, and a custodian's pipeline keeping the entries."""

    def __init__(self, chains=None, faults: Mapping | None = None, decl=None):
        chains = chains or {CHAIN: start()}
        self.world = EmulatedWorld({(c, k): v for c, s in chains.items() for k, v in s.items()})
        self.decl, self.entries, self.heads = decl or game(), [], {}
        custodian, measures = Custodian(identify, self.pipeline), (l2.chain_cost, amplification)
        sensed, acts = sensors(self.world, faults), Actuator(self.decl, self.world)
        calls = components.oracle_calls(measures)
        self.bound = bind(self.decl, sensed, acts, custodian, oracle_calls=calls)
        self._resolve = Evaluator(self.bound, **BASE).resolve
        self._state = {"world": self.world.snapshot(), "held": HeldState(dict.fromkeys(chains))}

    def pipeline(self, i: Mapping) -> dict:
        """The custodian's pipeline (C-B3): each entry linked to its chain's last, kept with the store it names; a
        kind the game declares, raised by an actuation, is marked actuated (C-K6.6; ``spec/``'s gap E4-G1)."""
        out, raised = [], {k.kind for k in self.decl.events}
        for e, payload, stores in i["payloads"]:
            how = {"provenance": "actuated"} if e.kind in raised and not e.reported else {}
            head = {"predecessor": self.heads.get(e.case)}
            z = base.entry(e, payload, versions={"crate relay": "3"}, **head, **how)
            self.heads[e.case] = z.env.hash
            out.append((stores[0], z))
        self.entries += out
        return {"entries": tuple(z for _, z in out)}

    def account(self, store: str) -> list[tuple[str, dict]]:
        """A store's entries, each its kind and payload: a copy for the record, never read back (C-K6.7)."""
        return [(z.env.kind, dict(z.payload)) for s, z in self.entries if s == store]

    def rows(self, who: str):
        """``who``'s listing (C-B5.3): a row per action afforded and granted, with its values and plays."""
        return listing.evaluate(self.bound, self._state, who)


if __name__ == "__main__":
    run = Run()
    print("open the chain:", said(run.act("timekeeper", "open_chain")))
    print(
        "week demand | orders works hub depot shop | net works hub depot shop | cost amp | off the rule"
    )
    for w in range(1, 21):
        if w == 4:
            run.sell(10)  # the customers' demand steps up, from outside
        orders = {e: l1.policy(run.facts(), e) for e in ECHELONS}
        told = {e: run.act(e, f"order_{e}", {"crates": q}) for e, q in orders.items()}
        off = " ".join(
            e for e, t in told.items() if ("not met", f"{e}_near_rule") in t.decision.warnings
        )
        assert said(run.act("timekeeper", "close_week")) == "admitted and applied"
        f, y = run.facts(), run.assess()
        net = " ".join(f"{f[f'{e}_stock'] - f[f'{e}_backlog']:5d}" for e in ECHELONS)
        placed = " ".join(f"{q:3d}" for q in orders.values())
        mark = ["" if ok else "!" for ok in y.within]
        cost = f"{y.values[0]:4.0f}{mark[0]:1s} {y.values[1]:5.2f}{mark[1]:1s}"
        print(f"{w:4d} {f['demand']:6d} | {placed:>22} | {net} | {cost} | {off or '-'}")
    print("each account, from the ledger: entries, crates ordered, cost of the weeks it counted")
    for e in ECHELONS:
        rows = run.account(f"{e} account")
        ordered = sum(p["crates"] for k, p in rows if k.endswith("ordered"))
        spent = sum(
            HOLD * p[f"{e}_stock"] + OWE * p[f"{e}_backlog"] for k, p in rows if "week" in p
        )
        print(f"  {e:6s} {len(rows):3d} {ordered:5d} {spent:6d}")
    print("the chain record:", len(run.account("chain record")), "entries")
