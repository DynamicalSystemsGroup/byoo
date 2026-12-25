"""R-4: the base refuses a proposed action whose declaration is not met, with a typed refusal.

A required attachment missing, an attachment the action does not declare, one declared as none, and a
person-only attachment supplied by a role that is not a person are each `DECLARATION_UNMET` (PC-32); an
attestation supplied by a machine role is `MACHINE_DECIDES_PERSON` (PC-10, PC-21, PC-26); an optional
attachment may be absent. Attachments are checked when an action lands, so a trial lists the required ones
not yet supplied (`pending_attachments`). Also the two other ways a declaration is not met: a record type
written that it does not list (PC-13) and a trial of an action that does not support plan mode (PC-30).
"""

import uuid

import pytest

from byoo.process import (
    Action,
    Attachment,
    Attribution,
    Effect,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
    check_attachments,
    check_trial_supported,
    check_writes,
    pending_attachments,
)

R, O, N = Attribution.REQUIRED, Attribution.OPTIONAL, Attribution.NONE

ONTOLOGY = ProcessOntology(
    roles=(Role("R1", RoleKind.PERSON), Role("M1", RoleKind.MACHINE)),
    actions=(
        Action(
            "a1",
            Effect.RECORD,
            writes=("T1",),
            attachments=(
                Attachment("req", R, lands=True),
                Attachment("opt", O, lands=True),
                Attachment("pers", O, person_only=True),
                Attachment("sig", O, lands=True, person_only=True, attests=True),
                Attachment("off", N),
            ),
        ),
        Action("a2", Effect.READ),
    ),
)
OK = {"req": "x"}


def check(supplied, role="R1", action="a1"):
    return check_attachments(ONTOLOGY, action, supplied, role)


def unmet(got, cause, name=None):
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET, got
    assert got.cause == cause
    assert got.found and got.where and got.required
    if name:
        assert name in got.found
    return got


def test_the_tenth_kind_is_named_declaration_unmet():
    assert RefusalKind.DECLARATION_UNMET.value == "declaration-unmet"
    assert len(RefusalKind) == 10


def test_a_declaration_that_is_met_is_accepted():
    assert check(OK) is None
    assert check({**OK, "opt": "y", "pers": "z", "sig": "s"}) is None


def test_a_required_attachment_missing_is_refused_naming_it():
    got = unmet(check({}), "attachment-missing", "req")
    assert "req" in got.required and "a1" in got.where and got.detail == "req"
    unmet(check({"opt": "y"}), "attachment-missing", "req")


def test_a_value_of_none_is_not_a_supply():
    unmet(check({"req": None}), "attachment-missing", "req")


def test_an_optional_attachment_may_be_absent():
    assert check(OK) is None
    assert pending_attachments(ONTOLOGY.action("a1"), OK) == ()


def test_an_attachment_the_action_does_not_declare_is_refused_not_kept():
    got = unmet(check({**OK, "extra": "y"}), "attachment-undeclared", "extra")
    assert "req" in got.required
    unmet(check({**OK, "actor": "me"}), "attachment-undeclared", "actor")
    unmet(check({"req": "x"}, action="a2"), "attachment-undeclared", "req")


def test_an_attachment_declared_none_that_is_supplied_is_refused():
    unmet(check({**OK, "off": "y"}), "attachment-not-allowed", "off")


def test_a_person_only_attachment_supplied_by_a_machine_is_refused_with_the_right_kind():
    got = unmet(check({**OK, "pers": "z"}, role="M1"), "attachment-person-only", "pers")
    assert got.kind is not RefusalKind.MACHINE_DECIDES_PERSON
    assert check({**OK, "pers": "z"}, role="R1") is None


def test_an_attestation_supplied_by_a_machine_keeps_the_kind_of_pc10_and_pc21():
    got = check({**OK, "sig": "s"}, role="M1")
    assert isinstance(got, Refusal) and got.kind is RefusalKind.MACHINE_DECIDES_PERSON
    assert "sig" in got.found and "M1" in got.found and got.where and got.required
    assert check({**OK, "sig": "s"}, role="R1") is None


