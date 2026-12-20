"""WP5b R-9: a pairing's rules are data. A fixture domain with another rule set and other tiers is run by the
base with no change to base code, and the report follows the declaration."""

import hashlib
from pathlib import Path

from rdflib import Namespace

from byoo.domain import Record, load_domain, load_registry, parse_declarations, run

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).resolve().parent / "data"
SHELF = Namespace("https://example.org/shelf#")


def base_digest() -> str:
    h = hashlib.sha256()
    for p in sorted((ROOT / "src" / "byoo").rglob("*.py")):
        h.update(p.read_bytes())
    return h.hexdigest()


DOMAIN = load_domain(DATA / "shelf.ttl", SHELF)
RECORDS = [
    Record("b1", "book", {"title": "Dune", "genre": "novel", "shelf": "s1", "reviewer": "r1"}),
    Record("b2", "book", {"title": " ", "genre": "thriller", "shelf": "s9"}),
    Record("b3", "book", {"title": "Dune", "genre": "essay"}),
    Record("s1", "shelf", {"title": "Wall"}),
    Record("r1", "reader", {"title": "Ann"}),
]

RULES_A = {
    "rules": {
        "LIB-TITLE": {
            "kind": "field-presence",
            "tier": "strict",
            "sense": "hard",
            "types": ["book", "shelf"],
            "fields": ["title"],
        },
        "LIB-GENRE": {
            "kind": "value-in-set",
            "tier": "advisory",
            "sense": "soft",
            "types": ["book"],
            "fields": ["genre"],
        },
    }
}
RULES_B = {
    "rules": {
        "LIB-GENRE": {  # the same id, another tier and another sense
            "kind": "value-in-set",
            "tier": "gate",
            "sense": "hard",
            "types": ["book"],
            "fields": ["genre"],
        },
        "LIB-SHELF": {
            "kind": "reference-resolves",
            "tier": "advisory",
            "sense": "soft",
            "types": ["book"],
            "fields": ["shelf"],
        },
        "LIB-UNIQUE": {
            "kind": "identity-unique",
            "tier": "gate",
            "sense": "hard",
            "types": ["book"],
            "fields": ["title"],
        },
    }
}


def report(decl, tiers, **kw):
    reg = load_registry(decl, DOMAIN, tiers=tiers)
    return [(f.rule, f.tier, f.sense, f.record) for f in run(reg, DOMAIN, RECORDS, **kw)]


def test_the_report_follows_the_declared_rules_and_tiers():
    a = report(RULES_A, ("strict", "advisory"))
    assert a == [("LIB-TITLE", "strict", "hard", "b2"), ("LIB-GENRE", "advisory", "soft", "b2")]


def test_a_different_rule_set_with_different_tiers_changes_the_report():
    b = report(RULES_B, ("gate", "advisory"))
    assert b == [
        ("LIB-GENRE", "gate", "hard", "b2"),
        ("LIB-SHELF", "advisory", "soft", "b2"),
        ("LIB-UNIQUE", "gate", "hard", "b1"),
        ("LIB-UNIQUE", "gate", "hard", "b3"),
    ]


def test_running_other_rules_edits_no_file_of_the_base():
    before = base_digest()
    report(RULES_A, ("strict", "advisory"))
    report(RULES_B, ("gate", "advisory"))
    assert base_digest() == before


def test_a_tier_hook_is_the_pairings_to_decide_and_a_hook_can_skip():
    got = report(
        RULES_A,
        ("strict", "advisory"),
        tier_of=lambda rule, rec: None if rec.id == "b2" else rule.tier,
    )
    assert got == []


def test_a_pairing_supplies_the_check_of_a_kind_the_base_has_no_checker_for():
    decl = {
        "rules": {
            "LIB-LOOP": {
                "kind": "completeness-connectivity",
                "tier": "advisory",
                "sense": "soft",
                "types": ["reader"],
            }
        }
    }
    reg = load_registry(decl, DOMAIN, tiers=("advisory",))
    try:
        run(reg, DOMAIN, RECORDS)
    except LookupError as e:
        assert "LIB-LOOP" in str(e) and "completeness-connectivity" in str(e)
    else:
        raise AssertionError("a rule with no checker must be refused, not skipped")

    def lonely(rule, domain, records):
        return [(r.id, "a reader reads nothing") for r in records if r.type == "reader"]

    got = run(reg, DOMAIN, RECORDS, checks={"LIB-LOOP": lonely})
    assert [(f.rule, f.record, f.message) for f in got] == [
        ("LIB-LOOP", "r1", "a reader reads nothing")
    ]


def test_the_ini_form_reads_to_the_same_declaration():
    text = """
[exceptions]
spell-check = text only

[LIB-TITLE]
kind = field-presence
tier = strict
sense = hard
types = book, shelf
fields = title

[LIB-GENRE]
kind = value-in-set
tier = advisory
sense = soft
types = book
fields = genre
status_form = threshold
status_from = late
status_tier_from = strict
status_sense_from = hard
"""
    decl = parse_declarations(text)
    assert decl["exceptions"] == {"spell-check": "text only"}
    assert decl["rules"]["LIB-TITLE"]["types"] == ["book", "shelf"]
    assert decl["rules"]["LIB-GENRE"]["status"] == {
        "form": "threshold",
        "from": "late",
        "tier_from": "strict",
        "sense_from": "hard",
    }
    reg = load_registry(decl, DOMAIN, tiers=("strict", "advisory"))
    assert reg.rules["LIB-GENRE"].status.from_status == "late"
    assert reg.following_status() == ("LIB-GENRE",)
