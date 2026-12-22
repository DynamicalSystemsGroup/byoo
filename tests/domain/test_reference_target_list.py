"""WP6b-1 A11 (N-5, DC-4): a reference names one or more target types.

DC-4 says a reference field's value names records "of one or more declared types". The loader's meta-vocabulary
takes the target of a reference field either as one name (`targetType "shelf"`, as every existing declaration
writes it) or as an RDF list of names (`targetType ( "shelf" "cart" )`). A single name is held exactly as before
(the text itself), so every existing declaration, value and stored form is unchanged; a list is held as a tuple in
the order declared. An empty list, a name listed twice, a member that is not a string, and two `targetType`
statements on one field (no order between them, so no list to read) are refused when the ontology is read, each
naming the field and the offending member.

Findings are unchanged for every existing declaration: the checker of `reference-resolves` reads each member of
the list (a value resolves when it reaches a record of any listed type) and words its finding for one name exactly
as before; the checker of completeness reference resolution looks only at whether a record exists, as before.
"""

from __future__ import annotations

import dataclasses
from pathlib import Path

import pytest
from rdflib import Graph, Namespace

from byoo.domain import FieldDecl, Record, load_domain, load_registry, run

DATA = Path(__file__).resolve().parent / "data"
LIB = Namespace("https://example.org/shelf#")

HEAD = """
@prefix lib:  <https://example.org/shelf#> .
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
lib:Field a owl:Class ; rdfs:label "Field" .
lib:Book a owl:Class ; rdfs:label "Book" ; lib:key "book" ;
    lib:requiredField lib:f-title ; lib:optionalField lib:f-place, lib:f-shelf .
lib:Shelf a owl:Class ; rdfs:label "Shelf" ; lib:key "shelf" ; lib:requiredField lib:f-title .
lib:Cart a owl:Class ; rdfs:label "Cart" ; lib:key "cart" ; lib:requiredField lib:f-title .
lib:Reader a owl:Class ; rdfs:label "Reader" ; lib:key "reader" ; lib:requiredField lib:f-title .
lib:f-title a lib:Field ; lib:key "title" .
lib:f-shelf a lib:Field ; lib:key "shelf" ; lib:targetType "shelf" .
"""


def domain(place: str):
    """A small domain whose book has a `place` reference declared by `place` (the object of `targetType`)."""
    ttl = HEAD + f'lib:f-place a lib:Field ; lib:key "place" ; lib:targetType {place} .\n'
    return load_domain(Graph().parse(data=ttl, format="turtle"), LIB)


MULTI = '( "shelf" "cart" )'  # not in sorted order, so that a sort is seen


# (a) a reference with several target types is read, in the order declared


def test_a_list_of_target_types_is_read_in_the_order_declared():
    f = domain(MULTI).record_type("book").field("place")
    assert f.target_type == ("shelf", "cart")
    assert f.target_types == ("shelf", "cart")
    assert f.kind == "reference"
    rev = domain('( "cart" "shelf" )').record_type("book").field("place")
    assert rev.target_types == ("cart", "shelf")


def test_a_list_of_three_keeps_every_member():
    f = domain('( "shelf" "reader" "cart" )').record_type("book").field("place")
    assert f.target_types == ("shelf", "reader", "cart")


def test_the_references_list_names_the_targets_as_declared():
    assert ("book", "place", ("shelf", "cart")) in domain(MULTI).references()
    assert ("book", "shelf", "shelf") in domain(MULTI).references()


# (b) a single name is read exactly as before


def test_a_single_name_is_held_as_the_text_itself():
    f = domain('"shelf"').record_type("book").field("place")
    assert f.target_type == "shelf" and type(f.target_type) is str
    assert f.target_types == ("shelf",)
    assert f.kind == "reference"


def test_the_shelf_fixture_reads_as_before():
    shelf = load_domain(DATA / "shelf.ttl", LIB)
    assert shelf.references() == [("book", "reviewer", "reader"), ("book", "shelf", "shelf")]
    f = shelf.record_type("book").field("shelf")
    assert f == FieldDecl(
        key="shelf", definition="Where it stands.", value_set=None, target_type="shelf"
    )
    assert shelf.record_type("book").field("title").target_types == ()


