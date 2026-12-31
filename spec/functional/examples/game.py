"""A synthetic game on the evaluator (WP14c, R-10): a shared work queue, read as section 6's game.

The game, :class:`WorkQueue`, declares:

- the domain: per case, ``defects``, a count (X_defects, the non-negative integers in use; no block
  checks it). Nothing is derived. K_ext is undeclared, so outside change may reach all of K. DW is
  Wr below, one write to one case's variable, with no consistency scope beyond it and no
  refused-confirm outcome;
- the stages: queued, doing, review and done, S₀ = {queued}; none has an AICC step. Θ = {open,
  closed}, and a position's status is open unless the action says closed. No start action is
  declared: x₀ holds every case at queued (DEP-19);
- the actions, with P_a, then Aff_P (each at one stage), then τ, then Wr. Intake checks the
  parameter names only:
  - ``take``, at queued: to doing;
  - ``fix`` (defects, a count), at doing: to doing. It writes the case's ``defects``;
  - ``submit``, at doing: to review;
  - ``approve``, at review: to (done, closed);
- the write scopes: doing {defects}; every other stage ∅;
- the guards: ``submit`` and ``approve`` MUST ``no_defects``, that the case's defects, as read, are
  zero (C-K2);
- the roles worker and reviewer; μ maps the claim of each name to it. The grants name a stage, or
  every stage (C-K1):
  - worker: take, fix and submit, each at its stage;
  - reviewer: approve at review;
  - ``a_y``: both roles, at every stage;
- three metrics, each cond_i the identity on the measures' counts:
  - remaining: the stages each case has still to pass (3 at queued down to 0 at done). β binds σ
    (C-K4's binding);
  - waiting: the cases at review. β binds σ (C-K4's binding);
  - defects: the open defects. β binds defects (C-K3);
- the acceptable ranges, rules and weights: ε = (0, 0, 0). Every action has a directional rule, with
  ν = λ = (2, 1, 2) (C-K4's rule);
- E_P: none declared, and none raised. E_D: no kind is declared, and no write raises one. An
  outside change the adapters reported would raise one event, but they report none. Nothing is
  logged;
- E_B, as spec 2.4 lists them: refusals, decisions, actuations and the assessment. Raise
  events here raises decision, actuation, assessment and refusal events. Each check's verdict and
  reads travel in the decision's payload d, and no separate check event is raised;
- no ledger part: ledger rules and the ledger pipeline are dropped, so N_B = N_P = N_D = ∅;
- couplings: C-K1, C-K2, C-K3, and C-K4's rule and binding. C-K4's condition read is null, and C-K5
  and C-K6 go with the ledger part.

The rig, :class:`Floor`, binds:

- request, to the agents, and the disturbance input, to the world and the systems of record;
- identify, to the token table of three actors: ana and bo (worker) and cy (reviewer);
- observation and actuate, to exact adapters and systems of record in memory, a ``(value, token)`` record per case:
  - observation reads every held case's defects;
  - Aff_S: the systems of record do not afford the actions in ``down``, none by default, and observation reports
    that;
  - actuate stale-tests the positions and tokens read;
- the exact measures;
- verbose persistence, its hookup bound (the default): every event persisted whole to the store S_χ
  (``store``). Entries carry no versions in force;
- a law of outside change that adds a defect with chance ``outside``, off by default. Its
  dispositions always answer.

:func:`play` closes the loop as section 5.2 does, over this example's own emulated world: modelled
players, with better-reply strategies on listings and an arrival order ψ, and the emulated world close
the loop that a game's own players and world close; byoo holds no strategy. The helpers after it compute:

- section 6.6's measured change, expected reduction and residual;
- Marden's dynamics condition (6.4);
- section 6.7's conditions, as diagnostics of a run: never admission rules, and no guarantee of the
  game.
"""

from __future__ import annotations

import random
from collections import deque
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass, field, replace
from itertools import pairwise

from functional import base as ex
from functional import byoo as b
from functional.base import (
    ALLOWED,
    BASE,
    Act,
    Event,
    HeldState,
    MoveResult,
    Permissible,
    Pos,
    Read,
    Shock,
    instant,
)
from functional.evaluate import Evaluator
from functional.model import Binding, Filling

