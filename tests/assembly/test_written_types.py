"""WP6b-1 R-7 and the name map: written types (PC-13; RR-82, RR-84), the effect of only appending process
records (P-1), and the pairing's name map (PC-35; RR-83, with RR-48, RR-51, RR-54 and RR-55 read through it).

RR-84 (WP5f's R2, check 1): an action whose effect changes a record or a status lists at least one record type
it may write; a stage move, a reading action and an action that only appends process records need none.
RR-82 (N-12, check 3): every listed written type, read through the name map, is a type the domain declares.
RR-83 (check 3): every entry of the name map has a target of its kind on the domain side, and the tier part is
one-to-one. A name with no entry is read as itself; a name with an entry is read only as its target; with no
map every name is read as written. An unmapped name that does not resolve is refused with the found part
`unresolved name X (no mapping)`.

One test per case of BI-85 to BI-87, each the accepted instance of `test_check3.py` with one change, asserting
that the reason named is the only one raised; then the four reasons that now read through the map.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from test_check3 import TIERS, domain, pair, process

from byoo.assembly.domain import Constraint
from byoo.assembly.pair import Ask, GuardDecl, NameMap, check_pair
from byoo.assembly.reason import Rejection
from byoo.process import Action, Effect, ProcessOntology, StatusScheme, check_process


def unresolved(name: str) -> str:
    return f"unresolved name {name} (no mapping)"


def base_process(**over) -> ProcessOntology:
    """test_check3's process ontology, its record and status actions listing the type T1."""
    o = process()
    actions = tuple(
        replace(a, writes=("T1",)) if a.effect in (Effect.RECORD, Effect.STATUS) else a
        for a in o.actions
    )
    return replace(o, actions=actions, **over)


def with_action(o: ProcessOntology, name: str, **changes) -> ProcessOntology:
    return replace(
        o, actions=tuple(replace(a, **changes) if a.name == name else a for a in o.actions)
    )


def ids(got: tuple[Rejection, ...]) -> set[str]:
    return {r.id for r in got}


def form(rr: str, got: tuple[Rejection, ...], check: str) -> None:
    for r in got:
        text = str(r)
        assert text.startswith(f"{rr}: found ") and f"; at {check}, " in text
        assert text.index("found ") < text.index("; at ") < text.index("; required ")
        assert r.found and r.where and r.required


def only1(rr: str, o: ProcessOntology) -> tuple[Rejection, ...]:
    got = check_process(o, ())
    assert ids(got) == {rr}, [str(r) for r in got]
    form(rr, got, "check 1, process ontology")
    return got


def run3(proc=None, dom=None, tiers=TIERS, names: NameMap | None = None, pr=None):
    pr = pr if pr is not None else pair()
    if names is not None:
        pr = replace(pr, names=names)
    return check_pair(
        proc if proc is not None else base_process(),
        dom if dom is not None else domain(),
        tiers,
        pr,
    )


def only3(rr: str, **kw) -> tuple[Rejection, ...]:
    got = run3(**kw)
    assert ids(got) == {rr}, [str(r) for r in got]
    form(rr, got, "check 3, pair")
    return got


# ---- the effect of only appending process records (P-1)


def test_the_fifth_effect_is_process_record():
    assert Effect.PROCESS_RECORD.value == "process-record"
    assert {e.value for e in Effect} == {"read", "record", "status", "stage", "process-record"}


def test_the_accepted_instance_raises_nothing_in_check_1_or_check_3():
    assert check_process(base_process(), ()) == ()
    assert run3() == ()


def test_an_action_that_only_appends_process_records_needs_no_operation_and_no_written_type():
    o = replace(
        base_process(), actions=(*base_process().actions, Action("a7", Effect.PROCESS_RECORD))
    )
    assert check_process(o, ()) == ()
    assert run3(proc=o) == ()  # no RR-50: it changes no record of X_D


