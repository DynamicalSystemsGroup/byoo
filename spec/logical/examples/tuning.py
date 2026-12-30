"""The tuning rig: a game with re-entry and two conflicting metrics, for the crew in the loop (R-16).

One case, the ``rig``, has one domain variable, its ``setting``. Raising the setting lowers the ``speed shortfall``
(the speed is the setting, against a target) and raises the ``wear`` (it grows with the square of the setting), so the
two metrics conflict, and their weighted sum has an interior optimum that the crew has to find and keep.

**Process.** Two stages, ``holding`` and ``adjusting``, and no terminal one: every stage can be left. ``adjust`` is
afforded at both and leads to ``adjusting`` (a self loop at ``adjusting``: the re-entry), and ``hold`` leads back to
``holding``. ``inspect`` (a read) and ``consider`` (the expected-metric execute) write nothing and move no case.

**Rule.** ``adjust`` carries a rule that reads Delta, the expected-metric impact of the adjustment. The default form is
*inform only*: the crew are the controller, so the forecast reaches the decision through the tuner, who reads
the considering result and chooses (18:37), and the game refuses nothing on the forecast. It is not free of the
world's drift: the estimate's reads enter the permissible decision (spec 4.9, DEP-11), so with the records drifting at each advance of the world the
estimate reads an ``adjust`` goes stale, where with no rule it would actuate. A refused adjustment would also hide, in a
test, what a choice that ignores the forecast costs. ``tuning(gated=True)`` declares
the *directional* form with the weights nu instead, which refuses an adjustment whose nu^T Delta is positive.

**Roles.** One role, ``tuner``, holds the read, the execute, the write, the stand-down ``hold`` and the
assessment. All of it is in the declarations (the game passes ``logical.slots.fills_only_slots``); the rig's
slots, the credential check and the binding to a world, are the test's (``tests/logical/test_logical_fa1_crew_loop.py``).
"""

from __future__ import annotations

from collections.abc import Mapping

from functional.base import Pos

from logical import oracles
from logical.declarations import (
    A_Y,
    SIGMA,
    Action,
    GameDeclaration,
    Metric,
    Metrics,
    Roles,
    Rule,
    declares,
)

CASE = "rig"
"""The one case."""
TARGET = 10.0
"""The speed the rig is to reach, in the units of the setting."""
WEAR = 0.1
"""The wear's coefficient: wear = WEAR * setting ** 2."""
NU = (1.0, 1.0)
"""The weights nu of the rule and of the potential J = nu^T L: speed shortfall, wear."""
OPTIMUM = 1.0 / (2.0 * WEAR) * (NU[1] / NU[0])
"""Where J is least (for a setting below the target): the setting 5.0."""
STAGES = ("holding", "adjusting")
TAU = {"adjust": "adjusting", "hold": "holding"}
"""tau_a: the stage each write leads to."""
AT = {"adjust": STAGES, "hold": ("adjusting",), "inspect": STAGES}
"""Aff_P: where each action is afforded."""
SCOPE = {s: {"setting"} for s in STAGES}
"""The write scope of each stage."""
ROLE = "tuner"
"""The one role, and the claim that holds it."""
GRANTS = frozenset((ROLE, a, "*") for a in ("adjust", "hold", "inspect", "consider", A_Y))
METRICS = ("speed shortfall", "wear")


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: each write leads to one stage; there is none to close the case."""
    return Pos(TAU[action])


def _valid(p: Mapping[str, object]) -> bool:
    s = p.get("setting")
    return isinstance(s, int | float) and not isinstance(s, bool) and s >= 0


def speed_shortfall(cases: Mapping[str, Mapping[str, object]]) -> float:
    """ell_1: how far each rig's speed (its setting) falls short of the target."""
    return sum(max(0.0, TARGET - (v["setting"] or 0.0)) for v in cases.values())


def wear(cases: Mapping[str, Mapping[str, object]]) -> float:
    """ell_2: the wear each rig suffers at its setting."""
    return sum(WEAR * (v["setting"] or 0.0) ** 2 for v in cases.values())


MEASURES = (speed_shortfall, wear)
"""The rig's measures on each metric's inputs by case."""


def tuning(*, gated: bool = False) -> GameDeclaration:
    """The game's declarations. ``gated`` declares the rule on ``adjust`` as directional, not inform only."""
    rule = Rule("directional", NU) if gated else Rule("inform only")
    actions = (
        Action(
            "adjust",
            frozenset({"setting"}),
            AT["adjust"],
            declares("setting"),
            valid=_valid,
            rule=rule,
        ),
        Action("hold", at=AT["hold"]),
        Action(
            "inspect",
            at=AT["inspect"],
            kind="read",
            rel=frozenset({SIGMA, "setting"}),
        ),
        oracles.consider(at=(None,)),
    )
    return GameDeclaration(
        "tuning rig",
        actions,
        tau,
        SCOPE,
        roles=Roles({"tuner": frozenset({ROLE})}, GRANTS),
        # exact: computed from the state itself, so the range is zero
        metric=Metrics(tuple(Metric(name, ("setting",), eps=0.0) for name in METRICS)),
        off=("C-K4:condition",),
        sigma_reads="all",
        token_reads="game",
        role_reads=False,
    )
