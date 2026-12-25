"""One record as Turtle, deterministically (TS-5 decision W1).

The writer is rdflib's Turtle serializer as it is, pinned by `uv.lock`. A record is one subject, named by
its id; no blank node is written. An instant is a typed `xsd:dateTime` in the UTC `+00:00` form that rdflib
reads back unchanged, so a value read back equals the value written and the id recomputes. A set of ids
(`after`) is a set of objects of one predicate, so a set of one stays a set.
"""

from __future__ import annotations

from rdflib import RDF, BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import XSD

from byoo.records.kinds import (
    ID_PATTERN,
    KINDS,
    AlteredRecord,
    FieldType,
    KindRegistry,
    Record,
    Refused,
    StoreError,
    Value,
    normalise_instant,
)
from byoo.shown import shown_name, shown_repr, type_name

B = Namespace("urn:byoo:")
R = Namespace("urn:byoo:rec/")

__all__ = ["B", "R", "from_turtle", "normalise_instant", "record_id", "to_turtle"]


def record_id(record: Record) -> str:
    """The id of a record: content plus actor and time (see `Record.id`)."""
    return record.id


def to_turtle(record: Record, kinds: KindRegistry | None = None) -> str:
    registry = kinds if kinds is not None else KINDS
    try:
        types = registry.field_types(record.kind)
    except KeyError:
        raise StoreError(f"kind {shown_repr(record.kind)} is not in the registry") from None
    for (
        name,
        value,
    ) in record.fields.items():  # a record made by hand may hold what a record never holds
        for item in value if type(value) is tuple else (value,):
            if type(item) is not str:
                raise StoreError(
                    f"field {shown_repr(name)} of {shown_name(record.kind)} holds {type_name(item)}, not a text"
                )
    g = Graph()
    g.bind("b", B)
    g.bind("r", R)
    g.bind("xsd", XSD)
    s = R[record.id]
    g.add((s, RDF.type, B[record.kind]))
    for name, value in record.fields.items():
        if name not in types:
            raise StoreError(
                f"field {shown_repr(name)} is not a field of {shown_name(record.kind)}"
            )
        kind = types[name].type
        for item in value if type(value) is tuple else (value,):
            if kind in (FieldType.ID, FieldType.IDS):
                obj = R[item]
            elif kind is FieldType.INSTANT:
                obj = Literal(item, datatype=XSD.dateTime)
            else:
                obj = Literal(item)
            g.add((s, B[name], obj))
    return g.serialize(format="turtle")


def from_turtle(text: str, kinds: KindRegistry | None = None) -> Record:
    """The record a file holds. Raises `StoreError` for a file that is not exactly one well-formed record."""
    registry = kinds if kinds is not None else KINDS
    g = Graph()
    try:
        g.parse(data=text, format="turtle")
    except Exception as err:  # noqa: BLE001 (rdflib raises several parser error types)
        raise StoreError(f"not Turtle: {shown_name(str(err))}") from None
    subjects = set(g.subjects())
    if len(subjects) != 1 or any(isinstance(n, BNode) for t in g for n in t):
        raise StoreError(f"expected one record and no blank node, found {len(subjects)} subjects")
    (s,) = subjects
    kind_nodes = list(g.objects(s, RDF.type))
    if len(kind_nodes) != 1 or not str(kind_nodes[0]).startswith(str(B)):
        raise StoreError("a record has exactly one kind")
    kind = str(kind_nodes[0])[len(str(B)) :]
    if kind not in registry:
        raise StoreError(f"kind {shown_repr(kind)} is not in the registry")
    types = registry.field_types(kind)
    fields: dict[str, Value] = {}
    for p, o in g.predicate_objects(s):
        if p == RDF.type:
            continue
        name = str(p)[len(str(B)) :]
        if not str(p).startswith(str(B)) or name not in types:
            raise StoreError(f"{shown_name(kind)} has no field {shown_name(str(p))}")
        spec = types[name]
        if spec.type in (FieldType.ID, FieldType.IDS):
            if not isinstance(o, URIRef) or not str(o).startswith(str(R)):
                raise StoreError(f"field {shown_repr(name)} is not a record reference")
            value = str(o)[len(str(R)) :]
            if not ID_PATTERN.fullmatch(value):
                raise StoreError(
                    f"field {shown_repr(name)} names {shown_repr(value)}, not a record id"
                )
        elif spec.type is FieldType.INSTANT:
            if not isinstance(o, Literal) or o.datatype != XSD.dateTime:
                raise StoreError(f"field {shown_repr(name)} is not a typed xsd:dateTime")
            value = str(o)
            try:
                canonical = normalise_instant(value)
            except Refused:
                canonical = None
            if canonical != value:
                raise StoreError(
                    f"field {shown_repr(name)} {shown_repr(value)} is not in the +00:00 UTC form"
                )
        else:
            if not isinstance(o, Literal) or o.datatype is not None:
                raise StoreError(f"field {shown_repr(name)} is not a plain text")
            value = str(o)
        if spec.type is FieldType.IDS:
            fields[name] = tuple(sorted((*fields.get(name, ()), value)))
        elif name in fields:
            raise StoreError(f"field {shown_repr(name)} is given twice")
        else:
            fields[name] = value
    record = Record(kind, fields)
    if str(s) != str(R[record.id]):
        raise AlteredRecord(
            f"the record named {shown_name(str(s))} holds content that makes it {record.id}"
        )
    return record
