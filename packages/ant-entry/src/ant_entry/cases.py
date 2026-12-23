"""The readers of ANT's worked cases: a case snapshot read into the step's records, and judged by the entry.

A worked case is the set of Turtle files of one directory of the snapshot (`cases/instances/cases/<case>/`),
read with the shared practices (`cases/instances/shared/`), as ant-rdf reads it: one graph, the union of the
files (ADR-0001, decision 5 of ant-rdf). Each file's place gives its scope (DC-7): a file under
`perspectives/<p>/` of a case is in that case and perspective `p`; any other file of a case directory is in the
case only; a file under `perspectives/<p>/` beside the cases' folders is in perspective `p` and no case (a shared
item that states perspectives with no case, DC-8); a shared file is in no case and no perspective.

`read(scoped)` makes the step's records out of such files. A record is a subject with exactly one carried type
on the union (the entry's rule, `domain.records`), held under its IRI as a plain dict:

    {"type": <the ant-rdf class local name, as the process entry's actions write it>,
     "fields": {<field key>: [values]},          # each value text, or {"@id": <IRI>}
     "scope": {<dimension>: <member or members>}}

The fields are those the record's type declares, with the values of the union. The scope holds the dimensions
the type uses (`domain.SCOPES`): the case, and the perspectives whose files state something of the subject. A
shared actant (DC-8) is therefore one record whose perspective lists every perspective that declares it.

`graph_of(records)` is the inverse the entry's checks read: the graph whose findings the step judges.
`judge()` is the judge handed to the step: each whole state's graph through the entry's findings (its shapes
through `conform` and its cross-reference rules through the base's runner), each finding named as the step
names one (constraint or completeness rule, rule id, record). `report` is what a person is shown: the
findings that no waiver in force excuses.
"""

from __future__ import annotations

import functools
import hashlib
import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import RDF

from byoo.step import COMPLETENESS_RULE, CONSTRAINT, Finding, InMemoryTrialPort, WholeJudge
from byoo.tiers import Finding as WaivableFinding
from byoo.tiers import Tier, TierSet, WaiverLedger

from . import domain, process
from .operations import union

INSTANCES = domain.SNAPSHOT / "instances"

LOCAL = {str(cls).rsplit("#", 1)[-1]: key for key, cls in domain.CLASS_OF.items()}
"""A record's type as the process writes it (the class local name) -> the domain's type key."""
TYPE_NAME = {key: local for local, key in LOCAL.items()}
"""The domain's type key -> the class local name."""


@dataclass(frozen=True)
class Scoped:
    """One file of a case and its scope: dimension -> member."""

    path: Path
    scope: Mapping[str, str]
    graph: Graph


def scope_of(path: Path) -> dict[str, str]:
    """The scope a file's place in the snapshot gives it."""
    parts = path.relative_to(INSTANCES).parts
    if parts[0] == "perspectives" and len(parts) > 2:
        return {"perspective": parts[1]}
    if parts[0] != "cases":
        return {}
    out = {"case": parts[1]}
    if len(parts) > 4 and parts[2] == "perspectives":
        out["perspective"] = parts[3]
    return out


def scoped_graphs(case: str) -> tuple[Scoped, ...]:
    """The shared practices and one worked case's files, each parsed alone, with its scope."""
    return tuple(
        Scoped(f, scope_of(f), Graph().parse(f, format="turtle"))
        for f in (*domain.SHARED, *domain.CASES[case])
    )


def _value(term) -> Any:
    if isinstance(term, URIRef):
        return {"@id": str(term)}
    if isinstance(term, Literal) and term.language:
        return {"@value": str(term), "@language": term.language}
    if isinstance(term, Literal) and term.datatype is not None:
        return {"@value": str(term), "@type": str(term.datatype)}
    return str(term)


def _term(value: Any):
    if isinstance(value, Mapping) and "@id" in value:
        return URIRef(value["@id"])
    if isinstance(value, Mapping) and "@value" not in value:
        return _written(value)
    if isinstance(value, Mapping):
        dt = value.get("@type")
        return Literal(
            value["@value"],
            lang=value.get("@language"),
            datatype=URIRef(dt) if dt else None,
        )
    return Literal(value)


