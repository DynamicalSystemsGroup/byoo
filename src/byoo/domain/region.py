"""The checked region: judge a changed state over the records the change could have affected (WP5f R-12).

A rule states its locality (`Rule.locality`): the record alone, the record and its neighbourhood of a stated
reach, or the whole state. So a state that differs from the one before in a few records need not be judged whole:

- the *touched set* is the records whose description differs between the two states (found by comparing them);
- the *checked region* of a rule is the touched set widened by the rule's reach, in hops along references and
  edges, in either direction, over both states (a record that was removed or re-pointed still reaches what it
  reached); a type marker is not a reference, so it joins no two records;
- a record or neighbourhood rule is run over the region only, a global rule over the whole state;
- the findings of records outside the region are carried from the state before.

`judge_region` returns what `conform` returns for the whole state, when every rule's declared locality is true.
That is not assumed: it is what the equivalence test of the domain (`tests/domain/test_locality.py`) shows, rule
by rule, and a rule that fails it is declared global. Nothing here reads a file or names the constraint engine:
the engine is called through `byoo.domain.conform`.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass

from rdflib import BNode, Graph, URIRef
from rdflib.namespace import RDF
from rdflib.term import IdentifiedNode

from byoo.domain.conform import CONFORM, conform
from byoo.domain.registry import Finding, Registry, Rule


@dataclass(frozen=True)
class CheckedRegion:
    """The touched set, and for each reach a rule of the registry has, the records within that many hops of it.

    `around[0]` is the touched set itself; `around[n]` holds every record within n hops of a touched record.
    """

    touched: frozenset[IdentifiedNode]
    around: Mapping[int, frozenset[IdentifiedNode]]

    def focus(self, rule: Rule) -> frozenset[IdentifiedNode] | None:
        """The records a rule is run over: None for a global rule (the whole state)."""
        reach = reach_of(rule)
        return None if reach is None else self.around[reach]


def reach_of(rule: Rule) -> int | None:
    """How many hops a rule looks: 0 for a record rule, n for a neighbourhood rule, None for a global one."""
    if rule.locality == "record":
        return 0
    if rule.locality == "neighbourhood":
        assert rule.reach is not None  # the registry refuses a neighbourhood with no reach
        return rule.reach
    return None


def touched_set(before: Graph, after: Graph) -> frozenset[IdentifiedNode]:
    """The records whose description (the triples they are the subject of) differs between the two states."""
    return frozenset(s for s, _, _ in before ^ after)


def _next(graphs: Iterable[Graph], frontier: Collection[IdentifiedNode]) -> set[IdentifiedNode]:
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
    before: Graph, after: Graph, nodes: Iterable[IdentifiedNode], reach: int
) -> frozenset[IdentifiedNode]:
    """The records within `reach` hops of `nodes`, over both states."""
    seen = set(nodes)
    frontier = set(seen)
    for _ in range(reach):
        frontier = _next((before, after), frontier) - seen
        if not frontier:
            break
        seen |= frontier
    return frozenset(seen)


def checked_region(registry: Registry, before: Graph, after: Graph) -> CheckedRegion:
    """The checked region of the change from `before` to `after`, for the rules of `registry`."""
    touched = touched_set(before, after)
    reaches = sorted({0, *(r for r in map(reach_of, registry.rules.values()) if r is not None)})
    around: dict[int, frozenset[IdentifiedNode]] = {}
    seen = set(touched)
    frontier = set(touched)
    done = 0
    around[0] = frozenset(touched)
    for reach in reaches[1:]:
        for _ in range(reach - done):
            frontier = _next((before, after), frontier) - seen
            seen |= frontier
        done = reach
        around[reach] = frozenset(seen)
    return CheckedRegion(frozenset(touched), around)


def restrict_shapes(shapes: Graph, rules: Collection[str]) -> Graph:
    """A copy of the shapes graph that keeps only the shapes of the given rules.

    A top-level shape states its rule (`conform:rule`); the shapes of any other rule are dropped with the
    shapes nested in them. A shape that states no rule (a helper others refer to) is kept.
    """
    out = Graph()
    for triple in shapes:
        out.add(triple)
    for top in list(out.subjects(CONFORM.rule, None)):
        if str(out.value(top, CONFORM.rule)) in rules:
            continue
        todo = [top]
        while todo:
            n = todo.pop()
            todo += [o for o in out.objects(n, None) if isinstance(o, BNode)]
            out.remove((n, None, None))
    return out


def judge_region(
    registry: Registry,
    shapes: Graph,
    after: Graph,
    region: CheckedRegion,
    before_findings: Iterable[Finding],
    *,
    tiers: Mapping[URIRef, str] | None = None,
) -> tuple[Finding, ...]:
    """The findings of the state `after`, judged over the checked region.

    A record or neighbourhood rule is run over the records of its region; a global rule is run whole; the
    findings of `before_findings` that are about a record outside the region of their rule are carried. A rule
    that has no shape is not run here (it is a global rule that its pairing runs by its own function), and its
    findings are neither run nor carried. Findings come in `conform`'s order.
    """
    by_reach: dict[int | None, list[str]] = {}
    for rule in registry.rules.values():
        by_reach.setdefault(reach_of(rule), []).append(rule.id)
    found: list[Finding] = []
    for reach, ids in by_reach.items():
        focus = None
        if reach is not None:
            focus = [n for n in region.around[reach] if isinstance(n, URIRef)]
        found += conform(
            after, restrict_shapes(shapes, ids), registry=registry, tiers=tiers, focus=focus
        )
    inside = {r: frozenset(str(n) for n in nodes) for r, nodes in region.around.items()}
    for f in before_findings:
        reach = reach_of(registry.rules[f.rule])
        if reach is not None and f.record not in inside[reach]:
            found.append(f)
    return tuple(sorted(found, key=lambda f: (f.rule, f.record, f.place or "", f.message)))
