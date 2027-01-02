"""The extended fishery's ledger and logs through the node (WP36-E4; D-2): the chain over the committed
entries, its check and its export, the process and domain ledger rules, and one line per call to a sink.

Phase 3 proof, not the base (R-18 as 02:21 reads it).

It builds on E1b's application (``applied.py``) and the harness of WP33 and WP35, imported and not
edited. WP35's mitigations the ledger needs come in through that harness as merged: M3's refusal record,
linked in the chain of no case (C7c), and M7c's entries raised at a receipt (C7). This module adds:

- :data:`SLOT`, the ledger slot: the process rules (C-K5), the domain rule (C-K6) and the base's own
  events named directly (C-P4.2), each assessment's measurement among them (WP37-N1);
- :class:`Ledgered`, E1b's run with that slot, whose pipeline gives an event kind the game declares,
  raised by an actuation, the provenance actuated (the stand-in for gap E4-G1, below);
- :func:`checked`, S5's check over each chain of the committed entries (C-B3.9), and :func:`exported`
  and :func:`check_export`, the export as JSON lines and a reader that needs no byoo code (EV-19);
- :func:`check_slot`, C-K5's and C-K6's refusals at assembly, standing in beside the declaration;
- :class:`Logged`, the carrier with each call's one line, ``spec/``'s ``call_line``, handed to a sink.

Gap E4-G1: ``spec/``'s ``entry`` takes an entry's provenance from the event's kind, actuated only for
the base's actuation and measurement, so an event kind the game declares is logged observed even when
an actuation raised it (C-B3.2, C-K6.6).
"""

import dataclasses
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import applied as ap
from functional import base as ex
from logical import listing
from logical.declarations import A_Y, EventKind, LogRule

EVENTS = (
    *ap.EVENTS,
    EventKind("staged", stage=True, fields=("stage",)),
    EventKind("surveyed", action="survey"),
    EventKind("stock_seen", variable="stock"),
)
"""E1b's two process kinds, a stage change, a survey (declared, logged by no rule: C-K5.5) and the
stock, a domain kind raised by an actuated write or reported by the census gauge (C-K6.6)."""
PROCESS = (
    LogRule("landed", "ledger", ("haul", "position"), sigma=True),
    LogRule("restocked", "ledger", ("amount", "position"), sigma=True),
    LogRule("staged", "ledger", ("stage",), sigma=True),
)
"""C-K5's triggers: process state, the case's position before the move and the event's payload."""
DOMAIN = (LogRule("stock_seen", "ledger", (), observation_variables=("stock",)),)
"""C-K6's trigger: the stock, a fact of a declared kind, as the move's observation read it."""
OWN = (
    LogRule("refusal", "ledger", ("decision", "move_result")),
    LogRule("measurement", "ledger", ("y",)),
)
"""The base's own events, named directly (C-P4.2): each refusal, and each assessment's metric vector."""
SLOT = ((*PROCESS, *DOMAIN, *OWN), EVENTS)
REPORTS = {"census": "stock_seen"}
VERSIONS = {"extended fishery": "1"}
"""The game's version, in every entry; a measurement's adds the metric vector's (C-B3.3)."""


class Ledgered(ap.Run):
    """E1b's run with :data:`SLOT` and the census reporting the stock. Its pipeline links each entry
    from its chain's head, as E1b's does, with the versions in force (C-B3.3), and gives an event kind
    the game declares, raised by an actuation, the provenance actuated; a reported one stays observed
    (the stand-in for E4-G1)."""

    def __init__(self):
        super().__init__(slot=SLOT, reports=REPORTS)

    def pipeline(self, i):
        raised, entries = {k.kind for k in self.decl.events}, []
        for e, payload, _ in i["payloads"]:
            how = "actuated" if e.kind in raised and not e.reported else None
            more = {"metric vector": ap.d.VECTOR_VERSION} if e.kind == "measurement" else {}
            z = ex.entry(
                e,
                payload,
                versions=VERSIONS | more,
                provenance=how,
                predecessor=self.heads.get(e.case),
                **self.stamp(e),
            )
            entries.append(z)
            self.heads[e.case] = z.env.hash
        self.ledger.extend(entries)
        return {"entries": tuple(entries)}

    def stamp(self, e):
        """The bundle's version and its fields past version 1's for ``e``'s entry: none (E4b's hook)."""
        return {}


GAME = dataclasses.replace(ap.GAME, name="extended fishery, ledger", run=Ledgered)
SEQUENCES = {
    "ledger": [
        ("open_season", {}),
        ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 4.0}}),
        ("harvest", {"credential": "tok-visitor", "params": {"haul": 1.0}}),
        (A_Y, {"credential": "tok-scientist", "case": None}),
        (
            "harvest",
            {"credential": "tok-skipper-1", "params": {"haul": 1.0}, "outside": {"stock": 12.0}},
        ),
        ("harvest", {"credential": "tok-stranger", "params": {"haul": 1.0}}),
        ("restock", {"params": {"amount": 5.0}}),
        ("close_season", {}),
        ("survey", {}),
    ],
}


