"""R-3 (mission R-2): a test pairing whose roles and permission rules differ from SCAT's behaves by its
own rules on the same engine. Names start with `test_pairing` so that `-k test_pairing` selects them."""

from scat_tools.process import instance as scat

from byoo.process import (
    ANY,
    Action,
    Admissibility,
    AdmissibilityEntry,
    Admission,
    Effect,
    Enforcement,
    GuardRegistry,
    GuardVerdict,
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
)

TOP = "sealed"
GUARDS = GuardRegistry({"signed": lambda s: GuardVerdict(s, "unsigned", "a signature", None)})

LAB = ProcessOntology(
    roles=(
        Role("author", RoleKind.PERSON),
        Role("editor", RoleKind.PERSON),
        Role("bot", RoleKind.MACHINE),
        Role("auditor", RoleKind.PERSON),
    ),
    stages=("room", "review"),
    # the written types check 1 requires since WP6b-1 (RR-84), in the shelf's type names
    actions=(
        Action("set_status", Effect.STATUS, writes=("book",)),
        Action("record_edge", Effect.RECORD, writes=("book", "shelf")),
        Action("stub", Effect.RECORD, writes=("book", "shelf", "reader")),
        Action("export", Effect.READ),
    ),
    # no status lock: record_edge is open at every status; `stub` is shut in the room
    admissibility=(AdmissibilityEntry("record_edge"), AdmissibilityEntry("stub", stage="review")),
    status_changes=(
        StatusChange("seal", ANY, TOP, "editor", guard="signed"),
        StatusChange("reopen", TOP, ANY, "editor"),
    ),
    permissions=(
        # SCAT lets a person set its top status; here the author may not
        PermissionRule(
            "author", "set_status", allow=False, reason="authors do not seal", status=TOP
        ),
        # SCAT bars its machine role from the top status; here the bot may take it (no rule)
        # the auditor's export is refused by the base in one rule and only recorded in the other
        PermissionRule("auditor", "export", allow=False, reason="in-base", stage="review"),
        PermissionRule(
            "auditor",
            "export",
            allow=False,
            reason="by the harness",
            stage="room",
            enforcement=Enforcement.OUTSIDE,
        ),
    ),
)


def test_pairing_an_action_scat_refuses_is_admitted_here():
    # SCAT's lock refuses an edge on a `done` narrative; the lab has no lock
    assert scat.refuses_status("record_edge", "done")
    got = Admissibility(LAB).check("record_edge", status=TOP)
    assert isinstance(got, Admission)


def test_pairing_an_action_scat_admits_is_refused_here():
    # SCAT admits `stub` in its `plan` stage; the lab shuts it in the room
    assert not isinstance(scat.admissibility().check("stub", stage="plan"), Refusal)
    got = Admissibility(LAB).check("stub", stage="room")
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_ADMISSIBLE


def test_pairing_a_role_scat_bars_from_the_top_status_may_take_it():
    assert isinstance(
        scat.permissions().check(scat.ASSISTANT, "set_status", status="done"), Refusal
    )
    assert isinstance(Permissions(LAB).check("bot", "set_status", status=TOP), Permitted)
    got = StatusGate(LAB, GUARDS).decide("set_status", "open", TOP, role="bot", subject=True)
    assert not isinstance(got, Refusal)


def test_pairing_a_role_scat_lets_take_it_may_not():
    assert isinstance(scat.permissions().check("coder", "set_status", status="done"), Permitted)
    got = StatusGate(LAB, GUARDS).decide("set_status", "open", TOP, role="author", subject=True)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_PERMITTED


def test_pairing_a_role_scat_lets_leave_the_top_status_may_do_so_here_too():
    # SCAT's machine role may not move a page out of `done`; the lab's bot may reopen
    left = scat.permissions().check(scat.ASSISTANT, "set_status", from_status="done")
    assert isinstance(left, Refusal)
    got = StatusGate(LAB, GUARDS).decide("set_status", TOP, "open", role="bot", subject=True)
    assert not isinstance(got, Refusal)


def test_pairing_the_guard_is_the_pairings_function_and_the_base_refuses_with_its_evidence():
    got = StatusGate(LAB, GUARDS).decide("set_status", "open", TOP, role="editor", subject=False)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.GUARD_FAILED
    assert got.found == "unsigned"


def test_pairing_a_rule_enforced_outside_is_recorded_and_the_same_rule_inside_is_refused():
    perms = Permissions(LAB)
    inside = perms.check("auditor", "export", stage="review")
    assert isinstance(inside, Refusal) and inside.kind is RefusalKind.NOT_PERMITTED
    outside = perms.check("auditor", "export", stage="room")
    assert isinstance(outside, Permitted) and [r.reason for r in outside.recorded] == [
        "by the harness"
    ]


def test_pairing_the_base_holds_no_status_word_of_either_pairing():
    perms = Permissions(LAB)
    assert isinstance(perms.check("author", "set_status", status="draft"), Permitted)
