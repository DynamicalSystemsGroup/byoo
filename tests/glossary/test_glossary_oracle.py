"""WP6b-2 R-6, OD-A0-4 (B2): the entry's findings equal the published shapes run as published, on a valid and on
broken synthetic complexes, apart from the stated differences.

The published side is pySHACL run as the complex's tool runs it (`src/kcg/conformance.py`, lines 94-96 at
5216ac9: the published shapes, the published ontology as `ont_graph`, RDFS inference) over the unmodified copy.
It is put in the entry's terms by the entry's own map: a result's rule is the rule the conformed copy of its shape
states. Both sides are compared as multisets of (rule, record, tier, place). Every difference must be one of the
allowed differences, each a row of `docs/glossary/alignment.md`:

- AD-1 (closure): `kcs:ComplexShape` reports the complex; the entry's GLO-CLOSURE reports each element whose
  boundary reaches no record, and an element of the state is in the complex. It is matched exactly: on the
  published side a result of `kcs:ComplexShape` (the source shape) whose focus is the complex and which has no
  path; on the entry's side a GLO-CLOSURE finding (record, tier `problem`, place `boundedBy`) only as many times
  as the record, held by the complex, has boundary values that reach no record and that the complex does not hold,
  and only when that published result is there.
- AD-2 (code): a finding of a rule the complex holds in its tool's code, not in its shapes (the entry reports it).
- AD-3 (typing): a published finding on a node that its `rdf:type` does not make an instance of the shape's
  target, but RDFS inference over a property's domain or range does (the entry types a record by `rdf:type`).

Two mutants of the entry (a shape left out, a shape stating another rule) each make the comparison differ.
"""

from __future__ import annotations

from collections import Counter
from functools import cache

import glossary_graphs as gg
import pytest
import rdflib.namespace as ns
from glossary_entry import domain as entry
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import RDF, RDFS, SH

from byoo.domain import CONFORM

ONTOLOGY = Graph().parse(entry.PUBLISHED_ONTOLOGY)
PUBLISHED = Graph().parse(entry.PUBLISHED_SHAPES)
ALLOWED = ("AD-1", "AD-2", "AD-3")
SHAPE_RULE = {s: str(r) for s, r in entry.SHAPES.subject_objects(CONFORM.rule)}
"""The entry's map, read once from the entry as it is (a mutant changes what is run, never this)."""


def _local(iri) -> str:
    return str(iri).rsplit("#", 1)[-1]


def _node_shape(shape):
    parent = PUBLISHED.value(None, SH.property, shape)
    return shape if parent is None else parent


def _instance_of(graph: Graph, node, cls) -> bool:
    """Whether the node's own rdf:types, closed by the published ontology's subclass statements, hold `cls`."""
    todo, seen = list(graph.objects(node, RDF.type)), set()
    while todo:
        c = todo.pop()
        if c == cls:
            return True
        if c not in seen:
            seen.add(c)
            todo.extend(ONTOLOGY.objects(c, RDFS.subClassOf))
    return False


def published(graph: Graph) -> list[tuple[str, str, str, str | None, URIRef]]:
    from pyshacl import validate

    _, report, _ = validate(
        graph, shacl_graph=PUBLISHED, ont_graph=ONTOLOGY, inference="rdfs", abort_on_first=False
    )
    out = []
    for res in report.subjects(RDF.type, SH.ValidationResult):
        shape = _node_shape(report.value(res, SH.sourceShape))
        rule = SHAPE_RULE.get(shape, str(shape))
        path = report.value(res, SH.resultPath)
        place = _local(path) if isinstance(path, URIRef) else None
        out.append((rule, str(report.value(res, SH.focusNode)), "problem", place, shape))
    return out


def _closure_witnesses(graph: Graph, key: tuple) -> int:
    """How many findings AD-1 explains under `key` (rule, record, tier, place): for a GLO-CLOSURE finding at tier
    `problem` on `boundedBy`, the boundary values of the record that reach no record of the state, where the
    complex holds the record and not the value (the published closure's own condition, so the published
    `kcs:ComplexShape` result on the complex, with no path, is the same fault). Any other key: none."""
    rule, record, tier, place = key
    if (rule, tier, place) != ("GLO-CLOSURE", "problem", "boundedBy"):
        return 0
    node, held = URIRef(record), {r.id for r in entry.records(graph)}
    if (gg.COMPLEX, gg.KC.hasElement, node) not in graph:
        return 0
    return sum(
        1
        for v in graph.objects(node, gg.KC.boundedBy)
        if str(v) not in held and (gg.COMPLEX, gg.KC.hasElement, v) not in graph
    )


