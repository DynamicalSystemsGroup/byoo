"""Play the media outlet in process on the base filling (default 2): no node, each write replies with its result.

Run from the repository's root: ``uv run --frozen python notes/mission-3/games/media_outlet/play.py``.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE, ROOT = Path(__file__).resolve().parent, Path(__file__).resolve().parents[4]
for p in (HERE, ROOT / "tests", ROOT / "spec"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import declaration as d
import hookups as h
from functional import base as ex
from functional.base import Act, HeldState, Pos
from functional.evaluate import Evaluator
from logical import components
from logical.components import BASE
from support.harness import emulated_bind

CASES = ("i1", "i2", "p1", "p2")


class Outlet:
    """The game bound to its emulated hookups, resolved one request at a time."""

    def __init__(self, points: int = 5000) -> None:
        self.decl, self.world, self.log = d.outlet(), h.world(points), h.Log()
        bound = emulated_bind(
            self.decl,
            h.sensors(self.world),
            h.actuator(self.decl, self.world),
            h.custodian(self.log),
            oracle_calls=components.oracle_calls(d.MEASURES),
        )
        self.ev = Evaluator(bound, **BASE)
        held = HeldState({"list": Pos("open"), **dict.fromkeys(CASES)})
        self.x: dict[str, object] = {"world": self.world.snapshot(), "held": held}

    def readers(self, changes: dict) -> None:
        """What readers do between resolutions, in the systems of record; the game sees it only when a sensor reads it."""
        for key, value in changes.items():
            self.world.put(key, value)

    def move(self, who, action, case=None, identity=None, **params) -> dict:
        """One resolution: ``who``'s request."""
        given = {
            "request": {"credential": f"tok-{who}", "draft": Act(action, case, params, identity)},
            "disturbance input": {"disturbance": self.world.disturbance()},
            "receipt input": {"receipts": ()},
        }
        self.x, v = self.ev.resolve(self.x, given)
        return v


def outcome(v: dict) -> str:
    """The decision and the move's result: ``refused`` with the refusals' kinds, or the state and what it wrote."""
    dec = v["decide.decision"]
    if isinstance(dec, ex.Refusal):
        return "refused " + ", ".join(
            f"{k} {n}" for _, ks, ns in dec.refusals for k, n in zip(ks, ns)
        )
    o = v["reply.result"].move_result
    return " ".join(filter(None, (o.kind, ",".join(o.written))))


WORDS = ("two sources on the vote", "no resident named", "no council money", "correction carried")
SCRIPT = [
    ("ed", "propose", "i1", {"topic": "harbour vote", "news_values": "relevance, conflict"}),
    ("wri", "draft", "i1", {}),
    ("ed", "send", "i1", {"segment": "paid"}),
    ("ed", "review", "i1", {"judgement": dict.fromkeys(d.PRINCIPLES, 4)}),
    ("ed", "review", "i1", {"judgement": dict(zip(d.PRINCIPLES, WORDS, strict=True))}),
    ("ed", "send", "i1", {"segment": "paid"}),
    ("mar", "post", "p1", {"text": "This week: the harbour vote, explained"}),
    ("ed", "counts", "p1", {}),
    ("mar", "counts", "p1", {}),
    ("ed", "assess", "i1", {"reply": "a reader queried the date; checked, it was right"}),
    ("ed", "a_y", None, {}),
]
OUTSIDE = {
    7: {("p1", "likes"): 41, ("p1", "reposts"): 6, ("p1", "views"): 900},
    9: {("i1", "opened"): 131},
}
"""What the readers do before the move of that number: they like the post, and open the issue."""


def main() -> None:
    o = Outlet()
    for n, (who, action, case, params) in enumerate(SCRIPT):
        o.readers(OUTSIDE.get(n, {}))
        v = o.move(who, action, case, **params)
        print(f"{n:>2} {who:<4} {action:<8} {case or '-':<3} {outcome(v)}")
        if action in ("send", "post") and outcome(v).startswith("applied"):
            got = {k: val for (c, k), val in o.world.values().items() if c == case}
            print(f"   receipt from the system of record: {got}")
        if action in ("counts", "assess") and outcome(v).startswith("applied"):
            for (c, k), r in sorted(v["observation.observation"].items()):
                if c == case and k in d.MEASURES_ONLY:
                    print(f"   reading {k}={r.value} from {r.source!r} ({r.procedure})")
        if action == "a_y":
            a = v["metric evaluation.metrics"]
            for m, x, ok in zip(o.decl.metric.metrics, a.values, a.within, strict=True):
                print(f"   metric {m.name} = {x:.3f} (range {m.eps}) {'within' if ok else 'OUT'}")
    print("beside the numbers, in the desk log (no metric reads them):")
    for z in o.log.entries("proposed") + o.log.entries("judged") + o.log.entries("reply entered"):
        who = z.env.actor.subject
        print(f"   {z.env.kind} {z.env.case} by {who}, {z.env.provenance}: {dict(z.payload)}")


if __name__ == "__main__":
    main()
