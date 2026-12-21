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

from byoo.domain.registry import Finding, Registry

CONFORM = Namespace("https://w3id.org/byoo/conform#")

_FOCUS_SCHEMES = ("http:", "https:", "urn:", "file:")
_SHACL_TIERS = {SH.Violation: "violation", SH.Warning: "warning", SH.Info: "info"}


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
        raise LookupError(f"rule {rule} is not in the registry")
    return r.sense


def conform(
    data: Graph,
    shapes: Graph,
    *,
    registry: Registry | None = None,
    tiers: Mapping[URIRef, str] | None = None,
    focus: Collection[URIRef] | None = None,
) -> tuple[Finding, ...]:
    """Validate the records `data` against the `shapes` and return one finding for each violation.

    `registry`, when given, supplies the sense of each finding and refuses a rule it does not declare.
    `tiers` maps a SHACL severity to a tier of the pairing. The findings come in a fixed order (rule, record,
    place, message) so that a run can be compared with another.

    `focus`, when given, limits the validation to those records (the engine's `focus_nodes`): a record the shapes
    target is judged only if it is in `focus`, and one outside it is not judged at all. It names records by IRI,
    so a record that is a blank node is never judged under a focus, and an IRI the engine would read as an
    abbreviation (one whose scheme is none of http, https, urn or file) is refused. An empty `focus` judges nothing (the engine
    would read an empty list as no limit, so it is not passed); None judges every record.
    """
    from pyshacl import validate  # the one place the engine is named

    if focus is not None and not focus:
        return ()
    for node in focus or ():
        if not str(node).lower().startswith(_FOCUS_SCHEMES):
            raise ValueError(
                f"focus record {node} has a scheme the engine would read as an abbreviation; "
                f"required: an IRI that starts with one of {', '.join(_FOCUS_SCHEMES)}"
            )

    tiers = {**_SHACL_TIERS, **(tiers or {})}
    _, report, text = validate(
        data,
        shacl_graph=shapes,
        inference="none",
        advanced=True,
        allow_warnings=True,
        focus_nodes=None if focus is None else sorted(str(n) for n in focus),
    )
    if not isinstance(report, Graph):  # the engine refused the shapes: it says why
        raise ValueError(  # noqa: TRY004 (a refusal of the shapes, not a wrong type of argument)
            f"the shapes graph is refused: {getattr(report, 'message', text)}"
        )
    found = []
    for res in report.subjects(RDF.type, SH.ValidationResult):
        source = report.value(res, SH.sourceShape)
        rule = _rule_of(shapes, source)
        if rule is None:
            raise ValueError(f"shape {source} states no rule: it needs a `conform:rule` id")
        severity = report.value(res, SH.resultSeverity)
        tier = tiers.get(severity)
        if tier is None:
            raise ValueError(f"severity {severity} of shape {source} maps to no tier")
        focus = report.value(res, SH.focusNode)
        place = _place_of(shapes, source, report.value(res, SH.resultPath))
        message = str(report.value(res, SH.resultMessage) or "")
        record = str(focus) if not isinstance(focus, BNode) else f"_:{focus}"
        found.append(Finding(rule, tier, _sense(registry, rule, tier), record, message, place))
    return tuple(sorted(found, key=lambda f: (f.rule, f.record, f.place or "", f.message)))
