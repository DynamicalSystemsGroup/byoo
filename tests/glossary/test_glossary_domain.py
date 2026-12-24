"""WP6b-2 R-6 (B2): the glossary's published schema (version 1) is declared in the base's domain contract, and
check 2 accepts it; every rule states a locality (R-7).

What the declaration holds is read against the published copy (`glossary_entry/published/`): the concrete
classes as record types keeping the complex's IRIs, the fields as the published shapes' paths, a field required
where a published shape has `sh:minCount` of one or more, the value set of `sh:in`, and the boundary of an edge
or a face as a typed reference.
"""

from __future__ import annotations

import glossary_graphs as gg
import pytest
from glossary_entry import domain as entry
from rdflib import Graph, URIRef
from rdflib.collection import Collection
from rdflib.namespace import OWL, RDF, RDFS, SH

from byoo.assembly.domain import check_domain
from byoo.domain import LOCALITIES

ONTOLOGY = Graph().parse(entry.PUBLISHED_ONTOLOGY)
PUBLISHED = Graph().parse(entry.PUBLISHED_SHAPES)
BOUNDARY = {
    "trusts": ("audience", "source"),
    "uses": ("audience", "term"),
    "definition": ("term", "source"),
    "canonical-definition": ("trusts", "uses", "definition"),
}
"""The types each element's boundary reaches, as the complex's tool joins them."""


@pytest.fixture(scope="module")
def decl():
    return entry.declaration()


def _local(iri) -> str:
    return str(iri).rsplit("#", 1)[-1]


def test_check_2_accepts_the_entry(decl):
    assert decl.types, "no type declared"
    assert check_domain(decl) == ()


def test_the_record_types_are_the_concrete_classes_of_the_published_ontology():
    abstract = {gg.KC.Vertex, gg.KC.Edge, gg.KC.Face}
    concrete = {c for c, sup in ONTOLOGY.subject_objects(RDFS.subClassOf) if sup in abstract}
    assert set(entry.CLASS_OF.values()) == concrete
    assert entry.CLASS_OF == gg.CLASS
    assert set(entry.DOMAIN.record_types) == set(gg.CLASS)


def _shape_paths() -> dict[URIRef, dict[str, int]]:
    """Each published glossary shape's target class -> path local name -> its sh:minCount."""
    out: dict[URIRef, dict[str, int]] = {}
    for shape, cls in PUBLISHED.subject_objects(SH.targetClass):
        if str(cls).startswith(str(gg.GLOSSARY)):
            paths = out.setdefault(cls, {})
            for prop in PUBLISHED.objects(shape, SH.property):
                low = PUBLISHED.value(prop, SH.minCount)
                paths[_local(PUBLISHED.value(prop, SH.path))] = int(low) if low is not None else 0
    return out


@pytest.mark.parametrize("key", sorted(gg.CLASS))
def test_each_type_holds_the_published_paths_its_uri_and_its_boundary(key):
    rt = entry.DOMAIN.record_type(key)
    paths = _shape_paths()[gg.CLASS[key]]
    expected = set(paths) | {"uri"} | ({"boundedBy"} if key in BOUNDARY else set())
    assert {f.key for f in rt.fields} == expected
    required = {p for p, low in paths.items() if low >= 1} | (
        {"boundedBy"} if key in BOUNDARY else set()
    )
    assert {f.key for f in rt.required} == required


@pytest.mark.parametrize("key", sorted(BOUNDARY))
def test_the_boundary_is_a_reference_to_the_types_the_tool_joins(key, decl):
    field = entry.DOMAIN.record_type(key).field("boundedBy")
    assert field.target_types == BOUNDARY[key]
    held = next(f for t in decl.types if t.key == key for f in t.fields if f.key == "boundedBy")
    assert (held.kind, held.role, held.cardinality) == ("reference", "boundedBy", "at-least-one")


