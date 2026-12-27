"""The board's base components: each block computed from a class's declarations alone (WP14d, D-1, D-4).

:func:`board` takes a :class:`~logical.declarations.ClassDecl` and the bound slots' fillings and returns
the binding, so that a class wires nothing. Seven blocks are components (intake, role assignment, role
check, loss inputs, rule check, raise events, logging rules); three are policy slots whose body here is
the base's fixed glue around the class's content (state check over the named conditions, advance over
tau, loss evaluation over cond_i). A null part takes the null filling of ``minimal`` (spec 4.8).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import NamedTuple

from functional import base as ex
from functional.base import PERMIT, Event, HeldState, Pos
from functional.model import Filling, NullFill

from logical import step
from logical.declarations import A_Y, ClassDecl, EventKind

LoopBinding = step.LoopBinding


@dataclass(frozen=True)
class Declared(LoopBinding):
    """A board's binding with the declarations it was built from, which listing evaluation reads (FA-1, I-5)."""

    decl: ClassDecl | None = None


LANDED = ("landed", "no write")
Fill = Callable[[Mapping[str, object]], dict]
STRONG = {"MUST": False, "MUST NOT": True, "SHOULD": False, "SHOULD NOT": True}
"""Each strength's negation flag: a NOT condition fails when it holds."""


@dataclass(frozen=True)
class Row:
    """One row of a listing: an action afforded and granted, its parameters' names, its Rel_a values.

    ``rel`` maps each variable of Rel_a to its value on the belief: a variable of K to its record (value, token,
    source and time) or None where unobserved, ``"σ"`` to the case's position (the positions of every case for a
    row of no case), ``"y"`` to the last measurement with its index. ``case`` is None for the measurement.
    """

    action: str
    case: str | None
    params: tuple[str, ...]
    rel: Mapping[str, object]


@dataclass(frozen=True)
class Rows:
    """Listing's value: the actor's rows at index ``n`` (FA-1, I-4): the actor, none where unverified."""

    actor: ex.Who | None
    n: int
    rows: tuple[Row, ...]

    def filtered(self, proposal: ex.Act) -> Rows:
        """The rows of the proposal's case, and those naming no case; every row for a proposal of no case."""
        keep = tuple(r for r in self.rows if proposal.case in (None, r.case) or r.case is None)
        return Rows(self.actor, self.n, keep)


@dataclass(frozen=True)
class Replied(ex.Reply):
    """Reply's result on a permit with a listing: the decision with the answer and the proposal's rows (I-3)."""

    listing: Rows | None = None


def reply(i: Mapping[str, object]) -> dict[str, object]:
    """The base's reply, with the listing: returned only on a permit, filtered to the permit's proposal.

    ``listing`` is fed by CL-5 in the closed loop and absent in section 4's step alone (FR-48), where reply
    gives the decision with the answer only.
    """
    dec, answer, shown = i["decision"], i["answer"], i.get("listing")
    if shown is None or not isinstance(dec, ex.Permit):
        return {"result": ex.Reply(dec, answer)}
    return {"result": Replied(dec, answer, shown.filtered(dec.proposal))}


BASE = {
    "base": {**ex.BASE["base"], "reply": reply},
    "constants": ex.BASE["constants"],
    "conforms": {
        **ex.BASE["conforms"],
        step.Processed: lambda v: True,
        step.Listing: lambda v: True,
    },
}
"""The keyword arguments :func:`functional.evaluate.run` takes for the FA-1 step."""


class Raw(NamedTuple):
    """RawLosses: each oracle's output on the belief and, for an estimate, on the as-if belief; the reads."""

    now: tuple
    as_if: tuple | None
    reads: Mapping


