"""The crate relay at level 1, simplistic: the supply chain's game as a bare game (WP40-G2.1; D-2, R-4).

A phase 3 design test, not phase 5's examples (R-9). An ordering game in the beer game's genre and byoo's own: its
names, numbers and layout are the designer's, drawn from ``spike.md`` section 6, and no published version.

Written against the contracts at these Versions (R-4): C-P1 0.7 and C-P2 0.8 (``parts.md``); C-K2 0.6
(``couplings.md``); C-B1 0.8 and C-B4 0.2 (``bindings.md``); C-B5 0.22 (``adapter.md``). It imports ``spec/`` and
``tests/support`` and edits nothing in them; it is bound and run as ``docs/guides/simple-game.md`` binds its game.

One case is one chain of four echelons, upstream to downstream: works, hub, depot, shop. In a week each echelon
orders from its supplier (the works orders its own production), then any player closes the week: the close's move
update is the laws of motion for one week, in the genre's sequence (shipments arrive, incoming orders are filled from
stock or backlogged, the week's orders enter the pipelines). The delays live in the pipelines: an order is in the mail
for ``ORDER_DELAY`` weeks, a shipment on the road for ``SHIP_DELAY``, the works' production takes ``PRODUCE_DELAY``.
Level 1 guards no order: an echelon that has not ordered orders nothing that week, and a second order in a week
replaces the first (designer's). The close keeps one posterior MUST, so its update runs at the decision. It has no
roles, metric or ledger: every card may order for any echelon, and the facts live in the stand-in world, which the
actuator writes and one sensor reads.
"""

from __future__ import annotations

from collections.abc import Mapping

from functional import base
from functional.base import ALLOWED, Act, HeldState, Pos, Shock, Who
from functional.evaluate import Evaluator
from logical.binding import bind
from logical.components import BASE, Custodian
from logical.declarations import Action, Condition, GameDeclaration, Updates
from support.world import Actuator, EmulatedWorld, Sensor

ECHELONS = ("works", "hub", "depot", "shop")
SUPPLIER = {"hub": "works", "depot": "hub", "shop": "depot"}
CUSTOMER = {s: c for c, s in SUPPLIER.items()}
ORDER_DELAY, SHIP_DELAY, PRODUCE_DELAY = 1, 2, 3
STAGE, CHAIN = "running", "relay"
CARDS = {f"tok-{e}": Who(f"{e} planner") for e in ECHELONS}


def facts_of(e: str) -> tuple[str, ...]:
    """An echelon's facts: on hand, owed downstream, this week's order, crates inbound, orders in its mail."""
    own = ("stock", "backlog", "order", "inbound") + (() if e == "shop" else ("mail",))
    return tuple(f"{e}_{k}" for k in own)


FACTS = (*(k for e in ECHELONS for k in facts_of(e)), "demand", "week")
WRITTEN = frozenset(FACTS) - {"demand"}
"""The close writes every fact but the customers' demand, which changes from outside the game."""
PIPES = frozenset(k for k in FACTS if k.endswith(("_inbound", "_mail")))
SHAPE = {k: tuple if k in PIPES else int for k in FACTS} | {
    f"{e}_order": int | None for e in ECHELONS
}
"""C-P1.13's shapes: a pipeline is a tuple, an order not yet placed is None."""


def start(demand: int = 6, stock: int = 18) -> dict:
    """A chain in flow equilibrium at ``demand`` crates a week, no order yet placed in week 1."""
    out = {"demand": demand, "week": 1}
    for e in ECHELONS:
        lag = PRODUCE_DELAY if e == "works" else SHIP_DELAY
        out |= {f"{e}_stock": stock, f"{e}_backlog": 0, f"{e}_order": None}
        out[f"{e}_inbound"] = (demand,) * lag
        if e != "shop":
            out[f"{e}_mail"] = (demand,) * ORDER_DELAY
    return out


def week_passes(state: Mapping, params: Mapping, time: int) -> dict:
    """The close's move update: one week of the laws of motion, over the state of play."""
    s, shipped = dict(state), {}
    for e in ECHELONS:
        inbound, s[f"{e}_stock"] = s[f"{e}_inbound"], s[f"{e}_stock"] + s[f"{e}_inbound"][0]
        incoming = s["demand"] if e == "shop" else s[f"{e}_mail"][0]
        owed = s[f"{e}_backlog"] + incoming
        shipped[e] = min(s[f"{e}_stock"], owed)
        s[f"{e}_stock"] -= shipped[e]
        s[f"{e}_backlog"] = owed - shipped[e]
        s[f"{e}_inbound"] = inbound[1:]
    placed = {e: s[f"{e}_order"] or 0 for e in ECHELONS}  # no order placed: nothing ordered
    for e in ECHELONS:
        s[f"{e}_inbound"] += (shipped[SUPPLIER[e]] if e in SUPPLIER else placed["works"],)
        if e in CUSTOMER:
            s[f"{e}_mail"] = s[f"{e}_mail"][1:] + (placed[CUSTOMER[e]],)
        s[f"{e}_order"] = None
    s["week"] += 1
    return {k: s[k] for k in WRITTEN}


def _ordering(e: str):
    def ordering(state: Mapping, params: Mapping, time: int) -> dict:
        return {f"{e}_order": params["crates"]}

    return ordering


