"""ANT's domain ontology as an entry: the data byoo's loaders read, and the domain side of ANT's pairing.

The parts, each read by the base as it is:

- `ant.ttl`, ANT's vocabulary in the loader's meta-vocabulary (`ENTRY`), carried terms keeping ant-rdf's IRIs.
  Read by `byoo.domain.load_domain` into `DOMAIN`.
- `rules.ini`, each rule's kind, tier, sense and locality. Read by `byoo.domain.load_registry` into `REGISTRY`.
- `shapes/*.ttl`, ant-rdf's Tier-1 and Tier-2 shapes with only a `conform:rule` added to each carried shape
  (`SHAPES`), run by `byoo.domain.conform`.

What the loader keeps none of is stated here: how a record is identified (its IRI), the scope dimensions and
which types use them (DC-7), the actant as shareable with its identity fields (DC-8), the two references whose
cardinality is at least one, and the name and version of the domain (DC-14), read from the ontology header of
`ant.ttl` and, since WP6b-1, stated in the declaration itself (N-6's domain half). `declaration()` is the domain side of the pairing bundle (`byoo.assembly.Pairing.domain`).

`records(graph)` reads a graph of ant-rdf's data into the base's records: a subject with exactly one carried
type is one record, holding the values of the fields its type declares. `findings(graph)` is what the entry
finds on such a graph: the shape rules through `conform`, the cross-reference rules through the base's runner.
`CASES` are the worked cases of the snapshot (`../cases`), found from its directories.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path

from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

from byoo.assembly.domain import (
    Completeness,
    Constraint,
    DomainDeclaration,
    declaration_from,
)
from byoo.domain import (
    CONFORM,
    KINDS,
    Finding,
    Record,
    Registry,
    conform,
    load_domain,
    load_registry,
    parse_declarations,
    run,
)

HERE = Path(__file__).resolve().parent
TTL = HERE / "ant.ttl"
RULES = HERE / "rules.ini"
SHAPE_FILES = (HERE / "shapes" / "ant-shapes-core.ttl", HERE / "shapes" / "ant-shapes-warnings.ttl")
SNAPSHOT = HERE.parent / "cases"

ENTRY = Namespace("https://w3id.org/byoo/ant-entry#")
"""The namespace of the loader's meta-vocabulary in `ant.ttl`."""
ANT = Namespace("https://w3id.org/ant#")

TIERS = ("tier-1", "tier-2", "tier-3")
"""ANT's tiers, strictest first: the process side declares what each does (blocks, can be waived, advises)."""
SEVERITY_TIERS = {SH.Violation: "tier-1", SH.Warning: "tier-2", SH.Info: "tier-3"}
"""ant-rdf's SHACL severities, as ANT's tiers."""

IDENTITY = "by its IRI: one record per subject, named by the IRI ant-rdf gives it"
"""How a record is identified (the domain contract's identity statement)."""

DIMENSIONS = {"case": (), "perspective": ()}
"""The scope dimensions (DC-7). Their members are not fixed labels: a case is a directory of the data, and a
perspective is a record of type `perspective`. The declaration has no slot for members that are records, so
none is listed; the base judges no member here (judging is over the whole state, as ant-rdf does today)."""
SCOPES = {"practice": (), "inscription": ("case",), "perspective": ("case",)}
"""The dimensions each type uses, where it is not both: shared practices sit outside any case, and inscriptions
and perspectives belong to a case and to no perspective. Every other type uses case and perspective."""
SHAREABLE = {"actant": ("label", "description")}
"""DC-8: a shared actant is one item across perspectives, identified by its label and description."""
AT_LEAST_ONE = {("translation", "hasMoment"), ("characterization", "withinNetwork")}
"""References required with a cardinality of at least one (the loader's adapter reads a required one as one)."""

_FAMILIES = tuple(k for k in KINDS if k.startswith("completeness-"))

TBOX = Graph().parse(TTL)
DOMAIN = load_domain(TBOX, ENTRY)
REGISTRY = load_registry(parse_declarations(RULES.read_text(encoding="utf-8")), DOMAIN, TIERS)

CLASS_OF = {
    str(key): cls
    for cls, key in TBOX.subject_objects(ENTRY.key)
    if (cls, RDF.type, OWL.Class) in TBOX and (cls, RDF.type, ENTRY.Field) not in TBOX
}
"""Record type key -> the ant-rdf class it carries."""
TYPE_OF = {cls: key for key, cls in CLASS_OF.items()}
FIELD_PREDICATES = {
    str(TBOX.value(node, ENTRY.key)): TBOX.value(node, ENTRY.predicate)
    for node in TBOX.subjects(RDF.type, ENTRY.Field)
}
"""Field key -> the RDF predicate whose values the field holds."""
_FIELD_OF = {p: k for k, p in FIELD_PREDICATES.items()}

