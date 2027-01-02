"""The extended fishery applied through the node (WP36-E1b; D-2): its run, its authority, its sequences.

Phase 3 proof, not the base (R-18 as 02:21 reads it).

E1a's declaration (``declaration.py``) runs on WP33's bindings through the harness WP33 and WP35 left in
``notes/mission-3/research/reuse/roundtrip/coverage/``, imported and not edited: the carrier (entry drops the
credential and tags the actor and roles), the actuator worker under (g) with its cursor (``c8.py``), the
replay of the stored blocks (``c6.replayed``) and the listing as a query (``queries.py``). This module adds:

- **the run**: the three cases on one emulated world, the four gauges, the actuator, and a ledger of
  landings, restocks and refusals, each chain with its head, kept here;
- **the authority**, a stand-in for C-B4 (no credential may be used): it issues a credential to each actor
  E1a names, with that actor's claims, and gives exactly one of C-B4.1's replies for a credential;
- **several rules per action** (C-K4.3, C-K4.7): the rule check judges every rule bound to the action on
  ``spec/``'s estimate, admits the move only if each holds, and names each broken rule. ``spec/``'s
  ``Action.rule`` holds one, so ``GAME``, the base, is ``spec/`` alone, and ``APPLIED`` is the game with
  this rule check, which the node runs;
- **the sequences**, and the module registered as ``sequences.extended_fishery`` so that the harness's
  loaders find its game (``GAME``), sequences and default credential.

The engine here is the filling that settles a write by a later receipt (MISSION-3-decisions, 12:13 and
16:07): a write is replied to queued, the worker acts on the emulated world outside the block, and its
receipt, a later item, settles it. ``python applied.py`` runs the three runs and prints their lines.
"""

import dataclasses
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "research" / "reuse" / "roundtrip" / "coverage")]

import actors
import c8
import carrier
import compare
import declaration as d
import queries
from contract_examples import fishery as f
from functional import base as ex
from functional.base import Who
from functional.evaluate import Evaluator
from game_app import Game
from logical import components
from logical.components import BASE
from logical.declarations import A_Y, EventKind, LogRule
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

sys.modules["sequences.extended_fishery"] = sys.modules[__name__]
NAME = "extended_fishery.season"
ISSUER, DOWN = "https://authority.test", "tok-down"
"""The stand-in authority's issuer, and the credential that stands for the authority down (C-B4.2)."""


class Authority:
    """C-B4's stand-in: it issues each actor a credential and checks one, giving a verified actor
    (issuer and subject, C-B4.3) with its claims, not verified, or cannot be determined (C-B4.1)."""

    def __init__(self):
        self.issued = {}

    def issue(self, subject):
        self.issued[token := f"tok-{subject}"] = subject
        return token

    def identify(self, i):
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        if i["credential"] == DOWN:
            return {"actor": None, "verdict": ex.refused([("authority unreachable", "credential")])}
        c = i["credential"]  # a credential of no text is not verified, never a crash (C-B4.1)
        if (subject := self.issued.get(c) if isinstance(c, str) else None) is None:
            return {
                "actor": None,
                "verdict": ex.refused([("credential not verified", "credential")]),
            }
        return {"actor": Who(f"{ISSUER}#{subject}", d.ACTORS[subject]), "verdict": ex.ALLOWED}


AUTHORITY = Authority()
SAID = [*map(AUTHORITY.issue, d.ACTORS), "tok-stranger", DOWN]
CREDENTIAL = "tok-warden"
EVENTS = (
    EventKind("landed", action="harvest", fields=("haul", "position")),
    EventKind("restocked", action="restock", fields=("amount", "position")),
)
LEDGER = (
    LogRule("landed", "ledger", ("haul", "position")),
    LogRule("restocked", "ledger", ("amount", "position")),
    LogRule("refusal", "ledger", ("decision", "move_result")),
)
MALFORMED = "malformed measure output"
SLOW = {"slow_recovery": d.FourthForm("slow_recovery", (0.0, 1.0), 0.25, 2.0)}
"""A second fourth-form rule, bound beside ``recovery`` in the rules run only."""


