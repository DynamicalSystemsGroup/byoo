"""WP6b-1 A11 round 4 (ACE ruling, option (b)): the optional key `existence` of a `reference-resolves` rule.

A fault reported twice is a defect. A pairing that checks existence with a completeness rule of reference
resolution (DC-11) and types with a `reference-resolves` rule (DC-4, DC-10) over the same fields would report a
value that reaches no record twice. The rule may declare `existence = elsewhere`: it then reports only a value
that reaches a record of a type its reference does not list, and leaves a value that reaches no record to the
completeness rule, which must cover each of its types and fields. With the key absent the rule reports both, as
before (SCAT declares no such key, so SCAT does not move).

A misused key is refused when the declaration is read (registry load), naming the rule and the key `existence`:
a value other than `elsewhere` (RR-86), the key on a rule of another kind (RR-87), and the key on a rule whose
types and fields no completeness rule of reference resolution covers (RR-88).
"""

from __future__ import annotations

import pytest
from rdflib import Graph, Namespace
from scat_problem import RULES_INI, load_problem

from byoo.domain import (
    DeclarationError,
    Record,
    load_domain,
    load_registry,
    parse_declarations,
    run,
)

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
WRONG = Record("b1", "book", {"title": "x", "place": "r1"})  # reaches a reader: the wrong type
DANGLING = Record("b2", "book", {"title": "y", "place": "gone"})  # reaches no record
FINE = Record("b3", "book", {"title": "z", "place": ("s1", "c1")})


def ref(**extra):
    rule = {"kind": "reference-resolves", "tier": "t", "sense": "hard", "types": ["book"]}
    return {**rule, "fields": ["place"], **extra}


def xref(**extra):
    rule = {"kind": "completeness-reference-resolution", "tier": "t", "sense": "hard"}
    return {**rule, "types": ["book"], "fields": ["place"], **extra}


def registry(**rules):
    """The registry, an unexpected refusal failing the assertion of the test that asked for it."""
    try:
        return load_registry({"rules": rules}, DOMAIN, ("t",))
    except DeclarationError as e:
        raise AssertionError(f"refused: {e}") from e


def elsewhere(rule) -> bool:
    return getattr(rule, "existence_elsewhere", False)


def findings(reg):
    got = run(reg, DOMAIN, [*TARGETS, WRONG, DANGLING, FINE])
    return sorted((f.rule, f.record, f.message) for f in got)


def refusals(**rules):
    with pytest.raises(DeclarationError) as e:
        load_registry({"rules": rules}, DOMAIN, ("t",))
    return [(r.place, r.reason, r.required) for r in e.value.refusals]


# The default is unchanged: with the key absent, both cases are found.


def test_with_no_key_a_rule_reports_the_wrong_type_and_the_dangling_value():
    reg = registry(REF=ref())
    assert not elsewhere(reg.rules["REF"])
    assert findings(reg) == [
        ("REF", "b1", "`r1` does not reach a `shelf` or `cart` record"),
        ("REF", "b2", "`gone` does not reach a `shelf` or `cart` record"),
    ]


def test_with_no_key_a_dangling_value_is_found_twice_when_existence_is_also_declared():
    """Why the key exists: the two kinds over one field, with no key, report a dangling value twice."""
    got = [(r, b) for r, b, _ in findings(registry(XREF=xref(), REF=ref()))]
    assert got.count(("XREF", "b2")) == 1 and got.count(("REF", "b2")) == 1


# With `existence = elsewhere`: the wrong type only, and the dangling value once, by the completeness rule.


def test_with_the_key_the_rule_reports_the_wrong_type_only():
    reg = registry(XREF=xref(), REF=ref(existence="elsewhere"))
    assert elsewhere(reg.rules["REF"]) and not elsewhere(reg.rules["XREF"])
    assert [f for f in findings(reg) if f[0] == "REF"] == [
        ("REF", "b1", "`r1` does not reach a `shelf` or `cart` record"),
    ]


def test_with_the_key_a_dangling_value_is_one_finding_of_the_completeness_rule():
    got = findings(registry(XREF=xref(), REF=ref(existence="elsewhere")))
    on_b2 = [f[0] for f in got if f[1] == "b2"]
    assert on_b2 == ["XREF"]
    assert [f[1] for f in got if f[0] == "XREF"] == ["b2"]  # existence is not lost


def test_a_completeness_rule_listing_no_fields_covers_every_reference_field_of_its_types():
    reg = registry(XREF=xref(fields=[]), REF=ref(existence="elsewhere"))
    assert elsewhere(reg.rules["REF"])


def test_the_key_is_read_from_ini_declarations():
    text = """
[XREF]
kind = completeness-reference-resolution
tier = t
sense = hard
types = book
fields = place

[REF]
kind = reference-resolves
tier = t
sense = hard
types = book
fields = place
existence = elsewhere
"""
    try:
        reg = load_registry(parse_declarations(text), DOMAIN, ("t",))
    except DeclarationError as e:
        raise AssertionError(f"refused: {e}") from e
    assert elsewhere(reg.rules["REF"])


