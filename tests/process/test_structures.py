"""Process-ontology structures (PC-3 to PC-8, PC-12 to PC-16, PC-20, PC-22, PC-23).

These tests use a small pairing of their own; the base names no stage, status or role.
"""

import dataclasses

import pytest

from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attribution,
    Direction,
    Effect,
    Enforcement,
    Exemption,
    PermissionRule,
    PredicateKind,
    ProcessOntology,
    Role,
    RoleKind,
    StatusChange,
    StatusScheme,
    Transition,
)


def scheme() -> StatusScheme:
    return StatusScheme(record_types=("note",), values=("low", "mid", "high"), initial="low")


def test_pc4_order_least_and_at_or_above():
    """PC-4: a total order with a named least element and an 'at or above' comparison."""
    s = scheme()
    assert s.least == "low"
    assert s.at_or_above("high", "mid")
    assert s.at_or_above("mid", "mid")
    assert not s.at_or_above("low", "mid")
    assert s.at_or_above("mid", s.least)


def test_pc4_unknown_value_is_not_comparable():
    """PC-4: values outside the set are refused by the comparison, not ranked."""
    with pytest.raises(ValueError, match="nope"):
        scheme().at_or_above("nope", "low")


def test_pc3_pc5_types_and_initial_status():
    """PC-3, PC-5: the status-bearing types and the initial status are data."""
    s = scheme()
    assert s.record_types == ("note",)
    assert s.initial == "low"


def test_pc8_pc12_transition_is_a_tuple_of_data():
    """PC-8, PC-12: id, from, to, trigger kind, decider, direction."""
    t = Transition(
        id="t1",
        from_="s0",
        to="s1",
        trigger=PredicateKind.PERSON,
        decider="boss",
        direction=Direction.FORWARD,
        predicate="the boss says it is ready",
    )
    assert (t.from_, t.to, t.trigger, t.decider) == ("s0", "s1", PredicateKind.PERSON, "boss")
    assert t.guard is None


def test_pc6_status_change_is_declared_with_decider_and_guard():
    """PC-6: a status change has from, to, decider and an optional guard."""
    c = StatusChange(id="c1", from_="mid", to="high", decider="boss", guard="check_it")
    assert c.guard == "check_it"


def test_pc20_roles_have_a_kind():
    """PC-20: a role is a name and a kind in {person, machine}."""
    assert Role("boss", RoleKind.PERSON).kind is RoleKind.PERSON
    assert Role("bot", RoleKind.MACHINE).kind is RoleKind.MACHINE


def test_pc13_pc14_pc15_pc16_action_table_data():
    """PC-13 to PC-16: actions, table entries, exemptions and the always-admissible set."""
    ontology = ProcessOntology(
        roles=(Role("boss", RoleKind.PERSON),),
        stages=("s0", "s1"),
        actions=(
            Action("look", Effect.READ),
            Action("write", Effect.RECORD, attribution=Attribution.REQUIRED),
        ),
        admissibility=(
            AdmissibilityEntry("write", stage="s1", status=None, admit=True, reason="open"),
            AdmissibilityEntry("write", stage=None, status="high", admit=False, reason="locked"),
        ),
        exemptions=(Exemption("write", "high", "keeps the status"),),
        always_admissible=frozenset({"look"}),
    )
    assert ontology.action("write").attribution is Attribution.REQUIRED
    assert ontology.action("look").effect is Effect.READ
    assert ontology.always_admissible == {"look"}
    assert ontology.exemptions[0].status == "high"


def test_pc22_permission_rule_carries_enforcement_mode():
    """PC-22: a rule is role, action, status, stage, allow or deny, reason, enforcement."""
    r = PermissionRule("bot", "write", allow=False, reason="no", enforcement=Enforcement.BASE)
    assert r.enforcement is Enforcement.BASE
    assert r.status is None and r.stage is None


def test_pc7_pc8_pairing_with_one_stage_or_none_is_well_formed():
    """PC-7, PC-8 (C-5): one stage or none and no transition is a valid structure."""
    assert ProcessOntology().stages == ()
    assert ProcessOntology().transitions == ()
    one = ProcessOntology(stages=("only",))
    assert one.transitions == ()


def test_structures_are_frozen():
    """The structures are frozen, typed, in-memory values (default 4)."""
    for obj in (scheme(), Role("a", RoleKind.PERSON), ProcessOntology()):
        with pytest.raises(dataclasses.FrozenInstanceError):
            obj.name = "x"  # type: ignore[attr-defined]


def test_lookup_of_undeclared_action_names_it():
    """The lookup helper reports an unknown action by name (assembly refuses it in U6)."""
    with pytest.raises(KeyError, match="ghost"):
        ProcessOntology().action("ghost")


def test_pc2_only_the_listed_record_types_carry_a_status():
    """PC-2: what is process state is what the pairing lists, and nothing is read as status by name.

    The ontology lists the status-bearing record types (SCAT's `status` field sits on its listed page
    types). A type that is not listed is domain content even if it has a field of that name: the base
    holds no rule that reads a record as status-bearing by what it is called.
    """
    onto = ProcessOntology(status_schemes=(scheme(),))
    listed = {t for s in onto.status_schemes for t in s.record_types}
    assert listed == {"note"}
    for unlisted in ("status", "item", "index"):
        assert unlisted not in listed
