"""The media outlet's emulated hookups (R-9, default 6): no network call, no credential.

Three kinds of system of record share one emulated world, each holding its own records, shaped by the spike's hookups
table: the subscription list (H1, H2), the payment processor (H3) and the social feed (H4, H5). Each sensor names its
system as the reading's source. The numbers at the start are the designer's: 180 paid readers at the platform's average
price give $1,800 a month (S4), and 7 who left this month give a churn near S7's figures.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from dataclasses import dataclass, field

from declaration import JUDGED
from functional import base as ex
from functional.base import Who
from logical import components
from support.world import Actuator, EmulatedWorld, Sensor

LIST, PROCESSOR, FEED = "subscription list", "payment processor", "social feed"
START = {
    ("list", "paid"): 180,
    ("list", "free"): 2400,
    ("list", "seen_week"): 0.35,
    ("list", "churned"): 7,
}
TOKENS = {
    "tok-ed": Who("ed", ("desk",)),
    "tok-wri": Who("wri", ("staff",)),
    "tok-mar": Who("mar", ("growth",)),
    "tok-solo": Who("solo", ("desk", "staff", "growth")),
}
"""What the stand-in authority verifies: the editor, the writer, the marketer, and one person holding all three (S8)."""


class Outlets(EmulatedWorld):
    """The emulated world, one representation of it: a post's ``budget`` is its account's, the feed's write budget
    being the account's and not the post's (S20). The kit's sensors and actuator read it by ``(case, variable)``."""

    def record(self, key: tuple[str, str]) -> tuple[object, int] | None:
        return super().record(("account", "budget") if key[1] == "budget" else key)


def world(points: int = 5000) -> Outlets:
    """The three systems' records; the feed account's write budget is an hour's points (S20)."""
    return Outlets({**START, ("account", "budget"): points})


def supply(w: EmulatedWorld, case: str, action: str, params: Mapping) -> dict:
    """What each system supplies as a move's receipt: the send's email record (S17), the post's record (S21)."""
    if action == "send":
        seg = params["segment"]
        n = sum(w.values()[("list", s)] for s in ("paid", "free") if seg in (s, "all"))
        return {"email_status": "sent", "delivered": n}
    w.put(
        ("account", "budget"), w.record(("account", "budget"))[0] - 3
    )  # each record created costs 3 points (S20)
    cid = hashlib.sha256(params["text"].encode()).hexdigest()[:12]
    return {"uri": f"feed://outlet/post/{case}", "cid": cid}


def actuator(decl, w: EmulatedWorld) -> Actuator:
    return Actuator(decl, w, supply=supply)


def sensors(w: EmulatedWorld) -> list[Sensor]:
    """H1 with H2's email record, H3 and H5, each under its system's name and with its procedure (C-B1.5, C-B1.13)."""
    listed = ("paid", "free", "seen_week", "email_status", "delivered", "opened")
    feed = {k: k for k in ("likes", "reposts", "replies", "views", "uri", "cid")}
    return [
        Sensor(
            LIST,
            w,
            {k: k for k in listed},
            procedure="list read; seen_week is last seen within 7 days (the designer's proxy for"
            " regularity, S16); opens inflated by image preloading (S11)",
        ),
        Sensor(
            PROCESSOR,
            w,
            {"churned": "churned"},
            procedure="signed subscription events, cancellations this month (S18, S19)",
        ),
        Sensor(
            FEED,
            w,
            {**feed, "budget": "budget"},
            procedure="public API counts, platform-reported and open to error (S13)",
        ),
    ]


def identify(i: Mapping) -> dict:
    """The stand-in authority: a credential in :data:`TOKENS` is verified."""
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = TOKENS.get(i["credential"])
    return {
        "actor": who,
        "verdict": ex.ALLOWED if who else ex.refused([("credential not verified", "x")]),
    }


@dataclass
class Log:
    """The desk log in memory, each case's entries linked (C-B3.8). Words a person gives are persisted as reported
    (C-B3.2): no log rule can declare a provenance, so the pipeline sets it by the event's kind."""

    stores: dict[str, list[ex.Entry]] = field(default_factory=dict)
    heads: dict[str | None, str] = field(default_factory=dict)

    def pipeline(self, i: Mapping) -> dict:
        out = []
        for e, payload, stores in i["payloads"]:
            prov = "reported" if e.kind in JUDGED else None
            out.append(
                z := ex.entry(e, payload, predecessor=self.heads.get(e.case), provenance=prov)
            )
            self.heads[e.case] = z.env.hash
            for name in stores:
                self.stores.setdefault(name, []).append(z)
        return {"entries": tuple(out)}

    def entries(self, kind: str) -> tuple[ex.Entry, ...]:
        return tuple(z for zs in self.stores.values() for z in zs if z.env.kind == kind)


def custodian(log: Log) -> components.Custodian:
    return components.Custodian(identify, log.pipeline)
