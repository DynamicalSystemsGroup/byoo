"""The letter-of-support game, worked on the evaluator: every part and every coupling present.

The game, :class:`Letters`, declares:

- the domain, per case: ``request``, ``draft`` (section names to text; a letter needs purpose,
  evidence and commitment) and ``signature``. None is derived; X_k is not declared beyond that,
  and no block checks a value's type. K_ext = {request}; Υ_D: no transition clears a request. DW is
  Wr below, each write to one case's variable, with no consistency scope beyond it and no
  refused-confirm status;
- the stages: intake, drafting, signing and sent, S₀ = {intake}; none has an AICC step. Θ = {open,
  closed}, and a position's status is open unless the action says closed. ``open``, the start
  action, moves a held case from ∅ into intake;
- the actions, with P_a, then Aff_P, then τ, then Wr (each from the parameter of its name). Intake
  checks the parameter names only:
  - ``open`` (request), at ∅: to intake, writes ``request``;
  - ``submit``, at intake: to drafting;
  - ``write`` (draft) and ``finish``, at drafting: write goes to drafting and writes ``draft``;
    finish goes to signing;
  - ``sign`` (signature), ``return`` and ``send``, at signing:
    - sign goes to signing and writes ``signature``;
    - return goes to drafting;
    - send goes to (sent, closed);
- the write scopes: intake {request}, drafting {draft}, signing {signature}, sent ∅;
- the guards:
  - ``finish`` MUST ``has_draft``, that the draft, as read, is not empty (C-K2);
  - ``send`` MUST ``measured_complete``, that y's last missing parts are zero (C-K4's condition
    read). It also reads idx(y), which actuate stale-tests. The component covers every requested
    letter, so one case's gate would need a component of its own (spec 2.3);
- the roles requester, drafter and signer, with μ mapping the claims requesters, drafters and
  signers to them. The grants name a stage (C-K1):
  - requester: open at ∅, submit at intake;
  - drafter: write and finish at drafting;
  - signer: sign, return and send at signing;
  - ``a_y``: the drafter at every stage, and the signer at ∅, which the assessment reads;
- the metrics, each cond_i reading a non-negative count as a real (anything else is malformed):
  - missing parts: sections not drafted and letters not signed, over cases with a request. β binds
    request, draft and signature (C-K3);
  - stages to go: 4 at ∅, then 3, 2, 1 and 0 at sent, summed over held cases. β binds σ (C-K4's
    binding);
- the acceptable ranges, rules and weights: ε = (0, 0). Rules (C-K4): directional on ``write`` with
  ν = (1, 1), elementwise on ``finish``, inform only on ``sign``;
- E_P: ``stage entered``, raised when an actuation changes the case's stage;
- E_D: ``draft written``, raised by an actuated write of ``draft`` (by ``write``) and logged to the
  case log. An outside change the adapters reported would raise one event, but they report none;
- E_B, as spec 2.4 lists them: refusals, decisions, actuations and the assessment. Raise
  events here raises decision, actuation, assessment and refusal events. Each check's verdict and
  reads travel in the decision's payload d, and no separate check event is raised;
- the ledger, with three named kinds:
  - decision (N_B), with its move and estimate, to the justifications store;
  - stage entered (N_P; Log reads σ, C-K5), to the case log;
  - draft written (N_D; Log reads the request from the observation, C-K6), to the case log;
- couplings: all of them, C-K1 to C-K6, with C-K4's rule, binding and condition read.

The rig, :class:`Office`, binds:

- request, to the agent, the disturbance input, to the world and the systems of record, and the receipt input, to the actuators;
- identify, to a toy authority over a fixed token table: rae (requesters), dov (drafters) and sol
  (signers);
- observation and actuate, to an in-memory record of ``(value, token)`` per case and variable:
  - observation reads what K_φ, β and Log name: for ``a_y`` and the rules' actions, every held case's
    variables;
  - Aff_S: the systems of record do not afford an ``open`` with an empty request, and observation reports that;
  - the adapters report no outside change;
  - actuate stale-tests the positions, tokens and assessment index read;
- the two measures;
- the ledger pipeline's stores;
- no versions in force: its entries carry none.

The held cases C and x₀ come from the run's initial state. Everything is synthetic.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import NamedTuple

from functional import base as ex
from functional import byoo as b
from functional.base import (
    ALLOWED,
    Event,
    HeldState,
    MoveResult,
    Permissible,
    Pos,
    Read,
    instant,
)
from functional.model import Binding, Filling, Tier

A_Y = "a_y"
"""The assessment, which the base supplies with the metric part."""
K = ("request", "draft", "signature")
"""The domain's variables, held per case; none is derived."""
K_EXT = {"request"}
"""The variables the world changes outside byoo."""
SECTIONS = ("purpose", "evidence", "commitment")
"""The sections a letter needs."""
PARAMS = {"open": {"request"}, "submit": set(), "write": {"draft"}, "finish": set()}
PARAMS |= {"sign": {"signature"}, "return": set(), "send": set()}
"""The actions A, each with its parameters P_a."""
AFFORDED = {None: {"open"}, "intake": {"submit"}, "drafting": {"write", "finish"}}
AFFORDED |= {"signing": {"sign", "return", "send"}, "sent": set()}
"""Aff_P by stage, None for no case yet: open starts a case in intake, the entry stage."""
MOVES = {
    a: Pos(s) for a, s in {"open": "intake", "submit": "drafting", "write": "drafting"}.items()
}
MOVES |= {
    a: Pos(s) for a, s in {"finish": "signing", "sign": "signing", "return": "drafting"}.items()
}
MOVES["send"] = Pos("sent", status="closed")
SCOPE = {"intake": {"request"}, "drafting": {"draft"}, "signing": {"signature"}, "sent": set()}
"""The write scope of each stage; no stage has an AICC step."""
WRITES = {"open": "request", "write": "draft", "sign": "signature"}
"""Wr(a, p): the variable an action writes, from its parameter of that name."""


