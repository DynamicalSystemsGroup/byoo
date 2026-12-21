"""The joined graph: the vault's structure export and the store's records as one graph (R-11 b).

The export (X_D, a graph the pairing builds from the pages) and the records (X_P) meet on the record's name:
each record that names a page (its `subject`, or the thing a sign-off is `over`) gets one triple
`record b:about <the page's node>`, so a question that spans both, "pages at status s that have a waiver", is
one query. The records are written into the graph as the store writes them (`urn:byoo:` terms, one subject per
record id); the export is copied in unchanged and never edited.

What is the pairing's. How an export node is named (`name_of`: node to page name, or None for a node that is
no page) and which predicate holds the page's status (`status_predicate`; the value may be a literal or an
IRI whose last segment is the status, or any function of the object, `status_value`). The base knows neither.

Names. A name joins to the one node that bears it. A name borne by two nodes is ambiguous and joins to none; a
name with no node (a page of a type the export does not write) stays a name. Both are listed by `unjoined()`.
A record of a name that a `carries` renaming moved joins to the new name's node (`reconcile.Names`); one
that a `retires` renaming left stays with the old name.

Order. The export and the records may be loaded in any order, in pieces, and the records in any order: the
graph is built from the sets loaded when it is asked for, so every answer is a function of the sets, and
`pages_at_status` returns nodes sorted. Nothing is indexed or kept between runs; `from_store` loads all the
store's records once.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from rdflib import RDF, Graph, Literal, URIRef
from rdflib.namespace import XSD
from rdflib.query import Result
from rdflib.term import Node

from byoo.records.kinds import KINDS, FieldType, KindRegistry, Record
from byoo.records.reconcile import Names
from byoo.records.serialize import B, R
from byoo.records.store import RecordStore

JOIN_FIELDS = ("subject", "over")
"""The fields of a record that name a page: a status change's or a waiver's `subject`, a sign-off's `over`."""

ABOUT = B["about"]
"""The joining predicate: `record b:about node`."""


@dataclass(frozen=True)
class NodeNames:
    """Page name to export node, for the names borne by exactly one node; and the names borne by several."""

    nodes: dict[str, URIRef]
    duplicates: tuple[str, ...]


def names_of(export: Graph, name_of: Callable[[URIRef], str | None]) -> NodeNames:
    """The page names the export bears, by the pairing's `name_of` over each IRI subject (sorted)."""
    seen: dict[str, set[URIRef]] = {}
    for s in sorted({s for s in export.subjects() if isinstance(s, URIRef)}):
        name = name_of(s)
        if name is not None:
            seen.setdefault(name, set()).add(s)
    return NodeNames(
        {n: next(iter(ns)) for n, ns in sorted(seen.items()) if len(ns) == 1},
        tuple(sorted(n for n, ns in seen.items() if len(ns) > 1)),
    )


def _last_segment(obj: Node) -> str:
    if isinstance(obj, Literal):
        return str(obj)
    return str(obj).rsplit("#", 1)[-1].rsplit("/", 1)[-1]


class JoinedGraph:
    def __init__(
        self,
        *,
        name_of: Callable[[URIRef], str | None],
        status_predicate: URIRef,
        status_value: Callable[[Node], str] = _last_segment,
        kinds: KindRegistry | None = None,
    ):
        self._name_of = name_of
        self._status_predicate = status_predicate
        self._status_value = status_value
        self._kinds = kinds if kinds is not None else KINDS
        self._export: set[tuple[Node, Node, Node]] = set()
        self._records: dict[str, Record] = {}
        self._built: tuple[Graph, tuple[str, ...]] | None = None

    @classmethod
    def from_store(cls, store: RecordStore, export: Graph, **kwargs) -> JoinedGraph:
        """A joined graph of the export and every record of the store, loaded once."""
        joined = cls(**kwargs)
        joined.load_export(export)
        joined.load_records(store.records())
        return joined

    def load_export(self, export: Graph) -> None:
        """Take in the export's triples (a copy: the graph handed in is not changed)."""
        self._export.update(export)
        self._built = None

    def load_records(self, records: Iterable[Record]) -> None:
        for r in records:
            self._records[r.id] = r
        self._built = None

    # ---- the graph

    def _build(self) -> tuple[Graph, tuple[str, ...]]:
        if self._built is None:
            export = Graph()
            for t in self._export:
                export.add(t)
            graph = Graph()
            graph.bind("b", B)
            graph.bind("r", R)
            graph += export
            found = names_of(export, self._name_of)
            records = tuple(self._records.values())
            names = Names(records)
            unjoined: set[str] = set()
            for r in records:
                self._add_record(graph, r)
                for field in JOIN_FIELDS:
                    if field in r.fields:
                        name = names.resolve(str(r[field]))
                        node = found.nodes.get(name)
                        if node is None:
                            unjoined.add(name)
                        else:
                            graph.add((R[r.id], ABOUT, node))
            self._built = (graph, tuple(sorted(unjoined)))
        return self._built

    def _add_record(self, graph: Graph, record: Record) -> None:
        types = self._kinds.field_types(record.kind)
        s = R[record.id]
        graph.add((s, RDF.type, B[record.kind]))
        for name, value in record.fields.items():
            kind = types[name].type
            for item in value if isinstance(value, tuple) else (value,):
                if kind in (FieldType.ID, FieldType.IDS):
                    obj: Node = R[item]
                elif kind is FieldType.INSTANT:
                    obj = Literal(item, datatype=XSD.dateTime)
                else:
                    obj = Literal(item)
                graph.add((s, B[name], obj))

    @property
    def graph(self) -> Graph:
        """The export and the records with their joins. Built from what is loaded, whatever the order."""
        return self._build()[0]

    def unjoined(self) -> tuple[str, ...]:
        """Names that records give and the export does not bear (or bears twice), sorted."""
        return self._build()[1]

    def query(self, sparql: str) -> Result:
        return self.graph.query(sparql)

    # ---- questions that span both

    def pages_at_status(self, status: str, with_record: str | None = None) -> tuple[URIRef, ...]:
        """The nodes whose status is `status`, those with a record of kind `with_record` about them if given."""
        graph = self.graph
        out = {
            s
            for s, o in graph.subject_objects(self._status_predicate)
            if isinstance(s, URIRef) and self._status_value(o) == status
        }
        if with_record is not None:
            out = {
                s
                for s in out
                if any((r, RDF.type, B[with_record]) in graph for r in graph.subjects(ABOUT, s))
            }
        return tuple(sorted(out))


__all__ = ["ABOUT", "JOIN_FIELDS", "JoinedGraph", "NodeNames", "names_of"]
