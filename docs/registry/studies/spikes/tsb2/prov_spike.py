"""TS-B2 spike: a small trajectory's landings written as PROV-O (and EARL) triples by hand, then checked.

Not a deliverable implementation (WP6b OD6 (a) gives that to unit B4). It shows that the draft mapping
table of `tsb2-mapping.md` is expressible over the base's records as they are, with the base unchanged.

The trajectory is built on the synthetic `crates` pairing of `tests/surface/surface_kit.py` (no SCAT, ANT
or koi data), through the base's own step over `RecordsTrialPort` and a records store in a temporary
folder. The mapping reads only the store's records and the process ontology's role kinds (PC-20).

Run from the repository root:
    uv run --frozen --all-packages python docs/registry/studies/spikes/tsb2/prov_spike.py [--write]
With --write it rewrites `landings.ttl` and `output.txt` beside this file; with no argument it prints the
summary and exits 1 if any check fails. Its output is deterministic (a fixed clock, no blank node).
"""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from datetime import timedelta
from pathlib import Path

from rdflib import RDF, RDFS, Graph, Literal, Namespace, URIRef
from rdflib.namespace import PROV, XSD

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tests" / "surface"))

import surface_kit as kit

from byoo.process import RoleKind
from byoo.records import Declaration, RecordStore
from byoo.step import STEP_KINDS, RecordsTrialPort, Request, Step, WholeJudge

# EARL 1.0 Schema (W3C Working Group Note, 2017-02-02) is not in rdflib: declared here by hand.
EARL = Namespace("http://www.w3.org/ns/earl#")
EARL_TERMS = {
    "Assertion",
    "Assertor",
    "TestSubject",
    "TestCriterion",
    "TestCase",
    "TestResult",
    "assertedBy",
    "subject",
    "test",
    "result",
    "mode",
    "outcome",
    "automatic",
    "manual",
    "passed",
    "failed",
}
B = Namespace("urn:byoo:")  # the base's own record namespace (byoo.records.serialize.B)
REC = Namespace("urn:byoo:rec/")  # the base's record ids (byoo.records.serialize.R)
AGENT = Namespace("urn:byoo:agent/")
ROLE = Namespace("urn:byoo:role/")
SUBJECT = Namespace("urn:byoo:record/")
RULE = Namespace("urn:byoo:rule/")
FINDING = Namespace("urn:byoo:finding/")
ATTACHMENT = Namespace("urn:byoo:attachment/")
JUDGE = AGENT["the-step-judge"]


# ------------------------------------------------------------------ the trajectory (counts only)


def build_trajectory(folder: Path):
    seed = kit.crates_seeds()["two"]()
    store = RecordStore(folder, Declaration(kinds=STEP_KINDS))
    port = RecordsTrialPort(store, stage=seed.stage, records=json.loads(json.dumps(seed.records)))
    tick = iter(range(1000))

    def clock():
        return kit.T0 + timedelta(minutes=next(tick))

    step = Step(
        kit.CRATES_PROCESS,
        port,
        kit.CRATES_OPERATIONS,
        kit.GuardRegistry({"weighed": kit._weighed}),
        True,
        judge=WholeJudge(kit.crate_findings),
        clock=clock,
    )
    landed, refused = [], []

    def land(request, trial=None):
        got = step.land(request, trial)
        (landed if type(got).__name__ == "Landing" else refused).append((request.action, got))
        return got

    # 1. a person packs one crate
    land(Request("pack", "ana", "keeper", params={"name": "c3", "crate": kit.crate()}))
    # 2. a machine packs one crate (a machine role may act, PC-21)
    land(Request("pack", "bot", "robot", params={"name": "c4", "crate": kit.crate()}))
    # 3. a machine tries the plan-mode-by-default action with an attestation: refused, nothing appended
    land(Request("load_all", "bot", "robot", attachments={"stamp": "s0"}, params={"crates": {}}))
    # 4. a person runs it as a trial, then lands it on that trial with the attestation (PC-30, PC-26)
    req = Request(
        "load_all",
        "ana",
        "keeper",
        attachments={"stamp": "s1"},
        params={"crates": {"c5": kit.crate(), "c6": kit.crate()}},
    )
    land(req, step.trial(req))
    # 5. a person lands a waiver action with its justification attachment (PC-29 through PC-32)
    land(Request("excuse", "bo", "keeper", attachments={"words": "w1"}, params={}))
    # 6. a person moves the stage (a stage action, PC-7)
    land(Request("move", "ana", "keeper", params={"to": "dock"}))
    return store, port, landed, refused


