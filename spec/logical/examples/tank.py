"""The tank game, in which time is salient (R-17): declarations and slot content only.

A tank fills and drains in the emulated world: it fills at ``inflow``, and the valve keeper's ``open_valve`` writes the
``outflow`` (a declared write, the parameter of that name), so the metric responds to the actuation. Given no
outflow the action writes nothing. The game declares time and the rates as domain variables and
holds no clock of its own: byoo bakes in no temporal concept, and the ontologies declare what they need.

========== ============================================ =====================================================
Variable   Is                                           Comes from
========== ============================================ =====================================================
``now``    the clock, an ISO 8601 instant with offset   a bound clock sensor, read through observation
``entered_at`` the instant the stage was entered       the entering action's declared write (``start``)
``deadline`` the instant after which the valve must not be opened  written at entry, so a run varies it
``interval`` seconds after entry at which a check-up is due        written at entry, so a run varies it
``level``, ``inflow``, ``outflow`` the physics          the world (moves ``level``); ``outflow`` also the ``open_valve`` write
========== ============================================ =====================================================

Elapsed time is not a variable: it is derived, by a named condition, from two instants (``now - entered_at``).
The process side's clock rule is ``check_up_due`` (the guard that affords ``check_up`` only an interval after
entry); the deadline guard is ``past_deadline`` (``open_valve`` MUST NOT be taken after it). The metric ``time
short`` is on the time to overflow: ``max(0, T_required - time_to_overflow)`` of the level and the two rates, a
pure function over the readings, bound as the rig's measure. Its acceptable range is ``TOLERATED_MARGIN``, the margin
the process tolerates. The metric has no rule: the assessment reports it.

The rig's slots (authority, stores, the gauge and clock sensors, the world) are bound slots, assembled by
:func:`logical.binding.bind`. The clock's source and the world's own dynamics belong to what the game is bound
to, not to the game.

The emulated world does not clamp the level at capacity: past it the level keeps rising, and the metric stays at
``T_required`` (time to overflow is zero). The game declares no such limit; the world would.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta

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
    declares,
)

CAPACITY = 100.0
"""The level at which the tank overflows (the threshold)."""
T_REQUIRED = 300.0
"""The seconds of margin the process requires before the threshold would be reached."""
TOLERATED_MARGIN = T_REQUIRED / 10
"""The margin the process tolerates on ``time short``: the metric's acceptable range. An estimate (from the gauge's
level reading and two rates), so its range is this example's choice, a tenth of the required margin, not derived."""
WORLD_VARIABLES = ("level", "inflow", "outflow", "entered_at", "deadline", "interval")
"""The variables the gauge gives; ``now`` is the clock sensor's."""
SCOPE = {
    "filling": {"entered_at", "deadline", "interval", "outflow"},
    "inspected": {"outflow"},
    "draining": set(),
}
"""The write scope of each stage (the stage the write is taken at; ``start`` is taken at none and enters ``filling``):
the stage entry writes its time, its deadline and its interval, and the valve, opened at ``filling`` or ``inspected``,
writes the outflow."""
MOVES = {"start": "filling", "check_up": "inspected", "open_valve": "draining"}
AT = {"start": (None,), "check_up": ("filling",), "open_valve": ("filling", "inspected")}
"""Aff_P: the stage each action is afforded at, and tau's target in :data:`MOVES`."""
K_PHI = {"check_up_due": frozenset({"now", "entered_at", "interval"})}
K_PHI["past_deadline"] = frozenset({"now", "deadline"})
"""The variables each condition reads (C-K2); both read the clock variable."""
MU = {"valve_keepers": {"valve_keeper"}}
GRANTS = frozenset(("valve_keeper", a, "*") for a in (*MOVES, A_Y))
"""mu and Gamma (C-K1): the valve keeper is granted every action and the assessment at every stage."""


def _valid(p: Mapping[str, object]) -> bool:
    """The outflow, where given, is a real, non-negative number (a negative one would be an inflow)."""
    o = p.get("outflow", 0.0)
    return (
        isinstance(o, int | float) and not isinstance(o, bool) and o >= 0
    )  # nan is no number here


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: each action leads to one stage."""
    return Pos(MOVES[action])


def check_up_due(x: ex.Belief) -> bool | None:
    """At least ``interval`` seconds have passed from ``entered_at`` to ``now``; unknown if either is unobserved."""
    r = [x.observation.get((x.case, k)) for k in ("now", "entered_at", "interval")]
    if any(v is None or v.value is None for v in r):
        return None
    gone = datetime.fromisoformat(r[0].value) - datetime.fromisoformat(r[1].value)
    return gone >= timedelta(seconds=r[2].value)


def past_deadline(x: ex.Belief) -> bool | None:
    """``now`` is after ``deadline``; unknown if either is unobserved."""
    r = [x.observation.get((x.case, k)) for k in ("now", "deadline")]
    if any(v is None or v.value is None for v in r):
        return None
    return datetime.fromisoformat(r[0].value) > datetime.fromisoformat(r[1].value)


def time_short(cases: Mapping[str, Mapping[str, object]]) -> float | None:
    """The measure: ``max(0, T_required - time_to_overflow)``, the worst over the cases; none if a value is unobserved.

    Time to overflow is ``(capacity - level) / (inflow - outflow)`` while the net rate is positive; a tank that
    is not filling never overflows and has no shortfall.
    """
    worst = 0.0
    for c in cases.values():
        v = [c.get(k) for k in ("level", "inflow", "outflow")]
        if any(x is None for x in v):
            return None
        rate = v[1] - v[2]
        to_overflow = max(0.0, (CAPACITY - v[0]) / rate) if rate > 0 else None
        worst = max(worst, 0.0 if to_overflow is None else max(0.0, T_REQUIRED - to_overflow))
    return worst


MEASURES = (time_short,)
"""The rig's measure, one per metric."""


def tank() -> GameDeclaration:
    """The game's declarations: the process, the role, the metric on the time to overflow and the ledger slot."""
    actions = (
        Action(
            "start",
            frozenset({"deadline", "interval"}),
            AT["start"],
            declares("deadline", "interval"),
            wr=frozenset({"entered_at", "deadline", "interval"}),
        ),
        Action("check_up", at=AT["check_up"], guards=(("MUST", "check_up_due"),)),
        Action(
            "open_valve",
            frozenset({"outflow"}),
            AT["open_valve"],
            declares("outflow"),
            valid=_valid,
            guards=(("MUST NOT", "past_deadline"),),
        ),
    )
    return GameDeclaration(
        "tank",
        actions,
        tau,
        SCOPE,
        (
            Condition("check_up_due", check_up_due, K_PHI["check_up_due"]),
            Condition("past_deadline", past_deadline, K_PHI["past_deadline"]),
        ),
        roles=Roles(MU, GRANTS),
        # an estimate: the range is this example's choice (a tenth of the required margin), not derived
        metric=Metrics(
            (Metric("time short", ("level", "inflow", "outflow"), as_real, TOLERATED_MARGIN),)
        ),
        ledger=(
            LogRule("decision", "tank log", fields=("move",)),
            LogRule("stage entered", "tank log", fields=("stage",), sigma=True),
        ),
        events=(
            EventKind("stage entered", stage=True, fields=("stage",)),
            EventKind("entry stamped", variable="entered_at", fields=("decision",)),
        ),
        sigma_reads="case",
        role_reads=False,
    )
