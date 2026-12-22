"""WP5c R-18: check 3 of assembly, the pair (AX-15 to AX-20, RR-48 to RR-70 and the amendments RR-71, RR-73).

One test per reason, named by it and by the broken instance (`BI-n` of docs/contracts/assembly-checks.md)
that raises it. Each broken instance is the accepted pair with one change, so each test asserts that the
reason named is the only one raised. Names are the neutral ones of the document (stages A, B; roles R1, M1;
statuses s0 < s1 < s2; types T1, T2; tiers t1, t2, t3).

RR-67 (BI-69) and the aggregation half of RR-60 (its rung half is BI-62) use the derived aggregate of
WP5c-U3 (CC-6): a pair declares a derived value `d1` and an aggregate coupling over it.
"""

import importlib.util
from dataclasses import replace
from pathlib import Path

from rdflib import Namespace

from byoo.assembly.domain import (
    Completeness,
    Constraint,
    DomainDeclaration,
    FieldDecl,
    TypeDecl,
    check_domain,
    declaration_from,
)
from byoo.assembly.pair import Ask, GuardDecl, PairDeclaration, check_pair
from byoo.assembly.reason import Rejection
from byoo.assembly.tiers import TierDecl, TierDeclaration, check_tiers
from byoo.coupling import Coupling, Rung
from byoo.domain import load_domain
from byoo.process import (
    REQUIRED_KEYS,
    Action,
    Attachment,
    Attribute,
    Attribution,
    Citation,
    Direction,
    Effect,
    Exemption,
    PredicateKind,
    ProcessOntology,
    Role,
    RoleKind,
    StatusChange,
    StatusScheme,
    Transition,
    check_process,
)
from byoo.tiers import WaiverRule

ROOT = Path(__file__).resolve().parents[2]
SHELF = ROOT / "tests/domain/data/shelf.ttl"

T1 = TierDecl("t1", blocks=True, waivable=False, advisory=False)
T2 = TierDecl("t2", blocks=False, waivable=True, advisory=False)
T3 = TierDecl("t3", blocks=False, waivable=False, advisory=True)
# WP6b-A6b: the waiver rule names its waive action (a7), its justification and parameters (RR-85, now
# judged by `check()`)
WAIVER = WaiverRule("t2", "a7", "j", None, "rule", "record")
TIERS = TierDeclaration(tiers=(T1, T2, T3), waiver_rules=(WAIVER,))


def process() -> ProcessOntology:
    return ProcessOntology(
        roles=(Role("R1", RoleKind.PERSON), Role("M1", RoleKind.MACHINE)),
        unrecorded="U",
        stages=("A", "B"),
        transitions=(
            Transition("t0", "U", "A", PredicateKind.PERSON, "R1", Direction.START, "go"),
            Transition(
                "t1", "A", "B", PredicateKind.PERSON, "R1", Direction.FORWARD, "on", guard="g1"
            ),
        ),
        status_schemes=(
            StatusScheme(("T1",), ("s0", "s1", "s2"), "s0"),
            StatusScheme(("T3",), ("p0", "p1"), "p0"),
        ),
        status_changes=(StatusChange("c1", "s0", "s1", "R1", guard="g1"),),
        # the written types (RR-84) and the attributes (RR-80) check 1 requires since WP6b-1
        actions=(
            Action("a1", Effect.RECORD, writes=("T1",)),
            Action("a2", Effect.STATUS, writes=("T1",)),
            Action("a3", Effect.READ),
            Action("a6", Effect.STAGE),
            # WP6b-A6b: the waive action of t2's rule, appending its justification to X_P only (PC-13)
            Action(
                "a7",
                Effect.PROCESS_RECORD,
                attachments=(Attachment("j", Attribution.REQUIRED, lands=True),),
            ),
        ),
        exemptions=(Exemption("a1", "s2"),),
        attributes=tuple(
            Attribute(k, "R1 does it.", (Citation("role", ("R1",)),)) for k in REQUIRED_KEYS
        ),
    )