def test_an_action_that_changes_a_record_still_needs_an_operation():
    o = replace(
        base_process(),
        actions=(*base_process().actions, Action("a8", Effect.RECORD, writes=("T1",))),
    )
    assert ids(run3(proc=o)) == {"RR-50"}


# ---- RR-84 (BI-87): a writing action with no written types


def test_rr84_bi87_an_action_that_changes_a_record_and_lists_no_type():
    got = only1("RR-84", with_action(base_process(), "a1", writes=()))
    assert "a1" in got[0].found and got[0].where.endswith("action a1")


def test_rr84_bi87_an_action_that_changes_a_status_and_lists_no_type():
    got = only1("RR-84", with_action(base_process(), "a2", writes=()))
    assert "a2" in got[0].found


def test_rr84_bi87_an_action_that_only_appends_process_records_and_lists_none_is_accepted():
    o = replace(
        base_process(), actions=(*base_process().actions, Action("a3p", Effect.PROCESS_RECORD))
    )
    assert check_process(o, ()) == ()


def test_rr84_bi87_a_reading_action_that_lists_none_is_accepted():
    assert with_action(base_process(), "a3").action("a3").writes == ()
    assert check_process(base_process(), ()) == ()


def test_rr84_a_stage_move_that_lists_none_is_accepted():
    """The ACE's settlement of open question 1: RR-84 counts record and status effects, not stage."""
    o = base_process()
    assert o.action("a6").effect is Effect.STAGE and o.action("a6").writes == ()
    assert check_process(o, ()) == ()


def test_rr84_each_such_action_is_its_own_reason():
    o = with_action(with_action(base_process(), "a1", writes=()), "a2", writes=())
    assert len(only1("RR-84", o)) == 2


# ---- RR-82 (BI-85): a written type the domain lacks


def test_rr82_bi85_a_written_type_the_domain_lacks_and_the_map_does_not_name():
    got = only3("RR-82", proc=with_action(base_process(), "a1", writes=("T5",)))
    assert got[0].found == unresolved("T5")
    assert "a1" in got[0].where and "T5" in got[0].where


def test_rr82_bi85_the_same_pair_with_the_map_sending_t5_to_t1_is_accepted():
    o = with_action(base_process(), "a1", writes=("T5",))
    assert run3(proc=o, names=NameMap(record_types={"T5": "T1"})) == ()


def test_rr82_each_unresolved_type_of_an_action_is_its_own_reason():
    got = only3("RR-82", proc=with_action(base_process(), "a1", writes=("T1", "T5", "T6")))
    assert sorted(r.found for r in got) == [unresolved("T5"), unresolved("T6")]


def test_rr82_a_name_with_an_entry_is_read_only_as_its_target():
    """T2 is a domain type, but mapped to T9 it is read as T9 and does not fall back to itself."""
    o = with_action(base_process(), "a1", writes=("T2",))
    got = run3(proc=o, names=NameMap(record_types={"T2": "T9"}))
    assert ids(got) == {"RR-82", "RR-83"}
    (r82,) = [r for r in got if r.id == "RR-82"]
    assert "T9" in r82.found and "no mapping" not in r82.found


def test_rr82_reads_the_record_type_part_only():
    o = with_action(base_process(), "a1", writes=("T5",))
    got = run3(proc=o, names=NameMap(checks={"T5": "c1"}, tiers={"T5": "t1"}))
    assert "RR-82" in ids(got)


def test_rr82_the_types_of_a_status_action_are_read_too():
    got = only3("RR-82", proc=with_action(base_process(), "a2", writes=("T5",)))
    assert got[0].found == unresolved("T5")


# ---- RR-83 (BI-86): a name map entry with no target


def test_rr83_bi86_a_record_type_entry_whose_target_the_domain_does_not_declare():
    got = only3("RR-83", names=NameMap(record_types={"T5": "T9"}))
    assert "T9" in got[0].found and "T5" in got[0].where and "record type" in got[0].where


def test_rr83_bi86_a_check_entry_whose_target_the_domain_does_not_offer():
    got = only3("RR-83", names=NameMap(checks={"c5": "c9"}))
    assert "c9" in got[0].found and "c5" in got[0].where and "check" in got[0].where


