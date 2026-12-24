"""WP6b-2 R-8, R-9 (B4): the pairing `agentic-glossary` is installed by name and assembles, and its sign-off
coupling lives on the pairing and acts through the base's generic mechanism.

`byoo-surface` resolves the name through its one resolver (`discover.resolve`) from the distribution's own
entry-point declaration, and installs the bundle through its one registry, with no file of the surface naming the
pairing. The sign-off coupling is a declaration on the pairing (`PairDeclaration.couplings`), graded by the base's
evaluator (`ConcreteTool.evaluator()`) in the step's judgement: on the glossary entry's worked data, an agent who
makes a draft face explicit with no person's attestation is refused by the coupling, and the chief engineer's
acceptance of the face, carrying his attestation, lands it explicit. Without the coupling the same acceptance is
refused, so it is the coupling that admits it.
"""

from __future__ import annotations

import dataclasses
from pathlib import Path

from agentic_entry import process as agentic
from byoo_registry import pairing
from byoo_surface.layer import discover
from byoo_surface.layer.registry import Registry
from glossary_entry import domain as glossary
from glossary_entry import worked

from byoo.assembly import Pairing, assemble, check
from byoo.step import (
    COUPLING_CONSTRAINT,
    InMemoryTrialPort,
    Landing,
    Request,
    StateSpaceRefusal,
)

ROOT = Path(__file__).resolve().parents[2]
NAME = "agentic-glossary"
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
    assert [(c.constraint, c.status_type) for c in couplings] == [("GLO-SIGNOFF", FACE)]
    tool = assemble(pairing.PAIRING)
    assert tool.pairing_version.process.version == agentic.VERSION
    assert tool.pairing_version.domain.version == glossary.VERSION


def test_the_seed_is_the_worked_data_and_judged_has_only_its_planted_findings():
    copy = pairing.seed()
    assert set(copy.records) == {r.id for r in glossary.records(worked.graph())}
    found = {(f.id, f.record, f.tier) for f in pairing.findings(copy)}
    assert found == set(worked.planted())


def _step(given: Pairing):
    copy = pairing.seed()
    port = InMemoryTrialPort("", copy.records)
    step = assemble(given).step(port, pairing.OPERATIONS, judge=pairing.judge(given))
    face = next(
        n for n, r in sorted(port.records.items()) if r["type"] == FACE and r["status"] == "draft"
    )
    return step, port, face


def _accepting(face: str, attestation: str | None) -> Request:
    attached = {} if attestation is None else {agentic.ACCEPTANCE: attestation}
    return Request(
        "accept",
        "chief",
        agentic.CHIEF_ENGINEER,
        attached,
        {"record": face, "to": agentic.ACCEPTED},
    )


def test_an_explicit_face_with_no_person_s_attestation_is_refused_by_the_coupling():
    step, port, face = _step(pairing.PAIRING)
    before = dict(port.records[face])
    made = Request(
        "revise_entry",
        "ace-1",
        agentic.ACE,
        CARRIED,
        {"record": face, "fields": {"provenance": "explicit"}},
    )
    got = step.land(made)
    assert isinstance(got, StateSpaceRefusal), got
    assert [(f.kind, f.coupling, f.status, f.record) for f in got.findings] == [
        (COUPLING_CONSTRAINT, "SIGNOFF-BY-ATTESTATION", agentic.DRAFT, face)
    ]
    unattested = step.land(_accepting(face, None))
    assert not isinstance(unattested, Landing), unattested
    assert port.records[face] == before


def test_an_explicit_face_with_the_person_s_attestation_is_accepted_through_the_coupling():
    step, port, face = _step(pairing.PAIRING)
    got = step.land(_accepting(face, "I sign this definition off"))
    assert isinstance(got, Landing), got
    assert port.records[face]["provenance"] == "explicit"
    assert port.records[face]["status"] == agentic.ACCEPTED
    (signed,) = got.process_records
    assert (signed.name, signed.attests, signed.actor) == (agentic.ACCEPTANCE, True, "chief")


def test_without_the_coupling_the_same_acceptance_is_refused():
    pair = dataclasses.replace(pairing.PAIRING.pair, couplings=())
    step, _, face = _step(dataclasses.replace(pairing.PAIRING, pair=pair))
    got = step.land(_accepting(face, "I sign this definition off"))
    assert isinstance(got, StateSpaceRefusal), got
    assert {f.id for f in got.findings} == {"GLO-SIGNOFF"}
