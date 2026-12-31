"""Section 4.8's minimal game, worked: a synthetic document review with three stages and two actions.

The game, :class:`Review`, declares:

- the domain: per case, ``text`` and ``note``; no derived variable; K_ext and Υ_D undeclared. X_k
  is not declared: no block checks a value's type, and the conditions read ``text`` as a string. DW
  is Wr below, each write to one case's variables, with no consistency scope beyond them and no
  refused-confirm outcome;
- the stages: drafting, review and accepted, S₀ = {drafting}; none has an AICC step. Θ = {open,
  closed}, and a position's status is open unless the action says closed. A held case starts at ∅,
  and ``write``, the start action, moves it into drafting;
- the actions, with P_a, then Aff_P, then τ, then Wr. Intake checks the parameter names only; their
  value types are not declared:
  - ``write`` (text, submit), at ∅ and drafting. It goes to review when ``submit`` is set at
    drafting, and to drafting otherwise. It writes ``text`` when given;
  - ``decide`` (verdict, note, edit), at review. On ``verdict = "accept"`` it goes to (accepted,
    closed), and to drafting otherwise. It writes ``note``, and ``text`` to the value of ``edit``;
- the write scopes: drafting {text}, review {note}, accepted ∅. An edit at review is refused;
- the guards, each reading the case's ``text`` from the observation (C-K2):
  - ``decide`` MUST ``has_text``, that the text is not empty;
  - ``write`` SHOULD NOT ``too_long``, that the text read before the write is over 280 chars;
- E_P: ``stage entered``, raised when an actuation changes the case's stage. E_D: no kind is declared,
  and no write raises one; an outside change the adapters reported would raise one event, but they
  report none. No E_D kind is logged;
- E_B, as spec 2.4 lists them: refusals, decisions and actuations, and the assessment where a
  metric is declared. Raise events here raises decision, actuation and refusal events. Each check's
  verdict and reads travel in the decision's payload d, and no separate check event is raised;
- null parts:
  - roles: role assignment gives {none}, and role check allows;
  - the metric part: no metrics, no assessment ``a_y``, no rules;
  - ledger: ledger rules and the pipeline are dropped;
- couplings: C-K2 alone, with C-K1 and C-K3 to C-K6 null with their parts. ``Review(coupled=False)``
  is the positions-only variant, with C-K2 null too: no reads, writes or scopes. By default it also
  drops the guards. ``Review(guards=GUARDS, coupled=False)`` keeps them, and they then cannot be
  determined, as spec 4.8 reads it.

The rig, :class:`Desk`, binds:

- request, to the agent, and the disturbance input, to the world and the systems of record;
- identify, to a toy authority over a fixed token table (ana and ben, whose claims go unused);
- observation and actuate, to an in-memory record of ``(value, token)`` per case and variable, standing in
  for the systems of record:
  - the adapters read the variables the guards read;
  - Aff_S: the systems of record afford every action, and observation reports that;
  - the adapters report no outside change;
  - actuate stale-tests the positions and tokens read;
- verbose persistence, its hookup bound (the default): every event persisted whole to the store S_χ
  (``store``). Each entry's versions in force map ``document review`` to ``1``.

The held cases C and x₀ come from the run's initial state. Everything is synthetic.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import ClassVar

from functional import base as ex
from functional import byoo as b
from functional.base import ALLOWED, Event, HeldState, MoveResult, Permissible, Pos, Read, instant
from functional.model import Binding, Filling, NullFill

VERSION = "1"
"""The game's version, in force in every entry it persists."""
K = ("text", "note")
"""The domain's variables, held per case."""
PARAMS = {"write": {"text", "submit"}, "decide": {"verdict", "note", "edit"}}
"""The actions A, each with its parameters P_a."""
AFFORDED = {None: {"write"}, "drafting": {"write"}, "review": {"decide"}, "accepted": set()}
"""Aff_P by stage, None for no case yet: write starts a case in drafting, the entry stage."""
SCOPE = {"drafting": {"text"}, "review": {"note"}, "accepted": set()}
"""The write scope of each stage, which has no AICC step."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """τ_a: write keeps or starts a draft, or submits it; decide accepts it or sends it back."""
    if action == "write":
        submit = at and at.stage == "drafting" and p.get("submit")
        return Pos("review") if submit else Pos("drafting")
    return Pos("accepted", status="closed") if p.get("verdict") == "accept" else Pos("drafting")


def declared_writes(action: str, p: Mapping[str, object]) -> dict[str, object]:
    """The values a move declares for its writes; Wr(a, p) is their variables."""
    if action == "write":
        return {"text": p["text"]} if "text" in p else {}
    return {"note": p.get("note", ""), **({"text": p["edit"]} if "edit" in p else {})}


def has_text(x: ex.Belief) -> bool | None:
    """The case's text is not empty; cannot be determined if it was not read."""
    r = x.observation.get((x.case, "text"))
    return None if r is None else bool(r.value)


