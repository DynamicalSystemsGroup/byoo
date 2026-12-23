"""R-3: ANT's domain is declared in the base's domain contract, and check 2 accepts it.

Each listed element of the requirement is looked for in the entry: record types with their identity statement
(DC-1), fields and value sets (DC-2, DC-3), references and the characterization's typed references with their
roles and cardinalities (DC-4, DC-5), edge types with their end pairs (DC-6), the scope dimensions (DC-7), the
actant shareable with its identity fields (DC-8), the constraints from ant-rdf's Tier-1 and Tier-2 shapes with
kind, tier, sense and locality (DC-9, DC-10, DC-15), the completeness rules ant-rdf checks in code (DC-11), a
name and a version (DC-14), and nothing of process (DC-13).

The conformed shapes are ant-rdf's with only a `conform:rule` added to each carried shape: the test removes
those triples and compares the graph with ant-rdf's shapes, less the shapes the entry does not carry.
"""

from __future__ import annotations

from pathlib import Path

import ant_entry
import pytest
from ant_entry import domain as entry
from rdflib import Graph, Namespace, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import OWL, RDF, RDFS, SH

from byoo.assembly.domain import check_domain
from byoo.domain import CONFORM

ANT = Namespace("https://w3id.org/ant#")
SNAPSHOT = Path(ant_entry.__file__).resolve().parent / "cases"
ANT_SHAPES = SNAPSHOT / "ontology" / "shapes"
CORE = SNAPSHOT / "ontology" / "material-semiotics-core.ttl"

TYPES = {
    "actant": ANT.Actant,
    "network": ANT.Network,
    "translation": ANT.Translation,
    "problematization": ANT.Problematization,
    "interessement": ANT.Interessement,
    "enrolment": ANT.Enrolment,
    "mobilization": ANT.Mobilization,
    "inscription": ANT.Inscription,
    "immutable-mobile": ANT.ImmutableMobile,
    "fluid-object": ANT.FluidObject,
    "program-of-action": ANT.ProgramOfAction,
    "anti-program": ANT.AntiProgram,
    "characterization": ANT.Characterization,
    "perspective": ANT.Perspective,
    "practice": ANT.Practice,
    "black-box": ANT.BlackBox,
    "mode-of-ordering": ANT.ModeOfOrdering,
}
"""The 17 record types, each keeping ant-rdf's class IRI; subclasses are flattened into types of their own."""

TRANSLATIONS = ("translation", "problematization", "interessement", "enrolment", "mobilization")

REQUIRED = {
    "network": {"label", "description"},
    "actant": {"label", "description"},
    "perspective": {"label", "perspectiveHeldBy"},
    "translation": {"hasMoment"},
    "characterization": {"characterizes", "assignsRole", "withinNetwork"},
}
"""The fields of ant-rdf's Tier-1 shapes with `sh:minCount` (direct typing: the moments inherit none)."""

ROLES = {ANT.Mediator, ANT.Intermediary, ANT.Spokesperson, ANT.ObligatoryPassagePoint}
ROLES |= {ANT.ProvAgent, ANT.ProvInfluencer}
STATUSES = {ANT.Stabilized, ANT.Precarious, ANT.Unravelled}
DURABILITIES = {ANT.MaterialDurability, ANT.StrategicDurability, ANT.DiscursiveStability}

EDGES = {
    "enrols": ("actant", "actant"),
    "translates": ("actant", "actant"),
    "passes-through": ("actant", "actant"),
    "speaks-for": ("actant", "actant"),
    "corresponds-to": ("actant", "actant"),
    "inscribes": ("actant", "inscription"),
    "draws-on": ("actant", "inscription"),
    "manifests-as": ("actant", "inscription"),
    "participates-in": ("actant", "network"),
    "has-program": ("actant", "program-of-action"),
    "internalizes": ("actant", "perspective"),
    "opposes": ("program-of-action", "program-of-action"),
    "is-punctualization-of": ("black-box", "network"),
    "has-moment": ("translation", "problematization"),
    "traces-to-passage": ("translation", "actant"),
    "reads-same-program-as": ("translation", "translation"),
}
"""Each edge type with one end pair it must admit (its ant-rdf domain and range)."""

