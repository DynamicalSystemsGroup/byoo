"""WP6b-2 R-6 (B2): every element of the published schema is listed in `docs/glossary/alignment.md` as carried,
mapped or not carried with a reason, and an unlisted element fails.

The elements are read from the published copy: each subject of `ontology.ttl` named by an IRI, each named shape of
`shapes.ttl`, each of a shape's property shapes (named `<shape> / <path>`) and each of its SPARQL constraints
(named `<shape> sparql`). A carried element names what it became (a record type, a field or a rule) and that
name is checked against the entry. The copy is byte for byte the source the note states, and the conformed shapes
are the published shapes with only a `conform:rule` added to each carried shape.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pytest
from glossary_entry import domain as entry
from rdflib import Graph, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import RDF, SH

from byoo.domain import CONFORM

ROOT = Path(__file__).resolve().parents[2]
ALIGNMENT = ROOT / "docs" / "glossary" / "alignment.md"
STATUSES = ("carried", "mapped", "not carried")
PREFIXES = {
    "https://example.org/glossary/shape#": "glossarys:",
    "https://example.org/glossary#": "glossary:",
    "https://w3id.org/kc/shape#": "kcs:",
    "https://w3id.org/kc#": "kc:",
}


def rows(section: str) -> dict[str, list[str]]:
    """The rows of the table under `## <section>` in the alignment: first cell (no backticks) -> the others."""
    out: dict[str, list[str]] = {}
    inside = False
    for line in ALIGNMENT.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            inside = line[3:].strip() == section
        elif inside and line.startswith("| ") and not line.startswith("| ---"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells[0].startswith("`"):
                out[cells[0].strip("`")] = cells[1:]
    return out


def name(term) -> str:
    text = str(term)
    for long, short in PREFIXES.items():
        if text.startswith(long):
            return short + text.removeprefix(long)
    return f"<{text}>"


def elements(ontology: Graph, shapes: Graph) -> set[str]:
    """Every element of the published schema, by the name the alignment lists it under."""
    out = {name(s) for s in ontology.subjects() if isinstance(s, URIRef)}
    for shape in shapes.subjects(RDF.type, SH.NodeShape):
        out.add(name(shape))
        for prop in shapes.objects(shape, SH.property):
            out.add(f"{name(shape)} / {name(shapes.value(prop, SH.path))}")
        if (shape, SH.sparql, None) in shapes:
            out.add(f"{name(shape)} sparql")
    return out


def unlisted(listed: dict[str, list[str]]) -> tuple[set[str], set[str]]:
    """(elements of the published schema not listed, rows that name no element of it)."""
    published = elements(
        Graph().parse(entry.PUBLISHED_ONTOLOGY), Graph().parse(entry.PUBLISHED_SHAPES)
    )
    return published - set(listed), set(listed) - published


SCHEMA = rows("The published schema")


def test_every_element_of_the_published_schema_is_listed_and_every_row_is_one():
    assert unlisted(SCHEMA) == (set(), set())


def test_an_element_left_out_of_the_alignment_fails():
    for left_out in (
        "glossary:signedOffBy",
        "kcs:FaceShape sparql",
        "glossarys:sourceShape / glossary:url",
    ):
        assert unlisted({k: v for k, v in SCHEMA.items() if k != left_out})[0] == {left_out}


@pytest.mark.parametrize("element", sorted(SCHEMA))
def test_each_row_states_carried_mapped_or_not_carried_with_what_it_became_or_why(element):
    status, became, reason = SCHEMA[element]
    assert status in STATUSES, element
    assert became.strip() if status != "not carried" else True, element
    assert reason.strip() if status != "carried" else True, element


def _became(status: str) -> dict[str, str]:
    return {e: cells[1].strip("`") for e, cells in SCHEMA.items() if cells[0] == status}


def test_each_carried_class_property_and_shape_names_what_the_entry_holds():
    carried = _became("carried")
    types = {name(c): k for k, c in entry.CLASS_OF.items()}
    fields = {name(p): k for k, p in entry.FIELD_PREDICATES.items()}
    shapes = {name(s): r for s, r in entry.SHAPE_RULES.items()}
    for element, held in carried.items():
        base = element.split(" ")[0]
        if base in shapes:
            assert held == shapes[base], element
        elif element in types:
            assert held == types[element], element
        else:
            assert held == fields.get(element), element
    assert set(types) | set(fields) | set(shapes) <= set(carried)


def test_each_mapped_element_names_the_rule_that_states_it():
    for element, held in _became("mapped").items():
        for h in held.split(", "):
            assert (
                h.strip("`") in entry.REGISTRY.rules or h.strip("`") in entry.DOMAIN.record_types
            ), element
    assert {name(s): r for s, r in entry.MAPPED.items()}.items() <= _became("mapped").items()


def test_the_copy_is_byte_for_byte_the_source_the_note_states():
    note = (entry.PUBLISHED_ONTOLOGY.parent / "SOURCE.md").read_text(encoding="utf-8")
    assert "5216ac9b7cad148fce3642a57a14a14eb20da0b9" in note
    for path in (entry.PUBLISHED_ONTOLOGY, entry.PUBLISHED_SHAPES):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert re.search(rf"`{digest}` \({path.stem}\)", note), path.name


def test_the_conformed_shapes_are_the_published_less_the_not_carried_with_only_rule_ids_added():
    published = Graph().parse(entry.PUBLISHED_SHAPES)
    for shape in published.subjects(RDF.type, SH.NodeShape):
        if SCHEMA[name(shape)][0] != "carried":
            for _, _, node in list(published.triples((shape, None, None))):
                published.remove((node, None, None))
            published.remove((shape, None, None))
    conformed = Graph()
    for t in entry.SHAPES:
        if t[1] != CONFORM.rule:
            conformed.add(t)
    assert isomorphic(conformed, published)
    stated = {s: str(r) for s, r in entry.SHAPES.subject_objects(CONFORM.rule)}
    assert stated == {s: r for s, r in entry.SHAPE_RULES.items()}
    assert entry.KCS.ComplexShape not in stated


def test_each_code_rule_row_states_its_status_and_a_not_carried_one_its_reason():
    code = rows("Rules held in kcg's code")
    assert code
    for citation, (held, status, reason) in code.items():
        assert status in ("carried", "not carried"), citation
        assert (held.strip("`") in entry.CODE_HELD) == (status == "carried"), citation
        assert reason.strip(), citation