TRANSITIONS = frozenset(MOVES)
"""The actions that declare a stage transition: the keys of MOVES, the one table τ reads."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """τ_a: each action leads to one stage, wherever it starts; send closes the case."""
    return MOVES[action]


def declared_writes(action: str, p: Mapping[str, object]) -> dict[str, object]:
    """The values a move declares for its writes."""
    k = WRITES.get(action)
    return {k: p[k]} if k in p else {}


def upsilon(before: Mapping, after: Mapping) -> bool:
    """Υ_D, on two worlds of ``(value, token)`` records: no transition clears a request."""
    made = [key for key, (v, _) in before.items() if key[1] == "request" and v]
    return all(after.get(key, ("", 0))[0] for key in made)


def has_draft(x: ex.Belief) -> bool | None:
    """The case's draft is not empty; cannot be determined if it was not read."""
    r = x.observation.get((x.case, "draft"))
    return None if r is None else bool(r.value)


def drafted(p: Mapping[str, object]) -> bool:
    """X_write: a draft, where given, maps each section's name to its text, so its sections can be named."""
    return "draft" not in p or ex.keyed(p["draft"])


def measured_complete(x: ex.Belief) -> bool | None:
    """The last measured missing parts, over every requested letter, are zero; cannot be
    determined before an assessment."""
    return None if x.measured is None else x.measured[0][0] == 0