RULES = {
    # rule id: (kind, tier, sense, locality, the ant-rdf shape stating it, or None for a rule run by the base)
    "ANT-NETWORK": ("field-presence", "tier-1", "hard", "record", ANT.NetworkShape),
    "ANT-ACTANT-IDENTITY": (
        "identity-equal-across-scopes",
        "tier-1",
        "hard",
        "record",
        ANT.ActantShape,
    ),
    "ANT-PERSPECTIVE": ("field-presence", "tier-1", "hard", "record", ANT.PerspectiveShape),
    "ANT-TRANSLATION": ("reference-cardinality", "tier-1", "hard", "record", ANT.TranslationShape),
    "ANT-CHARACTERIZATION": (
        "reference-cardinality",
        "tier-1",
        "hard",
        "record",
        ANT.CharacterizationShape,
    ),
    "ANT-CHAR-PRACTICE": (
        "field-presence",
        "tier-2",
        "soft",
        "record",
        ANT.CharacterizationPracticeShape,
    ),
    "ANT-CHAR-INVARIANCE": (
        "field-presence",
        "tier-2",
        "soft",
        "record",
        ANT.CharacterizationInvarianceShape,
    ),
    "ANT-TRANSLATION-FRAME": (
        "reference-cardinality",
        "tier-2",
        "soft",
        "record",
        ANT.TranslationFrameShape,
    ),
    "ANT-ACTANT-LABEL": ("field-presence", "tier-2", "soft", "record", ANT.ActantLabelShape),
    "ANT-TRANSLATION-COMPLETENESS": (
        "completeness-coverage",
        "tier-2",
        "soft",
        "record",
        ANT.TranslationCompletenessShape,
    ),
    "ANT-INSCRIPTION-SOURCE": (
        "field-presence",
        "tier-2",
        "soft",
        "record",
        ANT.InscriptionSourceShape,
    ),
    "ANT-TRANSLATION-ANCHORED": (
        "completeness-connectivity",
        "tier-2",
        "soft",
        "neighbourhood",
        ANT.TranslationAnchoredShape,
    ),
    "ANT-PROGRAM-CARRIED": (
        "completeness-connectivity",
        "tier-2",
        "soft",
        "neighbourhood",
        ANT.ProgramCarriedShape,
    ),
    "ANT-XREF-ACTANT": (
        "completeness-reference-resolution",
        "tier-1",
        "hard",
        "neighbourhood",
        None,
    ),
    "ANT-XREF-TRANSLATION": (
        "completeness-reference-resolution",
        "tier-1",
        "hard",
        "neighbourhood",
        None,
    ),
    "ANT-XREF-CHARACTERIZATION": (
        "completeness-reference-resolution",
        "tier-1",
        "hard",
        "neighbourhood",
        None,
    ),
    "ANT-XREF-BLACKBOX": (
        "completeness-reference-resolution",
        "tier-1",
        "hard",
        "neighbourhood",
        None,
    ),
    "ANT-XREF-PROGRAM": (
        "completeness-reference-resolution",
        "tier-1",
        "hard",
        "neighbourhood",
        None,
    ),
    "ANT-REF-ACTANT": (  # WP6b-1 A11 (DC-4): the reference types of the ANT-XREF rule's fields
        "reference-resolves",
        "tier-1",
        "hard",
        "neighbourhood",
        None,
    ),
    "ANT-REF-TRANSLATION": (  # WP6b-1 A11 (DC-4): the reference types of the ANT-XREF rule's fields
        "reference-resolves",
        "tier-1",
        "hard",
        "neighbourhood",
        None,
    ),
    "ANT-REF-CHARACTERIZATION": (  # WP6b-1 A11 (DC-4): the reference types of the ANT-XREF rule's fields
        "reference-resolves",
        "tier-1",
        "hard",
        "neighbourhood",
        None,
    ),
    "ANT-REF-BLACKBOX": (  # WP6b-1 A11 (DC-4): the reference types of the ANT-XREF rule's fields
        "reference-resolves",
        "tier-1",
        "hard",
        "neighbourhood",
        None,
    ),
    "ANT-REF-PROGRAM": (  # WP6b-1 A11 (DC-4): the reference types of the ANT-XREF rule's fields
        "reference-resolves",
        "tier-1",
        "hard",
        "neighbourhood",
        None,
    ),
}

NOT_CARRIED_SHAPES = {
    ANT.ConstraintWaiverShape,  # the waiver is a process record here (DC-13), not a domain class
    ANT.BareMediatorPatternShape,  # fires only on a resource typed twice; a record has one type
    ANT.BareIntermediaryPatternShape,
}
"""Shapes of ant-rdf's core and warnings files that the entry does not carry (the lint file is not carried)."""

