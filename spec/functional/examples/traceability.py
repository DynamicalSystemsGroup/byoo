"""A requirements-traceability game, worked on the evaluator: the first catalogue example (R-11).

The game, :class:`Trace`, declares:

- the domain, per case, with the value sets X_k:
  - ``requirements``: a mapping of requirement ids to :class:`Req`, each a floor (a real) and a
    revision (an integer) its system of record raises;
  - ``evidence``: a mapping keyed by the requirement each record evidences, to :class:`Ev`. Each
    record holds its id, the measured value (a real) and the revision it covers (an integer);
  - ``attestation``: the engineer's rationale, as text.

  No variable is derived. K_ext = {requirements}: only the world changes them, and the resolution must
  notice when it does. Υ_D is undeclared. DW is Wr below, each write to one case's variable, with no
  consistency scope beyond it and no refused-confirm status;
- the stages: analyse, review, attest and closed, S₀ = {analyse}; none has an AICC step. Θ = {open,
  closed}, and a position's status is open unless the action says closed. ``open``, the start
  action, moves a held case from ∅ into analyse;
- the actions, with P_a, then Aff_P, then τ, then Wr (each from the parameter of its name). Intake
  checks the parameter names only:
  - ``open``, at ∅: to analyse;
  - ``record`` (evidence, a mapping as X_evidence), at analyse: to analyse. It writes the whole
    ``evidence`` mapping it declares;
  - ``submit``, at analyse: to review;
  - ``pass``, at review: to attest; ``redirect``, at review: to analyse;
  - ``attest`` (attestation, text), at attest: to (closed, closed). It writes ``attestation``;
  - ``reopen``, at attest and closed: to analyse, the re-entry;
- the write scopes: analyse {evidence}, review ∅, attest {attestation}, closed ∅;
- the guards, each reading the case's requirements and evidence (C-K2):
  - ``all_evidenced``: every requirement has an evidence record, and an absent requirements record
    (none) is not evidenced, where an empty one is;
  - ``outdated``: some requirement's revision is above the one its evidence covers;
  - ``attest`` MUST all_evidenced and MUST NOT outdated; ``submit`` SHOULD all_evidenced;
    ``reopen`` MUST outdated, so re-entry needs a change;
- the roles preparer, reviewer and engineer, with μ mapping the claims preparers, reviewers and
  engineers to them. The grants name a stage, ∅, or every stage (C-K1):
  - preparer, which an assistant may hold: open at ∅, record and submit at analyse, reopen at every
    stage;
  - reviewer: pass and redirect at review;
  - engineer: record and submit at analyse, attest at attest, reopen at every stage;
  - ``a_y``: the reviewer and the engineer, at ∅, which the assessment reads. Only the engineer
    attests, and the preparer may neither attest nor measure;
- two metrics read from the domain alone, over every held case. β binds requirements and evidence
  for each (C-K3), and each cond_i reads a non-negative number as a real:
  - untraced: the requirements with no evidence for their current revision;
  - shortfall: how far current evidence falls below each floor, summed;
- the acceptable ranges and rules: ε = (0, 0.5). Inform-only rules on ``record`` and ``attest``, so their
  estimates are shown and never gate; there is no ν;
- E_P: ``attested``, raised on attest's actuation, with the attestation and its estimate;
- E_D: ``changed outside``, raised by the adapters' report of a change to a requirements record
  (W-53), one event per report, and logged to the re-run records. No write raises an E_D kind;
- E_B, as spec 2.4 lists them: refusals, decisions, actuations and the assessment. Raise
  events here raises decision, actuation, assessment and refusal events. Each check's verdict and
  reads travel in the decision's payload d, and no separate check event is raised;
- the ledger, with three named kinds:
  - attested (N_P; Log reads σ before the resolution, C-K5), to the attestations store;
  - refusal (N_B), to the case log;
  - changed outside (N_D; Log reads ξ̂, C-K6), to the re-run records, as the requirements revised
    after their evidence;
- couplings: C-K1, C-K2, C-K3, C-K4's rule only, C-K5 and C-K6. C-K4's binding and condition read
  are null, since no metric reads σ and the process never gates on a metric.

The rig, :class:`Office`, binds:

- request, to the agent, the disturbance input, to the world and the systems of record, and the receipt input, to the actuators;
- identify, to a toy authority over a fixed token table: assistant-1 (preparers), ivy (reviewers)
  and eli (engineers);
- observation and actuate, to an in-memory record of ``(value, token)`` per case and variable:
  - the adapters remember each requirements record's token, and report a change as
    ``changed outside`` the first time they see it. For Log they read that case's requirements and
    evidence;
  - Aff_S: the systems of record do not afford an ``attest`` with an empty attestation, and observation reports
    that;
  - an absent requirements record is read as none, absent evidence as the empty mapping, and any
    other absent record as the unknown mark, each with token 0;
  - actuate stale-tests the positions and tokens read;
- the two measures;
- the ledger pipeline's stores;
- the versions in force of its entries: ``traceability`` is at ``1`` (``versions``).

The held cases C and x₀ come from the run's initial state. Everything is synthetic.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from types import MappingProxyType
from typing import NamedTuple

from functional import base as ex
from functional import byoo as b
from functional.base import ALLOWED, Event, MoveResult, Permissible, Pos, Read, instant
from functional.model import Binding, Filling, Tier

A_Y = "a_y"
"""The assessment, which the base supplies with the metric part."""
VERSION = {"traceability": "1"}
"""The game's version, in force in every entry the rig makes."""
K = ("requirements", "evidence", "attestation")
"""The domain's variables, held per case."""
K_EXT = {"requirements"}
"""The variables the world changes outside byoo."""


