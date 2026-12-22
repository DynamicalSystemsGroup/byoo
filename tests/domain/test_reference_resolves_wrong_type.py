"""WP6b-1 A11 round 2 (DC-4): a reference reaching a record of the wrong type is a finding of `reference-resolves`.

DC-4: "The base resolves every reference; one that reaches no record, or a record of the wrong type, is a
finding." DC-10 gives the base a checker of its own for the kind *reference resolves*: that checker compares the
type of the reached record with the reference's target types, each member of a list (a single name is a list of
one), and words its finding for one name as it always has. The completeness family of reference resolution
(DC-11) stays existence only: SCAT and ANT state their existence rules with it, as their own tools do.

The comparison is on domain type keys as the records carry them. The base's runner holds no name map: PC-35's map
is read by check 3 and by a pairing's reader, which hands the runner records already typed by domain keys (ANT's
`cases.graph_of` maps ant-rdf's class local names). So the image of a type under the map, on the domain side, is
the type itself; `test_ant_target_list.py` shows a record written with its process-side name judged by its image.
"""

from __future__ import annotations

from rdflib import Graph, Namespace

from byoo.domain import Record, load_domain, load_registry, run

LIB = Namespace("https://example.org/shelf#")
TTL = """
@prefix lib: <https://example.org/shelf#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
lib:Field a owl:Class .
lib:Book a owl:Class ; rdfs:label "Book" ; lib:key "book" ;
    lib:requiredField lib:f-title ; lib:optionalField lib:f-place, lib:f-shelf .
lib:Shelf a owl:Class ; rdfs:label "Shelf" ; lib:key "shelf" ; lib:requiredField lib:f-title .
lib:Cart a owl:Class ; rdfs:label "Cart" ; lib:key "cart" ; lib:requiredField lib:f-title .
lib:Reader a owl:Class ; rdfs:label "Reader" ; lib:key "reader" ; lib:requiredField lib:f-title .
lib:f-title a lib:Field ; lib:key "title" .
lib:f-place a lib:Field ; lib:key "place" ; lib:targetType ( "shelf" "cart" ) .
lib:f-shelf a lib:Field ; lib:key "shelf" ; lib:targetType "shelf" .
"""
DOMAIN = load_domain(Graph().parse(data=TTL, format="turtle"), LIB)
TARGETS = [
    Record("s1", "shelf", {"title": "Wall"}),
    Record("c1", "cart", {"title": "Trolley"}),
    Record("r1", "reader", {"title": "Ann"}),
]


def found(fields, *records):
    decl = {
        "rules": {
            "R": {
                "kind": "reference-resolves",
                "tier": "t",
                "sense": "hard",
                "types": ["book"],
                "fields": list(fields),
            }
        }
    }
    reg = load_registry(decl, DOMAIN, ("t",))
    return [(f.record, f.message, f.place) for f in run(reg, DOMAIN, [*TARGETS, *records])]


def test_a_record_of_either_listed_type_finds_nothing():
    assert found(["place"], Record("b", "book", {"place": ("s1", "c1")})) == []


def test_a_record_of_an_unlisted_type_is_a_finding_naming_field_record_and_types():
    assert found(["place"], Record("b", "book", {"place": "r1"})) == [
        ("b", "`r1` does not reach a `shelf` or `cart` record", "place"),
    ]


def test_a_dangling_value_is_a_finding_in_the_same_words():
    assert found(["place"], Record("b", "book", {"place": "gone"})) == [
        ("b", "`gone` does not reach a `shelf` or `cart` record", "place"),
    ]


def test_a_single_name_target_with_a_wrong_type_is_found_as_before():
    assert found(["shelf"], Record("b", "book", {"shelf": "s1"})) == []
    assert found(["shelf"], Record("b", "book", {"shelf": "c1"})) == [
        ("b", "`c1` does not reach a `shelf` record", "shelf"),
    ]


def test_each_field_is_named_in_its_own_finding():
    assert found(["place", "shelf"], Record("b", "book", {"place": "r1", "shelf": "c1"})) == [
        ("b", "`r1` does not reach a `shelf` or `cart` record", "place"),
        ("b", "`c1` does not reach a `shelf` record", "shelf"),
    ]
