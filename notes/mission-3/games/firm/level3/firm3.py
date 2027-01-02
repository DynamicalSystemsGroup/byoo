"""The firm at level 3 (WP40-G4.3), exhaustive: the spike's situation in full, over level 2.

Phase 3 design test, not phase 5's examples (R-18). In ``spec/``'s forms, imported and not edited, against C-P1 0.8,
C-P2 0.11, C-P3 0.8, C-P4 0.11, C-P5 0.2, C-P6 0.1, C-K1 0.2, C-K2 0.7, C-K3 0.4, C-K5 0.3, C-K7 0.5, C-B1 0.8, C-B2 0.9
and C-B4 0.2 (`notes/mission-2/architecture/contracts/`). It imports level 2's declaration, records and guards, edits
neither lower level, and adds: each item's engagement (client, adverse parties, hourly rate: money and relationships);
the conflict check (H5) as a coupling; licences (H4) on a second system of record, the board; deadlines (H3) with a
cost of inaction; billing (H2) through the intake's receipt; the staffing and deadline plays (C-P6); the deadline
band and release, a response path; an override's reason on a SHOULD guard; committed hours derived on every read
(reconciliation). Moves are played on the base filling: two partners on the last free hours meet the records'
conditional write (C-B1.2), so no sequencing rule is declared. Names and numbers are the designer's (spike, section 5).
"""

from __future__ import annotations

import dataclasses
import math
import sys
from collections.abc import Mapping
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
for level in ("level2", "level1"):
    if str(HERE.parent / level) not in sys.path:
        sys.path.insert(0, str(HERE.parent / level))

import firm  # level 1: the roster and the work list
import firm2  # level 2: the declaration, the practice records and the guards
from firm2 import ROSTER, _hours
from functional import base as ex
from functional.base import HeldState, Pos, Who
from functional.evaluate import Evaluator
from logical import components
from logical import declarations as dl
from logical.components import BASE
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

ACME = {"client": "acme", "adverse": frozenset({"bolt"}), "rate": 150.0}
ENGAGED = {"w1": ACME, "w2": {"client": "civic", "adverse": frozenset(), "rate": 200.0}, "w3": ACME}
OPENINGS = {c: {**p, **ENGAGED[c]} for c, p in firm2.OPENINGS.items()}
"""Level 2's openings, each with its engagement: the client, the parties adverse to it and the rate (the fee basis)."""
CONFLICTED = {"needs": frozenset({"drafting"}), "hours": 6.0, "due": "2027-02-05", **ACME}
CONFLICTED |= {"client": "bolt", "adverse": frozenset({"acme"})}
"""A prospective client adverse to a client the firm acts for."""
MATTERS = {"acme": frozenset({"bolt"}), "civic": frozenset()}
"""The firm's client and matter records: each client and the parties adverse to it."""
CLASS = {"ann": "partner", "ben": "junior", "cal": "senior"}
"""Each person's classification in the records (S14's staff classification): a partner finds, a senior minds and a
junior grinds (S20)."""
ROUTINE = frozenset({"drafting"})
LICENCES = {("licence", "ann"): "active", ("licence", "cal"): "active"}
"""The board's record: ben holds no licence."""
TODAY, BAND, HORIZON = "2027-01-10", 3, 14
"""The calendar's date; the deadline band and the horizon over which the cost of inaction rises, in days."""
ITEMS = (*firm.ITEMS, "w4")
TOKENS = {**firm2.TOKENS, "tok-dan": Who("dan", ("partners",))}
"""Level 2's actors and a second partner, who assigns and does not produce."""
GRANTS = firm2.GRANTS | {("partner", "release", "assigned"), ("partner", "bill", "accepted")}
PLAYS = (
    ("Match the work's level to the person's; watch leverage drift on repeats.", "open"),
    ("Calendar the deadline when the item is opened; triage as it nears.", "open"),
    ("Inside the band, release the item and reassign it to free hours.", "assigned"),
)
PLAYBOOK = tuple(dl.Play(text, "partner", stage) for text, stage in PLAYS)
"""The staffing and deadline plays (restored from ``a7796a41f``) and the band's response: guidance, not rules (C-P6)."""
DERIVED = ("staff", "matters", "today", "licences")
READS = (*OPENINGS["w1"], "assignee", "done", "time", "invoice", *DERIVED[:3])


def _amount(v: object) -> bool:
    try:
        return _hours(v) and math.isfinite(v) and v >= 0  # type: ignore[arg-type,operator]
    except OverflowError:  # an int past float range: not an amount
        return False


def _names(v: object) -> bool:
    return isinstance(v, frozenset) and all(isinstance(q, str) for q in v)