def domain() -> DomainDeclaration:
    def t(key: str, *fields: str) -> TypeDecl:
        return TypeDecl(key, identity="by key", fields=tuple(FieldDecl(f, "text") for f in fields))

    return DomainDeclaration(
        types=(t("T1", "f1", "f2"), t("T2", "f1"), t("T3", "f1")),
        constraints=(
            Constraint(
                "c1",
                "field-presence",
                tier="t2",
                sense="soft",
                types=("T1",),
                fields=(("T1", "f1"),),
            ),
            Constraint(
                "c2",
                "field-presence",
                tier="t1",
                sense="hard",
                types=("T1",),
                fields=(("T1", "f2"),),
            ),
            Constraint(
                "c3",
                "field-presence",
                tier="t3",
                sense="soft",
                types=("T2",),
                fields=(("T2", "f1"),),
            ),
        ),
        completeness=(Completeness("k1", "completeness-coverage", types=("T1", "T2"), tier="t2"),),
    )


def threshold(id: str, constraint: str, at: str, type_: str = "T1", **kw) -> Coupling:
    return Coupling(id, "threshold", constraint, type_, reason="from a status", threshold=at, **kw)


def ladder(id: str, constraint: str, rungs: list[tuple[str, str | None]], type_="T1") -> Coupling:
    return Coupling(
        id,
        "ladder",
        constraint,
        type_,
        reason="graded by status",
        ladder=tuple(Rung(s, t) for s, t in rungs),
    )


def pair() -> PairDeclaration:
    return PairDeclaration(
        state_fields=(("T1", "f2"),),
        operations=frozenset({"a1"}),
        guards=(
            GuardDecl(
                "g1",
                asks=(Ask("findings-of-check", check="c1", status="s2", status_type="T1"),),
            ),
        ),
        couplings=(threshold("k1", "c1", "s1"),),
    )


def aggregate(id: str = "ag", derived: str = "d1", tier: str | None = "t3") -> Coupling:
    """CC-6: the derived value `derived`, the least advanced status of the T1 records that assert it."""
    return Coupling(
        id, "aggregate", derived, "T1", reason="least advanced of the asserting records", tier=tier
    )


def ids(reasons: tuple[Rejection, ...]) -> set[str]:
    return {r.id for r in reasons}


def run(proc=None, dom=None, tiers=TIERS, pr=None) -> tuple[Rejection, ...]:
    return check_pair(
        proc if proc is not None else process(),
        dom if dom is not None else domain(),
        tiers,
        pr if pr is not None else pair(),
    )


def only(rr: str, proc=None, dom=None, tiers=TIERS, pr=None) -> tuple[Rejection, ...]:
    reasons = run(proc, dom, tiers, pr)
    assert ids(reasons) == {rr}, [str(r) for r in reasons]
    for r in reasons:
        text = str(r)
        assert text.startswith(f"{rr}: found ") and "; at check 3, pair, " in text
        assert text.index("found ") < text.index("; at ") < text.index("; required ")
        assert r.found and r.where and r.required
    return reasons


def with_pair(**changes) -> PairDeclaration:
    return replace(pair(), **changes)


def with_constraint(dom: DomainDeclaration, id: str, **changes) -> DomainDeclaration:
    cs = tuple(replace(c, **changes) if c.id == id else c for c in dom.constraints)
    return replace(dom, constraints=cs)


# ---- the base is itself well formed on every side, and accepted ----


def test_the_base_is_well_formed_on_all_three_sides_and_the_pair_is_accepted():
    assert check_process(process(), ()) == ()
    assert check_domain(domain()) == ()
    assert check_tiers(TIERS) == ()
    assert run() == ()


def test_a_pair_with_no_coupling_is_accepted():
    """CC-1: no coupling declared is two independent factors and is accepted."""
    assert run(pr=with_pair(couplings=())) == ()


def test_a_pair_with_no_status_bearing_type_is_accepted():
    """PC-2 in the negative: a pairing may list no process-state field and no status-bearing type."""
    proc = replace(process(), status_schemes=(), status_changes=(), exemptions=())
    proc = replace(proc, actions=(Action("a1", Effect.RECORD), Action("a3", Effect.READ)))
    assert (
        run(
            proc=proc,
            pr=with_pair(
                state_fields=(),
                couplings=(),
                guards=(GuardDecl("g1", asks=(Ask("findings-of-check", check="c1"),)),),
            ),
        )
        == ()
    )


