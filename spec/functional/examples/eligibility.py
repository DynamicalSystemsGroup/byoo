"""A catalogue game, eligibility amendment, worked on the evaluator: an empty roles slot and no ledger.

The game, :class:`Eligibility`, declares:

- the domain, per amendment case, with the value sets X_k:
  - ``draft``, in X_draft: a mapping with integer ``min_age`` and ``max_income`` and a tuple of
    ``intended`` applicants;
  - ``released``: the released rule version, of the same form;
  - ``cases``: a fixed mapping of applicants to their facts, age and income;
  - ``changed``, derived (K^der, with in = {draft, released, cases}): the set of applicants whose
    eligibility differs under the draft and the released version. The systems of record compute it behind
    actuate, and no action writes it.

  K_ext = ∅; Υ_D undeclared. DW is Wr below, each write to one case's variable, with no
  consistency scope beyond it and no refused-confirm status;
- the stages: amend, review and released, S₀ = {amend}; none has an AICC step. Θ = {open, approved,
  closed}, and a position's status is open unless the action says otherwise. ``amend``, the start
  action, moves a held case from ∅ into amend;
- the actions, with P_a, then Aff_P by stage and status, then τ, then Wr. Intake checks the
  parameter names, and that a draft is in X_draft:
  - ``amend`` (draft, in X_draft), at ∅ and (amend, open): to amend, writes ``draft``;
  - ``submit``, at (amend, open): to review;
  - ``review`` (verdict), at (review, open) and (review, approved): ``pass`` goes to
    (review, approved), and any other verdict to amend;
  - ``release``, at (review, approved): to (released, closed). It writes ``released``: δ sets it
    to the draft's value;
- the write scopes: amend {draft}, review {released}, released ∅;
- the guards:
  - ``submit`` SHOULD ``changes_something``, that the ``changed`` reading is not empty (C-K2);
  - ``release`` MUST ``within_acceptable_range``, that y's last metric is within ε (C-K4's condition read,
    the ruling of 12:29). It also reads idx(y);
- the role part, present with an empty roles slot (Δ-2):
  - μ maps no claim, so every verified actor holds the one role none;
  - Γ grants none every action and ``a_y`` at every stage, so anyone verified may measure;
  - Γ reads roles, names and stages, never the actor. An author may therefore review their own
    amendment: a bad game that runs;
- one metric, unexpected changes: over held cases with a draft, the changed results the draft does not
  list as intended, found by replaying the case set through the calculation under the draft and
  under the released version. β binds draft, released and cases (C-K3); no metric reads σ. cond
  reads a non-negative count as a real;
- the acceptable range and rules: ε = (0). An elementwise rule on ``amend`` (C-K4), so an amendment that
  raises the metric is refused; there is no ν. Constructing the game with a rule of any form but
  elementwise or inform only raises an error;
- E_P: ``stage entered``, raised when an actuation changes the case's stage. E_D: no kind is declared,
  and no write raises one. An outside change the adapters reported would raise one event, but K_ext
  is empty and they report none;
- E_B, as spec 2.4 lists them: refusals, decisions, actuations and the assessment. Raise
  events here raises decision, actuation, assessment and refusal events. Each check's verdict and
  reads travel in the decision's payload d, and no separate check event is raised;
- no ledger part: ledger rules and the ledger pipeline are dropped (spec 4.8);
- couplings: C-K1 (the empty roles slot's Γ), C-K2, C-K3, and C-K4's rule and condition read. C-K4's
  binding is null, so W-25 leaves the resolution (spec 3). C-K5 and C-K6 go with the ledger part.

The rig, :class:`Board`, binds:

- request, to the agent, the disturbance input, to the world and the systems of record, and the receipt input, to the actuators;
- identify, to a toy authority over a fixed token table: ivy, with the claim ``eligibility staff``, and
  oto, with none;
- observation and actuate, to an in-memory record of ``(value, token)`` per case and variable:
  - the systems of record recompute ``changed`` behind actuate;
  - observation reads what K_φ and β name: for ``a_y`` and ``amend``, every held case. An absent record of
    ``draft`` or ``released`` reads as none (no draft, no released version), of ``cases`` as the empty mapping (no
    applicants), and of any other variable as the unknown mark, each with token 0;
  - Aff_S: the systems of record do not afford an ``amend`` without a draft, and observation reports that;
  - actuate stale-tests the positions, tokens and assessment index read;
- the measure;
- the versions in force of its entries: ``eligibility amendment`` is at ``1`` (``versions``).

x₀ (:func:`initial`) holds one amendment case, not yet started: four synthetic applicants, V1 released
and no draft.

Release's δ reads the draft, which is outside Wr(release), and no check of release reads it, so the
stale test does not cover the value δ applies (spec 1.4). The rig assumes the draft is
unchanged between the checks and actuation: K_ext is empty, and amend is not afforded at review.
Everything is synthetic.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import ClassVar, NamedTuple

from functional import base as ex
from functional import byoo as b
from functional.base import ALLOWED, Event, HeldState, MoveResult, Permissible, Pos, Read, instant
from functional.model import Binding, Filling, Tier

VERSION = "1"
"""The game's version, in force in every entry the rig makes."""
A_Y = "a_y"
"""The assessment, which the base supplies with the metric part."""
K = ("draft", "released", "cases", "changed")
"""The domain's variables, held per amendment case."""
K_DER = {"changed": {"draft", "released", "cases"}}
"""The derived variables and their inputs, computed by the systems of record and never written."""
K_EXT: frozenset[str] = frozenset()
"""Nothing changes outside byoo: the case set is fixed."""
PARAMS = {"amend": {"draft"}, "submit": set(), "review": {"verdict"}, "release": set()}
"""The actions A, each with its parameters P_a."""
AFFORDED = {None: {"amend"}, ("amend", "open"): {"amend", "submit"}, ("review", "open"): {"review"}}
AFFORDED |= {("review", "approved"): {"review", "release"}, ("released", "closed"): set()}
"""Aff_P by stage and status, None for no case yet: amend starts a case in amend, the entry stage."""
SCOPE = {"amend": {"draft"}, "review": {"released"}, "released": set()}
"""The write scope of each stage; no stage has an AICC step."""
WR = {"amend": {"draft"}, "release": {"released"}}
"""Wr(a, p): amend writes the draft it declares; release marks the draft released, by δ."""
MOVES = {"amend": Pos("amend"), "submit": Pos("review")}
MOVES |= {"review": Pos("amend"), "release": Pos("released", status="closed")}
"""A review sent back leads to amend; a passed one is approved at review, which τ decides by the verdict."""