def _whole(p: Mapping) -> bool:
    c = p.get("crates")
    return isinstance(c, int) and not isinstance(c, bool) and c >= 0


def books_balance(x: base.Belief) -> bool:
    """After the close no count is negative (C-P2.6): it brings the close's reads to the decision (C-B5.9)."""
    return all(x.after(f"{e}_{k}") >= 0 for e in ECHELONS for k in ("stock", "backlog"))


def moves_to(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    return Pos(STAGE)


def game() -> GameDeclaration:
    """The crate relay: the chain opened, each echelon's order, and the week's close."""
    orders = tuple(
        Action(
            f"order_{e}",
            frozenset({"crates"}),
            (STAGE,),
            wr=frozenset({f"{e}_order"}),
            valid=_whole,
            update=f"{e}_ordering",
        )
        for e in ECHELONS
    )
    must = (("MUST", "books_balance"),)
    close = Action("close_week", at=(STAGE,), wr=WRITTEN, guards=must, update="week_passes")
    updates = Updates(
        {f"{e}_ordering": _ordering(e) for e in ECHELONS} | {"week_passes": week_passes},
        writes={f"{e}_ordering": frozenset({f"{e}_order"}) for e in ECHELONS}
        | {"week_passes": WRITTEN},
        reads={f"{e}_ordering": frozenset() for e in ECHELONS} | {"week_passes": frozenset(FACTS)},
    )
    return GameDeclaration(
        "crate relay",
        (Action("open_chain", at=(None,)), *orders, close),
        moves_to,
        {STAGE: WRITTEN},
        (Condition("books_balance", books_balance, frozenset(FACTS), posterior=True),),
        updates=updates,
        shape=SHAPE,
    )


def identify(request: dict) -> dict:
    """Who is asking: a planner whose card the chain knows, or a refusal."""
    if stop := base.ended(request["after"]):
        return {"actor": None, "verdict": stop}
    who = CARDS.get(request["credential"])
    return {
        "actor": who,
        "verdict": ALLOWED if who else base.refused([("card not known", "credential")]),
    }


def rig(chains: Mapping[str, dict] | None = None):
    """The game bound to the base, as a function that plays one move, and the stand-in world that holds the facts."""
    chains = chains or {CHAIN: start()}
    world = EmulatedWorld({(c, k): v for c, s in chains.items() for k, v in s.items()})
    sensors = [Sensor("chain", world, procedure="the stand-in world's records")]
    bound = bind(game(), sensors, Actuator(game(), world), Custodian(identify))
    resolve = Evaluator(bound, **BASE).resolve
    state = {"world": world.snapshot(), "held": HeldState(dict.fromkeys(chains))}

    def play(card: str, action: str, chain: str = CHAIN, **params: object) -> base.Reply:
        nonlocal state
        request = {"credential": card, "draft": Act(action, chain, params)}
        nothing_else = {
            "disturbance input": {"disturbance": Shock()},
            "receipt input": {"receipts": ()},
        }
        state, seen = resolve(state, {"request": request, **nothing_else})
        return seen["reply.result"]

    return play, world


def said(reply: base.Reply) -> str:
    """How a move went, in the base's words: the decision, its first reason, and the move's state if one was made."""
    d, out = reply.decision, reply.decision_state  # admitted, admitted with a warning, or refused
    found = [kinds for _, kinds, _ in d.refusals] if out == "refused" else d.warnings
    why = found[0] if found else ()  # the first reason: a refusal's kinds, or a warning
    return out + (f" ({why[0]})" if why else "") + (f" and {r}" if (r := reply.move_state) else "")


def facts(world: EmulatedWorld, chain: str = CHAIN) -> dict:
    return {k: v for (c, k), v in world.values().items() if c == chain}


def policy(f: Mapping, e: str, alpha: float = 0.5, target: int = 18) -> int:
    """A player's way of choosing (designer's, after the genre's anchoring and adjustment with the supply line
    ignored): order what the customer ordered (the order in the mail; the shop: demand), plus ``alpha`` of the gap
    between ``target`` and the stock net of backlog."""
    came = f["demand"] if e == "shop" else f[f"{e}_mail"][-1]
    return max(0, round(came + alpha * (target - f[f"{e}_stock"] + f[f"{e}_backlog"])))


if __name__ == "__main__":
    play, world = rig()
    print("open the chain:", said(play("tok-works", "open_chain")))
    print("week demand | orders works hub depot shop | stock-backlog works hub depot shop")
    for w in range(1, 31):
        if w == 4:
            world.apply(
                Shock({(CHAIN, "demand"): 10})
            )  # the customers' demand steps up, from outside
        f = facts(world)
        orders = {e: policy(f, e) for e in ECHELONS}
        said_all = {said(play(f"tok-{e}", f"order_{e}", crates=q)) for e, q in orders.items()}
        said_all.add(said(play("tok-shop", "close_week")))
        f = facts(world)
        net = " ".join(f"{f[f'{e}_stock'] - f[f'{e}_backlog']:5d}" for e in ECHELONS)
        placed = " ".join(f"{q:3d}" for q in orders.values())
        print(f"{w:4d} {f['demand']:6d} | {placed:>22} | {net}  {', '.join(sorted(said_all))}")
