"""WP6b-1 A11 round 5: every text the domain side builds from declared or recorded values is bounded.

The ACE's clamp rule (recorded, round 5; the rule of unit A7's refusals): a string over 4000 characters is shown
as its first 3900 and `... (first 3900 shown, N characters)`; a name is shown whole up to 1000 characters, else
by its first 1000 and `... (N characters)`; a container shows at most 1000 entries, then `and N more`. One helper
holds the rule (`byoo.domain.shown`) and every bounded text goes through it: a finding of `reference-resolves`
(its value and its target list), the registry's refusals (the key `existence` among them), check 2's names and
the loader's refusals. Real texts are far inside the bounds (the longest real target list is ANT's
`hasMoment`, five names; real names are tens of characters), so they are unchanged byte for byte.
"""

from __future__ import annotations

import hashlib
import importlib
import time
import tracemalloc
from dataclasses import replace

import pytest
from rdflib import Graph, Namespace

from byoo.domain import DeclarationError, Domain, Record, load_domain, load_registry, run

LIB = Namespace("https://example.org/shelf#")
TTL = """
@prefix lib: <https://example.org/shelf#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
lib:Field a owl:Class .
lib:Book a owl:Class ; rdfs:label "Book" ; lib:key "book" ;
    lib:requiredField lib:f-title ; lib:optionalField lib:f-place .
lib:Shelf a owl:Class ; rdfs:label "Shelf" ; lib:key "shelf" ; lib:requiredField lib:f-title .
lib:Cart a owl:Class ; rdfs:label "Cart" ; lib:key "cart" ; lib:requiredField lib:f-title .
lib:f-title a lib:Field ; lib:key "title" .
lib:f-place a lib:Field ; lib:key "place" ; lib:targetType ( "shelf" "cart" ) .
"""
DOMAIN = load_domain(Graph().parse(data=TTL, format="turtle"), LIB)
TEXT_BOUND = 4000
MARK = "... (first 3900 shown, "


def shown():
    """The one helper; its absence fails the assertion of the test that asks for it."""
    try:
        return importlib.import_module("byoo.domain.shown")
    except ImportError as e:
        raise AssertionError(f"no helper: {e}") from e


def with_targets(names: tuple[str, ...]) -> Domain:
    """The domain with `place` reaching the given type names (a declaration check 2 would judge; the runner
    takes it as given)."""
    book = DOMAIN.record_type("book")
    place = replace(book.field("place"), target_type=names)
    book = replace(book, optional=tuple(place if f.key == "place" else f for f in book.optional))
    return Domain({**DOMAIN.record_types, "book": book}, DOMAIN.edge_types)


def ref_findings(domain, records, **extra):
    rule = {"kind": "reference-resolves", "tier": "t", "sense": "hard", "types": ["book"]}
    reg = load_registry({"rules": {"R": {**rule, "fields": ["place"], **extra}}}, domain, ("t",))
    return list(run(reg, domain, records))


# The helper.


def test_a_text_is_shown_whole_up_to_4000_characters_and_cut_beyond():
    s = shown()
    assert s.bounded_text("x" * 4000) == "x" * 4000
    assert s.bounded_text("x" * 4001) == "x" * 3900 + "... (first 3900 shown, 4001 characters)"


def test_a_name_is_shown_whole_up_to_1000_characters_and_cut_beyond():
    s = shown()
    assert s.shown_name("n" * 1000) == "n" * 1000
    assert s.shown_name("n" * 1001) == "n" * 1000 + "... (1001 characters)"


def test_a_list_of_names_shows_1000_entries_then_how_many_more():
    s = shown()
    assert s.shown_names(["a", "b"]) == "`a` or `b`"
    long = s.shown_names([f"t{i}" for i in range(1002)])
    assert long.startswith("`t0` or `t1` or ") and long.endswith("`t999` and 2 more")


# Findings of `reference-resolves`.


def test_real_target_lists_are_worded_as_before():
    got = ref_findings(DOMAIN, [Record("b", "book", {"title": "x", "place": "gone"})])
    assert [f.message for f in got] == ["`gone` does not reach a `shelf` or `cart` record"]


def test_a_finding_on_a_long_target_list_is_bounded():
    names = tuple(f"t{i}" for i in range(100_000))
    (f,) = ref_findings(with_targets(names), [Record("b", "book", {"title": "x", "place": "gone"})])
    assert len(f.message) <= TEXT_BOUND, len(f.message)
    assert f.message.startswith("`gone` does not reach a `t0` or `t1` or ")