def oracle_calls(oracles: tuple[Callable[[Mapping], object], ...]) -> Fill:
    """The processors' filling for oracles ell_i, each on its loss's input values."""

    def fill(i: Mapping) -> dict:
        if (q := i["queries"]) is None:
            return {"raw": None}

        def ell(inputs: tuple) -> tuple:
            return tuple(f(v) for f, v in zip(oracles, inputs, strict=True))

        return {"raw": Raw(ell(q.now), None if q.as_if is None else ell(q.as_if), q.reads)}

    return fill


def intake(d: ClassDecl) -> Fill:
    """A, P_a and X_k: checks the draft's name, parameters and case, and returns the proposal."""

    def fill(i: Mapping) -> dict:
        dr, found, a = i["draft"], [], d.action(i["draft"].action)
        if d.metric and dr.action == A_Y:
            found = [("malformed draft", A_Y)] if dr.params else []
            found = found or ([(d.measurement_case, A_Y)] if dr.case is not None else [])
        elif a is None:
            found = [("undeclared action", dr.action)]
        elif not set(dr.params) <= a.params or (a.valid and not a.valid(dr.params)):
            found = [("malformed draft", dr.action)]
        elif dr.case not in i["held"].sigma and not (a.kind == "read" and dr.case is None):
            found = [("case not held", dr.action)]
        verdict = ex.refused(found) if found else PERMIT
        return {"proposal": None if found else dr, "verdict": verdict}

    return fill


def role_assignment(d: ClassDecl) -> Fill:
    """rho(alpha), the union of mu over the actor's claims (the one role none under an empty policy)."""
    mu = d.roles.mu if d.roles else None

    def fill(i: Mapping) -> dict:
        a = i["actor"]
        if a is None or mu is None:
            return {"roles": None if a is None else frozenset({"none"})}
        return {"roles": frozenset(r for c in a.claims for r in mu.get(c, ()))}

    return fill


def role_check(d: ClassDecl) -> Fill:
    """Gamma: permits if a held role has a grant of the name at the case's stage (or at every stage)."""
    grants = d.roles.grants if d.roles else frozenset()

    def fill(i: Mapping) -> dict:
        u, roles, positions = i["proposal"], i["roles"], i["positions"]
        if u is None or roles is None or positions is None:
            return {"verdict": ex.SKIPPED}
        at = (
            None if u.action == A_Y or u.case is None else positions[u.case]
        )  # the measurement, and a read of no case, read the empty position
        if any((r, u.action, s) in grants for r in roles for s in (at and at.stage, "*")):
            reads = {"positions": {u.case: at}} if at and d.role_reads else {}
            return {"verdict": ex.Ruling("permit", reads=reads)}
        return {"verdict": ex.refused([("not permitted to the role", u.action)])}

    return fill


def state_check(d: ClassDecl) -> Fill:
    """Aff_P, Sc and Wr, then the guards over the named conditions; its reads are what the permit relied on."""

    def fill(i: Mapping) -> dict:
        u = i["proposal"]
        if u is None or i["positions"] is None:
            return {"verdict": ex.SKIPPED}
        if u.action == A_Y:  # a_y is always in U_P^1
            return {"verdict": PERMIT}
        a, at = d.action(u.action), i["positions"].get(u.case)
        found, warn = [], []
        if not a.afforded_at(at) or not i["afforded"]:
            found.append(("not afforded", u.action))
        wr = a.written(u.params) if d.coupled else frozenset()
        scope = (  # a read writes nothing and has no tau: it needs no scope
            set(d.scope.get((at or d.tau(u.action, None, u.params)).stage, ()))
            if d.coupled and a.kind != "read"
            else set()
        )
        found += [("not permitted", k) for k in sorted(wr - scope)]
        x = ex.Belief(u.case, i["positions"], i.get("observation") or {}, i.get("last"))
        conds = [(s, d.condition(n)) for s, n in a.guards]
        for strength, phi in conds:
            v, soft = phi.fn(x), strength.startswith("SHOULD")
            if v is None or v == STRONG[strength]:
                kind = (
                    "cannot be determined" if v is None else "not met" if soft else "not permitted"
                )
                (warn if soft else found).append((kind, phi.name))
        keys = [
            (u.case, k) for k in (d.phi_reads_all() if d.token_reads == "class" else d.phi_reads(a))
        ]
        tokens = {key: r.token if (r := x.observation.get(key)) else 0 for key in keys}
        reads = {
            "positions": x.positions if d.sigma_reads == "all" else {u.case: at},
            "tokens": tokens,
        }
        if any(phi.y for _, phi in conds):
            reads["index"] = {"y": None if x.measured is None else x.measured[1]}
        kw = {"warnings": tuple(warn), "reads": reads}
        return {"verdict": ex.refused(found, **kw) if found else ex.Ruling("permit", **kw)}

    return fill