def read(scoped: Iterable[Scoped]) -> dict[str, dict[str, Any]]:
    """The records of a set of scoped files, by IRI (see the module note)."""
    files = tuple(scoped)
    union_graph = Graph()
    for s in files:
        for t in s.graph:
            union_graph.add(t)
    out: dict[str, dict[str, Any]] = {}
    for rec in domain.records(union_graph):
        subject = URIRef(rec.id)
        rt = domain.DOMAIN.record_type(rec.type)
        fields = {}
        for f in rt.fields:
            values = union(
                [],
                (_value(o) for o in union_graph.objects(subject, domain.FIELD_PREDICATES[f.key])),
            )
            if values:
                fields[f.key] = values
        scope: dict[str, Any] = {}
        for dim in domain.SCOPES.get(rec.type, tuple(domain.DIMENSIONS)):
            members = sorted(
                {s.scope[dim] for s in files if dim in s.scope and (subject, None, None) in s.graph}
            )
            if dim == "case" and len(members) == 1:
                scope[dim] = members[0]
            elif members:
                scope[dim] = members
        out[rec.id] = {"type": TYPE_NAME[rec.type], "fields": fields, "scope": scope}
    return out


def read_case(case: str) -> dict[str, dict[str, Any]]:
    """One worked case's records, read from the snapshot."""
    return read(scoped_graphs(case))


def case_port(case: str, port_type=InMemoryTrialPort, **kw) -> InMemoryTrialPort:
    """A trial port holding one worked case's records (stageless: the stage is empty)."""
    return port_type(stage="", records=read_case(case), **kw)


def graph_of(records: Mapping[str, Mapping[str, Any]]) -> Graph:
    """The graph of a state's records, as the entry's checks read it."""
    g = Graph()
    for name, rec in records.items():
        s = URIRef(name)
        g.add((s, RDF.type, domain.CLASS_OF[LOCAL[rec["type"]]]))
        for key, values in rec.get("fields", {}).items():
            for v in values:
                g.add((s, domain.FIELD_PREDICATES[key], _term(v)))
    return g


def _shapes() -> Graph:
    g = Graph()
    for t in domain.SHAPES:
        g.add(t)
    return g


def step_findings(graph: Graph) -> tuple[Finding, ...]:
    """The entry's findings on `graph`, named as the step names a finding. The shapes are handed to the
    engine as a copy: pySHACL adds axioms to the shapes graph it validates with, and the entry's own graph
    is read by other checks as it was read."""
    out = []
    for f in domain.findings(graph, shapes=_shapes()):
        rule = domain.REGISTRY.rules[f.rule]
        kind = COMPLETENESS_RULE if rule.kind.startswith("completeness-") else CONSTRAINT
        out.append(Finding(kind, f.rule, f.record, f.tier, f.sense, f.message, f.place))
    return tuple(sorted(out, key=lambda f: (f.id, f.record, f.place or "", f.message)))


def _digest(records: Mapping[str, Any]) -> str:
    return hashlib.sha256(json.dumps(records, sort_keys=True).encode()).hexdigest()


def judge() -> WholeJudge:
    """The step's judge for ANT's pairing: each whole state through the entry's findings. A state judged once
    is not judged again (the findings of a state depend on the state alone)."""
    held: dict[str, tuple[Finding, ...]] = {}

    def findings_of(copy) -> tuple[Finding, ...]:
        key = _digest(copy.records)
        if key not in held:
            held[key] = step_findings(graph_of(copy.records))
        return held[key]

    return WholeJudge(findings_of)


TIER_SET = TierSet(
    tuple(Tier(t.name, t.blocks, t.waivable, t.advisory) for t in process.TIERS.tiers)
)
"""The process entry's tiers, as the base's waiver filter reads them."""


def waivable(f: Finding) -> WaivableFinding:
    """A finding as a waiver names it: the rule, the record, the tier."""
    return WaivableFinding(f.id, f.record, f.tier)


@functools.cache
def _route():
    """The pairing's waiver route, built once (the pairing reads this module: imported when first asked)."""
    from .pairing import tool

    return tool().waiver_route()


def report(findings: Iterable[Finding], ledger: WaiverLedger, *, at: str) -> tuple[Finding, ...]:
    """The findings a person is shown at `at`: those that no waiver in force excuses, marked through the
    pairing's waiver route (`route.marked`, PC-29)."""
    found = tuple(findings)
    reported = _route().marked(found, ledger, at=at)
    return tuple(f for f, r in zip(found, reported, strict=True) if not r.waived)


# ---- the entry's form: its records as Turtle files, placed as the worked cases are -------------------


_FOLDER = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_-]*")
_RDF_JSON = URIRef(str(RDF) + "JSON")