@pytest.mark.parametrize("role", [None, "nobody"])
def test_a_role_that_is_not_a_declared_person_does_not_supply_a_person_only_attachment(role):
    unmet(check({**OK, "pers": "z"}, role=role), "attachment-person-only", "pers")
    unmet(check({**OK, "sig": "s"}, role=role), "attachment-person-only", "sig")


def test_an_attestation_is_person_only_whatever_its_declaration_says():
    """PC-32: the generic rule holds even where assembly would have refused the declaration (RR-77)."""
    loose = Attachment("sig", O, person_only=False, attests=True)
    onto = ProcessOntology(
        roles=ONTOLOGY.roles, actions=(Action("a1", Effect.RECORD, attachments=(loose,)),)
    )
    got = check_attachments(onto, "a1", {"sig": "s"}, "M1")
    assert isinstance(got, Refusal) and got.kind is RefusalKind.MACHINE_DECIDES_PERSON


def test_the_first_refusal_is_undeclared_then_supplied_then_missing():
    both = check({"extra": "y", "off": "y"})
    unmet(both, "attachment-undeclared")
    unmet(
        check({"off": "y"}), "attachment-not-allowed"
    )  # the supplied one before the missing `req`
    unmet(check({"pers": "z"}, role="M1"), "attachment-person-only")


def test_the_content_of_an_attachment_is_never_read():
    assert check({"req": ""}) is None
    assert check({"req": {"any": ["thing"]}}) is None


def test_pending_attachments_lists_the_required_ones_not_yet_supplied_in_order():
    twice = Action(
        "a3",
        Effect.RECORD,
        attachments=(Attachment("p", R), Attachment("q", O), Attachment("r", R)),
    )
    assert pending_attachments(twice, {}) == ("p", "r")
    assert pending_attachments(twice, {"r": 1}) == ("p",)
    assert pending_attachments(twice, {"p": 1, "r": 1}) == ()


def test_a_name_the_base_has_never_seen_is_enforced():
    """Mission R-5: the base holds no attachment name, so a name made up now is checked like any other."""
    name = f"att-{uuid.uuid4().hex[:12]}"
    onto = ProcessOntology(
        roles=ONTOLOGY.roles,
        actions=(Action("a", Effect.RECORD, attachments=(Attachment(name, R),)),),
    )
    unmet(check_attachments(onto, "a", {}, "R1"), "attachment-missing", name)
    assert check_attachments(onto, "a", {name: "x"}, "R1") is None
    unmet(check_attachments(onto, "a", {name: "x", "z": 1}, "R1"), "attachment-undeclared", "z")


def test_an_undeclared_action_is_a_key_error_not_a_pass():
    with pytest.raises(KeyError):
        check({}, action="nope")


# ---- the other declarations a landing is checked against ----


def test_a_record_type_the_declaration_does_not_list_is_refused():
    assert check_writes(ONTOLOGY, "a1", ["T1"]) is None
    assert check_writes(ONTOLOGY, "a1", []) is None
    got = unmet(check_writes(ONTOLOGY, "a1", ["T1", "T9"]), "write-undeclared", "T9")
    assert "T1" in got.required and got.detail == "T9"
    unmet(check_writes(ONTOLOGY, "a2", ["T1"]), "write-undeclared", "T1")  # a reader lists none


def test_a_trial_of_an_action_that_does_not_support_it_is_refused():
    onto = ProcessOntology(
        roles=ONTOLOGY.roles,
        actions=(Action("a", Effect.RECORD, supports_trial=True), Action("b", Effect.RECORD)),
    )
    assert check_trial_supported(onto, "a") is None
    unmet(check_trial_supported(onto, "b"), "trial-unsupported", "b")