# ------------------------------------------------------------------ the draft mapping, by hand


def _h(*parts: str) -> str:
    return hashlib.sha256("\x1f".join(parts).encode()).hexdigest()[:32]


def map_records(records, roles: dict[str, RoleKind], *, earl: bool = True) -> Graph:
    """The store's records of one trajectory as PROV-O (and, when `earl`, EARL) triples, no blank node."""
    g = Graph()
    for prefix, ns in (
        ("prov", PROV),
        ("earl", EARL),
        ("b", B),
        ("r", REC),
        ("agent", AGENT),
        ("role", ROLE),
        ("subject", SUBJECT),
        ("rule", RULE),
        ("finding", FINDING),
        ("attachment", ATTACHMENT),
        ("xsd", XSD),
    ):
        g.bind(prefix, ns)
    landings = {r["seq"]: r for r in records if r.kind == "Landed"}

    def agent(identity: str, role: str | None) -> URIRef:
        a = AGENT[identity]
        kind = roles.get(role or "")
        g.add((a, RDF.type, PROV.Agent))
        if kind is RoleKind.PERSON:
            g.add((a, RDF.type, PROV.Person))
        elif kind is RoleKind.MACHINE:
            g.add((a, RDF.type, PROV.SoftwareAgent))
        return a

    def instant(value: str) -> Literal:
        return Literal(value, datatype=XSD.dateTime)

    previous = None
    for seq in sorted(landings):
        r = landings[seq]
        act = REC[r.id + "-activity"]
        g.add((act, RDF.type, PROV.Activity))
        g.add((act, RDFS.label, Literal(r["action"])))
        g.add((act, PROV.startedAtTime, instant(r["at"])))
        g.add((act, PROV.endedAtTime, instant(r["at"])))
        g.add((act, B.seq, Literal(seq)))
        g.add((act, B.landedAs, REC[r.id]))
        if previous is not None:
            g.add((act, PROV.wasInformedBy, previous))
        previous = act
        if r.get("by"):
            who = agent(r["by"], r.get("role"))
            g.add((act, PROV.wasAssociatedWith, who))
            assoc = REC[r.id + "-association"]
            g.add((act, PROV.qualifiedAssociation, assoc))
            g.add((assoc, RDF.type, PROV.Association))
            g.add((assoc, PROV.agent, who))
            if r.get("role"):
                g.add((assoc, PROV.hadRole, ROLE[r["role"]]))
                g.add((ROLE[r["role"]], RDF.type, PROV.Role))
        if r.get("decider"):
            g.add((act, B.decider, Literal(r["decider"])))
        for f in json.loads(r.get("findings") or "[]"):
            node = FINDING[_h(r.id, f["kind"], f["id"], f["record"])]
            g.add((node, RDF.type, PROV.Entity))
            g.add((node, PROV.wasGeneratedBy, act))
            g.add((node, PROV.generatedAtTime, instant(r["at"])))
            g.add((node, PROV.wasAttributedTo, JUDGE))
            g.add((node, B.tier, Literal(f["tier"])))
            g.add((node, B.sense, Literal(f["sense"])))
            if earl:
                res = FINDING[_h(r.id, f["kind"], f["id"], f["record"]) + "-result"]
                g.add((node, RDF.type, EARL.Assertion))
                g.add((node, EARL.assertedBy, JUDGE))
                g.add((node, EARL.subject, SUBJECT[f["record"]]))
                g.add((node, EARL.test, RULE[f["id"]]))
                g.add((node, EARL.mode, EARL.automatic))
                g.add((node, EARL.result, res))
                g.add((res, RDF.type, EARL.TestResult))
                g.add((res, EARL.outcome, EARL.failed))
        g.add((JUDGE, RDF.type, PROV.SoftwareAgent))
        g.add((JUDGE, RDF.type, PROV.Agent))
        if earl:
            g.add((JUDGE, RDF.type, EARL.Assertor))

    for r in records:
        if r.kind not in ("Attached", "SignOff") or not r.get("seq"):
            continue
        landing = landings[r["seq"].split(".")[0]]
        act = REC[landing.id + "-activity"]
        ent = REC[r.id]
        g.add((ent, RDF.type, PROV.Entity))
        g.add((ent, PROV.wasGeneratedBy, act))
        g.add((ent, PROV.generatedAtTime, instant(r["at"])))
        g.add((ent, RDFS.label, Literal(f"{r['action']}/{r['name']}")))
        if r.get("by"):
            g.add((ent, PROV.wasAttributedTo, agent(r["by"], r.get("role"))))
        if r.kind == "SignOff" and earl:
            node = REC[r.id + "-assertion"]
            res = REC[r.id + "-result"]
            g.add((node, RDF.type, EARL.Assertion))
            g.add((node, EARL.assertedBy, AGENT[r["by"]]))
            g.add((AGENT[r["by"]], RDF.type, EARL.Assertor))
            # `over` is free text (the action and its parameters), not a resource: the attested
            # subject is taken as the landing itself, and the text is kept in byoo's own term.
            g.add((node, EARL.subject, act))
            g.add((node, B.over, Literal(r["over"])))
            g.add((node, EARL.test, ATTACHMENT[f"{r['action']}/{r['name']}"]))
            g.add((node, EARL.mode, EARL.manual))
            g.add((node, EARL.result, res))
            g.add((res, RDF.type, EARL.TestResult))
            g.add((res, EARL.outcome, EARL.passed))
            g.add((node, PROV.wasDerivedFrom, ent))
    return g