TRANSITIONS = frozenset(MOVES)
"""The actions that declare a stage transition: the keys of MOVES, the one table τ reads."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """τ_a: a passed review approves the amendment for release, a failed one sends it back."""
    if action == "review" and p.get("verdict") == "pass":
        return Pos("review", status="approved")
    return MOVES[action]


def declared(action: str, p: Mapping[str, object]) -> dict[str, object]:
    """The values a move declares for its writes: release declares none, its value is δ's."""
    return {"draft": p["draft"]} if action == "amend" and "draft" in p else {}


def in_x_draft(v: object) -> bool:
    """X_draft: a mapping with integer ``min_age`` and ``max_income`` and a tuple of ``intended``."""
    if not isinstance(v, Mapping):
        return False
    limits = [v.get(k) for k in ("min_age", "max_income")]
    return all(type(n) is int for n in limits) and isinstance(v.get("intended"), tuple)


def eligible(rules: Mapping, facts: Mapping) -> bool:
    """The deterministic calculation: an applicant's eligibility under a rule version."""
    return facts["age"] >= rules["min_age"] and facts["income"] <= rules["max_income"]


def changed(draft: Mapping | None, released: Mapping | None, cases: Mapping | None) -> frozenset:
    """The applicants whose result differs under the draft and the released version."""
    if not (draft and released and cases):
        return frozenset()
    return frozenset(a for a, f in cases.items() if eligible(draft, f) != eligible(released, f))


def unexpected_changes(by_case: Mapping) -> int:
    """ℓ: over the held cases, the changed results each draft does not declare it intends."""
    return sum(
        len(changed(v["draft"], v["released"], v["cases"]) - set(v["draft"]["intended"]))
        for v in by_case.values()
        if v["draft"]
    )


def changes_something(x: ex.Belief) -> bool | None:
    """The amendment changes some result; cannot be determined if ``changed`` was not read."""
    r = x.observation.get((x.case, "changed"))
    return None if r is None else bool(r.value)


def within_acceptable_range(x: ex.Belief) -> bool | None:
    """The last measured unexpected changes are within ε; cannot be determined before one."""
    return None if x.measured is None else x.measured[0][0] <= EPS[0]