GUARDS = {"finish": (("MUST", has_draft),), "send": (("MUST", measured_complete),)}
"""guard(a): pairs of a strength and a condition."""
K_PHI = {"has_draft": {"draft"}, "measured_complete": set()}
"""The variables each condition reads (C-K2)."""
READS_Y = {"measured_complete"}
"""The conditions that read the values in y (C-K4's condition read)."""
MU = {"requesters": {"requester"}, "drafters": {"drafter"}, "signers": {"signer"}}
"""μ: the authority's claims to roles."""
GRANTS = frozenset(
    {("requester", "open", None), ("requester", "submit", "intake")}
    | {("drafter", "write", "drafting"), ("drafter", "finish", "drafting")}
    | {("signer", a, "signing") for a in ("sign", "return", "send")}
    | {("drafter", A_Y, "*"), ("signer", A_Y, None)}
)
"""Γ (C-K1): role, name and stage, None for no case and ``"*"`` for every stage."""
METRICS = ("missing parts", "stages to go")
BETA = {"missing parts": ("request", "draft", "signature"), "stages to go": ("σ",)}
"""β_i: each metric's input names, each bound to the variable of its name or to σ (C-K3, C-K4)."""
ASSESSMENTS = frozenset({A_Y}) if METRICS else frozenset()
"""The actions the game declares as assessments, whose change is y: those the metric part supplies."""
EPS = (0.0, 0.0)
"""The acceptable ranges ε."""
RULES = {"write": "directional", "finish": "elementwise", "sign": "inform only"}
"""rule (C-K4): a write may not raise the weighted metric, nor finish any metric; a signature's
estimate is only shown."""
NU = (1.0, 1.0)
"""The directional rule's weights ν, by default."""
FORMS = ("elementwise", "directional", "inform only")
"""The rule forms built: three of the four forms C-P3.5 names and C-K4.3 allows; the fourth is not built."""
LOG = {"decision": "justifications", "stage entered": "case log", "draft written": "case log"}
"""The named kinds, N_B, N_P and N_D, each with its store."""


class Raw(NamedTuple):
    """Measures: each measure's output on x̂ and, for an estimate, on x̃; the reads."""

    now: tuple
    as_if: tuple | None
    reads: Mapping


def _cond(raw: tuple) -> tuple | ex.Ruling:
    """cond_i: a count read as a real; the unknown mark cannot be determined and a code failure is one, each with its
    reason (C-P2.6, C-B5.10); anything else is malformed (F-B29)."""
    gone = {n: v for n, v in zip(METRICS, raw, strict=True) if ex.unmeasured(v)}
    ok = [isinstance(v, int | float) and not isinstance(v, bool) and v >= 0 for v in raw]
    bad = [("malformed measure output", n) for n, good in zip(METRICS, ok, strict=True) if not good]
    bad = [(ex.unmeasured(gone.get(n)) or k, n) for k, n in bad]
    reasons = {n: v.reason for n, v in gone.items()}
    return ex.refused(bad, reasons=reasons) if bad else tuple(float(v) for v in raw)


def _inputs(positions: Mapping, values: Mapping) -> tuple:
    """Each metric's input values, by case, from the positions and the readings."""

    def one(c: str, k: str) -> object:
        return positions[c] if k == "σ" else values.get((c, k))

    return tuple({c: {k: one(c, k) for k in BETA[name]} for c in positions} for name in METRICS)


