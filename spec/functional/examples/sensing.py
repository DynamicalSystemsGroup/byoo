"""A sensor-anomaly game, worked on the evaluator: surprise handled by the ontologies, with no machinery.

The game, :class:`Watch`, declares:

- the domain, per case, one monitored quantity (a tank level, a real):
  - ``reading_a`` and ``reading_b``: two sensors' readings, which only the world changes;
  - ``accepted``: the value byoo last accepted.

  K_ext = {reading_a, reading_b}. Υ_D is undeclared, and no block reads it, so whether a reading is
  surprising is the game's own judgement, through its conditions. DW is Wr below, one write to one
  case's variable, with no consistency scope beyond it and no refused-confirm status;
- the stages: monitoring and corroborating, S₀ = {monitoring}; no AICC step; Θ = {open}. No start
  action is declared: x₀ holds each case at monitoring (DEP-19);
- the actions, none with parameters (P_a = ∅), with Aff_P, then τ, then Wr:
  - ``accept``, at monitoring: to monitoring. It writes ``accepted``, which δ sets to reading_a;
  - ``flag``, at monitoring: to corroborating;
  - ``confirm``, at corroborating: to monitoring. It writes ``accepted``, which δ sets to reading_a;
  - ``reject``, at corroborating: to monitoring, writing nothing, so the last accepted value stands;
- the write scopes: monitoring and corroborating, {accepted};
- the conditions, on the case's records in the observation (C-K2):
  - ``anomalous``: reading_a differs from accepted by more than the plausible change, 5;
  - ``corroborated``: reading_b lies within 1 of reading_a;
  - ``contradicted``: reading_b does not;
- the guards: ``accept`` MUST NOT anomalous; ``flag`` MUST anomalous; ``confirm`` MUST corroborated;
  ``reject`` MUST contradicted. A surprising reading thus refuses acceptance and affords
  corroboration, and the position moves only when an action actuates. Until sensor b gives a reading,
  confirm and reject cannot be determined, and the case waits at corroborating;
- the role watch officer, with μ mapping the claim ``watch`` to it, granted every action at every
  stage (C-K1);
- the metric part null: no metrics, no assessment ``a_y`` and no rules, so C-K3 and C-K4 are null;
- E_P: ``flagged``, raised on flag's actuation. E_D: ``reading reported``, raised by each adapter's
  report of a changed reading (W-53), one event per report, provenance observed. No write raises an
  E_D kind;
- E_B, as spec 2.4 lists them: decisions, refusals, actuations and the assessment (none here).
  Raise events raises decision, actuation and refusal events, each check's verdict and reads inside d;
- the ledger, every named kind to the watch log:
  - decision (N_B), with its move;
  - flagged (N_P; Log reads σ before the resolution, C-K5);
  - reading reported (N_D; Log reads ξ̂, C-K6), with each read's value, source and time;
- couplings: C-K1, C-K2, C-K5 and C-K6. C-K3 and C-K4 go with the metric part.

The rig, :class:`Post`, binds:

- request, to the agent, the disturbance input, to the world and the systems of record, and the receipt input, to the actuators;
- identify, to a toy authority over a fixed token table: wes (``watch``);
- observation and actuate, to an in-memory record of ``(value, token)`` per case and variable:
  - sensor a and sensor b are each reading's source. The adapters remember each reading's token,
    and report a change as ``reading reported`` the first time they see it;
  - observation reads what K_φ names for the move's case, and each reported reading for Log;
  - Aff_S: the systems of record afford every action, and observation reports that;
  - actuate stale-tests the positions and tokens read, then applies δ;
- oracle calls, null-filled with the empty family;
- the watch log.

Everything is synthetic.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from functional import base as ex
from functional import byoo as b
from functional.base import ALLOWED, Event, HeldState, MoveResult, Permissible, Pos, Read, instant
from functional.model import Binding, Filling, NullFill

VERSION = {"sensing": "1"}
"""The game's version, in force in every entry the rig makes."""
K_EXT = ("reading_a", "reading_b")
SOURCE = {"reading_a": "sensor a", "reading_b": "sensor b", "accepted": "watch record"}
"""Each record's system of record: the adapters read each reading from its own sensor."""
AFFORDED = {"monitoring": {"accept", "flag"}, "corroborating": {"confirm", "reject"}}
MOVES = {"accept": "monitoring", "flag": "corroborating", "confirm": "monitoring"}
MOVES["reject"] = "monitoring"
WR = {"accept": {"accepted"}, "confirm": {"accepted"}}
SCOPE = {"monitoring": {"accepted"}, "corroborating": {"accepted"}}
PLAUSIBLE, ACCEPTABLE_RANGE = 5.0, 1.0
"""The largest plausible change from the accepted value, and the corroboration's acceptable range."""


