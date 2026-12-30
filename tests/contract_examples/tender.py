"""A bidding game, played to read the ledger's integrity: bids kept closed until the award.

Two bidders each place one bid on a call; the auctioneer closes the call and awards the lowest valid bid. The game
has roles and a ledger, no metric (unquantified), no playbooks and no couplings. A bid's amount is in the case's
variables and never in a bid's ledger entry; it appears in the award's entry only, derived by the one game
function :func:`award_of` (C-K6, flagged F-3). The game is synthetic.
"""

from __future__ import annotations

from collections.abc import Mapping

from functional import base as ex
from functional.base import Act, HeldState, MoveResult, Permissible, Pos, Read, Who
from functional.evaluate import Evaluator
from logical import components
from logical.components import BASE
from logical.declarations import (
    Action,
    Condition,
    EventKind,
    GameDeclaration,
    LogRule,
    Roles,
)

BIDDERS = ("ana", "bo")
TOKENS = {
    "tok-ana": Who("ana", ("bids as ana",)),
    "tok-bo": Who("bo", ("bids as bo",)),
    "tok-cy": Who("cy", ("runs the call",)),
    "tok-zed": Who("zed", ("outsider",)),
}
MU = {"bids as ana": {"bidder ana"}, "bids as bo": {"bidder bo"}, "runs the call": {"auctioneer"}}
GRANTS = frozenset(
    {
        ("auctioneer", "call", None),
        ("auctioneer", "close", "open"),
        ("auctioneer", "award", "closed"),
    }
    | {(f"bidder {b}", f"bid {b}", "open") for b in BIDDERS}
)
SCOPE = {"open": {f"bid_{b}" for b in BIDDERS}, "closed": set(), "awarded": set()}
STORE = "ledger"


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: a call opens, a close closes it to bids, an award ends the case."""
    if action == "award":
        return Pos("awarded", status="closed")
    return Pos("closed") if action == "close" else Pos("open")


def amount_ok(p: Mapping[str, object]) -> bool:
    """A valid bid is a positive whole or decimal number (a boolean is not one)."""
    a = p.get("amount")
    return isinstance(a, int | float) and not isinstance(a, bool) and a > 0


def has_bid(bidder: str):
    def phi(x: ex.Belief) -> bool:
        return x.observation.get((x.case, f"bid_{bidder}")) is not None

    phi.__name__ = f"has_bid_{bidder}"
    return phi


def any_bid(x: ex.Belief) -> bool:
    """Some bidder has bid."""
    return any(x.observation.get((x.case, f"bid_{b}")) is not None for b in BIDDERS)


def award_of(e: ex.Event, positions: Mapping, obs: Mapping) -> dict[str, object]:
    """The ledger reads the closed bids at the award: the lowest is awarded, a tie to the earlier bidder."""
    bids = {b: r.value for b in BIDDERS if (r := obs.get((e.case, f"bid_{b}"))) is not None}
    awardee = min(bids, key=lambda b: (bids[b], BIDDERS.index(b))) if bids else None
    return {"awardee": awardee, "amount": bids.get(awardee)}


def call_for_bids() -> GameDeclaration:
    """The game's declarations."""
    phis = {f"has_bid_{b}": has_bid(b) for b in BIDDERS} | {"any_bid": any_bid}
    keys = frozenset(f"bid_{b}" for b in BIDDERS)
    conditions = tuple(Condition(n, f, keys) for n, f in phis.items())
    actions = (
        Action("call", frozenset(), (None,)),
        *(
            Action(
                f"bid {b}",
                frozenset({"amount"}),
                ("open",),
                lambda p, b=b: {f"bid_{b}": p["amount"]},
                valid=amount_ok,
                guards=(("MUST NOT", f"has_bid_{b}"),),
            )
            for b in BIDDERS
        ),
        Action("close", frozenset(), ("open",), guards=(("MUST", "any_bid"),)),
        Action("award", frozenset(), ("closed",), guards=(("MUST", "any_bid"),)),
    )
    return GameDeclaration(
        "call for bids",
        actions,
        tau,
        SCOPE,
        conditions,
        roles=Roles(MU, GRANTS),
        ledger=(
            *(LogRule(f"bid by {b}", STORE, ("position",)) for b in BIDDERS),
            LogRule("awarded", STORE, (), derive=award_of),
            LogRule("refusal", STORE, ("decision", "move_result")),
        ),
        events=(
            *(EventKind(f"bid by {b}", variable=f"bid_{b}", fields=("position",)) for b in BIDDERS),
            EventKind("awarded", action="award", fields=()),
        ),
    )


class Desk:
    """The game's slots: authority, an adapter and system of record, and a store kept in memory."""

    def __init__(self, decl: GameDeclaration | None = None) -> None:
        self.decl = decl or call_for_bids()
        self.ledger: list[ex.Entry] = []

    def identify(self, i):
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = TOKENS.get(i["credential"])
        verdict = ex.ALLOWED if who else ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": verdict}

    def observation(self, i):
        u, held, world = i["move"], i["held"], i["world"]
        if u is None or ex.ended(i["after"]):
            return dict.fromkeys(("positions", "observation", "last", "afforded", "reports"))
        keys = {(u.case, k) for k in self.decl.reads(u.action, u.params)}
        obs = {k: Read(*world[k], "desk", held.n) for k in sorted(keys, key=str) if k in world}
        return {
            "positions": dict(held.sigma),
            "observation": obs,
            "reports": (),
            "afforded": True,
            "last": held.y,
        }

    def actuate(self, i):
        d, world = i["decision"], dict(i["world"])
        if not isinstance(d, Permissible):
            return {"move_result": None, "world": world}
        u = d.move
        writes = self.decl.writes(u.action, u.params)
        for k, value in writes.items():
            world[(u.case, k)] = (value, world.get((u.case, k), (None, 0))[1] + 1)
        return {
            "move_result": MoveResult("actuated" if writes else "no write", tuple(sorted(writes))),
            "world": world,
        }

    def pipeline(self, i):
        entries = tuple(ex.entry(e, payload) for e, payload, _ in i["payloads"])
        self.ledger.extend(entries)
        return {"entries": entries}

    def evaluator(self) -> Evaluator:
        cust = components.Custodian(self.identify, None, self.pipeline)
        return Evaluator(
            components.board(
                self.decl, sensors=self.observation, actuators=self.actuate, custodian=cust
            ),
            **BASE,
        )


def ask(who: str, action: str, case: str | None, params: Mapping | None = None) -> dict:
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": ex.Shock()},
    }


def play(moves, desk: Desk | None = None):
    """Play the moves, each ``(who, action, case, params?)``, from an empty desk: the desk, the values of each
    resolution and the final state."""
    desk = desk or Desk()
    ev, x, out = desk.evaluator(), {"world": {}, "held": HeldState({"t1": None})}, []
    for m in moves:
        x, v = ev.resolve(x, ask(*m))
        out.append(v)
    return desk, out, x


CALL = ("cy", "call", "t1")
CLOSE = ("cy", "close", "t1")
AWARD = ("cy", "award", "t1")


def bid(who: str, amount: object) -> tuple:
    """A move: ``who`` bids ``amount`` on the call."""
    return (who, f"bid {who}", "t1", {"amount": amount})