CROSSREF_PROPERTIES = (
    "participatesIn", "hasMoment", "characterizes", "withinNetwork", "perPractice",
    "isPunctualizationOf", "speaksFor", "enrols", "translates", "inscribes", "drawsOn",
    "manifestsAs", "correspondsTo", "internalizes", "tracesToPassage", "readsSameProgramAs",
    "authoredUnder", "hasProgram", "opposes", "waivesForTarget", "waivedBy",
)  # fmt: skip
"""ant-rdf's cross-reference list, `src/ant_rdf/verify.py` lines 43-65 at d71b34e (re-stated, not imported)."""
WAIVER_PROPERTIES = {"waivesForTarget", "waivedBy"}


@pytest.fixture(scope="module")
def decl():
    return entry.declaration()


def types_of(decl):
    return {t.key: t for t in decl.types}


def test_check_2_accepts_the_entry(decl):
    assert check_domain(decl) == ()


def test_record_types_are_the_17_and_keep_ant_rdf_iris():
    assert set(entry.DOMAIN.record_types) == set(TYPES)
    assert entry.CLASS_OF == TYPES


def test_every_carried_class_is_a_class_of_ant_rdf_core():
    core = Graph().parse(CORE)
    for iri in TYPES.values():
        assert (iri, RDF.type, OWL.Class) in core, iri


def test_each_type_states_how_a_record_is_identified(decl):
    for t in decl.types:
        assert t.identity and t.identity.strip() and t.identity != "by key", t.key


@pytest.mark.parametrize("key", sorted(REQUIRED))
def test_required_fields_are_the_tier_1_min_counts(key):
    rt = entry.DOMAIN.record_type(key)
    assert {f.key for f in rt.required} == REQUIRED[key]


def test_types_without_a_tier_1_shape_require_nothing():
    for key in set(TYPES) - set(REQUIRED):
        assert entry.DOMAIN.record_type(key).required == (), key


def test_superclass_fields_are_optional_on_flattened_subclasses():
    for key in TRANSLATIONS[1:]:
        rt = entry.DOMAIN.record_type(key)
        assert {"hasMoment", "authoredUnder", "hasStatus"} <= {f.key for f in rt.optional}, key
    for key in ("immutable-mobile", "fluid-object"):
        assert entry.DOMAIN.record_type(key).field("source") is not None
    assert entry.DOMAIN.record_type("anti-program").field("opposes") is not None


def test_each_field_names_the_rdf_predicate_its_key_is_the_local_name_of():
    for key, predicate in entry.FIELD_PREDICATES.items():
        assert str(predicate).rsplit("#", 1)[-1].rsplit("/", 1)[-1] == key


def test_value_sets_hold_status_role_and_durability_as_domain_claims(decl):
    vs = decl.value_sets
    for t in TRANSLATIONS:
        assert set(vs[f"{t}.hasStatus"]) == {str(i) for i in STATUSES}
        assert set(vs[f"{t}.hasDurability"]) == {str(i) for i in DURABILITIES}
    assert set(vs["characterization.assignsRole"]) == {str(i) for i in ROLES}
    holder = entry.DOMAIN.record_type("perspective").field("perspectiveHeldBy")
    assert holder.kind == "text"  # agents are not records


def test_the_characterization_is_a_record_of_typed_references_with_roles_and_cardinalities(decl):
    fields = {f.key: f for f in types_of(decl)["characterization"].fields}
    refs = {
        k: (f.target, f.role, f.cardinality) for k, f in fields.items() if f.kind == "reference"
    }
    assert refs == {
        # WP6b-1 A11 (N-5): ant:characterizes reaches an actant or a translation
        "characterizes": (("actant", "translation"), "characterizes", "exactly-one"),
        "withinNetwork": ("network", "withinNetwork", "at-least-one"),
        "perPractice": ("practice", "perPractice", "any"),
    }
    assert fields["assignsRole"].kind == "value-set"
    assert fields["invarianceCriterion"].kind == "text"


def test_a_translation_has_at_least_one_moment(decl):
    fields = {f.key: f for f in types_of(decl)["translation"].fields}
    assert fields["hasMoment"].cardinality == "at-least-one"


@pytest.mark.parametrize("slug", sorted(EDGES))
def test_edge_types_with_their_end_pairs_and_no_layer_chain(slug, decl):
    edges = {e.key: e for e in decl.edges}
    assert slug in edges
    assert EDGES[slug] in edges[slug].ends
    declared = set(TYPES)
    assert all(a in declared and b in declared for a, b in edges[slug].ends)


def test_edge_types_are_exactly_the_sixteen(decl):
    assert {e.key for e in decl.edges} == set(EDGES)


