"""The `done` refusal and the assistant's refusals as data (WP5a-U5): the guard on the top status, the
roles and the permission rules are entries of SCAT's process instance, the base decides, and every
document SCAT emits is what it emitted before (the golden file was captured from `dev` before the change,
by `capture_scat_status_refusals.py`)."""

import json
from pathlib import Path

import pytest
from capture_scat_status_refusals import capture
from scat_tools.process import instance

from byoo.process import ANY, Enforcement, Refusal, RefusalKind, RoleKind

GOLDEN = json.loads(
    (Path(__file__).parent / "golden" / "scat_status_refusals.json").read_text("utf-8")
)


@pytest.fixture(scope="module")
def observed():
    return capture()


def test_every_status_refusal_and_result_is_what_it_was_before(observed):
    assert observed["api"] == GOLDEN["api"]
    assert observed["mcp"] == GOLDEN["mcp"]


def test_the_two_document_sets_match_in_every_key_and_byte(observed):
    assert json.dumps(observed, sort_keys=True, ensure_ascii=False) == json.dumps(
        GOLDEN, sort_keys=True, ensure_ascii=False
    )


def test_pc6_the_top_status_is_reached_by_a_declared_change_with_a_decider_and_a_guard():
    onto = instance.ontology()
    by_id = {c.id: c for c in onto.status_changes}
    reach = by_id["reach-done"]
    assert (reach.from_, reach.to, reach.decider, reach.guard) == (
        ANY,
        "done",
        "coder",
        instance.DONE_CHECK,
    )
    leave = by_id["leave-done"]
    assert (leave.from_, leave.to, leave.guard) == ("done", ANY, None)
    assert instance.status_gate().change("draft", "done").id == "reach-done"
    assert instance.status_gate().change("done", "draft").id == "leave-done"
    assert instance.status_gate().change("stub", "draft").id == "revise"


def test_pc20_roles_have_a_kind_and_the_assistant_is_a_machine():
    kinds = {r.name: r.kind for r in instance.ontology().roles}
    assert kinds[instance.ASSISTANT] is RoleKind.MACHINE
    assert kinds["coder"] is RoleKind.PERSON and kinds["organiser"] is RoleKind.PERSON


def test_pc22_the_assistants_two_refusals_are_permission_rules_enforced_by_the_base():
    rules = instance.ontology().permissions
    assert [(r.role, r.action, r.allow, r.status, r.from_status) for r in rules] == [
        (instance.ASSISTANT, "set_status", False, "done", None),
        (instance.ASSISTANT, "set_status", False, None, "done"),
    ]
    assert all(r.enforcement is Enforcement.BASE and r.reason and r.remedy for r in rules)


def test_pc22_only_the_assistant_is_refused_and_only_at_the_top_status():
    p = instance.permissions()
    for status in ("stub", "draft", None, "bogus"):
        assert not isinstance(p.check(instance.ASSISTANT, "set_status", status=status), Refusal)
    refused = p.check(instance.ASSISTANT, "set_status", status="done")
    assert isinstance(refused, Refusal) and refused.kind is RefusalKind.NOT_PERMITTED
    assert not isinstance(p.check("coder", "set_status", status="done"), Refusal)
    assert not isinstance(p.check("coder", "set_status", from_status="done"), Refusal)


def test_pc17_the_guard_is_named_in_the_instance_and_supplied_by_the_pairing():
    from scat_tools.ops import status as ops_status

    assert instance.DONE_CHECK in ops_status.GUARDS