def test_a_finding_on_a_1000_name_list_shows_every_name_within_the_bound():
    names = tuple(f"t{i}" for i in range(1000))
    (f,) = ref_findings(with_targets(names), [Record("b", "book", {"title": "x", "place": "gone"})])
    assert len(f.message) <= TEXT_BOUND and "more" not in f.message


def test_a_long_value_is_shown_by_its_head_and_length():
    big = "v" * 1_000_000
    (f,) = ref_findings(DOMAIN, [Record("b", "book", {"title": "x", "place": big})])
    assert len(f.message) < 1100
    assert f.message.startswith("`" + "v" * 1000 + "... (1000000 characters)` does not reach a ")


def test_ten_thousand_findings_on_a_long_list_take_little_time_and_memory():
    """Each finding is at most 4000 characters (the ACE's bound), so the count is ten thousand: 40 MB at most."""
    names = tuple(f"t{i}" for i in range(100_000))
    records = [Record(f"b{i}", "book", {"title": "x", "place": f"gone{i}"}) for i in range(10_000)]
    domain = with_targets(names)
    tracemalloc.start()
    start = time.perf_counter()
    got = ref_findings(domain, records)
    took = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert len(got) == 10_000
    assert took < 10, f"{took:.1f} s"
    assert peak < 200_000_000, f"{peak / 1e6:.0f} MB"


# The registry's refusals.


def refusals(**rules):
    with pytest.raises(DeclarationError) as e:
        load_registry({"rules": rules}, DOMAIN, ("t",))
    return e.value.refusals


def test_rr86_a_long_value_of_existence_is_shown_by_its_head_and_length():
    rule = {"kind": "reference-resolves", "tier": "t", "sense": "hard", "types": ["book"]}
    (r,) = refusals(R={**rule, "fields": ["place"], "existence": "e" * 1_000_000})
    assert len(str(r)) < 1300, len(str(r))
    assert "(1000000 characters)" in r.reason


def test_rr87_a_long_kind_is_shown_by_its_head_and_length():
    rule = {"kind": "k" * 1_000_000, "tier": "t", "sense": "hard", "existence": "elsewhere"}
    got = [r for r in refusals(R=rule) if r.place == "rule R, key `existence`"]
    assert len(got) == 1 and len(str(got[0])) < 1300 and "(1000000 characters)" in got[0].reason


def test_every_refusal_of_the_registry_is_bounded():
    big = "k" * 1_000_000
    rule = {
        "kind": big,
        "tier": big,
        "sense": big,
        "types": [big],
        "fields": [big],
        "existence": big,
    }
    got = refusals(**{big: rule})
    assert got
    for r in got:
        assert len(str(r)) <= 3 * TEXT_BOUND, (r.place[:40], len(str(r)))
        assert len(r.place) < 1100


def test_rr88_a_long_rule_id_is_shown_by_its_head_and_length():
    rule = {"kind": "reference-resolves", "tier": "t", "sense": "hard", "types": ["book"]}
    (r,) = refusals(**{"r" * 1_000_000: {**rule, "fields": ["place"], "existence": "elsewhere"}})
    assert r.place == "rule " + "r" * 1000 + "... (1000000 characters), key `existence`"
    assert len(str(r)) < 1500


# Real texts stay byte for byte: ANT's worked cases (counts and a digest of every finding's words).

ANT_FINDINGS = {
    "hotel-keys": (3, "985232f5a0dc7eb0c5ad661291c6c85075f0ae78cb6fa15033be1e51a9fa65fa"),
    "koi": (2, "3b4838eddb5b842c10afc01954f5b52747f4d2ece1a847a9497bc999e0bffd60"),
}


@pytest.mark.parametrize("name", sorted(ANT_FINDINGS))
def test_the_worked_cases_findings_are_unchanged_byte_for_byte(name):
    from ant_entry import domain as entry

    found = sorted(
        (f.rule, f.record, f.place, f.tier, f.sense, f.message)
        for f in entry.findings(entry.case_graph(name))
    )
    digest = hashlib.sha256(repr(found).encode()).hexdigest()
    assert (len(found), digest) == ANT_FINDINGS[name]