def test_message_form_names_found_where_required():
    schemes = process().status_schemes + (StatusScheme(("T5",), ("s0",), "s0"),)
    r = only("RR-48", proc=replace(process(), status_schemes=schemes))[0]
    text = str(r)
    assert text.startswith("RR-48: found ") and "check 3, pair" in r.where and "T5" in r.where
    assert "; required " in text


# ---- AX-15: process names exist in the domain ----


def test_rr48_bi50_status_bearing_type_the_domain_lacks():
    """Elements: AX-15."""
    schemes = process().status_schemes + (StatusScheme(("T5",), ("s0", "s1"), "s0"),)
    reasons = only("RR-48", proc=replace(process(), status_schemes=schemes))
    assert len(reasons) == 1 and "T5" in reasons[0].found


def test_rr49_bi51_process_state_field_the_type_lacks():
    """Elements: AX-15."""
    reasons = only("RR-49", pr=with_pair(state_fields=(("T1", "status"),)))
    assert "status" in reasons[0].found and "T1" in reasons[0].found
    only("RR-49", pr=with_pair(state_fields=(("T9", "status"),)))


# ---- AX-16: actions have operations ----


def test_rr50_bi52_action_without_an_operation():
    """Elements: AX-16."""
    proc = replace(process(), actions=process().actions + (Action("a3x", Effect.RECORD),))
    reasons = only("RR-50", proc=proc)
    assert len(reasons) == 1 and "a3x" in reasons[0].where


def test_rr50_an_action_that_only_reads_or_moves_state_needs_no_operation():
    """Elements: AX-16."""
    assert run(pr=with_pair(operations=frozenset({"a1"}))) == ()  # a2 status, a3 read, a6 stage


# ---- AX-17: guards and readers ask what the domain offers ----


def test_rr51_bi53_guard_on_a_check_that_does_not_exist():
    """Elements: AX-17."""
    ask = Ask("findings-of-check", check="c9")
    reasons = only("RR-51", pr=with_pair(guards=(GuardDecl("g1", asks=(ask,)),)))
    assert "c9" in reasons[0].found and "g1" in reasons[0].where


def test_rr51_a_reader_is_judged_as_a_guard_is():
    """Elements: AX-17."""
    ask = Ask("findings-of-check", check="c9")
    only("RR-51", pr=with_pair(guards=pair().guards + (GuardDecl("r1", "reader", (ask,)),)))


def test_rr51_a_completeness_rule_is_a_check_the_domain_offers():
    """Elements: AX-17."""
    ask = Ask("findings-of-check", check="k1")
    assert run(pr=with_pair(guards=(GuardDecl("g1", asks=(ask,)),))) == ()


def test_rr52_bi54_guard_that_asks_a_forbidden_question_or_writes():
    """Elements: AX-17."""
    only("RR-52", pr=with_pair(guards=(GuardDecl("g1", writes=True),)))
    only(
        "RR-52",
        pr=with_pair(guards=(GuardDecl("g1", asks=(Ask("rewrite-the-record", check="c1"),)),)),
    )


def test_rr52_each_of_the_four_permitted_questions_is_accepted():
    """Elements: AX-17."""
    asks = (
        Ask("findings-of-check", check="c1"),
        Ask("findings-of-scope"),
        Ask("count-by-status", status_type="T1"),
        Ask("finding-at-severity"),
    )
    assert run(pr=with_pair(guards=(GuardDecl("g1", asks=asks),))) == ()


def test_rr53_bi55_guard_under_a_foreign_status():
    """Elements: AX-17."""
    ask = Ask("findings-of-check", check="c1", status="s7", status_type="T1")
    reasons = only("RR-53", pr=with_pair(guards=(GuardDecl("g1", asks=(ask,)),)))
    assert "s7" in reasons[0].found


def test_rr53_a_status_of_another_types_set_is_foreign():
    """Elements: AX-17."""
    ask = Ask("findings-of-check", check="c1", status="p1", status_type="T1")
    only("RR-53", pr=with_pair(guards=(GuardDecl("g1", asks=(ask,)),)))