def _values(x: ex.Belief, *keys: str) -> tuple | None:
    v = [(r := x.observation.get((x.case, k))) and r.value for k in keys]
    return None if None in v else tuple(v)


def anomalous(x: ex.Belief) -> bool | None:
    """reading_a differs from accepted by more than the plausible change."""
    v = _values(x, "reading_a", "accepted")
    return None if v is None else abs(v[0] - v[1]) > PLAUSIBLE


def corroborated(x: ex.Belief) -> bool | None:
    """reading_b lies within the acceptable range of reading_a."""
    v = _values(x, "reading_a", "reading_b")
    return None if v is None else abs(v[0] - v[1]) <= ACCEPTABLE_RANGE


def contradicted(x: ex.Belief) -> bool | None:
    """reading_b lies outside the acceptable range of reading_a."""
    v = corroborated(x)
    return None if v is None else not v


GUARDS = {"accept": (("MUST NOT", anomalous),), "flag": (("MUST", anomalous),)}
GUARDS |= {"confirm": (("MUST", corroborated),), "reject": (("MUST", contradicted),)}
K_PHI = {"anomalous": ("reading_a", "accepted"), "corroborated": ("reading_a", "reading_b")}
K_PHI["contradicted"] = K_PHI["corroborated"]
MU = {"watch": {"watch officer"}}
GRANTS = frozenset(("watch officer", a, "*") for a in MOVES)
LOG = dict.fromkeys(("decision", "flagged", "reading reported"), "watch log")
"""The named kinds, N_B, N_P and N_D, each with its store."""