GUARDS = {
    "submit": (("SHOULD", changes_something),),
    "release": (("MUST", within_acceptable_range),),
}
"""guard(a): pairs of a strength and a condition."""
K_PHI = {"changes_something": {"changed"}, "within_acceptable_range": set()}
"""The variables each condition reads (C-K2)."""
READS_Y = {"within_acceptable_range"}
"""The conditions that read the values in y (C-K4's condition read)."""
GRANTS = frozenset(("none", name, "*") for name in (*PARAMS, A_Y))
"""Γ under the empty roles slot: none, granted every name at every stage (spec 2.5)."""
METRIC = "unexpected changes"
BETA = ("draft", "released", "cases")
"""β: the metric's input names, each bound to the variable of its name (C-K3); none to σ."""
ASSESSMENTS = frozenset({A_Y}) if METRIC else frozenset()
"""The actions the game declares as assessments, whose change is y: those the metric part supplies."""
EPS = (0.0,)
"""The acceptable range ε."""
RULES = {"amend": "elementwise"}
"""rule (C-K4): no amendment may raise the metric."""
FORMS = {"elementwise", "inform only"}
"""The rule forms this game supports."""


class Raw(NamedTuple):
    """Measures: the measure's output on x̂ and, for an estimate, on x̃; the reads."""

    now: tuple
    as_if: tuple | None
    reads: Mapping


def _cond(raw: tuple) -> tuple | ex.Ruling:
    """cond: a count read as a real; over the unknown mark the metric cannot be determined, and a code failure is
    one, each with its reason (C-P2.6, C-B5.10); anything else is malformed (F-B29)."""
    if kind := ex.unmeasured(v := raw[0]):  # the mark, or a code failure (C-B5.10)
        return ex.refused([(kind, METRIC)], reasons={METRIC: v.reason})
    if all(isinstance(v, int | float) and not isinstance(v, bool) and v >= 0 for v in raw):
        return tuple(float(v) for v in raw)
    return ex.refused([("malformed measure output", METRIC)])


