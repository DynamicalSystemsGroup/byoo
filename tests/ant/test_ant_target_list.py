"""WP6b-1 A11 (N-5, DC-4): ANT's two references with several target types, and its findings unchanged.

ant-rdf's `ant:characterizes` reaches an actant or a translation, and `ant:hasMoment` reaches a translation or any
of the four Callon moments (the moments its edge type's end pairs list). The entry now declares each with its
list of targets, in that order. Every other reference keeps its single name. The base checks that a reference
reaches a record (the cross-reference rules, completeness reference resolution) and the shapes are ant-rdf's
own, so no finding changes: the entry's findings on every worked case, and on seeds that reach each listed type,
a type not listed and nothing, equal those of the entry as it stood with the single names.
"""

from __future__ import annotations

from collections import Counter

import pytest
from ant_entry import domain as entry
from rdflib import Graph, Literal, Namespace

from byoo.assembly import check
from byoo.assembly.domain import check_domain
from byoo.domain import load_domain

ANT = Namespace("https://w3id.org/ant#")
MOMENTS = ("translation", "problematization", "interessement", "enrolment", "mobilization")
SINGLE = {"characterizes": "actant", "hasMoment": "translation"}  # the targets before A11

pytestmark = pytest.mark.filterwarnings("ignore:Dataset.*deprecated:DeprecationWarning")


def single_target_domain():
    """The entry's domain as it stood before A11: the two references with their single names."""
    g = Graph()
    for t in entry.TBOX:
        g.add(t)
    for node in g.subjects(entry.ENTRY.key, None):
        key = str(g.value(node, entry.ENTRY.key))
        if key in SINGLE and (node, entry.ENTRY.targetType, None) in g:
            g.remove((node, entry.ENTRY.targetType, None))
            g.add((node, entry.ENTRY.targetType, Literal(SINGLE[key])))
    return load_domain(g, entry.ENTRY)


def test_characterizes_reaches_an_actant_or_a_translation():
    f = entry.DOMAIN.record_type("characterization").field("characterizes")
    assert f.target_types == ("actant", "translation")


def test_has_moment_reaches_a_translation_or_any_moment():
    for t in MOMENTS:
        f = entry.DOMAIN.record_type(t).field("hasMoment")
        assert f.target_types == MOMENTS, t


def test_every_other_reference_keeps_its_single_name():
    before = {(t, k): v for t, k, v in single_target_domain().references()}
    after = {(t, k): v for t, k, v in entry.DOMAIN.references()}
    assert before.keys() == after.keys()
    changed = {tk for tk in after if after[tk] != before[tk]}
    assert {k for _, k in changed} == set(SINGLE)
    for tk, v in after.items():
        if tk[1] not in SINGLE:
            assert type(v) is str, tk


def test_the_declaration_carries_the_lists_and_is_accepted():
    decl = entry.declaration()
    fields = {(t.key, f.key): f for t in decl.types for f in t.fields}
    char = fields[("characterization", "characterizes")]
    assert (char.target, char.role, char.cardinality) == (
        ("actant", "translation"),
        "characterizes",
        "exactly-one",
    )
    moment = fields[("translation", "hasMoment")]
    assert (moment.target, moment.cardinality) == (MOMENTS, "at-least-one")
    assert check_domain(decl) == ()


def test_the_pairing_is_accepted_and_target_members_are_domain_names_as_written():
    from ant_entry.pairing import PAIRING

    assert check(PAIRING).accepted
    declared = {t.key for t in PAIRING.domain.types}
    for t in PAIRING.domain.types:
        for f in t.fields:
            assert set(f.targets) <= declared, (t.key, f.key)


SEEDS = """
@prefix ant: <https://w3id.org/ant#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix s: <https://w3id.org/ant/cases/seed/> .
s:net a ant:Network ; rdfs:label "n" ; dcterms:description "d" .
s:act a ant:Actant ; rdfs:label "a" ; dcterms:description "d" ; ant:participatesIn s:net .
s:tr a ant:Translation ; rdfs:label "t" ; ant:hasMoment s:pr, s:tr2, s:act, s:gone .
s:tr2 a ant:Translation ; rdfs:label "t2" ; ant:hasMoment s:en .
s:pr a ant:Problematization ; rdfs:label "p" ; ant:hasMoment s:mo .
s:en a ant:Enrolment ; rdfs:label "e" .
s:mo a ant:Mobilization ; rdfs:label "m" .
s:c1 a ant:Characterization ; ant:characterizes s:act ; ant:withinNetwork s:net ; ant:assignsRole ant:Mediator .
s:c2 a ant:Characterization ; ant:characterizes s:tr ; ant:withinNetwork s:net ; ant:assignsRole ant:Mediator .
s:c3 a ant:Characterization ; ant:characterizes s:net ; ant:withinNetwork s:net ; ant:assignsRole ant:Mediator .
s:c4 a ant:Characterization ; ant:characterizes s:gone ; ant:withinNetwork s:net ; ant:assignsRole ant:Mediator .
"""