@dataclass(frozen=True)
class Watch:
    """The game: the domain, the process, the roles and the ledger slot; the metric null."""

    def reads(self, u: ex.Act) -> list[tuple[str, str]]:
        """The variables K_φ names for the move's case."""
        return sorted({(u.case, k) for _, phi in GUARDS[u.action] for k in K_PHI[phi.__name__]})

    def intake(self, i: Mapping) -> dict:
        # a spent identity is not decided again
        if (r := ex.earlier(i["held"], i["draft"], logs=True)) is not None:
            return r
        d, found = i["draft"], []
        if d.action not in MOVES:
            found = [("undeclared action", d.action)]
        elif d.params:
            found = [("malformed draft", d.action)]
        elif d.case not in i["held"].sigma:
            found = [("case not held", d.action)]
        return {
            "move": None if found else d,
            "verdict": ex.refused(found) if found else ALLOWED,
        }

    def role_assignment(self, i: Mapping) -> dict:
        a = i["actor"]  # ρ(α): the union of μ over the claims
        return {"roles": a and frozenset(r for c in a.claims for r in MU.get(c, ()))}

    def role_check(self, i: Mapping) -> dict:
        u, roles, positions = i["move"], i["roles"], i["positions"]
        if u is None or roles is None or positions is None:
            return {"verdict": ex.SKIPPED}
        if ex.granted(GRANTS, roles, u.action, "*"):
            return {"verdict": ALLOWED}
        return {"verdict": ex.refused([("not permissible to the role", u.action)])}

    def state_check(self, i: Mapping) -> dict:
        u = i["move"]
        if u is None or i["positions"] is None:
            return {"verdict": ex.SKIPPED}
        at, found = i["positions"][u.case], []
        if u.action not in AFFORDED[at.stage] or not i["afforded"]:
            found.append(("not afforded", u.action))
        found += [("not admissible", k) for k in sorted(WR.get(u.action, set()) - SCOPE[at.stage])]
        x, why = ex.Belief(u.case, i["positions"], i["observation"], None), {}
        for strength, phi in GUARDS[u.action]:
            if gone := ex.unknown_reason(x.observation, u.case, K_PHI[phi.__name__]):
                why[phi.__name__] = gone  # the mark reads as cannot be determined (C-P2.6)
            if (v := None if gone else phi(x)) is None or v == strength.endswith("NOT"):
                kind = "cannot be determined" if v is None else "not admissible"
                found.append((kind, phi.__name__))
        tokens = {k: r.token if (r := x.observation.get(k)) else 0 for k in self.reads(u)}
        kw = {"reads": {"positions": {u.case: at}, "tokens": tokens}, "reasons": why}
        return {"verdict": ex.refused(found, **kw) if found else ex.Ruling("allowed", **kw)}

    def advance(self, i: Mapping) -> dict:
        d, o, held = i["decision"], i["move_result"], i["held"]
        sigma = dict(held.sigma)
        if ex.moved(d, o) or ex.sent(d, o):
            sigma[d.move.case] = Pos(MOVES[d.move.action])
        return {"held": ex.advanced(held, d, o, sigma, held.y)}

    def raise_events(self, i: Mapping) -> dict:
        # a repeat raises its decision event alone
        if (events := ex.repeat_events(i)) is not None:
            return {"events": events}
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
        if o is not None and o.kind == "applied":
            actuation = {"move_result": o, "position": after.sigma[case]}
            events.append(Event("actuation", case, *who, actuation))
            if u.action == "flag":  # E_P
                events.append(Event("flagged", case, *who, {"decision": d}))
        elif isinstance(d, ex.Refusal):
            events.append(Event("refusal", case, *who, {"decision": d, "move_result": o}))
        return {"events": (*events, *ex.reported(i["reports"], after.n - 1))}  # E_D, from W-53

    def ledger_rules(self, i: Mapping) -> dict:
        positions, obs, out = i["positions"] or {}, i["observation"] or {}, []
        for e in (e for e in i["events"] if e.kind in LOG):
            if e.kind == "decision":
                payload = {"move": e.payload["decision"].move}
            elif e.kind == "flagged":  # Log reads σ before the resolution (C-K5)
                payload = {"from": positions.get(e.case)}
            else:  # Log reads ξ̂ (C-K6): each reported read, with its source and time
                reads = {k: obs[(e.case, k)] for k in e.payload}
                payload = {k: (r.value, r.source, r.time) for k, r in reads.items()}
            out.append((e, payload, (LOG[e.kind],)))
        return {"payloads": tuple(out)}

    def filling(self) -> Filling:
        """The game's filling of byoo's resolution: the metric part null."""
        names = ("intake", "role assignment", "role check", "state check", "advance")
        fills = {n: getattr(self, n.replace(" ", "_")) for n in (*names, "raise events")}
        fills |= {"ledger rules": self.ledger_rules, "measure inputs": NullFill("no question")}
        fills |= {"metric evaluation": NullFill("none"), "rule check": NullFill("allowed")}
        return Filling(b.RESOLUTION, "sensing", fills, ("metric",))


def _put(world: dict, key: tuple[str, str], value: object) -> None:
    world[key] = (value, world.get(key, (None, 0))[1] + 1)  # any change moves the record's token


