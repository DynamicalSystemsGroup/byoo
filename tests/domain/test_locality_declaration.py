"""WP5f R-11: each rule states its locality, how far it looks from the record it judges.

The forms (the value of the `locality` key of a rule declaration):

    record               the record alone
    neighbourhood <n>    the record and the records within n hops (n a whole number of 1 or more)
    global: <reason>     the whole state, and the reason it cannot be less

A rule that states none is global (default 9: the safe reading, which only costs more); a malformed statement is
refused when the registry is loaded, with the reason, the place and what was required, like every other
malformed declaration (R-10). One broken fixture per reason.
"""

from pathlib import Path

import pytest
from support.ledgers import declared_ids

from byoo.domain import DeclarationError, load_domain, load_registry, parse_declarations

DOC = Path(__file__).resolve().parents[2] / "docs" / "domain-rules.md"

DATA = Path(__file__).resolve().parent / "data"
SHELF = "https://example.org/shelf#"
TIERS = ("advisory", "strict")


@pytest.fixture(scope="module")
def shelf():
    from rdflib import Namespace

    return load_domain(DATA / "shelf.ttl", Namespace(SHELF))


def good(**over):
    rule = {
        "kind": "field-presence",
        "tier": "strict",
        "sense": "hard",
        "types": ["book"],
        "fields": ["title"],
    }
    rule.update(over)
    return {k: v for k, v in rule.items() if v is not None}


def rule_of(shelf, **over):
    return load_registry({"rules": {"R-1": good(**over)}}, shelf, tiers=TIERS).rules["R-1"]


def refused(shelf, locality):
    with pytest.raises(DeclarationError) as e:
        load_registry({"rules": {"R-1": good(locality=locality)}}, shelf, tiers=TIERS)
    assert len(e.value.refusals) == 1, e.value.refusals
    r = e.value.refusals[0]
    assert "R-1" in r.place and "locality" in r.place
    return r


# ---- the three forms


def test_a_record_rule_looks_at_the_record_alone(shelf):
    r = rule_of(shelf, locality="record")
    assert (r.locality, r.reach, r.locality_reason, r.locality_declared) == (
        "record",
        None,
        None,
        True,
    )


@pytest.mark.parametrize("hops", [1, 2, 7])
def test_a_neighbourhood_rule_states_its_reach(shelf, hops):
    r = rule_of(shelf, locality=f"neighbourhood {hops}")
    assert (r.locality, r.reach, r.locality_reason, r.locality_declared) == (
        "neighbourhood",
        hops,
        None,
        True,
    )


def test_a_global_rule_carries_its_reason(shelf):
    r = rule_of(shelf, locality="global: it counts every book in the shelf")
    assert (r.locality, r.reach, r.locality_declared) == ("global", None, True)
    assert r.locality_reason == "it counts every book in the shelf"


def test_the_reason_of_a_global_rule_may_hold_a_colon(shelf):
    r = rule_of(shelf, locality="global: counts: every book")
    assert r.locality_reason == "counts: every book"


# ---- default 9: a rule with no locality is global


def test_a_rule_with_no_locality_is_global_and_says_it_was_not_declared(shelf):
    r = rule_of(shelf)
    assert r.locality == "global" and r.reach is None
    assert r.locality_declared is False
    assert r.locality_reason is not None and "no locality" in r.locality_reason


# ---- a malformed statement is refused when the registry is loaded


def test_a_reach_on_a_record_rule_is_refused(shelf):
    r = refused(shelf, "record 1")
    assert "record" in r.reason and "reach" in r.reason
    assert "record" in r.required


def test_a_neighbourhood_with_no_reach_is_refused(shelf):
    r = refused(shelf, "neighbourhood")
    assert "no reach" in r.reason
    assert "neighbourhood <n>" in r.required


@pytest.mark.parametrize("reach", ["0", "-1", "two", "1.5"])
def test_a_reach_that_is_not_a_whole_number_of_hops_is_refused(shelf, reach):
    r = refused(shelf, f"neighbourhood {reach}")
    assert "reach" in r.reason and reach in r.reason
    assert "1 or more" in r.required


def test_a_global_with_no_reason_is_refused(shelf):
    r = refused(shelf, "global")
    assert "no reason" in r.reason
    assert "global: <reason>" in r.required


def test_a_global_with_a_blank_reason_is_refused(shelf):
    r = refused(shelf, "global:   ")
    assert "no reason" in r.reason


def test_a_locality_outside_the_three_is_refused(shelf):
    r = refused(shelf, "local")
    assert "local" in r.reason
    for form in ("record", "neighbourhood <n>", "global: <reason>"):
        assert form in r.required


