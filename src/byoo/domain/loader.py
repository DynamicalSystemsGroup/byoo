"""The domain loader: reads a domain ontology and offers it through one interface (DC-1 to DC-4, DC-6).

A domain ontology is an RDF graph (or a file of one) written in the loader's meta-vocabulary: record
types with a key, fields (required or optional, unconditionally, DC-2), value sets (DC-3), reference
fields that name a record type (DC-4) and edge types with their end pairs (DC-6). The meta-vocabulary
has fixed local names; the namespace they sit in is a parameter, so any pairing declares its domain
in a namespace of its own. The loader holds no name of any record type, field or edge type.

It takes a graph or a path and returns values. It writes nothing and opens no store of its own. A
status, a threshold or an order is not interpreted: the one status-like declaration a field may carry
(`required_from`) is handed on as the opaque text it is, for the coupling part of the base to read.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from rdflib import RDFS, Graph, Namespace
from rdflib.collection import Collection
from rdflib.namespace import RDF, SKOS

TEXT = "text"
VALUE_SET = "value-set"
REFERENCE = "reference"


@dataclass(frozen=True)
class FieldDecl:
    """A field of a record type (DC-2)."""

    key: str  # the key by which a record holds it
    definition: str | None
    value_set: tuple[str, ...] | None  # the permitted values, in the order declared (DC-3)
    target_type: str | None  # a reference field (DC-4): the record type its values must reach
    required_from: str | None = None  # opaque text of a declared threshold, None when none (DC-2)

    @property
    def kind(self) -> str:
        """The value kind: a reference, a member of a value set, or plain text."""
        if self.target_type is not None:
            return REFERENCE
        return VALUE_SET if self.value_set is not None else TEXT


@dataclass(frozen=True)
class RecordTypeDecl:
    """A record type (DC-1) with the fields it requires and the fields it allows."""

    key: str
    label: str
    definition: str | None
    description: str | None
    required: tuple[FieldDecl, ...]
    optional: tuple[FieldDecl, ...]

    @property
    def fields(self) -> tuple[FieldDecl, ...]:
        return self.required + self.optional

    def field(self, key: str) -> FieldDecl | None:
        return next((f for f in self.fields if f.key == key), None)


@dataclass(frozen=True)
class EdgeTypeDecl:
    """An edge type (DC-6): its admissible (from type, to type) pairs and the one it opposes."""

    name: str  # the local name of the declaring term
    label: str
    slug: str
    verb: str
    ends: tuple[tuple[str, str], ...]  # (from type key, to type key), in the order declared
    definition: str | None
    conflict: bool = False
    opposes: str | None = None  # the slug of the edge type whose sense this one inverts

    def joins(self, from_type: str | None, to_type: str | None) -> bool:
        return (from_type, to_type) in self.ends


@dataclass(frozen=True)
class Domain:
    """A loaded domain ontology."""

    record_types: dict[str, RecordTypeDecl]  # by key
    edge_types: dict[str, EdgeTypeDecl]  # by slug, in the order the graph yields them

    def record_type(self, key: str) -> RecordTypeDecl | None:
        return self.record_types.get(key)

    def fields_of(self, key: str) -> tuple[FieldDecl, ...]:
        return self.record_types[key].fields

    def value_set(self, type_key: str, field_key: str) -> tuple[str, ...] | None:
        rt = self.record_types.get(type_key)
        f = rt.field(field_key) if rt else None
        return None if f is None else f.value_set

    def value_sets(self) -> dict[tuple[str, str], tuple[str, ...]]:
        return {
            (rt.key, f.key): f.value_set
            for rt in self.record_types.values()
            for f in rt.fields
            if f.value_set is not None
        }

    def references(self) -> list[tuple[str, str, str]]:
        """(record type, field key, target record type) for every reference field."""
        return sorted(
            (rt.key, f.key, f.target_type)
            for rt in self.record_types.values()
            for f in rt.fields
            if f.target_type is not None
        )

    def edge_type(self, slug: str) -> EdgeTypeDecl | None:
        return self.edge_types.get(slug)

    def edge_types_between(self, from_type: str, to_type: str) -> list[EdgeTypeDecl]:
        return [e for e in self.edge_types.values() if e.joins(from_type, to_type)]


def _text(g: Graph, s, p) -> str | None:
    o = g.value(s, p)
    return None if o is None else str(o)


def _value_set(g: Graph, vs) -> tuple[str, ...]:
    if (vs, RDF.type, SKOS.OrderedCollection) in g:
        members = Collection(g, g.value(vs, SKOS.memberList))
        return tuple(str(g.value(m, SKOS.notation)) for m in members)
    return tuple(str(v) for v in Collection(g, vs))


def _field(g: Graph, ns: Namespace, node) -> FieldDecl:
    vs = g.value(node, ns.valueSet)
    required_from = g.value(node, ns.requiredFrom)
    return FieldDecl(
        key=_text(g, node, ns.key),
        definition=_text(g, node, SKOS.definition),
        value_set=None if vs is None else _value_set(g, vs),
        target_type=_text(g, node, ns.targetType),
        required_from=None if required_from is None else _text(g, required_from, SKOS.notation),
    )


def _fields(g: Graph, ns: Namespace, cls, prop) -> tuple[FieldDecl, ...]:
    return tuple(sorted((_field(g, ns, f) for f in g.objects(cls, prop)), key=lambda f: f.key))


def _record_types(g: Graph, ns: Namespace) -> dict[str, RecordTypeDecl]:
    found = {}
    for cls in g.subjects(ns.key, None):
        if (cls, RDF.type, None) not in g or ns.Field in g.objects(cls, RDF.type):
            continue
        key = _text(g, cls, ns.key)
        found[key] = RecordTypeDecl(
            key=key,
            label=_text(g, cls, SKOS.prefLabel) or str(g.value(cls, RDFS.label)),
            definition=_text(g, cls, SKOS.definition),
            description=_text(g, cls, ns.pageDescription),
            required=_fields(g, ns, cls, ns.requiredField),
            optional=_fields(g, ns, cls, ns.optionalField),
        )
    return dict(sorted(found.items()))


def _edge_types(g: Graph, ns: Namespace) -> dict[str, EdgeTypeDecl]:
    key_of = {c: _text(g, c, ns.key) for c in g.subjects(ns.key, None)}
    found = {}
    for e in g.subjects(RDF.type, ns.EdgeType):
        if e == ns.EdgeType:
            continue
        opposed = g.value(e, ns.opposes)
        edge = EdgeTypeDecl(
            name=str(e).removeprefix(str(ns)),
            label=str(g.value(e, RDFS.label)),
            slug=_text(g, e, ns.slug),
            verb=_text(g, e, ns.verb),
            ends=tuple(
                tuple(key_of[n] for n in Collection(g, lst))
                for lst in g.objects(e, ns.endpointOrder)
            ),
            definition=_text(g, e, SKOS.definition),
            conflict=(e, RDF.type, ns.ConflictEdgeType) in g,
            opposes=None if opposed is None else _text(g, opposed, ns.slug),
        )
        found[edge.slug] = edge
    return found


def load_domain(source: Graph | str | Path, ns: Namespace, fmt: str = "turtle") -> Domain:
    """Read the domain ontology in `source` (a parsed graph, or a path to a file of one).

    `ns` is the namespace of the meta-vocabulary the ontology is written in.
    """
    if isinstance(source, Graph):
        g = source
    else:
        g = Graph().parse(source, format=fmt)
    ns = Namespace(str(ns))
    return Domain(record_types=_record_types(g, ns), edge_types=_edge_types(g, ns))
