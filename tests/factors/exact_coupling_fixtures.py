"""The exact-coupling probe for mission R-11 with a coupling declared (WP5c R-30; unit U13).

On a test pairing that declares a coupling, the findings with the declaration in force and with it removed
differ in exactly the rules the declaration names (CC-3, CC-4, CC-7), at the statuses it names, and nowhere
else. Run as a script it takes the root of a base (a directory holding `byoo/`) and a pair name, puts that
root first on `sys.path`, runs the check against whatever `byoo` is there and prints a JSON report. A test
runs it on the real base (it must report no violation) and on scratch copies with a defect planted in the
evaluator (it must report the violation), so the check is shown to pass the clean base and fail a bad one.

    python exact_coupling_fixtures.py <base root> <pair name>

The pairs are those of `factors_pairs.py` (U12's: the shelf domain with WP5a's process pairing `LAB`, and the
`garden` pair), reused by import and not edited. Two changes of this file's own, both made on a copy: one
soft rule per pair is given the strictest tier, so that a ladder has a stricter own tier to lower from, and
records are added so that each named rule has several findings and each un-named rule has findings too.

The oracle is the literal tables `EXPECT` below, written by hand from the declarations and CC-8. It does not
call the evaluator. "Removed" is the registry run with no `tier_of` (the base alone), and it is also what an
evaluator built with no declaration gives.

Sampling is `random.Random(SEED)`, SEED = 20261220: one uniform assignment of status per status of the set
(so every record sits at every status), then N_RANDOM mixed assignments. Every assignment is listed in the
report. Each assignment is run against every subset of the declarations (none, each alone, both), so the
named set is the subset's and not a fixed one.
"""

from __future__ import annotations

import itertools
import json
import os
import random
import sys
from dataclasses import dataclass, field
from pathlib import Path

SEED = 20261220
N_RANDOM = 12

# Per pair: the status-bearing record type, the rule declarations changed on a copy (rule -> tier), the
# records added, the couplings (id, kind, rule, parameter) and the hand-written expectation: for each rule a
# declaration names, the tier of its finding at each status of the set (None: no finding).
CONFIG = {
    "shelf-lab": {
        "type": "book",
        "retier": {"LIB-SHELF": "gate"},  # soft, strictest tier: a ladder can lower it
        "records": (("b4", "book", {"title": "Ivanhoe", "genre": "ballad", "shelf": "s7"}),),
        "couplings": (
            ("CPL-GENRE", "threshold", "LIB-GENRE", "checked"),
            (
                "CPL-SHELF",
                "ladder",
                "LIB-SHELF",
                (("open", None), ("checked", "advisory"), ("sealed", "gate")),
            ),
        ),
        "expect": {
            "LIB-GENRE": {"open": None, "checked": "advisory", "sealed": "advisory"},
            "LIB-SHELF": {"open": None, "checked": "advisory", "sealed": "gate"},
        },
        "unnamed": ("LIB-TITLE", "LIB-UNIQUE"),
    },
    "garden": {
        "type": "plant",
        "retier": {"GDN-PLOT": "blocker"},
        "records": (
            ("p4", "plant", {"name": "Fern", "habit": "moss", "plot": "g8"}),
            ("p5", "plant", {"name": "", "habit": "herb"}),
        ),
        "couplings": (
            ("CPL-HABIT", "threshold", "GDN-HABIT", "flower"),
            (
                "CPL-PLOT",
                "ladder",
                "GDN-PLOT",
                (("seed", None), ("sprout", "note"), ("fruit", "blocker")),
            ),
        ),
        "expect": {
            "GDN-HABIT": {"seed": None, "sprout": None, "flower": "note", "fruit": "note"},
            "GDN-PLOT": {"seed": None, "sprout": "note", "flower": "note", "fruit": "blocker"},
        },
        "unnamed": ("GDN-NAME", "GDN-UNIQUE"),
    },
}
PAIR_NAMES = tuple(CONFIG)