@cache
def _published_of(seed: str) -> tuple:
    return tuple(published(_with(_change(seed))))


def compare(seed: str, **mutant) -> tuple[Counter, list]:
    """(allowed difference -> count, the differences no allowed difference explains) on the seed's graph; the
    published side is run once per seed."""
    graph = _with(_change(seed))
    explained: Counter = Counter()
    theirs: Counter = Counter()
    closure_reported = False
    for rule, record, tier, place, shape in _published_of(seed):
        target = PUBLISHED.value(shape, SH.targetClass)
        if (shape, record, place) == (entry.KCS.ComplexShape, str(gg.COMPLEX), None):
            explained["AD-1"] += 1
            closure_reported = True
        elif not _instance_of(graph, URIRef(record), target):
            explained["AD-3"] += 1
        else:
            theirs[(rule, record, tier, place)] += 1
    mine = (
        Counter((f.rule, f.record, f.tier, f.place) for f in entry.findings(graph, **mutant))
        if mutant
        else _entry_of(seed)
    )
    unexplained = []
    for key, n in (mine - theirs).items():
        if key[0] in entry.CODE_HELD:
            explained["AD-2"] += n
        elif closure_reported and n == _closure_witnesses(graph, key):
            explained["AD-1"] += n
        else:
            unexplained.append(("entry only", key, n))
    unexplained += [("published only", key, n) for key, n in (theirs - mine).items()]
    return explained, unexplained


@cache
def _entry_of(seed: str) -> Counter:
    return Counter(
        (f.rule, f.record, f.tier, f.place) for f in entry.findings(_with(_change(seed)))
    )


def _with(change) -> Graph:
    g = gg.valid()
    change(g)
    return g


def _set(element: str, key: str, *values) -> callable:
    def change(g: Graph) -> None:
        node = gg.iri(element)
        predicate = gg.KC[key] if key in {"uri", "boundedBy"} else gg.GLOSSARY[key]
        g.remove((node, predicate, None))
        for v in values:
            g.add((node, predicate, v if isinstance(v, Literal | URIRef) else Literal(v)))

    return change


def _dangling(g: Graph) -> None:
    g.remove((gg.iri("t-word"), None, None))
    g.remove((gg.COMPLEX, gg.KC.hasElement, gg.iri("t-word")))


def _out_of_the_complex(g: Graph) -> None:
    g.remove((gg.COMPLEX, gg.KC.hasElement, gg.iri("t-word")))


def _path_not_a_triangle(g: Graph) -> None:
    gg.add(g, "t-other", "term", name="other")
    gg.add(g, "t-other__defined_by__src-s", "definition", ("t-other", "src-s"),
           definition_text="other", locator="p. 2")  # fmt: skip
    _set(gg.FACE, "boundedBy", gg.iri(gg.TRUSTS), gg.iri(gg.USES),
         gg.iri("t-other__defined_by__src-s"))(g)  # fmt: skip


SEEDS = {
    # seed: (the change, the rule it shows, the allowed differences it shows)
    "two-names": (_set("aud-a", "name", "A", "B"), "GLO-AUDIENCE-FORM", ()),
    "a-number-for-a-name": (
        _set("t-word", "name", Literal(7, datatype=ns.XSD.integer)),
        "GLO-TERM-FORM",
        (),
    ),
    "two-urls": (
        _set("src-s", "url", "https://a.example", "https://b.example"),
        "GLO-SOURCE-FORM",
        (),
    ),
    "two-locators": (_set(gg.DEFINES, "locator", "p. 1", "p. 2"), "GLO-DEFINITION-FORM", ()),
    "a-third-provenance": (_set(gg.FACE, "provenance", "guessed"), "GLO-PROVENANCE", ()),
    "no-provenance": (_set(gg.FACE, "provenance"), "GLO-PROVENANCE", ()),
    "two-uris": (
        _set("aud-a", "uri", *(Literal(u, datatype=ns.XSD.anyURI) for u in ("x#1", "x#2"))),
        "GLO-ELEMENT-URI",
        (),
    ),
    "an-edge-with-one-vertex": (_set(gg.USES, "boundedBy", gg.iri("aud-a")), "GLO-EDGE", ()),
    "a-face-with-two-edges": (
        _set(gg.FACE, "boundedBy", gg.iri(gg.TRUSTS), gg.iri(gg.USES)),
        "GLO-FACE",
        (),
    ),
    "a-face-not-a-triangle": (_path_not_a_triangle, "GLO-FACE", ()),
    "a-dangling-vertex": (_dangling, "GLO-EDGE", ("AD-1",)),
    "out-of-the-complex": (_out_of_the_complex, None, ("AD-1",)),
    "an-edge-to-the-wrong-vertex": (
        _set(gg.TRUSTS, "boundedBy", gg.iri("aud-a"), gg.iri("t-word")),
        "GLO-EDGE-ENDS",
        ("AD-2",),
    ),
    "explicit-without-a-sign-off": (
        _set(gg.FACE, "provenance", "explicit"),
        "GLO-SIGNOFF",
        ("AD-2",),
    ),
    "typed-by-a-domain": (_set("aud-a", "definition_text", "x", "y"), None, ("AD-3",)),
}


