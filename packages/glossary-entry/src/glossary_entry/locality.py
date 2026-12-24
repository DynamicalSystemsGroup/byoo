"""The glossary's region route: a change judged over its checked region (DC-15; WP6b-2 R-7).

Each rule states its locality in `domain/rules.ini`. The base's region route (`byoo.domain.region.judge_region`)
runs a rule a shape states, and a rule of a kind the base has a checker of, over the records within the rule's
reach of the change, and carries the findings of the state before on records outside it. Two things are the
entry's to add, as the base's route says ("its pairing runs it by its own function"):

- `judged(graph)`: the statements the route reads. Over a region the engine is shown only what the records within
  reach state, and not the published ontology, through whose subclass statements a record reaches the classes
  the published shapes target (`kc:Element`, `kc:Vertex`, `kc:Edge`, `kc:Face`). So each record's superclasses
  are stated on the record itself; nothing else changes, and the whole route's findings are the same on it.
- `judge_region(before, after, before_findings)`: the base's route over `judged` graphs, and the rules of the
  checks the entry supplies (`domain.CHECKS`: of kinds the base has no checker of, and GLO-FACE's closed
  triangle, which the shapes run, `domain.RUN_SHAPES`, leave out) run the same way: over the records within their
  reach of the region, keeping the findings on the region.

`docs/glossary/locality.md` records that this equals the whole judgement on the worked data and on neighbour
seeds, and the times of both routes (`tests/glossary/test_glossary_locality.py`).
"""

from __future__ import annotations

from collections.abc import Iterable

from rdflib import Graph, URIRef
from rdflib.namespace import RDF, RDFS

from byoo.domain import Finding, Registry, run
from byoo.domain.neighbourhood import widen
from byoo.domain.region import CheckedRegion, checked_region, reach_of
from byoo.domain.region import judge_region as base_judge_region

from .domain import CHECKS, DOMAIN, ONTOLOGY, REGISTRY, RUN_SHAPES, SEVERITY_TIERS, records


def _superclasses(cls) -> set:
    out, todo = set(), [cls]
    while todo:
        for sup in ONTOLOGY.objects(todo.pop(), RDFS.subClassOf):
            if sup not in out:
                out.add(sup)
                todo.append(sup)
    return out


def judged(graph: Graph) -> Graph:
    """A copy of `graph` with each typed subject also stated of the published superclasses of its types."""
    out = Graph()
    for t in graph:
        out.add(t)
    for s, cls in graph.subject_objects(RDF.type):
        for sup in _superclasses(cls):
            out.add((s, RDF.type, sup))
    return out


def _shown(data: Graph, focus: Iterable[URIRef], reach: int) -> Graph:
    """The records within `reach` of the focus and the statements that name them."""
    shown = Graph()
    for node in widen((data,), focus, reach):
        for t in data.triples((node, None, None)):
            shown.add(t)
        for t in data.triples((None, None, node)):
            shown.add(t)
    return shown


def judge_region(
    before: Graph,
    after: Graph,
    before_findings: Iterable[Finding],
    *,
    registry: Registry = REGISTRY,
) -> tuple[CheckedRegion, tuple[Finding, ...]]:
    """The checked region of the change `before` -> `after`, and the findings of `after` judged over it, the
    findings of `before_findings` outside the region carried (`registry` replaces the entry's, to judge with a
    rule declared otherwise)."""
    b, a = judged(before), judged(after)
    region = checked_region(registry, b, a)
    found = list(
        base_judge_region(
            registry,
            RUN_SHAPES,
            a,
            region,
            before_findings,
            tiers=SEVERITY_TIERS,
            domain=DOMAIN,
            records_of=records,
        )
    )
    for rid in (r for r in registry.rules if r in CHECKS):
        rule = registry.rules[rid]
        reach = reach_of(rule)
        focus = (
            None if reach is None else [n for n in region.around[reach] if isinstance(n, URIRef)]
        )
        if focus == []:
            continue
        shown = a if focus is None else _shown(a, focus, reach)
        wanted = None if focus is None else {str(n) for n in focus}
        own = Registry({rid: rule}, registry.exceptions)
        found += [
            f
            for f in run(own, DOMAIN, records(shown), checks=CHECKS)
            if wanted is None or f.record in wanted
        ]
    found.sort(key=lambda f: (f.rule, f.record, f.place or "", f.message))
    return region, tuple(found)
