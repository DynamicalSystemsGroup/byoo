"""The catalogue class, policy amendment, reduced to declarations and slot content (WP14d-U7a).

The functional example (:mod:`functional.examples.eligibility`) hand-writes a body for each concrete block.
Here the class declares the same domain and process and nothing else: the four actions with their parameters
(``amend``'s draft in X_draft), where they are afforded by stage and status, what they write (``release`` by
the systems' delta) and their guards; the stages' write scopes; the position map tau; the two named conditions;
the empty role policy with its grants; the one loss and its tolerance; the rule on ``amend``; E_P's one kind.
No logging part is declared, so none is built. The instance's slots (authority, adapters, systems, oracle,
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
    ClassDecl,
    Condition,
    EventKind,
    Loss,
    Metric,
    Roles,
    Rule,
    nonneg,
)

SCOPE = {"amend": {"draft"}, "review": {"released"}, "released": set()}
"""The write scope of each stage; no stage has an AICC step."""
ACTIONS = ("amend", "submit", "review", "release")
GRANTS = frozenset(("none", name, "*") for name in (*ACTIONS, A_Y))
"""Gamma under the empty role policy: none, granted every name at every stage."""
RULES = {"amend": "elementwise"}
"""rule (C-K4) by action: no amendment may raise the loss."""
FORMS = {"elementwise", "inform only"}
"""The rule forms this class supports."""
TOLERANCE = 0.0
"""The tolerance epsilon of the one loss."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: a passed review approves the amendment for release, a failed one sends it back."""
    if action == "review":
        return Pos("review", status="approved") if p.get("verdict") == "pass" else Pos("amend")
    return {"amend": Pos("amend"), "submit": Pos("review")}.get(
        action, Pos("released", status="closed")
    )


def draft_value(p: Mapping[str, object]) -> dict[str, object]:
    """amend declares the draft it is given; release declares none (its value is delta's)."""
    return {"draft": p["draft"]} if "draft" in p else {}


def in_x_draft(p: Mapping[str, object]) -> bool:
    """X_draft: a mapping with integer ``min_age`` and ``max_income`` and a tuple of ``intended``."""
    v = p.get("draft", V1)
    if not isinstance(v, Mapping):
        return False
    limits = [v.get(k) for k in ("min_age", "max_income")]
    return all(n.__class__ is int for n in limits) and isinstance(v.get("intended"), tuple)


def changes_something(x: ex.Belief) -> bool | None:
    """The amendment changes some result; cannot be determined if ``changed`` was not observed."""
    r = x.observation.get((x.case, "changed"))
    return None if r is None or r.value is None else bool(r.value)


def within_tolerance(x: ex.Belief) -> bool | None:
    """The last measured unexpected changes are within epsilon; cannot be determined before one."""
    return None if x.measured is None else x.measured[0][0] <= TOLERANCE


def real(raw: object) -> float | None:
    """cond: a count read as a real; anything but a non-negative number is malformed (None)."""
    return None if nonneg(raw) is None else float(raw)  # type: ignore[arg-type]


def eligibility(rules: Mapping[str, str] | None = None) -> ClassDecl:
    """The class's declarations; its rules (by action: a form) may be varied within :data:`FORMS`."""
    rules = RULES if rules is None else rules
    if unsupported := sorted(set(rules.values()) - FORMS):
        raise ValueError(f"rule forms {unsupported} are not supported; only {sorted(FORMS)}")

    def rule(a: str) -> Rule | None:
        return Rule(rules[a]) if a in rules else None

    amended, approved = ("amend", "open"), ("review", "approved")
    actions = (
        Action(
            "amend",
            frozenset({"draft"}),
            (None, amended),
            draft_value,
            wr=frozenset({"draft"}),
            valid=in_x_draft,
            rule=rule("amend"),
        ),
        Action(
            "submit",
            frozenset(),
            (amended,),
            guards=(("SHOULD", "changes_something"),),
            rule=rule("submit"),
        ),
        Action(
            "review",
            frozenset({"verdict"}),
            (("review", "open"), approved),
            rule=rule("review"),
        ),
        Action(
            "release",
            frozenset(),
            (approved,),
            wr=frozenset({"released"}),
            guards=(("MUST", "within_tolerance"),),
            rule=rule("release"),
        ),
    )
    return ClassDecl(
        "policy amendment",
        actions,
        tau,
        SCOPE,
        (
            Condition("changes_something", changes_something, frozenset({"changed"})),
            Condition("within_tolerance", within_tolerance, y=True),
        ),
        roles=Roles(None, GRANTS),
        metric=Metric(
            (Loss("unexpected changes", ("draft", "released", "cases"), real, TOLERANCE),)
        ),
        events=(EventKind("stage entered", stage=True, fields=("stage",)),),
    )


def board(office: Board, decl: ClassDecl) -> components.LoopBinding:
    """The board's slots on the board of the declarations ``decl``; its adapter reads for the rules named."""
    named = {a.name: a.rule.form for a in decl.actions if a.rule}
    shim = SimpleNamespace(eligibility=SimpleNamespace(rules=named))
    return components.board(
        decl,
        sensors=partial(Board.observe, shim),
        actuators=office.land,
        processors=components.oracle_calls((office.oracle,)),
        custodian=components.Custodian(office.identify, office.persist if office.verbose else None),
    )
