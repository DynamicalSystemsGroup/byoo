"""The extended fishery's slots through the node (WP36-E2; D-2): the estimate from the move's update,
the coupling slot (C-K7) and the playbook slot (C-P6).

Phase 3 proof, not the base (R-18 as 02:21 reads it).

It builds on E1b's application (``applied.py``) and the harness of WP33 and WP35, imported and not
edited. Each piece is usable by import from another folder (WP37-F1):

- :func:`from_update`, the estimate's fill: the as-if state holds the values the move's actuation
  writes, its move update's included, as the state check's posterior applies it (C-P1.9; WP36-T1's
  pick D for G-3). ``spec/``'s estimate takes the parameter-declared values only (gap E1a-G1), so it
  stands in here, on the engine's application, as WP35-M6 stood the fourth form up;
- :func:`couple`, a declaration with couplings in its slot, each answering a condition a guard names
  (C-K7), and the two couplings of the runs here, :data:`FLOOR_WATCH` and :data:`QUOTA_WATCH`;
- :func:`with_plays`, a declaration with a playbook (C-P6), and the plays of the runs, :data:`PLAYS`;
- :func:`game`, a game on E1b's run with a declaration shaped by the two above and fills bound in
  ``spec/``'s place, its lines showing each warning; :func:`on_carrier` and :func:`listed` play a
  sequence through the node beside the base, in WP33's form.

The engine here is the filling that settles a write by a later receipt, as in E1b.
"""

import dataclasses
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import applied as ap
import declaration as d
from functional import base as ex
from logical.declarations import Condition, Coupling, Play, Undetermined


def from_update(decl, plain):
    """The measure inputs with the as-if state from the move's update (C-K3.6 as WP36-T1 reads it):
    ``spec/``'s questions, its as-if values overlaid with ``decl.writes`` over the case's observed state at
    the readings' time. An update over an unknown fact is not called, and each fact the move writes is
    unknown with its reason (C-P2.6); a move whose writes cannot be had keeps ``spec/``'s questions, since
    the state check refuses it."""

    def fill(i):
        out, u = plain(i), i["move"]
        q = out["questions"]
        if not (isinstance(q, ex.Questions) and q.as_if is not None and u is not None):
            return out
        a, obs = decl.action(u.action), i["observation"]
        if a.kind != "write" or a.update is None:
            return out
        prior = {k: r.value for (c, k), r in obs.items() if c == u.case}
        reads = sorted(decl.updates.reads.get(a.update, ()))
        mark = next((v for k in reads if isinstance(v := prior.get(k), ex.UnknownFact)), None)
        try:
            time = max((r.time for r in obs.values()), default=0)
            got = decl.writes(u.action, u.params, prior, time) if mark is None else {}
            got = dict.fromkeys(a.written(u.params), mark) if mark is not None else got
        except Exception:  # noqa: BLE001  the state check refuses such a move (C-B5.10)
            return out
        as_if = tuple(
            {
                c: {k: got.get(k, v) if c == u.case and k != "σ" else v for k, v in row.items()}
                for c, row in m.items()
            }
            for m in q.as_if
        )
        return {"questions": q._replace(as_if=as_if)}

    return fill


def couple(decl, couplings, conditions=(), guards=None):
    """``decl`` with ``conditions`` declared, each action's ``guards`` added after its own, and the
    couplings in the slot, each answering a condition a guard names; ``spec/`` checks them at assembly
    (C-K7.1, C-K7.4): a fact outside its condition's reads, a condition no guard names, a fact or an
    answer with no schema, is refused."""
    more = guards or {}
    acts = tuple(
        dataclasses.replace(a, guards=(*a.guards, *more.get(a.name, ()))) for a in decl.actions
    )
    return dataclasses.replace(
        decl,
        actions=acts,
        conditions=(*decl.conditions, *conditions),
        couplings=(*decl.couplings, *couplings),
    )


def real(v):
    return isinstance(v, int | float) and not isinstance(v, bool)


