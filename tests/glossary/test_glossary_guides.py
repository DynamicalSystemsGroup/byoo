"""WP6b-2 R-6 (B3): a template and guidance for each record a reviewer adds, and an interpretation tied to the
records it reads (DC-12; protocol section 9, the need of WP6b for SC-2.2 and SC-3.1, UC-12 (iv), UC-23).

**The records a reviewer adds** are every record type of the entry. The complex's own tool adds the three vertex
types and the three edge types by its operations (`src/kcg/ops.py`, `add_audience` to `add_definition`, at
5216ac9) and infers a canonical definition wherever a triangle closes; byoo infers nothing, so the reviewer adds
the face as well, and a person's sign-off makes it explicit. So the record types with a template and guidance are
the record types the entry declares, read from the domain the base loaded.

**A template** is the skeleton of a new record in the complex's own written form (Turtle, as the complex's tool
writes an element), with `${...}` places for what the reviewer supplies. Filled with any plain values, it is one
record of its type, and the rules that read only the record itself find nothing on it. **Guidance** is text for
authors and readers: it names, in backticks, every field of its type and every rule that judges a record of the
type, and names nothing in backticks that the entry does not declare for the type.

**An interpretation** is a record that a person's reading makes and that rests on other records: in the glossary,
an explicit canonical definition, the person's statement that an audience takes a source's definition of a term.
It rests on its three boundary edges (`interpretation.grounds`, the function the surface's marks part calls,
`byoo_surface.layer.registry.Marks.grounds`), and the guidance of its type says how to read it. Removing a ground
leaves it resting on a record the state no longer holds (orphaned); changing a ground (a definition's text) is a
change to one of the records it reads (drifted, which the surface reads from the store's history).
"""

from __future__ import annotations

import importlib
import re
from string import Template

import pytest
from glossary_entry import domain as entry
from rdflib import Graph, URIRef

from byoo.assembly.domain import check_domain
from byoo.domain import Registry
from byoo.domain.region import restrict_shapes

TYPES = tuple(sorted(entry.DOMAIN.record_types))
"""Every record type the entry declares: the records a reviewer adds."""
CODE = re.compile(r"`([^`\n]+)`")


def part(name: str):
    """A module of the entry, found (an assertion names a missing one)."""
    found = importlib.util.find_spec(f"glossary_entry.{name}")
    assert found is not None, f"glossary_entry.{name} is missing"
    return importlib.import_module(f"glossary_entry.{name}")


def filled(template: str) -> str:
    """The template with each of its places filled by a plain value of its own name."""
    places = Template(template).get_identifiers()
    return Template(template).substitute({p: f"x-{p}" for p in places})


def judging(key: str) -> set[str]:
    """The rules that judge a record of the type."""
    return {rid for rid, r in entry.REGISTRY.rules.items() if key in r.types}


def record_rules() -> Registry:
    """The rules that read only the record itself (locality record)."""
    rules = {rid: r for rid, r in entry.REGISTRY.rules.items() if r.locality == "record"}
    return Registry(rules, entry.REGISTRY.exceptions)


# ---- templates and guidance, one each for every record type


def test_each_record_a_reviewer_adds_has_a_template_and_guidance():
    guides = part("guides")
    assert len(TYPES) == len(entry.CLASS_OF)
    assert tuple(sorted(guides.TEMPLATES)) == TYPES
    assert tuple(sorted(guides.GUIDANCE)) == TYPES
    for key in TYPES:
        assert guides.TEMPLATES[key].strip(), key
        assert guides.GUIDANCE[key].strip(), key


def test_the_declaration_carries_them_and_check_2_accepts_it():
    guides = part("guides")
    decl = entry.declaration()
    assert dict(decl.templates) == dict(guides.TEMPLATES)
    assert dict(decl.guidance) == dict(guides.GUIDANCE)
    assert decl.templates and check_domain(decl) == ()


@pytest.mark.parametrize("key", TYPES)
def test_a_template_filled_is_one_record_of_its_type_that_its_own_rules_accept(key):
    template = part("guides").TEMPLATES.get(key, "")
    assert Template(template).get_identifiers(), f"the template of {key} has no place to fill"
    graph = Graph().parse(data=filled(template), format="turtle")
    records = entry.records(graph)
    assert [r.type for r in records] == [key]
    (record,) = records
    fields = {f.key for f in entry.DOMAIN.record_type(key).fields}
    assert set(record.values) <= fields
    assert "uri" in record.values
    own = record_rules()
    shapes = restrict_shapes(entry.SHAPES, set(own.rules))
    found = [f for f in entry.findings(graph, shapes=shapes, registry=own) if f.record == record.id]
    assert found == []