A_Y = "a_y"
"""The assessment."""
TAU = {"take": ("queued", "doing"), "fix": ("doing", "doing"), "submit": ("doing", "review")}
TAU["approve"] = ("review", "done")
"""Each action's stage of departure, which Aff_P affords it at, and of arrival, τ_a."""
PARAMS = {**dict.fromkeys(TAU, frozenset()), "fix": frozenset({"defects"}), A_Y: frozenset()}
"""The actions A with their parameters P_a."""
SCOPE = {"doing": {"defects"}}
"""The write scope of each stage (C-K2)."""
GUARDED = ("submit", "approve")
"""The actions guarded by ``MUST no_defects``, which reads the case's defects (C-K2)."""
GRANTS = {("worker", a, s) for a, (s, _) in TAU.items() if a != "approve"}
GRANTS |= {("reviewer", "approve", "review"), ("worker", A_Y, "*"), ("reviewer", A_Y, "*")}
"""Γ: grants that name a stage, None for ∅, or ``"*"`` for every stage (C-K1)."""
MU = {"worker": frozenset({"worker"}), "reviewer": frozenset({"reviewer"})}
"""μ: claims to roles."""
METRICS = ("remaining", "waiting", "defects")
ASSESSMENTS = frozenset({A_Y}) if METRICS else frozenset()
"""The actions the game declares as assessments, whose change is y: those the metric part supplies."""
EPS = (0, 0, 0)
"""The acceptable ranges ε (spec 2.3)."""
LAMBDA = (2, 1, 2)
"""The analysis's weights λ (6.3): each move that advances the work lowers J = λᵀL."""
NU = dict.fromkeys(TAU, LAMBDA)
"""The directional rule's weights ν by action, dom(rule) = A; ν = λ."""
RANK = {"queued": 3, "doing": 2, "review": 1, "done": 0}
APPLIED = ("applied",)
MEASURES = (
    lambda q: sum(RANK[s] for s in q["stages"].values()),
    lambda q: sum(s == "review" for s in q["stages"].values()),
    lambda q: sum(q["defects"].values()),
)
"""The rig's measures ℓ_i, on each metric's inputs: the stages (β to σ) or the defects (β to ξ)."""


def _roles(claims: tuple[str, ...]) -> frozenset[str]:
    return frozenset().union(*(MU.get(c, frozenset()) for c in claims))


