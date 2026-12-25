"""WP6b-2 R-8, R-9 (B4): the pairing `agentic-glossary` is installed by name and assembles, and its sign-off
coupling lives on the pairing and holds the human checkpoint through the base's generic mechanism.

`byoo-surface` resolves the name through its one resolver (`discover.resolve`) from the distribution's own
entry-point declaration, and installs the bundle through its one registry, with no file of the surface naming the
pairing. The sign-off coupling is the pairing's: a face that is explicit, or carries `signedOffBy` or
`signedOffAt`, while its status is below `accepted` is a hard finding of the pairing's judgement, which the base
refuses as outside the state space (DC-16); from `accepted`, `GLO-SIGNOFF` holds as the glossary states it (a
threshold the base's evaluator grades). On the glossary entry's worked data an agent who writes any of the three
fields on a draft face, by a new entry or a revision, is refused; an accepted face is not revised at all (the
agentic process's lock); and the chief engineer's acceptance, carrying his attestation, lands the status and the
sign-off fields in one step. The refusal kinds are the base's names for them, written here.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from agentic_entry import process as agentic
from byoo_registry import pairing
from byoo_surface.layer import discover
from byoo_surface.layer.registry import Registry
from glossary_entry import domain as glossary
from glossary_entry import worked
from rdflib import Graph, Literal
from rdflib.namespace import SH

from byoo.assembly import Pairing, assemble, check
from byoo.step import COUPLING_CONSTRAINT, InMemoryTrialPort, Landing, Request, TrialCopy

ROOT = Path(__file__).resolve().parents[2]
NAME = "agentic-glossary"
OUTSIDE = "not-in-state-space"
"""The base's kind of a refusal on the domain side's behalf (DC-16)."""
LOCKED = "not-admissible"
"""The base's kind of a refusal by an admissibility entry (PC-14)."""
SIGNED = {"provenance": "explicit", "signedOffBy": "a person", "signedOffAt": "2026-12-24"}
FACE = "canonical-definition"
CARRIED = {agentic.JUSTIFICATION: "the face closes", agentic.LOG_ENTRY: "made explicit"}


def test_byoo_surface_resolves_the_pairing_by_name_and_installs_it_with_no_surface_file_naming_it():
    assert discover.resolve(NAME) is pairing.BUNDLE
    (entry,) = Registry.load([NAME]).entries()
    assert (entry.name, entry.accepted) == (NAME, True), (entry.outcome, entry.problems)
    surface = ROOT / "packages" / "byoo-surface"
    for path in surface.rglob("*"):
        if path.is_file() and path.suffix in (".py", ".toml", ".md"):
            text = path.read_text(encoding="utf-8")
            assert NAME not in text and "byoo_registry.pairing" not in text, path


def test_the_pairing_assembles_with_its_name_map_and_one_coupling_on_the_pairing():
    outcome = check(pairing.PAIRING)
    assert outcome.accepted, str(outcome)
    assert isinstance(pairing.PAIRING, Pairing)
    assert pairing.PAIRING.process.status_schemes[0].record_types == tuple(
        t.key for t in glossary.declaration().types
    )
    tiers = pairing.PAIRING.pair.names.tiers
    assert set(tiers.values()) == set(glossary.TIERS)
    couplings = pairing.PAIRING.pair.couplings
    assert [(c.kind, c.constraint, c.status_type, c.threshold) for c in couplings] == [
        ("threshold", "GLO-SIGNOFF", FACE, agentic.ACCEPTED)
    ]
    tool = assemble(pairing.PAIRING)
    assert tool.pairing_version.process.version == agentic.VERSION
    assert tool.pairing_version.domain.version == glossary.VERSION


def test_the_seed_is_the_worked_data_and_judged_has_only_its_planted_findings():
    copy = pairing.seed()
    assert set(copy.records) == {r.id for r in glossary.records(worked.graph())}
    found = {(f.id, f.record, f.tier) for f in pairing.findings(copy)}
    assert found == set(worked.planted())


def _step():
    copy = pairing.seed()
    port = InMemoryTrialPort("", copy.records)
    step = assemble(pairing.PAIRING).step(port, pairing.OPERATIONS, judge=pairing.judge())
    face = next(
        n for n, r in sorted(port.records.items()) if r["type"] == FACE and r["status"] == "draft"
    )
    return step, port, face


def _accepting(face: str, attestation: str | None = "I sign this definition off", **by) -> Request:
    attached = {} if attestation is None else {agentic.ACCEPTANCE: attestation}
    params = {"record": face, "to": agentic.ACCEPTED, **by}
    return Request("accept", "chief", agentic.CHIEF_ENGINEER, attached, params)


