"""The crate relay: the supply chain's game, declared in ``spec/``'s forms (WP40-G2; D-2, R-4).

A phase 3 design test, not phase 5's examples (R-9). An ordering game in the beer game's genre and byoo's own: its
names, numbers and layout are the designer's, drawn from ``spike.md`` section 6, and no published version.

Written against the contracts at these Versions (R-4): C-P1 0.7, C-P2 0.8, C-P3 0.7, C-P5 0.2 (``parts.md``); C-K1
0.2, C-K2 0.6, C-K3 0.4, C-K4 0.5 (``couplings.md``); C-B1 0.8, C-B2 0.7, C-B4 0.2 (``bindings.md``); C-B5 0.22
(``adapter.md``). It imports ``spec/`` and edits nothing in it.

One case is one chain of four echelons, upstream to downstream: works, hub, depot, shop. Each week every echelon
orders once from its supplier (the works orders its own production), then the week closes: the close's move update is
the laws of motion for one week, in the genre's sequence (shipments arrive, incoming orders are filled from stock or
backlogged, the week's orders enter the pipelines). The delays live in the pipelines: an order is in the mail for
``ORDER_DELAY`` weeks, a shipment on the road for ``SHIP_DELAY``, the works' production takes ``PRODUCE_DELAY``.
"""

from __future__ import annotations

from collections.abc import Mapping

from functional import base as ex
from functional.base import Pos
from logical.declarations import (
    A_Y,
    Action,
    Condition,
    GameDeclaration,
    Metric,
    Metrics,
    Roles,
    Updates,
    as_real,
)

ECHELONS = ("works", "hub", "depot", "shop")
SUPPLIER = {"hub": "works", "depot": "hub", "shop": "depot"}
CUSTOMER = {s: c for c, s in SUPPLIER.items()}
ORDER_DELAY, SHIP_DELAY, PRODUCE_DELAY = 1, 2, 3
HOLD, OWE = 1, 3
"""Tokens per crate-week held and per crate-week owed (designer's: backlog three times holding)."""
TARGET = 60
"""The inventory position above which an order warns (designer's): the steady state at 10 a week stays under it."""
COST_RANGE = 90.0
"""The week's chain cost that is acceptable (designer's): the steady state at 6 a week costs 72."""
STAGE = "running"


def facts(e: str) -> tuple[str, ...]:
    """An echelon's facts: on hand, owed downstream, this week's order, crates inbound, orders in its mail."""
    own = ("stock", "backlog", "order", "inbound") + (() if e == "shop" else ("mail",))
    return tuple(f"{e}_{k}" for k in own)


FACTS = (*(k for e in ECHELONS for k in facts(e)), "demand", "week", "week_cost")
WRITTEN = frozenset(FACTS) - {"demand"}
"""The close writes every fact but the customers' demand, which the world supplies."""
PIPES = frozenset(k for k in FACTS if k.endswith(("_inbound", "_mail")))
SHAPE = {k: tuple if k in PIPES else int for k in FACTS} | {
    f"{e}_order": int | None for e in ECHELONS
}
"""C-P1.13's shapes: a pipeline is a tuple, an order not yet placed is None."""


def start(demand: int = 6, stock: int = 18) -> dict:
    """A chain in flow equilibrium at ``demand`` crates a week, no order yet placed in week 1."""
    out = {"demand": demand, "week": 1, "week_cost": len(ECHELONS) * stock * HOLD}
    for e in ECHELONS:
        lag = PRODUCE_DELAY if e == "works" else SHIP_DELAY
        out |= {f"{e}_stock": stock, f"{e}_backlog": 0, f"{e}_order": None}
        out[f"{e}_inbound"] = (demand,) * lag
        if e != "shop":
            out[f"{e}_mail"] = (demand,) * ORDER_DELAY
    return out


def week_passes(state: Mapping, params: Mapping, time: int) -> dict:
    """The close's move update: one week of the laws of motion, read from the state of play."""
    s, shipped = dict(state), {}
    for e in ECHELONS:
        inbound, s[f"{e}_stock"] = s[f"{e}_inbound"], s[f"{e}_stock"] + s[f"{e}_inbound"][0]
        incoming = s["demand"] if e == "shop" else s[f"{e}_mail"][0]
        owed = s[f"{e}_backlog"] + incoming
        shipped[e] = min(s[f"{e}_stock"], owed)
        s[f"{e}_stock"] -= shipped[e]
        s[f"{e}_backlog"] = owed - shipped[e]
        s[f"{e}_inbound"] = inbound[1:]
    for e in ECHELONS:
        s[f"{e}_inbound"] += (shipped[SUPPLIER[e]] if e in SUPPLIER else s["works_order"],)
        if e in CUSTOMER:
            s[f"{e}_mail"] = s[f"{e}_mail"][1:] + (s[f"{CUSTOMER[e]}_order"],)
        s[f"{e}_order"] = None
    s["week"] += 1
    s["week_cost"] = sum(HOLD * s[f"{e}_stock"] + OWE * s[f"{e}_backlog"] for e in ECHELONS)
    return {k: s[k] for k in WRITTEN}