@dataclass(frozen=True)
class WorkQueue:
    """The game: domain, process, roles and metric, with C-K1, C-K2, C-K3 and C-K4's rule and binding."""

    nu: Mapping[str, tuple[int, ...]] = field(default_factory=lambda: NU)
    grants: frozenset = frozenset(GRANTS)

    def writes(self, u: Act) -> dict[str, object]:
        """The declared write values: fix declares the case's defects."""
        return {k: u.params[k] for k in PARAMS[u.action] if k in u.params}

    def intake(self, i: Mapping) -> dict:
        d, found = i["draft"], []
        if d.action not in PARAMS:
            found = [("undeclared action", d.action)]
        elif not set(d.params) <= PARAMS[d.action]:
            found = [("malformed draft", d.action)]
        elif (d.case is not None) if d.action == A_Y else d.case not in i["held"].sigma:
            found = [("case not held", d.action)]
        return {
            "move": None if found else d,
            "verdict": ex.refused(found) if found else ALLOWED,
        }

    def role_assignment(self, i: Mapping) -> dict:
        return {"roles": None if i["actor"] is None else _roles(i["actor"].claims)}

    def role_check(self, i: Mapping) -> dict:
        u, roles, sigma = i["move"], i["roles"], i["positions"]
        if u is None or roles is None or sigma is None:
            return {"verdict": ex.SKIPPED}
        stage = None if u.action == A_Y else sigma[u.case].stage  # a_y reads ∅
        if ex.granted(self.grants, roles, u.action, stage):
            return {"verdict": ALLOWED}
        return {"verdict": ex.refused([("not permissible to the role", u.action)])}

    def state_check(self, i: Mapping) -> dict:
        u, sigma, obs = i["move"], i["positions"], i["observation"]
        if u is None or sigma is None:
            return {"verdict": ex.SKIPPED}
        if u.action == A_Y:  # a_y ∈ U_P^1 always
            return {"verdict": ALLOWED}
        at, found = sigma[u.case], []
        if at.stage != TAU[u.action][0] or not i["afforded"]:
            found.append(("not afforded", u.action))
        beyond = set(self.writes(u)) - SCOPE.get(at.stage, set())
        found += [("not admissible", k) for k in sorted(beyond)]
        r = obs.get((u.case, "defects"))
        if u.action in GUARDED and (r is None or r.value != 0):
            found.append(("cannot be determined" if r is None else "not admissible", "no_defects"))
        reads = {"positions": dict(sigma), "tokens": {(u.case, "defects"): r.token if r else 0}}
        verdict = ex.refused(found, reads=reads) if found else ex.Ruling("allowed", reads=reads)
        return {"verdict": verdict}

    def measure_inputs(self, i: Mapping) -> dict:
        u, sigma, obs = i["move"], i["positions"], i["observation"]
        if u is None or i["after"].status != "allowed" or u.action not in {*self.nu, A_Y}:
            return {"questions": None}  # W-24: no measure for a move the first stage refused
        here = {"stages": {c: p.stage for c, p in sigma.items()}}
        here["defects"] = {c: r.value for (c, _), r in obs.items()}
        reads = {"positions": dict(sigma), "tokens": {k: r.token for k, r in obs.items()}}
        if u.action == A_Y:
            return {"questions": ex.Questions(here, None, reads)}
        w = self.writes(u)  # x̃: τ_a and the declared write values, not δ_{a,p} (G-3)
        asif = {"stages": {**here["stages"], u.case: TAU[u.action][1]}}
        asif["defects"] = {**here["defects"], **({u.case: w["defects"]} if w else {})}
        return {"questions": ex.Questions(here, asif, reads)}

    def metric_evaluation(self, i: Mapping) -> dict:
        if i["raw"] is None:
            return {"estimate": None, "metrics": None}
        now, then, reads = i["raw"]  # cond_i is the identity on the measures' counts
        if then is None:
            within = tuple(v <= e for v, e in zip(now, EPS, strict=True))
            return {"estimate": None, "metrics": ex.Assessment(now, within, reads)}
        delta = tuple(a - b for a, b in zip(then, now))
        return {"estimate": ex.Estimated(then, delta, reads), "metrics": None}

    def rule_check(self, i: Mapping) -> dict:
        u, est = i["move"], i["estimate"]
        if u is None:
            return {"verdict": ex.SKIPPED}
        if u.action not in self.nu:
            return {"verdict": ALLOWED}
        if est is None:
            return {"verdict": ex.Ruling("not evaluated", ("the first stage refused the action",))}
        if sum(n * d for n, d in zip(self.nu[u.action], est.delta)) <= 0:
            return {"verdict": ex.Ruling("allowed", reads=est.reads)}
        return {"verdict": ex.refused([("improvement rule broken", u.action)])}

    def advance(self, i: Mapping) -> dict:
        d, o, held = i["decision"], i["move_result"], i["held"]
        sigma, y = dict(held.sigma), held.y
        if ex.moved(held, d, o):
            if d.move.action == A_Y:
                y = (d.metrics.values, held.n)  # y⁺ = (L(x̂), n)
            else:  # τ_a
                stage = TAU[d.move.action][1]
                sigma[d.move.case] = Pos(stage, status="closed" if stage == "done" else "open")
        return {"held": HeldState(sigma, y, held.n + 1, ex.spend(held, d, o))}

    def raise_events(self, i: Mapping) -> dict:
        d, o, after = i["decision"], i["move_result"], i["held_after"]
        who = (after.n - 1, i["actor"], i["roles"] if i["actor"] else None)
        case = (u := d.move) and u.case
        events = [
            Event(
                "decision",
                case,
                *who,
                {"decision": d, "estimate": i["estimate"]} | ex.move_field(o),
            )
        ]
        if o is not None and o.kind in APPLIED and u.action == A_Y:  # the assessment's actuation
            events.append(Event("measurement", None, *who, {"move_result": o, "y": after.y}))
        elif o is not None and o.kind in APPLIED:  # σ⁺_c with the move result (spec 2.4)
            events.append(
                Event("actuation", case, *who, {"move_result": o, "position": after.sigma[case]})
            )
        elif isinstance(d, ex.Refusal):
            events.append(Event("refusal", case, *who, {"decision": d, "move_result": o}))
        events += ex.reported(i["reports"], after.n - 1)  # E_D, from W-53
        return {"events": tuple(events)}

    def filling(self) -> Filling:
        """The game's filling of byoo's resolution."""
        fills = {"intake": self.intake, "role assignment": self.role_assignment}
        fills |= {"role check": self.role_check, "state check": self.state_check}
        fills |= {
            "measure inputs": self.measure_inputs,
            "metric evaluation": self.metric_evaluation,
        }
        fills |= {"rule check": self.rule_check, "advance": self.advance}
        fills |= {"raise events": self.raise_events, "ledger rules": None}
        return Filling(b.RESOLUTION, "work queue", fills, ("ledger",), ("C-K4:condition",))


