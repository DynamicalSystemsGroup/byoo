"""The requirements-traceability game, reduced to declarations and slot content (R-2, R-3).

The functional example (:mod:`functional.examples.traceability`) hand-writes a body for each concrete block.
Here the game declares the same domain and process and nothing else: the actions with their parameters,
afforded positions, declared writes, guards and the two inform-only rules; the stages' write scopes; the
position map tau; the two named conditions; the role map and grants; the two metrics with their acceptable ranges;
E_P's ``attested`` kind; and the three ledger rules, with the one game function ``rerun`` that reads
what the changed requirements outdate (C-K6, flagged F-3). The base components compute every block from
them, and :func:`board` assembles the binding. The rig's slots (authority, adapters, systems of record, measures,
stores) are the functional example's :class:`~functional.examples.traceability.Office`, which are bound slots.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
from functools import partial
from types import SimpleNamespace

from functional import base as ex
from functional.base import Pos
from functional.examples.traceability import SHAPE, Office, _logged, changed, rerun_record

from logical import components
from logical.declarations import (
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

K_PHI = {"all_evidenced": frozenset({"requirements", "evidence"})}
K_PHI["outdated"] = K_PHI["all_evidenced"]
"""The variables each condition reads (C-K2)."""
MOVES = {"open": "analyse", "record": "analyse", "submit": "review", "pass": "attest"}
MOVES |= {"redirect": "analyse", "reopen": "analyse"}
SCOPE = {"analyse": {"evidence"}, "review": set(), "attest": {"attestation"}, "closed": set()}
"""The write scope of each stage, which has no AICC step."""
BETA = ("requirements", "evidence")
"""Each metric's input names, each bound to the variable of its name (C-K3)."""
EPS = {"untraced": 0.0, "shortfall": 0.5}
"""The acceptable ranges."""
STORES = {"attested": "attestations", "refusal": "case log", "changed outside": "rerun records"}
"""The named kinds, each with its store."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: each action leads to one stage; attest closes the case."""
    return Pos("closed", status="closed") if action == "attest" else Pos(MOVES[action])


def all_evidenced(x: ex.Belief) -> bool | None:
    """Every requirement of the case has an evidence record; an absent requirements record is not evidenced."""
    req, ev = (x.observation.get((x.case, k)) for k in ("requirements", "evidence"))
    if req is None or ev is None:
        return None
    return req.value is not None and all(r in ev.value for r in req.value)


def outdated(x: ex.Belief) -> bool | None:
    """Some requirement of the case changed, outside byoo, after its evidence was recorded."""
    req, ev = (x.observation.get((x.case, k)) for k in ("requirements", "evidence"))
    return None if req is None or ev is None else bool(changed(req.value, ev.value))


def rerun(e: ex.Event, positions: Mapping, obs: Mapping) -> dict[str, object]:
    """Log reads the observation (C-K6): the requirements revised after their evidence, to re-run."""
    req, ev = (obs.get((e.case, k)) for k in ("requirements", "evidence"))
    both = req is not None and ev is not None
    return rerun_record(req.value, ev.value) if both else {"rerun": ()}


GUARDS = {
    "attest": (("MUST", all_evidenced), ("MUST NOT", outdated)),
    "submit": (("SHOULD", all_evidenced),),
    "reopen": (("MUST", outdated),),
}
"""guard(a): attest needs every requirement evidenced and none outdated; re-entry needs a change."""
RULES = {"record": "inform only", "attest": "inform only"}
"""rule(a): both estimates are shown, and neither gates."""
MU = {"preparers": {"preparer"}, "reviewers": {"reviewer"}, "engineers": {"engineer"}}
"""mu: the claims to roles."""
GRANTS = frozenset(
    {("preparer", "open", None), ("preparer", "reopen", "*")}
    | {(r, a, "analyse") for r in ("preparer", "engineer") for a in ("record", "submit")}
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
) -> GameDeclaration:
    """The game's declarations; the grants, guards and rules may be varied."""
    conditions = tuple(
        Condition(phi.__name__, phi, K_PHI[phi.__name__])
        for phi in {p.__name__: p for g in guards.values() for _, p in g}.values()
    )
    actions = tuple(
        Action(
            name,
            PARAMS.get(name, frozenset()),
            at,
            declares("evidence", "attestation"),  # each declared write is the parameter of its name
            guards=tuple((s, phi.__name__) for s, phi in guards.get(name, ())),
            rule=Rule(rules[name]) if name in rules else None,
            valid=_logged,  # a refusal is logged with its move, so every value it gives has a canonical form
        )
        for name, at in AT.items()
    )
    return GameDeclaration(
        "traceability",
        actions,
        tau,
        SCOPE,
        conditions,
        roles=Roles(MU, frozenset(grants)),
        metric=Metrics(tuple(Metric(n, BETA, as_real, e) for n, e in EPS.items())),
        ledger=(
            LogRule("attested", STORES["attested"], sigma=True),
            LogRule("refusal", STORES["refusal"], fields=("decision", "move_result")),
            LogRule("changed outside", STORES["changed outside"], fields=(), derive=rerun),
        ),
        events=(EventKind("attested", action="attest", fields=("attestation", "estimate")),),
        sigma_reads="case",
        shape=SHAPE,  # X_evidence and X_requirements: a move giving another shape is not admissible
    )


def board(office: Office, decl: GameDeclaration | None = None) -> components.LoopBinding:
    """The office's slots on the board of the declarations in :func:`trace` (or of ``decl``, a variation)."""
    decl = decl or trace()
    own = SimpleNamespace(trace=DeclaredReads(decl), seen=office.seen)
    return components.board(
        decl,
        sensors=partial(Office.observation, own),
        actuators=office.actuate,
        oracle_calls=components.oracle_calls(office.measures),
        custodian=components.Custodian(office.identify, pipeline=office.ledger_pipeline),
    )