def test_a_locality_that_is_not_text_is_refused(shelf):
    r = refused(shelf, 2)
    assert "not text" in r.reason


def test_a_blank_locality_is_refused(shelf):
    assert "no locality" in refused(shelf, "  ").reason


def test_every_malformed_locality_of_a_declaration_is_reported_at_once(shelf):
    decl = {
        "rules": {
            "R-1": good(locality="neighbourhood"),
            "R-2": good(locality="global"),
            "R-3": good(locality="record 2"),
        }
    }
    with pytest.raises(DeclarationError) as e:
        load_registry(decl, shelf, tiers=TIERS)
    assert sorted(x.place.split(",")[0] for x in e.value.refusals) == [
        "rule R-1",
        "rule R-2",
        "rule R-3",
    ]


# ---- read from INI text, as SCAT's declarations are


def test_the_ini_form_carries_the_statement_as_written(shelf):
    text = """
[R-1]
kind = field-presence
tier = strict
sense = hard
types = book
fields = title
locality = neighbourhood 2

[R-2]
kind = field-presence
tier = strict
sense = hard
types = book
fields = title
locality = global: a count over all books, which no neighbourhood bounds
"""
    reg = load_registry(parse_declarations(text), shelf, tiers=TIERS)
    assert (reg.rules["R-1"].locality, reg.rules["R-1"].reach) == ("neighbourhood", 2)
    assert reg.rules["R-2"].locality == "global"
    assert (
        reg.rules["R-2"].locality_reason == "a count over all books, which no neighbourhood bounds"
    )


# ---- SCAT's 32 rules (R-11): each states one, each global one its reason


def test_each_of_scats_32_rules_states_a_locality_and_each_global_one_a_reason():
    from scat_tools.checks.problem import REGISTRY

    rules = REGISTRY.rules
    assert set(rules) == declared_ids(DOC, "SCAT")
    for rid, rule in rules.items():
        assert rule.locality_declared, f"{rid} states no locality"
        assert rule.locality in ("record", "neighbourhood", "global"), rid
        if rule.locality == "neighbourhood":
            assert rule.reach and rule.reach >= 1, rid
        else:
            assert rule.reach is None, rid
        if rule.locality == "global":
            assert rule.locality_reason and len(rule.locality_reason) >= 20, rid


# ---- reach digits are ASCII digits


@pytest.mark.parametrize("digits", ["٣", "٢", "２", "²", "1٠"])
def test_a_reach_written_in_other_digits_is_refused(shelf, digits):
    """`str.isdigit` accepts the digits of other scripts (and superscripts); a reach is ASCII digits only."""
    r = refused(shelf, f"neighbourhood {digits}")
    assert "whole number" in r.reason
    assert "neighbourhood <n>" in r.required


def test_a_reach_in_ascii_digits_is_read(shelf):
    assert rule_of(shelf, locality="neighbourhood 12").reach == 12


# ---- a rule id used twice (RR-79) when the declaration is read as INI text

RULE = "[{id}]\nkind = field-presence\ntier = strict\nsense = hard\ntypes = book\nfields = title\n"
REASON = "rule ids unique, so that a refusal or a finding names one rule"


def test_a_section_written_twice_is_refused_with_the_reason_of_rr79(shelf):
    text = RULE.format(id="R-1") + "\n" + RULE.format(id="R-2") + "\n" + RULE.format(id="R-1")
    with pytest.raises(DeclarationError) as e:
        parse_declarations(text)
    assert len(e.value.refusals) == 1
    r = e.value.refusals[0]
    assert "R-1" in r.place and "R-2" not in r.place
    assert "more than once" in r.reason
    assert r.required == REASON


def test_every_section_written_twice_is_reported(shelf):
    text = "".join(RULE.format(id=i) + "\n" for i in ("R-1", "R-2", "R-1", "R-2", "R-2"))
    with pytest.raises(DeclarationError) as e:
        parse_declarations(text)
    assert sorted(r.place for r in e.value.refusals) == ["rule R-1", "rule R-2"]


def test_a_comment_that_looks_like_a_section_is_no_section(shelf):
    text = "# [R-1] is the first\n" + RULE.format(id="R-1")
    assert list(parse_declarations(text)["rules"]) == ["R-1"]


def test_the_section_of_exceptions_written_twice_is_refused_too(shelf):
    text = "[exceptions]\na = x\n\n[exceptions]\nb = y\n" + RULE.format(id="R-1")
    with pytest.raises(DeclarationError) as e:
        parse_declarations(text)
    assert [r.place for r in e.value.refusals] == ["exceptions"]