def chains(entries):
    """The entries by chain, each in the order written: a case's, and the chain of no case (C-B3.8)."""
    out = {}
    for z in entries:
        out.setdefault(z.env.case, []).append(z)
    return out


def checked(entries, anchors=None):
    """``spec/``'s check over each chain (C-B3.9), with the custodian's anchor for a chain if given."""
    held = anchors or {}
    return {c: ex.check_chain(zs, held.get(c)) for c, zs in chains(entries).items()}


def text(z):
    """The text an entry's hash is over: S5's byte form, version 1 (``canonical``, rules 1 to 5)."""
    covered = [[n, getattr(z.env, n)] for n in (*ex.COVERED[z.env.schema], *z.env.covered_extra)]
    return json.dumps(ex.canonical([covered, z.payload]), separators=(",", ":"), allow_nan=False)


def exported(entries):
    """One JSON line per entry, in the order written: its id and hash, the text the hash is over, and
    for the eye its kind, case and provenance (EV-19). The base keeps none of it (C-B3.17)."""
    fields = ("id", "hash", "kind", "case", "provenance")
    return [
        json.dumps({f: getattr(z.env, f) for f in fields} | {"text": text(z)}, sort_keys=True)
        for z in entries
    ]


def check_export(lines, anchors=None):
    """C-B3.9's check over an export, with ``json`` and ``hashlib`` alone: per chain, each hash is
    SHA-256 over its text, each id its first 16 digits, and each entry's predecessor, read from the
    text, the chain's entry before; the case is read from the text too. A failure names the chain's
    position, never the content; the fields shown must be the text's; a bad line is ``("export",)``."""
    held = {c: a for c, a in (anchors or {}).items() if a is not None}  # None is no anchor
    heads, last, out = {}, {}, {}
    for j, line in enumerate(lines):
        try:
            r = json.loads(line)
            covered = dict(pair for _, pair in json.loads(r["text"])[1][0][1])
            k = heads.setdefault(c := covered["case"], [])
            h, last[c] = hashlib.sha256(r["text"].encode()).hexdigest(), r["hash"]
            want = (r["hash"], r["id"], covered["predecessor"])
            if c in out:
                continue
            fine = (h, f"z-{h[:16]}", (k or [None])[-1]) == want
            fine = fine and all(r.get(f) == covered.get(f) for f in ("case", "kind", "provenance"))
        except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError):
            return {**out, ("export",): ex.Chain(False, j)}
        if fine:
            k.append(h)
        else:
            out[c] = ex.Chain(False, len(k))
    for c in {*heads, *held}:  # an anchor names its chain's last line, a dropped chain's too
        met = None if c not in held else last.get(c) == held[c]
        at = None if met is not False else max(len(heads.get(c, [])) - 1, 0)
        out[c] = dataclasses.replace(out.get(c, ex.Chain(at is None, at)), anchored=met)
    return out


BUNDLE = ("id", "case", "n", "actor", "roles", "versions", "kind", "hash", "provenance")
BUNDLE += ("predecessor", "schema")
BASE_KINDS = ("decision", "actuation", "measurement", "refusal", "deviation", ex.UNMATCHED)


def check_slot(decl, process=PROCESS, domain=DOMAIN, own=OWN):
    """C-K5's and C-K6's refusals at assembly, standing in beside the declaration: ``spec/``'s ledger
    slot is one list of log rules with no coupling form, and takes a kind it does not know for a base
    event (gap E4-G2). Each refusal is a ``ValueError`` naming the coupling or the ledger slot."""
    try:
        _refusals(decl, process, domain, own)
    except (TypeError, AttributeError) as e:  # a rule that is no LogRule, None, or unhashable
        raise ValueError(f"the ledger slot is malformed: {e}") from e


def _refusals(decl, process, domain, own):
    for r in (*process, *domain, *own):
        if r.derive is not None:
            raise ValueError(f"the ledger slot's {r.kind!r} derives, outside this check (F-3)")
        if any(isinstance(x, str | bytes) for x in (r.fields, r.observation_variables)):
            raise TypeError(f"{r.kind!r} gives its fields or observation variables as a string")
    kinds = {k.kind: "domain" if k.variable else "process" for k in decl.events}
    fields = {k.kind: k.fields for k in decl.events}  # a rule with none logs all its kind's
    derives = {k.kind for k in decl.events if k.derive is not None}
    roles = {r for rs in (decl.roles.mu if decl.roles else {}).values() for r in rs}
    metrics = {m.name for m in decl.metric.metrics} if decl.metric else set()
    stages = {s[0] if isinstance(s, tuple) else s for a in decl.actions for s in a.at} - {None}
    facts = set(ap.d.KINDS)
    barred = {  # C-K5.1 and C-K5.4; C-K6.1 and C-K6.4
        "C-K5": roles | metrics | facts | set(BUNDLE),
        "C-K6": roles | metrics | stages | {"stage", "position", *BUNDLE},
    }
    for part, side, rules in (("C-K5", "process", process), ("C-K6", "domain", domain)):
        for r in rules:
            if kinds.get(r.kind) != side:
                raise ValueError(f"{part}: the trigger {r.kind!r} names no declared {side} kind")
            given = fields[r.kind] if r.fields is None else r.fields
            if r.fields is None and r.kind in derives:
                raise ValueError(
                    f"{part}: {r.kind!r} logs its kind's derived payload, outside this check (F-3)"
                )
            named = {*given, *r.observation_variables, *["position"] * r.sigma}
            bad = named & barred[part]
            if side == "domain":  # an undeclared kind of fact (C-K6.4)
                bad |= set(r.observation_variables) - facts
            if bad:
                raise ValueError(f"{part}: the trigger {r.kind!r} names {sorted(bad)}")
    for r in own:
        if r.kind in kinds:
            raise ValueError(f"the ledger slot names the {kinds[r.kind]} event {r.kind!r} (C-P4.2)")
        if r.kind not in BASE_KINDS:
            raise ValueError(f"the ledger slot names {r.kind!r}, no event of the base's (E4-G2)")
        if bad := set(r.fields or ()) & (roles | metrics | set(BUNDLE)):  # with C-P4.4
            raise ValueError(f"C-P4.5: the ledger slot's {r.kind!r} names {sorted(bad)}")
        if r.sigma or r.observation_variables:
            raise ValueError(f"C-P4.2: the ledger slot's {r.kind!r} reads state outside a coupling")