def _ordering(e: str):
    def ordering(state: Mapping, params: Mapping, time: int) -> dict:
        return {f"{e}_order": params["crates"]}

    ordering.__name__ = f"{e}_ordering"
    return ordering


def _value(x: ex.Belief, k: str) -> object:
    r = x.observation.get((x.case, k))
    if r is None:
        raise ex.Unreadable(f"no reading of {k!r}")
    return r.value


def on_order(x: ex.Belief, e: str) -> int:
    """The supply line: crates inbound, and what the supplier has in its mail and owes (the works: its production)."""
    line = sum(_value(x, f"{e}_inbound"))
    if e in SUPPLIER:
        line += sum(_value(x, f"{SUPPLIER[e]}_mail")) + _value(x, f"{SUPPLIER[e]}_backlog")
    return line


def _unordered(e: str) -> Condition:
    def unordered(x: ex.Belief) -> bool:
        return _value(x, f"{e}_order") is None

    return Condition(f"{e}_unordered", unordered, frozenset({f"{e}_order"}))


def _within_target(e: str) -> Condition:
    """The inventory position after the order (on hand, less backlog, plus on order) stays within ``TARGET``."""
    reads = {f"{e}_stock", f"{e}_backlog", f"{e}_inbound"}
    reads |= {f"{SUPPLIER[e]}_mail", f"{SUPPLIER[e]}_backlog"} if e in SUPPLIER else set()

    def within(x: ex.Belief) -> bool:
        stock, owed = _value(x, f"{e}_stock"), _value(x, f"{e}_backlog")
        return stock - owed + on_order(x, e) + x.after(f"{e}_order") <= TARGET

    return Condition(f"{e}_within_target", within, frozenset(reads), posterior=True)


def all_ordered(x: ex.Belief) -> bool:
    return all(_value(x, f"{e}_order") is not None for e in ECHELONS)


def books_balance(x: ex.Belief) -> bool:
    """After the close no stock or backlog is negative and every pipeline keeps its length."""
    counts = all(x.after(f"{e}_{k}") >= 0 for e in ECHELONS for k in ("stock", "backlog"))
    return counts and all(len(x.after(k)) == len(_value(x, k)) for k in PIPES)


def _whole(p: Mapping) -> bool:
    c = p.get("crates")
    return isinstance(c, int) and not isinstance(c, bool) and c >= 0


def chain_cost(cases: Mapping[str, Mapping[str, object]]) -> float | None:
    """The measure: the week's chain cost, the worst over the chains; none if a value is unobserved."""
    costs = [c.get("week_cost") for c in cases.values()]
    return None if None in costs or not costs else float(max(costs))


MEASURES = (chain_cost,)
ROLES = ECHELONS
MU = {f"{e}-planner": frozenset({e}) for e in ECHELONS}
GRANTS = frozenset(
    {(e, f"order_{e}", STAGE) for e in ECHELONS}
    | {("*", "open_chain", None), ("*", "close_week", STAGE), ("*", A_Y, None)}
)
"""C-K1's grants: each echelon orders from its own supplier only; any player opens the chain or closes the week."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    return Pos(STAGE)


def relay() -> GameDeclaration:
    """The crate relay's declaration."""
    conditions = (
        *(_unordered(e) for e in ECHELONS),
        *(_within_target(e) for e in ECHELONS),
        Condition("all_ordered", all_ordered, frozenset(f"{e}_order" for e in ECHELONS)),
        Condition("books_balance", books_balance, frozenset(FACTS), posterior=True),
    )
    orders = tuple(
        Action(
            f"order_{e}",
            frozenset({"crates"}),
            (STAGE,),
            wr=frozenset({f"{e}_order"}),
            valid=_whole,
            guards=(("MUST", f"{e}_unordered"), ("SHOULD", f"{e}_within_target")),
            update=f"{e}_ordering",
        )
        for e in ECHELONS
    )
    close = Action(
        "close_week",
        at=(STAGE,),
        wr=WRITTEN,
        guards=(("MUST", "all_ordered"), ("MUST", "books_balance")),
        update="week_passes",
    )
    updates = Updates(
        {f"{e}_ordering": _ordering(e) for e in ECHELONS} | {"week_passes": week_passes},
        writes={f"{e}_ordering": frozenset({f"{e}_order"}) for e in ECHELONS}
        | {"week_passes": WRITTEN},
        reads={f"{e}_ordering": frozenset() for e in ECHELONS} | {"week_passes": frozenset(FACTS)},
    )
    return GameDeclaration(
        "crate relay",
        (Action("open_chain", at=(None,)), *orders, close),
        tau,
        {STAGE: WRITTEN},
        conditions,
        roles=Roles(MU, GRANTS),
        metric=Metrics((Metric("week_cost", ("week_cost",), as_real, COST_RANGE),)),
        sigma_reads="case",
        updates=updates,
        shape=SHAPE,
    )
