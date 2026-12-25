"""R-5: ANT's findings agree with ant-rdf's own checks, apart from the differences the alignment names.

For each worked case, the entry's findings (`ant_entry.domain.findings`: its conformed shapes through the base's
`conform`, and its cross-reference rules through the base's runner) are compared, as multisets of (rule, record,
tier, place), with what `ant verify` reports on the same data: pySHACL run as ant-rdf runs it over ant-rdf's
unmodified shapes, plus ant-rdf's cross-reference check (`ant_reference`). ant-rdf's side is put in the entry's
terms by the entry's own maps: a shape's rule is the `conform:rule` the conformed copy of the shape states, a
severity's tier is the alignment's row for it, and a cross-reference's rule is the rule that lists its property.

Every difference must be one of the allowed differences, each named by a row of the alignment table:

- AD-1: a finding of a shape the entry does not carry (ant-rdf reports it).
- AD-2: a reference to an IRI outside ant-rdf's namespace that no triple describes (the entry reports it).
- AD-3: a reference whose value is not an IRI (the entry reports it).
- AD-4: a reference on a subject that is no record (untyped, of a type not carried, or of two carried types), or
  that its record's type does not declare (ant-rdf reports it).
- AD-5: a dangling value of a waiver property (ant-rdf reports it; the waiver is not a domain record here).
- AD-6: a reference to a subject that is no record (ant-rdf counts it as resolved; the entry reports it).
- AD-7: a reference reaching a record of a type the field's target does not list (DC-4): the entry's reference-type
  rule (ANT-REF-*) reports it; ant-rdf checks existence only. A reference reaching no record is the ANT-XREF
  rule's alone (the ANT-REF rules declare `existence = elsewhere`), so a dangling value is one finding, as in
  ant-rdf.

Seeds show each rule fire with the oracle still equal, and each allowed difference occur. Mutants of the entry
(a shape removed, a shape stating another rule, a cross-reference rule removed, the tiers swapped) must each
make the oracle differ.
"""

from __future__ import annotations

import csv
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import ant_entry
import ant_reference as ref
import pytest
from ant_entry import domain as entry
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, SH
from support.records import declared_ids

from byoo.domain import CONFORM, Registry

ANT = Namespace("https://w3id.org/ant#")
ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = Path(ant_entry.__file__).resolve().parent / "cases"
SHAPE_FILES = tuple(
    SNAPSHOT / "ontology" / "shapes" / f"ant-shapes-{t}.ttl" for t in ("core", "warnings")
)
ALIGNMENT = ROOT / "docs" / "ant" / "alignment.tsv"
ALIGNMENT_RECORD = ROOT / "docs" / "ant" / "alignment.md"
WAIVER_PROPERTIES = {ANT.waivesForTarget, ANT.waivedBy}

# pySHACL reads ant-rdf's shapes from an rdflib Dataset, as ant-rdf does; rdflib warns on each access.
pytestmark = pytest.mark.filterwarnings("ignore:Dataset.*deprecated:DeprecationWarning")


def _alignment() -> list[dict[str, str]]:
    with ALIGNMENT.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def _local(iri) -> str:
    return str(iri).rsplit("#", 1)[-1].rsplit("/", 1)[-1]


# The entry's own maps, read once from the entry as it is (a mutant changes what is run, never these).
SHAPE_RULE = {
    s: str(r) for s, r in entry.SHAPES.subject_objects(CONFORM.rule) if isinstance(s, URIRef)
}
XREF_RULE = {
    f: rid
    for rid in entry.RUN_RULES
    if entry.REGISTRY.rules[rid].kind == "completeness-reference-resolution"
    for f in entry.REGISTRY.rules[rid].fields
}
# WP6b-1 A11 (DC-4): the reference-type rules (ANT-REF-*), which ant-rdf has no counterpart of
REF_RULES = frozenset(
    rid for rid in entry.RUN_RULES if entry.REGISTRY.rules[rid].kind == "reference-resolves"
)
NOT_CARRIED_SHAPES = {
    ANT[row["term"].removeprefix("ant:")]
    for row in _alignment()
    if row["kind"] == "shape" and row["status"] == "not carried"
}
SEVERITY_TIER = {
    SH[row["term"].removeprefix("sh:")]: row["entry"].removeprefix("tier:")
    for row in _alignment()
    if row["kind"] == "severity"
}


@dataclass
class Comparison:
    explained: Counter = field(default_factory=Counter)  # allowed difference -> how many findings
    unexplained: list = field(default_factory=list)  # (side, key, count)


