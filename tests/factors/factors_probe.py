"""The runtime independence probe for mission R-11 (WP5c R-28), run on a pair with no coupling declared.

Run as a script it takes the root of a base (a directory holding `byoo/`) and the name of a pair, puts that
root first on `sys.path`, runs the check against whatever `byoo` is there and prints a JSON report. A test
runs it once on the real base and again on a scratch copy with a cross read planted, so the same check is
shown to pass the clean base and to fail the planted one.

    python factors_probe.py <base root> <pair name>

Direction one, X_P moves, X_D does not. Over sampled assignments of stage and status to the process state
(held in an `InMemoryPort`), the base's findings on every domain record are identical to the findings under
the first assignment (the initial state). Every constraint engine of the domain side is in the findings: the
registry's checkers, the completeness families (a coverage rule in each pair) and `conform` over each pair's
shapes. The assignments are the initial state, one uniform assignment per
status of the set, and random ones.

Direction two, X_D moves, X_P does not. Over sampled changes to the records (delete a record, blank a
field, put a value outside its set, dangle a reference, clone a record), every result the process side
gives over X_P alone is identical to the result with the records unchanged: the stage is valid, each
record's status is in the set, admissibility of each action at each stage and status, permissions, the
listed moves and the declared status changes, and the registries and the assembly check called on a subject
the caller supplies: each guard (`GuardRegistry.run`, and `StatusGate.guard` for each status change), each
detect reader (`DetectRegistry.evaluate`) and `check_process`. The domain rules are run on each changed record set first, so
a process check that reads what the domain last saw would show.

Sampling is stdlib `random` with the fixed seed SEED. The report lists every sampled assignment and change.
The check is also shown not to be vacuous: the baseline findings are non-empty, the findings do move when
X_D changes, and the process results do move when X_P changes. A check that reports no difference because
nothing ever differs would pass anything.
"""

from __future__ import annotations

import json
import os
import random
import sys
from pathlib import Path

SEED = 20261220
N_RANDOM_ASSIGNMENTS = 12
N_RANDOM_CHANGES = 12
SUBJECTS = (True, False)  # what a caller hands to a guard or a reader: the pairing's own value
OPS = ("delete", "blank_field", "bad_value", "dangle_reference", "clone_record")


def _graph(pair, records):
    """The records as a data graph for `byoo.domain.conform`: a node `ns + id` of class `ns + type key`."""
    from rdflib import RDF, Graph, Literal, URIRef

    g = Graph()
    for r in records:
        node = URIRef(pair.ns + r.id)
        g.add((node, RDF.type, URIRef(pair.ns + r.type)))
        for key, value in r.values.items():
            g.add((node, URIRef(pair.ns + key), Literal(value)))
    return g


def _findings(pair, records) -> list[list]:
    """The base's findings on `records` with no coupling: the registry's own tiers, no `tier_of`. Every
    constraint engine of the domain side is run: the registry's checkers (field, set, reference, identity
    and the completeness families) and `conform` over the pair's shapes."""
    from rdflib import Graph

    from byoo.domain import conform, load_registry, run

    registry = load_registry(pair.probe_declarations, pair.domain, tiers=pair.tiers)
    got = run(registry, pair.domain, records)
    out = [[f.rule, f.tier, f.sense, f.record, f.message, f.place] for f in got]
    shapes = Graph().parse(data=pair.shapes, format="turtle")
    for f in conform(_graph(pair, records), shapes):
        out.append([f.rule, f.tier, f.sense, f.record, f.message, f.place])
    return out


def _norm(x) -> str:
    return type(x).__name__ + ":" + repr(x)


