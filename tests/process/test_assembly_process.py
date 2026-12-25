"""R-10 (mission R-3): the process half of assembly accepts well-formed process ontologies and refuses
each deliberately broken one with a message in the form found / where / required.

One broken-instance test per rejection reason in scope (RR-1 to RR-10, RR-12 to RR-22, RR-24, RR-25),
each named by its RR id and built from the neutral instances of `docs/contracts/assembly-checks.md`
(stages A and B, roles R1 and M1, statuses s0 < s1 < s2, type T1). Each asserts that the reason named is
the only one raised. RR-11 is withdrawn (C-9); RR-23 and RR-26 to RR-28 belong to part (c).
"""

import dataclasses

import pytest
from scat_tools.process import instance as scat
from scat_tools.process import readers as scat_readers
from scat_tools.process.status import STATUS_SCHEME as SCAT_SCHEME
from test_pairing_permissions import LAB

from byoo.process import (
    ANY,
    Action,
    AdmissibilityEntry,
    AssemblyError,
    Attribution,
    Direction,
    Effect,
    Enforcement,
    Exemption,
    PermissionRule,
    PredicateKind,
    ProcessOntology,
    Rejection,
    Role,
    RoleKind,
    StatusChange,
    StatusScheme,
    Transition,
    assemble,
    check_process,
)

READERS = ("r1", "r2")

GOOD = ProcessOntology(
    roles=(Role("R1", RoleKind.PERSON), Role("M1", RoleKind.MACHINE)),
    unrecorded="U",
    stages=("A", "B"),
    transitions=(
        Transition("t0", "U", "A", PredicateKind.PERSON, "R1", Direction.START, "R1 says go"),
        Transition("t1", "A", "B", PredicateKind.PERSON, "R1", Direction.FORWARD, "R1 says on"),
        Transition("t2", "B", "A", PredicateKind.DETECT, "M1", Direction.BACKWARD, "r1"),
    ),
    status_schemes=(StatusScheme(("T1",), ("s0", "s1", "s2"), "s0"),),
    status_changes=(
        StatusChange("c1", "s0", "s1", "R1"),
        StatusChange("c2", "s1", "s2", "R1", guard="g1"),
        StatusChange("c3", ANY, ANY, ANY),
    ),
    # the written types check 1 requires since WP6b-1 (RR-84)
    actions=(
        Action("a1", Effect.RECORD, writes=("T1",)),
        Action("a2", Effect.STATUS, Attribution.REQUIRED, writes=("T1",)),
        Action("a3", Effect.READ),
    ),
    admissibility=(
        AdmissibilityEntry("a1", stage="A", status="s0"),
        AdmissibilityEntry("a2", stage="B"),
        AdmissibilityEntry("a1", status="s2", admit=False, reason="locked"),
    ),
    exemptions=(Exemption("a1", "s2", "kept"),),
    always_admissible=frozenset({"a3"}),
    permissions=(PermissionRule("R1", "a1", status="s1", stage="A"),),
)


def codes(o: ProcessOntology, readers=READERS) -> list[str]:
    return [r.id for r in check_process(o, readers)]


def rejected_only(code: str, o: ProcessOntology, readers=READERS) -> tuple[Rejection, ...]:
    """The reason named is raised, no other is, and each message has the three parts, in order."""
    got = check_process(o, readers)
    assert {r.id for r in got} == {code}, [str(r) for r in got]
    for r in got:
        text = str(r)
        assert text.startswith(f"{code}: found ") and "; at check 1, process ontology, " in text
        assert text.index("found ") < text.index("; at ") < text.index("; required ")
        assert r.found and r.where and r.required
    with pytest.raises(AssemblyError) as err:
        assemble(o, readers)
    assert err.value.rejections == got
    return got


def broken(**over) -> ProcessOntology:
    return dataclasses.replace(GOOD, **over)


def replace_at(items: tuple, i: int, **over) -> tuple:
    return (*items[:i], dataclasses.replace(items[i], **over), *items[i + 1 :])


# ---- acceptance ----


def test_assembly_accepts_a_well_formed_process_ontology_and_returns_it():
    assert check_process(GOOD, READERS) == ()
    assert assemble(GOOD, READERS) is GOOD


