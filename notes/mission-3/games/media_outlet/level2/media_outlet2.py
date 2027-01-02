"""The media outlet at level 2, pragmatic (WP40-G3.2): a phase 3 design test, not phase 5's examples (R-9).

Level 1's game (``../level1/media_outlet.py``), imported and not edited, with what level 2 adds: roles, three metrics,
the ledger that keeps the words, and the emulated hookups (R-9, default 6: no network call, no credential). Written
against C-P1 0.8, C-P2 0.11, C-P3 0.8, C-P4 0.11, C-P5 0.2; C-K1 0.2, C-K2 0.7, C-K3 0.4, C-K5 0.3, C-K6 0.3; C-B1 0.8,
C-B3 0.11, C-B4 0.2; C-B5 0.25. It imports ``spec/`` and edits none of it. Restored from the paused G3 commit
``bc1fe16e1`` (default 18); what no source gives is the designer's.

The editor proposes, reviews, sends and assesses; the writer drafts; the marketer posts and reads the feed's counts.
The topic's news values, the review's judgement on each of the code's four principles (S15) and a reader's reply reach
the ledger as words a person reports; no metric, condition or guard reads any of them.

Run from the repository's root: ``PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/media_outlet/level2/media_outlet2.py``.
"""

import hashlib
import sys
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path

LEVEL1 = str(Path(__file__).resolve().parents[1] / "level1")
if LEVEL1 not in sys.path:
    sys.path.insert(0, LEVEL1)

import media_outlet as one
from functional import base
from functional.base import ALLOWED, Act, HeldState, Pos, Who
from functional.evaluate import Evaluator
from logical import components
from logical import declarations as g
from logical.components import BASE
from logical.declarations import A_Y, LogRule
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

# The declaration: level 1's, with roles, metrics, the ledger, the receipts' scope and the budget's warning

SCOPE = {"reviewed": frozenset({"email_status", "delivered"}), "posted": frozenset({"uri", "cid"})}
"""What a move may write, checked against its own stage or, for a new case, the one it enters (C-K2): the receipts."""
PRICE, TARGET_MRR, TARGET_SEEN = 10.0, 2000.0, 0.5
"""The monthly price, the platform's average (S4); the designer's targets for revenue and the share seen weekly."""
POST_COST = 3
"""The write budget's cost of one record created (S20)."""
MEASURES_ONLY = ("opened", "likes", "reposts", "replies", "views")
"""Read and shown, never metrics (open question 8): opens are inflated (S11), feed counts can be gamed and misreported
(S13, S14). A revision that makes one a metric changes this tuple, so it is visible."""
WORDS = ("judged", "proposed", "reply entered")
"""The event kinds that carry a person's words beside the numbers."""
MU = {"desk": {"editor"}, "staff": {"writer"}, "growth": {"marketer"}}
GRANTS = frozenset(
    {
        ("editor", "propose", None),
        ("writer", "draft", "proposed"),
        ("editor", "review", "drafted"),
        ("editor", "send", "reviewed"),
        ("editor", "assess", "sent"),
        ("marketer", "post", None),
        ("marketer", "counts", "posted"),
        ("editor", A_Y, None),
        ("marketer", A_Y, None),
    }
)
"""C-K1's grants. The feed's counts go to the marketer alone, so the editor proposes seeing the metrics and not the
post counts (open question 11, the designer's choice on S26 and S27)."""


def over_budget(x: base.Belief) -> bool | None:
    """The feed's remaining write budget is below one post's cost; unread, or not a count (C-P1.13), it cannot be
    determined."""
    r = x.observation.get((x.case, "budget"))
    return None if r is None else r.value < POST_COST


def churn(cases: Mapping) -> float | base.UnknownFact:
    """Monthly churn: those who left over those held in the month (S5, S7); with none held, it cannot be determined.
    Each measure reads the list's counts, already checked for shape (C-P1.13)."""
    left, held = cases["list"]["churned"], cases["list"]["paid"]
    return left / (left + held) if left + held else base.UnknownFact("no paid reader this month")


def regularity_shortfall(cases: Mapping) -> float | base.UnknownFact:
    """How far the share of paid readers seen in the last week lies below target (S6, S7; a shortfall, C-P3.3); a
    share outside 0 to 1, or not a number, cannot be determined."""
    seen = cases["list"]["seen_week"]
    return max(0.0, TARGET_SEEN - seen) if 0 <= seen <= 1 else base.UnknownFact("not a share")


def revenue_shortfall(cases: Mapping) -> float:
    """How far monthly recurring revenue, paid readers times the price, lies below target (S5; a shortfall)."""
    return max(0.0, TARGET_MRR - cases["list"]["paid"] * PRICE)


MEASURES = (churn, regularity_shortfall, revenue_shortfall)