class LicenceBoard(EmulatedWorld):
    """The licensing board's record (H4), a second system of record; ``licences`` is derived on every item."""

    def record(self, key: tuple[str, str]) -> tuple[object, int] | None:
        if key[1] != "licences" or key[0] not in ITEMS:
            return super().record(key)
        held = {p: r for (k, p), r in self._rec.items() if k == "licence"}
        return {p: v for p, (v, _) in held.items()}, sum(t for _, t in held.values())

    def held(self) -> tuple[tuple[str, str], ...]:
        return (*super().held(), *((c, "licences") for c in ITEMS))


class Records(firm2.PracticeRecords):
    """Level 2's practice records, with the calendar (H3), the firm's matters and the time recorded.

    Committed hours are derived from the items on every read, the roster keeping only hours booked outside play, so
    no running total can drift from the records (the spike's question 6). ``licences`` is answered with the board's
    record and token, since the kit's one actuator tests every token a check read against its one world.
    """

    def __init__(self, board: LicenceBoard) -> None:
        super().__init__()
        self.items, self.board = ITEMS, board
        EmulatedWorld.put(self, ("calendar", "today"), TODAY)
        EmulatedWorld.put(self, ("firm", "matters"), MATTERS)

    def record(self, key: tuple[str, str]) -> tuple[object, int] | None:
        case, var = key
        if case not in self.items or var not in DERIVED:
            return EmulatedWorld.record(self, key)
        if var in ("matters", "today"):
            return EmulatedWorld.record(self, ("firm" if var == "matters" else "calendar", var))
        if var == "licences":
            return self.board.record(key)
        keys = [(ROSTER, p) for p in self.people]
        keys += [(c, v) for c in self.items for v in ("assignee", "done", "hours")]
        got = {k: EmulatedWorld.record(self, k) or (None, 0) for k in keys}
        held = {p: got[ROSTER, p][0] for p in self.people}
        for c in self.items:
            who, hours = got[c, "assignee"][0], got[c, "hours"][0]
            if isinstance(who, str) and who in held and got[c, "done"][0] is not True:
                held[who] = hours + held[who] if _amount(hours) and _amount(held[who]) else None
        token = sum(t for _, t in got.values())
        if not all(_amount(h) for h in held.values()):
            return None, token  # hours that are not a finite amount: no staff, so no guard can tell
        row = lambda p, q, c: {"quals": q, "capacity": c, "free": c - held[p], "class": CLASS[p]}
        return {p: row(p, q, c) for p, (q, c) in self.people.items()}, token

    def put(self, key: tuple[str, str], value: object) -> None:
        if key[1] in DERIVED and key[0] in self.items:
            raise ValueError(f"{key[1]} is derived by the records and never written")
        EmulatedWorld.put(self, key, value)

    def held(self) -> tuple[tuple[str, str], ...]:
        return (*EmulatedWorld.held(self), *((c, v) for c in self.items for v in DERIVED))

    def apply(self, shock: ex.Shock) -> None:
        """An outside change, each record to its system of record: a licence to the board."""
        for key, value in shock.change.items():
            (self.board if key[0] == "licence" else self).put(key, value)


class Intake:
    """The client's e-billing intake (H2), emulated: it posts a line (S14's fields, by kind) and numbers it, or is down."""

    def __init__(self) -> None:
        self.lines: list[dict] = []
        self.down = False

    def post(self, line: dict) -> dict:
        if self.down:
            raise ConnectionError("the intake cannot be reached")
        self.lines.append(line)
        return {
            "status": "posted",
            "number": len(self.lines),
            "total": line["units"] * line["rate"],
        }


def _days(due: object, today: object) -> int | None:
    try:
        return (date.fromisoformat(due) - date.fromisoformat(today)).days  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def licensed(x: ex.Belief) -> bool | dl.Undetermined:
    """Sealed work goes only to a person the board lists as active (S11, 140.10, 150.10 item 10)."""
    needs, lic = (x.observation.get((x.case, k)) for k in ("needs", "licences"))
    if needs is None or lic is None or not isinstance(lic.value, Mapping):
        return dl.Undetermined("the item's needs or the board's licences are unread")
    status = lic.value.get(who := x.param("assignee"), "none")  # not on the board: no licence
    if "seal" in needs.value and not isinstance(status, str):
        return dl.Undetermined(f"the board's status for {who!r} is malformed")
    return "seal" not in needs.value or status == "active"


def suits_level(x: ex.Belief) -> bool | dl.Undetermined:
    """Routine work suits a junior and judgement work a senior (S20): a SHOULD, passed with a reason."""
    return firm2._fits(x, "needs", lambda q, row: (q <= ROUTINE) == (row["class"] == "junior"))


def near_deadline(x: ex.Belief) -> bool | dl.Undetermined:
    """The item is due inside the band (the deadline play's triage)."""
    due, today = (getattr(x.observation.get((x.case, k)), "value", None) for k in ("due", "today"))
    days = _days(due, today)
    return (
        dl.Undetermined("the due date or the calendar is unread") if days is None else days <= BAND
    )