def test_rr73_bi75_transition_or_status_change_names_a_guard_nobody_supplies():
    """Elements: AX-17."""
    tr = process().transitions
    moved = (tr[0], replace(tr[1], guard="g9"))
    reasons = only("RR-73", proc=replace(process(), transitions=moved))
    assert "g9" in reasons[0].found and "t1" in reasons[0].where
    sc = replace(process().status_changes[0], guard="g9")
    reasons = only("RR-73", proc=replace(process(), status_changes=(sc,)))
    assert "c1" in reasons[0].where


def test_rr53_without_a_status_type_the_status_must_be_in_some_set():
    """With no type named, any type's set will do, and a status in none of them is foreign.

    Elements: AX-17.
    """
    foreign = Ask("findings-of-check", check="c1", status="s7")
    only("RR-53", pr=with_pair(guards=(GuardDecl("g1", asks=(foreign,)),)))
    for status in ("s1", "p1"):  # a member of T1's set, a member of T3's set
        ask = Ask("findings-of-check", check="c1", status=status)
        assert run(pr=with_pair(guards=(GuardDecl("g1", asks=(ask,)),))) == ()


# ---- AX-18: tiers agree across the two sides ----


def test_rr54_bi56_constraint_tier_the_process_does_not_declare():
    """Elements: AX-18."""
    reasons = only("RR-54", dom=with_constraint(domain(), "c3", tier="t9"))
    assert "t9" in reasons[0].found and "c3" in reasons[0].where


def test_rr54_a_completeness_rule_tier_the_process_does_not_declare():
    """Elements: AX-18."""
    rule = replace(domain().completeness[0], tier="t9")
    only("RR-54", dom=replace(domain(), completeness=(rule,)))


def test_rr55_bi57_hard_constraint_with_a_waivable_tier():
    """Elements: AX-18."""
    reasons = only("RR-55", dom=with_constraint(domain(), "c2", tier="t2"))
    assert "c2" in reasons[0].where


def test_rr55_a_hard_constraint_with_an_advisory_tier():
    """Elements: AX-18."""
    only("RR-55", dom=with_constraint(domain(), "c2", tier="t3"))


def test_rr55_a_hard_constraint_on_a_tier_that_blocks_and_is_waivable():
    """Blocking is not enough: a tier that blocks and can be waived could still hide a violation.

    Elements: AX-18.
    """
    t4 = TierDecl("t4", blocks=True, waivable=True, advisory=False)
    tiers = TierDeclaration(
        tiers=(T1, T2, T3, t4), waiver_rules=(WAIVER, replace(WAIVER, tier="t4"))
    )
    assert check_tiers(tiers) == ()
    only("RR-55", dom=with_constraint(domain(), "c2", tier="t4"), tiers=tiers)


def test_rr55_a_soft_constraint_may_carry_a_blocking_tier_c1():
    """The ACE's call C-1: the restriction runs one way. A soft constraint is not restricted.

    Elements: AX-18.
    """
    assert run(dom=with_constraint(domain(), "c1", tier="t1")) == ()
    assert run(dom=with_constraint(domain(), "c3", tier="t1")) == ()


# ---- AX-19: coupling constraints are well formed (through byoo.coupling.validate) ----


def test_rr56_bi58_two_couplings_with_one_id():
    """Elements: AX-19."""
    cs = (threshold("k1", "c1", "s1"), threshold("k1", "c2", "s1"))
    reasons = only("RR-56", pr=with_pair(couplings=cs))
    assert len(reasons) == 1 and "k1" in reasons[0].where


def test_rr57_bi59_coupling_on_an_undeclared_constraint():
    """Elements: AX-19."""
    only("RR-57", pr=with_pair(couplings=(threshold("k1", "c9", "s1"),)))


def test_rr57_a_completeness_rule_is_a_domain_constraint_a_law_may_act_on():
    """Elements: AX-19."""
    assert run(pr=with_pair(couplings=(threshold("kc", "k1", "s1"),))) == ()


def test_rr58_bi60_coupling_on_a_type_without_status():
    """Elements: AX-19."""
    only("RR-58", pr=with_pair(couplings=(threshold("k1", "c1", "s1", type_="T2"),)))