def _kind(got) -> str | None:
    kind = getattr(got, "kind", None)
    return None if kind is None else str(kind.value)


@pytest.mark.parametrize(
    "fields",
    [{k: v} for k, v in SIGNED.items()] + [SIGNED],
    ids=[*SIGNED, "all-three"],
)
def test_an_agent_writing_a_sign_off_on_a_draft_face_is_refused_as_outside_the_state_space(fields):
    step, port, face = _step()
    before = dict(port.records[face])
    made = Request(
        "revise_entry", "ace-1", agentic.ACE, CARRIED, {"record": face, "fields": fields}
    )
    got = step.land(made)
    assert _kind(got) == OUTSIDE, got
    assert port.records[face] == before


def test_an_agent_adding_a_signed_face_is_refused_and_the_finding_names_the_coupling():
    step, port, face = _step()
    record = {k: v for k, v in port.records[face].items() if k not in ("type", "status")}
    params = {"record": face + "-again", "type": FACE, "fields": {**record, **SIGNED}}
    got = step.land(Request("add_entry", "ace-1", agentic.ACE, CARRIED, params))
    assert _kind(got) == OUTSIDE, got
    found = [(f.kind, f.status, f.record) for f in got.findings if f.coupling]
    assert found and set(found) == {(COUPLING_CONSTRAINT, agentic.DRAFT, face + "-again")}
    assert face + "-again" not in port.records


def test_an_unattested_acceptance_is_refused():
    step, port, face = _step()
    got = step.land(_accepting(face, None, by="chief", at="2026-12-24"))
    assert not isinstance(got, Landing), got
    assert port.records[face]["status"] == agentic.DRAFT


def test_a_person_s_acceptance_lands_the_status_and_the_sign_off_in_one_step():
    step, port, face = _step()
    got = step.land(_accepting(face, by="chief", at="2026-12-24"))
    assert isinstance(got, Landing), got
    held = port.records[face]
    assert (held["status"], held["provenance"]) == (agentic.ACCEPTED, "explicit")
    assert (held.get("signedOffBy"), held.get("signedOffAt")) == ("chief", "2026-12-24")
    (signed,) = got.process_records
    assert (signed.name, signed.attests, signed.actor) == (agentic.ACCEPTANCE, True, "chief")
    assert not [f for f in pairing.findings(TrialCopy("", port.records)) if f.record == face]


def test_an_acceptance_without_the_sign_off_is_refused_by_the_glossary_s_rule_from_accepted():
    step, port, face = _step()
    got = step.land(_accepting(face))
    assert _kind(got) == OUTSIDE, got
    # graded by the threshold law at `accepted`: the base names the finding by its law, with the rule's message
    assert {(f.kind, f.status) for f in got.findings} == {(COUPLING_CONSTRAINT, agentic.ACCEPTED)}
    assert all("signedOffBy and signedOffAt" in f.message for f in got.findings), got.findings
    assert port.records[face]["status"] == agentic.DRAFT


@pytest.mark.parametrize("fields", [{"signedOffBy": "someone else"}, {"signedOffAt": "2027-01-01"}])
def test_an_agent_re_signing_an_accepted_face_is_refused_and_the_face_stays_accepted(fields):
    step, port, face = _step()
    assert isinstance(step.land(_accepting(face, by="chief", at="2026-12-24")), Landing)
    held = dict(port.records[face])
    made = Request(
        "revise_entry", "ace-1", agentic.ACE, CARRIED, {"record": face, "fields": fields}
    )
    got = step.land(made)
    assert _kind(got) == LOCKED, got
    assert port.records[face] == held


LIMIT = "the sign-off names are the accepting person's word, not checked against the attestation."
"""The named limit (ACE, B4 round 3): neither an operation nor the judge is handed the step's attestation."""


def test_the_sign_off_names_are_the_accepting_person_s_word_as_the_registry_says():
    step, port, face = _step()
    got = step.land(_accepting(face, by="someone else", at="2001-01-01"))
    assert isinstance(got, Landing), got
    (signed,) = got.process_records
    assert signed.actor == "chief"
    held = port.records[face]
    assert (held.get("signedOffBy"), held.get("signedOffAt")) == ("someone else", "2001-01-01")
    record = " ".join(
        (ROOT / "docs" / "registry" / "registry.md").read_text(encoding="utf-8").split()
    )
    assert LIMIT in record


# ---- a field the glossary declares single-valued holds one text, never a list --------------------------------

