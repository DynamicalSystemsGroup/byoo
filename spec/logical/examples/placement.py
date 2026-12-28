"""The placement guide's policies, each a class that fills only its named slots (WP14d-U16, D-11, R-18).

Each class function below declares one common policy and nothing else: actions with their affordances, grants and
guards, named conditions, metrics with their acceptable ranges, log rules and event kinds. No class wires a block or
defines a block body; the base components compute every block from the declarations. ``notes/mission-2/logical/
placement.md`` says where each policy goes and embeds this source; ``tests/logical/test_logical_placement.py``
runs each class on the board over an emulated world.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from functional import base as ex
from functional.base import Pos

from logical.declarations import (
    Action,
    Condition,
    EventKind,
    GameDeclaration,
    LogRule,
    Metric,
    Metrics,
    Roles,
    Rule,
    as_real,
    declares,
)


def consistent(x: ex.Belief) -> bool | None:
    """The machine's check: the case's body is held and not empty."""
    r = x.observation.get((x.case, "body"))
    return None if r is None else bool(r.value)


def verification(validator: str) -> GameDeclaration:
    """Machines verify with a guard; who validates is one grant, to the role ``validator``."""
    return GameDeclaration(
        "verification and validation",
        (
            Action("verify", at=("prepared",), wr=frozenset(), guards=(("MUST", "consistent"),)),
            Action("validate", at=("verified",), wr=frozenset()),
        ),
        lambda a, at, p: Pos({"verify": "verified", "validate": "validated"}[a]),
        conditions=(Condition("consistent", consistent, frozenset({"body"})),),
        roles=Roles(
            {"people": {"human"}, "bots": {"agent"}},
            frozenset({("agent", "verify", "*"), (validator, "validate", "*")}),
        ),
    )


def concerns() -> GameDeclaration:
    """Separation of concerns: each role holds the one action of its own stage."""
    return GameDeclaration(
        "separation of concerns",
        (
            Action("draft", at=("drafting",), wr=frozenset()),
            Action("review", at=("reviewing",), wr=frozenset()),
            Action("publish", at=("publishing",), wr=frozenset()),
        ),
        lambda a, at, p: Pos(
            {"draft": "reviewing", "review": "publishing", "publish": "published"}[a]
        ),
        roles=Roles(
            {"writers": {"writer"}, "editors": {"editor"}, "printers": {"printer"}},
            frozenset(
                {
                    ("writer", "draft", "drafting"),
                    ("editor", "review", "reviewing"),
                    ("printer", "publish", "publishing"),
                }
            ),
        ),
    )


def four_eyes() -> GameDeclaration:
    """Four eyes between roles: no role holds both prepare and approve."""
    return GameDeclaration(
        "four eyes",
        (
            Action("prepare", at=("new",), wr=frozenset()),
            Action("approve", at=("prepared",), wr=frozenset()),
        ),
        lambda a, at, p: Pos({"prepare": "prepared", "approve": "approved"}[a]),
        roles=Roles(
            {"preparers": {"preparer"}, "approvers": {"approver"}},
            frozenset({("preparer", "prepare", "*"), ("approver", "approve", "*")}),
        ),
    )


def overdue(x: ex.Belief) -> bool | None:
    """The clock reads later than the case's due instant."""
    c, d = (x.observation.get((x.case, k)) for k in ("clock", "due"))
    return (
        None
        if c is None or d is None
        else datetime.fromisoformat(c.value) > datetime.fromisoformat(d.value)
    )


def checkup_due(x: ex.Belief) -> bool | None:
    """A day or more has passed since the last check-up."""
    c, k = (x.observation.get((x.case, v)) for v in ("clock", "last_check"))
    gap = (
        None
        if c is None or k is None
        else datetime.fromisoformat(c.value) - datetime.fromisoformat(k.value)
    )
    return None if gap is None else gap >= timedelta(days=1)


def deadline() -> GameDeclaration:
    """A deadline and a check-up, each a guard over a clock read; the clock is a sensor, not a declaration."""
    return GameDeclaration(
        "deadline and check-ups",
        (
            Action("complete", at=("open",), wr=frozenset(), guards=(("MUST NOT", "overdue"),)),
            Action("escalate", at=("open",), wr=frozenset(), guards=(("MUST", "overdue"),)),
            Action(
                "check up",
                at=("open",),
                wr=frozenset({"last_check"}),
                guards=(("MUST", "checkup_due"),),
            ),
        ),
        lambda a, at, p: Pos({"complete": "done", "escalate": "escalated", "check up": "open"}[a]),
        {"open": {"last_check"}},
        (
            Condition("overdue", overdue, frozenset({"clock", "due"})),
            Condition("checkup_due", checkup_due, frozenset({"clock", "last_check"})),
        ),
    )


def surprising(x: ex.Belief) -> bool | None:
    """The reading differs from the accepted value by more than 5."""
    a, k = (x.observation.get((x.case, v)) for v in ("reading_a", "accepted"))
    return None if a is None or k is None else abs(a.value - k.value) > 5


def corroborated(x: ex.Belief) -> bool | None:
    """A second sensor's reading lies within 1 of the first's."""
    a, b = (x.observation.get((x.case, v)) for v in ("reading_a", "reading_b"))
    return None if a is None or b is None else abs(a.value - b.value) <= 1


