"""WP6b-1 A11 round 5: every text the domain side builds from declared or recorded values is bounded.

The ACE's clamp rule (recorded, round 5; the rule of unit A7's refusals): a string over 4000 characters is shown
as its first 3900 and `... (first 3900 shown, N characters)`; a name is shown whole up to 1000 characters, else
by its first 1000 and `... (N characters)`; a container shows at most 1000 entries, then `and N more`. One helper
holds the rule (`byoo.shown`, one helper of the base for every text it builds) and every bounded text goes through it: a finding of `reference-resolves`
(its value and its target list), the registry's refusals (the key `existence` among them), check 2's names and
the loader's refusals. Real texts are far inside the bounds (the longest real target list is ANT's
`hasMoment`, five names; real names are tens of characters), so they are unchanged byte for byte.
"""

from __future__ import annotations

import hashlib
import importlib
import sys
import time
import tracemalloc
from dataclasses import replace
from pathlib import Path

import pytest
from rdflib import Graph, Namespace

from byoo.domain import DeclarationError, Domain, Record, load_domain, load_registry, run

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "shown"))  # shown_hostile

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
    """The one helper of the base (`byoo.shown`); its absence fails the assertion of the test that asks for it."""
    try:
        return importlib.import_module("byoo.shown")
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
    """The findings of a `reference-resolves` rule over `place`; with `existence = elsewhere` a completeness rule
    of reference resolution is declared with it (the registry asks for one) and its findings come as well."""
    rule = {"kind": "reference-resolves", "tier": "t", "sense": "hard", "types": ["book"]}
    rules = {"R": {**rule, "fields": ["place"], **extra}}
    if extra.get("existence"):
        rules["X"] = {**rule, "kind": "completeness-reference-resolution", "fields": ["place"]}
    reg = load_registry({"rules": rules}, domain, ("t",))
    return [f for f in run(reg, domain, records) if f.rule == "R"]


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


def test_three_thousand_findings_on_a_100000_name_list_take_well_under_15_seconds_and_200_mb():
    """The words of the list are built once for each (type, field) of a rule, and membership is a set's."""
    names = tuple(f"t{i}" for i in range(100_000))
    records = [Record(f"b{i}", "book", {"title": "x", "place": f"gone{i}"}) for i in range(3000)]
    domain = with_targets(names)
    tracemalloc.start()
    start = time.perf_counter()
    got = ref_findings(domain, records)
    took = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert len(got) == 3000 and all(len(f.message) <= TEXT_BOUND for f in got)
    assert took < 15 and peak < 200_000_000, (f"{took:.1f} s", f"{peak / 1e6:.0f} MB")


def test_a_target_list_of_100000_members_is_one_bounded_finding():
    """Before: 1.19 million characters in one finding."""
    names = tuple(f"t{i}" for i in range(100_000))
    (f,) = ref_findings(with_targets(names), [Record("b", "book", {"title": "x", "place": "gone"})])
    assert len(f.message) <= TEXT_BOUND and MARK in f.message and f.message.startswith("`gone` does not reach a `t0` or `t1`")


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


# A finding's text for a value whose text cannot be built (the ACE's A11-F1): the formatter never raises.


def _deep(n: int):
    x = "s1"
    for _ in range(n):
        x = [x]
    return x


def _holding_itself():
    x: list = []
    x.append(x)
    return x


UNBUILDABLE = {
    "an int of 5001 digits": (10**5000, "`an int of 5001 digits` does not reach"),
    "a negative int of 5001 digits": (-(10**5000), "`an int of 5001 digits` does not reach"),
    "a list nested 100000 deep": (_deep(100_000), "`list` does not reach"),
    "a list holding itself": (_holding_itself(), "`list` does not reach"),
    "a dict": ({"a": 1}, "`{'a': 1}` does not reach"),
    "bytes": (b"s1", "`bytes` does not reach"),
    "a float": (2.5, "`2.5` does not reach"),
}


def _all_findings(domain, records, elsewhere):
    """Every finding of a `reference-resolves` rule and of a completeness rule of reference resolution over
    `place`, the first with `existence = elsewhere` or not."""
    rule = {"tier": "t", "sense": "hard", "types": ["book"], "fields": ["place"]}
    rules = {
        "R": {
            "kind": "reference-resolves",
            **rule,
            **({"existence": "elsewhere"} if elsewhere else {}),
        },
        "X": {"kind": "completeness-reference-resolution", **rule},
    }
    return list(run(load_registry({"rules": rules}, domain, ("t",)), domain, records))


@pytest.mark.parametrize("label", list(UNBUILDABLE))
@pytest.mark.parametrize("elsewhere", [False, True])
def test_f1_a_value_whose_text_cannot_be_built_never_raises_out_of_run(label, elsewhere):
    value, wording = UNBUILDABLE[label]
    records = [
        Record("s1", "shelf", {"title": "W"}),
        Record("bx", "book", {"title": "x", "place": value}),
    ]
    got = _all_findings(DOMAIN, records, elsewhere)
    assert got and all(type(f.message) is str and len(f.message) <= TEXT_BOUND for f in got)
    r = [f for f in got if f.rule == "R"]
    if elsewhere:
        assert (
            r == []
        )  # existence is the completeness rule's: this one says nothing of a value that reaches no record
    else:
        assert [f.record for f in r] == ["bx"] and wording in r[0].message, [f.message for f in r]
    assert [f.record for f in got if f.rule == "X"] == ["bx"]


@pytest.mark.parametrize("label", list(UNBUILDABLE))
def test_f1_the_reference_rule_alone_never_raises_either(label):
    value, _ = UNBUILDABLE[label]
    got = ref_findings(DOMAIN, [Record("bx", "book", {"title": "x", "place": value})])
    assert all(type(f.message) is str and len(f.message) <= TEXT_BOUND for f in got)


def test_f1_a_str_subclass_value_is_read_through_its_content_and_runs_no_method():
    from shown_hostile import TRIPWIRE, HostileStr

    value = HostileStr("gone")
    TRIPWIRE.reset()
    (f,) = ref_findings(DOMAIN, [Record("bx", "book", {"title": "x", "place": value})])
    assert f.message == "`gone` does not reach a `shelf` or `cart` record" and TRIPWIRE.count == 0


# The loader's refusals and the registry's and check 2's names are not echoed whole (the ACE's A11-b).


def test_a_value_of_existence_of_a_million_characters_is_one_bounded_refusal():
    rule = {
        "kind": "reference-resolves",
        "tier": "t",
        "sense": "hard",
        "types": ["book"],
        "fields": ["place"],
    }
    (r,) = refusals(R={**rule, "existence": "e" * 10**6})
    assert len(str(r)) <= 1300 and "(1000000 characters)" in r.reason