SINGLE_VALUED = "SINGLE-VALUED"
"""The finding of a single-valued field holding a list, as `registry.md` names it."""
UNATTESTED = "SIGNOFF-ONLY-BY-ACCEPTANCE"
"""The sign-off coupling's finding below `accepted`, as `registry.md` names it."""


def _single_valued() -> set[str]:
    """The field keys whose predicate the published shapes declare `sh:maxCount 1`, read from the schema itself."""
    shapes = Graph().parse(glossary.PUBLISHED_SHAPES)
    one = {
        shapes.value(prop, SH.path)
        for prop in shapes.objects(None, SH.property)
        if shapes.value(prop, SH.maxCount) is not None and int(shapes.value(prop, SH.maxCount)) == 1
    }
    return {key for key, p in glossary.FIELD_PREDICATES.items() if p in one}


def test_the_schema_declares_the_sign_off_fields_single_valued_and_registry_names_the_finding():
    assert set(SIGNED) <= _single_valued()
    assert "boundedBy" not in _single_valued()
    record = (ROOT / "docs" / "registry" / "registry.md").read_text(encoding="utf-8")
    assert f"`{SINGLE_VALUED}`" in record


def _listed_fields(fields):
    return {k: [v] for k, v in fields.items()}


@pytest.mark.parametrize("key", list(SIGNED))
@pytest.mark.parametrize("action", ["revise_entry", "add_entry"])
def test_an_agent_writing_a_sign_off_field_as_a_one_element_list_on_a_draft_face_is_refused(
    key, action
):
    step, port, face = _step()
    before = dict(port.records)
    fields = _listed_fields({key: SIGNED[key]})
    if action == "add_entry":
        record = {k: v for k, v in port.records[face].items() if k not in ("type", "status", key)}
        made = {"record": face + "-again", "type": FACE, "fields": {**record, **fields}}
        named = face + "-again"
    else:
        made, named = {"record": face, "fields": fields}, face
    got = step.land(Request(action, "ace-1", agentic.ACE, CARRIED, made))
    assert _kind(got) == OUTSIDE, got
    found = {(f.id, f.record, f.place) for f in got.findings}
    assert (SINGLE_VALUED, named, key) in found, found
    assert (UNATTESTED, named) in {(i, r) for i, r, _ in found}, found
    assert port.records == before


def _draft_holding(records, key):
    """A draft record whose type declares `key`, by name, from the glossary's declaration."""
    types = {t.key for t in glossary.declaration().types if key in {f.key for f in t.fields}}
    return next(
        n for n, r in sorted(records.items()) if r["type"] in types and r["status"] == "draft"
    )


@pytest.mark.parametrize("key", sorted(_single_valued()))
def test_an_agent_writing_any_single_valued_field_as_a_list_is_refused_though_its_graph_is_the_same(
    key,
):
    step, port, _ = _step()
    name = _draft_holding(port.records, key)
    before = dict(port.records)
    value = port.records[name].get(key, "a text")
    made = {"record": name, "fields": {key: [value]}}
    got = step.land(Request("revise_entry", "ace-1", agentic.ACE, CARRIED, made))
    assert _kind(got) == OUTSIDE, got
    assert (SINGLE_VALUED, name, key) in {(f.id, f.record, f.place) for f in got.findings}
    assert port.records == before


def test_a_list_holding_explicit_planted_on_a_draft_face_is_found_unattested():
    copy = pairing.seed()
    face = next(
        n for n, r in sorted(copy.records.items()) if r["type"] == FACE and r["status"] == "draft"
    )
    copy.records[face] = {**copy.records[face], "provenance": ["explicit"]}
    found = {(f.id, f.record, f.place, f.sense) for f in pairing.unattested(copy)}
    assert (UNATTESTED, face, "provenance", "hard") in found, found


def test_the_seed_reads_a_face_s_provenance_as_its_members(monkeypatch):
    graph = worked.graph()
    (face,) = {
        s
        for s, o in graph.subject_objects(glossary.FIELD_PREDICATES["provenance"])
        if str(o) == "explicit"
    }
    graph.add((face, glossary.FIELD_PREDICATES["provenance"], Literal("inferred")))
    monkeypatch.setattr(pairing.worked, "graph", lambda: graph)
    assert pairing.seed().records[str(face)]["status"] == agentic.ACCEPTED


def test_the_checkpoint_is_read_through_the_name_map_so_a_second_pairing_reuses_it():
    # the face signed at `accepted`; a hard finding is the glossary's problem, the agentic process's block
    point = pairing.CHECKPOINT
    assert (point.face, point.threshold, point.tier) == (FACE, agentic.ACCEPTED, "block")
    assert set(SIGNED) <= point.single == _single_valued()
