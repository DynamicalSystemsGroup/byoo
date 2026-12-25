"""The checked region: judge a changed state over the records the change could have affected (WP5f R-12).

A rule states its locality (`Rule.locality`): the record alone, the record and its neighbourhood of a stated
reach, or the whole state. So a state that differs from the one before in a few records need not be judged whole:

- the *touched set* is the records whose description differs between the two states (found by comparing them);
- the *checked region* of a rule is the touched set widened by the rule's reach, in hops along references and
  edges, in either direction, over both states (a record that was removed or re-pointed still reaches what it
  reached); a type marker is not a reference, so it joins no two records;
- a record or neighbourhood rule is run over the region only, a global rule over the whole state;
- the findings of records outside the region are carried from the state before.

A rule is run in one of two ways, as in the whole check: a rule a shape states through `conform`, and a rule no
shape states whose kind has a checker of the base (`registry.CHECKERS`: DC-10's four and DC-11's three families)
through the base's runner (`run`), over the records the pairing reads from the graph (N-15). Both are shown the
same sub-graph: the records within the rule's reach of its region and what they state.

`judge_region` returns what `conform` returns for the whole state, when every rule's declared locality is true.
That is not assumed: it is what the equivalence test of the domain (`tests/domain/test_locality.py`) shows, rule
by rule, and a rule that fails it is declared global. Nothing here reads a file or names the constraint engine:
the engine is called through `byoo.domain.conform`.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass

from rdflib import BNode, Graph, URIRef
from rdflib.term import IdentifiedNode

from byoo.domain.conform import CONFORM, conform
from byoo.domain.loader import Domain
from byoo.domain.neighbourhood import step, widen
from byoo.domain.registry import CHECKERS, Finding, Record, Registry, Rule, run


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


def checked_region(registry: Registry, before: Graph, after: Graph) -> CheckedRegion:
    """The checked region of the change from `before` to `after`, for the rules of `registry`."""
    touched = touched_set(before, after)
    reaches = sorted({0, *(r for r in map(reach_of, registry.rules.values()) if r is not None)})
    around: dict[int, frozenset[IdentifiedNode]] = {}
    seen = set(touched)
    frontier = set(touched)
    hops_so_far = 0
    around[0] = frozenset(touched)
    for reach in reaches[1:]:
        for _ in range(reach - hops_so_far):
            frontier = step((before, after), frontier) - seen
            seen |= frontier
        hops_so_far = reach
        around[reach] = frozenset(seen)
    return CheckedRegion(frozenset(touched), around)


def restrict_shapes(shapes: Graph, rules: Collection[str]) -> Graph:
    """A copy of the shapes graph that keeps only the shapes of the given rules.

    A top-level shape states its rule (`conform:rule`); the shapes of any other rule are dropped with the
    shapes nested in them. A shape that states no rule (a helper others refer to) is kept.
    """
    out = Graph()
    for prefix, namespace in shapes.namespaces():  # the engine's messages are written with them
        out.bind(prefix, namespace)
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


def _shown(data: Graph, focus: Collection[URIRef], reach: int) -> Graph:
    """What a rule of `reach` can read from the focus: the records within `reach` hops of it and the triples
    that name them, as `conform` shows its engine."""
    shown = Graph()
    for node in widen((data,), focus, reach):
        for triple in data.triples((node, None, None)):
            shown.add(triple)
        for triple in data.triples((None, None, node)):
            shown.add(triple)
    return shown


def _run_over_region(
    registry: Registry,
    domain: Domain,
    records_of: Callable[[Graph], Iterable[Record]],
    after: Graph,
    focus: Collection[URIRef] | None,
    reach: int,
) -> list[Finding]:
    """The findings of rules run by the base's runner: over every record (focus None), or over the records
    within `reach` of the focus, keeping the findings about the focus."""
    if focus is None:
        return list(run(registry, domain, records_of(after)))
    if not focus:
        return []
    wanted = {str(n) for n in focus}
    found = run(registry, domain, records_of(_shown(after, focus, reach)))
    return [f for f in found if f.record in wanted]


def judge_region(
    registry: Registry,
    shapes: Graph,
    after: Graph,
    region: CheckedRegion,
    before_findings: Iterable[Finding],
    *,
    tiers: Mapping[URIRef, str] | None = None,
    domain: Domain | None = None,
    records_of: Callable[[Graph], Iterable[Record]] | None = None,
) -> tuple[Finding, ...]:
    """The findings of the state `after`, judged over the checked region.

    A record or neighbourhood rule is run over the records of its region; a global rule is run whole; the
    findings of `before_findings` that are about a record outside the region of their rule are carried. A rule a
    shape states is run through `conform`. A rule no shape states whose kind has a checker of the base is run
    by the base's runner over the records `records_of` reads from the graph, against `domain`, when both are
    given (N-15). A rule with neither a shape nor a checker of the base is not run here (its pairing runs it by
    its own function). Findings come in `conform`'s order.

    A caller that omits `domain` and `records_of` is not refused, and runs the shape-stated rules only: every
    rule with a base checker and no shape (field presence, value in a value set, reference resolves, identity
    unique within a scope, and the three completeness families) is skipped over the region, and only its
    findings from the state before, on records outside the region, are carried. Its new findings inside the
    region are then missing, so the result is not the whole check's. The contract's checked region covers every
    rule (DC-15, and DC-10 for how each kind is met): to judge as the contract says, pass both. Giving one
    without the other is refused (ValueError).
    """
    if (domain is None) != (records_of is None):
        raise ValueError("a domain and a reader of records are given together, or neither")
    stated = {str(r) for r in shapes.objects(None, CONFORM.rule)}
    by_reach: dict[int | None, list[str]] = {}
    for rule in registry.rules.values():
        by_reach.setdefault(reach_of(rule), []).append(rule.id)
    found: list[Finding] = []
    for reach, ids in by_reach.items():
        focus = None
        if reach is not None:
            focus = [n for n in region.around[reach] if isinstance(n, URIRef)]
        found += conform(
            after,
            restrict_shapes(shapes, ids),
            registry=registry,
            tiers=tiers,
            focus=focus,
            reach=reach or 0,
        )
        checked = [i for i in ids if i not in stated and registry.rules[i].kind in CHECKERS]
        if checked and domain is not None and records_of is not None:
            rules = Registry({i: registry.rules[i] for i in checked}, registry.exceptions)
            found += _run_over_region(rules, domain, records_of, after, focus, reach or 0)
    inside = {r: frozenset(str(n) for n in nodes) for r, nodes in region.around.items()}
    for f in before_findings:
        reach = reach_of(registry.rules[f.rule])
        if reach is not None and f.record not in inside[reach]:
            found.append(f)
    return tuple(sorted(found, key=lambda f: (f.rule, f.record, f.place or "", f.message)))