def _entry_side(graph, shapes, registry, tiers) -> Counter:
    kw = {}
    if shapes is not None:
        kw["shapes"] = shapes
    if registry is not None:
        kw["registry"] = registry
    if tiers is not None:
        kw["severity_tiers"] = tiers
    return Counter((f.rule, f.record, f.tier, f.place) for f in entry.findings(graph, **kw))


def compare(graph: Graph, *, shapes=None, registry=None, tiers=None) -> Comparison:
    out = Comparison()
    records = {r.id: r for r in entry.records(graph)}
    subjects = {s for s in graph.subjects() if isinstance(s, URIRef)}
    ant: Counter = Counter()
    for r in ref.verify(graph, SHAPE_FILES):
        tier = SEVERITY_TIER[r.severity]
        if r.source == ref.CROSSREF:
            if r.path in WAIVER_PROPERTIES:
                out.explained["AD-5"] += 1
                continue
            rec = records.get(r.focus)
            if rec is None or entry.DOMAIN.record_type(rec.type).field(_local(r.path)) is None:
                out.explained["AD-4"] += 1
                continue
            ant[(XREF_RULE[_local(r.path)], r.focus, tier, _local(r.path))] += 1
            continue
        if URIRef(r.source) in NOT_CARRIED_SHAPES:
            out.explained["AD-1"] += 1
            continue
        rule = SHAPE_RULE.get(URIRef(r.source), f"(no rule for {r.source})")
        place = _local(r.path) if isinstance(r.path, URIRef) else None
        ant[(rule, r.focus, tier, place)] += 1
    mine = _entry_side(graph, shapes, registry, tiers)
    for key, n in (mine - ant).items():
        rule, record, _, place = key
        why: Counter = Counter()
        if rule in REF_RULES and place in entry.FIELD_PREDICATES:
            targets = entry.DOMAIN.record_type(records[record].type).field(place).target_types
            for v in graph.objects(URIRef(record), entry.FIELD_PREDICATES[place]):
                # a value that reaches no record is no difference: it is the ANT-XREF rule's alone
                reached = isinstance(v, URIRef) and str(v) in records
                if reached and records[str(v)].type not in targets:
                    why["AD-7"] += 1  # a record of a type the field's target does not list
                elif not isinstance(v, URIRef) and not str(v).strip():
                    why["AD-3"] += 1  # a blank literal: the existence rule reads it as absent
        elif rule in entry.RUN_RULES and place in entry.FIELD_PREDICATES:
            for v in graph.objects(URIRef(record), entry.FIELD_PREDICATES[place]):
                if not isinstance(v, URIRef):
                    why["AD-3"] += 1
                elif str(v) in records:
                    continue
                elif v in subjects:
                    why["AD-6"] += 1
                elif not str(v).startswith(ref.ANT_PREFIX):
                    why["AD-2"] += 1
        if why and why.total() == n:
            out.explained.update(why)
        else:
            out.unexplained.append(("entry only", key, n))
    for key, n in (ant - mine).items():
        out.unexplained.append(("ant-rdf only", key, n))
    return out


# --- the cases ---------------------------------------------------------------------------------------


@pytest.fixture(scope="module", params=sorted(entry.CASES))
def case(request):
    return request.param


def test_the_oracle_is_equal_on_each_case(case):
    c = compare(entry.case_graph(case))
    assert c.unexplained == [] and not c.explained, c


def test_hotel_keys_has_three_soft_findings_and_no_hard_one():
    found = entry.findings(entry.case_graph("hotel-keys"))
    base = "https://w3id.org/ant/cases/hotel-keys/"
    assert sorted((f.rule, f.record, f.tier, f.sense) for f in found) == [
        ("ANT-PROGRAM-CARRIED", base + "program/return-keys", "tier-2", "soft"),
        ("ANT-PROGRAM-CARRIED", base + "program/take-key", "tier-2", "soft"),
        ("ANT-TRANSLATION-ANCHORED", base + "translation/main", "tier-2", "soft"),
    ]


def test_tiers_are_mapped_as_the_alignment_says():
    assert SEVERITY_TIER == entry.SEVERITY_TIERS
    assert SEVERITY_TIER == {SH.Violation: "tier-1", SH.Warning: "tier-2", SH.Info: "tier-3"}


def test_every_allowed_difference_has_its_row_in_the_alignment():
    rows = {row["term"]: row for row in _alignment() if row["kind"] == "difference"}
    assert set(rows) == declared_ids(ALIGNMENT_RECORD, "AD")
    for row in rows.values():
        assert row["status"] in ("mapped", "not carried") and row["how_or_why"].strip()