def several(decl, plain, rules, entries):
    """The rule check over every rule bound to the move's action (C-K4.7): ``plain``, ``spec/``'s, on the
    universal inform-only rule, then each bound rule on the same estimate; refused naming each broken one."""
    d.check_rules(decl, rules, d.UNIVERSAL, entries)  # C-K4.3's refusals at assembly

    def fill(i):
        out, u, est = plain(i), i["move"], i["estimate"]
        a = u and decl.action(u.action)
        bound = (*entries.get(u.action, ()), *d.UNIVERSAL) if a else ()
        if isinstance(est, ex.Ruling) and out["verdict"].status == "allowed":
            # malformed under every form (C-B2.4); the rest where a bound rule refuses (C-K4.7)
            strict = any(getattr(rules[n], "form", None) != "inform only" for n in bound)
            if no := [(k, n) for k, n in zip(est.kinds, est.names) if strict or k == MALFORMED]:
                return {"verdict": ex.refused(no, reasons=est.reasons)}
        if not (isinstance(est, ex.Estimated) and a and a.kind == "write"):
            return out
        if out["verdict"].status != "allowed":
            return out
        broken = [n for n in bound if not d.holds(rules[n], est.delta)]
        reads = est.reads if decl.rule_reads else {}
        no = ex.refused([("improvement rule broken", n) for n in broken], reads=reads)
        return {"verdict": no} if broken else out

    return fill


def readable(decl, calls):
    """``calls`` with each numeric metric input of the fishery's cases no read gave, or of no form (not a finite
    number), read first as the unknown mark naming it: its measure is not called and the estimate cannot be determined
    (C-P2.6; base defect 29, ``spec/``'s side); malformed measure output stays the measure's (C-B2.4). Another case's
    inputs, such as a report's, which no measure reads, are left alone."""

    def one(c, k, v):
        fit = isinstance(v, ex.UnknownFact) or type(v) in (int, float) and abs(v) < float("inf")
        bad = not fit and c in d.CASES and (decl.shape or {}).get(k) in (int, float)
        why = "not read" if v is None else "of no form"
        return ex.UnknownFact(f"the input {k!r} of {c!r} is {why}") if bad else v

    def marked(inputs):
        return inputs and tuple(
            {c: {k: one(c, k, v) for k, v in row.items()} for c, row in m.items()} for m in inputs
        )

    def fill(i):
        if isinstance(q := i["questions"], ex.Questions):
            i = {**i, "questions": q._replace(now=marked(q.now), as_if=marked(q.as_if))}
        return calls(i)

    return fill


def regrowth(values, t):
    return {(c, "stock"): f.grown({"stock": values[(c, "stock")]}, 1)["stock"] for c in d.CASES}