class Req(NamedTuple):
    """A requirement: the least acceptable measured value, and a revision its system of record raises."""

    floor: float
    rev: int


class Ev(NamedTuple):
    """An evidence record: its id, the measured behaviour, and the requirement revision it covers."""

    record: str
    value: float
    rev: int


PARAMS = {"open": set(), "record": {"evidence"}, "submit": set(), "pass": set()}
PARAMS |= {"redirect": set(), "attest": {"attestation"}, "reopen": set()}
"""The actions A, each with its parameters P_a."""
AFFORDED = {None: {"open"}, "analyse": {"record", "submit"}, "review": {"pass", "redirect"}}
AFFORDED |= {"attest": {"attest", "reopen"}, "closed": {"reopen"}}
"""Aff_P by stage, None for no case yet; closed may be re-entered."""
MOVES = {a: Pos(s) for a, s in {"open": "analyse", "record": "analyse", "submit": "review"}.items()}
MOVES |= {
    a: Pos(s) for a, s in {"pass": "attest", "redirect": "analyse", "reopen": "analyse"}.items()
}
MOVES["attest"] = Pos("closed", status="closed")
SCOPE = {"analyse": {"evidence"}, "review": set(), "attest": {"attestation"}, "closed": set()}
"""The write scope of each stage; no stage has an AICC step."""


TRANSITIONS = frozenset(MOVES)
"""The actions that declare a stage transition: the keys of MOVES, the one table τ reads."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """τ_a: each action leads to one stage; attest closes the case."""
    return MOVES[action]


def declared_writes(action: str, p: Mapping[str, object]) -> dict[str, object]:
    """The values a move declares for its writes: Wr(a, p) is the parameter of that name."""
    return {k: p[k] for k in ("evidence", "attestation") if k in p}


def _both(x: ex.Belief) -> tuple[Mapping | None, Mapping] | None:
    req, ev = (x.observation.get((x.case, k)) for k in ("requirements", "evidence"))
    return None if req is None or ev is None else (req.value, ev.value)


def _order(k: object) -> str:
    """A requirement id's place in the order read: its text, or first where that cannot be read."""
    try:
        return str(k)
    except Exception:  # noqa: BLE001  an id whose text cannot be read is still an id
        return ""


def _within(v: object, n: int = 64) -> bool:
    """Whether ``v`` is nested at most ``n`` deep: a fixed bound, never the interpreter's recursion limit."""
    if is_dataclass(v) and not isinstance(v, type):
        v = [getattr(v, f.name) for f in fields(v)]
    elif isinstance(v, Mapping):
        v = [*v.keys(), *v.values()]
    if not isinstance(v, list | tuple | set | frozenset):
        return True
    return n > 0 and all(_within(x, n - 1) for x in v)


