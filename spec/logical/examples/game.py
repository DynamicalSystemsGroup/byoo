"""WP14c's work-queue game, reduced to declarations and slot content (WP14d-U7c).

The functional example (:mod:`functional.examples.game`) hand-writes a body for each concrete block of the game.
Here the game declares the same domain and process and nothing else: the four actions with their parameters,
where they are afforded and what ``fix`` writes; the stage write scope; the position map tau; the condition
``no_defects`` with the guards of ``submit`` and ``approve``; the two roles with mu and the grants; the three
metrics with their acceptable ranges; the directional rule of every action with the weights nu. The base components
compute every block from them, and :func:`board` assembles the binding. The rig's slots (authority,
adapters, systems of record, store) are the functional example's :class:`~functional.examples.game.Floor`, which are bound
slots; the measures are the same counts on the base's measure-input form, a mapping of each metric's inputs by case.
"""

from __future__ import annotations

from collections.abc import Mapping

from functional import base as ex
from functional.base import Pos
from functional.examples.game import Floor

from logical import components
from logical.declarations import (
    A_Y,
    Action,
    Condition,
    GameDeclaration,
    Metric,
    Metrics,
    Roles,
    Rule,
    declares,
)

TAU = {"take": ("queued", "doing"), "fix": ("doing", "doing"), "submit": ("doing", "review")}
TAU["approve"] = ("review", "done")
"""Each action's stage of departure, which affords it, and of arrival, tau_a."""
SCOPE = {"doing": {"defects"}}
"""The write scope of each stage."""
GRANTS = {("worker", a, s) for a, (s, _) in TAU.items() if a != "approve"}
GRANTS |= {("reviewer", "approve", "review"), ("worker", A_Y, "*"), ("reviewer", A_Y, "*")}
"""Gamma: grants that name a stage, None for no case, or ``"*"`` for every stage."""
MU = {"worker": frozenset({"worker"}), "reviewer": frozenset({"reviewer"})}
"""mu: claims to roles."""
LAMBDA = (2, 1, 2)
"""The weights lambda of the analysis: each move that advances the work lowers J = lambda^T L."""
RANK = {"queued": 3, "doing": 2, "review": 1, "done": 0}
"""The stages each stage still has to pass, for ell_remaining."""
GUARDED = ("submit", "approve")
"""The actions guarded by ``MUST no_defects``."""
NU = dict.fromkeys(TAU, LAMBDA)
"""The directional rule's weights nu by action: nu = lambda."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: each action leads to one stage, wherever it starts; the last closes the case."""
    stage = TAU[action][1]
    return Pos(stage, status="closed" if stage == "done" else "open")


defects_value = declares("defects")
"""fix declares the case's defects it is given."""


def no_defects(x: ex.Belief) -> bool | None:
    """The case's defects, as read, are zero; cannot be determined if they were not read."""
    r = x.observation.get((x.case, "defects"))
    return None if r is None else r.value == 0


def count(raw: object) -> object:
    """cond_i: the identity on the measures' counts."""
    return raw


def stages_to_go(cases: Mapping[str, Mapping[str, object]]) -> int:
    """ell_remaining: the stages each case has still to pass, from its position."""
    return sum(RANK[v["σ"].stage] for v in cases.values())


def at_review(cases: Mapping[str, Mapping[str, object]]) -> int:
    """ell_waiting: the cases at review, from their positions."""
    return sum(v["σ"].stage == "review" for v in cases.values())


def open_defects(cases: Mapping[str, Mapping[str, object]]) -> int:
    """ell_defects: the open defects, from the readings."""
    return sum(v["defects"] or 0 for v in cases.values())


MEASURES = (stages_to_go, at_review, open_defects)
"""The rig's measures on each metric's inputs by case."""


def work_queue(
    nu: Mapping[str, tuple[float, ...]] = NU, grants: frozenset = frozenset(GRANTS)
) -> GameDeclaration:
    """The game's declarations; its grants and weights (by action; absent: no rule) may be varied."""
    rules = {a: Rule("directional", w) for a, w in nu.items()}
    actions = tuple(
        Action(
            a,
            frozenset({"defects"} if a == "fix" else ()),
            (frm,),
            defects_value if a == "fix" else None,
            guards=(("MUST", "no_defects"),) if a in GUARDED else (),
            rule=rules.get(a),
        )
        for a, (frm, _) in TAU.items()
    )
    return GameDeclaration(
        "work queue",
        actions,
        tau,
        SCOPE,
        (Condition("no_defects", no_defects, frozenset({"defects"})),),
        roles=Roles(MU, grants),
        metric=Metrics(
            (
                # exact: computed from the state itself, so the range is zero
                Metric("remaining", ("σ",), count, eps=0.0),
                Metric("waiting", ("σ",), count, eps=0.0),
                Metric("defects", ("defects",), count, eps=0.0),
            )
        ),
        off=("C-K4:condition",),
        token_reads="game",
        not_evaluated="the first stage refused the action",
        assessment_case="case not held",
        role_reads=False,
        rule_reads=False,
    )


def board(floor: Floor, decl: GameDeclaration) -> components.LoopBinding:
    """The floor's slots on the board of the declarations ``decl``."""
    return components.board(
        decl,
        sensors=floor.observation,
        actuators=floor.actuate,
        oracle_calls=components.oracle_calls(MEASURES),
        custodian=components.Custodian(floor.identify, floor.persist),
    )
