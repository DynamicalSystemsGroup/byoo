"""WP5f R-12 (the part U4 gives): `conform` with a focus judges only the records asked for, and shows the engine what
a rule of the stated reach reads from them.

The engine's own `focus_nodes` is not used (see the docstring of `conform`): it also filters the records that a
nested shape is evaluated on, so a literal or a record outside the focus is never judged and `sh:not` reads as
violated. The first test is that case: a shape that is satisfied everywhere gives no finding under any focus.
"""

from rdflib import RDF, Graph, Literal, Namespace, URIRef

from byoo.domain import conform
from byoo.domain.neighbourhood import widen

EX = Namespace("urn:example:shelf:")
CONFORM = "https://w3id.org/byoo/conform#"

SHAPES = Graph().parse(
    data=f"""
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ex: <{EX}> .
@prefix conform: <{CONFORM}> .

# a nested shape on a literal: the title is not of the odd datatype
ex:NotOdd a sh:NodeShape ; conform:rule "R-NOT" ; sh:targetClass ex:Book ;
    sh:property [ sh:path ex:title ; sh:not [ sh:datatype ex:Odd ] ] .

# reads the shelf the book stands on: one hop
ex:OnOpenShelf a sh:NodeShape ; conform:rule "R-SHELF" ; sh:targetClass ex:Book ;
    sh:property [ sh:path ( ex:on ex:open ) ; sh:in ( "yes" ) ; sh:minCount 1 ] .
""",
    format="turtle",
)


def data() -> Graph:
    g = Graph()
    for name, shelf, title in (
        ("a", "s1", Literal("A")),
        ("b", "s1", Literal("B")),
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


def records(findings):
    return sorted((f.rule, f.record.rsplit(":", 1)[-1]) for f in findings)


WHOLE = [("R-NOT", "d"), ("R-SHELF", "c"), ("R-SHELF", "d")]


def test_the_whole_run_is_the_reference():
    assert records(conform(data(), SHAPES)) == WHOLE


def test_a_focus_on_satisfied_records_gives_no_finding_and_no_false_one():
    """With the engine's focus_nodes, `sh:not` over a literal title was a violation for every focus record."""
    assert conform(data(), SHAPES, focus=[EX.a, EX.b], reach=1) == ()


def test_a_focus_judges_the_records_in_it_and_no_other():
    got = conform(data(), SHAPES, focus=[EX.c, EX.d], reach=1)
    assert records(got) == WHOLE
    assert records(conform(data(), SHAPES, focus=[EX.d], reach=1)) == [
        ("R-NOT", "d"),
        ("R-SHELF", "d"),
    ]
    assert conform(data(), SHAPES, focus=[EX.a], reach=1) == ()


def test_the_reach_is_what_the_engine_is_shown():
    """A rule that reads the shelf next to the book needs a reach of 1: with 0 the shelf is not shown, so the book
    has no open shelf and the finding is made (a wrong declaration, which the equivalence test catches)."""
    assert records(conform(data(), SHAPES, focus=[EX.a], reach=0)) == [("R-SHELF", "a")]
    assert conform(data(), SHAPES, focus=[EX.a], reach=1) == ()


def test_an_empty_focus_judges_nothing():
    assert conform(data(), SHAPES, focus=[]) == ()


def test_no_focus_judges_every_record():
    assert records(conform(data(), SHAPES, focus=None)) == WHOLE


def test_widen_counts_hops_either_way_and_a_type_marker_is_no_hop():
    g = data()
    assert widen([g], [EX.a], 0) == {EX.a}
    assert widen([g], [EX.a], 1) == {EX.a, EX.s1}
    assert widen([g], [EX.a], 2) == {
        EX.a,
        EX.s1,
        EX.b,
    }  # back along the shelf, not through the class
    assert URIRef(RDF.type) not in widen([g], [EX.a], 3)
    assert EX.Book not in widen([g], [EX.a], 5)  # a class is no record


def test_widen_over_two_states_follows_what_was_removed():
    before, after = data(), data()
    after.remove((EX.a, EX.on, EX.s1))
    assert EX.s1 not in widen([after], [EX.a], 1)
    assert EX.s1 in widen([before, after], [EX.a], 1)