def test_rr83_bi86_two_process_tiers_mapped_to_one_domain_tier():
    d = domain()
    d = replace(
        d,
        constraints=tuple(
            replace(c, tier="u1") if c.id in ("c1", "c3") else c for c in d.constraints
        ),
        completeness=tuple(replace(k, tier="u1") for k in d.completeness),
    )
    names = NameMap(tiers={"t2": "u1", "t3": "u1"})
    got = only3("RR-83", names=names, dom=d, pr=replace(pair(), couplings=()))
    assert len(got) == 1 and "u1" in got[0].found and "tier" in got[0].where


def test_rr83_a_tier_entry_whose_target_no_domain_rule_carries():
    got = only3("RR-83", names=NameMap(tiers={"t3": "u9"}), dom=_domain_tier("t2"))
    assert "u9" in got[0].found


def test_rr83_one_to_one_counts_a_process_tier_read_as_itself():
    """t2 mapped to the domain tier `t1` while the process tier t1 is unmapped: two reach `t1`."""
    got = run3(names=NameMap(tiers={"t2": "t1"}))
    assert "RR-83" in ids(got)


def test_rr83_one_to_one_allows_one_tier_per_domain_tier():
    dom = _domain_tier("u1")
    got = run3(dom=dom, names=NameMap(tiers={"t3": "u1"}))
    assert got == (), [str(r) for r in got]


def test_rr83_several_names_may_map_to_one_target_in_the_record_type_and_check_parts():
    names = NameMap(record_types={"T5": "T1", "T6": "T1"}, checks={"k8": "c1", "k9": "c1"})
    assert run3(names=names) == ()


def test_rr83_an_entry_the_process_never_uses_is_accepted():
    """The ACE's settlement of open question 8: unused entries are allowed when their target exists."""
    names = NameMap(record_types={"unused": "T2"}, checks={"unused": "k1"})
    assert run3(names=names) == ()


def test_no_map_is_the_identity_and_the_default():
    assert pair().names == NameMap()
    assert NameMap().record_types == {} and NameMap().checks == {} and NameMap().tiers == {}
    assert run3(names=NameMap()) == run3()


# ---- the four reasons read through the map: RR-48, RR-51, RR-54, RR-55


def _status_type(name: str) -> ProcessOntology:
    o = base_process()
    return replace(
        o, status_schemes=(StatusScheme((name,), ("s0", "s1", "s2"), "s0"), *o.status_schemes[1:])
    )


def _xp_free_pair():
    return replace(
        pair(),
        state_fields=(),
        guards=(GuardDecl("g1", asks=(Ask("findings-of-check", check="c1"),)),),
        couplings=(),
    )


def test_rr48_a_status_bearing_type_unmapped_and_unresolved():
    got = only3("RR-48", proc=_status_type("S1"), pr=_xp_free_pair())
    assert got[0].found == unresolved("S1")


def test_rr48_a_status_bearing_type_mapped_to_a_domain_type_is_accepted():
    assert (
        run3(proc=_status_type("S1"), pr=_xp_free_pair(), names=NameMap(record_types={"S1": "T1"}))
        == ()
    )


def test_rr48_a_status_bearing_type_mapped_to_a_missing_type():
    got = run3(
        proc=_status_type("S1"), pr=_xp_free_pair(), names=NameMap(record_types={"S1": "T9"})
    )
    assert ids(got) == {"RR-48", "RR-83"}


def test_x_p_fields_are_not_read_through_the_map():
    """The ACE's settlement of open question 9: a pairing writes X_P fields in its domain's names."""
    pr = replace(pair(), state_fields=(("S1", "f2"),))
    got = run3(pr=pr, names=NameMap(record_types={"S1": "T1"}))
    assert ids(got) == {"RR-49"}


def _asking(check: str):
    g = GuardDecl(
        "g1", asks=(Ask("findings-of-check", check=check, status="s2", status_type="T1"),)
    )
    return replace(pair(), guards=(g,))