def test_the_stored_form_of_a_field_is_unchanged():
    """The declared fields (what `dataclasses.asdict` and every dump write) are the five of before."""
    assert [f.name for f in dataclasses.fields(FieldDecl)] == [
        "key",
        "definition",
        "value_set",
        "target_type",
        "required_from",
    ]
    f = domain('"shelf"').record_type("book").field("place")
    assert dataclasses.asdict(f)["target_type"] == "shelf"


# (d) malformed lists are refused when the ontology is read


def refusal(place: str) -> str:
    with pytest.raises(ValueError) as e:
        domain(place)
    return str(e.value)


def test_an_empty_list_is_refused():
    why = refusal("()")
    assert "`place`" in why and "names no type" in why


def test_a_name_listed_twice_is_refused_naming_it():
    why = refusal('( "shelf" "cart" "shelf" )')
    assert "`place`" in why and "`shelf`" in why and "more than once" in why


def test_a_member_that_is_not_a_string_is_refused_naming_it():
    why = refusal('( "shelf" lib:Cart )')
    assert "`place`" in why and "https://example.org/shelf#Cart" in why and "not a type name" in why
    why = refusal('( "shelf" 3 )')
    assert "`place`" in why and "`3`" in why and "not a type name" in why


def test_two_target_type_statements_are_refused_as_unordered():
    why = refusal('"shelf", "cart"')
    assert "`place`" in why and "list" in why


# (c) findings unchanged: reference-resolves reads every member; completeness looks for a record of any type

RESOLVES = {
    "rules": {
        "R-PLACE": {
            "kind": "reference-resolves",
            "tier": "t",
            "sense": "hard",
            "types": ["book"],
            "fields": ["place"],
        }
    }
}
COMPLETE = {
    "rules": {
        "R-REACH": {
            "kind": "completeness-reference-resolution",
            "tier": "t",
            "sense": "soft",
            "types": ["book"],
            "fields": ["place"],
        }
    }
}
RECORDS = [
    Record("s1", "shelf", {"title": "Wall"}),
    Record("c1", "cart", {"title": "Trolley"}),
    Record("r1", "reader", {"title": "Ann"}),
    Record("b1", "book", {"title": "A", "place": "s1"}),
    Record("b2", "book", {"title": "B", "place": "c1"}),
    Record("b3", "book", {"title": "C", "place": "r1"}),
    Record("b4", "book", {"title": "D", "place": "nowhere"}),
    Record("b5", "book", {"title": "E", "place": ("s1", "c1", "r1")}),
]


def findings(rules, d):
    return [(f.record, f.message) for f in run(load_registry(rules, d, ("t",)), d, RECORDS)]


def test_reference_resolves_with_one_name_finds_exactly_as_before():
    assert findings(RESOLVES, domain('"shelf"')) == [
        ("b2", "`c1` does not reach a `shelf` record"),
        ("b3", "`r1` does not reach a `shelf` record"),
        ("b4", "`nowhere` does not reach a `shelf` record"),
        ("b5", "`c1` does not reach a `shelf` record"),
        ("b5", "`r1` does not reach a `shelf` record"),
    ]


def test_reference_resolves_with_a_list_accepts_a_record_of_any_listed_type():
    assert findings(RESOLVES, domain(MULTI)) == [
        ("b3", "`r1` does not reach a `shelf` or `cart` record"),
        ("b4", "`nowhere` does not reach a `shelf` or `cart` record"),
        ("b5", "`r1` does not reach a `shelf` or `cart` record"),
    ]


def test_reference_resolves_reads_the_last_member_too():
    assert findings(RESOLVES, domain('( "reader" "shelf" "cart" )')) == [
        ("b4", "`nowhere` does not reach a `reader` or `shelf` or `cart` record"),
    ]


def test_a_list_of_one_finds_as_the_single_name():
    assert findings(RESOLVES, domain('( "shelf" )')) == findings(RESOLVES, domain('"shelf"'))


def test_completeness_reference_resolution_is_unchanged_by_a_list():
    single = findings(COMPLETE, domain('"shelf"'))
    assert single == [("b4", "`nowhere` in `place` reaches no record")]
    assert findings(COMPLETE, domain(MULTI)) == single