@dataclass(frozen=True)
class Letters:
    """The game: every part and coupling; its grants and rules may be varied."""

    grants: frozenset = GRANTS
    rules: Mapping[str, str] = field(default_factory=lambda: RULES)
    nu: tuple[float, ...] = NU

    def __post_init__(self) -> None:
        for form in self.rules.values():
            if form not in FORMS:
                raise ValueError(f"C-K4.3: the rule form {form!r} is not built, only {FORMS}")

    def reads(self, u: ex.Act, cases: Mapping) -> list[tuple[str, str]]:
        """The variables observation reads for a move: those K_φ, β_i and Log name."""
        keys = {(u.case, k) for _, phi in GUARDS.get(u.action, ()) for k in K_PHI[phi.__name__]}
        if u.action == A_Y or u.action in self.rules:  # the metrics read every held case
            keys |= {(c, k) for c in cases for k in K}
        if u.action == "write":  # Log reads the request of a written draft (C-K6)
            keys.add((u.case, "request"))
        return sorted(keys)

    def intake(self, i: Mapping) -> dict:
        # a spent identity is not decided again
        if (r := ex.earlier(i["held"], i["draft"], logs=True)) is not None:
            return r
        d, found = i["draft"], []
        if d.action == A_Y:
            found = [("malformed draft", A_Y)] if d.params or d.case is not None else []
        elif d.action not in PARAMS:
            found = [("undeclared action", d.action)]
        elif not set(d.params) <= PARAMS[d.action] or not drafted(d.params):
            found = [("malformed draft", d.action)]
        elif d.case not in i["held"].sigma:
            found = [("case not held", d.action)]
        verdict = ex.refused(found) if found else ALLOWED
        return {"move": None if found else d, "verdict": verdict}

    def role_assignment(self, i: Mapping) -> dict:
        a = i["actor"]  # ρ(α): the union of μ over the claims
        roles = None if a is None else frozenset(r for c in a.claims for r in MU.get(c, ()))
        return {"roles": roles}

    def role_check(self, i: Mapping) -> dict:
        u, roles, positions = i["move"], i["roles"], i["positions"]
        if u is None or roles is None or positions is None:
            return {"verdict": ex.SKIPPED}
        at = None if u.action == A_Y else positions[u.case]  # the assessment reads ∅
        if ex.granted(self.grants, roles, u.action, at and at.stage):
            return {
                "verdict": ex.Ruling("allowed", reads={"positions": {u.case: at}} if at else {})
            }
        return {"verdict": ex.refused([("not permissible to the role", u.action)])}

    def state_check(self, i: Mapping) -> dict:
        u = i["move"]
        if u is None or i["positions"] is None:
            return {"verdict": ex.SKIPPED}
        if u.action == A_Y:  # a_y is in U_P^1 always
            return {"verdict": ALLOWED}
        at, found, warn = i["positions"].get(u.case), [], []
        if u.action not in AFFORDED[at and at.stage] or not i["afforded"]:
            found.append(("not afforded", u.action))
        scope = SCOPE[(at or tau(u.action, None, u.params)).stage]
        found += [
            ("not admissible", k) for k in sorted(set(declared_writes(u.action, u.params)) - scope)
        ]
        x = ex.Belief(u.case, i["positions"], i.get("observation", {}), i.get("last"))
        guards = GUARDS.get(u.action, ())
        for strength, phi in guards:
            v, soft = phi(x), strength.startswith("SHOULD")
            if v is None or v == strength.endswith("NOT"):
                kind = "not met" if soft else "not admissible"
                kind = "cannot be determined" if v is None else kind
                (warn if soft else found).append((kind, phi.__name__))
        keys = [(u.case, k) for _, phi in guards for k in sorted(K_PHI[phi.__name__])]
        tokens = {key: r.token if (r := x.observation.get(key)) else 0 for key in keys}
        reads = {"positions": x.positions, "tokens": tokens}
        if any(phi.__name__ in READS_Y for _, phi in guards):
            reads["index"] = {"y": None if x.measured is None else x.measured[1]}
        kw = {"warnings": tuple(warn), "reads": reads}
        return {"verdict": ex.refused(found, **kw) if found else ex.Ruling("allowed", **kw)}

    def measure_inputs(self, i: Mapping) -> dict:
        u, after, positions = i["move"], i["after"], i["positions"]
        if (
            u is None
            or after.status != "allowed"
            or not (u.action == A_Y or u.action in self.rules)
        ):
            return {"questions": None}  # stage 5 runs only for a rule's action and the assessment
        obs, keys = i["observation"], [(c, k) for c in positions for k in K]
        tokens = {key: r.token if (r := obs.get(key)) else 0 for key in keys}
        now = {key: r.value for key, r in obs.items()}
        as_if = None
        if u.action != A_Y:  # x̃: the declared write values, and the case moved by τ_a
            moved = {**positions, u.case: tau(u.action, positions[u.case], u.params)}
            declared = {(u.case, k): v for k, v in declared_writes(u.action, u.params).items()}
            as_if = _inputs(moved, now | declared)
        reads = {"positions": dict(positions), "tokens": tokens}
        return {"questions": ex.Questions(_inputs(positions, now), as_if, reads)}

    def metric_evaluation(self, i: Mapping) -> dict:
        raw = i["raw"]
        if raw is None:
            return {"estimate": None, "metrics": None}
        now = _cond(raw.now)
        if raw.as_if is None:  # the assessment: L(x̂), or the refusal, on metrics
            if isinstance(now, ex.Ruling):
                return {"estimate": None, "metrics": now}
            within = tuple(v <= e for v, e in zip(now, EPS, strict=True))
            return {"estimate": None, "metrics": ex.Assessment(now, within, raw.reads)}
        l_hat = _cond(raw.as_if)
        if isinstance(failed := now if isinstance(now, ex.Ruling) else l_hat, ex.Ruling):
            return {"estimate": failed, "metrics": None}  # the refusal, on estimate
        delta = tuple(a - b for a, b in zip(l_hat, now, strict=True))
        return {"estimate": ex.Estimated(l_hat, delta, raw.reads), "metrics": None}

    def rule_check(self, i: Mapping) -> dict:
        u, est = i["move"], i["estimate"]
        if u is None:
            return {"verdict": ex.SKIPPED}
        if (form := self.rules.get(u.action)) is None:
            return {"verdict": ALLOWED}
        if isinstance(est, ex.Ruling):  # a malformed measure output: the rule check's own refusal
            return {"verdict": ex.informed(est) if form == "inform only" else est}
        if est is None:  # the state check refused, so no estimate was computed (W-24)
            return {"verdict": ex.Ruling("not evaluated", ("an earlier check refused",))}
        if form == "elementwise":
            holds = all(d <= 0 for d in est.delta)
        elif form == "directional":
            holds = sum(n * d for n, d in zip(self.nu, est.delta, strict=True)) <= 0
        else:
            assert form == "inform only", form  # __post_init__ refuses any other form (C-K4.3)
            holds = True  # inform only: always, with the estimate shown
        if holds:
            return {"verdict": ex.Ruling("allowed", reads=est.reads)}
        return {"verdict": ex.refused([("improvement rule broken", u.action)], reads=est.reads)}

    def advance(self, i: Mapping) -> dict:
        d, o, held = i["decision"], i["move_result"], i["held"]
        sigma, y = dict(held.sigma), held.y
        if ex.moved(d, o) or ex.sent(d, o):
            u = d.move
            if u.action == A_Y:
                y = (d.metrics.values, held.n)  # y⁺ = (L(x̂), n), L(x̂) from d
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
        if o is not None and o.kind == "applied" and u.action == A_Y:
            events.append(Event("measurement", None, *who, {"move_result": o, "y": after.y}))
        elif o is not None and o.kind == "applied":
            now = after.sigma[case]
            events.append(Event("actuation", case, *who, {"move_result": o, "position": now}))
            if (d.reads["positions"][case] or Pos("")).stage != now.stage:
                events.append(Event("stage entered", case, *who, {"stage": now.stage}))  # E_P
            if "draft" in o.written:  # E_D
                sections = tuple(sorted(u.params["draft"]))
                events.append(Event("draft written", case, *who, {"sections": sections}))
        elif isinstance(d, ex.Refusal):
            events.append(Event("refusal", case, *who, {"decision": d, "move_result": o}))
        events += ex.reported(i["reports"], after.n - 1)  # E_D, from W-53
        return {"events": tuple(events)}

    def ledger_rules(self, i: Mapping) -> dict:
        positions, obs, out = i["positions"] or {}, i["observation"] or {}, []
        for e in (e for e in i["events"] if e.kind in LOG):  # T(e)
            if e.kind == "decision":  # with the estimate, as the justification (10:28)
                payload = {"move": e.payload["decision"].move}
                payload["estimate"] = e.payload["estimate"]
            elif e.kind == "stage entered":  # Log reads σ (C-K5)
                payload = {"stage": e.payload["stage"], "from": positions.get(e.case)}
            else:  # Log reads ξ̂ (C-K6)
                r = obs.get((e.case, "request"))
                payload = {**e.payload, "request": r and r.value}
            out.append((e, payload, (LOG[e.kind],)))
        return {"payloads": tuple(out)}

    def filling(self) -> Filling:
        """The game's filling of byoo's resolution: a method per concrete block, nothing null."""
        slots = [s.name for s in b.RESOLUTION.of_tier(Tier.CONCRETE)]
        fills = {name: getattr(self, name.replace(" ", "_")) for name in slots}
        return Filling(b.RESOLUTION, "letters of support", fills)