ACTORS = ("ana", "bo", "cy")
TOKENS = {f"tok-{a}": ex.Who(a, (r,)) for a, r in zip(ACTORS, ("worker", "worker", "reviewer"))}
"""The authority's token table: the players with their claims."""
DEFECTS = {"c1": 1, "c2": 0, "c3": 1}
K = ("defects",)
"""The domain's variables; K^ext is not declared, so outside change may reach all of K."""
ANALYSIS_DATA = ("players", "strategies", "world dynamics", "weights", "measure behaviour")
ANALYSIS_DATA += ("interleaving", "initial state", "observer's fidelity", "affordance")
ANALYSIS_DATA += ("persistence",)
"""Section 6.5's analysis data, in its order."""


def x0(defects: Mapping[str, int] = DEFECTS) -> dict[str, object]:
    """The initial state: each case queued, its defects on record with token 1, nothing measured."""
    world = {(c, "defects"): (v, 1) for c, v in defects.items()}
    return {"world": world, "held": HeldState({c: Pos("queued") for c in defects})}


def outside(world: Mapping, shock: Shock) -> dict:
    """w(ξ): the resolution's outside change applied, each changed record's token moved on."""
    world = dict(world)
    for key, value in shock.change.items():
        world[key] = (value, world.get(key, (None, 0))[1] + 1)
    return world


def uniform(rng: random.Random, proposers: Mapping[str, list[Act]]) -> str:
    """ψ's selector: one of the actors with a move, uniformly at random."""
    return rng.choice(sorted(proposers))