# A misused key is refused when the declaration is read, naming the rule and the key `existence`.


BAD_VALUES = ["here", "", "Elsewhere", "elsewhere, here", 1, None, ["elsewhere"]]


@pytest.mark.parametrize("value", BAD_VALUES)
def test_rr86_a_value_other_than_elsewhere_is_refused(value):
    got = refusals(XREF=xref(), REF=ref(existence=value))
    assert len(got) == 1, got
    place, reason, required = got[0]
    assert place == "rule REF, key `existence`"
    assert "is not `elsewhere`" in reason
    assert required == "elsewhere, or the key left out"


@pytest.mark.parametrize(
    "other",
    [
        {"kind": "field-presence", "types": ["book"], "fields": ["title"]},
        {"kind": "completeness-reference-resolution", "types": ["book"], "fields": ["place"]},
        {"kind": "value-in-set", "types": ["book"], "fields": ["title"]},
    ],
    ids=["field-presence", "completeness-reference-resolution", "value-in-set"],
)
def test_rr87_the_key_on_a_rule_of_another_kind_is_refused(other):
    rule = {"tier": "t", "sense": "hard", **other, "existence": "elsewhere"}
    got = refusals(XREF=xref(), OTHER=rule)
    assert "rule OTHER, key `existence`" in [p for p, _, _ in got], got
    (reason, required) = next((r, q) for p, r, q in got if p == "rule OTHER, key `existence`")
    assert reason == f"a rule of kind `{other['kind']}` takes no `existence`"
    assert required == "the key on a `reference-resolves` rule only"


UNCOVERED = (
    "existence is left elsewhere, and no completeness rule of reference resolution covers type "
    "`book`, field `place`"
)
COVER_NEEDED = (
    "a `completeness-reference-resolution` rule over each of the rule's types and fields, "
    "or the key left out"
)


def test_rr88_the_key_with_no_completeness_rule_covering_the_field_is_refused():
    got = refusals(REF=ref(existence="elsewhere"))
    assert got == [
        (
            "rule REF, key `existence`",
            UNCOVERED,
            COVER_NEEDED,
        )
    ]


def test_rr88_a_completeness_rule_over_another_field_does_not_cover():
    got = refusals(XREF=xref(fields=["shelf"]), REF=ref(existence="elsewhere"))
    assert [p for p, _, _ in got] == ["rule REF, key `existence`"]
    assert "field `place`" in got[0][1]


def test_rr88_of_two_fields_only_the_one_not_covered_is_refused():
    two = ref(fields=["place", "shelf"], existence="elsewhere")
    got = refusals(XREF=xref(fields=["shelf"]), REF=two)
    assert [r for _, r, _ in got] == [UNCOVERED]


# RR-88 over two types and two fields: every pair is judged, none stands for another (round 5, the reviewer's
# killing tests for coverage judged on the first type only, by any type, or on the first field only).

TTL2 = TTL.replace(
    'lib:Cart a owl:Class ; rdfs:label "Cart" ; lib:key "cart" ; lib:requiredField lib:f-title .',
    'lib:Cart a owl:Class ; rdfs:label "Cart" ; lib:key "cart" ; lib:requiredField lib:f-title ;\n'
    "    lib:optionalField lib:f-place, lib:f-shelf .",
)
DOMAIN2 = load_domain(Graph().parse(data=TTL2, format="turtle"), LIB)
BOTH = {"types": ["book", "cart"], "fields": ["place", "shelf"]}


def reasons2(**rules):
    with pytest.raises(DeclarationError) as e:
        load_registry({"rules": rules}, DOMAIN2, ("t",))
    return [r.reason for r in e.value.refusals]


def covers(t: str, f: str) -> str:
    return f"covers type `{t}`, field `{f}`"


def test_rr88_every_pair_of_type_and_field_not_covered_is_refused_in_order():
    got = reasons2(REF=ref(**BOTH, existence="elsewhere"))
    pairs = [("book", "place"), ("book", "shelf"), ("cart", "place"), ("cart", "shelf")]
    assert len(got) == 4 and all(covers(t, f) in r for r, (t, f) in zip(got, pairs, strict=True))


def test_rr88_a_second_type_not_covered_is_refused():
    got = reasons2(X=xref(types=["book"], fields=[]), REF=ref(**BOTH, existence="elsewhere"))
    assert len(got) == 2 and all("type `cart`" in r for r in got)


def test_rr88_a_second_field_not_covered_is_refused():
    x = xref(types=["book", "cart"], fields=["place"])
    got = reasons2(X=x, REF=ref(**BOTH, existence="elsewhere"))
    assert len(got) == 2 and all("field `shelf`" in r for r in got)


