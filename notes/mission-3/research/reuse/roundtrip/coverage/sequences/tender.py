"""The tender (the call for bids) and its sequences (WP35-C3b, D-2; default 2).

The game is drawn from ``tests/contract_examples/tender.py`` by reading it, not importing it: two
bidders each bid once on a call, the auctioneer closes it and awards the lowest bid, a tie to the
earlier bidder; roles, a ledger with a chain per case, and bids kept closed until the award, whose
entry alone carries the amount. ``Run`` is its ``Desk`` with the pipeline kept in the run, holding two
calls, ``t1`` and ``t2``. Each request carries its caller's credential (``drive_entry.py``).

``bids`` reaches each kind the game refuses by: the state check (a second bid, a close with no bid),
the role check (a bid for another bidder, a close by a bidder), the authority (an unknown credential),
a closed call's bid (not afforded and not admissible, logged as a refusal), the award, and last,
entry's malformed draft (C-B5.29). ``tie`` is a tie, awarded to the earlier bidder.
"""

from collections.abc import Mapping

from functional import base as ex
from functional.base import Pos, Who
from functional.evaluate import Evaluator
from game_app import Game
from logical import components
from logical.components import BASE
from logical.declarations import Action, Condition, EventKind, GameDeclaration, LogRule, Roles
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

BIDDERS, STORE = ("ana", "bo"), "ledger"
TOKENS = {
    "tok-ana": Who("ana", ("bids as ana",)),
    "tok-bo": Who("bo", ("bids as bo",)),
    "tok-cy": Who("cy", ("runs the call",)),
    "tok-zed": Who("zed", ("outsider",)),
}
MU = {"bids as ana": {"bidder ana"}, "bids as bo": {"bidder bo"}, "runs the call": {"auctioneer"}}
GRANTS = frozenset(
    {("auctioneer", "call", None), ("auctioneer", "close", "open")}
    | {("auctioneer", "award", "closed")}
    | {(f"bidder {b}", f"bid {b}", "open") for b in BIDDERS}
)


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    if action == "award":
        return Pos("awarded", status="closed")
    return Pos("closed") if action == "close" else Pos("open")


def amount_ok(p):
    a = p.get("amount")
    return isinstance(a, int | float) and not isinstance(a, bool) and a > 0


def has_bid(bidder):
    def phi(x):
        return x.observation.get((x.case, f"bid_{bidder}")) is not None

    return phi


def any_bid(x):
    return any(x.observation.get((x.case, f"bid_{b}")) is not None for b in BIDDERS)


def award_of(e, positions, obs):
    bids = {b: r.value for b in BIDDERS if (r := obs.get((e.case, f"bid_{b}"))) is not None}
    awardee = min(bids, key=lambda b: (bids[b], BIDDERS.index(b))) if bids else None
    return {"awardee": awardee, "amount": bids.get(awardee)}


def declaration():
    """The declarations, as ``call_for_bids()`` builds them."""
    phis = {f"has_bid_{b}": has_bid(b) for b in BIDDERS} | {"any_bid": any_bid}
    keys = frozenset(f"bid_{b}" for b in BIDDERS)
    bids = tuple(
        Action(
            f"bid {b}",
            frozenset({"amount"}),
            ("open",),
            lambda p, b=b: {f"bid_{b}": p["amount"]},
            valid=amount_ok,
            guards=(("MUST NOT", f"has_bid_{b}"),),
        )
        for b in BIDDERS
    )
    return GameDeclaration(
        "call for bids",
        (
            Action("call", frozenset(), (None,)),
            *bids,
            Action("close", frozenset(), ("open",), guards=(("MUST", "any_bid"),)),
            Action("award", frozenset(), ("closed",), guards=(("MUST", "any_bid"),)),
        ),
        tau,
        {"open": {f"bid_{b}" for b in BIDDERS}, "closed": set(), "awarded": set()},
        tuple(Condition(n, f, keys) for n, f in phis.items()),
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


class Run:
    """One run: the desk's emulated world, sensor and actuator, its authority and its pipeline."""

    def __init__(self):
        self.decl, self.world, self.ledger, self.heads = declaration(), EmulatedWorld(), [], {}
        binding = emulated_bind(
            self.decl,
            [Sensor("desk", self.world, procedure="emulated read")],
            Actuator(self.decl, self.world),
            components.Custodian(self.identify, self.pipeline),
        )
        self.ev = Evaluator(binding, **BASE)
        self.x = {"world": {}, "held": ex.HeldState({"t1": None, "t2": None})}

    def identify(self, i):
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = TOKENS.get(i["credential"])
        verdict = ex.ALLOWED if who else ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": verdict}

    def pipeline(self, i):
        """The emulated pipeline: each entry names its case's previous entry's hash (C-B3.8)."""
        entries = []
        for e, payload, _ in i["payloads"]:
            entries.append(z := ex.entry(e, payload, predecessor=self.heads.get(e.case)))
            self.heads[e.case] = z.env.hash
        self.ledger.extend(entries)
        return {"entries": tuple(entries)}

    def grow(self):
        """The desk has no motion of its own."""


def reading(v):
    """The ledger's entries this resolution wrote: each kind, the award's awardee and amount, and the
    first hex digits of the entry's hash and its predecessor's."""
    out = []
    for z in v.get("ledger pipeline.entries") or ():
        award = [str(z.payload[k]) for k in ("awardee", "amount") if k in z.payload]
        link = f"{z.env.hash[:6]}<{(z.env.predecessor or '-')[:6]}"
        out.append(" ".join([z.env.kind, *award, link]))
    return "; ".join(out) or None


def by(who, action, case="t1", **params):
    return (action, {"case": case, "params": params, "credential": f"tok-{who}"})


GAME = Game("tender", "t1", Run, reading)
SEQUENCES = {
    "bids": [
        by("cy", "call"),
        by("ana", "bid ana", amount=5),
        by("ana", "bid ana", amount=3),
        by("ana", "bid bo", amount=1),
        by("ana", "close"),
        by("nobody", "close"),
        by("bo", "bid bo", amount=4),
        by("cy", "call", "t2"),
        by("cy", "close", "t2"),
        by("cy", "close"),
        by("bo", "bid bo", amount=1),
        by("cy", "award"),
        by("ana", "bid ana", "t2", amount=0),
        by("ana", "bid ana", "t2", amount=True),
    ],
    "tie": [
        by("cy", "call"),
        by("bo", "bid bo", amount=4),
        by("ana", "bid ana", amount=4),
        by("cy", "close"),
        by("cy", "award"),
    ],
}