def test_scope_dimensions_are_case_and_perspective(decl):
    assert set(decl.dimensions) == {"case", "perspective"}
    scopes = {t.key: set(t.scopes) for t in decl.types}
    assert scopes["practice"] == set()
    assert scopes["inscription"] == {"case"}
    assert scopes["perspective"] == {"case"}
    assert scopes["actant"] == {"case", "perspective"}
    assert scopes["characterization"] == {"case", "perspective"}


def test_the_actant_is_shareable_with_label_and_description_as_identity(decl):
    t = types_of(decl)["actant"]
    assert t.shareable and set(t.identity_fields) == {"label", "description"}
    assert [x.key for x in decl.types if x.shareable] == ["actant"]


def test_rules_are_declared_with_kind_tier_sense_and_locality():
    rules = entry.REGISTRY.rules
    assert set(rules) == set(RULES)
    for rid, (kind, tier, sense, locality, _) in RULES.items():
        r = rules[rid]
        assert (r.kind, r.tier, r.sense, r.locality) == (kind, tier, sense, locality), rid
        assert r.locality_declared, rid


def test_every_rule_is_in_the_declaration_as_a_constraint_or_a_completeness_rule(decl):
    held = {c.id: (c.kind, c.tier) for c in decl.constraints}
    held |= {k.id: (k.family, k.tier) for k in decl.completeness}
    assert held == {rid: (k, t) for rid, (k, t, *_) in RULES.items()}
    for c in decl.constraints:
        assert c.sense == RULES[c.id][2]


def test_tiers_are_ants_own_and_tier_1_is_hard_and_tier_2_soft():
    assert entry.TIERS == ("tier-1", "tier-2", "tier-3")
    for r in entry.REGISTRY.rules.values():
        assert r.sense == {"tier-1": "hard", "tier-2": "soft"}[r.tier], r.id


def test_the_shapes_state_their_rules_and_the_base_runs_the_rest():
    stated = {
        s: str(r) for s, r in entry.SHAPES.subject_objects(CONFORM.rule) if isinstance(s, URIRef)
    }
    assert stated == {shape: rid for rid, (*_, shape) in RULES.items() if shape is not None}
    assert set(entry.RUN_RULES) == {rid for rid, (*_, shape) in RULES.items() if shape is None}


def test_cross_reference_rules_cover_ant_rdfs_list_less_the_waiver_properties():
    # WP6b-1 A11: the run rules are the five ANT-XREF rules and the five ANT-REF rules over the same fields
    xref = [rid for rid in entry.RUN_RULES if rid.startswith("ANT-XREF-")]
    fields = [f for rid in xref for f in entry.REGISTRY.rules[rid].fields]
    assert len(fields) == len(set(fields))
    assert set(fields) == set(CROSSREF_PROPERTIES) - WAIVER_PROPERTIES
    for rid in xref:
        twin = entry.REGISTRY.rules.get(rid.replace("ANT-XREF-", "ANT-REF-"))
        r = entry.REGISTRY.rules[rid]
        assert twin is not None, rid
        assert (twin.types, twin.fields, twin.tier, twin.sense, twin.locality, twin.reach) == (
            r.types,
            r.fields,
            r.tier,
            r.sense,
            r.locality,
            r.reach,
        ), rid
    assert len(entry.RUN_RULES) == 2 * len(xref) == 10


def _ant_shapes_less_not_carried() -> Graph:
    g = Graph()
    for name in ("ant-shapes-core.ttl", "ant-shapes-warnings.ttl"):
        g.parse(ANT_SHAPES / name)
    for shape in NOT_CARRIED_SHAPES:
        _drop_shape(g, shape)
    return g


def _drop_shape(g: Graph, node) -> None:
    """Remove a shape and every blank node reachable from it only."""
    for p, o in list(g.predicate_objects(node)):
        g.remove((node, p, o))
        if not isinstance(o, URIRef) and not any(True for _ in g.subjects(None, o)):
            _drop_shape(g, o)


def test_conformed_shapes_differ_from_ant_rdfs_only_by_their_rule_ids():
    conformed = Graph()
    for t in entry.SHAPES:
        if t[1] != CONFORM.rule:
            conformed.add(t)
    assert isomorphic(conformed, _ant_shapes_less_not_carried())


def test_not_carried_shapes_are_absent_and_the_lint_is_not_loaded():
    named = set(entry.SHAPES.subjects(RDF.type, SH.NodeShape))
    assert not named & NOT_CARRIED_SHAPES
    lint = Graph().parse(ANT_SHAPES / "ant-shapes-lint.ttl")
    assert not named & set(lint.subjects(RDF.type, SH.NodeShape))


