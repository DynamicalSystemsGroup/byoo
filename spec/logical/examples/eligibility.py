"""The catalogue game, eligibility amendment, reduced to declarations and slot content.

The functional example (:mod:`functional.examples.eligibility`) hand-writes a body for each concrete block.
Here the game declares the same domain and process and nothing else: the four actions with their parameters
(``amend``'s draft in X_draft), where they are afforded by stage and status, what they write (``release`` by
the delta of the systems of record) and their guards; the stages' write scopes; the position map tau; the two named conditions;
the empty roles slot with its grants; the one metric and its acceptable range; the rule on ``amend``; E_P's one kind.
No ledger part is declared, so none is built. The deployment's slots (authority, adapters, systems of record, measure,
store) are the functional example's :class:`~functional.examples.eligibility.Board`, which are bound slots.
"""

from __future__ import annotations

from collections.abc import Mapping
from functools import partial
from types import SimpleNamespace

from functional import base as ex
from functional.base import Pos
from functional.examples.eligibility import V1, Board

from logical import components
from logical.declarations import (
    A_Y,
    Action,
    Condition,
    EventKind,
    GameDeclaration,
    Metric,
    Metrics,
    Roles,
    Rule,
    as_real,
    declares,
    with_declared_reads,
)

SCOPE = {"amend": {"draft"}, "review": {"released"}, "released": set()}
"""The write scope of each stage; no stage has an AICC step."""
ACTIONS = ("amend", "submit", "review", "release")
GRANTS = frozenset(("none", name, "*") for name in (*ACTIONS, A_Y))
"""Gamma under the empty roles slot: none, granted every name at every stage."""
RULES = {"amend": "elementwise"}
"""rule (C-K4) by action: no amendment may raise the metric."""
FORMS = {"elementwise", "inform only"}
"""The rule forms this game supports."""
ACCEPTABLE_RANGE = 0.0
"""The acceptable range epsilon of the one metric."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: a passed review approves the amendment for release, a failed one sends it back."""
    if action == "review":
        return Pos("review", status="approved") if p.get("verdict") == "pass" else Pos("amend")
    return {"amend": Pos("amend"), "submit": Pos("review")}.get(
        action, Pos("released", status="closed")
    )


def in_x_draft(p: Mapping[str, object]) -> bool:
    """X_draft: a mapping with integer ``min_age`` and ``max_income`` and a tuple of ``intended``."""
    v = p.get("draft", V1)
    if not isinstance(v, Mapping):
        return False
    limits = [v.get(k) for k in ("min_age", "max_income")]
    return all(isinstance(n, int) and not isinstance(n, bool) for n in limits) and isinstance(
        v.get("intended"), tuple
    )


def changes_something(x: ex.Belief) -> bool | None:
    """The amendment changes some result; cannot be determined if ``changed`` was not read."""
    r = x.observation.get((x.case, "changed"))
    return None if r is None or r.value is None else bool(r.value)


def within_acceptable_range(x: ex.Belief) -> bool | None:
    """The last measured unexpected changes are within epsilon; cannot be determined before one."""
    return None if x.measured is None else x.measured[0][0] <= ACCEPTABLE_RANGE


def eligibility(rules: Mapping[str, str] | None = None) -> GameDeclaration:
    """The game's declarations; its rules (by action: a form) may be varied within :data:`FORMS`."""
    rules = RULES if rules is None else rules
    if unsupported := sorted(set(rules.values()) - FORMS):
        raise ValueError(f"rule forms {unsupported} are not supported; only {sorted(FORMS)}")

    rule = {a: Rule(form) for a, form in rules.items()}
    amended, approved = ("amend", "open"), ("review", "approved")
    actions = (
        Action(
            "amend",
            frozenset({"draft"}),
            (None, amended),
            declares("draft"),  # release declares none: its value is delta's
            wr=frozenset({"draft"}),
            valid=in_x_draft,
            rule=rule.get("amend"),
        ),
        Action(
            "submit",
            frozenset(),
            (amended,),
            guards=(("SHOULD", "changes_something"),),
            rule=rule.get("submit"),
        ),
        Action(
            "review",
            frozenset({"verdict"}),
            (("review", "open"), approved),
            rule=rule.get("review"),
        ),
        Action(
            "release",
            frozenset(),
            (approved,),
            wr=frozenset({"released"}),
            guards=(("MUST", "within_acceptable_range"),),
            rule=rule.get("release"),
        ),
    )
    return GameDeclaration(
        "eligibility amendment",
        actions,
        tau,
        SCOPE,
        (
            Condition("changes_something", changes_something, frozenset({"changed"})),
            Condition("within_acceptable_range", within_acceptable_range, y=True),
        ),
        roles=Roles(None, GRANTS),
        metric=Metrics(
            (
                Metric(
                    "unexpected changes", ("draft", "released", "cases"), as_real, ACCEPTABLE_RANGE
                ),
            )
        ),
        events=(EventKind("stage entered", stage=True, fields=("stage",)),),
    )


def board(office: Board, decl: GameDeclaration) -> components.LoopBinding:
    """The board's slots on the board of the declarations ``decl``; its adapter reads for the rules named."""
    named = {a.name: a.rule.form for a in decl.actions if a.rule}
    shim = SimpleNamespace(eligibility=SimpleNamespace(rules=named))
    return components.board(
        decl,
        sensors=with_declared_reads(partial(Board.observation, shim), decl, "catalogue"),
        actuators=office.actuate,
        oracle_calls=components.oracle_calls((office.measure,)),
        custodian=components.Custodian(office.identify, office.persist),
    )