def _inputs(d: ClassDecl, positions: Mapping, values: Mapping) -> tuple:
    """Each loss's input values, by case: its bound variables, or the position for ``σ``."""

    def one(c: str, k: str) -> object:
        return positions[c] if k == "σ" else values.get((c, k))

    return tuple(
        {c: {k: one(c, k) for k in loss.beta} for c in positions} for loss in d.metric.losses
    )


def loss_inputs(d: ClassDecl) -> Fill:
    """beta_i on the belief and, for a rule's action, on the as-if belief (tau_a and the declared values)."""

    def fill(i: Mapping) -> dict:
        u, after, positions = i["proposal"], i["after"], i["positions"]
        a = u and d.action(u.action)
        if u is None or after.status != "permit" or not (u.action == A_Y or (a and a.rule)):
            return {"queries": None}  # stage 5 runs only for a rule's action and the measurement
        obs, names = i["observation"], d.metric.variables
        tokens = {
            (c, k): r.token if (r := obs.get((c, k))) else 0 for c in positions for k in names
        }
        now, as_if = {key: r.value for key, r in obs.items()}, None
        if u.action != A_Y:
            moved = {**positions, u.case: d.tau(u.action, positions[u.case], u.params)}
            declared = {(u.case, k): v for k, v in a.declared(u.params).items()}
            as_if = _inputs(d, moved, now | declared)
        reads = {"tokens": tokens} | (
            {"positions": dict(positions)} if d.metric.reads_sigma else {}
        )
        return {"queries": ex.Queries(_inputs(d, positions, now), as_if, reads)}

    return fill


def _cond(d: ClassDecl, raw: tuple) -> tuple | ex.Ruling:
    vals = [loss.cond(v) for loss, v in zip(d.metric.losses, raw, strict=True)]
    bad = [
        ("malformed oracle output", loss.name)
        for loss, v in zip(d.metric.losses, vals, strict=True)
        if v is None
    ]
    return ex.refused(bad) if bad else tuple(vals)


def loss_evaluation(d: ClassDecl) -> Fill:
    """cond_i and epsilon: the measurement L(x) with each loss against its tolerance, or the estimate and its delta."""
    eps = tuple(loss.eps for loss in d.metric.losses)

    def fill(i: Mapping) -> dict:
        none = {"estimate": None, "losses": None, "processed": None}
        if (raw := i["raw"]) is None:
            return none
        now = _cond(d, raw.now)
        if raw.as_if is None:  # the measurement: L(x), or the refusal, on losses
            if isinstance(now, ex.Ruling):
                return none | {"losses": now}
            within = tuple(v <= e for v, e in zip(now, eps, strict=True))
            return none | {"losses": ex.Measurement(now, within, raw.reads)}
        l_hat = _cond(d, raw.as_if)
        if isinstance(failed := now if isinstance(now, ex.Ruling) else l_hat, ex.Ruling):
            return none | {"estimate": failed}  # the refusal, on estimate
        delta = tuple(a - b for a, b in zip(l_hat, now, strict=True))
        return none | {"estimate": ex.Estimated(l_hat, delta, raw.reads)}

    return fill


