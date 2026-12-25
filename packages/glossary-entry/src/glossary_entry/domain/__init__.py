"""The glossary knowledge complex's published schema (version 1) as a domain entry: the data byoo's loaders read.

The parts, each read by the base as it is:

- `glossary.ttl`, the complex's types in the loader's meta-vocabulary (`ENTRY`), carried terms keeping the
  complex's IRIs. Read by `byoo.domain.load_domain` into `DOMAIN`.
- `rules.ini`, each rule's kind, tier, sense and locality, and for a rule the complex holds in its tool's code the
  lines it is held at. Read by `byoo.domain.load_registry` into `REGISTRY`.
- `../published/`, the complex's `ontology.ttl` and `shapes.ttl` as published. `SHAPES` is the published shapes
  with a `conform:rule` added to each carried shape (`SHAPE_RULES`) and the shapes not carried left out. Less
  FaceShape's closed triangle (`RUN_SHAPES`), it is run by `byoo.domain.conform` over a record graph read with the
  published ontology's statements, so that a shape on `kc:Edge` reaches a `trusts` edge as it does in the complex.
  The triangle is checked in code (`closed_triangle`), as the complex's tool checks it: as SPARQL it took about
  half a second a face (WP6b-2 B3c). The published shape is the tests' oracle.

What the loader keeps none of is stated here: how a record is identified (its IRI), the boundary's cardinality,
and the name and version of the domain (DC-14), read from the ontology header of `glossary.ttl`. There are no
scope dimensions: one complex is one scope. `declaration()` is the domain side of a pairing.

`records(graph)` reads a graph of the complex's data into the base's records; `findings(graph)` is what the entry
finds on such a graph: the shape rules through `conform`, the others through the base's runner, with the checks
the entry supplies (`CHECKS`) for the code rules no kind of the base checks and for the closed triangle.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import replace
from itertools import permutations
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

from byoo.assembly.domain import Completeness, Constraint, DomainDeclaration, declaration_from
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

from .. import guides

HERE = Path(__file__).resolve().parent
TTL = HERE / "glossary.ttl"
RULES = HERE / "rules.ini"
PUBLISHED_ONTOLOGY = HERE.parent / "published" / "ontology.ttl"
PUBLISHED_SHAPES = HERE.parent / "published" / "shapes.ttl"

ENTRY = Namespace("https://w3id.org/byoo/glossary-entry#")
"""The namespace of the loader's meta-vocabulary in `glossary.ttl`."""
GLOSSARYS = Namespace("https://example.org/glossary/shape#")
KCS = Namespace("https://w3id.org/kc/shape#")

TIERS = ("problem", "warning")
"""The glossary's tiers, strictest first: what `kcg check` returns (problems, warnings; src/kcg/ops.py:227)."""
SEVERITY_TIERS = {SH.Violation: "problem"}
"""The published shapes state no severity, so each result is a violation: a problem."""

IDENTITY = (
    "by its IRI: one record per element, named by the IRI the complex gives it (kcg builds it from what "
    "the element joins)"
)
"""How a record is identified (the domain contract's identity statement)."""

SHAPE_RULES = {
    GLOSSARYS.audienceShape: "GLO-AUDIENCE-FORM",
    GLOSSARYS.termShape: "GLO-TERM-FORM",
    GLOSSARYS.sourceShape: "GLO-SOURCE-FORM",
    GLOSSARYS.definitionShape: "GLO-DEFINITION-FORM",
    GLOSSARYS.canonical_definitionShape: "GLO-PROVENANCE",
    KCS.ElementShape: "GLO-ELEMENT-URI",
    KCS.EdgeShape: "GLO-EDGE",
    KCS.FaceShape: "GLO-FACE",
}
"""Each carried published shape and the rule it states (its property shapes and SPARQL constraints inherit it)."""
MAPPED = {KCS.ComplexShape: "GLO-CLOSURE"}
"""Each published shape not run, and the rule of a base kind that states it."""
BOUNDARY = {
    "trusts": ("audience", "source"),
    "uses": ("audience", "term"),
    "definition": ("term", "source"),
    "canonical-definition": ("trusts", "uses", "definition"),
}
"""The types an element's boundary joins, each once (src/kcg/ops.py:117-145, src/kcg/schema.py:61-65)."""

_FAMILIES = tuple(k for k in KINDS if k.startswith("completeness-"))

TBOX = Graph().parse(TTL)
DOMAIN = load_domain(TBOX, ENTRY)
REGISTRY = load_registry(parse_declarations(RULES.read_text(encoding="utf-8")), DOMAIN, TIERS)
ONTOLOGY = Graph().parse(PUBLISHED_ONTOLOGY)