TOKENS = {"tok-wes": ex.Who("wes", ("watch",))}


def x0(a: float = 10.0, b: float = 10.0, accepted: float = 10.0) -> dict:
    """One tank, c1, at monitoring, each record with token 1."""
    values = {"reading_a": a, "reading_b": b, "accepted": accepted}
    world = {("c1", k): (v, 1) for k, v in values.items()}
    return {"world": world, "held": HeldState({"c1": Pos("monitoring")})}


@dataclass
class Post:
    """The rig: an authority, two sensors' adapters, systems of record and the watch log in memory."""

    versions = VERSION
    """The versions in force its entries carry."""
    watch: Watch = field(default_factory=Watch)
    stores: dict[str, list[ex.Entry]] = field(default_factory=lambda: {"watch log": []})
    seen: dict[tuple[str, str], int] = field(default_factory=dict)
    """The adapters' memory: the token each reading had when they last looked."""

    def identify(self, i: Mapping) -> dict:
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = TOKENS.get(i["credential"])
        verdict = ALLOWED if who else ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": verdict}

    def observation(self, i: Mapping) -> dict:
        u, held, world = i["move"], i["held"], i["world"]
        if u is None or ex.ended(i["after"]):
            return dict.fromkeys(("positions", "observation", "last", "afforded", "reports")) | {
                "status": {}
            }
        ext = {key: t for key, (_, t) in world.items() if key[1] in K_EXT}
        news = sorted(key for key, t in ext.items() if self.seen.get(key, t) != t)
        self.seen |= ext  # a reading first seen now is not a change
        reports = tuple(ex.Report("reading reported", c, {k: world[c, k][0]}) for c, k in news)
        keys = {*self.watch.reads(u), *news}  # with Log's reads of each reported reading
        obs = {
            k: Read(  # no record of a reading or the accepted value is unknown: the mark, token 0
                *world.get(k, (ex.UnknownFact(f"an unknown fact: no record of {k[1]!r}"), 0)),
                SOURCE[k[1]],
                held.n,
                "level reading",
                instant(held.n),
            )
            for k in sorted(keys)
        }
        out = {"positions": dict(held.sigma), "observation": obs, "afforded": True}
        return out | {
            "last": None if held.y is None else held.y[1],
            "reports": reports,
            "status": {},
        }

    def actuate(self, i: Mapping) -> dict:
        d, held, shock, world = i["decision"], i["held"], i["disturbance"], dict(i["world"])
        for key, value in shock.change.items():  # w: outside change, never overwritten
            _put(world, key, value)
        if not isinstance(d, Permissible):
            return {"move_result": None, "world": world}
        u, written = d.move, tuple(sorted(WR.get(d.move.action, ())))
        moved = any(held.sigma.get(c) != at for c, at in d.reads["positions"].items())
        stale = moved or any(world.get(k, (None, 0))[1] != t for k, t in d.reads["tokens"].items())
        after = Pos(MOVES[u.action]) if u.action in MOVES else None
        change = ex.declared_change(dict.fromkeys(written), after, False)
        kind = ex.actuation_state(bool(change), shock.disposition != "receipt", stale)
        if kind != "applied":
            return {"move_result": MoveResult(kind), "world": world}
        if written:  # δ: accepted takes reading_a, which the check read and the stale test covers
            _put(world, (u.case, "accepted"), world[(u.case, "reading_a")][0])
        return {
            "move_result": MoveResult(kind, written),
            "world": world,
        }

    def ledger_pipeline(self, i: Mapping) -> dict:
        entries = []
        for e, payload, stores in i["payloads"]:
            entries.append(z := ex.entry(e, payload, versions=VERSION))
            for s in stores:
                self.stores[s].append(z)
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
        binds |= {"oracle calls": NullFill("the empty family")}
        binds |= {"ledger pipeline": self.ledger_pipeline}
        return Binding(self.watch.filling(), "post", binds)
