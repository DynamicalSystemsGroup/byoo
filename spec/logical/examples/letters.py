"""WP14b's letter-of-support class, reduced to declarations and slot content (WP14d-U7a).

The functional example (:mod:`functional.examples.letters`) hand-writes a body for each concrete block. Here the
class declares the same domain and process and nothing else: the seven actions with their parameters, where
they are afforded, what they write, their guards and rules; the stages' write scopes; the position map tau;
the two named conditions; the roles with mu and the grants; the two losses with their cond and tolerances;
the event kinds E_P and E_D; the log rules. The base components compute every block from them, and
:func:`board` assembles the binding. The instance's slots (authority, adapters, systems, oracles, stores) are
the functional example's :class:`~functional.examples.letters.Office`, which are bound slots; the adapter's
reads come from the declarations (:meth:`~logical.declarations.ClassDecl.records`), not from the functional class.
"""

from __future__ import annotations

from collections.abc import Mapping
from functools import partial
from types import SimpleNamespace

from functional import base as ex
from functional.base import Pos
from functional.examples.letters import Office

from logical import components
from logical.declarations import (
    A_Y,
    Action,
    ClassDecl,
    Condition,
    EventKind,
    LogRule,
    Loss,
    Metric,
    Roles,
    Rule,
    nonneg,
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


def request_value(p: Mapping[str, object]) -> dict[str, object]:
    """open declares the request it is given."""
    return {"request": p["request"]} if "request" in p else {}


def draft_value(p: Mapping[str, object]) -> dict[str, object]:
    """write declares the draft it is given."""
    return {"draft": p["draft"]} if "draft" in p else {}


def signature_value(p: Mapping[str, object]) -> dict[str, object]:
    """sign declares the signature it is given."""
    return {"signature": p["signature"]} if "signature" in p else {}


def has_draft(x: ex.Belief) -> bool | None:
    """The case's draft is not empty; cannot be determined if it was not observed."""
    r = x.observation.get((x.case, "draft"))
    return None if r is None else bool(r.value)


def measured_complete(x: ex.Belief) -> bool | None:
    """The last measured missing parts, over every requested letter, are zero; cannot be determined
    before a measurement."""
    return None if x.measured is None else x.measured[0][0] == 0


def real(raw: object) -> float | None:
    """cond_i: a count read as a real; anything but a non-negative number is malformed (None)."""
    return None if nonneg(raw) is None else float(raw)  # type: ignore[arg-type]


def draft_sections(ctx: Mapping[str, object]) -> dict[str, object]:
    """The sections a landed draft write names, sorted (E_D's payload)."""
    return {"sections": tuple(sorted(ctx["draft"]))}  # type: ignore[call-overload]


def letters(
    grants: frozenset = GRANTS, rules: Mapping[str, str] | None = None, nu: tuple[float, ...] = NU
) -> ClassDecl:
    """The class's declarations; its grants, rules (by action: a form) and weights may be varied."""
    rules = RULES if rules is None else rules

    def rule(a: str) -> Rule | None:
        return Rule(rules[a], nu if rules[a] == "directional" else ()) if a in rules else None

    actions = (
        Action("open", frozenset({"request"}), (None,), request_value, rule=rule("open")),
        Action("submit", frozenset(), ("intake",), rule=rule("submit")),
        Action("write", frozenset({"draft"}), ("drafting",), draft_value, rule=rule("write")),
        Action(
            "finish",
            frozenset(),
            ("drafting",),
            guards=(("MUST", "has_draft"),),
            rule=rule("finish"),
        ),
        Action("sign", frozenset({"signature"}), ("signing",), signature_value, rule=rule("sign")),
        Action("return", frozenset(), ("signing",), rule=rule("return")),
        Action(
            "send",
            frozenset(),
            ("signing",),
            guards=(("MUST", "measured_complete"),),
            rule=rule("send"),
        ),
    )
    return ClassDecl(
        "letters of support",
        actions,
        tau,
        SCOPE,
        (
            Condition("has_draft", has_draft, frozenset({"draft"})),
            Condition("measured_complete", measured_complete, y=True),
        ),
        roles=Roles(MU, grants),
        metric=Metric(
            (
                Loss("missing parts", ("request", "draft", "signature"), real),
                Loss("stages to go", ("σ",), real),
            )
        ),
        logging=(
            LogRule("decision", "justifications", ("proposal", "estimate")),
            LogRule("stage entered", "case log", ("stage",), sigma=True),
            LogRule("draft written", "case log", observed=("request",)),
        ),
        events=(
            EventKind("stage entered", stage=True, fields=("stage",)),
            EventKind(
                "draft written", variable="draft", derive=draft_sections, sensed_for=("write",)
            ),
        ),
    )


def board(office: Office, decl: ClassDecl) -> components.LoopBinding:
    """The office's slots on the board of the declarations ``decl``; its adapter reads what they name."""
    reads = SimpleNamespace(reads=lambda u, cases: decl.records(u.action, u.case, u.params, cases))
    return components.board(
        decl,
        sensors=partial(Office.observe, SimpleNamespace(letters=reads)),
        actuators=office.land,
        processors=components.oracle_calls(office.oracles),
        custodian=components.Custodian(
            office.identify, office.persist if office.verbose else None, office.logging_pipeline
        ),
    )