def test_rr59_bi61_coupling_names_a_status_not_in_the_set():
    """Elements: AX-19."""
    reasons = only("RR-59", pr=with_pair(couplings=(threshold("k1", "c1", "s7"),)))
    assert "s7" in reasons[0].found


def test_rr60_bi62_rung_with_an_undeclared_tier():
    """Elements: AX-19."""
    only("RR-60", pr=with_pair(couplings=(ladder("k1", "c3", [("s1", "t5")]),)))


def test_rr60_an_aggregation_with_an_undeclared_tier():
    """The aggregation half of RR-60 (CC-6, CC-9): the tier an aggregation names must be declared.

    Elements: AX-19.
    """
    declared = with_pair(derived=frozenset({"d1"}), couplings=(aggregate(tier="t3"),))
    assert run(pr=declared) == ()
    reasons = only("RR-60", pr=replace(declared, couplings=(aggregate(tier="t5"),)))
    assert len(reasons) == 1
    assert reasons[0].found == "tier 't5'"
    assert reasons[0].where == "check 3, pair, coupling constraint ag"


def test_rr67_bi69_derived_value_written_by_an_action():
    """CC-9: a derived value is read-only, so no action may be declared to write it.

    Elements: AX-19.
    """
    written = with_pair(
        derived=frozenset({"d1"}), written_by={"d1": ("a1",)}, couplings=(aggregate(),)
    )
    reasons = only("RR-67", pr=written)
    assert len(reasons) == 1
    assert reasons[0].found == "d1 written by a1"
    assert reasons[0].where == "check 3, pair, d1 and a1"
    fixed = replace(written, written_by={})  # no action writes it any more
    assert run(pr=fixed) == ()


def test_rr61_bi63_coupling_kind_outside_the_closed_set():
    """A waiver is not a coupling (CC-10): a law that lowers a finding because a waiver exists.

    Elements: AX-19.
    """
    waive = replace(threshold("k1", "c3", "s1"), kind="waive")
    only("RR-61", pr=with_pair(couplings=(waive,)))


def test_rr62_bi64_coupling_in_the_wrong_direction():
    """Elements: AX-19."""
    wrong = replace(threshold("k1", "c3", "s1"), direction="domain-to-process")
    only("RR-62", pr=with_pair(couplings=(wrong,)))


def test_rr63_bi65_coupling_with_no_reason():
    """Elements: AX-19."""
    only("RR-63", pr=with_pair(couplings=(replace(threshold("k1", "c1", "s1"), reason=""),)))


def test_rr64_bi66_rung_stricter_than_the_own_tier():
    """Elements: AX-19."""
    cs = (threshold("k1", "c1", "s1"), ladder("k2", "c1", [("s2", "t1")]))
    only("RR-64", pr=with_pair(couplings=cs))


def test_rr65_bi67_two_rungs_at_one_status():
    """Elements: AX-19."""
    only("RR-65", pr=with_pair(couplings=(ladder("k1", "c3", [("s1", None), ("s1", "t3")]),)))


def test_rr66_bi68_silent_rung_above_the_threshold():
    """Elements: AX-19."""
    cs = (threshold("k1", "c1", "s1"), ladder("k2", "c1", [("s2", None)]))
    only("RR-66", pr=with_pair(couplings=cs))


def test_rr68_bi70_ladder_that_lowers_a_hard_constraint():
    """Elements: AX-19."""
    reasons = only("RR-68", pr=with_pair(couplings=(ladder("k1", "c2", [("s0", "t3")]),)))
    assert "t3" in reasons[0].found


def test_rr68_a_ladder_on_a_hard_constraint_is_silent_or_its_own_tier_c1():
    """Elements: AX-19."""
    own_or_silent = ladder("k1", "c2", [("s0", None), ("s1", "t1")])
    assert run(pr=with_pair(couplings=(own_or_silent,))) == ()


def test_rr71_bi73_second_law_of_one_kind_on_a_constraint():
    """Elements: AX-19."""
    cs = (threshold("k1", "c1", "s1"), threshold("k2", "c1", "s2"))
    reasons = only("RR-71", pr=with_pair(couplings=cs))
    assert len(reasons) == 1 and "k2" in reasons[0].where and "c1" in reasons[0].found
    lad = (ladder("k1", "c3", [("s1", "t3")]), ladder("k2", "c3", [("s2", "t3")]))
    only("RR-71", pr=with_pair(couplings=lad))


