"""The requirements-traceability class, reduced to declarations and slot content (WP14d-U7b, R-2, R-3).

The functional example (:mod:`functional.examples.traceability`) hand-writes a body for each concrete block.
Here the class declares the same domain and process and nothing else: the actions with their parameters,
afforded positions, declared writes, guards and the two inform-only rules; the stages' write scopes; the
position map tau; the two named conditions; the role map and grants; the two losses with their tolerances;
E_P's ``attested`` kind; and the three logging rules, with the one class function ``rerun`` that reads
what the changed requirements outdate (C-K6, flagged F-3). The base components compute every block from
them, and :func:`board` assembles the binding. The instance's slots (authority, adapters, systems, oracles,
stores) are the functional example's :class:`~functional.examples.traceability.Office`, which are bound slots.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping

from functional import base as ex
from functional.base import Pos
from functional.examples.traceability import Office, changed

from logical import components
from logical.declarations import (
    Action,
    ClassDecl,
    Condition,
    EventKind,
    LogRule,
    Loss,
    Metric,
    Roles,
    Rule,
)

K_PHI = {"all_evidenced": frozenset({"requirements", "evidence"})}
K_PHI["outdated"] = K_PHI["all_evidenced"]
"""The variables each condition reads (C-K2)."""
MOVES = {"open": "analyse", "record": "analyse", "submit": "review", "pass": "attest"}
MOVES |= {"redirect": "analyse", "reopen": "analyse"}
SCOPE = {"analyse": {"evidence"}, "review": set(), "attest": {"attestation"}, "closed": set()}
"""The write scope of each stage, which has no AICC step."""
BETA = ("requirements", "evidence")
"""Each loss's input names, each bound to the variable of its name (C-K3)."""
EPS = {"untraced": 0.0, "shortfall": 0.5}
"""The tolerances."""
STORES = {"attested": "attestations", "refusal": "case log", "changed outside": "rerun records"}
"""The named kinds, each with its store."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: each action leads to one stage; attest closes the case."""
    return Pos("closed", status="closed") if action == "attest" else Pos(MOVES[action])


def declared(p: Mapping[str, object]) -> dict[str, object]:
    """The values a proposal declares for its writes: each is the parameter of its name."""
    return {k: p[k] for k in ("evidence", "attestation") if k in p}


def all_evidenced(x: ex.Belief) -> bool | None:
    """Every requirement of the case has an evidence record; an absent requirements record is not evidenced."""
    req, ev = (x.observation.get((x.case, k)) for k in ("requirements", "evidence"))
    if req is None or ev is None:
        return None
    return req.value is not None and all(r in (ev.value or {}) for r in req.value)


def outdated(x: ex.Belief) -> bool | None:
    """Some requirement of the case changed, outside byoo, after its evidence was recorded."""
    req, ev = (x.observation.get((x.case, k)) for k in ("requirements", "evidence"))
    return None if req is None or ev is None else bool(changed(req.value, ev.value or {}))


def real(raw: object) -> float | None:
    """cond_i: a non-negative number, read as a real; anything else is malformed."""
    ok = isinstance(raw, int | float) and not isinstance(raw, bool) and raw >= 0
    return float(raw) if ok else None  # type: ignore[arg-type]


def rerun(e: ex.Event, positions: Mapping, obs: Mapping) -> dict[str, object]:
    """Log reads the observation (C-K6): the requirements revised after their evidence, to re-run."""
    req, ev = (obs.get((e.case, k)) for k in ("requirements", "evidence"))
    both = req is not None and ev is not None
    return {"rerun": changed(req.value, ev.value or {}) if both else ()}


GUARDS = {
    "attest": (("MUST", all_evidenced), ("MUST NOT", outdated)),
    "submit": (("SHOULD", all_evidenced),),
    "reopen": (("MUST", outdated),),
}
"""guard(a): attest needs every requirement evidenced and none outdated; re-entry needs a change."""
RULES = {"record": "inform only", "attest": "inform only"}
"""rule(a): both estimates are shown, and neither gates."""
MU = {"operators": {"operator"}, "reviewers": {"reviewer"}, "engineers": {"engineer"}}
"""mu: the claims to roles."""
GRANTS = frozenset(
    {("operator", "open", None), ("operator", "reopen", "*")}
    | {(r, a, "analyse") for r in ("operator", "engineer") for a in ("record", "submit")}
    | {("reviewer", "pass", "review"), ("reviewer", "redirect", "review")}
    | {("engineer", "attest", "attest"), ("engineer", "reopen", "*")}
    | {("reviewer", "a_y", None), ("engineer", "a_y", None)}
)
"""Gamma (C-K1): role, name and stage, None for no case and ``"*"`` for every stage."""
AT = {"open": (None,), "record": ("analyse",), "submit": ("analyse",), "pass": ("review",)}
AT |= {"redirect": ("review",), "attest": ("attest",), "reopen": ("attest", "closed")}
"""Aff_P: the stages (None for no case yet) each action is afforded at."""
PARAMS = {"record": frozenset({"evidence"}), "attest": frozenset({"attestation"})}
"""P_a: the actions with parameters; the others have none."""


def trace(
    grants: Collection[tuple[str, str, str | None]] = GRANTS,
    guards: Mapping = GUARDS,
    rules: Mapping[str, str] = RULES,
) -> ClassDecl:
    """The class's declarations; the grants, guards and rules may be varied."""
    conditions = tuple(
        Condition(phi.__name__, phi, K_PHI[phi.__name__])
        for phi in {p.__name__: p for g in guards.values() for _, p in g}.values()
    )
    actions = tuple(
        Action(
            name,
            PARAMS.get(name, frozenset()),
            at,
            declared,
            guards=tuple((s, phi.__name__) for s, phi in guards.get(name, ())),
            rule=Rule(rules[name]) if name in rules else None,
        )
        for name, at in AT.items()
    )
    return ClassDecl(
        "traceability",
        actions,
        tau,
        SCOPE,
        conditions,
        roles=Roles(MU, frozenset(grants)),
        metric=Metric(tuple(Loss(n, BETA, real, e) for n, e in EPS.items())),
        logging=(
            LogRule("attested", STORES["attested"], sigma=True),
            LogRule("refusal", STORES["refusal"], fields=("decision", "answer")),
            LogRule("changed outside", STORES["changed outside"], fields=(), derive=rerun),
        ),
        events=(EventKind("attested", action="attest", fields=("attestation", "estimate")),),
        sigma_reads="case",
    )


def board(office: Office, decl: ClassDecl | None = None) -> components.LoopBinding:
    """The office's slots on the board of the declarations in :func:`trace` (or of ``decl``, a variation)."""
    return components.board(
        decl or trace(),
        sensors=office.observe,
        actuators=office.land,
        processors=components.oracle_calls(office.oracles),
        custodian=components.Custodian(
            office.identify, office.persist if office.verbose else None, office.logging_pipeline
        ),
    )