def answer(v):
    return v is None or isinstance(v, bool | Undetermined)


SEEN = []
"""What the floor watch was given at each call, by name: a recording stub (C-K7.1, C-K7.7)."""


def floor_watch(facts):
    """A stub that answers by the stock after the move, so one run shows each answer: at 24 or more
    true, from 22 false, and below 22 it raises (a code failure, C-K7.5)."""
    SEEN.append(dict(facts))
    if facts["stock"] < 22:
        raise RuntimeError("the floor watch failed")
    return facts["stock"] >= 24


def quota_watch(facts):
    """A stub for the quota guard: the catch after the haul within the quota; a catch that meets the
    quota exactly is answered outside the schema (a malformed answer, C-K7.5), a planted fault."""
    return "exactly" if facts["catch"] == facts["quota"] else facts["catch"] <= facts["quota"]


ABOVE_FLOOR = Condition(
    "above_floor",
    lambda x: x.after("stock") >= 30 and x.after("catch") == 0,
    frozenset({"stock", "catch"}),
    posterior=True,
)
"""Its own predicate differs from the floor watch's, so a line shows the answer is the coupling's."""
FLOOR_WATCH = Coupling("floor_watch", "above_floor", {"stock": real}, answer, floor_watch)
QUOTA_WATCH = Coupling(
    "quota_watch", "under_quota", {"catch": real, "quota": real}, answer, quota_watch
)


def coupled(decl):
    """E1a's declaration with the two couplings: the floor watch under a SHOULD guard on the harvest,
    the quota watch answering the harvest's MUST guard on the quota."""
    guards = {"harvest": (("SHOULD", "above_floor"),)}
    return couple(decl, (FLOOR_WATCH, QUOTA_WATCH), (ABOVE_FLOOR,), guards)


def with_plays(decl, plays):
    """``decl`` with its playbook (C-P6); ``spec/`` refuses at assembly an empty text, a fourth value of
    whether it worked, and an undeclared role or stage (C-P6.2, C-P6.4, C-P6.5)."""
    return dataclasses.replace(decl, playbook=tuple(plays))


PLAYS = (
    Play("Read the assessment before the season opens."),
    Play("Keep each haul within the quota; land the catch the same day.", "skipper", "open"),
    Play("Close the season when depletion leaves its range.", "warden", "open", "yes"),
    Play("Restock a case whose stock lies under the floor.", None, "open", "cannot be determined"),
    Play("Survey the closed case and report the stock.", "assessor", "closed", "no"),
    Play("Survey the closed case twice, a week apart.", "assessor", "closed"),
)
"""Six plays, addressed by role and stage, each optional; two at one address (C-P6.5, C-P6.6)."""


def reading(v):
    """E1b's reading, with each warning of an admitted move after it (C-P2.5, C-K7.5)."""
    shown, warned = ap.reading(v), getattr(v["reply.result"].decision, "warnings", ())
    if not warned:
        return shown
    head = "-" if shown is None else f"{shown:g}" if real(shown) else shown
    head = f"unknown: {head.reason}" if isinstance(head, ex.UnknownFact) else head  # WP37-H3
    return " ".join([head, *(f"{k}:{n}" for k, n in warned)])


def game(shaped=None, rules=None, fills=()):
    """A game on E1b's run: E1a's declaration shaped by ``shaped``, the application's rule check with
    ``rules``, and ``fills`` bound in ``spec/``'s place; its lines show each warning."""
    return dataclasses.replace(ap.GAME, run=lambda: ap.Run(rules, shaped, fills), reading=reading)


