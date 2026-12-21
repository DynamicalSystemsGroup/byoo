"""R-2 (PC-13 extended, PC-32): what an action declares, as data, and that the existing declarations keep
their meaning; and SCAT's instance carrying its new declarations (R-17: its runtime does not read them)."""

import dataclasses
import re
from pathlib import Path

import pytest
from scat_tools.process import instance as scat

from byoo import process
from byoo.process import (
    ACTOR_ATTACHMENT,
    Action,
    Attachment,
    Attribution,
    Effect,
    Permissions,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
    assemble,
)

ROOT = Path(__file__).resolve().parents[2]


def test_an_action_declared_as_before_declares_nothing_new():
    """The three-field declaration means what it meant: no type written, no attachment, no plan mode."""
    a = Action("a", Effect.RECORD, Attribution.REQUIRED)
    assert (a.writes, a.attachments, a.supports_trial, a.trial_default) == ((), (), False, False)
    assert Action("b", Effect.READ).attribution is Attribution.NONE


def test_an_action_declares_its_types_attachments_and_plan_mode():
    att = Attachment("n", Attribution.OPTIONAL, lands=True, person_only=True, attests=True)
    a = Action(
        "a",
        Effect.RECORD,
        Attribution.OPTIONAL,
        writes=("T1", "T2"),
        attachments=(att,),
        supports_trial=True,
        trial_default=True,
    )
    assert a.writes == ("T1", "T2") and a.attachments == (att,)
    assert a.supports_trial and a.trial_default
    assert a.attachment("n") is att
    with pytest.raises(KeyError):
        a.attachment("m")
    with pytest.raises(dataclasses.FrozenInstanceError):
        a.writes = ()  # type: ignore[misc]


def test_an_attachment_is_a_name_a_requirement_and_three_flags():
    n = Attachment("n")
    assert n.requirement is Attribution.REQUIRED
    assert (n.lands, n.person_only, n.attests) == (False, False, False)
    assert Attachment("n", Attribution.NONE).requirement is Attribution.NONE
    with pytest.raises(dataclasses.FrozenInstanceError):
        n.name = "m"  # type: ignore[misc]


def test_attribution_is_read_as_the_requirement_of_the_actor_attachment():
    """PC-23, PC-32: a declaration that states only an attribution requirement is refused without an actor
    exactly as before, and the actor is the one attachment the base names."""
    onto = ProcessOntology(
        roles=(Role("R1", RoleKind.PERSON),),
        actions=(Action("a", Effect.RECORD, Attribution.REQUIRED),),
    )
    refused = Permissions(onto).require_actor("a", None)
    assert isinstance(refused, Refusal) and refused.kind is RefusalKind.ACTOR_MISSING
    assert Permissions(onto).require_actor("a", "someone") is None
    assert ACTOR_ATTACHMENT == "actor"


def test_the_names_are_public():
    for name in ("Attachment", "ACTOR_ATTACHMENT", "check_attachments", "pending_attachments"):
        assert name in process.__all__ and hasattr(process, name)


def test_the_base_declares_no_attachment_and_no_plan_mode_of_any_pairing():
    """Mission R-5: an empty ontology carries none; the code holds no attachment name but the actor's."""
    assert ProcessOntology().actions == ()
    src = (ROOT / "src/byoo/process").glob("*.py")
    for path in src:
        text = path.read_text()
        assert not re.search(r'Attachment\(\s*"', text), path


# ---- SCAT's instance ----


def test_scat_requires_a_person_s_signature_on_a_status_change():
    onto = scat.ontology()
    for name, effect in (("set_status", Effect.STATUS),):
        a = onto.action(name)
        assert a.effect is effect
        (sig,) = a.attachments
        assert sig.name == "signature" and sig.requirement is Attribution.REQUIRED
        assert sig.attests and sig.person_only and sig.lands
        assert not a.supports_trial and not a.trial_default


def test_scat_merge_and_rename_support_plan_mode_and_do_not_default_to_it():
    onto = scat.ontology()
    for name in ("merge", "rename"):
        a = onto.action(name)
        assert a.supports_trial and not a.trial_default and a.attachments == ()
    others = [a for a in onto.actions if a.name not in ("merge", "rename", "set_status")]
    assert all(not a.supports_trial and a.attachments == () for a in others)


def test_scat_s_instance_with_its_declarations_assembles():
    from scat_tools.process import readers

    onto = scat.ontology()
    assert assemble(onto, readers.REGISTRY.names()) is onto


def test_scat_s_runtime_does_not_read_the_new_declarations():
    """R-17: nothing outside the instance reads an action's attachments or plan-mode fields."""
    pkg = ROOT / "packages/scat-tools/src/scat_tools"
    pattern = re.compile(r"\.(attachments|supports_trial|trial_default)\b|\bSIGNATURE\b|\bSIGNED\b")
    for path in pkg.rglob("*.py"):
        if path == pkg / "process/instance.py":
            continue
        assert not pattern.search(path.read_text()), path