def test_assembly_accepts_scats_instance_as_shipped():
    """SCAT's instance, with its status scheme as it ships, is accepted: its status names are checked."""
    shipped = scat.ontology()
    assert shipped.status_schemes == (SCAT_SCHEME,)
    assert assemble(shipped, scat_readers.REGISTRY.names()) is shipped
    foreign = dataclasses.replace(shipped, always_admissible=frozenset({"nope"}))
    assert [r.id for r in check_process(foreign, scat_readers.REGISTRY.names())] == ["RR-22"]
    bad = dataclasses.replace(shipped, status_changes=(StatusChange("x", "stub", "gone", "coder"),))
    assert [r.id for r in check_process(bad, scat_readers.REGISTRY.names())] == ["RR-17"]


def test_assembly_accepts_the_test_pairing():
    assert check_process(LAB, ()) == ()


def test_assembly_accepts_one_stage_or_none_with_no_transition_c5():
    """C-5: a pairing with one stage or none and no transition is well formed."""
    assert check_process(ProcessOntology(), ()) == ()
    assert check_process(ProcessOntology(stages=("only",)), ()) == ()


def test_assembly_reports_every_reason_not_only_the_first():
    both = broken(
        transitions=(
            *GOOD.transitions,
            Transition("t3", "A", "C", PredicateKind.PERSON, "R1", Direction.FORWARD),
        ),
        always_admissible=frozenset({"a9"}),
    )
    assert set(codes(both)) == {"RR-1", "RR-22"}


# ---- AX-1: stages and transitions ----


def test_rr1_transition_into_an_undeclared_stage():
    ts = (
        *GOOD.transitions,
        Transition("t3", "A", "C", PredicateKind.PERSON, "R1", Direction.FORWARD),
    )
    got = rejected_only("RR-1", broken(transitions=ts))
    assert "'C'" in got[0].found and "t3" in got[0].where


def test_rr2_repeated_transition_id():
    ts = (*GOOD.transitions, dataclasses.replace(GOOD.transitions[1], from_="B", to="A"))
    got = rejected_only("RR-2", broken(transitions=ts))
    assert "t1" in got[0].found


def test_rr3_orphan_stage():
    got = rejected_only("RR-3", broken(stages=("A", "B", "C")))
    assert "C" in got[0].where


def test_rr4_transitions_without_stages():
    t = Transition("t1", "A", "B", PredicateKind.PERSON, "R1", Direction.FORWARD)
    rejected_only("RR-4", ProcessOntology(roles=GOOD.roles, unrecorded="U", transitions=(t,)))


def test_rr5_predicate_kind_and_direction_outside_the_closed_sets():
    ts = (
        *GOOD.transitions,
        Transition("t3", "A", "B", "automatic", "R1", Direction.FORWARD),
        Transition("t4", "A", "B", PredicateKind.PERSON, "R1", "sideways"),
    )
    got = rejected_only("RR-5", broken(transitions=ts))
    assert len(got) == 2


def test_rr6_decider_role_undeclared():
    ts = replace_at(GOOD.transitions, 1, decider="R9")
    got = rejected_only("RR-6", broken(transitions=ts))
    assert "R9" in got[0].found
    cs = replace_at(GOOD.status_changes, 0, decider="R9")
    assert [r.id for r in check_process(broken(status_changes=cs), READERS)] == ["RR-6"]


def test_rr7_transition_without_decider():
    rejected_only("RR-7", broken(transitions=replace_at(GOOD.transitions, 1, decider="")))


def test_rr8_person_predicate_with_machine_decider():
    # BI-9 (a transition requiring a signature) needs the signature element, PC-26: part (c).
    rejected_only("RR-8", broken(transitions=replace_at(GOOD.transitions, 1, decider="M1")))


def test_rr9_role_without_kind_or_with_a_foreign_kind():
    roles = (*GOOD.roles, Role("R2", None), Role("R3", "hybrid"))
    got = rejected_only("RR-9", broken(roles=roles))
    assert len(got) == 2


def test_rr10_detect_predicate_with_no_reader():
    rejected_only("RR-10", broken(transitions=replace_at(GOOD.transitions, 2, predicate="r7")))


# ---- AX-4: status sets ----


