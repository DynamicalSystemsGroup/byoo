"""The firm's declaration (WP40-G4; D-2): a small professional services firm, at heart a project-management case.

Phase 3 design test, not phase 5's examples (R-18). Written in ``spec/``'s forms, imported and not edited, against
the contracts at these Versions (`notes/mission-2/architecture/contracts/`): C-P1 0.7, C-P2 0.8, C-P3 0.7,
C-P4 0.10, C-P5 0.2, C-P6 0.1; C-K1 0.2, C-K2 0.6, C-K3 0.4, C-K5 0.3; C-B1 0.8, C-B4 0.2.

A work item is a case. A partner opens it in the practice records, naming the qualifications it needs, its hours
and its deadline, and assigns it from above (16:51, 16:52); the assignee delivers; a reviewer accepts it, with a
note on its quality carried beside the numbers (the 16:50 row's third concept), or returns it. The core: an
assignment is refused past the assignee's qualifications (``qualified``) or free capacity (``has_capacity``),
both MUST guards over what the practice records say (``hookups.py``). Every name, parameter and stage here is the
designer's, from the spike's sketch (`spike.md`, section 5).

What the contracts cannot say is said as closely as they allow and marked *(said so)*:

- the reviewer's separation from the assignee reads a ``reviewer`` the caller names, not the verified actor: a
  guard has no input about the actor (C-P2.6);
- the roster is read on every item's case, a derived kind of the records, since a condition observes only its
  move's case (C-K2.3; ``hookups.py``).
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date

from functional import base as ex
from functional.base import Pos, Who
from logical.declarations import (
    A_Y,
    Action,
    Condition,
    GameDeclaration,
    LogRule,
    Metric,
    Metrics,
    Play,
    Roles,
    Undetermined,
    as_real,
    declares,
)

SCOPE = {"open": {"needs", "hours", "due", "assignee"}, "delivered": {"done"}}
"""What each stage lets be written: the item's facts and its assignee while open, its acceptance once delivered."""
MU = {
    "partners": {"partner", "reviewer"},
    "associates": {"staff"},
    "seniors": {"staff", "reviewer"},
}
"""The authority's claims to roles (C-P5): a partner reviews, and so does a senior associate."""
GRANTS = frozenset(
    {
        ("partner", "open_item", None),
        ("partner", "assign", "open"),
        ("staff", "deliver", "assigned"),
        ("partner", "deliver", "assigned"),
        ("reviewer", "accept", "delivered"),
        ("reviewer", "return", "delivered"),
        ("partner", A_Y, None),
    }
)
"""C-K1's grants: only a partner opens and assigns, the assignment from above (16:52)."""
TOKENS = {
    "tok-ann": Who("ann", ("partners",)),
    "tok-ben": Who("ben", ("associates",)),
    "tok-cal": Who("cal", ("seniors",)),
}
"""The stand-in authority's verified actors and their claims (C-B4): the roles slot keeps none of them (C-P5.2)."""
PLAYBOOK = (
    Play(
        "Match the item's level of work to the person: seniors on judgement, juniors on routine.",
        "partner",
        "open",
    ),
    Play(
        "Calendar the deadline when the item is opened, and triage as it nears.", "partner", "open"
    ),
)
"""The staffing and the deadline plays of the spike's sketch: guidance, nothing enforced (C-P6)."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """The item's lifecycle: open, assigned, delivered, then accepted (closed) or returned to assigned."""
    to = {"open_item": "open", "assign": "assigned", "deliver": "delivered", "return": "assigned"}
    return Pos(to[action]) if action in to else Pos("accepted", status="closed")


def _person(x: ex.Belief) -> tuple[dict | None, Undetermined | None]:
    """The assignee's row of the roster, or why it cannot be read."""
    r = x.observation.get((x.case, "staff"))
    if r is None or not isinstance(r.value, Mapping):
        return None, Undetermined("the practice records gave no staff")
    who = x.param("assignee")
    if who not in r.value:
        return None, Undetermined(f"{who!r} is not on the practice records' staff")
    return r.value[who], None


def _fits(x: ex.Belief, fact: str, test) -> bool | Undetermined:
    """Whether the item's ``fact`` fits the assignee's row, or why it cannot be determined."""
    row, why = _person(x)
    if why is not None:
        return why
    r = x.observation.get((x.case, fact))
    return Undetermined(f"the item's {fact} is unread") if r is None else bool(test(r.value, row))


def qualified(x: ex.Belief) -> bool | Undetermined:
    """The assignee holds every qualification the item needs."""
    return _fits(x, "needs", lambda needs, row: needs <= row["quals"])


def has_capacity(x: ex.Belief) -> bool | Undetermined:
    """The item's hours fit the assignee's free hours in the period."""
    return _fits(x, "hours", lambda hours, row: hours <= row["free"])


def self_review(x: ex.Belief) -> bool | Undetermined:
    """The named reviewer is the item's assignee *(said so: the caller's word, not the verified actor, C-P2.6)*."""
    r = x.observation.get((x.case, "assignee"))
    return Undetermined("the assignee is unread") if r is None else x.param("reviewer") == r.value


def utilisation(cases: Mapping[str, Mapping[str, object]]) -> float | None:
    """The measure: committed hours over capacity, the firm's whole period (the designer's one definition, S4).

    It stands for capacity well used, not hours as such (the 16:50 row's first concept): a target on it that
    steers play towards busy work is recalibrated by the partners, the slow loop, not in play.
    """
    staff = next((c["staff"] for c in cases.values() if isinstance(c.get("staff"), Mapping)), None)
    if staff is None:
        return None
    return 1.0 - sum(p["free"] for p in staff.values()) / sum(p["capacity"] for p in staff.values())


def _opened(p: Mapping[str, object]) -> bool:
    needs, hours, due = p.get("needs"), p.get("hours"), p.get("due")
    try:
        date.fromisoformat(due)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return False
    ok_needs = (
        isinstance(needs, frozenset) and bool(needs) and all(isinstance(q, str) for q in needs)
    )
    return ok_needs and isinstance(hours, int | float) and not isinstance(hours, bool) and hours > 0


def _named(*names: str):
    return lambda p: all(isinstance(p.get(n), str) and p.get(n) for n in names)


def firm() -> GameDeclaration:
    """The firm's declaration."""
    return GameDeclaration(
        "firm",
        (
            Action(
                "open_item",
                frozenset({"needs", "hours", "due"}),
                (None,),
                declares("needs", "hours", "due"),
                valid=_opened,
            ),
            Action(
                "assign",
                frozenset({"assignee"}),
                ("open",),
                declares("assignee"),
                valid=_named("assignee"),
                guards=(("MUST", "qualified"), ("MUST", "has_capacity")),
            ),
            Action("deliver", at=("assigned",)),
            Action(
                "accept",
                frozenset({"reviewer", "note"}),
                ("delivered",),
                lambda p: {"done": True},
                valid=_named("reviewer", "note"),
                guards=(("MUST NOT", "self_review"),),
            ),
            Action("return", frozenset({"note"}), ("delivered",), valid=_named("note")),
        ),
        tau,
        SCOPE,
        (
            Condition("qualified", qualified, frozenset({"needs", "staff"})),
            Condition("has_capacity", has_capacity, frozenset({"hours", "staff"})),
            Condition("self_review", self_review, frozenset({"assignee"})),
        ),
        roles=Roles(MU, GRANTS),
        metric=Metrics((Metric("utilisation", ("staff",), as_real, eps=0.0),)),
        ledger=(LogRule("decision", "firm record", fields=("move",)),),
        sigma_reads="case",
        playbook=PLAYBOOK,
    )