def test_rr88_a_completeness_rule_over_another_type_does_not_cover():
    one = ref(types=["book"], fields=["place", "shelf"], existence="elsewhere")
    got = reasons2(X=xref(types=["cart"], fields=[]), REF=one)
    assert len(got) == 2 and all("type `book`" in r for r in got)


def test_rr88_two_completeness_rules_together_cover():
    x1 = xref(types=["book"], fields=[])
    x2 = xref(types=["cart"], fields=["place", "shelf"])
    load_registry(
        {"rules": {"X1": x1, "X2": x2, "REF": ref(**BOTH, existence="elsewhere")}},
        DOMAIN2,
        ("t",),
    )


# Round 5: the key never drops a finding the default gives. A blank value (empty, or white space only) is read
# as absent by the completeness rule, so the rule that resolves reports it in both modes: exactly once.

BLANKS = ["", "  ", "\t", "\u00a0", ("s1", ""), ("", "\t")]


def on(record, reg):
    return [f.rule for f in run(reg, DOMAIN, [*TARGETS, record])]


@pytest.mark.parametrize("value", BLANKS, ids=["empty", "spaces", "tab", "nbsp", "in-list", "two"])
def test_a_blank_value_is_reported_by_the_resolving_rule_in_both_modes(value):
    record = Record("bx", "book", {"title": "x", "place": value})
    blanks = sum(1 for v in (value if isinstance(value, tuple) else (value,)) if not v.strip())
    assert on(record, registry(XREF=xref(), REF=ref())) == ["REF"] * blanks
    assert on(record, registry(XREF=xref(), REF=ref(existence="elsewhere"))) == ["REF"] * blanks


def test_a_blank_value_is_worded_as_a_value_that_reaches_no_record():
    reg = registry(XREF=xref(), REF=ref(existence="elsewhere"))
    got = [f.message for f in run(reg, DOMAIN, [*TARGETS, Record("bx", "book", {"place": " "})])]
    assert got == ["` ` does not reach a `shelf` or `cart` record"]


# Round 5: a value that is not a name (a mapping, a set, a nested list or tuple, as a hand-edited record can hold)
# reaches no record: a finding in the words of a value that reaches no record, never a raise. With the key it is
# the completeness rule's finding, so it is reported once in both modes.

NOT_NAMES = [  # (the value of `place`, the one member of it that is not a name)
    ({"a": 1}, {"a": 1}),
    ({"s1"}, {"s1"}),
    ([["s1"]], ["s1"]),
    (("s1", {"a": 1}), {"a": 1}),
    (("s1", ["c1"]), ["c1"]),
    (("s1", ("c1",)), ("c1",)),
    (("s1", ("c1", ["x"])), ("c1", ["x"])),
]
NOT_NAME_IDS = [
    "mapping",
    "set",
    "list-in-list",
    "mapping-in-list",
    "list-in-tuple",
    "tuple-in-tuple",
    "unhashable-tuple",
]


def judged_run(reg, record):
    try:
        return sorted((f.rule, f.message) for f in run(reg, DOMAIN, [*TARGETS, record]))
    except TypeError as e:
        raise AssertionError(f"the run raised: {e!r}") from e


@pytest.mark.parametrize(("value", "odd"), NOT_NAMES, ids=NOT_NAME_IDS)
def test_a_value_that_is_not_a_name_is_one_finding_in_both_modes(value, odd):
    record = Record("bx", "book", {"title": "x", "place": value})
    assert judged_run(registry(REF=ref()), record) == [
        ("REF", f"`{odd}` does not reach a `shelf` or `cart` record")
    ]
    assert judged_run(registry(XREF=xref(), REF=ref(existence="elsewhere")), record) == [
        ("XREF", f"`{odd}` in `place` reaches no record")
    ]
    assert judged_run(registry(XREF=xref()), record) == [
        ("XREF", f"`{odd}` in `place` reaches no record")
    ]


# SCAT does not move: it declares no such key, and its reference rules report as before.


def test_scat_declares_no_existence_key_and_its_rules_keep_the_default():
    assert "existence" not in RULES_INI.read_text(encoding="utf-8")
    problem = load_problem()
    assert not any(elsewhere(r) for r in problem.REGISTRY.rules.values())


def test_the_contracts_name_the_blank_value():
    """WP6b-1 A11 round 6 (the review's survivors O5 and O6): DC-9 and amendment 12 of the traceability say that
    with the key a blank value is still the resolving rule's."""
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    contract = (root / "docs/contracts/domain-contract.md").read_text(encoding="utf-8")
    (dc9,) = [line for line in contract.splitlines() if line.startswith("| DC-9 |")]
    assert "`existence = elsewhere`" in dc9 and "or a blank value (empty or white space only" in dc9
    trace = (root / "docs/contracts/traceability.md").read_text(encoding="utf-8")
    (a12,) = [line for line in trace.splitlines() if line.startswith("| 12. ")]
    assert "of an unlisted type, or a blank value" in a12
