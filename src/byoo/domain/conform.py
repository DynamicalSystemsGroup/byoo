"""The conformance adapter: the one place the base calls its constraint engine (R-8).

A rule that is a plain constraint over the records is written as a shape (W3C SHACL) and run by the engine as
it is (TS-1). This module takes a data graph (the records) and a shapes graph and returns findings in the
registry's terms (`Finding`); no type of the engine appears in its interface, and no other module of the base
names the engine.

What a shape says of itself, in the shapes graph, besides the constraint:

- `conform:rule`, the id of the rule it states, on the shape (a property shape inherits the id of the shape that
  holds it). A shape without one is refused: a finding must name its rule.
- `sh:severity`, which the caller maps to a tier of its pairing (`tiers`); the default reads the SHACL word
  (`violation`, `warning`, `info`).
- `conform:place`, optionally: the field a finding is about, when the result has no path of its own (an `sh:or`
  over a guard and a field) or a path that is a sequence; it wins over the path.

Nothing here reads a file, writes one or opens a store: it takes graphs and returns values.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping

from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import RDF, SH

from byoo.domain.neighbourhood import widen
from byoo.domain.registry import Finding, Registry
from byoo.shown import bounded_text, shown_name

CONFORM = Namespace("https://w3id.org/byoo/conform#")

_SHACL_TIERS = {SH.Violation: "violation", SH.Warning: "warning", SH.Info: "info"}


def _term(term: object) -> str:
    """A term of a graph (an IRI, a blank node, a literal) as a message shows it: its text, as a name."""
    return shown_name(str(term))


def _rule_of(shapes: Graph, shape) -> str | None:
    """The rule id a shape states: its own, or that of the shape it is a property of."""
    seen = set()
    todo = [shape]
    while todo:
        s = todo.pop()
        if s in seen:
            continue
        seen.add(s)
        rule = shapes.value(s, CONFORM.rule)
        if rule is not None:
            return str(rule)
        todo.extend(shapes.subjects(SH.property, s))
    return None


def _place_of(shapes: Graph, shape, path) -> str | None:
    """The field a finding is about: the `conform:place` of the shape (or of the shape it is a property of),
    else the name the result's path ends in."""
    seen = set()
    todo = [shape]
    while todo:
        s = todo.pop()
        if s in seen:
            continue
        seen.add(s)
        place = shapes.value(s, CONFORM.place)
        if place is not None:
            return str(place)
        todo.extend(shapes.subjects(SH.property, s))
    if path is not None and isinstance(path, URIRef):
        return str(path).rsplit("#", 1)[-1].rsplit("/", 1)[-1].rsplit(":", 1)[-1]
    return None


def _sense(registry: Registry | None, rule: str, tier: str) -> str:
    """The sense of a finding at a tier, as the registry's runner reads it."""
    if registry is None:
        return ""
    r = registry.rules.get(rule)
    if r is None:
        raise LookupError(bounded_text(f"rule {shown_name(rule)} is not in the registry"))
    return r.sense


def conform(
    data: Graph,
    shapes: Graph,
    *,
    registry: Registry | None = None,
    tiers: Mapping[URIRef, str] | None = None,
    focus: Collection[URIRef] | None = None,
    reach: int = 0,
) -> tuple[Finding, ...]:
    """Validate the records `data` against the `shapes` and return one finding for each violation.

    `registry`, when given, supplies the sense of each finding and refuses a rule it does not declare.
    `tiers` maps a SHACL severity to a tier of the pairing. The findings come in a fixed order (rule, record,
    place, message) so that a run can be compared with another.

    `focus`, when given, limits the findings to those about these records, and the engine is shown only what a
    rule of that `reach` can read from them: the records within `reach` hops of the focus (see `neighbourhood`)
    and what they state. A finding about a record outside the focus is not made. None judges every record; an
    empty focus judges nothing. The engine's own `focus_nodes` is not used: it filters the records that a
    nested shape (`sh:not`, `sh:or`, `sh:node`, `sh:qualifiedValueShape`) is evaluated on as well, so a value
    that is a literal or a record outside the focus is never judged and the nested shape reads as satisfied.
    """
    from pyshacl import validate  # the one place the engine is named

    if focus is not None:
        if not focus:
            return ()
        wanted = {str(n) for n in focus}
        shown = Graph()
        for prefix, namespace in data.namespaces():  # the engine's messages are written with them
            shown.bind(prefix, namespace)
        for node in widen((data,), focus, reach):
            for triple in data.triples((node, None, None)):
                shown.add(triple)
            for triple in data.triples((None, None, node)):
                shown.add(triple)
        found = conform(shown, shapes, registry=registry, tiers=tiers)
        return tuple(f for f in found if f.record in wanted)

    tiers = {**_SHACL_TIERS, **(tiers or {})}
    # the engine adds axioms to the shapes graph it is handed: it is handed a copy (same triples, blank nodes and
    # prefixes), so that the caller's graph is never changed (N-11)
    engine_shapes = Graph(bind_namespaces="none")
    for prefix, namespace in shapes.namespaces():
        engine_shapes.bind(prefix, namespace)
    engine_shapes += shapes
    _, report, text = validate(
        data, shacl_graph=engine_shapes, inference="none", advanced=True, allow_warnings=True
    )
    if not isinstance(report, Graph):  # the engine refused the shapes: it says why
        raise ValueError(  # noqa: TRY004 (a refusal of the shapes, not a wrong type of argument)
            bounded_text(f"the shapes graph is refused: {getattr(report, 'message', text)}")
        )
    found = []
    for res in report.subjects(RDF.type, SH.ValidationResult):
        source = report.value(res, SH.sourceShape)
        rule = _rule_of(shapes, source)
        if rule is None:
            raise ValueError(
                bounded_text(f"shape {_term(source)} states no rule: it needs a `conform:rule` id")
            )
        severity = report.value(res, SH.resultSeverity)
        tier = tiers.get(severity)
        if tier is None:
            raise ValueError(
                bounded_text(f"severity {_term(severity)} of shape {_term(source)} maps to no tier")
            )
        focus = report.value(res, SH.focusNode)
        place = _place_of(shapes, source, report.value(res, SH.resultPath))
        message = str(report.value(res, SH.resultMessage) or "")
        record = str(focus) if not isinstance(focus, BNode) else f"_:{focus}"
        found.append(Finding(rule, tier, _sense(registry, rule, tier), record, message, place))
    return tuple(sorted(found, key=lambda f: (f.rule, f.record, f.place or "", f.message)))
