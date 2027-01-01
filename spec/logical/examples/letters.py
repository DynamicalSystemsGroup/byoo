"""The letter-of-support game, reduced to declarations and slot content.

The functional example (:mod:`functional.examples.letters`) hand-writes a body for each concrete block. Here the
game declares the same domain and process and nothing else: the seven actions with their parameters, where
they are afforded, what they write, their guards and rules; the stages' write scopes; the position map tau;
the two named conditions; the roles with mu and the grants; the two metrics with their cond and acceptable ranges;
the event kinds E_P and E_D; the log rules. The base components compute every block from them, and
:func:`board` assembles the binding. The rig's slots (authority, adapters, systems of record, measures, stores) are
the functional example's :class:`~functional.examples.letters.Office`, which are bound slots; the adapter's
reads come from the declarations (:meth:`~logical.declarations.GameDeclaration.records`), not from the functional game.
"""

from __future__ import annotations

from collections.abc import Mapping
from functools import partial
from types import SimpleNamespace

from functional import base as ex
from functional.base import Pos
from functional.examples.letters import Office, drafted

from logical import components
from logical.declarations import (
    A_Y,
    Action,
    Condition,
    DeclaredReads,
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

SCOPE = {"intake": {"request"}, "drafting": {"draft"}, "signing": {"signature"}, "sent": set()}
"""The write scope of each stage; no stage has an AICC step."""
MOVES = {"open": "intake", "submit": "drafting", "write": "drafting", "finish": "signing"}
MOVES |= {"sign": "signing", "return": "drafting"}
"""The stage each action but send leads to."""
MU = {"requesters": {"requester"}, "drafters": {"drafter"}, "signers": {"signer"}}
"""mu: the authority's claims to roles."""
GRANTS = frozenset(
    {("requester", "open", None), ("requester", "submit", "intake")}
    | {("drafter", "write", "drafting"), ("drafter", "finish", "drafting")}
    | {("signer", a, "signing") for a in ("sign", "return", "send")}
    | {("drafter", A_Y, "*"), ("signer", A_Y, None)}
)
"""Gamma (C-K1): role, name and stage, None for no case and ``"*"`` for every stage."""
RULES = {"write": "directional", "finish": "elementwise", "sign": "inform only"}
"""rule (C-K4) by action."""
NU = (1.0, 1.0)
"""The directional rule's weights."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: each action leads to one stage, wherever it starts; send closes the case."""
    return Pos("sent", status="closed") if action == "send" else Pos(MOVES[action])


def has_draft(x: ex.Belief) -> bool | None:
    """The case's draft is not empty; cannot be determined if it was not read."""
    r = x.observation.get((x.case, "draft"))
    return None if r is None else bool(r.value)


def measured_complete(x: ex.Belief) -> bool | None:
    """The last measured missing parts, over every requested letter, are zero; cannot be determined
    before an assessment."""
    return None if x.measured is None else x.measured[0][0] == 0


def draft_sections(ctx: Mapping[str, object]) -> dict[str, object]:
    """The sections an actuated draft write names, sorted (E_D's payload)."""
    return {"sections": tuple(sorted(ctx["draft"]))}  # type: ignore[call-overload]


def letters(
    grants: frozenset = GRANTS, rules: Mapping[str, str] | None = None, nu: tuple[float, ...] = NU
) -> GameDeclaration:
    """The game's declarations; its grants, rules (by action: a form) and weights may be varied."""
    rules = RULES if rules is None else rules

    rule = {a: Rule(f, nu if f == "directional" else ()) for a, f in rules.items()}

    actions = (
        Action("open", frozenset({"request"}), (None,), declares("request"), rule=rule.get("open")),
        Action("submit", frozenset(), ("intake",), rule=rule.get("submit")),
        Action(
            "write",
            frozenset({"draft"}),
            ("drafting",),
            declares("draft"),
            valid=drafted,
            rule=rule.get("write"),
        ),
        Action(
            "finish",
            frozenset(),
            ("drafting",),
            guards=(("MUST", "has_draft"),),
            rule=rule.get("finish"),
        ),
        Action(
            "sign",
            frozenset({"signature"}),
            ("signing",),
            declares("signature"),
            rule=rule.get("sign"),
        ),
        Action("return", frozenset(), ("signing",), rule=rule.get("return")),
        Action(
            "send",
            frozenset(),
            ("signing",),
            guards=(("MUST", "measured_complete"),),
            rule=rule.get("send"),
        ),
    )
    return GameDeclaration(
        "letters of support",
        actions,
        tau,
        SCOPE,
        (
            Condition("has_draft", has_draft, frozenset({"draft"})),
            Condition("measured_complete", measured_complete, y=True),
        ),
        roles=Roles(MU, grants),
        metric=Metrics(
            (
                # exact: computed from the state itself, so the range is zero
                Metric("missing parts", ("request", "draft", "signature"), as_real, eps=0.0),
                Metric("stages to go", ("σ",), as_real, eps=0.0),
            )
        ),
        ledger=(
            LogRule("decision", "justifications", ("move", "estimate")),
            LogRule("stage entered", "case log", ("stage",), sigma=True),
            LogRule("draft written", "case log", observation_variables=("request",)),
        ),
        events=(
            EventKind("stage entered", stage=True, fields=("stage",)),
            EventKind(
                "draft written", variable="draft", derive=draft_sections, sensed_for=("write",)
            ),
        ),
    )


def board(office: Office, decl: GameDeclaration) -> components.LoopBinding:
    """The office's slots on the board of the declarations ``decl``; its adapter reads what they name."""
    own = SimpleNamespace(letters=DeclaredReads(decl))
    return components.board(
        decl,
        sensors=partial(Office.observation, own),
        actuators=office.actuate,
        oracle_calls=components.oracle_calls(office.measures),
        custodian=components.Custodian(office.identify, pipeline=office.ledger_pipeline),
    )