def test_provenance_holds_the_published_value_set(decl):
    (shape,) = PUBLISHED.subjects(SH.targetClass, gg.GLOSSARY.canonical_definition)
    (listed,) = [
        PUBLISHED.value(p, SH["in"])
        for p in PUBLISHED.objects(shape, SH.property)
        if PUBLISHED.value(p, SH.path) == gg.GLOSSARY.provenance
    ]
    published = tuple(str(v) for v in Collection(PUBLISHED, listed))
    assert entry.DOMAIN.value_set("canonical-definition", "provenance") == published
    assert decl.value_sets["canonical-definition.provenance"] == published


def test_each_field_reads_the_predicate_whose_local_name_is_its_key():
    assert entry.FIELD_PREDICATES
    for key, predicate in entry.FIELD_PREDICATES.items():
        assert _local(predicate) == key
        assert (predicate, RDF.type, None) in ONTOLOGY, predicate


def test_each_type_is_identified_by_its_iri(decl):
    assert "IRI" in entry.IDENTITY
    assert {t.identity for t in decl.types} == {entry.IDENTITY}


def test_the_domain_has_a_name_and_a_version_that_name_the_published_commit(decl):
    g = Graph().parse(entry.TTL)
    (onto,) = set(g.subjects(RDF.type, OWL.Ontology))
    assert entry.NAME == str(g.value(onto, RDFS.label)) and entry.NAME.strip()
    assert entry.VERSION == str(g.value(onto, OWL.versionInfo))
    assert entry.VERSION.startswith("1+5216ac9b")
    assert (decl.name, decl.version) == (entry.NAME, entry.VERSION)


def test_nothing_of_process_is_declared_on_the_domain_side(decl):
    assert decl.stages == decl.signatures == decl.roles == decl.deciders == ()
    assert decl.permissions == ()
    for t in decl.types:
        assert not t.status_values and t.initial_status is None and not t.status_bearing


def test_every_rule_states_its_locality():
    rules = entry.REGISTRY.rules
    assert rules
    for rid, r in rules.items():
        assert r.locality_declared, rid
        assert r.locality in LOCALITIES and r.locality != "global", rid
        assert (r.reach is None) == (r.locality == "record"), rid


def test_tiers_are_the_glossarys_own_and_problem_is_hard_and_warning_soft():
    assert entry.TIERS == ("problem", "warning")
    for r in entry.REGISTRY.rules.values():
        assert r.sense == {"problem": "hard", "warning": "soft"}[r.tier], r.id


def test_every_rule_is_in_the_declaration_with_its_kind_and_tier(decl):
    held = {c.id: (c.kind, c.tier) for c in decl.constraints}
    held |= {k.id: (k.family, k.tier) for k in decl.completeness}
    assert held == {rid: (r.kind, r.tier) for rid, r in entry.REGISTRY.rules.items()}
    for c in decl.constraints:
        if c.kind in decl.exceptions:
            assert c.reason and c.reason.strip(), c.id


def test_records_are_read_one_per_element_with_the_values_of_their_fields():
    records = {r.id: r for r in entry.records(gg.valid())}
    assert {r.type for r in records.values()} == set(gg.CLASS)
    assert len(records) == len(set(gg.valid().subjects(RDF.type, None))) - 1  # less the complex
    face = records[str(gg.iri(gg.FACE))]
    assert face.values["provenance"] == "inferred"
    assert face.values["boundedBy"] == tuple(
        sorted(str(gg.iri(e)) for e in (gg.TRUSTS, gg.USES, gg.DEFINES))
    )


def test_the_valid_complex_has_no_finding():
    assert entry.findings(gg.valid()) == ()


def test_judging_leaves_the_entrys_graphs_and_the_callers_unchanged():
    shapes, ontology, data = set(entry.SHAPES), set(entry.ONTOLOGY), gg.valid()
    before = set(data)
    entry.findings(data)
    assert set(entry.SHAPES) == shapes and set(entry.ONTOLOGY) == ontology and set(data) == before