CLASS_OF = {
    str(key): cls
    for cls, key in TBOX.subject_objects(ENTRY.key)
    if (cls, RDF.type, OWL.Class) in TBOX and (cls, RDF.type, ENTRY.Field) not in TBOX
}
"""Record type key -> the class of the complex it carries."""
TYPE_OF = {cls: key for key, cls in CLASS_OF.items()}
FIELD_PREDICATES = {
    str(TBOX.value(node, ENTRY.key)): TBOX.value(node, ENTRY.predicate)
    for node in TBOX.subjects(RDF.type, ENTRY.Field)
}
"""Field key -> the RDF predicate whose values the field holds."""

_ONTOLOGY = next(iter(TBOX.subjects(RDF.type, OWL.Ontology)))
NAME = str(TBOX.value(_ONTOLOGY, RDFS.label))
VERSION = str(TBOX.value(_ONTOLOGY, OWL.versionInfo))
"""The domain's name and version (DC-14)."""

CODE_HELD = {
    rid: r.note.split(": ", 1)[0]
    for rid, r in REGISTRY.rules.items()
    if r.note and r.note.startswith("src/kcg/")
}
"""Each rule the complex holds in its tool's code, and the lines it cites (kcg at 5216ac9)."""


def _shapes() -> Graph:
    g = Graph().parse(PUBLISHED_SHAPES)
    for shape in set(g.subjects(RDF.type, SH.NodeShape)) - set(SHAPE_RULES):
        for _, _, node in list(g.triples((shape, None, None))):
            g.remove((node, None, None))
        g.remove((shape, None, None))
    for shape, rule in SHAPE_RULES.items():
        g.add((shape, CONFORM.rule, Literal(rule)))
    return g


SHAPES = _shapes()


def without_triangle(shapes: Graph) -> Graph:
    """A copy of `shapes` less the SPARQL constraint of `kcs:FaceShape` (the closed triangle) and what it holds,
    as the complex's tool leaves it out (`shapes_without_triangle_query`, src/kcg/conformance.py:46-55): the
    entry checks the triangle in code (`closed_triangle`)."""
    out = Graph()
    for prefix, namespace in shapes.namespaces():
        out.bind(prefix, namespace)
    for t in shapes:
        out.add(t)
    for constraint in list(out.objects(KCS.FaceShape, SH.sparql)):
        out.remove((KCS.FaceShape, SH.sparql, constraint))
        todo = [constraint]
        while todo:
            node = todo.pop()
            todo += [o for o in out.objects(node, None) if isinstance(o, BNode)]
            out.remove((node, None, None))
    return out


RUN_SHAPES = without_triangle(SHAPES)
"""The shapes the entry runs: `SHAPES` less FaceShape's closed triangle, which `closed_triangle` checks."""
TRIANGLE_MESSAGE = str(SHAPES.value(SHAPES.value(KCS.FaceShape, SH.sparql), SH.message))
RUN_RULES = tuple(rid for rid in REGISTRY.rules if rid not in set(SHAPE_RULES.values()))
"""The rules no conformed shape states, run by the base's runner."""


def declaration() -> DomainDeclaration:
    """The domain side of a pairing: the loaded domain, with what the loader does not keep stated, and the
    templates and guidance of each record type (DC-12, `glossary_entry.guides`)."""
    base = declaration_from(DOMAIN)
    types = []
    for t in base.types:
        fields = tuple(
            replace(f, cardinality="at-least-one") if f.key == "boundedBy" else f for f in t.fields
        )
        types.append(replace(t, identity=IDENTITY, fields=fields))
    constraints, completeness = [], []
    for r in REGISTRY.rules.values():
        if r.kind in _FAMILIES:
            completeness.append(Completeness(r.id, r.kind, r.types, r.tier))
        else:
            pairs = tuple((t, f) for t in r.types for f in r.fields)
            reason = r.note if r.kind in REGISTRY.exceptions else None
            constraints.append(
                Constraint(
                    r.id, r.kind, r.tier, r.sense, r.types, pairs, r.edge_types, reason=reason
                )
            )
    exceptions = {k: v for k, v in REGISTRY.exceptions.items() if any(
        r.kind == k for r in REGISTRY.rules.values()
    )}  # fmt: skip
    return replace(
        base,
        types=tuple(types),
        constraints=tuple(constraints),
        completeness=tuple(completeness),
        exceptions=exceptions,
        templates=dict(guides.TEMPLATES),
        guidance=dict(guides.GUIDANCE),
        name=NAME,
        version=VERSION,
    )


def records(graph: Graph) -> tuple[Record, ...]:
    """The records in a graph of the complex's data, by id.

    A subject (an IRI) with exactly one carried type is a record of that type; a subject with none, or with two or
    more, is no record (the complex itself is none). A record holds, for each field its type declares, the values
    of the field's predicate: one value as text, several as a sorted tuple.
    """
    out = []
    for s in sorted({s for s in graph.subjects(RDF.type, None) if isinstance(s, URIRef)}):
        keys = {TYPE_OF[c] for c in graph.objects(s, RDF.type) if c in TYPE_OF}
        if len(keys) != 1:
            continue
        (key,) = keys
        values: dict[str, object] = {}
        for f in DOMAIN.record_type(key).fields:
            found = sorted(str(o) for o in graph.objects(s, FIELD_PREDICATES[f.key]))
            if found:
                values[f.key] = found[0] if len(found) == 1 else tuple(found)
        out.append(Record(str(s), key, values))
    return tuple(out)


