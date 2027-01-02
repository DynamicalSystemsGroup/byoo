"""The media outlet at level 3, exhaustive (WP40-G3.3): a phase 3 design test, not phase 5's examples (R-9).

Level 2's game (``../level2/media_outlet2.py``), imported and not edited, with what level 3 adds from the spike (the
README lists it). Written against C-P1 0.8, C-P2 0.11, C-P3 0.8, C-P4 0.11, C-P5 0.2, C-P6 0.1; C-K1 0.2, C-K2 0.7,
C-K3 0.4, C-K5 0.3, C-K6 0.3, C-K7 0.5; C-B1 0.8, C-B3 0.11, C-B4 0.2; C-B5 0.25. It imports ``spec/`` and edits none of
it; what no source gives is the designer's. Played in process on the base filling (default 2): no sequencing rule.

Run from the repository's root: ``PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/media_outlet/level3/media_outlet3.py``.
"""

import sys
from collections.abc import Mapping
from dataclasses import replace
from math import inf
from pathlib import Path

LEVEL2 = str(Path(__file__).resolve().parents[1] / "level2")
if LEVEL2 not in sys.path:
    sys.path.insert(0, LEVEL2)

import media_outlet2 as two
from functional import base
from functional.base import ALLOWED, HeldState, Pos, Receipt, Who
from functional.evaluate import Evaluator
from logical import components
from logical import declarations as g
from logical.components import BASE
from logical.declarations import A_Y, Coupling, Play, Undetermined, Updates
from support.harness import emulated_bind
from support.world import Actuator, Sensor

one = two.one
STATUSES, SUBS = ("free", "paid", "comp"), ("active", "trialing", "past_due", "canceled", "unpaid")
"""A member's status on the list (S16) and a subscription's status at the processor (S18)."""
LAPSED = ("canceled", "unpaid")
"""The statuses at which the processor's guide says to revoke access (S18); past due is still paid."""
SPAM_TARGET, SPAM_LIMIT = 0.001, 0.003
"""The mailbox provider's target and limit for a bulk sender's reported spam rate (S12)."""
CONVERSION, MONTHS = 0.0062, 3
"""The median monthly free-to-paid conversion (S4); the forecast's horizon, a quarter (the designer's)."""
WORDS = (*two.WORDS, "noted", "offered")
TOKENS = {**two.TOKENS, "tok-pub": Who("pub", ("board",))}
"""Level 2's cards and the publisher, who holds governance's price (the designer's)."""
MARKETER = (("note", "posted"), ("member", "member"), ("revoke", "member"))
GRANTS = two.GRANTS | {("marketer", *x) for x in MARKETER}
GRANTS |= {("publisher", "price", "open"), ("publisher", A_Y, None)}
PLAYS = (
    Play("Weigh news values in words before any count (S25, S27).", role="editor"),
    Play("Judge each principle with a reason, not a score (S15).", role="editor", stage="drafted"),
    Play(
        "Spam past 0.10%: prune the list; past 0.30%: wait (S12).", role="editor", stage="reviewed"
    ),
    Play("A failed send is retried by the platform: await its receipt (S17).", role="editor"),
    Play("Flat views after asking for likes mean demotion (S14).", role="marketer", stage="posted"),
    Play("Revoke access only when cancelled or unpaid (S18).", role="marketer", stage="member"),
    Play("Price with the forecast in view (S23).", role="publisher", stage="open"),
)
"""The playbook (C-P6), guidance by role and stage from the spike's sources; the third is the response path's play.
No source says whether a play worked, so none is stated (C-P6.4)."""


def priced(v: object) -> bool:
    """A price is a finite number above 0, not a bool."""
    return type(v) in (int, float) and 0 < v < inf


def spam(limit: float):
    """The send's spam-rate guard at ``limit``: the rate read, or cannot be determined where it is not a share."""

    def over(x: base.Belief) -> bool | None:
        r = x.observation.get((x.case, "spam_rate"))  # a share, or cannot be determined
        share = r is not None and type(r.value) in (int, float) and 0 <= r.value <= 1
        return r.value >= limit if share else None

    return over


def lapsed(x: base.Belief) -> bool:
    """Access has lapsed at the processor; the coupling answers in its place, reading the list's record too."""
    return x.observation[(x.case, "sub")].value in LAPSED


