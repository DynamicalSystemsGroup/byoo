"""The call for bids, for identity gating, each refusal kind and the worker (WP35-C6, D-2; default 2).

The game is drawn from ``tests/contract_examples/tender.py`` by reading it, not importing it: its
declaration with its roles and ledger, the credentials its authority verifies, and its emulated
pipeline, a head per case. Two things are C6's. An actor is issuer and subject together (C-B4.3), as
WP35-M7a's entry carries it (``../../mitigations/credentials.md``), and ``tok-down`` stands for an
authority that cannot be reached (C-B4.2). ``Run(identify)`` takes another identification, so that the
entry path can resolve a request as the actor it carries. A step's ``credential`` names the caller.
"""

from functional import base as ex
from functional.base import Pos, Who
from functional.evaluate import Evaluator
from game_app import Game
from logical import components
from logical.components import BASE
from logical.declarations import Action, Condition, EventKind, GameDeclaration, LogRule, Roles
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

CASE, BIDDERS, DOWN = "t1", ("ana", "bo"), "tok-down"
IDENTITIES = {
    "tok-ana": ("https://id.test", "ana", ("bids as ana",)),
    "tok-ana2": ("https://other.test", "ana", ("bids as ana",)),  # one subject, two issuers
    "tok-bo": ("https://id.test", "bo", ("bids as bo",)),
    "tok-cy": ("https://id.test", "cy", ("runs the call",)),
    "tok-dee": ("https://id.test", "dee", ("runs the call", "bids as bo", "x")),  # two roles
    "tok-zed": ("https://id.test", "zed", ("outsider",)),  # maps to no role
}
"""Each credential the authority verifies: issuer, subject and claims."""
MU = {"bids as ana": {"bidder ana"}, "bids as bo": {"bidder bo"}, "runs the call": {"auctioneer"}}
GRANTS = frozenset(
    {("auctioneer", "call", None), ("auctioneer", "close", "open")}
    | {("auctioneer", "award", "closed")}
    | {(f"bidder {b}", f"bid {b}", "open") for b in BIDDERS}
)


def tau(action, at, p):
    if action == "award":
        return Pos("awarded", status="closed")
    return Pos("closed") if action == "close" else Pos("open")


def amount_ok(p):
    a = p.get("amount")
    return isinstance(a, int | float) and not isinstance(a, bool) and a > 0


def has_bid(bidder):
    def phi(x):
        return x.observation.get((x.case, f"bid_{bidder}")) is not None

    phi.__name__ = f"has_bid_{bidder}"
    return phi


def any_bid(x):
    return any(x.observation.get((x.case, f"bid_{b}")) is not None for b in BIDDERS)


def declaration():
    """``call_for_bids()``, less the award's derived entry, which no line here reads."""
    keys = frozenset(f"bid_{b}" for b in BIDDERS)
    phis = {f"has_bid_{b}": has_bid(b) for b in BIDDERS} | {"any_bid": any_bid}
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
            *(LogRule(f"bid by {b}", "ledger", ("position",)) for b in BIDDERS),
            LogRule("refusal", "ledger", ("decision", "move_result")),
        ),
        events=tuple(
            EventKind(f"bid by {b}", variable=f"bid_{b}", fields=("position",)) for b in BIDDERS
        ),
    )


def identify(i):
    """The authority: a verified actor, credential not verified, or authority unreachable."""
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    if i["credential"] == DOWN:
        return {"actor": None, "verdict": ex.refused([("authority unreachable", "credential")])}
    if (found := IDENTITIES.get(i["credential"])) is None:
        return {"actor": None, "verdict": ex.refused([("credential not verified", "credential")])}
    return {"actor": Who(f"{found[0]}#{found[1]}", found[2]), "verdict": ex.ALLOWED}


class Run:
    """One run: an empty emulated world, the game bound to it, the ledger kept here."""

    def __init__(self, identify=identify):
        self.decl, self.world, self.ledger, self.heads = declaration(), EmulatedWorld(), [], {}
        binding = emulated_bind(
            self.decl,
            [Sensor("desk", self.world, procedure="emulated read")],
            Actuator(self.decl, self.world),
            components.Custodian(identify, self.pipeline),
        )
        self.ev = Evaluator(binding, **BASE)
        self.x = {"world": {}, "held": ex.HeldState({CASE: None})}

    def pipeline(self, i):
        entries = []
        for e, payload, _ in i["payloads"]:
            entries.append(z := ex.entry(e, payload, predecessor=self.heads.get(e.case)))
            self.heads[e.case] = z.env.hash
        self.ledger.extend(entries)
        return {"entries": tuple(entries)}

    def grow(self):
        """The world holds still between calls."""


def ask(who, action, case=CASE, **more):
    return (action, {"credential": f"tok-{who}", "case": case, **more})


def bid(who, amount, as_=None, **more):
    return ask(as_ or who, f"bid {who}", params={"amount": amount}, **more)


GAME = Game("call for bids", CASE, Run)
SEQUENCES = {
    "index": [
        ask("cy", "call"),
        bid("ana", 5, identity="b1"),
        bid("ana", 5, identity="b1"),  # a repeat: the first move's state
        bid("ana", 5, "ana2", identity="b1"),  # another issuer: a new move, on its merits
        bid("bo", 1, "ana"),
        ask("zed", "close"),
        ask("none", "close"),
        ask("down", "close"),
        ask("cy", "close", case="t9"),
        bid("bo", 4, "dee"),
        ask("cy", "close"),
        bid("bo", 1),
        ask("cy", "award"),
    ],
    "entry": [
        ask("cy", "call"),
        ask("none", "close"),
        ask("down", "close"),
        ask("cy", "frob"),
        bid("bo", 0),
        ask("cy", "close", case="t9"),
        bid("ana", 5),
    ],
    "worker": [
        ask("cy", "call"),
        bid("ana", 5),
        bid("bo", 4),
        ask("cy", "close"),
        ask("cy", "award"),
    ],
}