@dataclass
class Floor:
    """The rig: an authority, exact adapters and measures, systems of record in memory, the persisting hookup, and play's data.

    ``outside`` is the chance, at each index, of one more defect on a random record (:meth:`law`);
    ``lag`` the staleness n - n' of a listing; ``every`` the assessment schedule; ``psi`` the
    arrival order's selector; ``seed`` fixes ψ, the strategies' choices and outside change.
    """

    queue: WorkQueue = field(default_factory=WorkQueue)
    outside: float = 0.0
    lag: int = 0
    every: int = 4
    seed: int = 0
    psi: Callable[[random.Random, Mapping[str, list[Act]]], str] = uniform
    disposition: str = "answer"
    """The law of the dispositions on Ω: the systems of record always answer."""
    down: frozenset[str] = frozenset()
    """Aff_S: the actions the systems of record do not afford."""
    store: list[ex.Entry] = field(default_factory=list)
    """The verbose store S_χ: every event persisted whole, as (Env(e), payload)."""

    def law(self, world: Mapping, rng: random.Random) -> Shock:
        """The law of outside change on W, within K^ext = K: one more defect, with chance ``outside``."""
        keys = sorted(world)
        hit = keys and rng.random() < self.outside
        change = {(k := rng.choice(keys)): world[k][0] + 1} if hit else {}
        return Shock(change, self.disposition)

    def declared_writes(self, u: Act) -> dict[str, object]:
        """δ_{a,p}: what the systems of record apply for a move, here exactly the declared write."""
        return {} if u.action == A_Y else self.queue.writes(u)

    def identify(self, i: Mapping) -> dict:
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = TOKENS.get(i["credential"])
        no = ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": ALLOWED if who else no}

    def observation(self, i: Mapping) -> dict:
        """The adapters, exact: each record's value and token as the systems of record hold it, its source, now."""
        u, held, world = i["move"], i["held"], i["world"]
        if u is None or ex.ended(i["after"]):
            return dict.fromkeys(("positions", "observation", "last", "afforded", "reports"))
        obs = {
            k: Read(*world[k], "work queue", held.n, "queue listing", instant(held.n))
            for c in held.sigma
            if (k := (c, "defects")) in world
        }
        last, ok = None if held.y is None else held.y[1], u.action not in self.down
        out = {"positions": dict(held.sigma), "observation": obs, "last": last, "afforded": ok}
        return out | {"reports": ()}  # the adapters report no outside change

    def oracle_calls(self, i: Mapping) -> dict:
        if (q := i["questions"]) is None:
            return {"raw": None}
        here, asif, reads = q
        then = None if asif is None else tuple(o(asif) for o in MEASURES)
        return {"raw": (tuple(o(here) for o in MEASURES), then, reads)}

    def actuate(self, i: Mapping) -> dict:
        """The systems of record: outside change, the stale test, then δ_{a,p} and the move result ans."""
        d, held, shock = i["decision"], i["held"], i["disturbance"]
        world = outside(i["world"], shock)  # never overwritten by the actuation
        if not isinstance(d, Permissible):
            return {"move_result": None, "world": world}
        if ex.repeated(held, d.move):  # an identity spent: actuate nothing (C-B5.26)
            return {"move_result": ex.first_move(held, d.move), "world": world}
        u, writes = d.move, self.declared_writes(d.move)
        moved = d.reads.get("positions", {})  # the checks' and the assessment's (DEP-11)
        tokens = d.reads.get("tokens", {})
        moved = any(held.sigma.get(c) != at for c, at in moved.items())
        stale = moved or any(world.get(k, (None, 0))[1] != t for k, t in tokens.items())
        after = None
        if u.case is not None and u.action in TAU:  # τ_a, as advance applies it
            stage = TAU[u.action][1]
            after = Pos(stage, status="closed" if stage == "done" else "open")
        change = ex.declared_change(writes, after, u.action in ASSESSMENTS)
        kind = ex.actuation_state(bool(change), shock.disposition != "answer", stale)
        if kind != "applied":
            return {"move_result": MoveResult(kind), "world": world}
        world = outside(world, Shock({(u.case, k): v for k, v in writes.items()}))
        return {
            "move_result": MoveResult(kind, tuple(writes)),
            "world": world,
        }

    def persist(self, i: Mapping) -> dict:
        entries = tuple(ex.entry(e) for e in i["events"])
        self.store.extend(entries)
        return {"entries": entries}

    def binding(self) -> Binding:
        """The rig's binding of the game's filling."""
        binds = {
            "request": "the agents",
            "disturbance input": "the world and the systems of record",
        }
        binds |= {
            "identify": self.identify,
            "observation": self.observation,
            "actuate": self.actuate,
        }
        binds |= {"oracle calls": self.oracle_calls, "ledger pipeline": None}
        binds["verbose persistence"] = self.persist
        return Binding(self.queue.filling(), "floor", binds)

    def analysis_data(self, binding: Binding | None = None) -> dict[str, object]:
        """Section 6.5's data: each the object that acts, where it acts.

        ``binding`` is the binding the evaluation uses (a functional ``Binding``, a ``LoopBinding`` or a logical
        ``Declared``); the datum ``persisting hookup bound`` is read from it alone, so that it follows a hookup
        left unbound in it. The default is the rig's own, ``self.binding()``.
        """
        world = {"outside change": self.law, "K_ext": K, "declared_writes": self.declared_writes}
        world |= {"actuate": self.actuate, "dispositions": self.disposition}
        psi = {"psi": self.psi, "lag": self.lag, "every": self.every, "seed": self.seed}
        data = ({w.subject: (w.claims, _roles(w.claims)) for w in TOKENS.values()}, better_replies)
        data += (world, LAMBDA, MEASURES, psi, x0(), self.observation, self.down)
        used = self.binding() if binding is None else binding
        bound = used.binds["verbose persistence"] is not None
        data += ({"persisting hookup bound": bound, "N_B": ()},)
        return dict(zip(ANALYSIS_DATA, data, strict=True))


# The closed loop (section 5.2), over this example's emulated world: modelled players and the world close it.


def ask(actor: str, u: Act, shock: Shock | None = None) -> dict:
    """The resolution's inputs for one actor's move and the resolution's disturbances."""
    request = {"credential": f"tok-{actor}", "draft": u}
    return {"request": request, "disturbance input": {"disturbance": shock or Shock()}}


def menu(roles: frozenset[str], x: Mapping, grants: frozenset) -> list[Act]:
    """The rows of a listing: each running case, each action the roles hold in Γ (``grants``), fix
    to 0, 1 or 2 defects."""
    held = sorted(
        a
        for a in {n for _, n, _ in grants} - {A_Y}
        if any(ex.granted(grants, roles, a, s) for s in {s for _, n, s in grants if n == a})
    )
    return [
        Act(a, c, p)
        for c, at in sorted(x["held"].sigma.items())
        if at.status != "closed"
        for a in held
        for p in ([{"defects": k} for k in range(3)] if a == "fix" else [{}])
    ]