def corroboration() -> GameDeclaration:
    """A surprise is flagged, and accepted only once a second sensor corroborates it."""
    return GameDeclaration(
        "corroborating a surprise",
        (
            Action(
                "accept",
                frozenset({"accepted"}),
                ("monitoring",),
                declares("accepted"),
                guards=(("MUST NOT", "surprising"),),
            ),
            Action("flag", at=("monitoring",), wr=frozenset(), guards=(("MUST", "surprising"),)),
            Action(
                "confirm",
                frozenset({"accepted"}),
                ("corroborating",),
                declares("accepted"),
                guards=(("MUST", "corroborated"),),
            ),
        ),
        lambda a, at, p: Pos(
            {"accept": "monitoring", "flag": "corroborating", "confirm": "monitoring"}[a]
        ),
        {"monitoring": {"accepted"}, "corroborating": {"accepted"}},
        (
            Condition("surprising", surprising, frozenset({"reading_a", "accepted"})),
            Condition("corroborated", corroborated, frozenset({"reading_a", "reading_b"})),
        ),
    )


CAP = 100.0
"""The budget: the acceptable range of the metric ``spent``."""


def within_budget(x: ex.Belief) -> bool | None:
    """The last measurement of ``spent`` lies within the cap; cannot be determined before one."""
    return None if x.measured is None else x.measured[0][0] <= CAP


def budget() -> GameDeclaration:
    """A budget is a metric on a consumed resource, its acceptable range the cap, and a guard that reads the measurement."""
    return GameDeclaration(
        "budget",
        (
            Action(
                "spend",
                frozenset({"spent"}),
                ("open",),
                declares("spent"),
                guards=(("MUST", "within_budget"),),
            ),
        ),
        lambda a, at, p: Pos("open"),
        {"open": {"spent"}},
        (Condition("within_budget", within_budget, y=True),),
        metric=Metrics((Metric("spent", ("spent",), as_real, eps=CAP),)),
    )


TARGET = 2.0
"""The quality target: the acceptable range of the metric ``defects``."""


def meets_target(x: ex.Belief) -> bool | None:
    """The last measurement of ``defects`` lies within the target; cannot be determined before one."""
    return None if x.measured is None else x.measured[0][0] <= TARGET


def quality() -> GameDeclaration:
    """A quality target is a metric with its acceptable range, a gate on it, and a rule that rework does not worsen it."""
    return GameDeclaration(
        "quality target",
        (
            Action(
                "rework",
                frozenset({"defects"}),
                ("open",),
                declares("defects"),
                rule=Rule("elementwise"),
            ),
            Action("ship", at=("open",), wr=frozenset(), guards=(("MUST", "meets_target"),)),
        ),
        lambda a, at, p: Pos({"rework": "open", "ship": "shipped"}[a]),
        {"open": {"defects"}},
        (Condition("meets_target", meets_target, y=True),),
        metric=Metrics((Metric("defects", ("defects",), as_real, eps=TARGET),)),
    )


def audit_trail() -> GameDeclaration:
    """An audit trail: log rules name the kinds that persist; 'actuation' and 'noted' are raised and not named."""
    return GameDeclaration(
        "audit trail",
        (
            Action("file", frozenset({"note"}), ("new",), declares("note")),
            Action("close", at=("filed",), wr=frozenset()),
        ),
        lambda a, at, p: Pos({"file": "filed", "close": "closed"}[a]),
        {"new": {"note"}},
        ledger=(
            LogRule("decision", "audit", ("proposal",)),
            LogRule("refusal", "audit", ("proposal",)),
            LogRule("stage entered", "audit", ("stage",), sigma=True),
        ),
        events=(
            EventKind("stage entered", stage=True, fields=("stage",)),
            EventKind("noted", variable="note", fields=("note",)),
        ),
    )


def cleared(x: ex.Belief) -> bool | None:
    """The case's recorded cause of quarantine is gone."""
    r = x.observation.get((x.case, "cause"))
    return None if r is None else not r.value


def quarantine() -> GameDeclaration:
    """Quarantine: from 'quarantined' only release leads back, a reviewer's, and only once the cause is cleared."""
    return GameDeclaration(
        "quarantine with re-entry",
        (
            Action("work", frozenset({"output"}), ("active",), declares("output")),
            Action("quarantine", frozenset({"cause"}), ("active",), declares("cause")),
            Action(
                "release",
                at=("quarantined",),
                wr=frozenset(),
                guards=(("MUST", "cleared"),),
            ),
        ),
        lambda a, at, p: Pos(
            {"work": "active", "quarantine": "quarantined", "release": "active"}[a]
        ),
        {"active": {"output", "cause"}, "quarantined": set()},
        (Condition("cleared", cleared, frozenset({"cause"})),),
        roles=Roles(
            {"workers": {"worker"}, "monitors": {"monitor"}, "reviewers": {"reviewer"}},
            frozenset(
                {
                    ("worker", "work", "*"),
                    ("monitor", "quarantine", "*"),
                    ("reviewer", "release", "*"),
                }
            ),
        ),
    )