def _logged(v: object) -> bool:
    """Whether Log can hash ``v``: it is nested within the bound, has a canonical form and every number in it is
    finite."""
    try:
        if not _within(v):
            return False
        ex._dump(ex.canonical(v))  # Log's own serialisation, so the two cannot drift
    except (TypeError, ValueError, RecursionError):
        return False
    return True


def changed(reqs: Mapping | None, evidence: Mapping) -> tuple[object, ...]:
    """The requirements revised after their evidence was recorded; every one over evidence that is not a mapping."""
    reqs = reqs or {}
    if not isinstance(evidence, Mapping):
        return tuple(sorted(reqs, key=_order))
    return tuple(
        r for r in sorted(reqs, key=_order) if r in evidence and evidence[r].rev < reqs[r].rev
    )


def all_evidenced(x: ex.Belief) -> bool | None:
    """The case has a requirements record and every requirement in it an evidence record; cannot
    be determined unobserved. An absent requirements record is not evidenced."""
    if (rv := _both(x)) is None:
        return None
    return rv[0] is not None and all(r in rv[1] for r in rv[0])


def outdated(x: ex.Belief) -> bool | None:
    """Some requirement of the case changed, outside byoo, after its evidence was recorded."""
    return None if (rv := _both(x)) is None else bool(changed(*rv))


Guards = Mapping[str, tuple[tuple[str, Callable[[ex.Belief], bool | None]], ...]]
GUARDS: Guards = {
    "attest": (("MUST", all_evidenced), ("MUST NOT", outdated)),
    "submit": (("SHOULD", all_evidenced),),
    "reopen": (("MUST", outdated),),
}
"""guard(a): attest needs every requirement evidenced and none outdated; re-entry needs a change."""
K_PHI = {"all_evidenced": {"requirements", "evidence"}, "outdated": {"requirements", "evidence"}}
"""The variables each condition reads (C-K2)."""
MU = {"preparers": {"preparer"}, "reviewers": {"reviewer"}, "engineers": {"engineer"}}
"""μ: the authority's claims to roles."""
GRANTS = frozenset(
    {("preparer", "open", None), ("preparer", "reopen", "*")}
    | {(r, a, "analyse") for r in ("preparer", "engineer") for a in ("record", "submit")}
    | {("reviewer", "pass", "review"), ("reviewer", "redirect", "review")}
    | {("engineer", "attest", "attest"), ("engineer", "reopen", "*")}
    | {("reviewer", A_Y, None), ("engineer", A_Y, None)}
)
"""Γ (C-K1): role, name and stage, None for no case and ``"*"`` for every stage."""
METRICS = ("untraced", "shortfall")
BETA = {"untraced": ("requirements", "evidence"), "shortfall": ("requirements", "evidence")}
"""β_i: each metric's input names, each bound to the variable of its name (C-K3 only)."""
ASSESSMENTS = frozenset({A_Y}) if METRICS else frozenset()
"""The actions the game declares as assessments, whose change is y: those the metric part supplies."""
EPS = (0.0, 0.5)
"""The acceptable ranges ε."""
RULES = {"record": "inform only", "attest": "inform only"}
"""rule (C-K4): both estimates are shown, and neither gates."""
THREE = ("elementwise", "directional", "inform only")
"""The three rule forms (C-K4.3); there is no fourth."""
FORMS = ("elementwise", "inform only")
"""The rule forms this game supports."""
LOG = {"attested": "attestations", "refusal": "case log", "changed outside": "rerun records"}
"""The named kinds, N_P, N_B and N_D, each with its store."""


class Pair(NamedTuple):
    """Measures: each measure's output on x̂ and, for an estimate, on x̃; the reads."""

    now: tuple
    as_if: tuple | None
    reads: Mapping