def test_the_domain_has_a_name_and_a_version_from_its_ontology_header():
    g = Graph().parse(entry.TTL)
    (onto,) = set(g.subjects(RDF.type, OWL.Ontology))
    assert entry.NAME == str(g.value(onto, RDFS.label)) and entry.NAME.strip()
    assert entry.VERSION == str(g.value(onto, OWL.versionInfo)) and entry.VERSION.strip()


def test_nothing_of_process_is_declared_on_the_domain_side(decl):
    assert decl.stages == decl.signatures == decl.roles == decl.deciders == ()
    assert decl.permissions == ()
    for t in decl.types:
        assert not t.status_values and t.initial_status is None and not t.status_bearing
    carried = set(entry.CLASS_OF.values())
    for absent in (ANT.ConstraintWaiver, ANT.Scope, ANT.Analysis, ANT.AnalysisReport):
        assert absent not in carried
    assert not {"waivesShape", "waivesForTarget", "waivedBy"} & set(entry.FIELD_PREDICATES)


def test_records_are_read_one_type_each_from_a_case():
    recs = entry.records(entry.case_graph("hotel-keys"))
    by_type: dict[str, int] = {}
    for r in recs:
        by_type[r.type] = by_type.get(r.type, 0) + 1
    assert by_type == {
        "actant": 7,
        "network": 1,
        "translation": 1,
        "problematization": 1,
        "interessement": 1,
        "enrolment": 1,
        "mobilization": 1,
        "characterization": 4,
        "perspective": 1,
        "practice": 10,
        "program-of-action": 2,
    }
    char = next(r for r in recs if r.id.endswith("/char/fob-as-mediator"))
    assert char.values["assignsRole"] == str(ANT.Mediator)
    assert char.values["withinNetwork"] == "https://w3id.org/ant/cases/hotel-keys/network"
    translation = next(r for r in recs if r.type == "translation")
    assert len(translation.values["hasMoment"]) == 4


def test_cases_are_found_from_the_snapshot():
    assert "hotel-keys" in entry.CASES
    for name in entry.CASES:
        assert len(entry.case_graph(name)) > 0


def test_the_name_and_version_are_pinned_and_held_beside_the_declaration():
    import dataclasses

    from byoo.assembly.domain import DomainDeclaration

    g = Graph().parse(entry.TTL)
    (onto,) = set(g.subjects(RDF.type, OWL.Ontology))
    assert g.value(onto, RDFS.label) is not None
    assert g.value(onto, OWL.versionInfo) is not None
    assert entry.NAME == "ANT domain entry (ant-rdf core vocabulary, conformed)"
    assert entry.VERSION == "0.1.0-draft+d71b34e.1"
    # WP6b-1 (N-6's domain half, DC-14): the declaration has fields for them, and holds the entry's values
    names = {f.name for f in dataclasses.fields(DomainDeclaration)}
    assert names >= {"name", "version"}
    assert (entry.declaration().name, entry.declaration().version) == (entry.NAME, entry.VERSION)


def test_every_type_is_identified_by_its_iri(decl):
    assert "IRI" in entry.IDENTITY
    for t in decl.types:
        assert t.identity == entry.IDENTITY, t.key


@pytest.mark.parametrize("path", [entry.TTL, *entry.SHAPE_FILES], ids=lambda p: p.name)
def test_no_subject_is_followed_by_a_semicolon(path):
    """Turtle 1.1 needs a predicate after a subject: `ant:X ;` on a line of its own is not Turtle, although
    rdflib reads it."""
    import re

    bad = re.findall(r"(?m)^[^\s#@][^\s]*[ \t]*;[ \t]*$", path.read_text(encoding="utf-8"))
    assert bad == []


def test_judging_leaves_the_entrys_graphs_unchanged():
    """Order-independent: the module's shapes and vocabulary graphs, triple for triple, are the same after the
    domain module judges, reads and declares (the engine may add axioms to a shapes graph it is handed), and so
    is a shapes graph a caller passes in."""
    shapes_before, tbox_before = set(entry.SHAPES), set(entry.TBOX)
    given = Graph()
    for t in entry.SHAPES:
        given.add(t)
    for name in entry.CASES:
        g = entry.case_graph(name)
        entry.findings(g)
        entry.findings(g, shapes=given)
        entry.records(g)
    entry.declaration()
    assert set(entry.SHAPES) == shapes_before
    assert set(entry.TBOX) == tbox_before
    assert set(given) == shapes_before
