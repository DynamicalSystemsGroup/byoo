"""Neighbourhoods in a graph of records: the records within a number of hops (WP5f R-12).

A record is a named node of the graph. Two records are one hop apart when a triple joins them, in either direction
(a reference or an edge); a type marker is not a reference, so it joins no two records, and a value that is not a
record (a literal) is no hop. Distances are taken over one graph or over several, a hop in any of them counting:
the states before and after a change are both searched, so that a record that was removed or re-pointed still
reaches what it reached.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable

from rdflib import Graph
from rdflib.namespace import RDF
from rdflib.term import IdentifiedNode


def step(graphs: Iterable[Graph], frontier: Collection[IdentifiedNode]) -> set[IdentifiedNode]:
    """The records one hop from the frontier, along references and edges (not type markers), either way."""
    out: set[IdentifiedNode] = set()
    for g in graphs:
        for n in frontier:
            for p, o in g.predicate_objects(n):
                if p != RDF.type and isinstance(o, IdentifiedNode):
                    out.add(o)
            for s, p in g.subject_predicates(n):
                if p != RDF.type:
                    out.add(s)
    return out


def widen(
    graphs: Iterable[Graph], nodes: Iterable[IdentifiedNode], reach: int
) -> frozenset[IdentifiedNode]:
    """The records within `reach` hops of `nodes` (the nodes themselves among them)."""
    graphs = tuple(graphs)
    seen = set(nodes)
    frontier = set(seen)
    for _ in range(reach):
        frontier = step(graphs, frontier) - seen
        if not frontier:
            break
        seen |= frontier
    return frozenset(seen)