def _listed(value) -> list:
    return [] if value is None else list(value) if isinstance(value, tuple) else [value]


def boundary_types(rule, domain, records):
    """GLO-EDGE-ENDS and GLO-FACE-SIDES: each boundary record that exists is of a type the element's type joins,
    and no such type is held twice. A boundary value reaching no record, and a boundary short of its count, are
    other rules' (GLO-CLOSURE, GLO-EDGE, GLO-FACE)."""
    type_of = {r.id: r.type for r in records}
    for r in records:
        if r.type in rule.types:
            reached = Counter(
                type_of[v] for v in _listed(r.values.get("boundedBy")) if v in type_of
            )
            if reached - Counter(BOUNDARY[r.type]):
                found = ", ".join(sorted(reached.elements()))
                joins = ", ".join(BOUNDARY[r.type])
                yield (
                    r.id,
                    f"the boundary reaches {found}; a {r.type} joins {joins}, each once",
                    "boundedBy",
                )


def sign_off(rule, domain, records):
    """GLO-SIGNOFF: an explicit face carries signedOffBy and signedOffAt; a face not explicit carries neither. Each
    value is read by its members (`_listed`), as a field of several values is: a face is explicit when `explicit`
    is among its provenances, and a sign-off field is held when one of its values is not blank."""
    for r in records:
        if r.type in rule.types:
            held = [
                k
                for k in ("signedOffBy", "signedOffAt")
                if any(str(v).strip() for v in _listed(r.values.get(k)))
            ]
            explicit = "explicit" in _listed(r.values.get("provenance"))
            if explicit and len(held) < 2:
                yield (
                    r.id,
                    "an explicit canonical definition needs signedOffBy and signedOffAt",
                    "provenance",
                )
            elif not explicit and held:
                yield r.id, "a sign-off on a canonical definition that is not explicit", held[0]


def closed_triangle(rule, domain, records):
    """GLO-FACE's closed triangle: the SPARQL constraint of `kcs:FaceShape`, checked in code as the complex's tool
    checks it (src/kcg/conformance.py:57-68), with the constraint's own condition, so that the findings are the
    published shape's: a face is reported once when three distinct edges of its boundary, each bounded by two
    distinct values, can be taken so that the first holds a value neither other holds. The count and the type of
    the edges are the property shape's, run as published. A boundary is read from the records, so an element
    that is no record bounds nothing here (its face's boundary then reaches no record: GLO-CLOSURE)."""
    ends = {r.id: set(_listed(r.values.get("boundedBy"))) for r in records}
    for r in records:
        if r.type in rule.types:
            sides = [e for e in sorted(ends[r.id]) if len(ends.get(e, ())) >= 2]
            if any(not ends[a] <= ends[b] | ends[c] for a, b, c in permutations(sides, 3)):
                yield r.id, TRIANGLE_MESSAGE


CHECKS = {
    "GLO-FACE": closed_triangle,
    "GLO-EDGE-ENDS": boundary_types,
    "GLO-FACE-SIDES": boundary_types,
    "GLO-SIGNOFF": sign_off,
}
"""The checks the entry supplies, by rule id: for the code rules whose kind the base holds no checker of, and for
GLO-FACE's closed triangle, beside its property shape."""


def findings(
    graph: Graph,
    *,
    shapes: Graph | None = None,
    registry: Registry | None = None,
    severity_tiers: Mapping[URIRef, str] | None = None,
) -> tuple[Finding, ...]:
    """Everything the entry finds on `graph`: its shapes through `conform` (over the graph with the published
    ontology's statements, so that a class target reaches the subclasses) less FaceShape's closed triangle, its
    other rules and that triangle through the base's runner. The keyword arguments replace a part of the entry (to compare it with a changed copy of itself)."""
    shapes = RUN_SHAPES if shapes is None else without_triangle(shapes)
    registry = REGISTRY if registry is None else registry
    tiers = SEVERITY_TIERS if severity_tiers is None else severity_tiers
    data = Graph()
    for t in graph:
        data.add(t)
    for t in ONTOLOGY:
        data.add(t)
    copy = Graph()
    for t in shapes:
        copy.add(t)
    shaped = conform(data, copy, registry=registry, tiers=tiers)
    run_rules = Registry(
        {rid: r for rid, r in registry.rules.items() if rid in RUN_RULES or rid in CHECKS},
        registry.exceptions,
    )
    return shaped + run(run_rules, DOMAIN, records(graph), checks=CHECKS)