def too_long(x: ex.Belief) -> bool | None:
    """The case's text runs over 280 characters."""
    r = x.observation.get((x.case, "text"))
    return None if r is None else len(str(r.value)) > 280


Guards = Mapping[str, tuple[tuple[str, Callable[[ex.Belief], bool | None]], ...]]
GUARDS: Guards = {"decide": (("MUST", has_text),), "write": (("SHOULD NOT", too_long),)}
"""guard(a): pairs of a strength and a condition."""
K_PHI = {"has_text": {"text"}, "too_long": {"text"}}
"""The variables each condition reads (C-K2)."""


@dataclass(frozen=True)
class Review:
    """The game: the domain, the process and, unless ``coupled`` is false, C-K2.

    Its guards are :data:`GUARDS` by default, and none in the positions-only variant, whose
    conditions may read no domain variable.
    """

    guards: Guards = None  # type: ignore[assignment]
    coupled: bool = True

    def __post_init__(self) -> None:
        if self.guards is None:
            object.__setattr__(self, "guards", GUARDS if self.coupled else {})

    def writes(self, action: str, p: Mapping[str, object]) -> dict[str, object]:
        """The declared write values; none with C-K2 null."""
        return declared_writes(action, p) if self.coupled else {}

    def reads(self) -> set[str]:
        """The variables the conditions read, which observation reads; none with C-K2 null."""
        named = {phi.__name__ for g in self.guards.values() for _, phi in g}
        return {k for n in named for k in K_PHI.get(n, ())} if self.coupled else set()

    def scope(self, at: Pos | None, action: str, p: Mapping[str, object]) -> set[str]:
        """Sc at the position: the stage's, or at no case the scope of τ_a(∅, p) (C-K2.5, C-K2.6)."""
        return SCOPE[(at or tau(action, None, p)).stage] if self.coupled else set()

    def intake(self, i: Mapping) -> dict:
        d, found = i["draft"], []
        if d.action not in PARAMS:
            found = [("undeclared action", d.action)]
        elif not set(d.params) <= PARAMS[d.action]:
            found = [("malformed draft", d.action)]
        elif d.case not in i["held"].sigma:
            found = [("case not held", d.action)]
        verdict = ex.refused(found) if found else ALLOWED
        return {"move": None if found else d, "verdict": verdict}

    def state_check(self, i: Mapping) -> dict:
        u = i["move"]
        if u is None or i["positions"] is None:
            return {"verdict": ex.SKIPPED}
        at, found, warn = i["positions"].get(u.case), [], []
        if u.action not in AFFORDED[at and at.stage] or not i["afforded"]:
            found.append(("not afforded", u.action))
        if beyond := set(self.writes(u.action, u.params)) - self.scope(at, u.action, u.params):
            found += [("not admissible", k) for k in sorted(beyond)]
        x = ex.Belief(u.case, i["positions"], i.get("observation", {}), None)
        for strength, phi in self.guards.get(u.action, ()):
            v, soft = phi(x), strength.startswith("SHOULD")
            if v is None or v == strength.endswith("NOT"):
                kind = (
                    "cannot be determined" if v is None else "not met" if soft else "not admissible"
                )
                (warn if soft else found).append((kind, phi.__name__))
        keys = [(u.case, k) for k in sorted(self.reads())]  # a record absent when read has token 0
        tokens = {key: r.token if (r := x.observation.get(key)) else 0 for key in keys}
        kw = {"warnings": tuple(warn), "reads": {"positions": x.positions, "tokens": tokens}}
        return {"verdict": ex.refused(found, **kw) if found else ex.Ruling("allowed", **kw)}

    def advance(self, i: Mapping) -> dict:
        d, o, held = i["decision"], i["move_result"], i["held"]
        sigma = dict(held.sigma)
        if ex.moved(held, d, o):
            u = d.move
            sigma[u.case] = tau(u.action, held.sigma[u.case], u.params)
        return {
            "held": HeldState(sigma, held.y, held.n + 1, ex.spend(held, d, o))
        }  # n counts the actions processed

    def raise_events(self, i: Mapping) -> dict:
        d, o, after = i["decision"], i["move_result"], i["held_after"]
        who = (after.n - 1, i["actor"], i["roles"] if i["actor"] else None)  # unverified: no roles
        case = d.move.case if d.move else None
        events = [
            Event(
                "decision",
                case,
                *who,
                {"decision": d, "estimate": i["estimate"]} | ex.move_field(o),
            )
        ]
        if o is not None and o.kind == "applied":
            now = after.sigma[case]
            events.append(Event("actuation", case, *who, {"move_result": o, "position": now}))
            if (d.reads["positions"][case] or Pos("")).stage != now.stage:
                events.append(Event("stage entered", case, *who, {"stage": now.stage}))  # E_P
        elif isinstance(d, ex.Refusal):
            events.append(Event("refusal", case, *who, {"decision": d, "move_result": o}))
        events += ex.reported(i["reports"], after.n - 1)  # E_D, from W-53
        return {"events": tuple(events)}

    def filling(self) -> Filling:
        """The game's filling of byoo's resolution."""
        fills = {"intake": self.intake, "state check": self.state_check, "advance": self.advance}
        fills |= {"raise events": self.raise_events, "ledger rules": None}
        fills |= {"role assignment": NullFill("{none}"), "role check": NullFill("allowed")}
        fills |= {"measure inputs": NullFill("no question"), "metric evaluation": NullFill("none")}
        fills |= {"rule check": NullFill("allowed")}
        null = ("role", "metric", "ledger")
        return Filling(
            b.RESOLUTION, "document review", fills, null, () if self.coupled else ("C-K2",)
        )