def missing_parts(cases: Mapping) -> int:
    """ℓ_1: the sections not drafted and the letters not signed, over the requested letters."""
    return sum(
        sum(s not in (v["draft"] or {}) for s in SECTIONS) + (not v["signature"])
        for v in cases.values()
        if v["request"]
    )


TO_GO = {None: 4, "intake": 3, "drafting": 2, "signing": 1, "sent": 0}


def stages_to_go(cases: Mapping) -> int:
    """ℓ_2: the stages each held case has still to pass, an unstarted one included."""
    return sum(TO_GO[v["σ"] and v["σ"].stage] for v in cases.values())


def _token(world: Mapping, key: tuple[str, str]) -> int:
    return world.get(key, (None, 0))[1]


def _put(world: dict, key: tuple[str, str], value: object) -> None:
    world[key] = (value, _token(world, key) + 1)  # any change to a record changes its token


def _stale(reads: Mapping, held: HeldState, world: Mapping) -> bool:
    """A position, token or assessment index read has changed (spec 4.9, DEP-11)."""
    index = None if held.y is None else held.y[1]
    return (
        any(held.sigma.get(c) != at for c, at in reads.get("positions", {}).items())
        or any(_token(world, k) != t for k, t in reads.get("tokens", {}).items())
        or any(index != v for v in reads.get("index", {}).values())
    )