def _results(pair, port) -> dict[str, str]:
    """Every result the process side gives over X_P alone, as a key -> text table."""
    from byoo.process import (
        Admissibility,
        Permissions,
        StageEngine,
        StatusGate,
        check_process,
    )

    onto = pair.onto
    scheme = onto.status_schemes[0]
    stages = (*onto.stages, onto.unrecorded) if onto.unrecorded else onto.stages
    statuses = (*scheme.values, None)
    adm, perms = Admissibility(onto), Permissions(onto)
    engine, gate = StageEngine(onto, port), StatusGate(onto, pair.guards)
    out: dict[str, str] = {}
    out["stage"] = port.read_stage()
    out["stage-valid"] = str(port.read_stage() in stages)
    for rid in sorted(port.records):
        st = port.read_status(rid)
        try:
            out[f"status-in-set:{rid}"] = "none" if st is None else f"rank {scheme.rank(st)}"
        except ValueError:
            out[f"status-in-set:{rid}"] = "not in the set"
    actions = (*(a.name for a in onto.actions), "undeclared-action")
    for action in actions:
        for stage in (None, *stages):
            for st in statuses:
                out[f"admit:{action}|{stage}|{st}"] = _norm(
                    adm.check(action, stage=stage, status=st)
                )
                for role in (r.name for r in onto.roles):
                    got = perms.check(role, action, stage=stage, status=st)
                    out[f"permit:{role}|{action}|{stage}|{st}"] = _norm(got)
    for to in stages:
        out[f"move:{to}"] = _norm(engine.resolve_move(to))
    out["exits"] = ",".join(t.id for t in engine.exits())
    for a in scheme.values:
        for b in scheme.values:
            c = gate.change(a, b)
            out[f"change:{a}>{b}"] = "none" if c is None else c.id
    # The registries and the assembly check, each called on its own as well as through the gate: a subject
    # handed in by the caller (a pairing's own value, never a record read by the base).
    for subject in SUBJECTS:
        for gname in pair.guards.names():
            out[f"guard-run:{gname}|{subject}"] = _norm(pair.guards.run(gname, subject))
        for dname in pair.detect.names():
            out[f"detect:{dname}|{subject}"] = _norm(pair.detect.evaluate(dname, subject))
        for a in scheme.values:
            for b in scheme.values:
                out[f"guard:{a}>{b}|{subject}"] = _norm(gate.guard(a, b, subject))
    out["check-process"] = _norm(check_process(onto, readers=pair.detect.names()))
    return out


def _port(pair, assignment):
    from byoo.process import InMemoryPort

    scheme = pair.onto.status_schemes[0]
    rows = {
        r.id: (r.type, assignment["statuses"].get(r.id) if r.type in scheme.record_types else None)
        for r in pair.records
    }
    return InMemoryPort(stage=assignment["stage"], records=rows, role="")


def sample_assignments(pair, rng: random.Random) -> list[dict]:
    """The initial state, one uniform assignment per status, then random ones. Each is listed in the report."""
    scheme = pair.onto.status_schemes[0]
    stages = (*pair.onto.stages, pair.onto.unrecorded) if pair.onto.unrecorded else pair.onto.stages
    bearing = [r.id for r in pair.records if r.type in scheme.record_types]
    out = [
        {
            "stage": pair.onto.unrecorded or stages[0],
            "statuses": dict.fromkeys(bearing, scheme.initial),
        }
    ]
    for i, s in enumerate(scheme.values):
        out.append({"stage": stages[i % len(stages)], "statuses": dict.fromkeys(bearing, s)})
    for _ in range(N_RANDOM_ASSIGNMENTS):
        out.append(
            {
                "stage": rng.choice(stages),
                "statuses": {rid: rng.choice(scheme.values) for rid in bearing},
            }
        )
    return out


def _candidates(pair) -> dict[str, list[tuple]]:
    """What each kind of change can be applied to, read from the domain's own declarations."""
    cand: dict[str, list[tuple]] = {op: [] for op in OPS}
    for r in pair.records:
        decl = pair.domain.record_type(r.type)
        cand["delete"].append((r.id,))
        cand["clone_record"].append((r.id,))
        for f in decl.fields:
            if f.key in r.values:
                cand["blank_field"].append((r.id, f.key))
                if f.value_set is not None:
                    cand["bad_value"].append((r.id, f.key))
                if f.target_type is not None:
                    cand["dangle_reference"].append((r.id, f.key))
    return cand


def sample_changes(pair, rng: random.Random) -> list[list[dict]]:
    """One change of each kind (so each kind is run), then random sequences of one to three changes."""
    cand = _candidates(pair)

    def make(op: str) -> dict:
        place = rng.choice(cand[op])
        return {"op": op, "record": place[0], **({"field": place[1]} if len(place) > 1 else {})}

    changes = [[make(op)] for op in OPS if cand[op]]
    live = [op for op in OPS if cand[op]]
    for _ in range(N_RANDOM_CHANGES):
        changes.append([make(rng.choice(live)) for _ in range(rng.randint(1, 3))])
    return changes