def season():
    """E1b's season through the worker under (g) and its replay (``applied.proved``): the two ledgers."""
    *_, (first, again) = ap.proved("season")
    return first.run.ledger, again.run.ledger


def emit(sink, line):
    """Hand ``line`` to ``sink``: ``emitted``, or ``cannot be determined`` where the sink fails, which
    changes no result (S11, answer 4; C-B5.18, C-B3.13). An interrupt is not caught."""
    try:
        sink(line)
    except Exception:  # noqa: BLE001  the custodian's sink may fail in any way
        return "cannot be determined"
    return "emitted"


class Logged(ap.carrier.Carrier):
    """The carrier with each call's one line handed to ``sink`` as its last step (C-B3.16): a request at
    its resolution, in ``spec/``'s act line; a refusal at entry when its record is linked, with the
    record's kinds and its entry's hash. ``said`` keeps each hand-over's outcome, never a line."""

    def __init__(self, game, sink):
        super().__init__(game)
        self.sink, self.said = sink, []

    def _finalize(self, kind, value):
        state, made = self.run.x, len(self.run.ledger)
        out = super()._finalize(kind, value)
        if kind == "request":
            line = listing._act_line(state, self.values["request.draft"], self.values)
        elif kind == "refusal":
            zs, kinds = self.run.ledger[made:], ("refused", *value["kinds"])
            at = ex.instant(state["held"].n)
            line = ex.call_line(at, "act", None, kinds, zs[-1].env.hash if zs else None)
        else:
            return out
        self.said.append(emit(self.sink, line))
        return out


def on_node(steps=None):
    """The ledger sequence through the node on :class:`Logged`, beside ``spec/`` and the contract base:
    ``(base, rows, lines, status, app, said)``, ``said`` the lines the sink was handed."""
    steps = SEQUENCES["ledger"] if steps is None else steps
    plan, said = ap.actors.calls(GAME, steps, ap.CREDENTIAL), []
    base, app = ap.actors.on_base(GAME, steps, ap.CREDENTIAL), Logged(GAME, said.append)
    with ap.compare.serving(app) as home:
        rows = ap.carrier.on_node(home.rpc, [t for _, t in plan])
    again = ap.carrier.without(lambda s: ap.actors.on_base(GAME, s, ap.CREDENTIAL), steps)
    lines, status = ap.carrier.report([label for label, _ in plan], base, rows, again)
    return base, rows, lines, status, app, said


def shown(z):
    return f"{z.env.kind} {z.env.case} {z.env.provenance} {z.env.hash[:6]}<{(z.env.predecessor or '-')[:6]}"


def main():
    _, rows, lines, status, app, said = on_node()
    zs, made = app.run.ledger, [c for c in app.said if c != "emitted"]
    print("sequence ledger, on the carrier, each call's line to a sink", *lines, sep="\n")
    print(f"{len(zs)} entries:", *(f"  {shown(z)}" for z in zs), sep="\n")
    found, export = checked(zs), exported(zs)
    print(
        "chains:", "; ".join(f"{c or 'no case'} {len(chains(zs)[c])} {v}" for c, v in found.items())
    )
    print(f"export: {len(export)} lines; the reader's check:", check_export(export) == found)
    print(f"lines: {len(said)} for {len(rows)} calls, sink failures {len(made)}", *said, sep="\n")
    first, again = season()
    same = exported(first) == exported(again)
    print(
        f"\nsequence season through the worker: {len(first)} entries, chains",
        all(v.ok for v in checked(first).values()),
        "the replay's export the same:",
        same,
    )
    ok = all(v.ok for v in found.values()) and check_export(export) == found
    return 0 if ok and not status and same and len(said) == len(rows) and not made else 1


if __name__ == "__main__":
    sys.exit(main())
