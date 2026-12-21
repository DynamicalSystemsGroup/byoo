"""WP5f R-6 (PC-26, PC-27): a landed signature is a process record, appended and never edited.

A signature is the attachment of kind attestation. Landed, it is a process record with the identity, the
role, the time, what it attests and, when given, the guidance version. The port refuses an edit (the
in-memory port's records are frozen; the records store has no call that edits, and a file rewritten with
other bytes is refused). A machine role never supplies one. Where the records store is the port, the
signature is a `SignOff` record with a `Participation` (WP5d's kinds).
"""

import dataclasses
import json

import pytest
from step_kit import ONTOLOGY, OPERATIONS, SEED, T0, book, fingerprint, fixed_clock, make, req

from byoo.process import Refusal, RefusalKind
from byoo.records import Declaration, RecordStore, StoreError
from byoo.records.kinds import Record
from byoo.step import STEP_KINDS, Landing, RecordsTrialPort, Request, Step

STAMP = "I attest the shelf as it now stands"


def signed(actor="Kim", role="keeper", version=None, **attachments):
    return Request(
        "signed",
        actor,
        role,
        {"stamp": STAMP, **attachments},
        {"books": {"b3": book("Three")}},
        guidance_version=version,
    )


def test_a_landed_signature_carries_identity_role_time_what_it_attests_and_the_version():
    step, _ = make()
    assert isinstance(step.land(signed(version="guide-7")), Landing)
    (sig,) = step.process_records()
    assert (sig.name, sig.content, sig.action) == ("stamp", STAMP, "signed")
    assert (sig.actor, sig.role, sig.at) == ("Kim", "keeper", T0.isoformat())
    assert sig.attests and "signed" in sig.over and "b3" in sig.over
    assert sig.guidance_version == "guide-7"


def test_the_guidance_version_is_optional():
    step, _ = make()
    step.land(signed())
    assert step.process_records()[0].guidance_version is None


def test_a_machine_role_never_supplies_a_signature():
    step, port = make()
    before = fingerprint(step, port)
    got = step.land(signed(actor="bot", role="helper"))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.MACHINE_DECIDES_PERSON
    assert fingerprint(step, port) == before


def test_a_signature_with_no_identity_is_refused():
    step, port = make()
    before = fingerprint(step, port)
    got = step.land(signed(actor=None))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.ACTOR_MISSING
    assert fingerprint(step, port) == before


def test_the_in_memory_port_refuses_an_edit_of_a_landed_signature():
    step, _ = make()
    step.land(signed())
    (sig,) = step.process_records()
    with pytest.raises(dataclasses.FrozenInstanceError):
        sig.content = "something else"
    assert isinstance(step.process_records(), tuple)
    assert step.process_records()[0].content == STAMP


def records_step(tmp_path):
    store = RecordStore(tmp_path / "records", Declaration(kinds=STEP_KINDS))
    port = RecordsTrialPort(store, stage="", records=json.loads(json.dumps(SEED)))
    return Step(ONTOLOGY, port, operations=OPERATIONS, clock=fixed_clock), port


def test_in_the_records_store_a_signature_is_a_sign_off_with_a_participation(tmp_path):
    step, port = records_step(tmp_path)
    assert isinstance(step.land(signed(version="guide-7")), Landing)
    held = port.store.records()
    (off,) = [r for r in held if r.kind == "SignOff"]
    (part,) = [r for r in held if r.kind == "Participation"]
    assert part["signoff"] == off.id and part["who"] == "Kim" and part["role"] == "keeper"
    assert off["by"] == "Kim" and off["role"] == "keeper" and off["at"] == T0.isoformat()
    assert off["note"] == STAMP and off["version"] == "guide-7" and "b3" in off["over"]
    (sig,) = step.process_records()
    assert (sig.name, sig.content, sig.action, sig.actor, sig.role) == (
        "stamp",
        STAMP,
        "signed",
        "Kim",
        "keeper",
    )
    assert sig.attests and sig.guidance_version == "guide-7"


def test_the_records_store_refuses_an_edit_of_a_landed_signature(tmp_path):
    step, port = records_step(tmp_path)
    step.land(signed())
    (off,) = [r for r in port.store.records() if r.kind == "SignOff"]
    edited = Record("SignOff", {**off.fields, "note": "something else"})
    path = port.store.directory / f"{off.id}.ttl"
    assert not hasattr(port.store, "edit") and not hasattr(port.store, "remove")
    from byoo.records import to_turtle

    path.write_text(to_turtle(edited, STEP_KINDS), encoding="utf-8")
    with pytest.raises(StoreError):
        port.store.records()