def _cond(raw: tuple) -> tuple | ex.Ruling:
    """cond_i: a non-negative number read as a real; the unknown mark cannot be determined and a code failure is one,
    each with its reason (C-P2.6, C-B5.10); anything else is malformed (F-B29)."""
    gone = {n: v for n, v in zip(METRICS, raw, strict=True) if ex.unmeasured(v)}
    ok = [isinstance(v, int | float) and not isinstance(v, bool) and v >= 0 for v in raw]
    bad = [("malformed measure output", n) for n, good in zip(METRICS, ok, strict=True) if not good]
    bad = [(ex.unmeasured(gone.get(n)) or k, n) for k, n in bad]
    reasons = {n: v.reason for n, v in gone.items()}
    return ex.refused(bad, reasons=reasons) if bad else tuple(float(v) for v in raw)


def _inputs(values: Mapping) -> tuple:
    """Each metric's input values, by case, for every case in the observation (no position is read)."""
    cases = sorted({c for c, _ in values})
    return tuple({c: {k: values.get((c, k)) for k in BETA[n]} for c in cases} for n in METRICS)


@dataclass(frozen=True)
class Trace:
    """The game; its grants, guards and rules may be varied."""

    grants: frozenset = GRANTS
    guards: Guards = field(default_factory=lambda: GUARDS)
    rules: Mapping[str, str] = field(default_factory=lambda: RULES)

    def __post_init__(self) -> None:
        for form in self.rules.values():
            if form not in THREE:
                raise ValueError(f"C-K4.3: the rule form {form!r} is outside the three: {THREE}")
            if form not in FORMS:
                raise ValueError(f"the rule form {form!r} is not supported; only {FORMS}")

    def reads(self, u: ex.Act, cases: Mapping) -> list[tuple[str, str]]:
        """What observation reads for a move: the variables K_φ and β_i name. Log's reads (C-K6)
        are added by the adapters for each case they report a change to."""
        guards = self.guards.get(u.action, ())
        keys = {(u.case, k) for _, phi in guards for k in K_PHI[phi.__name__]}
        if u.action == A_Y or u.action in self.rules:  # the metrics read every held case
            keys |= {(c, k) for c in cases for k in ("requirements", "evidence")}
        return sorted(keys)

    def intake(self, i: Mapping) -> dict:
        # a spent identity is not decided again
        if (r := ex.earlier(i["held"], i["draft"])) is not None:
            return r
        d, found = i["draft"], []
        if d.action == A_Y:
            found = [("malformed draft", A_Y)] if d.params or d.case is not None else []
        elif d.action not in PARAMS:
            found = [("undeclared action", d.action)]
        elif not set(d.params) <= PARAMS[d.action] or not _logged(d.params):  # Log hashes it
            found = [("malformed draft", d.action)]
        elif d.case not in i["held"].sigma:
            found = [("case not held", d.action)]
        return {
            "move": None if found else d,
            "verdict": ex.refused(found) if found else ALLOWED,
        }

    def role_assignment(self, i: Mapping) -> dict:
        a = i["actor"]  # ρ(α): the union of μ over the claims
        roles = None if a is None else frozenset(r for c in a.claims for r in MU.get(c, ()))
        return {"roles": roles}

    def role_check(self, i: Mapping) -> dict:
        u, roles, positions = i["move"], i["roles"], i["positions"]
        if u is None or roles is None or positions is None:
            return {"verdict": ex.SKIPPED}
        at = None if u.action == A_Y else positions[u.case]
        if ex.granted(self.grants, roles, u.action, at and at.stage):
            return {
                "verdict": ex.Ruling("allowed", reads={"positions": {u.case: at}} if at else {})
            }
        return {"verdict": ex.refused([("not permissible to the role", u.action)])}

    def state_check(self, i: Mapping) -> dict:
        u = i["move"]
        if u is None or i["positions"] is None:
            return {"verdict": ex.SKIPPED}
        if u.action == A_Y:
            return {"verdict": ALLOWED}
        at, found, warn = i["positions"].get(u.case), [], []
        if u.action not in AFFORDED[at and at.stage] or not i["afforded"]:
            found.append(("not afforded", u.action))
        scope = SCOPE[(at or tau(u.action, None, u.params)).stage]
        found += [
            ("not admissible", k) for k in sorted(set(declared_writes(u.action, u.params)) - scope)
        ]
        why, ev = {}, declared_writes(u.action, u.params).get("evidence", {})
        if wrong := _misfit(ev, "the move"):  # a move's value of another shape (C-P1.13)
            found.append(("not admissible", "evidence"))
            why["evidence"] = wrong
        obs = {k: replace(r, value=_seen(k[1], r.value)) for k, r in i["observation"].items()}
        x, guards = ex.Belief(u.case, i["positions"], obs, None), self.guards.get(u.action, ())
        for strength, phi in guards:
            if gone := ex.unknown_reason(obs, u.case, K_PHI[phi.__name__]):
                why[phi.__name__] = gone  # the mark, or a stored value of another shape (C-K2.3)
            v, soft = None if gone else phi(x), strength.startswith("SHOULD")
            if v is None or v == strength.endswith("NOT"):
                kind = (
                    "cannot be determined" if v is None else "not met" if soft else "not admissible"
                )
                (warn if soft else found).append((kind, phi.__name__))
        keys = [(u.case, k) for _, phi in guards for k in sorted(K_PHI[phi.__name__])]
        tokens = {key: r.token if (r := x.observation.get(key)) else 0 for key in keys}
        reads = {"positions": {u.case: at}, "tokens": tokens}  # no condition reads a position
        kw = {"warnings": tuple(warn), "reads": reads, "reasons": why}
        return {"verdict": ex.refused(found, **kw) if found else ex.Ruling("allowed", **kw)}

    def measure_inputs(self, i: Mapping) -> dict:
        u, after = i["move"], i["after"]
        if (
            u is None
            or after.status != "allowed"
            or not (u.action == A_Y or u.action in self.rules)
        ):
            return {"questions": None}
        obs = i["observation"]
        now = {key: _seen(key[1], r.value) for key, r in obs.items()}
        declared = {(u.case, k): v for k, v in declared_writes(u.action, u.params).items()}
        as_if = None if u.action == A_Y else _inputs(now | declared)  # x̃; σ is not read
        reads = {"tokens": {key: r.token for key, r in obs.items()}}
        return {"questions": ex.Questions(_inputs(now), as_if, reads)}

    def metric_evaluation(self, i: Mapping) -> dict:
        raw = i["raw"]
        if raw is None:
            return {"estimate": None, "metrics": None}
        now = _cond(raw.now)
        if raw.as_if is None:
            if isinstance(now, ex.Ruling):
                return {"estimate": None, "metrics": now}
            within = tuple(v <= e for v, e in zip(now, EPS, strict=True))
            return {"estimate": None, "metrics": ex.Assessment(now, within, raw.reads)}
        l_hat = _cond(raw.as_if)
        if isinstance(failed := now if isinstance(now, ex.Ruling) else l_hat, ex.Ruling):
            return {"estimate": failed, "metrics": None}
        delta = tuple(a - b for a, b in zip(l_hat, now, strict=True))
        return {"estimate": ex.Estimated(l_hat, delta, raw.reads), "metrics": None}

    def rule_check(self, i: Mapping) -> dict:
        u, est = i["move"], i["estimate"]
        if u is None:
            return {"verdict": ex.SKIPPED}
        if (form := self.rules.get(u.action)) is None:
            return {"verdict": ALLOWED}
        if isinstance(est, ex.Ruling):
            return {"verdict": ex.informed(est) if form == "inform only" else est}
        if est is None:
            return {"verdict": ex.Ruling("not evaluated", ("an earlier check refused",))}
        if form == "inform only" or (form == "elementwise" and all(d <= 0 for d in est.delta)):
            return {"verdict": ex.Ruling("allowed", reads=est.reads)}
        return {"verdict": ex.refused([("improvement rule broken", u.action)], reads=est.reads)}

    def advance(self, i: Mapping) -> dict:
        d, o, held = i["decision"], i["move_result"], i["held"]
        sigma, y = dict(held.sigma), held.y
        if ex.moved(d, o) or ex.sent(d, o):
            u = d.move
            if u.action == A_Y:
                y = (d.metrics.values, held.n)
            else:
                sigma[u.case] = tau(u.action, held.sigma[u.case], u.params)
        return {"held": ex.advanced(held, d, o, sigma, y)}

    def raise_events(self, i: Mapping) -> dict:
        # a repeat raises its decision event alone
        if (events := ex.repeat_events(i)) is not None:
            return {"events": events}
        d, o, after = i["decision"], i["move_result"], i["held_after"]
        who = (after.n - 1, i["actor"], i["roles"] if i["actor"] else None)
        u = d.move
        case = u.case if u else None
        events = [
            Event(
                "decision",
                case,
                *who,
                {"decision": d, "estimate": i["estimate"]} | ex.move_field(o),
            )
        ]
        if o is not None and o.kind == "applied":
            if u.action == A_Y:
                events.append(Event("measurement", None, *who, {"move_result": o, "y": after.y}))
            else:
                at = after.sigma[case]
                events.append(Event("actuation", case, *who, {"move_result": o, "position": at}))
            if u.action == "attest":  # E_P, with the estimate as its justification
                payload = {"attestation": u.params["attestation"], "estimate": i["estimate"]}
                events.append(Event("attested", case, *who, payload))
        elif isinstance(d, ex.Refusal):
            events.append(Event("refusal", case, *who, {"decision": d, "move_result": o}))
        events += ex.reported(i["reports"], after.n - 1)  # E_D, from W-53
        return {"events": tuple(events)}

    def ledger_rules(self, i: Mapping) -> dict:
        positions, obs, out = i["positions"] or {}, i["observation"] or {}, []
        for e in (e for e in i["events"] if e.kind in LOG):  # T(e)
            if e.kind == "attested":  # Log reads σ before the resolution (C-K5)
                payload = {**e.payload, "from": positions.get(e.case)}
            elif e.kind == "changed outside":  # Log reads ξ̂ (C-K6): what to re-run
                rv = _both(ex.Belief(e.case, positions, obs, None))
                payload = rerun_record(*rv) if rv else {"rerun": ()}
            else:
                payload = dict(e.payload)
            out.append((e, payload, (LOG[e.kind],)))
        return {"payloads": tuple(out)}

    def filling(self) -> Filling:
        """The game's filling: a method per concrete block; C-K4 only through its rule."""
        slots = [s.name for s in b.RESOLUTION.of_tier(Tier.CONCRETE)]
        fills = {name: getattr(self, name.replace(" ", "_")) for name in slots}
        return Filling(b.RESOLUTION, "traceability", fills, (), ("C-K4:binding", "C-K4:condition"))