class Run:
    """One run: the emulated world of three cases, the game bound to it, the ledger kept here; with
    ``rules`` (the rules and their binding) the application's rule check in place of ``spec/``'s.
    ``shaped`` turns E1a's declaration into the run's (WP36-E2's slots), and ``fills`` maps a fill's
    name to ``(declaration, spec/'s fill) -> fill``, bound in its place (E2's estimate); ``rules``
    overrides a rule check ``fills`` names. ``slot`` is the ledger slot's rules and event kinds, by default
    the class's, and ``reports`` maps a gauge to the kind it reports a changed reading as (WP36-E4's
    ledger). A subclass may add to what a run binds: its gauges, ledger rules, event kinds, held cases
    and measures below, and its world (:meth:`made`; WP36-E3b)."""

    GAUGES, LEDGER, EVENTS, CASES, MEASURES = d.GAUGES, LEDGER, EVENTS, d.CASES, d.MEASURES

    def __init__(self, rules=None, shaped=None, fills=(), slot=None, reports=()):
        decl = d.extended() if shaped is None else shaped(d.extended())
        ledger, events = slot or (self.LEDGER, self.EVENTS)
        self.decl = dataclasses.replace(decl, ledger=ledger, events=events)
        self.world, self.ledger, self.heads = self.made(), [], {}
        told = dict(reports)
        sensors = [
            Sensor(n, self.world, r, procedure=p, reports=told.get(n))
            for n, (r, p) in self.GAUGES.items()
        ]
        b = emulated_bind(
            self.decl,
            sensors,
            Actuator(self.decl, self.world, alias=d.ALIAS),
            components.Custodian(AUTHORITY.identify, self.pipeline),
            oracle_calls=readable(self.decl, components.oracle_calls(self.MEASURES)),
        )
        wraps = dict(fills)
        if rules is not None:
            wraps["rule check"] = lambda decl, plain: several(decl, plain, *rules)
        if wraps:
            got = b.filling.fills
            got = {**got, **{k: w(self.decl, got[k]) for k, w in wraps.items()}}
            b = dataclasses.replace(b, filling=dataclasses.replace(b.filling, fills=got))
        self.ev = Evaluator(b, **BASE)
        self.x = {"world": {}, "held": ex.HeldState(dict.fromkeys(self.CASES))}

    def made(self):
        """The run's emulated world."""
        return EmulatedWorld(d.RECORDS, dynamics=regrowth)

    def pipeline(self, i):
        entries = []
        for e, payload, _ in i["payloads"]:
            entries.append(z := ex.entry(e, payload, predecessor=self.heads.get(e.case)))
            self.heads[e.case] = z.env.hash
        self.ledger.extend(entries)
        return {"entries": tuple(entries)}

    def grow(self):
        self.world.apply(self.world.disturbance())


def reading(v):
    """The stock the call's case read, or on an assessment each metric and whether it lies out of range."""
    act, decision = v["request.draft"], v["reply.result"].decision
    if act.action == A_Y:
        if (m := getattr(decision, "metrics", None)) is None:
            return None
        names = [x.name for x in d.extended().metric.metrics]
        shown = zip(names, m.values, m.within, strict=True)
        return " ".join(f"{n}={x:g}" + " out" * (not ok) for n, x, ok in shown)
    # a case of no text: spec/'s refusal, and no reading (the 09:55 rule)
    if not isinstance(act.case, str | None):
        return None
    seen = (v["observation.observation"] or {}).get((act.case, "stock"))
    return None if seen is None else seen.value


GAME = Game("extended fishery", "bay", Run, reading)
APPLIED = dataclasses.replace(GAME, run=lambda: Run((d.RULES, d.ENTRIES)))
SEQUENCES = {
    "season": [
        ("open_season", {}),
        ("open_season", {"case": "cove"}),
        ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 4.0}, "identity": "h1"}),
        ("harvest", {"credential": "tok-skipper-2", "case": "cove", "params": {"haul": 6.0}}),
        ("close_season", {"credential": "tok-skipper-1"}),
        ("harvest", {"credential": "tok-harbour-master", "case": "cove", "params": {"haul": 2.0}}),
        ("harvest", {"credential": "tok-visitor", "params": {"haul": 1.0}}),
        ("harvest", {"credential": "tok-skipper-2", "case": "shoal", "params": {"haul": 1.0}}),
        (A_Y, {"credential": "tok-scientist", "case": None}),
        ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 9.0}}),
        ("close_season", {"case": "cove"}),
        ("survey", {"case": "cove"}),
        (
            "harvest",
            {"credential": "tok-skipper-1", "params": {"haul": 1.0}, "outside": {"stock": 12.0}},
        ),
        (A_Y, {"case": None}),
        ("harvest", {"credential": "tok-stranger", "params": {"haul": 1.0}}),
        ("harvest", {"credential": DOWN, "params": {"haul": 1.0}}),
        ("restock", {"params": {"amount": 5.0}}),
    ],
    "rules": [
        ("open_season", {}),
        ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 4.0}}),
        ("restock", {"params": {"amount": 5.0}}),
    ],
    "listing": [
        ("open_season", {}),
        ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 4.0}}),
        *(
            ("list", {"credential": f"tok-{s}"})
            for s in ("skipper-1", "harbour-master", "scientist")
        ),
        ("list", {"credential": "tok-stranger"}),
    ],
}