def rule_check(d: ClassDecl) -> Fill:
    """rule(a) in its form: elementwise, directional with nu, or inform only."""

    def fill(i: Mapping) -> dict:
        u, est = i["proposal"], i["estimate"]
        if u is None:
            return {"verdict": ex.SKIPPED}
        if (a := d.action(u.action)) is None or a.rule is None:
            return {"verdict": PERMIT}
        if isinstance(est, ex.Ruling):  # a malformed oracle output: the rule check's own refusal
            return {"verdict": est}
        if est is None:  # the state check refused, so no estimate was computed
            return {"verdict": ex.Ruling("not evaluated", (d.not_evaluated,))}
        r = a.rule
        if r.form == "elementwise":
            holds = all(x <= 0 for x in est.delta)
        elif r.form == "directional":
            holds = sum(n * x for n, x in zip(r.nu, est.delta, strict=True)) <= 0
        else:
            holds = True  # inform only: always, with the estimate shown
        if holds:
            return {"verdict": ex.Ruling("permit", reads=est.reads)}
        reads = est.reads if d.rule_reads else {}
        return {"verdict": ex.refused([("improvement rule broken", u.action)], reads=reads)}

    return fill


def advance(d: ClassDecl) -> Fill:
    """Applies tau_a at a landing (or y at the measurement's) and increments n."""

    def fill(i: Mapping) -> dict:
        dec, o, held = i["decision"], i["answer"], i["held"]
        sigma, y = dict(held.sigma), held.y
        if isinstance(dec, ex.Permit) and o is not None and o.kind in LANDED:
            u = dec.proposal
            if u.action == A_Y:
                y = (dec.losses.values, held.n)  # y+ = (L(x), n)
            elif d.action(u.action).kind != "read":  # a read moves no case (I-2)
                sigma[u.case] = d.tau(u.action, held.sigma[u.case], u.params)
        return {"held": HeldState(sigma, y, held.n + 1)}  # n counts the actions processed

    return fill


def _fires(
    k: EventKind, u: ex.Act, o: ex.Outcome, before: Pos | None, now: Pos | None, read: bool = False
) -> bool:
    if read:  # a read moves no case and writes no variable: only an action trigger can name it
        return k.action == u.action
    if k.stage:
        return (before or Pos("")).stage != now.stage
    return u.action == k.action if k.action else k.variable in o.written


def raise_events(d: ClassDecl) -> Fill:
    """E_B always, E_P from a landing, E_D from declared landed writes and from observe's reports."""

    def fill(i: Mapping) -> dict:
        dec, o, after = i["decision"], i["answer"], i["held_after"]
        who = (after.n - 1, i["actor"], i["roles"] if i["actor"] else None)  # unverified: no roles
        u = dec.proposal
        case = u.case if u else None
        events = [Event("decision", case, *who, {"decision": dec, "estimate": i["estimate"]})]
        if o is not None and o.kind in LANDED and d.metric and u.action == A_Y:
            events.append(Event("measurement", None, *who, {"answer": o, "y": after.y}))
        elif o is not None and o.kind in LANDED:
            read = d.action(u.action).kind == "read"
            now = after.sigma.get(case)  # a read of no case has none
            events.append(Event("landing", case, *who, {"answer": o, "position": now}))
            ctx = {**u.params, "decision": dec, "estimate": i["estimate"], "answer": o}
            ctx |= {"position": now, "stage": now.stage if now else None}
            for k in d.events:
                if _fires(k, u, o, dec.reads["positions"].get(case), now, read):
                    payload = {f: ctx[f] for f in k.fields} | dict(
                        k.derive(ctx) if k.derive else {}
                    )
                    events.append(Event(k.kind, case, *who, payload))
        elif isinstance(dec, ex.Refusal) or o is not None:
            events.append(Event("refusal", case, *who, {"decision": dec, "answer": o}))
        events += ex.reported(i["reports"], after.n - 1)  # E_D, from W-53
        return {"events": tuple(events)}

    return fill