def _hidden_behind_the_closure(g: Graph) -> None:
    """A dangling vertex (AD-1 explains its closure findings), and an edge whose boundary reaches a member of the
    complex that is no record: the published closure is met there, so AD-1 does not explain that finding."""
    _dangling(g)
    ghost = gg.iri("src-ghost")
    g.add((gg.COMPLEX, gg.KC.hasElement, ghost))
    _set("aud-b__trusts__src-s", "boundedBy", gg.iri("aud-b"), ghost)(g)


DIFFERING = {"closure-hidden": _hidden_behind_the_closure}
"""Graphs on which the comparison must report a difference (they check the comparison, not the entry)."""


def _change(seed: str):
    return SEEDS[seed][0] if seed in SEEDS else DIFFERING[seed]


def test_a_closure_finding_ad_1_does_not_explain_is_reported_beside_one_it_does():
    explained, unexplained = compare("closure-hidden")
    assert explained["AD-1"], explained
    hidden = ("GLO-CLOSURE", str(gg.iri("aud-b__trusts__src-s")), "problem", "boundedBy")
    assert ("entry only", hidden, 1) in unexplained, unexplained
    assert {key[0] for _, key, _ in unexplained} == {"GLO-CLOSURE"}


def test_the_valid_complex_has_no_finding_on_either_side():
    g = gg.valid()
    assert published(g) == [] and entry.findings(g) == ()


@pytest.mark.parametrize("seed", sorted(SEEDS))
def test_the_entry_finds_what_the_published_shapes_find_apart_from_the_stated_differences(seed):
    _, rule, allowed = SEEDS[seed]
    explained, unexplained = compare(seed)
    assert unexplained == []
    assert set(explained) == set(allowed), explained
    if rule is not None:
        assert rule in {key[0] for key, _ in _entry_of(seed).items()}


def test_every_carried_shape_and_every_allowed_difference_is_shown_by_a_seed():
    assert {rule for _, rule, _ in SEEDS.values()} >= set(SHAPE_RULE.values())
    assert {ad for *_, allowed in SEEDS.values() for ad in allowed} == set(ALLOWED)


def test_the_allowed_differences_are_the_rows_of_the_alignment():
    from test_glossary_alignment import rows

    assert tuple(sorted(rows("The allowed differences"))) == ALLOWED


def _shapes_less(shape) -> Graph:
    g = Graph()
    for s, p, o in entry.SHAPES:
        g.add((s, p, o))
    for _, _, bnode in list(g.triples((shape, SH.property, None))):
        g.remove((bnode, None, None))
    g.remove((shape, None, None))
    return g


def test_a_shape_left_out_of_the_entry_makes_the_comparison_differ():
    assert compare("two-urls")[1] == []
    assert compare("two-urls", shapes=_shapes_less(entry.GLOSSARYS.sourceShape))[1] != []


def test_a_shape_stating_another_rule_makes_the_comparison_differ():
    swapped = Graph()
    for s, p, o in entry.SHAPES:
        if p == CONFORM.rule and str(o) == "GLO-AUDIENCE-FORM":
            o = Literal("GLO-TERM-FORM")
        swapped.add((s, p, o))
    assert compare("two-names", shapes=swapped)[1] != []
