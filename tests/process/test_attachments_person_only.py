"""PC-21, PC-32: an attestation is supplied by a person role only, whatever its declaration says.

`check_attachments` treats an attachment declared `attests=True` as person-only even when `person_only` is
false. Such a declaration is refused at assembly (RR-77), so the ontology here is built directly and never
assembled: the check must hold on its own. A role that is not a declared person (none, or a role the
ontology does not declare) supplying it is refused; a declared person is not. (A declared machine role is
refused as `MACHINE_DECIDES_PERSON`, which other tests cover.) This kills the mutant that reads the
condition as `a.person_only` alone.
"""

import pytest

from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribution,
    Effect,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
    check_attachments,
)

SEAL = Attachment("seal", Attribution.REQUIRED, lands=True, person_only=False, attests=True)
ONTOLOGY = ProcessOntology(
    roles=(Role("member", RoleKind.PERSON), Role("robot", RoleKind.MACHINE)),
    actions=(Action("act", Effect.RECORD, attachments=(SEAL,)),),
    admissibility=(AdmissibilityEntry("act"),),
)


@pytest.mark.parametrize("role", [None, "stranger"])
def test_an_attestation_declared_without_person_only_is_refused_from_a_role_that_is_not_a_person(
    role,
):
    got = check_attachments(ONTOLOGY, "act", {"seal": "I attest"}, role)
    assert isinstance(got, Refusal), "an attestation supplied by a role that is not a person passed"
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert got.cause == "attachment-person-only" and got.detail == "seal"


def test_the_same_attestation_from_a_declared_person_passes():
    assert check_attachments(ONTOLOGY, "act", {"seal": "I attest"}, "member") is None


def test_from_a_machine_role_it_keeps_the_machine_kind():
    got = check_attachments(ONTOLOGY, "act", {"seal": "I attest"}, "robot")
    assert isinstance(got, Refusal) and got.kind is RefusalKind.MACHINE_DECIDES_PERSON