U_ALPHA = ("intake", "identify", "role check", "state check")
"""The checks whose rulings are allowed make U_α: the rules' restriction, the rule check aside."""


def _grants(ev: Evaluator) -> frozenset:
    """Γ of the game the evaluator runs: the one its role check reads, so listings agree with it."""
    return ev.binding.filling.fills["role check"].__self__.grants


def _rows(ev: Evaluator, x: Mapping, actors: tuple, checks: tuple, lowers: Callable) -> list:
    """Each (α, u) of α's menu on ``x`` that the checks allow and that ``lowers`` accepts."""
    found = []
    for a in actors:
        for u in menu(_roles(TOKENS[f"tok-{a}"].claims), x, _grants(ev)):
            nxt, v = ev.resolve(x, ask(a, u))
            ok = all(v[f"{c}.verdict"].status == "allowed" for c in checks)
            found += [(a, u)] if ok and lowers(nxt, v) else []
    return found


def better_replies(quiet: Evaluator, x: Mapping, actor: str) -> list[Act]:
    """The rows of the actor's listing on ``x`` that every check allows and that lower λᵀL̂."""
    gain = lambda _, v: potential(v["metric evaluation.estimate"].delta) < 0
    return [u for _, u in _rows(quiet, x, (actor,), (*U_ALPHA, "rule check"), gain)]


def offers(quiet: Evaluator, x: Mapping) -> dict[str, list[Act]]:
    """Each actor with a better reply on ``x``, with them: none at a rest point under the rule."""
    return {a: r for a in ACTORS if (r := better_replies(quiet, x, a))}


def improving(floor: Floor, x: Mapping) -> list[tuple[str, Act]]:
    """Each (α, u), u in α's menu and in U_α(ex(x)), whose actuation lowers J ∘ ex (6.7), no rule applied.

    An empty list is an admissible equilibrium; the observer is exact, so x̂ = ex(x).
    """
    ev, j = _quiet(replace(floor, queue=replace(floor.queue, nu={}))), potential(ex_metrics(x))
    return _rows(ev, x, ACTORS, U_ALPHA, lambda nxt, _: potential(ex_metrics(nxt)) < j)


Law = Callable[[Mapping], Shock]
"""A deterministic law of outside change: the world to one resolution's disturbances."""


def _quiet(floor: Floor) -> Evaluator:
    """The listings' evaluator: the act's own blocks on a copy with no persisting hookup bound, which persists nothing."""
    quiet = replace(floor, store=[]).binding()
    return Evaluator(replace(quiet, binds={**quiet.binds, "verbose persistence": None}), **BASE)


def defect_on(case: str) -> Law:
    """A law of outside change: one more defect on ``case``."""
    return lambda world: Shock({(case, "defects"): world[(case, "defects")][0] + 1})


@dataclass(frozen=True)
class Play:
    """A closed-loop run: trajectory, resolution values, disturbances, each move's staleness n - n'."""

    floor: Floor
    quiet: Evaluator
    trajectory: tuple[Mapping, ...]
    resolutions: tuple[Mapping, ...]
    shocks: tuple[Shock, ...]
    ages: tuple[int, ...]

    @property
    def record(self) -> tuple[ex.Entry, ...]:
        """The run's own record, from its resolutions' events (see :func:`record`)."""
        return record(self.resolutions)


def play(floor: Floor | None = None, limit: int = 60) -> Play:
    """Run better replies until no actor has one on the current state, then measure, or to ``limit``.

    An actor reads its listing ``floor.lag`` indices back, or the current one after a refusal (a
    refused move is retried on a fresher listing); ψ picks among the actors with a better
    reply. An assessment is proposed every ``floor.every`` indices, when no one proposes, and last.
    """
    floor = floor or Floor()
    floor.store.clear()
    ev, quiet = Evaluator(floor.binding(), **BASE), _quiet(floor)
    rng, rng_w = random.Random(floor.seed), random.Random(floor.seed + 1)
    traj, resolutions, shocks, ages, fresh = [x0()], [], [], [], set()
    while len(resolutions) < limit:
        x, k = traj[-1], len(resolutions)
        now = offers(quiet, x)
        last = resolutions[-1]["decide.decision"].move if resolutions else None
        if not now and last is not None and last.action == A_Y:
            break  # a rest point, measured
        age = min(floor.lag, len(traj) - 1)
        stale = offers(quiet, traj[-1 - age]) if age else now
        on = {a: r[a] for a in ACTORS if a in (r := now if a in fresh else stale)}
        if on and now and k % floor.every:
            u = rng.choice(on[actor := floor.psi(rng, on)])
            age = 0 if actor in fresh else age
        else:
            actor, u, age = "cy", Act(A_Y), 0
        shock = floor.law(x["world"], rng_w)
        nxt, values = ev.resolve(x, ask(actor, u, shock))
        o = values["actuate.move_result"]
        (fresh.discard if o and o.kind in APPLIED else fresh.add)(actor)
        traj.append(nxt), resolutions.append(values), shocks.append(shock), ages.append(age)
    return Play(floor, quiet, tuple(traj), tuple(resolutions), tuple(shocks), tuple(ages))


