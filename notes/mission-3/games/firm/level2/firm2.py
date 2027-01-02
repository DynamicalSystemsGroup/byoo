"""The firm at level 2 (WP40-G4.2), pragmatic: roles, the practice records, a metric and the one record.

Phase 3 design test, not phase 5's examples (R-18). In ``spec/``'s forms, imported and not edited, against C-P1 0.8,
C-P2 0.11, C-P3 0.8, C-P4 0.11, C-P5 0.2, C-K1 0.2, C-K2 0.7, C-K3 0.4, C-K5 0.3, C-B1 0.8 and C-B4 0.2
(`notes/mission-2/architecture/contracts/`). Restored from the paused G4 commit ``a7796a41f`` on top of level 1,
whose roster and work list it imports as the practice records' contents.

A partner opens a work item and assigns it from above (16:51, 16:52); the assignee delivers; a reviewer accepts it,
with a note beside the numbers, or returns it. The core's refusals are MUST guards over what the records say. Who
holds an item is a fact in the records (``assignee``), not level 1's stage; the records derive ``staff``, read on
every item's case, as ``spec/`` gives a guard its move's case alone (base defect 15). ``self_review`` reads the
reviewer the caller names *(said so: spec/'s guard sees no actor, base defect 18)*. Names and numbers are the
designer's, from the spike's sketch (`../spike.md`, section 5).
"""

from __future__ import annotations

import sys
from collections.abc import Mapping
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE.parent / "level1") not in sys.path:
    sys.path.insert(0, str(HERE.parent / "level1"))

import firm  # level 1: its roster and work list
from functional import base as ex
from functional.base import Act, HeldState, Pos, Shock, Who
from functional.evaluate import Evaluator
from logical import components
from logical import declarations as dl
from logical.components import BASE
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

OPENINGS = {c: {"needs": q, "hours": float(h), "due": d} for c, (q, h, d) in firm.ITEMS.items()}
"""Level 1's work list, as the partner opens it: qualifications needed, hours and deadline."""
ROSTER = "roster"
"""The records' own key for a person's committed hours: ``(ROSTER, person)``."""
MU = {"partners": {"partner", "reviewer"}, "juniors": {"staff"}, "seniors": {"staff", "reviewer"}}
"""The authority's claims to roles (C-P5): a partner reviews, and so does a senior."""
GRANTS = frozenset(
    {("partner", "open_item", None), ("partner", "assign", "open"), ("partner", dl.A_Y, None)}
    | {("staff", "deliver", "assigned"), ("partner", "deliver", "assigned")}
    | {("reviewer", "accept", "delivered"), ("reviewer", "return", "delivered")}
)
"""C-K1's grants: only a partner opens and assigns an item, from above (16:52)."""
CLAIMS = {"ann": "partners", "ben": "juniors", "cal": "seniors"}
TOKENS = {f"tok-{p}": Who(p, (c,)) for p, c in CLAIMS.items()}
"""The stand-in authority's verified actors (C-B4); a subject is the name the records keep as assignee."""


def _hours(v: object) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool)


class PracticeRecords(EmulatedWorld):
    """The emulated practice records (the spike's H1), the system of record (the 16:50 row's seventh concept).

    An assignment commits the item's hours and an acceptance gives them back. Each record's token stands for the
    kind's entity tag, so a write whose read went stale is not made (C-B1.2 to C-B1.4). ``staff`` is derived (C-P1.8).
    """

    def __init__(self) -> None:
        self.people, self.items = firm.PEOPLE, tuple(firm.ITEMS)
        super().__init__({(ROSTER, p): 0.0 for p in self.people})

    def record(self, key: tuple[str, str]) -> tuple[object, int] | None:
        case, var = key
        if var != "staff" or case not in self.items:
            return super().record(key)
        held = {p: self._rec[(ROSTER, p)] for p in self.people}
        token = sum(t for _, t in held.values())
        if not all(_hours(h) for h, _ in held.values()):
            return (
                None,
                token,
            )  # committed hours that are not a number: no staff, so no guard can tell
        cap = self.people.items()
        return {p: {"quals": q, "capacity": c, "free": c - held[p][0]} for p, (q, c) in cap}, token

    def put(self, key: tuple[str, str], value: object) -> None:
        case, var = key
        if var == "staff":
            raise ValueError("staff is derived by the practice records and never written")
        super().put(key, value)
        hours = (super().record((case, "hours")) or (None, 0))[0]
        who = (super().record((case, "assignee")) or (None, 0))[0]
        if who in tuple(self.people) and var in ("assignee", "done") and _hours(hours):
            sign = 1.0 if var == "assignee" else -1.0 if value is True else 0.0
            if _hours(held := self._rec[(ROSTER, who)][0]):
                super().put((ROSTER, who), held + sign * hours)

    def held(self) -> tuple[tuple[str, str], ...]:
        return (*super().held(), *((c, "staff") for c in self.items))


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """The item's lifecycle: open, assigned, delivered, then accepted (closed) or returned to assigned."""
    to = {"open_item": "open", "assign": "assigned", "deliver": "delivered", "return": "assigned"}
    return Pos(to[action]) if action in to else Pos("accepted", status="closed")


