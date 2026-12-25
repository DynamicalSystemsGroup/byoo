"""WP6b R-4/D-4 (N-11, base side): `conform` leaves the graphs it is handed as they were.

The engine adds RDFS axioms (`owl:Class rdfs:subClassOf rdfs:Class` and the like) to the shapes graph it validates
with. `conform` hands it a copy, so the caller's shapes graph, and its records graph, are the same after a call,
triple for triple, and a second call sees what the first saw. The shapes are the shelf fixture of
`test_locality_focus` (a nested shape, a sequence path, blank nodes) plus a shape with a severity and a place.
"""

from rdflib import RDF, Graph, Literal, Namespace
from rdflib.compare import isomorphic, to_isomorphic
from rdflib.namespace import SH

from byoo.domain import conform

EX = Namespace("urn:example:shelf:")
CONFORM = "https://w3id.org/byoo/conform#"
CONFORM_NS = Namespace(CONFORM)

TURTLE = f"""
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ex: <{EX}> .
@prefix conform: <{CONFORM}> .

ex:NotOdd a sh:NodeShape ; conform:rule "R-NOT" ; sh:targetClass ex:Book ;
    sh:property [ sh:path ex:title ; sh:not [ sh:datatype ex:Odd ] ] .

ex:OnOpenShelf a sh:NodeShape ; conform:rule "R-SHELF" ; sh:targetClass ex:Book ;
    sh:property [ sh:path ( ex:on ex:open ) ; sh:in ( "yes" ) ; sh:minCount 1 ] .

ex:Titled a sh:NodeShape ; conform:rule "R-TITLE" ; conform:place "title" ; sh:targetClass ex:Book ;
    sh:property [ sh:path ex:title ; sh:maxLength 2 ; sh:severity sh:Warning ] .
"""


def shapes() -> Graph:
    return Graph().parse(data=TURTLE, format="turtle")


def data() -> Graph:
    g = Graph()
    for name, shelf, title in (
        ("a", "s1", Literal("A")),
        ("b", "s1", Literal("Bee")),
        ("c", "s2", Literal("C")),
        ("d", "s2", Literal("odd", datatype=EX.Odd)),
    ):
        book = EX[name]
        g.add((book, RDF.type, EX.Book))
        g.add((book, EX.title, title))
        g.add((book, EX.on, EX[shelf]))
    g.add((EX.s1, EX.open, Literal("yes")))
    g.add((EX.s2, EX.open, Literal("no")))
    return g


def snapshot(g: Graph):
    """The graph as a value: its triples (with its own blank nodes), their count, and a canonical form."""
    return sorted(g), len(g), to_isomorphic(g)


def assert_unchanged(g: Graph, before) -> None:
    triples, count, canonical = before
    assert len(g) == count
    assert sorted(g) == triples
    assert isomorphic(g, canonical)


def test_the_callers_shapes_graph_is_unchanged():
    s, d = shapes(), data()
    before = snapshot(s)
    assert conform(d, s)
    assert_unchanged(s, before)


def test_the_callers_shapes_graph_is_unchanged_on_the_focus_route():
    s, d = shapes(), data()
    before = snapshot(s)
    conform(d, s, focus=[EX.c, EX.d], reach=1)
    assert_unchanged(s, before)


def test_the_callers_records_graph_is_unchanged():
    s, d = shapes(), data()
    before = snapshot(d)
    conform(d, s)
    conform(d, s, focus=[EX.d], reach=1)
    assert_unchanged(d, before)


def test_repeated_calls_give_the_same_findings_and_carry_nothing():
    s, d = shapes(), data()
    before = snapshot(s)
    first = conform(d, s)
    for _ in range(3):
        assert conform(d, s) == first
        assert_unchanged(s, before)


def test_the_findings_are_those_of_a_fresh_shapes_graph():
    """The findings are what they were before the copy: each call on a fresh graph gives the reference."""
    got = sorted(
        (f.rule, f.tier, f.record.rsplit(":", 1)[-1], f.place) for f in conform(data(), shapes())
    )
    assert got == [
        ("R-NOT", "violation", "d", "title"),
        ("R-SHELF", "violation", "c", None),
        ("R-SHELF", "violation", "d", None),
        ("R-TITLE", "warning", "b", "title"),
        ("R-TITLE", "warning", "d", "title"),
    ]


def test_the_callers_store_is_unchanged():
    """A graph over the caller's store, under another name, would add the axioms beside the caller's graph."""
    s, d = shapes(), data()
    size, contexts = len(s.store), len(list(s.store.contexts()))
    conform(d, s)
    conform(d, s, focus=[EX.d], reach=1)
    assert len(s.store) == size
    assert len(list(s.store.contexts())) == contexts


def test_the_engine_writes_its_messages_with_the_callers_prefixes():
    """The copy keeps the shapes graph's prefixes: the engine's message names the datatype `ex:Odd`."""
    (finding,) = [f for f in conform(data(), shapes()) if f.rule == "R-NOT"]
    assert finding.message.endswith("must not conform to shape [ sh:datatype ex:Odd ]")


def test_a_change_to_the_callers_shapes_is_seen_by_the_next_call():
    """No copy is kept between calls: the shapes judged are the caller's graph as it is at each call."""
    s, d = shapes(), data()
    assert "R-TITLE" in {f.rule for f in conform(d, s)}
    s.remove((EX.Titled, None, None))
    assert "R-TITLE" not in {f.rule for f in conform(d, s)}
    s.add((EX.Titled, CONFORM_NS.rule, Literal("R-TITLE")))
    s.add((EX.Titled, SH.targetClass, EX.Book))
    assert "R-TITLE" not in {f.rule for f in conform(d, s)}  # its property shape is no longer held
    s.add((EX.Titled, SH.property, next(s.subjects(SH.maxLength, None))))
    assert "R-TITLE" in {f.rule for f in conform(d, s)}