def graphs():
    out = {name: entry.case_graph(name) for name in entry.CASES}
    seeded = entry.case_graph("hotel-keys")
    seeded.parse(data=SEEDS, format="turtle")
    out["seeded"] = seeded
    return out


def existence(findings):
    """The findings of every rule but the reference-type rules (ANT-REF-*, which judge the targets)."""
    return Counter(f for f in findings if not f.rule.startswith("ANT-REF-"))


@pytest.mark.parametrize("name", sorted(graphs()))
def test_findings_but_the_type_rules_are_those_of_the_single_target_entry(name, monkeypatch):
    g = graphs()[name]
    now = existence(entry.findings(g))
    monkeypatch.setattr(entry, "DOMAIN", single_target_domain())
    before = existence(entry.findings(g))
    assert now == before


def test_the_seeds_find_the_dangling_references_as_before():
    found = {
        (f.rule, f.record.rsplit("/", 1)[-1], f.place)
        for f in entry.findings(graphs()["seeded"])
        if f.place in SINGLE and f.rule.startswith("ANT-XREF-")
    }
    assert any(r == "c4" and p == "characterizes" for _, r, p in found)
    assert any(r == "tr" and p == "hasMoment" for _, r, p in found)
    assert not any(r in ("c1", "c2", "c3") for _, r, _ in found)


# DC-4, wrong-type references: the entry's reference-type rules (ANT-REF-*), run by the base's checker of
# `reference-resolves`, which compares types; the cross-reference rules (ANT-XREF-*) stay existence only.


def typed_registry():
    from byoo.domain import Registry

    rules = {rid: r for rid, r in entry.REGISTRY.rules.items() if rid.startswith("ANT-REF-")}
    assert len(rules) == 5 and {r.kind for r in rules.values()} == {"reference-resolves"}
    return Registry(rules, entry.REGISTRY.exceptions)


def typed(graph):
    from byoo.domain import run

    return [
        (f.rule, f.record.rsplit("/", 1)[-1], f.place, f.message)
        for f in run(typed_registry(), entry.DOMAIN, entry.records(graph))
    ]


@pytest.mark.parametrize("name", sorted(entry.CASES))
def test_no_reference_of_a_worked_case_reaches_a_record_of_the_wrong_type(name):
    assert typed(entry.case_graph(name)) == []


@pytest.mark.parametrize("name", sorted(entry.CASES))
def test_with_the_single_names_each_moment_would_be_of_the_wrong_type(name, monkeypatch):
    """Why the lists are needed: with `hasMoment` reaching only a translation, the moments are of the wrong type."""
    monkeypatch.setattr(entry, "DOMAIN", single_target_domain())
    found = typed(entry.case_graph(name))
    assert found, name
    assert {(rule, place) for rule, _, place, _ in found} == {("ANT-REF-TRANSLATION", "hasMoment")}


def test_the_seeds_find_the_wrong_types_and_leave_the_dangling_values_to_the_cross_reference_rules():
    s = "https://w3id.org/ant/cases/seed/"
    moments = (
        "`translation` or `problematization` or `interessement` or `enrolment` or `mobilization`"
    )
    found = {(r, p, m) for _, r, p, m in typed(graphs()["seeded"]) if p in SINGLE}
    assert (
        found
        == {
            ("c3", "characterizes", f"`{s}net` does not reach a `actant` or `translation` record"),
            ("tr", "hasMoment", f"`{s}act` does not reach a {moments} record"),
        }
    )  # `gone` reaches no record: the ANT-REF rules declare `existence = elsewhere` (the ANT-XREF rules find it)