def logging_rules(d: ClassDecl) -> Fill:
    """T(e) and Log: for each event of a named kind, its payload and store."""
    rules = {r.kind: r for r in d.logging or ()}

    def fill(i: Mapping) -> dict:
        positions, obs, out = i["positions"] or {}, i["observation"] or {}, []
        for e in (e for e in i["events"] if e.kind in rules):
            r, ctx = rules[e.kind], dict(e.payload)
            if "decision" in ctx:
                ctx["proposal"] = ctx["decision"].proposal
            payload = ctx if r.fields is None else {f: ctx[f] for f in r.fields}
            if r.sigma:  # Log reads sigma before the step (C-K5)
                payload["from"] = positions.get(e.case)
            for k in r.observed:  # Log reads the observation (C-K6)
                payload[k] = (v := obs.get((e.case, k))) and v.value
            payload |= dict(r.derive(e, positions, obs)) if r.derive else {}
            out.append((e, payload, (r.store,)))
        return {"payloads": tuple(out)}

    return fill


class Custodian(NamedTuple):
    """The custodian's fittings: the authority (identify) and the storage adapters (None: dropped)."""

    identify: Fill
    persist: Fill | None = None
    pipeline: Fill | None = None


def filling(d: ClassDecl) -> Filling:
    """The class's filling of the FA-1 step: components and glue, null fillings where a part is null."""
    fills: dict[str, object] = {
        n: f(d) for n, f in (("intake", intake), ("state check", state_check))
    }
    fills |= {"advance": advance(d), "raise events": raise_events(d), "logging rules": None}
    fills |= {"role assignment": NullFill("{none}"), "role check": NullFill("permit")}
    fills |= {"loss inputs": NullFill("no query"), "loss evaluation": NullFill("none")}
    fills |= {"rule check": NullFill("permit")}
    null = [
        p
        for p, part in (("role", d.roles), ("metric", d.metric), ("logging", d.logging))
        if part is None
    ]
    if d.roles:
        fills |= {"role assignment": role_assignment(d), "role check": role_check(d)}
    if d.metric:
        fills |= {"loss inputs": loss_inputs(d), "loss evaluation": loss_evaluation(d)}
        fills |= {"rule check": rule_check(d)}
    if d.logging is not None:
        fills["logging rules"] = logging_rules(d)
    return Filling(step.STEP, d.name, fills, tuple(null), d.off)


def board(
    d: ClassDecl,
    *,
    sensors: Fill,
    actuators: Fill,
    processors: Fill | None = None,
    custodian: Custodian,
) -> Declared:
    """The binding of a class's declarations and an instance's bound slots: the class wires nothing.

    Parameters
    ----------
    d
        The class's declarations.
    sensors, actuators
        observe's and land's fillings.
    processors
        Oracle calls' filling (see :func:`oracle_calls`); none with the metric part null.
    custodian
        The identity and the storage adapters; ``persist`` None while the verbose mode is off.

    Returns
    -------
    Declared
        The binding (a :class:`LoopBinding`), whose reduced step is the class's; it keeps ``decl``.
    """
    if d.logging is not None and custodian.pipeline is None:
        raise ValueError(f"{d.name!r} declares logging: the custodian needs a pipeline")
    if d.logging is None and custodian.pipeline is not None:
        raise ValueError(
            f"{d.name!r} declares no logging: a bound logging pipeline has nothing to run (drop it, or declare logging rules)"
        )
    binds: dict[str, object] = {
        "request": "the agent",
        "disturbance input": "the world and the systems",
    }
    binds |= {"identify": custodian.identify, "observe": sensors, "land": actuators}
    binds["oracle calls"] = processors or NullFill("the empty family")
    binds |= {"verbose persistence": custodian.persist, "logging pipeline": custodian.pipeline}
    return Declared(filling(d), f"{d.name} instance", binds, d)