def _token(world: Mapping, key: tuple[str, str]) -> int:
    return world.get(key, (None, 0))[1]


def _put(world: dict, key: tuple[str, str], value: object) -> None:
    world[key] = (value, _token(world, key) + 1)  # any change to a record changes its token


TOKENS = {"tok-ana": ex.Who("ana", ("author",)), "tok-ben": ex.Who("ben", ("reviewer",))}
"""The toy authority's fixed token table."""


@dataclass
class Desk:
    """The rig: an authority, adapters and systems of record in memory, and the persisting hookup."""

    versions: ClassVar[Mapping[str, str]] = {"document review": VERSION}
    """The versions in force its entries carry."""

    review: Review = field(default_factory=Review)
    tokens: Mapping[str, ex.Who] = field(default_factory=lambda: TOKENS)
    store: list[ex.Entry] = field(default_factory=list)
    """The verbose store S_χ: every event persisted whole, as (Env(e), payload)."""

    def identify(self, i: Mapping) -> dict:
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = self.tokens.get(i["credential"])
        verdict = ALLOWED if who else ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": verdict}

    def observation(self, i: Mapping) -> dict:
        u, held, world = i["move"], i["held"], i["world"]
        if u is None or ex.ended(i["after"]):
            return dict.fromkeys(("positions", "observation", "last", "afforded", "reports"))
        keys = [(u.case, k) for k in sorted(self.review.reads()) if (u.case, k) in world]
        last = None if held.y is None else held.y[1]
        obs = {
            key: Read(*world[key], "documents", held.n, "document lookup", instant(held.n))
            for key in keys
        }
        out = {"positions": dict(held.sigma), "observation": obs, "last": last, "afforded": True}
        return out | {"reports": ()}  # the adapters report no outside change

    def actuate(self, i: Mapping) -> dict:
        d, held, shock, world = i["decision"], i["held"], i["disturbance"], dict(i["world"])
        for key, value in shock.change.items():  # w: outside change, which byoo never overwrites
            _put(world, key, value)
        if not isinstance(d, Permissible):
            return {"move_result": None, "world": world}
        if ex.repeated(held, d.move):  # an identity spent: actuate nothing (C-B5.26)
            return {"move_result": ex.first_move(held, d.move), "world": world}
        u = d.move
        writes = self.review.writes(u.action, u.params)
        moved = any(held.sigma.get(c) != at for c, at in d.reads["positions"].items())
        stale = moved or any(_token(world, k) != t for k, t in d.reads["tokens"].items())
        before = held.sigma.get(u.case)
        after = (
            tau(u.action, before, u.params) if u.case is not None and u.action in PARAMS else None
        )  # a declared action of a case
        change = ex.declared_change(writes, after, False)
        kind = ex.actuation_state(bool(change), shock.disposition != "answer", stale)
        if kind != "applied":
            return {"move_result": MoveResult(kind), "world": world}
        for k, value in writes.items():
            _put(world, (u.case, k), value)
        move_result = MoveResult(kind, tuple(sorted(writes)))
        return {"move_result": move_result, "world": world}

    def persist(self, i: Mapping) -> dict:
        entries = tuple(ex.entry(e, versions=self.versions) for e in i["events"])
        self.store.extend(entries)
        return {"entries": entries}

    def binding(self) -> Binding:
        """The rig's binding of the game's filling."""
        binds = {"request": "the agent", "disturbance input": "the world and the systems of record"}
        binds |= {
            "identify": self.identify,
            "observation": self.observation,
            "actuate": self.actuate,
        }
        binds |= {"oracle calls": NullFill("the empty family"), "ledger pipeline": None}
        binds["verbose persistence"] = self.persist
        return Binding(self.review.filling(), "desk", binds)