_ONTOLOGY = next(iter(TBOX.subjects(RDF.type, OWL.Ontology)))
NAME = str(TBOX.value(_ONTOLOGY, RDFS.label))
VERSION = str(TBOX.value(_ONTOLOGY, OWL.versionInfo))
"""The domain's name and version (DC-14), stated in the declaration and for a process record to cite."""


def _shapes() -> Graph:
    g = Graph()
    for f in SHAPE_FILES:
        g.parse(f)
    return g


SHAPES = _shapes()
SHAPE_RULES = frozenset(str(r) for r in SHAPES.objects(None, CONFORM.rule))
"""The rules the conformed shapes state, run through `conform`."""
RUN_RULES = tuple(rid for rid in REGISTRY.rules if rid not in SHAPE_RULES)
"""The rules no shape states, run by the base's checker of their kind (the cross-references)."""


def declaration() -> DomainDeclaration:
    """The domain side of ANT's pairing: the loaded domain, with what the loader does not keep stated."""
    base = declaration_from(DOMAIN)
    types = []
    for t in base.types:
        fields = tuple(
            replace(f, cardinality="at-least-one") if (t.key, f.key) in AT_LEAST_ONE else f
            for f in t.fields
        )
        types.append(
            replace(
                t,
                identity=IDENTITY,
                fields=fields,
                scopes=SCOPES.get(t.key, ("case", "perspective")),
                shareable=t.key in SHAREABLE,
                identity_fields=SHAREABLE.get(t.key, ()),
            )
        )
    constraints, completeness = [], []
    for r in REGISTRY.rules.values():
        if r.kind in _FAMILIES:
            completeness.append(Completeness(r.id, r.kind, r.types, r.tier))
        else:
            pairs = tuple((t, f) for t in r.types for f in r.fields)
            constraints.append(
                Constraint(r.id, r.kind, r.tier, r.sense, r.types, pairs, r.edge_types)
            )
    return replace(
        base,
        types=tuple(types),
        dimensions=dict(DIMENSIONS),
        constraints=tuple(constraints),
        completeness=tuple(completeness),
        name=NAME,
        version=VERSION,
    )


def records(graph: Graph) -> tuple[Record, ...]:
    """The records in a graph of ant-rdf's data, by id.

    A subject (an IRI) with exactly one carried type is a record of that type; a subject with none, or with two
    or more, is no record. A record holds, for each field its type declares, the values of the field's predicate:
    one value as text, several as a sorted tuple. A value-set field holds the IRI of its member.
    """
    out = []
    for s in sorted({s for s in graph.subjects(RDF.type, None) if isinstance(s, URIRef)}):
        keys = {TYPE_OF[c] for c in graph.objects(s, RDF.type) if c in TYPE_OF}
        if len(keys) != 1:
            continue
        (key,) = keys
        rt = DOMAIN.record_type(key)
        values: dict[str, object] = {}
        for f in rt.fields:
            found = sorted(str(o) for o in graph.objects(s, FIELD_PREDICATES[f.key]))
            if found:
                values[f.key] = found[0] if len(found) == 1 else tuple(found)
        out.append(Record(str(s), key, values))
    return tuple(out)


def findings(
    graph: Graph,
    *,
    shapes: Graph | None = None,
    registry: Registry | None = None,
    severity_tiers: Mapping[URIRef, str] | None = None,
) -> tuple[Finding, ...]:
    """Everything the entry finds on `graph`: its shapes through `conform`, its cross-reference rules through
    the base's runner. The keyword arguments replace a part of the entry (to compare the entry with a changed
    copy of itself); by default each is the entry's own."""
    shapes = SHAPES if shapes is None else shapes
    registry = REGISTRY if registry is None else registry
    tiers = SEVERITY_TIERS if severity_tiers is None else severity_tiers
    # the engine adds axioms to the shapes graph it is handed: it is handed a copy, so that neither the
    # entry's SHAPES nor a caller's graph changes
    copy = Graph()
    for t in shapes:
        copy.add(t)
    shaped = conform(graph, copy, registry=registry, tiers=tiers)
    run_rules = Registry(
        {rid: r for rid, r in registry.rules.items() if rid in RUN_RULES}, registry.exceptions
    )
    return shaped + run(run_rules, DOMAIN, records(graph))


def _find_cases() -> dict[str, tuple[Path, ...]]:
    root = SNAPSHOT / "instances" / "cases"
    return {
        d.name: tuple(sorted(d.rglob("*.ttl")))
        for d in sorted(root.iterdir())
        if d.is_dir() and any(d.rglob("*.ttl"))
    }


CASES = _find_cases()
"""Worked case name -> its data files in the snapshot."""
SHARED = tuple(sorted((SNAPSHOT / "instances" / "shared").rglob("*.ttl")))
"""The shared practices, outside any case."""


def case_graph(name: str) -> Graph:
    """One worked case's data with the shared practices, as one graph (ant-rdf's single-graph practice)."""
    g = Graph()
    for f in (*SHARED, *CASES[name]):
        g.parse(f, format="turtle")
    return g