# Section 6's analyses.


def potential(v: tuple[float, ...]) -> float:
    """λᵀv: J on a vector of metrics, or the weighted change."""
    return sum(lam * x for lam, x in zip(LAMBDA, v))


def ex_metrics(x: Mapping) -> tuple[int, ...]:
    """L(ex(x)): the metrics on the exact belief, reading ξ and σ directly; byoo never computes it."""
    q = {"stages": {c: at.stage for c, at in x["held"].sigma.items()}}
    q["defects"] = {c: v for (c, _), (v, _) in x["world"].items()}
    return tuple(o(q) for o in MEASURES)


def record(resolutions: Iterable[Mapping]) -> tuple[ex.Entry, ...]:
    """The run's own record: every event its resolutions raised, whole, as (Env(e), payload).

    ``resolutions`` are the resolutions' values, by ``"block.port"``, as :attr:`Play.resolutions` holds them.
    """
    return tuple(ex.entry(e) for v in resolutions for e in v["raise events.events"])


def measured(entries: Iterable[ex.Entry]) -> list[tuple[tuple, int]]:
    """The successive assessments (L(x̂_{n_j}), n_j), from the assessment events of the run's record."""
    return [z.payload["y"] for z in entries if z.env.kind == "measurement"]


def measured_from_replies(p: Play) -> list[tuple[tuple, int]]:
    """The same, from the replies to the assessments, each at the index its resolution processed."""
    out = []
    for x, v in zip(p.trajectory, p.resolutions):
        d, o = v["reply.result"].decision, v["reply.result"].move_result
        if isinstance(d, Permissible) and d.move.action == A_Y and o.kind in APPLIED:
            out.append((d.metrics.values, x["held"].n))
    return out


@dataclass(frozen=True)
class Window:
    """One window between assessments j-1 and j: the measured change, Exp_j and Res_j."""

    start: int
    end: int
    change: tuple
    expected: tuple
    residual: tuple


def windows(entries: Iterable[ex.Entry]) -> list[Window]:
    """Section 6.6's windows, from the run's record: estimates of actuated actions only."""
    entries = tuple(entries)
    actuated = {z.env.n for z in entries if z.env.kind == "actuation"}
    decisions = [z for z in entries if z.env.kind == "decision" and z.payload["estimate"]]
    est, out = {z.env.n: z.payload["estimate"].delta for z in decisions}, []
    for (l0, n0), (l1, n1) in pairwise(measured(entries)):
        deltas = [est[n] for n in est if n0 < n < n1 and n in actuated]
        expected = tuple(-sum(d[i] for d in deltas) for i in range(len(METRICS)))
        change = tuple(b - a for a, b in zip(l0, l1))
        out.append(Window(n0, n1, change, expected, tuple(c + e for c, e in zip(change, expected))))
    return out


@dataclass(frozen=True)
class Diagnosis:
    """Section 6.7's conditions as they held on one run, what followed, and what weakened the reading.

    A diagnostic, never a guarantee of the game and never an admission rule.
    """

    conditions: Mapping[str, bool]
    followed: Mapping[str, bool]
    weakened: Mapping[str, int]

    @property
    def failed(self) -> tuple[str, ...]:
        return tuple(c for c, held in self.conditions.items() if not held)


