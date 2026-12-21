"""WP5c R-16: completeness rules are data (DC-11, input 17; RR-45, RR-46).

A pairing states a rule of one of the three families (reference resolution, connectivity, coverage) as data and
the base runs it over records, reporting each failing record in the finding form. The fixture domain shares no
name with SCAT. Elements held: DC-11, RR-45, RR-46.
"""

from pathlib import Path

import pytest
from rdflib import Namespace

from byoo.domain import (
    DeclarationError,
    Finding,
    Record,
    load_domain,
    load_registry,
    parse_declarations,
    run,
)

DATA = Path(__file__).resolve().parent / "data"
SHELF = Namespace("https://example.org/shelf#")
DOMAIN = load_domain(DATA / "shelf.ttl", SHELF)
TIERS = {"strict", "advisory"}

RECORDS = [
    Record("b1", "book", {"title": "A", "genre": "novel", "shelf": "s1", "reviewer": "r1"}),
    Record("b2", "book", {"title": "B", "genre": "essay", "shelf": "s9"}),  # s9 is no record
    Record("b3", "book", {"title": "C", "genre": "essay"}),
    Record("b4", "book", {"title": "D", "genre": "essay", "shelf": "s1"}),
    Record("s1", "shelf", {"title": "Wall"}),
    Record("s2", "shelf", {"title": "Empty"}),
    Record("r1", "reader", {"title": "Ann"}),
    Record("e1", "likes", {"from": "r1", "to": "b3"}),  # an edge of the declared type `likes`
]

# one rule per family, as a pairing states them
RULES = {
    "rules": {
        "LIB-RESOLVE": {
            "kind": "completeness-reference-resolution",
            "tier": "strict",
            "sense": "hard",
            "types": ["book"],
            "fields": ["shelf", "reviewer"],
        },
        "LIB-CONNECTED": {
            "kind": "completeness-connectivity",
            "tier": "advisory",
            "sense": "soft",
            "types": ["book"],
            "fields": ["shelf", "reviewer"],
            "edge_types": ["likes"],
            "count": 2,
        },
        "LIB-COVERED": {
            "kind": "completeness-coverage",
            "tier": "advisory",
            "sense": "soft",
            "types": ["shelf", "book"],
            "count": 2,
        },
    }
}


def found(decl=RULES, records=RECORDS, only=None):
    reg = load_registry(decl, DOMAIN, tiers=TIERS)
    out = run(reg, DOMAIN, records)
    return sorted((f.rule, f.record) for f in out if only is None or f.rule == only)


def test_reference_resolution_reports_each_record_with_an_unresolved_reference():
    """Elements: DC-11."""
    assert found(only="LIB-RESOLVE") == [("LIB-RESOLVE", "b2")]


def test_connectivity_counts_resolved_references_and_edges_of_the_listed_types():
    # b1: shelf + reviewer = 2; b2: its shelf resolves to nothing = 0; b3: one edge = 1; b4: one shelf = 1
    """Elements: DC-11."""
    assert found(only="LIB-CONNECTED") == [
        ("LIB-CONNECTED", "b2"),
        ("LIB-CONNECTED", "b3"),
        ("LIB-CONNECTED", "b4"),
    ]


def test_connectivity_with_a_lower_count_passes_what_has_enough():
    """Elements: DC-11."""
    decl = {"rules": {"R": {**RULES["rules"]["LIB-CONNECTED"], "count": 1}}}
    assert found(decl) == [("R", "b2")]


def test_coverage_counts_related_records_of_the_other_type():
    # s1 has b1 and b4 (their `shelf` reference names it); s2 has none
    """Elements: DC-11."""
    assert found(only="LIB-COVERED") == [("LIB-COVERED", "s2")]


def test_a_finding_has_the_finding_form():
    """Elements: DC-11."""
    reg = load_registry(RULES, DOMAIN, tiers=TIERS)
    f = run(reg, DOMAIN, RECORDS)[0]
    assert isinstance(f, Finding)
    assert (f.rule, f.tier, f.sense, f.record) == ("LIB-RESOLVE", "strict", "hard", "b2")
    assert "s9" in f.message


def test_a_rule_is_the_same_data_in_ini_text():
    """Elements: DC-11."""
    text = """
[LIB-CONNECTED]
kind = completeness-connectivity
tier = advisory
sense = soft
types = book
fields = shelf, reviewer
edge_types = likes
count = 2
"""
    decl = parse_declarations(text)
    reg = load_registry(decl, DOMAIN, tiers=TIERS)
    assert reg.rules["LIB-CONNECTED"].count == 2
    assert found(decl) == found(only="LIB-CONNECTED") and found(decl)


def test_the_count_defaults_to_one():
    decl = {"rules": {"R": {**RULES["rules"]["LIB-CONNECTED"]}}}
    del decl["rules"]["R"]["count"]
    assert load_registry(decl, DOMAIN, tiers=TIERS).rules["R"].count is None
    assert found(decl) == [("R", "b2")]


def refused(**change):
    rule = {**RULES["rules"]["LIB-CONNECTED"], **change}
    with pytest.raises(DeclarationError) as e:
        load_registry({"rules": {"R": rule}}, DOMAIN, tiers=TIERS)
    return str(e.value)


def test_rr45_a_rule_naming_an_undeclared_type_is_refused():
    """Elements: DC-11."""
    msg = refused(types=["book", "pamphlet"])
    assert "pamphlet" in msg and "rule R" in msg


def test_rr45_a_rule_naming_an_undeclared_edge_type_is_refused():
    assert "adores" in refused(edge_types=["adores"])


def test_rr45_a_rule_with_no_type_is_refused():
    assert "types" in refused(types=[], fields=[])


def test_rr46_a_family_outside_the_three_is_refused():
    """Elements: DC-11."""
    msg = refused(kind="completeness-symmetry")
    assert "completeness-symmetry" in msg and "kind" in msg


@pytest.mark.parametrize("bad", [0, -1, "many", 1.5, True])
def test_a_count_that_is_not_a_positive_integer_is_refused(bad):
    assert "count" in refused(count=bad)


def test_a_count_on_reference_resolution_is_refused():
    assert "count" in refused(kind="completeness-reference-resolution", count=2)


def test_a_counted_field_that_is_no_reference_is_refused():
    assert "title" in refused(fields=["title"])


def test_coverage_needs_the_type_covered_and_one_to_cover_it():
    assert "types" in refused(kind="completeness-coverage", types=["shelf"], fields=[])


def test_every_refusal_is_reported_at_once():
    msg = refused(types=["pamphlet"], count=0, edge_types=["adores"])
    assert "pamphlet" in msg and "count" in msg and "adores" in msg