def _fits(x: ex.Belief, fact: str, test) -> bool | dl.Undetermined:
    """Whether the item's ``fact`` fits the assignee's row of the records' staff, or why it cannot be told."""
    staff, r = x.observation.get((x.case, "staff")), x.observation.get((x.case, fact))
    who = x.param("assignee")
    if staff is None or not isinstance(staff.value, Mapping) or r is None:
        return dl.Undetermined(f"the practice records gave no staff or no {fact}")
    if who not in staff.value:
        return dl.Undetermined(f"{who!r} is not on the practice records' staff")
    return bool(test(r.value, staff.value[who]))


def qualified(x: ex.Belief) -> bool | dl.Undetermined:
    """The assignee holds every qualification the item needs."""
    return _fits(x, "needs", lambda needs, row: needs <= row["quals"])


def has_capacity(x: ex.Belief) -> bool | dl.Undetermined:
    """The item's hours fit the assignee's free hours in the records."""
    return _fits(x, "hours", lambda hours, row: hours <= row["free"])


def self_review(x: ex.Belief) -> bool | dl.Undetermined:
    """The named reviewer is the assignee *(said so: the caller's word, not the verified actor; base defect 18)*."""
    r = x.observation.get((x.case, "assignee"))
    return (
        dl.Undetermined("the assignee is unread") if r is None else x.param("reviewer") == r.value
    )


def utilisation(cases: Mapping[str, Mapping[str, object]]) -> float | None:
    """Committed hours over capacity, the whole firm for the period (the designer's one definition, spike S4).

    It stands for capacity well used, not hours as such (the 16:50 row's first concept); recalibrating a target on
    it is the partners' slow loop, a revision outside play.
    """
    staff = next((c["staff"] for c in cases.values() if isinstance(c.get("staff"), Mapping)), None)
    if staff is None:
        return None
    return 1.0 - sum(p["free"] for p in staff.values()) / sum(p["capacity"] for p in staff.values())


def _opened(p: Mapping[str, object]) -> bool:
    needs, hours = p.get("needs"), p.get("hours")
    try:
        date.fromisoformat(p.get("due"))  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return False
    named = isinstance(needs, frozenset) and bool(needs) and all(isinstance(q, str) for q in needs)
    return named and _hours(hours) and hours > 0


def _named(*names: str):
    return lambda p: all(isinstance(p.get(n), str) and p.get(n) for n in names)


def game() -> dl.GameDeclaration:
    """The firm's declaration at level 2."""
    opened = frozenset({"needs", "hours", "due"})
    return dl.GameDeclaration(
        "firm",
        (
            dl.Action("open_item", opened, (None,), dl.declares(*opened), valid=_opened),
            dl.Action(
                "assign",
                frozenset({"assignee"}),
                ("open",),
                dl.declares("assignee"),
                valid=_named("assignee"),
                guards=(("MUST", "qualified"), ("MUST", "has_capacity")),
            ),
            dl.Action("deliver", at=("assigned",)),
            dl.Action(
                "accept",
                frozenset({"reviewer", "note"}),
                ("delivered",),
                lambda p: {"done": True},
                valid=_named("reviewer", "note"),
                guards=(("MUST NOT", "self_review"),),
            ),
            dl.Action("return", frozenset({"note"}), ("delivered",), valid=_named("note")),
        ),
        tau,
        {"open": {"needs", "hours", "due", "assignee"}, "delivered": {"done"}},
        (
            dl.Condition("qualified", qualified, frozenset({"needs", "staff"})),
            dl.Condition("has_capacity", has_capacity, frozenset({"hours", "staff"})),
            dl.Condition("self_review", self_review, frozenset({"assignee"})),
        ),
        roles=dl.Roles(MU, GRANTS),
        metric=dl.Metrics((dl.Metric("utilisation", ("staff",), dl.as_real, eps=0.0),)),
        ledger=(dl.LogRule("decision", "firm record", fields=("move",)),),
        sigma_reads="case",
    )


def identify(i: dict) -> dict:
    """The stand-in authority (C-B4): a credential in ``TOKENS`` is verified."""
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = TOKENS.get(i["credential"])
    refused = ex.refused([("credential not verified", "credential")])
    return {"actor": who, "verdict": ex.ALLOWED if who else refused}