def game() -> g.GameDeclaration:
    """Level 1's game with level 2's slots filled; level 1's actions, stages and guards are kept as they are."""
    l1 = one.game()
    post = next(a for a in l1.actions if a.name == "post")
    more = {
        "send": {"wr": SCOPE["reviewed"]},
        "assess": {"rel": frozenset({"opened"})},
        "post": {"wr": SCOPE["posted"], "guards": (*post.guards, ("SHOULD NOT", "over_budget"))},
    }
    counts = g.Action("counts", at=("posted",), kind="read", rel=frozenset(MEASURES_ONLY[1:]))
    return replace(
        l1,
        actions=(*(replace(a, **more.get(a.name, {})) for a in l1.actions), counts),
        scope={**l1.scope, **SCOPE},
        conditions=(*l1.conditions, g.Condition("over_budget", over_budget, frozenset({"budget"}))),
        roles=g.Roles(MU, GRANTS),
        metric=g.Metrics(
            (
                g.Metric("churn", ("churned", "paid"), g.as_real, 0.05),
                g.Metric("regularity shortfall", ("seen_week",), g.as_real, 0.1),
                g.Metric("revenue shortfall", ("paid",), g.as_real, 200.0),
            )
        ),
        ledger=(
            LogRule("judged", "desk log", fields=("judgement",), sigma=True),
            LogRule("proposed", "desk log", fields=("topic", "news_values")),
            LogRule("reply entered", "desk log", fields=("reply",)),
            LogRule("actuation", "desk log", fields=("move_result",)),
        ),
        events=(
            g.EventKind("judged", action="review", fields=("judgement",)),
            g.EventKind("proposed", action="propose", fields=("topic", "news_values")),
            g.EventKind("reply entered", action="assess", fields=("reply",)),
        ),
        sigma_reads="case",
        shape={"budget": int, "paid": int, "free": int, "churned": int, "seen_week": float},
    )


# The emulated hookups: the subscription list (H1, H2), the payment processor (H3) and the social feed (H4, H5)

LIST, PROCESSOR, FEED = "subscription list", "payment processor", "social feed"
START = {("list", "paid"): 180, ("list", "free"): 2400, ("list", "seen_week"): 0.35}
"""The designer's numbers: 180 paid readers at the average price give $1,800 a month (S4)."""
CHURNED = 7
"""Those who left this month, a churn near S7's figures (the designer's)."""
TOKENS = {
    "tok-ed": Who("ed", ("desk",)),
    "tok-wri": Who("wri", ("staff",)),
    "tok-mar": Who("mar", ("growth",)),
    "tok-solo": Who("solo", ("desk", "staff", "growth")),
}
"""The editor, the writer, the marketer, and one person holding all three (S8)."""


class Outlets(EmulatedWorld):
    """The three systems' records in one emulated world. A post's ``budget`` is its account's (S20): a guard reads
    only its move's case, and the kit's stale test reads records by case and variable, not the sensor's view."""

    def record(self, key: tuple[str, str]) -> tuple[object, int] | None:
        return super().record(("account", "budget") if key[1] == "budget" else key)


def supply(w: EmulatedWorld, case: str, action: str, params: Mapping) -> dict:
    """Each move's receipt from its system: the send's email record (S17), the post's record (S21). A count the
    system holds that is not one is skipped, not crashed on (the 09:55 rule)."""
    count = lambda key: v if isinstance(v := w.values().get(key), int) else 0
    if action == "send":
        seg = params["segment"]
        n = sum(count(("list", s)) for s in ("paid", "free") if seg in (s, "all"))
        return {"email_status": "sent", "delivered": n}
    if isinstance(left := w.values().get(("account", "budget")), int):
        w.put(("account", "budget"), left - POST_COST)
    cid = hashlib.sha256(params["text"].encode("utf-8", "surrogatepass")).hexdigest()[:12]
    return {"uri": f"feed://outlet/post/{case}", "cid": cid}


def sensors(w: EmulatedWorld) -> list[Sensor]:
    """H1 with H2's email record, H3 and H5, each under its system's name and with its procedure (C-B1.5, C-B1.13)."""
    listed = ("paid", "free", "seen_week", "email_status", "delivered", "opened")
    feed = ("likes", "reposts", "replies", "views", "uri", "cid", "budget")
    bias = "seen_week is last seen within 7 days (the designer's proxy for regularity, S16); opens inflated (S11)"
    systems = {
        LIST: (listed, f"list read; {bias}"),
        PROCESSOR: (("churned",), "signed events, cancellations this month (S18, S19)"),
        FEED: (feed, "public API counts, platform-reported and open to error (S13)"),
    }
    return [Sensor(n, w, {k: k for k in ks}, procedure=p) for n, (ks, p) in systems.items()]