@dataclass(frozen=True)
class Eligibility:
    """The game: ledger null, the roles slot empty; its rules may be varied."""

    rules: Mapping[str, str] = field(default_factory=lambda: RULES)

    def __post_init__(self) -> None:
        if unsupported := sorted(set(self.rules.values()) - FORMS):
            raise ValueError(f"rule forms {unsupported} are not supported; only {sorted(FORMS)}")

    def intake(self, i: Mapping) -> dict:
        # a spent identity is not decided again
        if (r := ex.earlier(i["held"], i["draft"])) is not None:
            return r
        d, found = i["draft"], []
        if d.action == A_Y:
            found = [("malformed draft", A_Y)] if d.params or d.case is not None else []
        elif d.action not in PARAMS:
            found = [("undeclared action", d.action)]
        elif not set(d.params) <= PARAMS[d.action] or not ex.holds(
            in_x_draft, d.params.get("draft", V1)
        ):
            found = [("malformed draft", d.action)]  # or a draft value outside X_draft
        elif d.case not in i["held"].sigma:
            found = [("case not held", d.action)]
        return {
            "move": None if found else d,
            "verdict": ex.refused(found) if found else ALLOWED,
        }

    def role_assignment(self, i: Mapping) -> dict:
        """ρ(α) under the empty roles slot: {none} for every verified actor, whatever its claims."""
        return {"roles": None if i["actor"] is None else frozenset({"none"})}

    def role_check(self, i: Mapping) -> dict:
        u, roles, positions = i["move"], i["roles"], i["positions"]
        if u is None or roles is None or positions is None:
            return {"verdict": ex.SKIPPED}
        at = None if u.action == A_Y else positions[u.case]  # the assessment reads ∅
        if ex.granted(GRANTS, roles, u.action, at and at.stage):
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
        if u.action not in AFFORDED[at and (at.stage, at.status)] or not i["afforded"]:
            found.append(("not afforded", u.action))
        scope = SCOPE[(at or tau(u.action, None, u.params)).stage]
        found += [("not admissible", k) for k in sorted(WR.get(u.action, set()) - scope)]
        x, why = ex.Belief(u.case, i["positions"], i["observation"], i["last"]), {}
        guards = GUARDS.get(u.action, ())
        for strength, phi in guards:
            if gone := ex.unknown_reason(x.observation, u.case, K_PHI[phi.__name__]):
                why[phi.__name__] = gone  # the mark reads as cannot be determined (C-P2.6)
            v, soft = None if gone else phi(x), strength.startswith("SHOULD")
            if v is None or v == strength.endswith("NOT"):
                kind = "not met" if soft else "not admissible"
                kind = "cannot be determined" if v is None else kind
                (warn if soft else found).append((kind, phi.__name__))
        keys = [(u.case, k) for _, phi in guards for k in sorted(K_PHI[phi.__name__])]
        tokens = {key: x.observation[key].token for key in keys}
        reads = {"positions": x.positions, "tokens": tokens}
        if any(phi.__name__ in READS_Y for _, phi in guards):
            reads["index"] = {"y": None if x.measured is None else x.measured[1]}
        kw = {"warnings": tuple(warn), "reads": reads, "reasons": why}
        return {"verdict": ex.refused(found, **kw) if found else ex.Ruling("allowed", **kw)}

    def measure_inputs(self, i: Mapping) -> dict:
        """The questions: with C-K4's binding null there is no positions input, and the held cases
        are those observation read; x̃ takes the declared draft (the metric reads no position)."""
        u, after, obs = i["move"], i["after"], i["observation"]
        if (
            u is None
            or after.status != "allowed"
            or not (u.action == A_Y or u.action in self.rules)
        ):
            return {"questions": None}  # stage 5 runs only for a rule's action and the assessment
        cases = sorted({c for c, k in obs if k in BETA})

        def by_case(values: Mapping) -> tuple:
            return ({c: {k: values.get((c, k)) for k in BETA} for c in cases},)

        now = {key: r.value for key, r in obs.items()}
        as_if = None
        if u.action != A_Y:
            as_if = by_case(now | {(u.case, k): v for k, v in declared(u.action, u.params).items()})
        tokens = {key: r.token for key, r in obs.items() if key[1] in BETA}
        return {"questions": ex.Questions(by_case(now), as_if, {"tokens": tokens})}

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
        if form == "inform only" or all(d <= 0 for d in est.delta):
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
        who = (after.n - 1, i["actor"], i["roles"] if i["actor"] else None)  # unverified: no roles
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
        elif isinstance(d, ex.Refusal):
            events.append(Event("refusal", case, *who, {"decision": d, "move_result": o}))
        events += ex.reported(i["reports"], after.n - 1)  # E_D, from W-53
        return {"events": tuple(events)}

    def filling(self) -> Filling:
        """The game's filling: a method per concrete block but ledger rules, which is dropped."""
        slots = [s.name for s in b.RESOLUTION.of_tier(Tier.CONCRETE) if s.name != "ledger rules"]
        fills = {name: getattr(self, name.replace(" ", "_")) for name in slots}
        fills["ledger rules"] = None
        return Filling(b.RESOLUTION, "eligibility amendment", fills, ("ledger",), ("C-K4:binding",))


CASES = {
    "a1": {"age": 17, "income": 12000},
    "a2": {"age": 30, "income": 28000},
    "a3": {"age": 45, "income": 41000},
    "a4": {"age": 22, "income": 35000},
}
"""The fixed case set: synthetic applicants."""
V1 = {"version": 1, "min_age": 18, "max_income": 30000, "intended": ()}
"""The released rule version at the start."""


def _token(world: Mapping, key: tuple[str, str]) -> int:
    return world.get(key, (None, 0))[1]


def _put(world: dict, key: tuple[str, str], value: object) -> None:
    world[key] = (value, _token(world, key) + 1)  # any change to a record changes its token


def derive(world: dict) -> dict:
    """The authority of the systems of record for ``changed``: recomputed from its inputs, its token moved on change."""
    for c in {c for c, k in world if k == "cases"}:
        now = changed(*(world.get((c, k), (None, 0))[0] for k in BETA))
        if (c, "changed") not in world or world[(c, "changed")][0] != now:
            _put(world, (c, "changed"), now)
    return world


def initial() -> dict:
    """x_0: one held amendment case not yet started; V1 released, no draft, the case set."""
    world = {("p1", "cases"): (CASES, 1), ("p1", "released"): (V1, 1), ("p1", "draft"): (None, 1)}
    return {"world": derive(world), "held": HeldState({"p1": None})}


def _stale(reads: Mapping, held: HeldState, world: Mapping) -> bool:
    """A position, token or assessment index read has changed (spec 4.9, DEP-11)."""
    index = None if held.y is None else held.y[1]
    return (
        any(held.sigma.get(c) != at for c, at in reads.get("positions", {}).items())
        or any(_token(world, k) != t for k, t in reads.get("tokens", {}).items())
        or any(index != v for v in reads.get("index", {}).values())
    )