def test_the_not_carried_shapes_are_the_waiver_shape_and_the_two_bare_shapes():
    assert {
        ANT.ConstraintWaiverShape,
        ANT.BareMediatorPatternShape,
        ANT.BareIntermediaryPatternShape,
    } <= NOT_CARRIED_SHAPES
    assert not NOT_CARRIED_SHAPES & set(SHAPE_RULE)


# --- seeds: one break per rule -------------------------------------------------------------------------

PREFIXES = """@prefix ant: <https://w3id.org/ant#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
"""
HELPERS = """
<{s}net> a ant:Network ; rdfs:label "seed network" ; dcterms:description "d" .
<{s}act> a ant:Actant ; rdfs:label "seed actant" ; dcterms:description "d" ;
    ant:participatesIn <{s}net> .
"""
FULL_CHAR = "ant:characterizes <{s}act> ; ant:withinNetwork <{s}net> ; ant:assignsRole ant:Mediator"
MOMENT = "ant:hasMoment <{s}m> . <{s}m> a ant:Enrolment ."

SEEDS = {
    # rule id: Turtle that breaks it on the record <{s}x>
    "ANT-NETWORK": '<{s}x> a ant:Network ; dcterms:description "d" .',
    "ANT-ACTANT-IDENTITY": '<{s}x> a ant:Actant ; rdfs:label "a", "b" ; dcterms:description "d" .',
    "ANT-PERSPECTIVE": '<{s}x> a ant:Perspective ; rdfs:label "p" .',
    "ANT-TRANSLATION": '<{s}x> a ant:Translation ; rdfs:label "t" .',
    "ANT-CHARACTERIZATION": "<{s}x> a ant:Characterization ; " + FULL_CHAR + ", ant:Intermediary .",
    "ANT-CHAR-PRACTICE": '<{s}x> a ant:Characterization ; ant:invarianceCriterion "i" ; '
    + FULL_CHAR
    + " .",
    "ANT-CHAR-INVARIANCE": "<{s}x> a ant:Characterization ; " + FULL_CHAR + " .",
    "ANT-TRANSLATION-FRAME": "<{s}x> a ant:Translation ; " + MOMENT,
    "ANT-ACTANT-LABEL": '<{s}x> a ant:Actant ; rdfs:label "a" .',
    "ANT-TRANSLATION-COMPLETENESS": "<{s}x> a ant:Translation ; " + MOMENT,
    "ANT-INSCRIPTION-SOURCE": '<{s}x> a ant:ImmutableMobile ; rdfs:label "i" .',
    "ANT-TRANSLATION-ANCHORED": "<{s}x> a ant:Translation ; " + MOMENT,
    "ANT-PROGRAM-CARRIED": '<{s}x> a ant:ProgramOfAction ; rdfs:label "p" .',
    "ANT-XREF-ACTANT": '<{s}x> a ant:Actant ; rdfs:label "a" ; dcterms:description "d" ; '
    "ant:participatesIn <{s}missing> .",
    "ANT-XREF-TRANSLATION": "<{s}x> a ant:Enrolment ; ant:authoredUnder <{s}missing> .",
    "ANT-XREF-CHARACTERIZATION": "<{s}x> a ant:Characterization ; ant:perPractice <{s}missing> ; "
    + FULL_CHAR
    + " .",
    "ANT-XREF-BLACKBOX": "<{s}x> a ant:BlackBox ; ant:isPunctualizationOf <{s}missing> .",
    "ANT-XREF-PROGRAM": "<{s}x> a ant:AntiProgram ; ant:opposes <{s}missing> .",
    # WP6b-1 A11: the reference-type rules, each broken by a value reaching a record of the wrong type
    "ANT-REF-ACTANT": '<{s}x> a ant:Actant ; rdfs:label "a" ; dcterms:description "d" ; '
    "ant:participatesIn <{s}act> .",
    "ANT-REF-TRANSLATION": "<{s}x> a ant:Enrolment ; ant:authoredUnder <{s}net> .",
    "ANT-REF-CHARACTERIZATION": "<{s}x> a ant:Characterization ; ant:perPractice <{s}net> ; "
    + FULL_CHAR
    + " .",
    "ANT-REF-BLACKBOX": "<{s}x> a ant:BlackBox ; ant:isPunctualizationOf <{s}act> .",
    "ANT-REF-PROGRAM": "<{s}x> a ant:AntiProgram ; ant:opposes <{s}act> .",
}
# WP6b-1 A11: the allowed differences each seed makes occur: a seed of an ANT-REF rule is a wrong type (AD-7).
# Every other seed, the dangling seeds of the ANT-XREF rules included: none.
SEED_DIFFERENCES = {rid: {"AD-7"} for rid in SEEDS if rid.startswith("ANT-REF-")}