def identify(request: Mapping) -> dict:
    """The stand-in authority: a card the outlet knows, with its roles, or a refusal."""
    if stop := base.ended(request["after"]):
        return {"actor": None, "verdict": stop}
    who = TOKENS.get(request["credential"])
    verdict = ALLOWED if who else base.refused([("card not known", "credential")])
    return {"actor": who, "verdict": verdict}


@dataclass
class Log:
    """The desk log in memory, each case's entries linked (C-B3.8). A person's words are persisted as reported
    (C-B3.2); no log rule can declare a provenance, so the pipeline sets it by the event's kind."""

    stores: dict[str, list[base.Entry]] = field(default_factory=dict)
    heads: dict[str | None, str] = field(default_factory=dict)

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

    def entries(self, kind: str) -> tuple[base.Entry, ...]:
        return tuple(z for zs in self.stores.values() for z in zs if z.env.kind == kind)


# The game bound to its hookups, played in process on the base filling (default 2)


class Outlet:
    """The game bound to its emulated hookups, resolved one request at a time; ``seen`` is the last resolution's."""

    def __init__(self, points: int = 5000) -> None:
        self.decl, self.log = game(), Log()
        self.world = Outlets({**START, ("list", "churned"): CHURNED, ("account", "budget"): points})
        actuator = Actuator(self.decl, self.world, supply=supply)
        custodian = components.Custodian(identify, self.log.pipeline)
        calls = components.oracle_calls(MEASURES)
        bound = emulated_bind(
            self.decl, sensors(self.world), actuator, custodian, oracle_calls=calls
        )
        self.resolve = Evaluator(bound, **BASE).resolve
        held = HeldState({"list": Pos("open"), **dict.fromkeys(one.CASES)})  # the account's facts
        self.state, self.seen = {"world": self.world.snapshot(), "held": held}, {}

    def readers(self, changes: Mapping) -> None:
        """What readers do between resolutions, in the systems of record; the game sees it only when a sensor reads."""
        for key, value in changes.items():
            self.world.put(key, value)

    def move(
        self, card: str, action: str, case, identity: str | None = None, **params: object
    ) -> str:
        """One resolution, said as level 1 says it: the decision, its first reason, how the move ended, the stage."""
        given = {
            "request": {"credential": card, "draft": Act(action, case, params, identity)},
            "disturbance input": {"disturbance": self.world.disturbance()},
            "receipt input": {"receipts": ()},
        }
        self.state, self.seen = self.resolve(self.state, given)
        r = self.seen["reply.result"]
        d, said = r.decision, r.decision_state
        found = (
            [k[0] for _, k, _ in d.refusals] if said == "refused" else [k for k, _ in d.warnings]
        )
        said += f" ({found[0]})" if found else ""
        said += f" and {r.move_state}" if r.move_state else ""
        if case not in one.CASES:  # the account, a list or nothing: no stage to show
            return said
        at = self.state["held"].sigma[case]
        return f"{said}; {case} is {at.stage if at else 'not begun'}"


SCRIPT = [*one.SCRIPT[:7], ("tok-ed", "counts", "p1", {}), ("tok-mar", "counts", "p1", {})]
SCRIPT += [one.SCRIPT[7], ("tok-ed", A_Y, None, {})]
"""Level 1's script, with the editor refused the post counts, the marketer reading them, and the metrics assessed."""
OUTSIDE = {
    7: {("p1", "likes"): 41, ("p1", "reposts"): 6, ("p1", "views"): 900},
    9: {("i1", "opened"): 131},
}
"""What readers do before the move of that number: they like the post, then open the issue."""


def main() -> None:
    o = Outlet()
    for n, (card, action, case, params) in enumerate(SCRIPT):
        o.readers(OUTSIDE.get(n, {}))
        said = o.move(card, action, case, **params)
        print(f"{card:<8} {action:<8} {case or '-'}: {said}")
        if said.startswith("admitted") and action in ("send", "post"):
            got = {k: v for (c, k), v in sorted(o.world.values().items()) if c == case}
            print(f"    receipt from the system of record: {got}")
        if said.startswith("admitted") and action in ("counts", "assess"):
            for (c, k), r in sorted(o.seen["observation.observation"].items()):
                if c == case and k in MEASURES_ONLY:
                    print(f"    reading {k}={r.value} from the {r.source}")
        if action == A_Y:
            a = o.seen["metric evaluation.metrics"]
            for x, v, ok in zip(o.decl.metric.metrics, a.values, a.within, strict=True):
                where = "within" if ok else "outside"
                print(f"    metric {x.name} = {v:.3f} (range {x.eps}) {where}")
    print("beside the numbers, in the desk log (no metric reads them):")
    for z in (z for kind in ("proposed", "judged", "reply entered") for z in o.log.entries(kind)):
        words = {k: v for k, v in z.payload.items() if k != "from"}
        by = f"{z.env.kind} {z.env.case} by {z.env.actor.subject}, {z.env.provenance}"
        print(f"    {by}: {words}")


if __name__ == "__main__":
    main()