def scheme_with(**over) -> tuple[StatusScheme, ...]:
    return (dataclasses.replace(GOOD.status_schemes[0], **over),)


def test_rr12_status_set_with_no_order():
    rejected_only("RR-12", broken(status_schemes=scheme_with(values=frozenset({"s0", "s1", "s2"}))))


def test_rr13_status_set_whose_named_least_element_is_not_a_member():
    rejected_only("RR-13", broken(status_schemes=scheme_with(declared_least="s9")))


def test_rr14_status_set_repeating_a_value():
    rejected_only("RR-14", broken(status_schemes=scheme_with(values=("s0", "s1", "s1", "s2"))))


def test_rr15_initial_status_outside_the_set():
    rejected_only("RR-15", broken(status_schemes=scheme_with(initial="s5")))


def test_rr16_status_bearing_type_with_no_status_set():
    rejected_only("RR-16", broken(status_schemes=scheme_with(values=(), initial="")))


def test_rr16_status_set_for_a_type_that_is_not_status_bearing():
    rejected_only("RR-16", broken(status_schemes=scheme_with(record_types=())))


def test_rr17_status_change_to_a_foreign_status():
    cs = (*GOOD.status_changes, StatusChange("c4", "s1", "s7", "R1"))
    got = rejected_only("RR-17", broken(status_changes=cs))
    assert "s7" in got[0].found and "c4" in got[0].where


# ---- AX-5: actions and admissibility ----


def test_rr18_entry_for_an_undeclared_action():
    rejected_only(
        "RR-18", broken(admissibility=(*GOOD.admissibility, AdmissibilityEntry("a9", stage="A")))
    )


def test_rr19_entry_for_a_status_outside_the_set():
    entry = AdmissibilityEntry("a1", stage="A", status="s5", admit=False)
    rejected_only("RR-19", broken(admissibility=(*GOOD.admissibility, entry)))


def test_rr20_entry_for_an_undeclared_stage():
    rejected_only(
        "RR-20", broken(admissibility=(*GOOD.admissibility, AdmissibilityEntry("a1", stage="Q")))
    )


def test_rr21_exemption_outside_the_declarations():
    ex = (*GOOD.exemptions, Exemption("a9", "s2"), Exemption("a1", "s5"))
    got = rejected_only("RR-21", broken(exemptions=ex))
    assert len(got) == 2


def test_rr22_always_admissible_set_with_a_stranger():
    rejected_only("RR-22", broken(always_admissible=frozenset({"a3", "x3"})))


# ---- AX-6: permissions, enforcement, attribution ----


def test_rr24_permission_rule_naming_an_undeclared_role_action_status_or_stage():
    rules = (
        *GOOD.permissions,
        PermissionRule("R9", "a1"),
        PermissionRule("R1", "a9"),
        PermissionRule("R1", "a1", status="s5"),
        PermissionRule("R1", "a2", from_status="s5"),
        PermissionRule("R1", "a1", stage="Q"),
    )
    assert len(rejected_only("RR-24", broken(permissions=rules))) == 5


def test_rr25_enforcement_mode_absent_or_outside_its_closed_set():
    rules = (
        *GOOD.permissions,
        PermissionRule("R1", "a2", enforcement=None),
        PermissionRule("R1", "a2", enforcement="sometimes"),
    )
    assert len(rejected_only("RR-25", broken(permissions=rules))) == 2


def test_rr25_attribution_requirement_absent_or_outside_its_closed_set():
    acts = (*GOOD.actions, Action("a4", Effect.READ, None), Action("a5", Effect.READ, "maybe"))
    assert len(rejected_only("RR-25", broken(actions=acts))) == 2


def test_rr25_the_closed_set_values_are_accepted():
    rules = tuple(
        PermissionRule("R1", "a2", enforcement=e) for e in (Enforcement.BASE, Enforcement.OUTSIDE)
    )
    assert check_process(broken(permissions=rules), READERS) == ()


# ---- the contract's own check still stands ----


def test_the_contracts_check_still_passes():
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    done = subprocess.run(
        [sys.executable, str(root / "docs" / "contracts" / "check.py")],
        check=False,
        capture_output=True,
        text=True,
    )
    assert done.returncode == 0, done.stdout + done.stderr