TOKENS = {
    "tok-rae": ex.Who("rae", ("requesters",)),
    "tok-dov": ex.Who("dov", ("drafters",)),
    "tok-sol": ex.Who("sol", ("signers",)),
}
"""The toy authority's fixed token table."""


@dataclass
class Office:
    """The rig: an authority, adapters, systems of record, measures and stores in memory."""

    letters: Letters = field(default_factory=Letters)
    tokens: Mapping[str, ex.Who] = field(default_factory=lambda: TOKENS)
    measures: tuple[Callable[[Mapping], object], ...] = (missing_parts, stages_to_go)
    stores: dict[str, list[ex.Entry]] = field(default_factory=lambda: {s: [] for s in LOG.values()})
    """The ledger slot's stores."""

    def identify(self, i: Mapping) -> dict:
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = self.tokens.get(i["credential"])
        verdict = ALLOWED if who else ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": verdict}

    def observation(self, i: Mapping) -> dict:
        u, held, world = i["move"], i["held"], i["world"]
        if u is None or ex.ended(i["after"]):
            return dict.fromkeys(("positions", "observation", "last", "afforded", "reports")) | {
                "status": {}
            }
        keys = self.letters.reads(u, held.sigma)
        obs = {
            key: Read(*world[key], "letters", held.n, "letter register", instant(held.n))
            for key in keys
            if key in world
        }
        afforded = u.action != "open" or bool(u.params.get("request"))  # Aff_S: no empty request
        out = {"positions": dict(held.sigma), "observation": obs, "afforded": afforded}
        out |= {
            "reports": (),
            "status": ex.status_of(held),
        }  # the adapters report no outside change
        return out | {"last": held.y}  # idx(y) and, under C-K4's condition read, y's values

    def oracle_calls(self, i: Mapping) -> dict:
        q = i["questions"]
        if q is None:
            return {"raw": None}

        def ell(inputs: tuple) -> tuple:
            return tuple(ex.measured(f, v) for f, v in zip(self.measures, inputs, strict=True))

        return {"raw": Raw(ell(q.now), None if q.as_if is None else ell(q.as_if), q.reads)}

    def actuate(self, i: Mapping) -> dict:
        d, held, shock, world = i["decision"], i["held"], i["disturbance"], dict(i["world"])
        for key, value in shock.change.items():  # w: outside change, which byoo never overwrites
            _put(world, key, value)
        if not isinstance(d, Permissible):
            return {"move_result": None, "world": world}
        u = d.move
        writes = declared_writes(u.action, u.params)
        stale = _stale(d.reads, held, world)  # decide merged the metrics' reads into d's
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
            entries.append(z := ex.entry(e, payload))  # z_e = (Env(e), Log's payload)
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
        return Binding(self.letters.filling(), "office", binds)