NO_RECORD = {"draft": None, "released": None, "cases": MappingProxyType({})}
"""Each "no record" with a domain meaning, as the one value it is read as: no draft (as x_0 holds it), no released
version and no applicants, under each of which :func:`changed` finds no change. Any other absent record, such as a
``changed`` the systems of record never derived, is the unknown mark."""


def _no_record(fact: str) -> object:
    return NO_RECORD.get(fact, ex.UnknownFact(f"an unknown fact: no record of {fact!r}"))


TOKENS = {"tok-ivy": ex.Who("ivy", ("eligibility staff",)), "tok-oto": ex.Who("oto")}
"""The toy authority's fixed token table: one actor with a claim, one with none."""


@dataclass
class Board:
    """The rig: an authority, adapters, systems of record and a measure in memory."""

    versions: ClassVar[Mapping[str, str]] = {"eligibility amendment": VERSION}
    """The versions in force its entries carry."""
    eligibility: Eligibility = field(default_factory=Eligibility)
    tokens: Mapping[str, ex.Who] = field(default_factory=lambda: TOKENS)
    measure: Callable[[Mapping], object] = unexpected_changes

    def identify(self, i: Mapping) -> dict:
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = self.tokens.get(i["credential"])
        verdict = ALLOWED if who else ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": verdict}

    def observation(self, i: Mapping) -> dict:
        """The reads K_φ and β name; an absent record as :func:`_no_record` gives it, token 0."""
        u, held, world = i["move"], i["held"], i["world"]
        if u is None or ex.ended(i["after"]):
            return dict.fromkeys(("positions", "observation", "last", "afforded", "reports")) | {
                "status": {}
            }
        keys = {(u.case, k) for _, phi in GUARDS.get(u.action, ()) for k in K_PHI[phi.__name__]}
        if (
            u.action == A_Y or u.action in self.eligibility.rules
        ):  # the metric reads every held case
            keys |= {(c, k) for c in held.sigma for k in BETA}
        obs = {
            key: Read(
                *world.get(key, (_no_record(key[1]), 0)),
                "catalogue",
                held.n,
                "catalogue lookup",
                instant(held.n),
            )
            for key in sorted(keys)
        }
        out = {"positions": dict(held.sigma), "observation": obs, "last": held.y}
        out |= {
            "reports": (),
            "status": ex.status_of(held),
        }  # the adapters report no outside change
        return out | {"afforded": u.action != "amend" or "draft" in u.params}  # Aff_S: a draft

    def oracle_calls(self, i: Mapping) -> dict:
        q = i["questions"]
        if q is None:
            return {"raw": None}

        def ell(v: Mapping) -> object:  # the mark, uncalled, or a code failure (C-P2.6, C-B5.10)
            return ex.measured(self.measure, v)

        as_if = None if q.as_if is None else (ell(q.as_if[0]),)
        return {"raw": Raw((ell(q.now[0]),), as_if, q.reads)}

    def actuate(self, i: Mapping) -> dict:
        d, held, shock, world = i["decision"], i["held"], i["disturbance"], dict(i["world"])
        for key, value in shock.change.items():  # w: outside change, which byoo never overwrites
            _put(world, key, value)
        derive(world)
        if not isinstance(d, Permissible):
            return {"move_result": None, "world": world}
        u = d.move
        written = tuple(sorted(WR.get(u.action, ())))
        stale = _stale(d.reads, held, world)  # decide merged the metrics' reads into d's
        before = held.sigma.get(u.case)
        after = (
            tau(u.action, before, u.params)
            if u.case is not None and u.action in TRANSITIONS
            else None
        )  # the declared transition of an action of a case, none for an action that declares none
        change = ex.declared_change(dict.fromkeys(written), after, u.action in ASSESSMENTS)
        kind = ex.actuation_state(bool(change), shock.disposition != "receipt", stale)
        if kind != "applied":
            return {"move_result": MoveResult(kind), "world": world}
        if u.action == "amend":
            _put(world, (u.case, "draft"), u.params["draft"])
        elif u.action == "release":  # δ: the released marker moves to the draft
            _put(world, (u.case, "released"), world[(u.case, "draft")][0])
        derive(world)  # the derived variable, behind actuate
        return {"move_result": MoveResult(kind, written), "world": world}

    def binding(self) -> Binding:
        """The rig's binding: no ledger pipeline, since the game has no ledger part."""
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
        binds |= {"oracle calls": self.oracle_calls, "ledger pipeline": None}
        return Binding(self.eligibility.filling(), "board", binds)