def untraced(cases: Mapping) -> int:
    """ℓ_1: the requirements, over every case, with no evidence for their current revision."""
    return sum(
        r not in (ev := v["evidence"]) or ev[r].rev < q.rev
        for v in cases.values()
        for r, q in (v["requirements"] or {}).items()
    )


def shortfall(cases: Mapping) -> float:
    """ℓ_2, the margin measure: how far current evidence falls below each floor, summed."""
    return sum(
        max(0.0, q.floor - ev[r].value)
        for v in cases.values()
        for r, q in (v["requirements"] or {}).items()
        if r in (ev := v["evidence"]) and ev[r].rev == q.rev
    )


NO_RECORD = {"requirements": None, "evidence": MappingProxyType({})}
"""What the adapters read where the system of record holds no record, with token 0: no requirements (none, not an
empty record), and no evidence recorded; any other absent record is the unknown mark."""


class _Of(type):
    """A record's shape: a mapping of its entry's shape, its fields of their declared types (a bool is no number), or
    none where the record may be absent (C-K2.3). Each key has a canonical form, so Log can hash it."""

    absent = False

    def __instancecheck__(cls, v: object) -> bool:
        entries = isinstance(v, Mapping) and all(_logged(k) and cls.fits(v[k]) for k in v)
        return entries or (v is None and cls.absent)

    def fits(cls, e: object) -> bool:
        return (
            isinstance(e, cls.entry)
            and len(e) == len(cls.fields)
            and all(isinstance(x, f) and not isinstance(x, bool) for x, f in zip(e, cls.fields))
        )

    def found(cls, v: object) -> str:
        """The shape of ``v`` as found: its type's name, and a mapping's first entry, in key order, that does not fit,
        by its key and its type's name, never a value; the type's name alone where the key cannot be shown. A key
        with no canonical form is named first, by its type alone."""
        if odd := [k for k in v if not _logged(k)] if isinstance(v, Mapping) else []:
            return f"{type(v).__name__} whose key is of type {type(min(odd, key=_order)).__name__}"
        bad = [k for k in v if not cls.fits(v[k])] if isinstance(v, Mapping) else []
        try:
            k = min(bad, key=_order)  # the first in key order
            return f"{type(v).__name__} whose entry {k!r} is of type {type(v[k]).__name__}"
        except Exception:  # noqa: BLE001  no such entry, or a key that cannot be shown: the type's name alone
            return type(v).__name__