def proved(name):
    """``c8.proved`` with the base on ``GAME`` and the node on ``APPLIED``: ``(base, rows, lines, same, apps)``."""
    steps = SEQUENCES[name]
    plan, source, made = [t for _, t in actors.calls(APPLIED, steps, CREDENTIAL)], APPLIED.run(), []

    def make():  # the replay's system of record fails any read
        made.append(c8.Worked(APPLIED, c8.Unread() if made else source.world))
        return made[-1]

    def play(app, home):
        w = c8.GameWorker(APPLIED, source, home.rpc)
        thread = threading.Thread(target=w.run, name="actuator-worker", daemon=True)
        thread.start()
        try:
            if not w.ready.wait(30) or w.errors:
                raise RuntimeError(f"the worker did not subscribe: {w.errors}")
            return c8.on_node(w, home.rpc, plan)
        finally:
            w.stopping.set()
            thread.join(10)

    rows, lines, same = c8.rg.c6.replayed(make, play)
    return actors.on_base(GAME, steps, CREDENTIAL), rows, lines, same, made


def judged(base, rows):
    """The calls that differ, less F-4's known lines (refused at entry), and those lines."""
    return c8.judged(NAME, base, rows)


def ruled():
    """The rules run on the carrier, the restock bound to two fourth-form rules: base, node, lines."""
    rules = ({**d.RULES, **SLOW}, {**d.ENTRIES, "restock": ("recovery", "slow_recovery")})
    game, steps = dataclasses.replace(GAME, run=lambda: Run(rules)), SEQUENCES["rules"]
    plan, base = actors.calls(game, steps, CREDENTIAL), actors.on_base(GAME, steps, CREDENTIAL)
    with compare.serving(carrier.Carrier(game)) as home:
        node = carrier.on_node(home.rpc, [t for _, t in plan])
    return base, node, c8.drive.report([label for label, _ in plan], base, node)[0]


def listed():
    """The listings as queries through the node beside ``spec/``'s: lines, status, the node's listings."""
    calls, points = queries.split(SEQUENCES["listing"])
    plan = actors.calls(APPLIED, calls, CREDENTIAL)
    base, lists = (
        actors.on_base(GAME, calls, CREDENTIAL),
        queries.on_base(GAME, calls, points, CREDENTIAL),
    )
    with compare.serving(queries.ListingApp(APPLIED)) as home:
        node, listings = queries.on_node(home.rpc, plan, points)
    labels = [label for label, _ in plan]
    lines, status = queries.report(GAME, labels, base, node, points, lists, listings)
    return lines, status, listings


def main():
    base, rows, lines, same, (first, again) = proved("season")
    where, gap = judged(base, rows)
    labels = [label[:27] for label, _ in actors.calls(GAME, SEQUENCES["season"], CREDENTIAL)]
    print("sequence season, option (g), the application's rule check")
    print(*c8.lines_of(labels, base, rows, gap), sep="\n")
    print(f"\n{len(base)} calls, {len(where)} differ ({len(gap)} the known spec/ gap, F-4)")
    print(*lines[1:], sep="\n")
    print(
        f"  sensor reads: first run {first.reads}, replay {again.reads}; the replay's reads served"
        f" from attachments {again.run.world.served}, missed {again.run.world.missed}",
        f"  cursor the same: {again.cursor == first.cursor}; moves kept after settling: {len(first.sent)}",
        "  entries: "
        + "; ".join(
            f"{z.env.kind} {z.env.case} by {z.env.actor and z.env.actor.subject}"
            for z in first.run.ledger
        ),
        sep="\n",
    )
    rule_base, node, rule_lines = ruled()
    print(
        "\nsequence rules, on the carrier, the restock bound to two fourth-form rules",
        *rule_lines,
        sep="\n",
    )
    list_lines, status, _ = listed()
    print("\nsequence listing, each listing an abci_query", *list_lines, sep="\n")
    odd = compare.differs(rule_base, [o for o, _, _ in node])
    return 0 if where == [len(base) - 1] and same and odd == [2] and not status else 1


if __name__ == "__main__":
    sys.exit(main())