def billable(x: ex.Belief) -> bool | dl.Undetermined:
    """Time is recorded on the item in the records, at a rate: the line bills it, not the estimate (F7)."""
    time, rate = (getattr(x.observation.get((x.case, k)), "value", None) for k in ("time", "rate"))
    ok = _amount(time) and _amount(rate)
    return time > 0 if ok else dl.Undetermined(f"no finite time and rate are recorded on {x.case}")


def conflict_check(facts: Mapping[str, object]) -> bool | dl.Undetermined:
    """What answers the coupling (H5): no conflict where the client is adverse to none of the firm's clients and no
    adverse party is one (S9, rule 1.7)."""
    client, adverse, matters = facts["client"], facts["adverse"], facts["matters"]
    ok = isinstance(matters, Mapping) and _names(adverse) and all(map(_names, matters.values()))
    if not ok:
        return dl.Undetermined("the firm's matters or the parties are unread")
    return not (any(client in a for a in matters.values()) or any(p in matters for p in adverse))


SCHEMAS = {k: lambda v, t=t: isinstance(v, t) for k, t in (("client", str), ("adverse", frozenset))}
SCHEMAS["matters"] = lambda v: isinstance(v, Mapping)
ANSWER = lambda v: isinstance(v, bool | dl.Undetermined)  # true, false or cannot be determined
COUPLING = dl.Coupling("conflict check", "conflict_free", SCHEMAS, ANSWER, conflict_check)


def inaction(cases: Mapping[str, Mapping[str, object]]) -> float | None:
    """The cost of inaction in hours: each open or assigned item's hours, weighted from 0 to 1 over the horizon as its
    deadline nears and doubled once it passes (the spike's law, the designer's weights); unknown where unread."""
    total = 0.0
    for row in cases.values():
        at = row.get("σ")
        if not isinstance(at, Pos) or at.stage not in ("open", "assigned"):
            continue
        days, hours = _days(row.get("due"), row.get("today")), row.get("hours")
        if days is None or not _amount(hours):
            return None
        total += hours * (2.0 if days < 0 else max(0.0, 1.0 - days / HORIZON))
    return total


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """Level 2's lifecycle, with acceptance left open for billing, billing closing the item, and release to open."""
    if action == "bill":
        return Pos("billed", status="closed")
    to = {"accept": "accepted", "release": "open"}
    return Pos(to[action]) if action in to else firm2.tau(action, at, p)


def _opened(p: Mapping[str, object]) -> bool:
    adverse, rate = p.get("adverse"), p.get("rate")
    parties = isinstance(adverse, frozenset) and all(isinstance(q, str) for q in adverse)
    return firm2._opened(p) and firm2._named("client")(p) and parties and _hours(rate) and rate > 0


def _assigned(p: Mapping[str, object]) -> bool:
    return firm2._named("assignee")(p) and ("reason" not in p or firm2._named("reason")(p))


def game() -> dl.GameDeclaration:
    """The firm's declaration at level 3: level 2's, two actions replaced, two added, its conditions kept."""
    two = firm2.game()
    a, new = {x.name: x for x in two.actions}, dataclasses.replace
    opened = frozenset({"needs", "hours", "due", *ACME})
    more = (("MUST", "licensed"), ("SHOULD", "suits_level"), ("SHOULD NOT", "near_deadline"))
    opens = new(a["open_item"], params=opened, values=dl.declares(*opened), valid=_opened)
    assigns = new(a["assign"], params=frozenset({"assignee", "reason"}), valid=_assigned)
    invoice = frozenset({"invoice"})
    actions = (
        new(opens, guards=(("MUST", "conflict_free"),)),
        new(assigns, guards=(*a["assign"].guards, *more)),
        *(a[n] for n in ("deliver", "accept", "return")),
        dl.Action("release", at=("assigned",), values=lambda p: {"assignee": None}),
        dl.Action("bill", at=("accepted",), wr=invoice, guards=(("MUST", "billable"),)),
    )
    unsaid = lambda x: dl.Undetermined("the coupling answers")
    conditions = (
        *two.conditions,
        dl.Condition("conflict_free", unsaid, frozenset(SCHEMAS), posterior=True),
        dl.Condition("licensed", licensed, frozenset({"needs", "licences"})),
        dl.Condition("suits_level", suits_level, frozenset({"needs", "staff"})),
        dl.Condition("near_deadline", near_deadline, frozenset({"due", "today"})),
        dl.Condition("billable", billable, frozenset({"time", "rate"})),
    )
    scope = {"open": opened | {"assignee"}, "assigned": {"assignee"}, "delivered": {"done"}}
    scope["accepted"] = invoice
    inaction_ = dl.Metric("inaction", ("due", "hours", "today", "σ"), dl.as_real, eps=0.0)
    parts = {"roles": dl.Roles(firm2.MU, GRANTS), "playbook": PLAYBOOK, "couplings": (COUPLING,)}
    parts |= {"metric": dl.Metrics((*two.metric.metrics, inaction_)), "tau": tau}
    return new(two, actions=actions, scope=scope, conditions=conditions, **parts)