NUMBER = (int, float)
SHAPE = {"evidence": _Of("a mapping of Ev", (), {"entry": Ev, "fields": (str, NUMBER, int)})}
SHAPE["requirements"] = _Of(
    "a mapping of Req or none", (), {"entry": Req, "fields": (NUMBER, int), "absent": True}
)
"""X_evidence and X_requirements, the shapes of the stored records the guards and measures read."""


def _misfit(value: object, by: str = "the observation", fact: str = "evidence") -> str | None:
    """Why a record of ``fact`` that ``by`` gives is of another shape than its X, else none (C-K2.3)."""
    shape = None if isinstance(value, SHAPE[fact]) else SHAPE[fact].found(value)
    return shape and f"{by} gives {fact!r} a value of the shape {shape}, not {SHAPE[fact].__name__}"


def _seen(fact: str, value: object) -> object:
    """A stored value as a guard and a measure read it: a record of another shape is the mark, with that
    reason, so the guard or the metric cannot be determined with it (C-K2.3, C-P2.6)."""
    wrong = fact in SHAPE and not isinstance(value, ex.UnknownFact) and _misfit(value, fact=fact)
    return ex.UnknownFact(wrong) if wrong else value


def rerun_record(reqs: object, evidence: object) -> dict[str, object]:
    """Log's re-run record (C-K6): the requirements changed, none where there are none. Over the mark or a record of
    another shape, every requirement it can read, with why which changed cannot be determined (C-K2.3)."""
    if reqs is None or (isinstance(reqs, Mapping) and not reqs):
        return {"rerun": ()}
    seen = (_seen(k, v) for k, v in (("evidence", evidence), ("requirements", reqs)))
    if (gone := next((g for g in seen if isinstance(g, ex.UnknownFact)), None)) is None:
        return {"rerun": changed(reqs, evidence)}
    ids = tuple(sorted(reqs, key=_order)) if isinstance(reqs, Mapping) else ()
    ids = tuple(k for k in ids if _logged(k))  # an id Log cannot hash is left out, with the reason
    return {"rerun": ids, "cannot be determined": gone.reason}