# Violation kinds the probe can report.
UNNAMED_CHANGED = "un-named rule changed by a declaration"
OUTSIDE_LAW = "named finding differs from the law"
INVENTED = "finding not in the removed form"
LAW_NOT_SAID = "finding does not say which law fired and at which status"
STATUS_READ = "status read for a record the declaration does not name"
REMOVED_DIFFERS = "no declaration differs from the base alone"
INVALID = "declaration refused"


def _key(f) -> tuple:
    return (f.rule, f.record, f.place, f.message)


@dataclass
class Built:
    pair: object
    records: tuple
    registry: object
    facts: object
    couplings: tuple
    cfg: dict
    values: tuple[str, ...]
    bearing: tuple[str, ...]  # ids of the status-bearing records
    notes: list = field(default_factory=list)


def build(pair_name: str) -> Built:
    import factors_pairs

    from byoo.coupling import Coupling, Facts, OwnConstraint, Rung, StatusSet, TierSet
    from byoo.domain import Record, load_registry

    cfg = CONFIG[pair_name]
    pair = factors_pairs.build_pair(pair_name)
    decl = json.loads(json.dumps(pair.declarations))
    for rid, tier in cfg["retier"].items():
        decl["rules"][rid]["tier"] = tier
    records = (*pair.records, *(Record(i, t, v) for i, t, v in cfg["records"]))
    registry = load_registry(decl, pair.domain, tiers=pair.tiers)
    scheme = pair.onto.status_schemes[0]
    facts = Facts(
        statuses={cfg["type"]: StatusSet(tuple(scheme.values))},
        tiers=TierSet(tuple(pair.tiers)),
        constraints={rid: OwnConstraint(r.tier, r.sense) for rid, r in registry.rules.items()},
    )
    couplings = []
    for cid, kind, rule, param in cfg["couplings"]:
        if kind == "threshold":
            couplings.append(
                Coupling(
                    cid,
                    "threshold",
                    rule,
                    cfg["type"],
                    f"{rule} takes effect from {param}",
                    threshold=param,
                )
            )
        else:
            couplings.append(
                Coupling(
                    cid,
                    "ladder",
                    rule,
                    cfg["type"],
                    f"{rule} is graded by status",
                    ladder=tuple(Rung(s, t) for s, t in param),
                )
            )
    bearing = tuple(r.id for r in records if r.type == cfg["type"])
    return Built(
        pair, records, registry, facts, tuple(couplings), cfg, tuple(scheme.values), bearing
    )


def sample_assignments(b: Built, rng: random.Random) -> list[dict[str, str]]:
    """One uniform assignment per status of the set, then random mixed ones: record id -> status."""
    out = [dict.fromkeys(b.bearing, s) for s in b.values]
    out += [{rid: rng.choice(b.values) for rid in b.bearing} for _ in range(N_RANDOM)]
    return out


def subsets(couplings: tuple) -> list[tuple]:
    return [
        tuple(c) for n in range(len(couplings) + 1) for c in itertools.combinations(couplings, n)
    ]


def run_in_force(b: Built, decls: tuple, statuses: dict[str, str]):
    """The registry run with `decls` in force. Returns (findings, graded by (rule, record), records read)."""
    from byoo.coupling import Evaluator, Finding
    from byoo.domain import run

    ev = Evaluator(decls, b.facts)
    graded: dict[tuple, list] = {}
    read: list[str] = []

    def status_of(record_id: str) -> str:
        read.append(record_id)
        return statuses[record_id]  # a KeyError here is a read of a record that has no status

    def tier_of(rule, rec):
        got = ev.evaluate([Finding(rule.id, rec.id)], status_of)
        graded.setdefault((rule.id, rec.id), []).extend(got)
        return got[0].tier if got else None

    found = run(b.registry, b.pair.domain, b.records, tier_of=tier_of)
    return found, graded, read


