"""WP14c's work-queue game, reduced to declarations and slot content (WP14d-U7c).

The functional example (:mod:`functional.examples.game`) hand-writes a body for each concrete block of the class.
Here the class declares the same domain and process and nothing else: the four actions with their parameters,
where they are afforded and what ``fix`` writes; the stage write scope; the position map tau; the condition
``no_defects`` with the guards of ``submit`` and ``approve``; the two roles with mu and the grants; the three
losses with their tolerances; the directional rule of every action with the weights nu. The base components
compute every block from them, and :func:`board` assembles the binding. The instance's slots (authority,
adapters, systems, store) are the functional example's :class:`~functional.examples.game.Floor`, which are bound
slots; the oracles are the same counts on the base's loss-input form, a mapping of each loss's inputs by case.
"""

from __future__ import annotations

from collections.abc import Mapping

from functional import base as ex
from functional.base import Pos
from functional.examples.game import GRANTS, LAMBDA, MU, RANK, SCOPE, TAU, Floor

from logical import components
from logical.declarations import (
    Action,
    ClassDecl,
    Condition,
    Loss,
    Metric,
    Roles,
    Rule,
)

GUARDED = ("submit", "approve")
"""The actions guarded by ``MUST no_defects``."""
NU = dict.fromkeys(TAU, LAMBDA)
"""The directional rule's weights nu by action: nu = lambda."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: each action leads to one stage, wherever it starts; the last closes the case."""
    stage = TAU[action][1]
    return Pos(stage, status="closed" if stage == "done" else "open")


def defects_value(p: Mapping[str, object]) -> dict[str, object]:
    """fix declares the case's defects it is given."""
    return {"defects": p["defects"]} if "defects" in p else {}


def no_defects(x: ex.Belief) -> bool | None:
    """The case's observed defects are zero; cannot be determined if they were not observed."""
    r = x.observation.get((x.case, "defects"))
    return None if r is None else r.value == 0


def count(raw: object) -> object:
    """cond_i: the identity on the oracles' counts."""
    return raw


def stages_to_go(cases: Mapping[str, Mapping[str, object]]) -> int:
    """ell_remaining: the stages each case has still to pass, from its position."""
    return sum(RANK[v["σ"].stage] for v in cases.values())


def at_review(cases: Mapping[str, Mapping[str, object]]) -> int:
    """ell_waiting: the cases at review, from their positions."""
    return sum(v["σ"].stage == "review" for v in cases.values())


def open_defects(cases: Mapping[str, Mapping[str, object]]) -> int:
    """ell_defects: the open defects, from the observed values."""
    return sum(v["defects"] or 0 for v in cases.values())


ORACLES = (stages_to_go, at_review, open_defects)
"""The instance's oracles on each loss's inputs by case."""


def work_queue(
    nu: Mapping[str, tuple[float, ...]] = NU, grants: frozenset = frozenset(GRANTS)
) -> ClassDecl:
    """The class's declarations; its grants and weights (by action; absent: no rule) may be varied."""

    def rule(a: str) -> Rule | None:
        return Rule("directional", nu[a]) if a in nu else None

    actions = tuple(
        Action(
            a,
            frozenset({"defects"} if a == "fix" else ()),
            (frm,),
            defects_value if a == "fix" else None,
            guards=(("MUST", "no_defects"),) if a in GUARDED else (),
            rule=rule(a),
        )
        for a, (frm, _) in TAU.items()
    )
    return ClassDecl(
        "work queue",
        actions,
        tau,
        SCOPE,
        (Condition("no_defects", no_defects, frozenset({"defects"})),),
        roles=Roles(MU, grants),
        metric=Metric(
            (
                Loss("remaining", ("σ",), count),
                Loss("waiting", ("σ",), count),
                Loss("defects", ("defects",), count),
            )
        ),
        off=("C-K4:condition",),
        token_reads="class",
        not_evaluated="the first stage refused the action",
        measurement_case="case not held",
        role_reads=False,
        rule_reads=False,
    )


def board(floor: Floor, decl: ClassDecl) -> components.LoopBinding:
    """The floor's slots on the board of the declarations ``decl``."""
    return components.board(
        decl,
        sensors=floor.observe,
        actuators=floor.land,
        processors=components.oracle_calls(ORACLES),
        custodian=components.Custodian(floor.identify, floor.persist if floor.verbose else None),
    )