def _unknown(fact: str) -> ex.UnknownFact:
    return ex.UnknownFact(f"an unknown fact: no record of {fact!r}")


def _token(world: Mapping, key: tuple[str, str]) -> int:
    return world.get(key, (None, 0))[1]


def _put(world: dict, key: tuple[str, str], value: object) -> None:
    world[key] = (value, _token(world, key) + 1)  # any change to a record changes its token


TOKENS = {
    "tok-ash": ex.Who("assistant-1", ("preparers",)),
    "tok-ivy": ex.Who("ivy", ("reviewers",)),
    "tok-eli": ex.Who("eli", ("engineers",)),
}
"""The toy authority's fixed token table: an assistant preparer, a reviewer and an engineer."""


@dataclass
class Office:
    """The rig: an authority, adapters, systems of record, measures and stores in memory."""

    versions = VERSION
    """The versions in force its entries carry."""
    trace: Trace = field(default_factory=Trace)
    tokens: Mapping[str, ex.Who] = field(default_factory=lambda: TOKENS)
    measures: tuple[Callable[[Mapping], object], ...] = (untraced, shortfall)
    stores: dict[str, list[ex.Entry]] = field(default_factory=lambda: {s: [] for s in LOG.values()})
    """The ledger slot's stores."""
    seen: dict[tuple[str, str], int] = field(default_factory=dict)
    """The adapters' memory: the token each K_ext record had when they last looked."""

    def identify(self, i: Mapping) -> dict:
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = self.tokens.get(i["credential"])
        verdict = ALLOWED if who else ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": verdict}

    def observation(self, i: Mapping) -> dict:
        u, held, world = i["move"], i["held"], i["world"]
        # no system of record is read (W-13): report it next time
        if u is None or ex.ended(i["after"]):
            return dict.fromkeys(("positions", "observation", "last", "afforded", "reports")) | {
                "status": {}
            }
        ext = {key: t for key, (_, t) in world.items() if key[1] in K_EXT}
        news = sorted(key for key, t in ext.items() if self.seen.get(key, t) != t)
        self.seen |= ext  # a record first seen now is not a change
        reports = tuple(ex.Report("changed outside", c, {k: world[c, k][0]}) for c, k in news)
        keys = {*self.trace.reads(u, held.sigma)}  # with Log's reads for each reported case
        keys |= {(r.case, k) for r in reports for k in ("requirements", "evidence")}
        obs = {
            key: Read(
                *world.get(key, (NO_RECORD.get(key[1], _unknown(key[1])), 0)),
                "requirements",
                held.n,
                "requirement lookup",
                instant(held.n),
            )
            for key in sorted(keys)
        }
        afforded = u.action != "attest" or bool(u.params.get("attestation"))  # no empty rationale
        out = {"positions": dict(held.sigma), "observation": obs, "afforded": afforded}
        return out | {
            "last": None if held.y is None else held.y[1],
            "reports": reports,
            "status": {},
        }

    def oracle_calls(self, i: Mapping) -> dict:
        q = i["questions"]
        if q is None:
            return {"raw": None}

        def ell(inputs: tuple) -> tuple:  # the mark, uncalled, or a code failure (C-P2.6, C-B5.10)
            return tuple(ex.measured(f, v) for f, v in zip(self.measures, inputs, strict=True))

        return {"raw": Pair(ell(q.now), None if q.as_if is None else ell(q.as_if), q.reads)}

    def actuate(self, i: Mapping) -> dict:
        d, held, shock, world = i["decision"], i["held"], i["disturbance"], dict(i["world"])
        for key, value in shock.change.items():  # w: outside change, never overwritten
            _put(world, key, value)
        if not isinstance(d, Permissible):
            return {"move_result": None, "world": world}
        u = d.move
        writes = declared_writes(u.action, u.params)
        moved = any(held.sigma.get(c) != at for c, at in d.reads.get("positions", {}).items())
        stale = moved or any(_token(world, k) != t for k, t in d.reads.get("tokens", {}).items())
        before = held.sigma.get(u.case)
        after = (
            tau(u.action, before, u.params)
            if u.case is not None and u.action in TRANSITIONS
            else None
        )  # the declared transition of an action of a case, none for an action that declares none
        change = ex.declared_change(writes, after, u.action in ASSESSMENTS)
        kind = ex.actuation_state(bool(change), shock.disposition != "receipt", stale)
        if kind != "applied":
            return {"move_result": MoveResult(kind), "world": world}
        for k, value in writes.items():
            _put(world, (u.case, k), value)
        return {"move_result": MoveResult(kind, tuple(sorted(writes))), "world": world}

    def ledger_pipeline(self, i: Mapping) -> dict:
        entries = []
        for e, payload, stores in i["payloads"]:
            entries.append(z := ex.entry(e, payload, versions=VERSION))
            for s in stores:
                self.stores.setdefault(s, []).append(z)
        return {"entries": tuple(entries)}

    def binding(self) -> Binding:
        """The rig's binding of the game's filling."""
        binds = {
            "request": "the agent",
            "disturbance input": "the world and the systems of record",
            "receipt input": "the actuators",
        }
        binds |= {
            "identify": ex.with_actor(self.identify),
            "observation": self.observation,
            "actuate": self.actuate,
        }
        binds |= {"oracle calls": self.oracle_calls, "ledger pipeline": self.ledger_pipeline}
        return Binding(self.trace.filling(), "office", binds)