class Log:
    """The one record (the 16:50 row's fourth concept), in memory: entries by store, each case's chained."""

    def __init__(self) -> None:
        self.stores: dict[str, list[ex.Entry]] = {}
        self.heads: dict[str | None, str] = {}

    def pipeline(self, i: dict) -> dict:
        out = []
        for e, payload, stores in i["payloads"]:
            out.append(z := ex.entry(e, payload, predecessor=self.heads.get(e.case)))
            self.heads[e.case] = z.env.hash
            for name in stores:
                self.stores.setdefault(name, []).append(z)
        return {"entries": tuple(out)}


def said(r: ex.Reply) -> str:
    """The reply in level 1's words: the decision, its first reason (a kind and what it names), how the move ended."""
    d, out = r.decision, r.decision_state
    if out == "refused":  # the reasons, each a kind and what it names
        found = [(k[0], ", ".join(n)) for _, k, n in d.refusals if k]
    else:  # or a warning's kind and its guard
        found = list(d.warnings)
    if found:
        out += f" ({found[0][0]}: {found[0][1]})" if found[0][1] else f" ({found[0][0]})"
    return out + (f" and {r.move_state}" if r.move_state else "")


class Firm:
    """The firm bound to its practice records, with a sensor, the metric's oracle and the one record."""

    def __init__(self) -> None:
        self.decl, self.records, self.log = game(), PracticeRecords(), Log()
        sensor = Sensor("practice records", self.records, procedure="practice records read")
        bound = emulated_bind(
            self.decl,
            [sensor],
            Actuator(self.decl, self.records),
            components.Custodian(identify, self.log.pipeline),
            oracle_calls=components.oracle_calls((utilisation,)),
        )
        self.ev, self.last = Evaluator(bound, **BASE), None
        self.x = {"world": self.records.snapshot(), "held": HeldState(dict.fromkeys(firm.ITEMS))}

    def play(self, who: str, action: str, case=None, outside=None, **params) -> str:
        """One request by ``who``; ``outside`` is a change the records take as the move is written."""
        given = {
            "request": {"credential": f"tok-{who}", "draft": Act(action, case, params)},
            "disturbance input": {"disturbance": Shock(outside or {})},
            "receipt input": {"receipts": ()},
        }
        self.x, seen = self.ev.resolve(self.x, given)
        self.last = seen["reply.result"]
        return said(self.last)

    def stage(self, case: str) -> str | None:
        at = self.x["held"].sigma[case]
        return at.stage if at else None

    def free(self, person: str) -> float:
        return self.records.record((self.records.items[0], "staff"))[0][person]["free"]


BOOKED = {(ROSTER, "ben"): 10.0}  # outside: ben books ten hours as the assignment is written
SCRIPT = (
    ("ann", "assign", "w1", None, {"assignee": "ben"}, "ann assigns w1 to ben"),
    ("ann", "assign", "w2", None, {"assignee": "ben"}, "ann assigns w2 to ben"),
    ("ann", "assign", "w3", None, {"assignee": "ben"}, "ann assigns w3 to ben"),
    ("ben", "assign", "w3", None, {"assignee": "ben"}, "ben assigns w3 to ben"),
    ("ann", "assign", "w2", None, {"assignee": "cal"}, "ann assigns w2 to cal"),
    ("ben", "deliver", "w1", None, {}, "ben delivers w1"),
    ("cal", "accept", "w1", None, {"reviewer": "ben", "note": "fine"}, "cal accepts w1 naming ben"),
    ("cal", "accept", "w1", None, {"reviewer": "cal", "note": "clear drawings"}, "cal accepts w1"),
    ("ann", "assign", "w3", BOOKED, {"assignee": "ben"}, "ann assigns w3 as ben books 10h"),
    ("ann", dl.A_Y, None, None, {}, "ann assesses"),
)
"""The moves after the work list is opened: who, action, case, an outside change, parameters, the line's label."""


def main() -> None:
    """Open the work list, play ``SCRIPT``, and print each move, the free hours and the one record's size."""
    f = Firm()
    for case, params in OPENINGS.items():
        print(f"ann opens {case}:", f.play("ann", "open_item", case, **params))
    for who, action, case, outside, params, label in SCRIPT:
        line = f.play(who, action, case, outside, **params)
        if action == dl.A_Y and f.last.move_state:
            line += f"; utilisation {f.last.decision.metrics.values[0]:.2f}"
        print(f"{label}:", line)
    print("free hours:", {p: f.free(p) for p in firm.PEOPLE})
    print("stages:", {c: f.stage(c) for c in firm.ITEMS})
    print("the firm record:", len(f.log.stores["firm record"]), "entries")


if __name__ == "__main__":
    main()