# ------------------------------------------------------------------ the offline checks


def checks(g: Graph, text: str, port, roles) -> list[tuple[str, bool, str]]:
    out: list[tuple[str, bool, str]] = []

    def ask(q: str) -> list:
        return list(
            g.query(
                q, initNs={"prov": PROV, "earl": EARL, "b": B, "rdfs": RDFS, "finding": FINDING}
            )
        )

    again = Graph().parse(data=text, format="turtle")
    out.append(
        (
            "parses with rdflib and round-trips (same triples)",
            set(again) == set(g),
            f"{len(again)} triples",
        )
    )
    bnodes = [t for t in g for n in t if n.__class__.__name__ == "BNode"]
    out.append(("no blank node (TS-F5's ask, TS-3's finding)", not bnodes, f"{len(bnodes)} found"))
    bad_prov = []
    for t in g:
        for n in t:
            if isinstance(n, URIRef) and str(n).startswith(str(PROV)):
                try:
                    getattr(PROV, str(n)[len(str(PROV)) :])
                except AttributeError:
                    bad_prov.append(str(n))
    out.append(
        (
            "every prov: term is a PROV-O term (rdflib's closed PROV namespace)",
            not bad_prov,
            f"{len(bad_prov)} unknown",
        )
    )
    bad_earl = sorted(
        {
            str(n)
            for t in g
            for n in t
            if isinstance(n, URIRef)
            and str(n).startswith(str(EARL))
            and str(n)[len(str(EARL)) :] not in EARL_TERMS
        }
    )
    out.append(("every earl: term is in the EARL 1.0 Schema list", not bad_earl, f"{bad_earl}"))
    acts = ask("SELECT ?a WHERE { ?a a prov:Activity }")
    traj = port.trajectory()
    out.append(
        (
            "one activity per landing (UC-27 (iii): provenance equals the trajectory)",
            len(acts) == len(traj),
            f"{len(acts)} activities, {len(traj)} landings",
        )
    )
    missing = ask(
        """SELECT ?a WHERE { ?a a prov:Activity .
           FILTER NOT EXISTS { ?a prov:startedAtTime ?t ; prov:qualifiedAssociation ?q .
                               ?q prov:agent ?g ; prov:hadRole ?r } }"""
    )
    out.append(
        (
            "each landing names agent, role and time (UC-1c; R-20)",
            not missing,
            f"{len(missing)} lacking",
        )
    )
    declaring = sorted(a.name for a in kit.CRATES_PROCESS.actions if a.attachments)
    why = []
    for name in declaring:
        why += ask(
            f"""SELECT ?a WHERE {{ ?a a prov:Activity ; rdfs:label "{name}" .
               FILTER NOT EXISTS {{ ?e prov:wasGeneratedBy ?a ; a prov:Entity ;
                                    prov:wasAttributedTo ?g . ?g a prov:Person .
                                    FILTER (!STRSTARTS(STR(?e), STR(finding:))) }} }}"""
        )
    out.append(
        (
            (
                "each landing of an action declaring an attachment carries its justification or "
                "signature, attributed to a person (UC-1d (iv); R-20)"
            ),
            not why,
            f"{len(why)} lacking, over actions {declaring}",
        )
    )
    late = ask(
        """SELECT ?a WHERE { ?a prov:startedAtTime ?s ; prov:endedAtTime ?e . FILTER (?e < ?s) }"""
    )
    out.append(
        (
            "PROV-CONSTRAINTS start precedes end (as an offline query)",
            not late,
            f"{len(late)} violations",
        )
    )
    twice = ask("""SELECT ?e WHERE { ?e prov:wasGeneratedBy ?a1, ?a2 . FILTER (?a1 != ?a2) }""")
    out.append(
        (
            "PROV-CONSTRAINTS generation uniqueness (as an offline query)",
            not twice,
            f"{len(twice)} violations",
        )
    )
    outside = ask(
        """SELECT ?e WHERE { ?e prov:wasGeneratedBy ?a ; prov:generatedAtTime ?t .
           ?a prov:startedAtTime ?s ; prov:endedAtTime ?f . FILTER (?t < ?s || ?t > ?f) }"""
    )
    out.append(
        (
            "PROV-CONSTRAINTS generation within its activity's interval (as an offline query)",
            not outside,
            f"{len(outside)} violations",
        )
    )
    both = ask("SELECT ?x WHERE { ?x a prov:Entity , prov:Activity }")
    out.append(
        (
            "PROV-CONSTRAINTS entity and activity disjoint (as an offline query)",
            not both,
            f"{len(both)} violations",
        )
    )
    mismatch = ask(
        """SELECT ?a WHERE { ?a prov:qualifiedAssociation ?q . ?q prov:agent ?g .
           FILTER NOT EXISTS { ?a prov:wasAssociatedWith ?g } }"""
    )
    out.append(
        (
            "PROV-O qualification agrees with its unqualified form",
            not mismatch,
            f"{len(mismatch)} violations",
        )
    )
    role_place = ask(
        """SELECT ?x WHERE { ?x prov:hadRole ?r . FILTER NOT EXISTS { ?x a prov:Association } }"""
    )
    out.append(
        (
            "prov:hadRole only on an Association (its PROV-O domain)",
            not role_place,
            f"{len(role_place)} violations",
        )
    )
    machine_manual = ask(
        """SELECT ?n WHERE { ?n earl:mode earl:manual ; earl:assertedBy ?g .
           FILTER NOT EXISTS { ?g a prov:Person } }"""
    )
    out.append(
        (
            "PC-21: every manual (person) assertion is by a prov:Person",
            not machine_manual,
            f"{len(machine_manual)} violations",
        )
    )
    return out


def main(argv: list[str]) -> int:
    roles = {r.name: r.kind for r in kit.CRATES_PROCESS.roles}
    with tempfile.TemporaryDirectory() as tmp:
        store, port, landed, refused = build_trajectory(Path(tmp) / "records")
        records = store.records()
        g = map_records(records, roles)
        text = g.serialize(format="turtle")
        results = checks(g, text, port, roles)
        prov_only = map_records(records, roles, earl=False)
        kinds: dict[str, int] = {}
        for r in records:
            kinds[r.kind] = kinds.get(r.kind, 0) + 1
    lines = [
        "TS-B2 spike output (prov_spike.py). Synthetic `crates` pairing; counts only.",
        f"landings: {len(landed)}; refusals: {len(refused)} (nothing appended for a refusal, MX-9)",
        "records in the store by kind: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())),
        f"triples: {len(g)} with EARL, {len(prov_only)} PROV-O only",
        "",
    ]
    for name, ok, detail in results:
        lines.append(f"{'pass' if ok else 'FAIL'}  {name}  ({detail})")
    report = "\n".join(lines) + "\n"
    print(report, end="")
    if argv == ["--write"]:
        (HERE / "landings.ttl").write_text(text)
        (HERE / "output.txt").write_text(report)
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