def _members(value: Any) -> list[str] | None:
    out = list(value) if isinstance(value, list | tuple) else [value]
    if all(isinstance(m, str) and _FOLDER.fullmatch(m) for m in out):
        return out
    return None


def _folders(scope: Any) -> list[str]:
    if not isinstance(scope, Mapping):
        return ["shared"]
    in_cases = _members(scope["case"]) if "case" in scope else []
    perspectives = _members(scope["perspective"]) if "perspective" in scope else []
    if in_cases is None or perspectives is None:
        return [
            "shared"
        ]  # a scope no folder of the snapshot gives: the record is read with no scope
    if not in_cases:
        return [f"perspectives/{p}" for p in perspectives] or ["shared"]
    if not perspectives:
        return [f"cases/{c}" for c in in_cases]
    if len(in_cases) != 1:
        return ["shared"]
    return [f"cases/{in_cases[0]}/perspectives/{p}" for p in perspectives]


def places(name: str, record: Mapping[str, Any]) -> list[str]:
    """The files that hold a record, placed as the snapshot places them so that each file's place gives its
    scope (`scope_of`): `cases/<case>/perspectives/<perspective>/`, `cases/<case>/`, `perspectives/<perspective>/`
    (perspectives and no case), or `shared/`; one file per record type in each place. A scope that names no
    folder (a member that is not a folder's name, perspectives with several cases) is placed in `shared/`."""
    kind = record.get("type")
    stem = kind.lower() if isinstance(kind, str) and _FOLDER.fullmatch(kind) else "records"
    return [f"{f}/{stem}.ttl" for f in _folders(record.get("scope", {}))]


class _AsWritten(Literal):
    """A typed literal written in its long form, `"TRUE"^^xsd:boolean`, so its lexical form is the one given
    (Turtle's short forms, `true` and `42`, would write the value's canonical form instead)."""

    def _literal_n3(self, use_plain: bool = False, qname_callback=None) -> str:
        return super()._literal_n3(False, qname_callback)


def _written(value: Any):
    """A field's value as the term written for it: a text as a plain literal, a value object as its term (a
    typed literal with its lexical form as written), any other value as an `rdf:JSON` literal of its JSON."""
    if isinstance(value, str) and _encodes(value):
        return Literal(value)
    if isinstance(value, Mapping) and set(value) == {"@id"} and isinstance(value["@id"], str):
        return URIRef(value["@id"])
    if (
        isinstance(value, Mapping)
        and "@value" in value
        and isinstance(value["@value"], str)
        and _encodes(value["@value"])
        and set(value) in ({"@value"}, {"@value", "@language"}, {"@value", "@type"})
    ):
        kind = value.get("@type")
        if kind:
            return _AsWritten(value["@value"], datatype=URIRef(kind), normalize=False)
        return Literal(value["@value"], lang=value.get("@language"))
    text = json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=True)
    return Literal(text, datatype=_RDF_JSON)


def _encodes(text: str) -> bool:
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def written_graph(records: Mapping[str, Mapping[str, Any]]) -> Graph:
    """The graph of some records as the entry writes it to a file: the graph its checks read (`graph_of`) for
    the types and fields it declares, each value written as `_written` writes it, with ANT's prefix bound. A
    type or field it does not declare has no triple."""
    g = Graph()
    g.bind("ant", domain.ANT)
    for name, rec in records.items():
        s = URIRef(name)
        local = LOCAL.get(rec.get("type")) if isinstance(rec.get("type"), str) else None
        if local is not None:
            g.add((s, RDF.type, domain.CLASS_OF[local]))
        fields = rec.get("fields", {})
        for key, values in fields.items() if isinstance(fields, Mapping) else ():
            predicate = domain.FIELD_PREDICATES.get(key)
            if predicate is not None and isinstance(values, list):
                for v in values:
                    g.add((s, predicate, _written(v)))
    return g


def read_files(parsed: Mapping[str, Graph]) -> dict[str, dict[str, Any]]:
    """The records of files laid out as `places` lays them out, each path relative to the snapshot's
    instances folder and its graph already parsed: read as the worked cases are read (`read`)."""
    return read(
        Scoped(INSTANCES / path, scope_of(INSTANCES / path), g)
        for path, g in sorted(parsed.items())
    )


FORM = {
    "key": "rdf-turtle",
    "graph": written_graph,
    "places": places,
    "read": read_files,
    "placed": "scope",
}
"""The entry's form, named by key for an operating surface to resolve: RDF Turtle, with the entry's own
graph, placement and reader as the codec's settings, and the field a file's place gives (the scope)."""