def identify(i: dict) -> dict:
    """Level 2's stand-in authority (C-B4), with the second partner's credential."""
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = TOKENS.get(i["credential"])
    refused = ex.refused([("credential not verified", "credential")])
    return {"actor": who, "verdict": ex.ALLOWED if who else refused}


class Firm3(firm2.Firm):
    """The firm bound to the practice records, the board and the intake, with two metrics' oracles and the one record."""

    def __init__(self) -> None:
        self.decl, self.intake, self.log = game(), Intake(), firm2.Log()
        self.board = LicenceBoard(LICENCES)
        self.records, mirror = Records(self.board), dict(zip(READS, READS, strict=True))
        sensors = [  # the practice records (H1, H3) and the board (H4), each read apart
            Sensor("practice records", self.records, mirror, procedure="records read"),
            Sensor("licensing board", self.board, {"licences": "licences"}, procedure="board read"),
        ]
        bound = emulated_bind(
            self.decl,
            sensors,
            Actuator(self.decl, self.records, supply=self.supply),
            components.Custodian(identify, self.log.pipeline),
            oracle_calls=components.oracle_calls((firm2.utilisation, inaction)),
        )
        self.ev, self.last = Evaluator(bound, **BASE), None
        self.x = {"world": self.records.snapshot(), "held": HeldState(dict.fromkeys(ITEMS))}

    def supply(self, world: EmulatedWorld, case: str, action: str, params: Mapping) -> dict:
        """The invoice the intake's receipt gives; none while it is down, so the move stays queued (C-B1.14)."""
        v = {k: (world.record((case, k)) or (None, 0))[0] for k in ("assignee", "time", "rate")}
        line = {"matter": case, "timekeeper": v["assignee"], "units": v["time"], "rate": v["rate"]}
        return {"invoice": self.intake.post(line)}


TIME = {("w1", "time"): 14.0}  # outside: an entry the records take, as staff record time there
LATE = {("calendar", "today"): "2027-01-27"}
SCRIPT = (
    ("ann", "open_item", "w4", None, CONFLICTED, "ann opens w4 for bolt"),
    ("ann", "assign", "w1", None, {"assignee": "ben"}, "ann assigns w1 to ben"),
    ("ann", "assign", "w2", None, {"assignee": "ben"}, "ann assigns w2 to ben"),
    ("ann", "assign", "w3", None, {"assignee": "ben"}, "ann assigns w3 to ben"),
    ("ben", "assign", "w3", None, {"assignee": "ben"}, "ben assigns w3 to ben"),
    ("dan", "assign", "w2", None, {"assignee": "cal"}, "dan assigns w2 to cal"),
    ("ben", "deliver", "w1", None, {}, "ben delivers w1"),
    (
        "cal",
        "accept",
        "w1",
        TIME,
        {"reviewer": "cal", "note": "ok"},
        "cal accepts w1, 14h recorded",
    ),
    ("ann", "bill", "w1", LATE, {}, "ann bills w1; the calendar moves to 27 Jan"),
    ("ann", "assign", "w3", None, {"assignee": "ben"}, "ann assigns w3 to ben, due in 2 days"),
    ("ann", "release", "w3", None, {}, "ann releases w3"),
    ("ann", dl.A_Y, None, None, {}, "ann assesses"),
)
"""The moves after the work list is opened: who, action, case, an outside change, parameters, the line's label."""


def main() -> None:
    """Open the work list, play ``SCRIPT``, and print each move, the free hours, the invoice and the record's size."""
    f = Firm3()
    for case, params in OPENINGS.items():
        print(f"ann opens {case}:", f.play("ann", "open_item", case, **params))
    for who, action, case, outside, params, label in SCRIPT:
        line = f.play(who, action, case, outside, **params)
        if action == dl.A_Y and f.last.move_state:
            u, c = f.last.decision.metrics.values
            line += f"; utilisation {u:.2f}, cost of inaction {c:.2f} hours"
        print(f"{label}:", line)
    print("free hours:", {p: f.free(p) for p in firm.PEOPLE})
    print("stages:", {c: f.stage(c) for c in ITEMS})
    print("invoice w1:", f.records.values()[("w1", "invoice")])
    print("the firm record:", len(f.log.stores["firm record"]), "entries")


if __name__ == "__main__":
    main()