def run_check(pair_name: str) -> dict:
    from byoo.coupling import verify_couplings
    from byoo.domain import run

    b = build(pair_name)
    rng = random.Random(SEED)
    assignments = sample_assignments(b, rng)
    removed = run(b.registry, b.pair.domain, b.records)  # the base alone: no tier_of
    assert len({_key(f) for f in removed}) == len(removed), "finding keys must be unique"
    expect = b.cfg["expect"]
    by_rule = {c.constraint: c for c in b.couplings}
    violations: list[dict] = []
    tally = {
        r: {"differs": 0, "same": 0, "dropped": 0, "lowered": 0, "findings": 0} for r in expect
    }

    def violate(kind, **kw):
        violations.append({"kind": kind, **kw})

    reasons = verify_couplings(b.couplings, b.facts)
    if reasons:
        violate(INVALID, reasons=[str(r) for r in reasons])

    for i, statuses in enumerate(assignments):
        for decls in subsets(b.couplings):
            named = {c.constraint for c in decls}
            where = {"assignment": i, "named": sorted(named)}
            try:
                found, graded, read = run_in_force(b, decls, statuses)
            except KeyError as e:  # the evaluator asked for the status of a record that has none
                violate(STATUS_READ, records=[str(e)], **where)
                continue
            if not decls and found != removed:
                violate(REMOVED_DIFFERS, **where)
            if not decls and read:
                violate(STATUS_READ, records=sorted(set(read)), **where)
            by_key = {_key(f): f for f in found}
            for k in by_key:
                if k not in {_key(f) for f in removed}:
                    violate(INVENTED, finding=list(k), **where)
            # (1) the rules no declaration of this subset names: identical, in order, at every status
            kept_in_force = [f for f in found if f.rule not in named]
            kept_removed = [f for f in removed if f.rule not in named]
            if kept_in_force != kept_removed:
                violate(
                    UNNAMED_CHANGED,
                    differs=sorted(
                        {
                            (f.rule, f.record, f.tier)
                            for f in (*kept_in_force, *kept_removed)
                            if (f in kept_in_force) != (f in kept_removed)
                        }
                    )[:6],
                    **where,
                )
            for f in kept_in_force:
                for g in graded.get((f.rule, f.record), []):
                    if g.law is not None or g.status is not None:
                        violate(LAW_NOT_SAID, finding=[f.rule, f.record], unnamed=True, **where)
            # (2) the rules it names: the finding at each status is the law's, and says so
            for f in removed:
                if f.rule not in named:
                    continue
                status = statuses[f.record]
                want = expect[f.rule][status]
                got = by_key.get(_key(f))
                t = tally[f.rule]
                if (got.tier if got else None) != want:
                    violate(
                        OUTSIDE_LAW,
                        finding=[f.rule, f.record],
                        status=status,
                        want=want,
                        got=got.tier if got else None,
                        **where,
                    )
                if len(decls) == len(b.couplings):  # tally once, on the full declaration
                    t["findings"] += 1
                    t["differs" if (got.tier if got else None) != f.tier else "same"] += 1
                    t["dropped"] += got is None
                    t["lowered"] += got is not None and got.tier != f.tier
                if got is not None:
                    c = by_rule[f.rule]
                    for g in graded.get((f.rule, f.record), []):
                        if (g.law, g.status, g.reason) != (c.id, status, c.reason):
                            violate(
                                LAW_NOT_SAID,
                                finding=[f.rule, f.record],
                                status=status,
                                law=g.law,
                                said_status=g.status,
                                **where,
                            )
            # (3) a status is read only for a record a named rule has a finding on
            allowed = {f.record for f in removed if f.rule in named}
            extra = sorted(set(read) - allowed)
            if extra:
                violate(STATUS_READ, records=extra, **where)

    import byoo

    unnamed_findings = sum(1 for f in removed if f.rule in b.cfg["unnamed"])
    return {
        "base": str(Path(byoo.__file__).resolve().parent),
        "pair": pair_name,
        "seed": SEED,
        "statuses": list(b.values),
        "assignments": assignments,
        "subsets": [[c.id for c in s] for s in subsets(b.couplings)],
        "violations": violations,
        "sensitivity": {
            "removed findings": len(removed),
            "findings of un-named rules": unnamed_findings,
            "by named rule": tally,
        },
    }


def main(argv: list[str]) -> int:
    root, name = argv
    sys.path.insert(0, os.path.abspath(root))
    sys.path.insert(1, str(Path(__file__).resolve().parent))
    print(json.dumps(run_check(name)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
