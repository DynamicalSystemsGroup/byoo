"""WP5b R-2: the loader takes a domain ontology and answers the same questions of any of them."""

from pathlib import Path

import pytest
from rdflib import Graph, Namespace

from byoo.domain import load_domain

DATA = Path(__file__).resolve().parent / "data"
SHELF = Namespace("https://example.org/shelf#")
SCAT_TTL = Path(__file__).resolve().parents[2] / "packages/scat-tools/ontology/scat.ttl"
SCAT_NS = Namespace("https://w3id.org/scat#")  # a test input: the loader itself names no pairing


@pytest.fixture(scope="module")
def shelf():
    return load_domain(DATA / "shelf.ttl", SHELF)


@pytest.fixture(scope="module")
def big():
    return load_domain(SCAT_TTL, SCAT_NS)


def test_record_types_and_their_text(shelf):
    assert sorted(shelf.record_types) == ["book", "reader", "shelf"]
    rt = shelf.record_type("shelf")
    assert rt.label == "Bookshelf"  # skos:prefLabel wins over rdfs:label
    assert shelf.record_type("book").label == "Book"
    assert rt.definition == "A place books stand."
    assert rt.description == "One record per shelf."


def test_fields_required_or_optional_and_kind(shelf):
    book = shelf.record_type("book")
    assert [f.key for f in book.required] == ["genre", "title"]  # in key order
    assert [f.key for f in book.optional] == ["reviewer", "shelf"]
    assert [f.key for f in book.fields] == ["genre", "title", "reviewer", "shelf"]
    assert book.field("title").definition == "The name."
    assert book.field("title").kind == "text"
    assert book.field("genre").kind == "value-set"
    assert book.field("shelf").kind == "reference"
    assert book.field("nope") is None


def test_value_sets_keep_their_order(shelf):
    assert shelf.value_set("book", "genre") == ("novel", "poetry", "essay")
    assert shelf.value_set("book", "title") is None
    assert shelf.value_sets() == {("book", "genre"): ("novel", "poetry", "essay")}


def test_references(shelf):
    assert shelf.references() == [("book", "reviewer", "reader"), ("book", "shelf", "shelf")]


def test_raw_required_from_is_opaque(shelf):
    f = shelf.record_type("book").field
    assert f("reviewer").required_from == "late"
    assert f("shelf").required_from is None


def test_edge_types(shelf):
    assert sorted(shelf.edge_types) == ["dislikes", "likes", "stands-on"]
    e = shelf.edge_type("stands-on")
    assert (e.name, e.label, e.verb, e.slug) == ("StandsOn", "stands on", "stands on", "stands-on")
    assert e.ends == (("book", "shelf"),)
    assert e.conflict is False and e.opposes is None
    d = shelf.edge_type("dislikes")
    assert d.conflict is True and d.opposes == "likes"
    assert set(d.ends) == {("reader", "book"), ("reader", "shelf")}
    between = shelf.edge_types_between("reader", "shelf")
    assert {e.slug for e in between} == {"dislikes", "likes"}
    assert shelf.edge_types_between("shelf", "book") == []


def test_same_questions_of_the_larger_ontology(big):
    assert "stakeholder" in big.record_types and "narrative" in big.record_types
    assert big.value_set("narrative", "claim_type") == ("actual", "hypothetical", "unclassified")
    assert ("narrative", "attributed_to", "contributor") in big.references()
    assert len(big.edge_types) == 8


def test_a_graph_is_taken_as_it_is(shelf):
    g = Graph().parse(DATA / "shelf.ttl")
    assert load_domain(g, SHELF).record_types.keys() == shelf.record_types.keys()


def test_wrong_namespace_finds_nothing():
    d = load_domain(DATA / "shelf.ttl", Namespace("https://example.org/other#"))
    assert d.record_types == {} and d.edge_types == {}