EDGES_AND_FACES = tuple(
    k for k in TYPES if any(f.key == "boundedBy" for f in entry.DOMAIN.record_type(k).fields)
)


@pytest.mark.parametrize("key", EDGES_AND_FACES)
def test_a_template_of_an_edge_or_a_face_names_one_boundary_place_for_each_type_it_joins(key):
    joined = entry.DOMAIN.record_type(key).field("boundedBy").target_types
    template = part("guides").TEMPLATES.get(key, "")
    graph = Graph().parse(data=filled(template), format="turtle") if template else Graph()
    held = [r.values.get("boundedBy") for r in entry.records(graph)]
    assert len(held) == 1, f"the template of {key} is not one record"
    values = held[0] if isinstance(held[0], tuple) else (held[0],)
    assert len(set(values)) == len(joined)


@pytest.mark.parametrize("key", TYPES)
def test_guidance_names_every_field_of_its_type_and_every_rule_that_judges_it(key):
    text = part("guides").GUIDANCE.get(key, "")
    named = set(CODE.findall(text))
    fields = {f.key for f in entry.DOMAIN.record_type(key).fields}
    assert fields <= named, sorted(fields - named)
    assert judging(key) <= named, sorted(judging(key) - named)


@pytest.mark.parametrize("key", TYPES)
def test_guidance_names_in_backticks_only_what_the_entry_declares_for_its_type(key):
    """Its fields and the fields of the records its boundary reaches, the record types, its value sets'
    members, the rules that judge it and its template's places."""
    guides = part("guides")
    text = guides.GUIDANCE.get(key, "")
    fields = entry.DOMAIN.record_type(key).fields
    members = {m for f in fields for m in (f.value_set or ())}
    places = {f"${{{p}}}" for p in Template(guides.TEMPLATES.get(key, "")).get_identifiers()}
    reached = {
        g.key for f in fields for t in f.target_types for g in entry.DOMAIN.record_type(t).fields
    }
    declared = {f.key for f in fields} | reached | set(TYPES) | members | judging(key) | places
    named = set(CODE.findall(text))
    assert named, f"the guidance of {key} names nothing"
    assert named <= declared, sorted(named - declared)


# ---- an interpretation tied to the records it reads


def state_records(graph: Graph) -> dict[str, dict]:
    """The records of a graph as a state holds them: by name, each its type and its values."""
    return {r.id: {"type": r.type, **r.values} for r in entry.records(graph)}


def worked_state() -> dict[str, dict]:
    return state_records(part("worked").graph())


def test_an_explicit_canonical_definition_is_an_interpretation_resting_on_its_boundary():
    grounds = part("interpretation").grounds
    state = worked_state()
    explicit = {
        n
        for n, r in state.items()
        if r["type"] == "canonical-definition" and r.get("provenance") == "explicit"
    }
    assert explicit, "the worked data holds no explicit canonical definition"
    resting = {n for n, r in state.items() if grounds(n, r) is not None}
    assert resting == explicit
    for name in explicit:
        held = state[name]["boundedBy"]
        assert set(grounds(name, state[name])) == set(held)
        joined = entry.DOMAIN.record_type("canonical-definition").field("boundedBy").target_types
        assert sorted(state[g]["type"] for g in held) == sorted(joined)


def test_an_interpretation_reads_only_its_type_provenance_and_boundary():
    grounds = part("interpretation").grounds
    state = worked_state()
    name, record = next(
        (n, r) for n, r in sorted(state.items()) if r.get("provenance") == "explicit"
    )
    bare = {k: record[k] for k in ("type", "provenance", "boundedBy")}
    assert grounds(name, bare) == grounds(name, record)
    changed = {**record, "signedOffAt": "another day", "uri": "elsewhere"}
    assert grounds(name, changed) == grounds(name, record)
    assert grounds(name, {**record, "provenance": "inferred"}) is None


def test_removing_a_ground_orphans_the_interpretation_and_changing_one_is_a_change_it_reads():
    grounds = part("interpretation").grounds
    worked = part("worked")
    state = worked_state()
    name = next(n for n, r in sorted(state.items()) if r.get("provenance") == "explicit")
    rests_on = grounds(name, state[name])
    assert rests_on and all(g in state for g in rests_on)
    definition = next(g for g in rests_on if state[g]["type"] == "definition")
    gone = worked.graph()
    gone.remove((URIRef(definition), None, None))
    after = state_records(gone)
    assert name in after
    assert [g for g in grounds(name, after[name]) if g not in after] == [definition]
    assert "definition_text" in state[definition]