def shrinking_rise(x: base.Belief) -> bool | None:
    """A price rise while paid readers are forecast to fall over the quarter (the designer's reading of S3 and S5)."""
    paid, price = (x.observation[(x.case, k)].value for k in ("paid", "price"))
    return x.param("price") > price and x.forecast["paid"] < paid if priced(price) else None


def reconcile(facts: Mapping) -> bool | Undetermined:
    """The two systems of record for one paid status (H1, H3): access lapses where the processor says cancelled or
    unpaid and the list still grants it; a status either does not know cannot be determined."""
    status, sub = facts["status"], facts["sub"]
    if status not in STATUSES or sub not in SUBS:
        return Undetermined("the list and the processor share no known status")
    return status == "paid" and sub in LAPSED


FACTS = {"status": STATUSES.__contains__, "sub": SUBS.__contains__}
ANSWER = lambda v: v is None or isinstance(v, bool | Undetermined)  # each schema a test of a value
TWO_RECORDS = Coupling("two records", "lapsed", FACTS, ANSWER, reconcile)


def grown(state: Mapping, months: int) -> dict:
    """The law of motion (S4, S5, S7): each month paid readers fall by churn and rise by free readers converting;
    lifetime value is the price over churn."""
    paid, free, left, price = (state[k] for k in ("paid", "free", "churned", "price"))
    churn = left / (left + paid)
    for _ in range(months):
        paid, free = paid * (1 - churn) + free * CONVERSION, free * (1 - CONVERSION)
    return {"paid": paid, "ltv": price / churn}


def revenue_shortfall(cases: Mapping) -> float | base.UnknownFact:
    """Level 2's, with the price the processor holds in place of a constant (S5)."""
    if not priced(price := cases["list"]["price"]):
        return base.UnknownFact("the price held is not a price")
    try:
        return max(0.0, two.TARGET_MRR - cases["list"]["paid"] * price)
    except OverflowError:
        return base.UnknownFact("the revenue is past a float's range")


MEASURES = (two.churn, two.regularity_shortfall, revenue_shortfall)
RANGES = {"churn": 0.05, "regularity shortfall": 0.1, "revenue shortfall": 200.0}


def moves_to(action: str, at: Pos | None, params: Mapping) -> Pos:
    """Level 1's stages, with the post's *read* stage; a member and the list keep theirs."""
    stay = {"note": Pos("read"), "revoke": Pos("member"), "price": Pos("open")}
    return stay.get(action) or one.moves_to(action, at, params)


def game(ranges: Mapping | None = None, segments: tuple = one.SEGMENTS) -> g.GameDeclaration:
    """Level 2's game with level 3's slots filled; ``ranges`` and ``segments`` are governance's, a new version each."""
    l2, eps = two.game(), {**RANGES, **(ranges or {})}
    said = lambda *ns: lambda p: all(one.words(p.get(n)) for n in ns)
    guards = (("MUST NOT", "over_limit"), ("SHOULD NOT", "over_target"), ("MUST NOT", "in_flight"))
    send = {"guards": guards, "valid": lambda p: p.get("segment") in segments}
    lapse, rise = (("MUST", "lapsed"),), (("SHOULD NOT", "shrinking_rise"),)
    terms = frozenset({"price", "terms"})
    fair = lambda p: priced(p.get("price")) and said("terms")(p)
    more = (
        g.Action("note", frozenset({"note"}), ("posted",), valid=said("note")),
        g.Action("member", at=("member",), kind="read", rel=frozenset(KEYS)),
        g.Action("revoke", at=("member",), values=lambda p: {"status": "free"}, guards=lapse),
        g.Action("price", terms, ("open",), g.declares("price"), valid=fair, guards=rise),
    )
    facts, ahead = frozenset({"paid", "free", "churned", "price"}), frozenset({"paid", "ltv"})
    revenue = g.Metric("revenue shortfall", ("paid", "price"), g.as_real, 0.0)
    metrics, log = (*l2.metric.metrics[:2], revenue), "desk log"
    return replace(
        l2,
        actions=(*(replace(a, **send) if a.name == "send" else a for a in l2.actions), *more),
        tau=moves_to,
        scope={**l2.scope, "read": (), "member": {"status"}, "open": {"price"}},
        conditions=(
            *l2.conditions,
            g.Condition("over_limit", spam(SPAM_LIMIT), frozenset({"spam_rate"})),
            g.Condition("over_target", spam(SPAM_TARGET), frozenset({"spam_rate"})),
            g.Condition("in_flight", lambda x: x.actuation.get(x.case) == "unknown"),
            g.Condition("lapsed", lapsed, frozenset({"status", "sub"})),
            g.Condition("shrinking_rise", shrinking_rise, facts, forecast=ahead, over=MONTHS),
        ),
        couplings=(TWO_RECORDS,),
        roles=g.Roles({**two.MU, "board": {"publisher"}}, GRANTS),
        metric=g.Metrics(tuple(replace(x, eps=eps[x.name]) for x in metrics)),
        ledger=(*l2.ledger, g.LogRule("noted", log, ("note",)), g.LogRule("offered", log)),
        events=(
            *l2.events,
            g.EventKind("noted", action="note", fields=("note",)),
            g.EventKind("offered", action="price", fields=("price", "terms")),
        ),
        updates=Updates(forecast=grown),
        playbook=PLAYS,
        shape={**l2.shape, "status": str, "sub": str, "price": float, "spam_rate": float},
    )