POTENTIAL = (
    d.RULES,
    {"harvest": ("overcatch_guard", "stock_guard"), "restock": ("stock_guard", "recovery")},
)
"""E1a's rules, the stock guard bound to the restock as well, beside its fourth-form rule."""
ESTIMATED = game(rules=POTENTIAL, fills={"measure inputs": from_update})
"""The application's rule check on the estimate from the move's update (carried item 1)."""
ZERO = game(rules=POTENTIAL)
"""The same rules on ``spec/``'s estimate, which gives an update move no change (G1)."""
COUPLED = game(coupled)
"""``spec/`` alone on the coupled declaration: couplings are in ``spec/``, so the base is this game too."""
PLAYED = game(lambda decl: with_plays(decl, PLAYS))
"""``spec/`` alone with the playbook."""
A_Y = ap.A_Y
SEQUENCES = {
    "potential": [
        ("open_season", {}),
        (A_Y, {"case": None, "outside": {"stock": 22.0}}),
        ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 1.0}}),
        (A_Y, {"case": None, "outside": {"stock": 12.0}}),
        ("restock", {"params": {"amount": 5.0}}),
        ("restock", {"params": {"amount": 0.5}}),
        ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 4.0}}),
    ],
    "coupled": [
        ("open_season", {}),
        ("open_season", {"case": "shoal"}),
        ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 4.0}}),
        ("harvest", {"credential": "tok-skipper-2", "case": "shoal", "params": {"haul": 2.0}}),
        ("harvest", {"credential": "tok-skipper-2", "case": "shoal", "params": {"haul": 3.0}}),
        ("harvest", {"credential": "tok-skipper-2", "case": "shoal", "params": {"haul": 1.5}}),
        ("harvest", {"credential": "tok-skipper-2", "case": "shoal", "params": {"haul": 9.0}}),
    ],
    "plays": [
        ("open_season", {}),
        ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 4.0}}),
        *(("list", {"credential": f"tok-{s}"}) for s in ("skipper-1", "warden", "scientist")),
        ("close_season", {}),
        *(("list", {"credential": f"tok-{s}"}) for s in ("scientist", "visitor")),
    ],
}


def on_carrier(game, steps, base=None):
    """``steps`` through the node on the carrier, beside ``base`` (``game`` if none) in process:
    ``(base outcomes, node rows, lines)``."""
    plan = ap.actors.calls(game, steps, ap.CREDENTIAL)
    was = ap.actors.on_base(base or game, steps, ap.CREDENTIAL)
    with ap.compare.serving(ap.carrier.Carrier(game)) as home:
        node = ap.carrier.on_node(home.rpc, [t for _, t in plan])
    return was, node, ap.c8.drive.report([label for label, _ in plan], was, node)[0]


def listed(game, steps):
    """Each listing an ``abci_query`` through the node beside ``spec/``'s: ``(lines, status, node
    outcomes, listings)``."""
    q = ap.queries
    calls, points = q.split(steps)
    plan = ap.actors.calls(game, calls, ap.CREDENTIAL)
    base = ap.actors.on_base(game, calls, ap.CREDENTIAL)
    lists = q.on_base(game, calls, points, ap.CREDENTIAL)
    with ap.compare.serving(q.ListingApp(game)) as home:
        node, listings = q.on_node(home.rpc, plan, points)
    labels = [label for label, _ in plan]
    lines, status = q.report(game, labels, base, node, points, lists, listings)
    return lines, status, node, listings


def main():
    was, node, lines = on_carrier(ESTIMATED, SEQUENCES["potential"], ap.GAME)
    print("sequence potential, on the carrier: the rules on the estimate from the move's update")
    print(*lines, sep="\n")
    c_was, c_node, c_lines = on_carrier(COUPLED, SEQUENCES["coupled"])
    print("\nsequence coupled, on the carrier: two couplings in the slot, spec/ on both sides")
    print(*c_lines, sep="\n")
    p_lines, status, _, _ = listed(PLAYED, SEQUENCES["plays"])
    print("\nsequence plays, each listing an abci_query", *p_lines, sep="\n")
    odd = ap.compare.differs(was, [o for o, _, _ in node])
    same = not ap.compare.differs(c_was, [o for o, _, _ in c_node])
    return 0 if odd == [5, 6] and same and not status else 1


if __name__ == "__main__":
    sys.exit(main())
