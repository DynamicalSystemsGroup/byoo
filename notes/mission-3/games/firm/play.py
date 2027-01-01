"""The firm played in process on the base filling, and the one command: ``python play.py`` prints each move.

Phase 3 design test, not phase 5's examples (R-18). The firm declares no sequencing rule, so it takes the engine
slot's null filling (the 12:13 ruling; WP40 default 2): each request is resolved through the base alone, in the
order it arrives, as ``tests/closure/test_null_filling.py`` plays the dock gate. No node runs.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE, HERE.parents[3] / "spec", HERE.parents[3] / "tests"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import declaration as d
import hookups as h
from functional import base as ex
from functional.base import Act, HeldState, Shock
from functional.evaluate import Evaluator
from logical import components
from logical.components import BASE
from support.harness import emulated_bind
from support.world import Actuator

OPENINGS = {
    "w1": {"needs": frozenset({"drafting"}), "hours": 12.0, "due": "2027-01-15"},
    "w2": {"needs": frozenset({"structural", "seal"}), "hours": 8.0, "due": "2027-01-22"},
    "w3": {"needs": frozenset({"drafting"}), "hours": 25.0, "due": "2027-01-29"},
}
"""The partner's three work items: the designer's, one drafting job, one sealed structural check, one long one."""


def identify(i: dict) -> dict:
    """The stand-in authority (C-B4): a credential in ``TOKENS`` is verified."""
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = d.TOKENS.get(i["credential"])
    return {
        "actor": who,
        "verdict": ex.ALLOWED if who else ex.refused([("credential not verified", "x")]),
    }


@dataclass
class Log:
    """The one record (the 16:50 row's fourth concept), in memory: each entry by store, each case's linked."""

    stores: dict[str, list[ex.Entry]] = field(default_factory=dict)
    heads: dict[str | None, str] = field(default_factory=dict)

    def pipeline(self, i: dict) -> dict:
        out = []
        for e, payload, stores in i["payloads"]:
            out.append(z := ex.entry(e, payload, predecessor=self.heads.get(e.case)))
            self.heads[e.case] = z.env.hash
            for name in stores:
                self.stores.setdefault(name, []).append(z)
        return {"entries": tuple(out)}


class Firm:
    """The firm bound to its emulated practice records, and its requests resolved one at a time."""

    def __init__(self) -> None:
        self.decl, self.records, self.log = d.firm(), h.PracticeRecords(), Log()
        bound = emulated_bind(
            self.decl,
            [h.sensor(self.records)],
            Actuator(self.decl, self.records),
            components.Custodian(identify, self.log.pipeline),
            oracle_calls=components.oracle_calls((d.utilisation,)),
        )
        self.ev = Evaluator(bound, **BASE)
        self.x = {"world": self.records.snapshot(), "held": HeldState(dict.fromkeys(h.ITEMS))}

    def act(
        self, who: str, action: str, case: str | None = None, outside=None, **params
    ) -> ex.Reply:
        """One request by ``who``; ``outside`` is a change the records take as the move is written."""
        given = {
            "request": {"credential": f"tok-{who}", "draft": Act(action, case, params)},
            "disturbance input": {"disturbance": Shock(outside or {})},
            "receipt input": {"receipts": ()},
        }
        self.x, v = self.ev.resolve(self.x, given)
        return v["reply.result"]


def said(reply: ex.Reply) -> str:
    """The reply in one line: admitted and the move's state, or refused by which check, kind and name."""
    if isinstance(reply.decision, ex.Refusal):
        check, kinds, names = reply.decision.refusals[0]
        return f"refused: {check} " + ", ".join(
            f"{k} {n}" for k, n in zip(kinds, names, strict=True)
        )
    return f"{reply.decision_state}, {reply.move_state}"


SCRIPT = (
    *(("ann", "open_item", c, None, p) for c, p in OPENINGS.items()),
    ("ann", "assign", "w1", None, {"assignee": "ben"}),
    ("ann", "assign", "w2", None, {"assignee": "ben"}),
    ("ann", "assign", "w3", None, {"assignee": "ben"}),
    ("ben", "assign", "w3", None, {"assignee": "ben"}),
    ("ann", "assign", "w3", None, {"assignee": "dee"}),
    ("ann", "assign", "w2", None, {"assignee": "cal"}),
    ("ben", "deliver", "w1", None, {}),
    ("cal", "accept", "w1", None, {"reviewer": "ben", "note": "fine"}),
    (
        "cal",
        "accept",
        "w1",
        None,
        {"reviewer": "cal", "note": "clear drawings; one more view asked"},
    ),
    ("ann", "assign", "w3", {(h.ROSTER, "ben"): 10.0}, {"assignee": "ben"}),
    ("ann", "assign", "w3", None, {"assignee": "ben"}),
    ("ann", "assign", "w3", None, {"assignee": "ann"}),
    ("ann", "a_y", None, None, {}),
)
"""The moves the one command plays: who, action, case, an outside change the records take, parameters."""
CORE = (
    "ann assign w1 assignee=ben -> admitted, applied",
    "ann assign w2 assignee=ben -> refused: state check not admissible qualified",
    "ann assign w3 assignee=ben -> refused: state check not admissible has_capacity",
)
"""R-4's core, as the command prints it: an assignment admitted, refused for qualifications, for capacity."""


def main() -> None:
    """Play ``SCRIPT`` and print each move, its outcome, and the records and the one record at the end."""
    firm = Firm()
    for who, action, case, outside, params in SCRIPT:
        reply = firm.act(who, action, case, outside, **params)
        shown = " ".join(
            f"{k}={v}" if k != "needs" else f"needs={sorted(v)}" for k, v in params.items()
        )
        booked = f" [records take {dict(outside)}]" if outside else ""
        extra = (
            f" utilisation={reply.decision.metrics.values[0]:.2f}"
            if action == "a_y" and reply.move_state
            else ""
        )
        print(
            f"{who} {action} {case or ''} {shown}{booked}".replace("  ", " ").rstrip(),
            "->",
            said(reply) + extra,
        )
    staff = firm.records.record(("w1", "staff"))[0]
    print("free hours:", {p: row["free"] for p, row in staff.items()})
    print("stages:", {c: (p.stage if p else None) for c, p in firm.x["held"].sigma.items()})
    print("the one record:", len(firm.log.stores["firm record"]), "entries")


if __name__ == "__main__":
    main()
