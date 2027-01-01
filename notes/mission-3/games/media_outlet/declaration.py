"""The media outlet's declaration (WP40-G3; D-2): a phase 3 design test, not phase 5's examples (R-9).

Written against the contracts at these Versions: C-P1 0.7, C-P2 0.8, C-P3 0.7, C-P4 0.10, C-P5 0.2, C-P6 0.1; C-K1 0.2,
C-K2 0.6, C-K3 0.4, C-K4 0.5, C-K5 0.3, C-K6 0.3, C-K7 0.4; C-B1 0.8, C-B2 0.7, C-B3 0.11, C-B4 0.2; C-B5 0.22. It imports
``spec/`` and edits none of it. The sketch is the spike's (``spike.md``, section 5); names and numbers no source gives
are the designer's and say so.

An issue moves proposed, drafted, reviewed, sent, assessed; a post is posted. The editor proposes, reviews, sends and
assesses; the writer drafts; the marketer posts and reads the feed's counts. The judgement is words, not numbers: the
editor's review names each of the code's four principles (spike S15) with its reason, the topic's news values are free
words (open question 12), and a reader's reply is entered in words. Each reaches the ledger through an event kind of
the review, proposal or assessment, and no metric, condition or guard reads any of them.
"""

from __future__ import annotations

from collections.abc import Mapping

from functional import base as ex
from functional.base import Pos
from logical.declarations import (
    A_Y,
    Action,
    Condition,
    EventKind,
    GameDeclaration,
    LogRule,
    Metric,
    Metrics,
    Roles,
    as_real,
)

PRINCIPLES = ("seek truth", "minimise harm", "act independently", "be accountable")
"""The four principles of the professional code (spike S15), each judged in words at review."""
SEGMENTS = ("all", "free", "paid")
NEXT = {
    "propose": "proposed",
    "draft": "drafted",
    "review": "reviewed",
    "send": "sent",
    "assess": "assessed",
    "post": "posted",
}
SCOPE = {"reviewed": {"email_status", "delivered"}, "posted": {"uri", "cid"}}
"""What each stage lets be written, the move's own stage or, for a new case, the one it enters (C-K2): the send's
receipt and the post's, both supplied by the system of record."""
PRICE = 10.0
"""The monthly price, the platform average (spike S4)."""
TARGET_MRR, TARGET_SEEN = 2000.0, 0.5
"""The designer's targets: monthly recurring revenue, and the share of paid readers seen in the last week."""
POST_COST = 3
"""The write budget's cost of one record created (spike S20)."""
MEASURES_ONLY = ("opened", "likes", "reposts", "replies", "views")
"""Measures read and shown, never metrics (open question 8): opens are inflated (S11), feed counts can be gamed and
misreported (S13, S14). A revision that makes one a metric changes this tuple, so it is visible."""
JUDGED = ("judged", "proposed", "reply entered")
"""The event kinds that carry words beside the numbers."""

MU = {
    "desk": frozenset({"editor"}),
    "staff": frozenset({"writer"}),
    "growth": frozenset({"marketer"}),
}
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
"""C-K1's grants. The feed's counts are granted to the marketer alone, so the editor proposes seeing the metrics and
not the post counts (open question 11, the designer's choice on S26 and S27)."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """Each write moves its case one stage on; an assessed issue is closed."""
    return Pos(NEXT[action], status="closed") if action == "assess" else Pos(NEXT[action])


def words(v: object) -> bool:
    return isinstance(v, str) and bool(v.strip())


def judged(p: Mapping[str, object]) -> bool:
    """A judgement names every principle once, each with its reason in words; a score is not a reason."""
    j = p.get("judgement")
    return isinstance(j, Mapping) and set(j) == set(PRINCIPLES) and all(map(words, j.values()))


def over_budget(x: ex.Belief) -> bool | None:
    """The feed's remaining write budget is below one post's cost; cannot be determined unread (open question 5)."""
    r = x.observation.get((x.case, "budget"))
    return None if r is None or not isinstance(r.value, int) else r.value < POST_COST


def _list(cases: Mapping[str, Mapping[str, object]], *names: str) -> tuple | None:
    row = cases.get("list", {})
    got = tuple(row.get(n) for n in names)
    return None if any(not isinstance(v, int | float) or isinstance(v, bool) for v in got) else got


def churn(cases: Mapping) -> float | None:
    """Monthly churn: those who left over those held in the month (spike S5, S7)."""
    if (got := _list(cases, "churned", "paid")) is None or sum(got) == 0:
        return None
    return got[0] / sum(got)


def regularity_shortfall(cases: Mapping) -> float | None:
    """How far the share of paid readers seen in the last week lies below target (S6, S7; a shortfall, C-P3.3)."""
    return None if (got := _list(cases, "seen_week")) is None else max(0.0, TARGET_SEEN - got[0])


def revenue_shortfall(cases: Mapping) -> float | None:
    """How far monthly recurring revenue, paid readers times the price, lies below target (S5; a shortfall)."""
    return None if (got := _list(cases, "paid")) is None else max(0.0, TARGET_MRR - got[0] * PRICE)


MEASURES = (churn, regularity_shortfall, revenue_shortfall)


def outlet() -> GameDeclaration:
    """The media outlet's declaration."""
    text = lambda name: lambda p: words(p.get(name))
    return GameDeclaration(
        "media outlet",
        (
            Action(
                "propose",
                frozenset({"topic", "news_values"}),
                (None,),
                valid=lambda p: words(p.get("topic")) and words(p.get("news_values")),
            ),
            Action("draft", at=("proposed",)),
            Action("review", frozenset({"judgement"}), ("drafted",), valid=judged),
            Action(
                "send",
                frozenset({"segment"}),
                ("reviewed",),
                wr=frozenset(SCOPE["reviewed"]),
                valid=lambda p: p.get("segment") in SEGMENTS,
            ),
            Action(
                "assess",
                frozenset({"reply"}),
                ("sent",),
                valid=text("reply"),
                rel=frozenset({"opened"}),
            ),
            Action(
                "post",
                frozenset({"text"}),
                (None,),
                wr=frozenset(SCOPE["posted"]),
                valid=text("text"),
                guards=(("SHOULD NOT", "over_budget"),),
            ),
            Action("counts", at=("posted",), kind="read", rel=frozenset(MEASURES_ONLY[1:])),
        ),
        tau,
        SCOPE,
        (Condition("over_budget", over_budget, frozenset({"budget"})),),
        roles=Roles(MU, GRANTS),
        metric=Metrics(
            (
                Metric("churn", ("churned", "paid"), as_real, 0.05),
                Metric("regularity shortfall", ("seen_week",), as_real, 0.1),
                Metric("revenue shortfall", ("paid",), as_real, 200.0),
            )
        ),
        ledger=(
            LogRule("judged", "desk log", fields=("judgement",), sigma=True),
            LogRule("proposed", "desk log", fields=("topic", "news_values")),
            LogRule("reply entered", "desk log", fields=("reply",)),
            LogRule("actuation", "desk log", fields=("move_result",)),
        ),
        events=(
            EventKind("judged", action="review", fields=("judgement",)),
            EventKind("proposed", action="propose", fields=("topic", "news_values")),
            EventKind("reply entered", action="assess", fields=("reply",)),
        ),
        sigma_reads="case",
    )