def diagnose(p: Play) -> Diagnosis:
    """The conditions of finite improvement, better-reply dynamics and the Lyapunov reading."""
    pots = [potential(ex_metrics(x)) for x in p.trajectory]
    hit = [potential(ex_metrics({**x, "world": outside(x["world"], s)})) for x, s in zip(p.trajectory, p.shocks)]  # fmt: skip
    actuated = {
        k
        for k, v in enumerate(p.resolutions)
        if (o := v["actuate.move_result"]) and o.kind in APPLIED
    }
    moves = {
        k: a for k, a in enumerate(p.ages) if p.resolutions[k]["decide.decision"].move.action != A_Y
    }
    ws, ys = windows(p.record), [potential(L) for L, _ in measured(p.record)]
    falls = [pots[k + 1] <= pots[k] for k in actuated if not p.shocks[k].change]
    conditions = {
        "actuations that change J∘ex lower it": all(falls),
        "no outside change raises J∘ex": all(h <= j for h, j in zip(hit, pots)),
        "better replies on current listings actuate": all(
            k in actuated for k, a in moves.items() if not a
        ),
        # Holds by construction (play caps each age at the lag): it records the
        # rig's assumption, not a test of it.
        "listings of bounded staleness": max(p.ages, default=0) <= p.floor.lag,
        "directional rules with ν = λ": all(nu == LAMBDA for nu in p.floor.queue.nu.values()),
        "λᵀRes_j ≤ 0 in every window": all(potential(w.residual) <= 0 for w in ws),
    }
    followed = {
        "J∘ex non-increasing": all(b <= a for a, b in pairwise(pots)),
        "measured potential non-increasing": all(b <= a for a, b in pairwise(ys)),
        "admissible equilibrium": not improving(p.floor, p.trajectory[-1]),
        "rest point under the rule": not offers(p.quiet, p.trajectory[-1]),
    }
    return Diagnosis(conditions, followed, {"wasted moves": len(set(moves) - actuated)})


def successor(ev: Evaluator, x: Mapping, actor: str, u: Act | None, w: Law | None = None) -> tuple:
    """x^u = (ξ, σ, y) after one resolution under ``u`` and the law ``w``; under ∅, (w(ξ), σ, y)."""
    shock = w(x["world"]) if w else Shock()
    if u is None:
        return outside(x["world"], shock), x["held"].sigma, x["held"].y
    nxt, _ = ev.resolve(x, ask(actor, u, shock))
    return nxt["world"], nxt["held"].sigma, nxt["held"].y


def _state(s: tuple, n: int = 0) -> dict:
    return {"world": s[0], "held": HeldState(s[1], s[2], n)}


def phi(ev: Evaluator, x: Mapping, actor: str, u: Act | None, w: Law | None = None) -> float:
    """Φ(x, u) = J(ex(x^u)) (6.4)."""
    return potential(ex_metrics(_state(successor(ev, x, actor, u, w))))


def utility(ev: Evaluator, x: Mapping, actor: str, u: Act | None, player: str) -> float:
    """A player's utility when ``actor`` proposes ``u``: minus J ∘ ex on the next state, common to all."""
    return -phi(ev, x, actor, u)


def _key(x: Mapping) -> tuple:  # the state up to tokens, y and the index
    return tuple(sorted((k, v) for k, (v, _) in x["world"].items())), tuple(x["held"].sigma.items())


def _candidates(x: Mapping, grants: frozenset) -> list[tuple[str, Act | None]]:
    """One actor per player type (Proposition 5) with its menu, the assessment and ∅."""
    rows = [("ana", u) for u in menu(MU["worker"], x, grants)]
    return [*rows, *(("cy", u) for u in [*menu(MU["reviewer"], x, grants), Act(A_Y), None])]


def reachable(floor: Floor) -> list[dict]:
    """The states the resolution reaches from x0 under every candidate and no outside change."""
    ev, seen, todo = _quiet(floor), {}, deque([x0()])
    while todo:
        x = todo.popleft()
        if (k := _key(x)) in seen:
            continue
        seen[k] = x
        todo.extend(
            _state(successor(ev, x, a, u)) for a, u in _candidates(x, _grants(ev)) if u is not None
        )
    return list(seen.values())


def marden(floor: Floor, states: list[dict], w: Law | None = None) -> Iterator[tuple]:
    """Each (x, u, Φ(x, u), Φ(x', u)), x' = x^u, with Φ(x', u) > Φ(x, u): where 6.4's condition fails."""
    ev = _quiet(floor)
    for x in states:
        for actor, u in _candidates(x, _grants(ev)):
            after = _state(successor(ev, x, actor, u, w), x["held"].n + 1)
            before, again = potential(ex_metrics(after)), phi(ev, after, actor, u, w)
            if again > before:
                yield x, u, before, again
