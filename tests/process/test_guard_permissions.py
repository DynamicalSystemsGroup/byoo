"""The guard hook, status changes, roles and permissions (PC-6, PC-17, PC-20 to PC-23, PC-25) on a
pairing of the test's own. The base holds no policy: every rule below is data of that pairing."""

import pytest

from byoo.process import (
    ANY,
    Action,
    Attribution,
    Effect,
    Enforcement,
    GuardRegistry,
    GuardVerdict,
    InMemoryPort,
    PermissionRule,
    Permissions,
    Permitted,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
    StatusChange,
    StatusGate,
    StatusScheme,
)

SCHEME = StatusScheme(("note",), ("open", "checked", "sealed"), "open")


def pairing(**over) -> ProcessOntology:
    base: dict = {
        "roles": (
            Role("author", RoleKind.PERSON),
            Role("editor", RoleKind.PERSON),
            Role("bot", RoleKind.MACHINE),
        ),
        "status_schemes": (SCHEME,),
        "status_changes": (
            StatusChange("seal", ANY, "sealed", "editor", guard="complete"),
            StatusChange("unseal", "sealed", ANY, "editor"),
            StatusChange("move", ANY, ANY, ANY),
        ),
        "actions": (
            Action("set_status", Effect.STATUS),
            Action("sign", Effect.RECORD, Attribution.REQUIRED),
            Action("export", Effect.READ, Attribution.OPTIONAL),
        ),
        "permissions": (
            PermissionRule(
                "bot", "set_status", allow=False, reason="bots never seal", status="sealed"
            ),
            PermissionRule(
                "bot",
                "set_status",
                allow=False,
                reason="bots never unseal",
                remedy="ask an editor",
                from_status="sealed",
            ),
        ),
    }
    return ProcessOntology(**(base | over))


def complete(subject) -> GuardVerdict:
    return GuardVerdict(
        subject["missing"] == 0,
        found=f"{subject['missing']} section(s) missing",
        required="every section written",
        account=subject["missing"],
    )


GUARDS = GuardRegistry({"complete": complete})


def test_pc17_a_guard_registry_runs_a_named_function():
    assert GUARDS.run("complete", {"missing": 2}).passes is False
    assert "complete" in GUARDS and GUARDS.names() == ("complete",)
    with pytest.raises(ValueError):
        GUARDS.register("complete", complete)
    with pytest.raises(KeyError):
        GUARDS.run("nope", {})


def test_pc6_a_status_change_is_found_by_its_ends_in_declared_order():
    gate = StatusGate(pairing(), GUARDS)
    assert gate.change("open", "sealed").id == "seal"
    assert gate.change("sealed", "open").id == "unseal"
    assert gate.change("open", "checked").id == "move"
    assert gate.change("open", "open") is None  # no change


def test_pc17_a_failing_guard_is_a_typed_refusal_with_the_guards_account():
    gate = StatusGate(pairing(), GUARDS)
    r = gate.guard("open", "sealed", {"missing": 3})
    assert isinstance(r, Refusal) and r.kind is RefusalKind.GUARD_FAILED
    assert r.found == "3 section(s) missing" and r.required == "every section written"
    assert r.detail == 3


def test_pc17_a_passing_guard_and_a_change_without_one_are_not_refused():
    gate = StatusGate(pairing(), GUARDS)
    assert gate.guard("open", "sealed", {"missing": 0}) is None
    assert gate.guard("open", "checked", {"missing": 9}) is None  # no guard on `move`
    assert gate.guard("sealed", "sealed", {"missing": 9}) is None  # not a change


def test_pc22_a_deny_rule_refuses_the_role_with_the_rule_as_detail():
    perms = Permissions(pairing())
    r = perms.check("bot", "set_status", status="sealed")
    assert isinstance(r, Refusal) and r.kind is RefusalKind.NOT_PERMITTED
    assert r.detail.reason == "bots never seal"
    assert isinstance(perms.check("editor", "set_status", status="sealed"), Permitted)


def test_pc22_the_qualifiers_are_asked_one_dimension_at_a_time():
    perms = Permissions(pairing())
    assert isinstance(perms.check("bot", "set_status", status="checked"), Permitted)
    left = perms.check("bot", "set_status", from_status="sealed")
    assert isinstance(left, Refusal) and left.detail.remedy == "ask an editor"
    assert isinstance(perms.check("bot", "set_status", from_status="open"), Permitted)
    # a rule that fixes a dimension nobody asked about does not apply
    assert isinstance(perms.check("bot", "set_status"), Permitted)


def test_pc22_a_rule_outside_the_base_is_recorded_and_not_refused():
    rule = PermissionRule(
        "author",
        "export",
        allow=False,
        reason="the harness refuses",
        enforcement=Enforcement.OUTSIDE,
    )
    got = Permissions(pairing(permissions=(rule,))).check("author", "export")
    assert isinstance(got, Permitted) and got.recorded == (rule,)
    inside = PermissionRule("author", "export", allow=False, reason="the base refuses")
    assert isinstance(
        Permissions(pairing(permissions=(inside,))).check("author", "export"), Refusal
    )