DIFFERENCE_SEEDS = {
    # allowed difference: Turtle that makes it occur, and no other
    "AD-1": "<{s}w> a ant:ConstraintWaiver .",
    "AD-2": '<{s}x> a ant:Actant ; rdfs:label "a" ; dcterms:description "d" ; '
    "ant:participatesIn <https://example.org/elsewhere> .",
    "AD-3": '<{s}x> a ant:Actant ; rdfs:label "a" ; dcterms:description "d" ; '
    'ant:participatesIn "a network named in words" .',
    "AD-4": "<{s}u> ant:participatesIn <{s}missing> .",
    "AD-5": "<{s}u> ant:waivedBy <{s}nobody> .",
    "AD-6": '<{s}x> a ant:Actant ; rdfs:label "a" ; dcterms:description "d" ; '
    'ant:participatesIn <{s}untyped> . <{s}untyped> rdfs:label "no type" .',
    "AD-7": '<{s}x> a ant:Actant ; rdfs:label "a" ; dcterms:description "d" ; '
    "ant:participatesIn <{s}act> .",
}


def seeded(case: str, turtle: str) -> tuple[Graph, str]:
    s = f"https://w3id.org/ant/cases/{case}/seed/"
    g = Graph()
    for t in entry.case_graph(case):
        g.add(t)
    g.parse(data=PREFIXES + (HELPERS + turtle).replace("{s}", s), format="turtle")
    return g, s + "x"


def test_the_helpers_of_the_seeds_are_sound(case):
    g, _ = seeded(case, "")
    seed = f"https://w3id.org/ant/cases/{case}/seed/"
    assert not [f for f in entry.findings(g) if f.record.startswith(seed)]


@pytest.mark.parametrize("rule", sorted(SEEDS))
def test_each_rule_fires_on_its_seed_and_the_oracle_stays_equal(case, rule):
    g, x = seeded(case, SEEDS[rule])
    assert any(f.rule == rule and f.record == x for f in entry.findings(g)), rule
    c = compare(g)
    assert c.unexplained == [] and set(c.explained) == SEED_DIFFERENCES.get(rule, set()), c


def test_every_rule_has_a_seed():
    assert set(SEEDS) == set(entry.REGISTRY.rules)


@pytest.mark.parametrize("label", sorted(DIFFERENCE_SEEDS))
def test_each_allowed_difference_occurs_on_its_seed_and_is_named(label):
    g, _ = seeded("hotel-keys", DIFFERENCE_SEEDS[label])
    c = compare(g)
    assert c.unexplained == [], c
    assert set(c.explained) == {label}, c


def test_a_doubly_typed_subject_is_no_record_and_its_references_are_the_fourth_difference():
    g, _ = seeded(
        "hotel-keys",
        '<{s}x> a ant:Actant, ant:Network ; rdfs:label "a" ; dcterms:description "d" ; '
        "ant:participatesIn <{s}missing> .",
    )
    assert "https://w3id.org/ant/cases/hotel-keys/seed/x" not in {r.id for r in entry.records(g)}
    c = compare(g)
    assert c.unexplained == [] and set(c.explained) == {"AD-4"}, c


def test_a_reference_a_type_does_not_declare_is_the_fourth_difference():
    g, _ = seeded(
        "hotel-keys",
        '<{s}x> a ant:Actant ; rdfs:label "a" ; dcterms:description "d" ; '
        "ant:hasMoment <{s}missing> .",
    )
    c = compare(g)
    assert c.unexplained == [] and set(c.explained) == {"AD-4"}, c


# --- mutants of the entry: each must make the oracle differ ------------------------------------------


def _copy(g: Graph) -> Graph:
    out = Graph()
    for t in g:
        out.add(t)
    return out


def _without_shape(shape: URIRef) -> Graph:
    g = _copy(entry.SHAPES)

    def drop(node):
        for p, o in list(g.predicate_objects(node)):
            g.remove((node, p, o))
            if not isinstance(o, URIRef) and not any(True for _ in g.subjects(None, o)):
                drop(o)

    drop(shape)
    return g


