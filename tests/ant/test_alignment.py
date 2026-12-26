"""R-4: the alignment covers ant-rdf (mission R-6).

ant-rdf's term list is read from the snapshot: every class, property and named individual of the core
vocabulary, its ontology IRI, and every named shape of its three shape files. Each has one row in
`docs/ant/alignment.tsv`: carried (same IRI and sense), mapped (carried in a changed form, the change stated) or
not carried (the reason stated). Every term the worked cases' data use is carried or mapped. The `entry` column
names the entry's elements by id (`type:`, `field:`, `edge:`, `value:`, `rule:`, `tier:`, `meta:`), and each id
must exist in the entry and mean the term it is set against.
"""

from __future__ import annotations

import csv
from pathlib import Path

import ant_entry
import pytest
from ant_entry import domain as entry
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SH
from support.ledgers import declared_ids, table_ids

ANT = Namespace("https://w3id.org/ant#")
ROOT = Path(__file__).resolve().parents[2]
TSV = ROOT / "docs" / "ant" / "alignment.tsv"
MD = ROOT / "docs" / "ant" / "alignment.md"
SNAPSHOT = Path(ant_entry.__file__).resolve().parent / "cases"
CORE = SNAPSHOT / "ontology" / "material-semiotics-core.ttl"
SHAPE_FILES = sorted((SNAPSHOT / "ontology" / "shapes").glob("*.ttl"))
COLUMNS = ["term", "kind", "status", "entry", "how_or_why"]
STATUSES = ("carried", "mapped", "not carried")
PREFIXES = {"ant:": str(ANT), "rdfs:": str(RDFS), "dcterms:": str(DCTERMS), "sh:": str(SH)}

NOT_CARRIED = {
    "ant:Scope", "ant:Analysis", "ant:AnalysisReport", "ant:ConstraintWaiver",
    "ant:waivesShape", "ant:waivesForTarget", "ant:waivedBy", "ant:waiverJustification",
    "ant:waiverExpires",
    "ant:ConstraintWaiverShape", "ant:BareMediatorPatternShape", "ant:BareIntermediaryPatternShape",
    "ant:OntologyClassSourceShape", "ant:OntologyObjectPropertySourceShape",
    "ant:OntologyDatatypePropertySourceShape",
    "ontology/ant-prov-align.ttl",
}  # fmt: skip
"""What the entry does not carry: the act artefacts that are stubs, the waiver class and its properties, the
lint and the two multiple-typing shapes, the waiver shape, and the PROV module."""


def rows() -> list[dict[str, str]]:
    with TSV.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        assert reader.fieldnames == COLUMNS
        return list(reader)


def curie(iri) -> str:
    s = str(iri)
    if s == "https://w3id.org/ant":
        return "<https://w3id.org/ant>"
    for p, ns in PREFIXES.items():
        if s.startswith(ns):
            return p + s[len(ns) :]
    return f"<{s}>"


def iri(term: str) -> URIRef:
    if term.startswith("<"):
        return URIRef(term[1:-1])
    p, _, local = term.partition(":")
    return URIRef(PREFIXES[p + ":"] + local)


def core_terms() -> dict[str, str]:
    """ant-rdf's core terms, each with its kind."""
    g = Graph().parse(CORE)
    out = {"<https://w3id.org/ant>": "ontology"}
    for cls, kind in (
        (OWL.Class, "class"),
        (OWL.ObjectProperty, "object-property"),
        (OWL.DatatypeProperty, "datatype-property"),
    ):
        for s in g.subjects(RDF.type, cls):
            out[curie(s)] = kind
    classes = set(g.subjects(RDF.type, OWL.Class))
    for s, o in g.subject_objects(RDF.type):
        if o in classes:
            out[curie(s)] = "individual"
    return out


def shape_terms() -> set[str]:
    out = set()
    for f in SHAPE_FILES:
        g = Graph().parse(f)
        out |= {curie(s) for s in g.subjects(RDF.type, SH.NodeShape) if isinstance(s, URIRef)}
    return out


def used_terms() -> set[str]:
    out = set()
    for name in entry.CASES:
        g = entry.case_graph(name)
        out |= {curie(p) for p in g.predicates() if p != RDF.type}
        out |= {curie(o) for o in g.objects(None, RDF.type)}
        # values of a value-set field are terms too (role classes, statuses, durabilities)
        for field_key, predicate in entry.FIELD_PREDICATES.items():
            if any(
                f.value_set
                for rt in entry.DOMAIN.record_types.values()
                if (f := rt.field(field_key))
            ):
                out |= {curie(o) for o in g.objects(None, predicate)}
    return out


@pytest.fixture(scope="module")
def table():
    return {r["term"]: r for r in rows()}


def test_terms_are_unique_and_statuses_valid():
    terms = [r["term"] for r in rows()]
    assert len(terms) == len(set(terms))
    for r in rows():
        assert r["status"] in STATUSES, r
        assert r["how_or_why"].strip(), r