def test_pc22_an_allow_rule_closes_the_action_to_the_roles_it_names():
    onto = pairing(permissions=(PermissionRule("editor", "export", allow=True),))
    perms = Permissions(onto)
    assert isinstance(perms.check("editor", "export"), Permitted)
    r = perms.check("author", "export")
    assert isinstance(r, Refusal) and r.kind is RefusalKind.NOT_PERMITTED


def test_pc22_a_deny_wins_over_an_allow_and_a_role_may_be_any():
    onto = pairing(
        permissions=(
            PermissionRule(ANY, "export", allow=True),
            PermissionRule("bot", "export", allow=False, reason="no bots"),
        )
    )
    perms = Permissions(onto)
    assert isinstance(perms.check("author", "export"), Permitted)
    assert isinstance(perms.check("bot", "export"), Refusal)


def test_pc23_a_required_actor_missing_is_refused_and_an_optional_one_is_not():
    perms = Permissions(pairing())
    r = perms.require_actor("sign", None)
    assert isinstance(r, Refusal) and r.kind is RefusalKind.ACTOR_MISSING
    assert perms.require_actor("sign", "") is not None
    assert perms.require_actor("sign", "author") is None
    assert perms.require_actor("export", None) is None
    assert perms.require_actor("set_status", None) is None


def test_pc12_a_decider_is_enforced_when_the_gate_is_built_to_enforce_it():
    free = StatusGate(pairing(), GUARDS)
    strict = StatusGate(pairing(), GUARDS, enforce_deciders=True)
    subject = {"missing": 0}
    ok = free.decide("set_status", "open", "sealed", role="author", subject=subject)
    assert not isinstance(ok, Refusal) and ok.change.id == "seal" and not ok.decider_checked
    no = strict.decide("set_status", "open", "sealed", role="author", subject=subject)
    assert isinstance(no, Refusal) and no.kind is RefusalKind.DECIDER_NOT_ALLOWED
    yes = strict.decide("set_status", "open", "sealed", role="editor", subject=subject)
    assert not isinstance(yes, Refusal) and yes.decider_checked
    anyone = strict.decide("set_status", "open", "checked", role="author", subject=subject)
    assert not isinstance(anyone, Refusal)


def test_pc6_decide_checks_permission_then_decider_then_guard():
    gate = StatusGate(pairing(), GUARDS, enforce_deciders=True)
    bad = {"missing": 1}
    first = gate.decide("set_status", "open", "sealed", role="bot", subject=bad)
    assert first.kind is RefusalKind.NOT_PERMITTED
    second = gate.decide("set_status", "open", "sealed", role="author", subject=bad)
    assert second.kind is RefusalKind.DECIDER_NOT_ALLOWED
    third = gate.decide("set_status", "open", "sealed", role="editor", subject=bad)
    assert third.kind is RefusalKind.GUARD_FAILED


def test_pc6_a_change_no_declaration_covers_is_an_undeclared_move():
    onto = pairing(status_changes=(StatusChange("seal", ANY, "sealed", "editor"),))
    got = StatusGate(onto).decide("set_status", "open", "checked", role="editor", subject=None)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.UNDECLARED_MOVE
    assert StatusGate(onto).guard("open", "checked", None) is None


def test_pc20_a_change_unknown_guard_name_is_a_key_error():
    onto = pairing(status_changes=(StatusChange("seal", ANY, "sealed", "editor", guard="zzz"),))
    with pytest.raises(KeyError):
        StatusGate(onto, GUARDS).guard("open", "sealed", {"missing": 0})


def test_r13_deciding_writes_nothing_to_the_state():
    port = InMemoryPort("s1", {"n": ("note", "open")}, role="bot")
    gate = StatusGate(pairing(), GUARDS)
    before = (port.stage, dict(port.records))
    gate.decide(
        "set_status", port.read_status("n"), "sealed", role=port.acting_role(), subject=None
    )
    gate.guard("open", "sealed", {"missing": 1})
    assert (port.stage, port.records) == before


def test_pc18_the_guard_is_handed_the_subject_only_and_its_asking_writes_nothing():
    """PC-18 (the part SCAT's guard uses): the base gives a guard the subject the pairing supplies and
    nothing else, no port and no state, so that the guard can only read what it was handed; the question
    itself is the pairing's own function over the domain side (as SCAT's done check is)."""
    port = InMemoryPort("s1", {"n": ("note", "open")}, role="editor")
    before = (port.stage, dict(port.records))
    seen: list[tuple] = []

    def ask(*args, **kwargs):
        seen.append((args, kwargs))
        return GuardVerdict(True)

    subject = {"missing": 0}
    gate = StatusGate(pairing(), GuardRegistry({"complete": ask}))
    got = gate.decide("set_status", "open", "sealed", role="editor", subject=subject)
    assert not isinstance(got, Refusal)
    assert seen == [((subject,), {})] and seen[0][0][0] is subject
    assert (port.stage, port.records) == before