def test_rr71_bi73_threshold_and_ladder_that_read_the_status_of_different_types():
    """Elements: AX-19."""
    cs = (threshold("k1", "c1", "s1"), ladder("k2", "c1", [("p1", "t3")], type_="T3"))
    reasons = only("RR-71", pr=with_pair(couplings=cs))
    assert "T1" in reasons[0].found and "T3" in reasons[0].found


def test_rr71_one_threshold_and_one_ladder_on_one_constraint_are_accepted():
    """Elements: AX-19."""
    cs = (threshold("k1", "c1", "s1"), ladder("k2", "c1", [("s0", "t3"), ("s2", "t2")]))
    assert run(pr=with_pair(couplings=cs)) == ()


# ---- AX-20: closure, the part decidable from the declarations ----


def test_rr69_bi71_exemption_on_a_status_changing_action():
    """Elements: AX-20."""
    reasons = only("RR-69", proc=replace(process(), exemptions=(Exemption("a2", "s2"),)))
    assert "a2" in reasons[0].found
    only("RR-69", proc=replace(process(), exemptions=(Exemption("a6", "s2"),)))


def test_rr70_bi72_status_change_with_nothing_behind_it():
    """Elements: AX-20."""
    reasons = only("RR-70", proc=replace(process(), status_changes=()))
    assert len(reasons) == 1 and "a2" in reasons[0].where


def test_rr70_bi72_stage_change_with_nothing_behind_it():
    """Elements: AX-20."""
    reasons = only("RR-70", proc=replace(process(), transitions=()))
    assert len(reasons) == 1 and "a6" in reasons[0].where


# ---- reporting ----


def test_every_reason_is_reported_not_the_first():
    proc = replace(process(), exemptions=(Exemption("a2", "s2"),), status_changes=())
    dom = with_constraint(domain(), "c2", tier="t2")
    pr = with_pair(state_fields=(("T1", "status"),))
    assert ids(run(proc, dom, TIERS, pr)) == {"RR-49", "RR-55", "RR-69", "RR-70"}


def test_rr23_is_not_raised():
    """Plan mode (RR-23) is WP5f's: no pair declaration raises it."""
    everything = replace(process(), exemptions=(Exemption("a2", "s2"),), status_changes=())
    assert "RR-23" not in ids(run(everything))


# ---- the shelf fixture with WP5a's test pairing and a coupling is accepted ----


def _lab():
    path = ROOT / "tests/process/test_pairing_permissions.py"
    spec = importlib.util.spec_from_file_location("wp5a_test_pairing", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.LAB


def test_the_shelf_fixture_with_wp5a_test_pairing_and_a_coupling_is_accepted():
    lab = replace(
        _lab(),
        status_schemes=(StatusScheme(("book",), ("draft", "review", "sealed"), "draft"),),
    )
    shelf = declaration_from(load_domain(SHELF, Namespace("https://example.org/shelf#")))
    shelf = replace(
        shelf,
        constraints=(
            Constraint(
                "needs-title",
                "field-presence",
                tier="t1",
                sense="hard",
                types=("book",),
                fields=(("book", "title"),),
            ),
            Constraint(
                "needs-reviewer",
                "field-presence",
                tier="t2",
                sense="soft",
                types=("book",),
                fields=(("book", "reviewer"),),
            ),
        ),
    )
    pr = PairDeclaration(
        operations=frozenset({"record_edge", "stub"}),
        guards=(
            GuardDecl(
                "signed",
                asks=(
                    Ask(
                        "findings-of-check",
                        check="needs-reviewer",
                        status="sealed",
                        status_type="book",
                    ),
                ),
            ),
        ),
        couplings=(
            threshold("late", "needs-reviewer", "review", type_="book"),
            ladder("grade", "needs-title", [("draft", None), ("sealed", "t1")], type_="book"),
        ),
    )
    assert check_process(lab, ()) == () and check_domain(shelf) == () and check_tiers(TIERS) == ()
    reasons = check_pair(lab, shelf, TIERS, pr)
    assert reasons == (), [str(r) for r in reasons]