def test_a_record_written_with_its_process_side_type_name_is_judged_by_its_mapped_image():
    """The process side writes a record's type as ant-rdf's class local name (`Translation`); the pairing's name map
    sends it to the domain key, and the case reader applies that map before the domain's checks (`graph_of`). A
    characterization of a `Translation` record finds nothing; one of a `Network` record is of the wrong type."""
    from ant_entry import cases
    from ant_entry.pairing import PAIRING

    names = PAIRING.pair.names.record_types
    for t in ("Translation", "Network", "Characterization"):
        assert cases.LOCAL[t] == names[t]
    s = "https://w3id.org/ant/cases/seed/"
    char = {"assignsRole": [{"@id": str(ANT.Mediator)}], "withinNetwork": [{"@id": s + "net"}]}
    records = {
        s + "net": {"type": "Network", "fields": {"label": ["n"]}},
        s + "tr": {"type": "Translation", "fields": {"label": ["t"]}},
        s + "ok": {
            "type": "Characterization",
            "fields": {**char, "characterizes": [{"@id": s + "tr"}]},
        },
        s + "bad": {
            "type": "Characterization",
            "fields": {**char, "characterizes": [{"@id": s + "net"}]},
        },
    }
    found = {r for _, r, p, _ in typed(cases.graph_of(records)) if p == "characterizes"}
    assert found == {"bad"}


def test_the_entry_finds_a_wrong_type_on_synthetic_data_as_a_hard_tier_1_finding():
    """A synthetic case in the manner of hotel-keys (its graph and a few seeded records): the entry's own findings
    hold the wrong types, from the ANT-REF rules, as tier-1 hard findings worded by the base; a dangling value is
    one finding, of the ANT-XREF rule alone (a fault reported twice is a defect: ACE ruling, option (b))."""
    s = "https://w3id.org/ant/cases/seed/"
    found = {
        (f.rule, f.record.rsplit("/", 1)[-1], f.place): (f.tier, f.sense, f.message)
        for f in entry.findings(graphs()["seeded"])
        if f.place in SINGLE
    }
    assert found.get(("ANT-REF-CHARACTERIZATION", "c3", "characterizes")) == (
        "tier-1",
        "hard",
        f"`{s}net` does not reach a `actant` or `translation` record",
    )
    assert ("ANT-XREF-CHARACTERIZATION", "c3", "characterizes") not in found
    assert ("ANT-REF-CHARACTERIZATION", "c4", "characterizes") not in found
    assert ("ANT-XREF-CHARACTERIZATION", "c4", "characterizes") in found
    assert [k for k in found if k[1] == "c4"] == [
        ("ANT-XREF-CHARACTERIZATION", "c4", "characterizes")
    ]
    assert ("ANT-REF-TRANSLATION", "tr", "hasMoment") in found
    assert not any(r in ("c1", "c2") for _, r, _ in found)


def test_the_reference_type_rules_leave_existence_to_the_cross_reference_rules():
    """Each ANT-REF rule declares `existence = elsewhere`, and its ANT-XREF twin (same types and fields) checks
    existence; no ANT-XREF rule declares the key."""
    for rid, r in entry.REGISTRY.rules.items():
        if rid.startswith("ANT-REF-"):
            assert getattr(r, "existence_elsewhere", False), rid
            twin = entry.REGISTRY.rules[rid.replace("ANT-REF-", "ANT-XREF-")]
            assert twin.kind == "completeness-reference-resolution"
            assert (twin.types, twin.fields) == (r.types, r.fields), rid
        else:
            assert not getattr(r, "existence_elsewhere", False), rid


def test_the_documents_say_a_blank_value_is_the_reference_type_rules():
    """WP6b-1 A11 round 6: where the alignment, the rules and the cases say a value that reaches no record is the
    ANT-XREF rule's alone, they also say a blank one is the ANT-REF rule's (and AD-3)."""
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    alignment = (root / "docs/ant/alignment.md").read_text(encoding="utf-8")
    (para,) = [p for p in alignment.split("\n\n") if "existence = elsewhere" in p]
    assert "blank" in para and "AD-3" in para
    rules = entry.RULES.read_text(encoding="utf-8")
    comment = rules[rules.index("# Reference types") : rules.index("[ANT-REF-ACTANT]")]
    assert "blank" in comment and "AD-3" in comment
    cases = (root / "docs/ant/cases.md").read_text(encoding="utf-8")
    (para,) = [p for p in cases.split("\n\n") if "existence = elsewhere" in p]
    assert "blank" in para