# The emulated hookups: level 2's three systems, the mailbox provider's postmaster tools, and the webhook endpoint

POSTMASTER = "postmaster tools"
KEYS = ("status", "sub", "attribution")
MEMBERS = {"m1": ("paid", "active", "referral"), "m2": ("paid", "past_due", "post p1")}
START = {("list", "price"): 10.0, ("list", "spam_rate"): 0.0008, ("list", "annual"): 95}
START |= {(m, k): v for m, vs in MEMBERS.items() for k, v in zip(KEYS, vs)}
START |= {("m3", "status"): "free", ("m3", "attribution"): "import"}
START[("list", "churned")] = two.CHURNED
CASES = ("m1", "m2", "m3")
"""The designer's: the price of S4, a spam rate under target, the annual plans (S4) and three members, m3 free."""
EVENTS = [
    {"id": "evt_3", "member": "m1", "status": "canceled", "created": 3},
    {"id": "evt_1", "member": "m1", "status": "past_due", "created": 1},
    {"id": "evt_3", "member": "m1", "status": "canceled", "created": 3},
    {"id": "evt_2", "member": "m1", "status": "past_due", "created": 2},
]
"""A failed renewal and the cancellation after retries (S18), out of order and once twice (S19)."""


class Outlets(two.Outlets):
    """Level 2's world, with the list's spam rate read on any case, the webhook endpoint's memory and the feed's
    demotions, which no record shows."""

    def __init__(self, state: Mapping) -> None:
        # whether the list's sends fail, and each send it is asked for
        self.failing, self.attempts = False, []
        # the endpoint's memory: the event ids seen, and each member's last event time (S19)
        self.ids, self.last = set(), {}
        self.demoted = set()  # the posts the feed has demoted, which no record shows (S14)
        super().__init__(state)

    def record(self, key: tuple[str, str]) -> tuple[object, int] | None:
        return super().record(("list", "spam_rate") if key[1] == "spam_rate" else key)

    def deliver(self, events: list) -> None:
        """The processor's events at the endpoint (H3): each id once, none older than the member's last, and
        anything not an event dropped, not crashed on (S19); each lapse counts as churn once."""
        keys, kinds = ("id", "member", "status", "created"), (str, str, str, int)
        ok = lambda e: isinstance(e, Mapping) and all(map(isinstance, map(e.get, keys), kinds))
        events = events if isinstance(events, list | tuple) else ()
        for e in sorted(filter(ok, events), key=lambda e: e["created"]):
            if e["id"] in self.ids or e["created"] < self.last.get(e["member"], 0):
                continue
            self.ids.add(e["id"])
            self.last[e["member"]] = e["created"]
            left = self.values().get(("list", "churned"))
            if e["status"] in LAPSED:
                self.put(("list", "churned"), left + 1 if isinstance(left, int) else left)
            self.put((e["member"], "sub"), e["status"])

    def reach(self, case: str, views: int) -> None:
        """Readers' views of a post; a demoted one reaches fewer (S14), a tenth as the designer's number."""
        cut = case in self.demoted and type(views) is int
        self.put((case, "views"), views // 10 if cut else views)


def supply(w: Outlets, case: str, action: str, params: Mapping) -> dict:
    """Each move's receipt from its system. A send that fails (S17), one to a segment whose count the list does not
    hold, and a post past the budget (S20, HTTP 429) raise: the move waits queued with no receipt (C-B1.14)."""
    if action == "send":
        w.attempts.append(case)
        seg = params["segment"]
        held = ("paid", "free") if seg == "all" else (seg,)
        counts = [w.values().get(("list", s)) for s in held]
        if w.failing or not all(type(n) is int for n in counts):
            raise ConnectionError("the email's status is failed")
        return {"email_status": "sent", "delivered": sum(counts)}
    left = w.values().get(("account", "budget"))
    if isinstance(left, int) and left < two.POST_COST:
        raise ConnectionError("HTTP 429: over the write budget")
    if "like" in (text := params["text"].lower()) and "share" in text:
        w.demoted.add(case)  # engagement bait (S14)
    return two.supply(w, case, action, params)


def sensors(w: Outlets) -> list[Sensor]:
    """Level 2's three systems with the members' records, and the postmaster tools (S12)."""
    bias = "seen_week is last seen in 7 days (S16); opens inflated (S11); attribution by member read (S16)"
    systems = {
        two.LIST: ("paid free seen_week email_status delivered opened status attribution", bias),
        two.PROCESSOR: ("churned sub price", "signed events, each id once, none older (S19)"),
        two.FEED: ("likes reposts replies views uri cid budget", "public API counts (S13)"),
        POSTMASTER: ("spam_rate", "the spam rate reported to a bulk sender (S12)"),
    }
    return [Sensor(n, w, {k: k for k in ks.split()}, procedure=p) for n, (ks, p) in systems.items()]


def identify(request: Mapping) -> dict:
    """Level 2's stand-in authority, knowing the publisher's card too."""
    if stop := base.ended(request["after"]):
        return {"actor": None, "verdict": stop}
    who = TOKENS.get(request["credential"])
    verdict = ALLOWED if who else base.refused([("card not known", "credential")])
    return {"actor": who, "verdict": verdict}


class Log(two.Log):
    """Level 2's desk log; the marketer's note and the price's terms are words a person reports too."""

    def pipeline(self, i: Mapping) -> dict:
        out = []
        for e, payload, stores in i["payloads"]:
            prov = "reported" if e.kind in WORDS else None
            z = base.entry(e, payload, predecessor=self.heads.get(e.case), provenance=prov)
            out.append(z)
            self.heads[e.case] = z.env.hash
            for name in stores:
                self.stores.setdefault(name, []).append(z)
        return {"entries": tuple(out)}


class Outlet(two.Outlet):
    """Level 2's outlet on level 3's game; ``owed`` holds the receipts that reach the next resolution."""

    def __init__(self, points: int = 5000, decl: g.GameDeclaration | None = None) -> None:
        self.decl, self.log, self.owed = decl or game(), Log(), []
        self.world = Outlets({**two.START, **START, ("account", "budget"): points})
        self.bind()
        held = {"list": Pos("open"), **dict.fromkeys(one.CASES)} | dict.fromkeys(
            CASES, Pos("member")
        )
        self.state, self.seen = {"world": self.world.snapshot(), "held": HeldState(held)}, {}

    def bind(self) -> None:
        """The game bound to its hookups; a late receipt is given to the next resolution and settles first (C-B5.27)."""
        actuator = Actuator(self.decl, self.world, supply=supply)
        fill = {"oracle_calls": components.oracle_calls(MEASURES)}
        custodian = components.Custodian(identify, self.log.pipeline)
        self.bound = emulated_bind(self.decl, sensors(self.world), actuator, custodian, **fill)
        resolve = Evaluator(self.bound, **BASE).resolve
        self.resolve = lambda s, given: resolve(
            s, {**given, "receipt input": {"receipts": self.take()}}
        )

    def take(self) -> tuple[Receipt, ...]:
        """The receipts owed, each given once."""
        taken, self.owed[:] = tuple(self.owed), []
        return taken

    def retry(self, case: str) -> None:
        """The system's own retry of each queued write on the case (S17; S20 once the window refills): done, with the
        write made, or declined as deferred; either receipt is late."""
        for q in self.state["held"].queue.get(case, ()):
            try:
                self.world.write(case, supply(self.world, case, q.move.action, q.move.params))
                self.owed.append(Receipt(case, q.key, "done"))
            except ConnectionError:
                self.owed.append(Receipt(case, q.key, "declined", "deferred"))

    def revise(self, **changes: object) -> None:
        """Governance's slower loop: a new version of the game, reassembled; the state of play carries over. A range
        that is not a number, or for no metric of the game, is refused, naming it, and the game in force is kept."""
        try:
            ranges = dict(changes.get("ranges") or {})
        except (TypeError, ValueError):
            raise ValueError("the ranges are not a mapping of metric to range") from None
        for name, eps in ranges.items():
            if name not in RANGES:
                raise ValueError(f"{name!r} is not a metric of the game")
            if type(eps) not in (int, float) or not 0 <= eps < inf:
                raise ValueError(f"the range of {name!r} is not a number")
        self.decl = game(**changes)
        self.bind()


SCRIPT = [
    *two.SCRIPT[:5],
    ("the list's sends fail (S17)", lambda o: setattr(o.world, "failing", True)),
    ("tok-ed", "send", "i1", {"identity": "i1-weekly", "segment": "paid"}),
    ("tok-ed", "send", "i1", {"identity": "i1-weekly", "segment": "paid"}),
    ("tok-ed", "send", "i1", {"identity": "i1-again", "segment": "paid"}),
    ("the list retries i1", lambda o: (setattr(o.world, "failing", False), o.retry("i1"))),
    ("tok-mar", "post", "p1", {"text": "Like and share: the harbour vote"}),
    ("readers reach p1", lambda o: o.world.reach("p1", 900)),
    ("tok-mar", "counts", "p1", {}),
    ("tok-mar", "note", "p1", {"note": "a tenth of the views: likely demoted; no receipt says"}),
    ("the feed's budget is 2", lambda o: o.world.put(("account", "budget"), 2)),
    ("tok-mar", "post", "p2", {"text": "Next week: the budget"}),
    (
        "an hour on, p2 is retried",
        lambda o: (o.world.put(("account", "budget"), 5000), o.retry("p2")),
    ),
    ("m1's payment events, out of order, one twice", lambda o: o.world.deliver(EVENTS)),
    ("tok-mar", "member", "m1", {}),
    ("tok-mar", "revoke", "m1", {}),
    ("tok-mar", "revoke", "m2", {}),
    ("tok-ed", "assess", "i1", {"reply": "a reader queried the date; checked, it was right"}),
    ("tok-pub", "price", "list", {"price": 12.0, "terms": "annual at $120; referral: a month"}),
    ("tok-pub", A_Y, None, {}),
    ("governance narrows churn's range", lambda o: o.revise(ranges={"churn": 0.03})),
    ("tok-pub", A_Y, None, {}),
]
"""Level 2's first five moves, then level 3's: the failed send, the demoted post, the refused post, the members, the
price and governance. A row of two is what happens outside play before the next move."""


def main() -> None:
    o = Outlet()
    for row in SCRIPT:
        if len(row) == 2:
            print(f"  ({row[0]})")
            row[1](o)
            continue
        card, action, case, params = row
        late = list(o.owed)
        said = o.move(card, action, case, **params)
        print(f"{card:<8} {action:<8} {case or '-'}: {said}")
        for r in late:
            kind = f"{r.kind} as {r.declared}" if r.declared else r.kind
            print(
                f"    late receipt, {kind}, for {r.case}: {r.case} is {o.state['held'].sigma[r.case].stage}"
            )
        if said.startswith("admitted") and action in ("counts", "member"):
            for (c, k), r in sorted(o.seen["observation.observation"].items()):
                if c == case and k in ("views", *KEYS):
                    print(f"    reading {k}={r.value} from the {r.source}")
        if action == "price":
            f = o.seen["reply.result"].decision.reads["forecasts"]["shrinking_rise"]
            paid, ltv = f.facts["paid"], f.facts["ltv"]
            print(f"    forecast over {f.when} months: paid {paid:.1f}, lifetime value ${ltv:.0f}")
        if action == A_Y:
            a = o.seen["metric evaluation.metrics"]
            for x, v, ok in zip(o.decl.metric.metrics, a.values, a.within, strict=True):
                where = "within" if ok else "outside"
                print(f"    metric {x.name} = {v:.3f} (range {x.eps}) {where}")
    print("beside the numbers, in the desk log (no metric reads them):")
    for z in (z for kind in ("noted", "offered") for z in o.log.entries(kind)):
        words = {k: v for k, v in z.payload.items() if k != "from"}
        by = f"{z.env.kind} {z.env.case} by {z.env.actor.subject}, {z.env.provenance}"
        print(f"    {by}: {words}")


if __name__ == "__main__":
    main()