@pytest.mark.parametrize("shape", sorted(SHAPE_RULE, key=str), ids=_local)
def test_a_mutant_without_a_carried_shape_is_seen(shape):
    g, _ = seeded("hotel-keys", SEEDS[SHAPE_RULE[shape]])
    assert compare(g, shapes=_without_shape(shape)).unexplained


@pytest.mark.parametrize("rule", sorted(entry.RUN_RULES))
def test_a_mutant_without_a_cross_reference_rule_is_seen(rule):
    g, _ = seeded("hotel-keys", SEEDS[rule])
    rules = {k: v for k, v in entry.REGISTRY.rules.items() if k != rule}
    c = compare(g, registry=Registry(rules, entry.REGISTRY.exceptions))
    if rule in REF_RULES:
        # WP6b-1 A11: ant-rdf has no counterpart of a reference-type rule, so without it the oracle stays equal;
        # what is seen is that the wrong type its seed makes is no longer found (AD-7 is gone)
        assert c.unexplained == [] and "AD-7" not in c.explained, c
    else:
        assert c.unexplained


def test_a_mutant_with_the_tiers_swapped_is_seen():
    swapped = {SH.Violation: "tier-2", SH.Warning: "tier-1", SH.Info: "tier-3"}
    assert compare(entry.case_graph("hotel-keys"), tiers=swapped).unexplained


def test_a_mutant_whose_shape_states_another_rule_is_seen():
    g, _ = seeded("hotel-keys", SEEDS["ANT-NETWORK"])
    shapes = _copy(entry.SHAPES)
    shapes.set(
        (ANT.NetworkShape, CONFORM.rule, entry.SHAPES.value(ANT.PerspectiveShape, CONFORM.rule))
    )
    assert compare(g, shapes=shapes).unexplained


def test_ant_rdf_side_reads_the_unmodified_shapes():
    for f in SHAPE_FILES:
        g = Graph().parse(f)
        assert CONFORM.rule not in set(g.predicates())
        assert set(g.subjects(RDF.type, SH.NodeShape))


def test_koi_has_two_soft_findings_of_unanchored_translations_and_no_hard_one():
    """Counts only: the case's records are read from its files and none of their content is restated."""
    found = entry.findings(entry.case_graph("koi"))
    assert Counter((f.rule, f.tier) for f in found) == {("ANT-TRANSLATION-ANCHORED", "tier-2"): 2}


@pytest.mark.parametrize("case", ["hotel-keys", "koi"])
@pytest.mark.parametrize("rule", sorted(r for r in SEEDS if r.startswith("ANT-XREF-")))
def test_a_dangling_value_is_one_finding_of_the_cross_reference_rule_alone(case, rule):
    """WP6b-1 A11 (ACE ruling, option (b)): a fault reported twice is a defect. A value that reaches no record is
    found by the ANT-XREF rule of its field and by no ANT-REF rule, so the entry reports it once, as ant-rdf does."""
    g, x = seeded(case, SEEDS[rule])
    on_x = [f for f in entry.findings(g) if f.record == x and f.rule in entry.RUN_RULES]
    assert {f.rule for f in on_x} == {rule}, (
        on_x
    )  # the ANT-XREF rule finds it; no ANT-REF rule does


BLANKS_AND_WORDS = {
    "empty": '""',
    "space": '" "',
    "zero-width-space": '"\\u200B"',
    "word": '"a network"',
}


@pytest.mark.parametrize("literal", list(BLANKS_AND_WORDS.values()), ids=list(BLANKS_AND_WORDS))
def test_a_literal_on_a_reference_field_is_the_third_difference_once(case, literal):
    """WP6b-1 A11 round 6 (the reviewer's p_oracle.py): ant-rdf checks only IRIs (verify.py at d71b34e,
    `_check_crossrefs`, line 363: a value that is not an IRI is skipped), so any literal the entry reports is
    AD-3. A blank literal is the ANT-REF rule's finding (the existence rule reads it as absent), any other
    literal the ANT-XREF rule's: one finding either way, explained as AD-3."""
    g, x = seeded(
        case,
        f'<{{s}}x> a ant:Actant ; rdfs:label "a" ; dcterms:description "d" ; '
        f"ant:participatesIn {literal} .",
    )
    c = compare(g)
    assert c.unexplained == [], c
    assert dict(c.explained) == {"AD-3": 1}, c
    on_x = [f.rule for f in entry.findings(g) if f.record == x and f.rule in entry.RUN_RULES]
    assert len(on_x) == 1, on_x