def test_rr51_a_check_unmapped_and_unresolved():
    got = only3("RR-51", pr=_asking("k9"))
    assert got[0].found == unresolved("k9")


def test_rr51_a_check_mapped_to_a_domain_check_is_accepted():
    assert run3(pr=_asking("k9"), names=NameMap(checks={"k9": "c1"})) == ()


def test_rr51_reads_the_check_part_only():
    got = run3(pr=_asking("k9"), names=NameMap(record_types={"k9": "T1"}))
    assert "RR-51" in ids(got)


def _domain_tier(tier: str, sense: str = "soft", id_: str = "c3"):
    d = domain()
    return replace(
        d,
        constraints=tuple(
            replace(c, tier=tier, sense=sense) if c.id == id_ else c for c in d.constraints
        ),
    )


def test_rr54_a_domain_tier_that_no_process_tier_reaches():
    got = only3("RR-54", dom=_domain_tier("u1"))
    assert got[0].found == unresolved("u1")


def test_rr54_a_domain_tier_reached_through_the_tier_part_is_accepted():
    assert run3(dom=_domain_tier("u1"), names=NameMap(tiers={"t3": "u1"})) == ()


def test_rr54_a_process_tier_with_an_entry_is_read_only_as_its_target():
    """t3 mapped to u1: a domain rule naming `t3` is reached by no process tier."""
    got = run3(names=NameMap(tiers={"t3": "u1"}))
    assert "RR-54" in ids(got)
    (r,) = [r for r in got if r.id == "RR-54"]
    assert r.found == unresolved("t3")


def test_rr55_a_hard_constraint_whose_tier_reaches_a_waivable_process_tier():
    """The domain names t2 `u2`; c3 is made hard at `u2`, which reaches the waivable process tier t2."""
    d = domain()
    d = replace(
        d,
        constraints=tuple(
            replace(c, tier="u2")
            if c.id == "c1"
            else replace(c, tier="u2", sense="hard")
            if c.id == "c3"
            else c
            for c in d.constraints
        ),
        completeness=tuple(replace(k, tier="u2") for k in d.completeness),
    )
    pr = replace(pair(), couplings=())
    got = only3("RR-55", dom=d, pr=pr, names=NameMap(tiers={"t2": "u2"}))
    assert "u2" in got[0].found and "t2" in got[0].found
    fixed = replace(
        d, constraints=tuple(replace(c, tier="t1") if c.id == "c3" else c for c in d.constraints)
    )
    assert run3(dom=fixed, pr=pr, names=NameMap(tiers={"t2": "u2"})) == ()


def test_rr55_the_process_tier_found_through_the_map_decides():
    """The domain tier is named `t1` (blocking, not waivable, in the process side), but the tier part sends
    the waivable t2 to it, so a hard rule naming `t1` carries t2's statements."""
    dom = _domain_tier("t1", sense="hard")
    names = NameMap(tiers={"t2": "t1", "t1": "x"})
    got = run3(dom=dom, names=names)
    assert "RR-55" in ids(got)


@pytest.mark.parametrize("part", ["record_types", "checks", "tiers"])
def test_the_map_renames_nothing_in_either_ontology(part):
    o, d = base_process(), domain()
    run3(proc=o, dom=d, names=NameMap(**{part: {"x": "y"}}))
    assert o == base_process() and d == domain()


def test_an_unused_tier_entry_with_a_valid_target_is_accepted():
    assert run3(dom=_domain_tier("u1"), names=NameMap(tiers={"t3": "u1", "nobody": "t2"})) == ()


def test_the_domain_tier_part_ignores_constraints_with_no_tier():
    d = domain()
    d = replace(
        d,
        constraints=(
            *d.constraints,
            Constraint("c9", "field-presence", None, "soft", ("T2",), (("T2", "f1"),)),
        ),
    )
    assert ids(run3(dom=d)) == set()  # no tier is RR-42 of check 2, not check 3's