def apply_change(pair, records, change: list[dict]) -> list:
    from byoo.domain import Record

    rows = {r.id: Record(r.id, r.type, dict(r.values)) for r in records}
    for step in change:
        rid, op = step["record"], step["op"]
        if rid not in rows:  # an earlier step of the same change deleted it
            continue
        r = rows[rid]
        if op == "delete":
            del rows[rid]
        elif op == "blank_field":
            r.values[step["field"]] = ""
        elif op == "bad_value":
            r.values[step["field"]] = "not-in-the-set"
        elif op == "dangle_reference":
            r.values[step["field"]] = "no-such-record"
        elif op == "clone_record":
            rows[f"{rid}-copy"] = Record(f"{rid}-copy", r.type, dict(r.values))
    return list(rows.values())


def _differs(a, b) -> list[str]:
    """What differs between two reports, as short lines (the first few)."""
    if isinstance(a, dict):
        keys = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
        return [f"{k}: {str(a.get(k))[:90]} != {str(b.get(k))[:90]}" for k in keys[:3]] + (
            [f"... and {len(keys) - 3} more"] if len(keys) > 3 else []
        )
    if a == b:
        return []
    only_a = [x for x in a if x not in b]
    only_b = [x for x in b if x not in a]
    return [f"only before: {str(only_a)[:150]}; only after: {str(only_b)[:150]}"]


def run_probe(pair_name: str) -> dict:
    import factors_pairs

    pair = factors_pairs.build_pair(pair_name)
    assignments = sample_assignments(pair, random.Random(SEED))
    changes = sample_changes(pair, random.Random(SEED))
    violations: list[dict] = []

    # Direction one: X_P moves, X_D findings do not.
    seen = []
    base_findings = None
    for i, a in enumerate(assignments):
        port = _port(pair, a)  # the process state is live while the domain runs
        _results(pair, port)  # and the process side has been used on it
        got = _findings(pair, pair.records)
        base_findings = got if base_findings is None else base_findings
        seen.append(got)
        if got != base_findings:
            violations.append(
                {
                    "direction": "X_P moved X_D",
                    "sample": i,
                    "assignment": a,
                    "differs": _differs(base_findings, got),
                }
            )

    # Direction two: X_D moves, X_P results do not. X_P is held at the middle random assignment.
    held = assignments[len(assignments) // 2]
    base_results = None
    _findings(pair, pair.records)
    seen_changed = []
    for i, ch in enumerate([[], *changes]):
        records = apply_change(pair, pair.records, ch)
        seen_changed.append(
            _findings(pair, records)
        )  # the domain has just run on the changed records
        got = _results(pair, _port(pair, held))
        base_results = got if base_results is None else base_results
        if got != base_results:
            violations.append(
                {
                    "direction": "X_D moved X_P",
                    "sample": i - 1,
                    "change": ch,
                    "differs": _differs(base_results, got),
                }
            )

    # The check is not vacuous: each factor does move under its own inputs.
    p_a, p_b = assignments[0], assignments[len(pair.onto.status_schemes[0].values)]
    process_moves = _results(pair, _port(pair, p_a)) != _results(pair, _port(pair, p_b))
    import byoo

    return {
        "base": str(Path(byoo.__file__).resolve().parent),
        "pair": pair_name,
        "seed": SEED,
        "assignments": assignments,
        "changes": changes,
        "violations": violations,
        "sensitivity": {
            "baseline findings": len(base_findings),
            "completeness findings": sum(
                f[0] in factors_pairs.COVERAGE_RULES for f in base_findings
            ),
            "conform findings": sum(f[0] in factors_pairs.CONFORM_RULES for f in base_findings),
            "guards refuse some subject": any(
                "passes=False" in v or "Refusal" in v
                for k, v in _results(pair, _port(pair, p_a)).items()
                if k.startswith(("guard:", "guard-run:"))
            ),
            "detect readers answer both ways": len(
                {v for k, v in _results(pair, _port(pair, p_a)).items() if k.startswith("detect:")}
            )
            > 1,
            "findings differ across changed records": len({json.dumps(f) for f in seen_changed})
            > 1,
            "process results differ across assignments": process_moves,
            "assignments run": len(assignments),
            "changes run": len(changes),
        },
    }


def main(argv: list[str]) -> int:
    root, name = argv
    sys.path.insert(0, os.path.abspath(root))
    sys.path.insert(1, str(Path(__file__).resolve().parent))
    print(json.dumps(run_probe(name)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