def test_every_core_term_has_one_row_of_its_kind(table):
    for term, kind in core_terms().items():
        assert term in table, term
        assert table[term]["kind"] == kind, term


def test_every_shape_of_the_three_files_has_one_row(table):
    for term in shape_terms():
        assert term in table and table[term]["kind"] == "shape", term


def test_no_row_names_a_term_ant_rdf_does_not_have(table):
    known = set(core_terms()) | shape_terms()
    for term, r in table.items():
        if r["kind"] in ("class", "object-property", "datatype-property", "individual", "shape"):
            assert term in known, term


def test_every_term_the_cases_use_is_carried_or_mapped(table):
    for term in used_terms():
        assert term in table, term
        assert table[term]["status"] in ("carried", "mapped"), term


def test_what_is_not_carried_is_exactly_the_listed_set(table):
    not_carried = {t for t, r in table.items() if r["status"] == "not carried"}
    not_carried -= {t for t, r in table.items() if r["kind"] == "difference"}
    assert not_carried == NOT_CARRIED
    for t in NOT_CARRIED:
        assert table[t]["entry"] == "-", t


def _resolve(token: str, term: str, r: dict) -> str | None:
    """None when the token names an element of the entry that means the term; else what is wrong."""
    kind, _, name = token.partition(":")
    if kind == "type":
        if entry.CLASS_OF.get(name) is None:
            return f"no record type {name}"
        if r["kind"] == "class" and entry.CLASS_OF[name] != iri(term):
            return f"type {name} is {entry.CLASS_OF[name]}, not {term}"
    elif kind == "field":
        if name not in entry.FIELD_PREDICATES:
            return f"no field {name}"
        prop_kinds = ("object-property", "datatype-property", "annotation")
        if r["kind"] in prop_kinds and entry.FIELD_PREDICATES[name] != iri(term):
            return f"field {name} reads {entry.FIELD_PREDICATES[name]}, not {term}"
    elif kind == "edge":
        e = entry.DOMAIN.edge_type(name)
        if e is None:
            return f"no edge type {name}"
        if e.name != str(iri(term)):
            return f"edge type {name} is declared by {e.name}, not {term}"
    elif kind == "value":
        members = {
            m
            for rt in entry.DOMAIN.record_types.values()
            if (f := rt.field(name))
            for m in f.value_set or ()
        }
        if not members:
            return f"no value set on field {name}"
        if r["kind"] in ("class", "individual") and str(iri(term)) not in members:
            # a class may name the whole set: its members are its instances or its subclasses
            core = Graph().parse(CORE)
            below = {str(s) for s in core.subjects(RDF.type, iri(term))}
            below |= {str(s) for s in core.subjects(RDFS.subClassOf, iri(term))}
            if r["kind"] != "class" or members != below:
                return f"{term} is neither a member of the value set of {name} nor the set"
    elif kind == "rule":
        if name not in entry.REGISTRY.rules:
            return f"no rule {name}"
    elif kind == "tier":
        if name not in entry.TIERS:
            return f"no tier {name}"
    elif kind == "meta":
        if name not in ("name", "version") or not getattr(entry, name.upper()):
            return f"no {name}"
    elif kind == "difference":
        if name not in declared_ids(MD, "AD"):
            return f"no difference {name}"
    else:
        return f"unknown kind of id {kind}"
    return None


def test_every_id_in_the_entry_column_exists_and_means_its_term(table):
    for term, r in table.items():
        if r["status"] == "not carried" and r["kind"] != "difference":
            continue
        tokens = r["entry"].split()
        assert tokens and tokens != ["-"], term
        for token in tokens:
            assert _resolve(token, term, r) is None, (term, token, _resolve(token, term, r))


def test_role_classes_are_mapped_to_members_of_the_role_value_set(table):
    roles = {m for m in entry.DOMAIN.record_type("characterization").field("assignsRole").value_set}
    for term in (
        "ant:Mediator",
        "ant:Intermediary",
        "ant:Spokesperson",
        "ant:ObligatoryPassagePoint",
    ):
        assert table[term]["status"] == "mapped" and "value:assignsRole" in table[term]["entry"]
        assert str(iri(term)) in roles


def test_every_carried_class_row_names_its_type(table):
    for key, cls in entry.CLASS_OF.items():
        assert f"type:{key}" in table[curie(cls)]["entry"].split(), key


def test_every_carried_shape_row_names_the_rule_it_states(table):
    from byoo.domain import CONFORM

    for shape, rule in entry.SHAPES.subject_objects(CONFORM.rule):
        assert table[curie(shape)]["entry"] == f"rule:{rule}", shape


def test_the_note_explains_the_table():
    text = MD.read_text(encoding="utf-8")
    assert "alignment.tsv" in text
    assert table_ids(text, "AD") == declared_ids(MD, "AD")
