"""WP5c R-20: the three worked examples run as tests and give the outcomes their documents state.

1. The coupling form's example (`docs/contracts/coupling-constraints.md`, "Worked example"): SCAT's
   `requiredFrom`, run on SCAT's real pairing through the composing entry.
2. The assembly checks' example (`docs/contracts/assembly-checks.md`, "Worked example"): a tiered severity with a
   waiver, declared as the document lists it, accepted by assembly, then with the one change each of its table
   makes and the reason each gives, and the per-action half of its table.
3. The process contract's example (`docs/contracts/process-contract.md`, "Worked example"): SCAT's guard on the top
   status, and the waiver of the second example.
"""

from dataclasses import replace

import pytest
from scat_tools import coupling
from scat_tools import pairing as scat
from scat_tools.process import instance

from byoo.assembly import Pairing, assemble, check
from byoo.assembly.domain import Constraint, DomainDeclaration, FieldDecl, TypeDecl
from byoo.assembly.pair import PairDeclaration
from byoo.assembly.tiers import TierDecl, TierDeclaration
from byoo.coupling import Coupling, Finding, evaluate_as_if
from byoo.process import (
    Action,
    Attachment,
    Attribute,
    Attribution,
    Citation,
    Effect,
    Enforcement,
    GuardRegistry,
    GuardVerdict,
    PermissionRule,
    Permitted,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
)
from byoo.tiers import Finding as WaiverFinding
from byoo.tiers import InMemoryLedger, WaiverRule, apply_waivers

SCAT_TOOL = assemble(scat.PAIRING)
T0 = "2026-01-01T00:00:00+00:00"
LATER = "2026-06-01T00:00:00+00:00"
LAPSED = "2026-09-01T00:00:00+00:00"
EXPIRY = "2026-07-01T00:00:00+00:00"

# ---- 1. the coupling form: SCAT's `requiredFrom`

DESCRIPTION = coupling.FIELD_CONSTRAINT["description"]
OTHER_FIVE = ("type", "status", "title", "narrative", "node")


def test_worked_example_coupling_description_is_silent_at_stub_a_warning_at_draft_an_error_at_done():
    ev = SCAT_TOOL.evaluator()
    got = {
        s: [g.tier for g in ev.evaluate([Finding(DESCRIPTION, "p")], lambda _r, s=s: s)]
        for s in ("stub", "draft", "done")
    }
    assert got == {"stub": [], "draft": ["warning"], "done": ["error"]}


@pytest.mark.parametrize("key", OTHER_FIVE)
def test_worked_example_coupling_the_other_five_fields_are_an_error_at_every_status(key):
    ev = SCAT_TOOL.evaluator()
    for s in ("stub", "draft", "done"):
        got = ev.evaluate([Finding(f"field:{key}", "p")], lambda _r, s=s: s)
        assert [(g.tier, g.status) for g in got] == [("error", s)]


def test_worked_example_coupling_setting_done_is_judged_as_if_done_and_the_status_stays():
    ev = SCAT_TOOL.evaluator()
    recorded = {"p": "draft"}
    got = evaluate_as_if(ev, [Finding(DESCRIPTION, "p")], recorded.get, "p", "done")
    assert [(g.tier, g.status, g.law) for g in got] == [("error", "done", "ld-SCAT-FIELD")]
    assert recorded == {"p": "draft"}  # the question changed no status (CC-5, CC-7)
    # the page's own status is still read as draft by the same evaluator
    assert [g.tier for g in ev.evaluate([Finding(DESCRIPTION, "p")], recorded.get)] == ["warning"]


def test_worked_example_coupling_its_declarations_are_accepted_by_assembly_check_3():
    outcome = check(scat.PAIRING)
    assert outcome.accepted and outcome.check3_ran
    kinds = {(c.constraint, c.kind) for c in scat.PAIRING.pair.couplings}
    assert (DESCRIPTION, "threshold") in kinds and (DESCRIPTION, "ladder") in kinds


# ---- 2. the assembly checks: a tiered severity with a waiver (ANT's practice, as the document declares it)

T1, T2, T3 = "tier-1", "tier-2", "tier-3"


def _rule(tier: str) -> WaiverRule:
    """A waiver rule on `waive` (PC-29, RR-85): its justification and the parameters naming the finding."""
    return WaiverRule(tier, "waive", "justification", None, "rule", "record")


def ant(*, base_enforced: bool = False, hard_tier: str = T1, couplings=()) -> Pairing:
    outside = Enforcement.BASE if base_enforced else Enforcement.OUTSIDE
    process = ProcessOntology(
        roles=(Role("ethnographer", RoleKind.PERSON), Role("mechanism", RoleKind.MACHINE)),
        # WP6b-1: the waiver appends to X_P only (P-1), so it lists no written type (RR-84); WP6b-A6b: it
        # carries the justification its waiver rule names, required and landing in X_P (RR-85)
        actions=(
            Action(
                "waive",
                Effect.PROCESS_RECORD,
                attachments=(Attachment("justification", Attribution.REQUIRED, lands=True),),
            ),
        ),
        permissions=(
            PermissionRule("ethnographer", "waive", allow=True, enforcement=outside),
            PermissionRule(
                "mechanism",
                "waive",
                allow=False,
                reason="a machine does not decide what to excuse",
                enforcement=outside,
            ),
        ),
        # WP6b-1: the when-and-why attributes check 1 requires (RR-80), citing this example's declarations
        attributes=(
            Attribute(
                "who-acts",
                "A person waives; the machine role does not.",
                (Citation("role", ("ethnographer",)), Citation("role", ("mechanism",))),
            ),
            Attribute(
                "what-is-carried",
                "A waiver is the ethnographer's, by the permission rule.",
                (Citation("permission rule", ("ethnographer", "waive")),),
            ),
            Attribute(
                "how-deep",
                "Findings are graded in three tiers; the second may be waived.",
                (Citation("tier", (T1,)), Citation("tier", (T2,))),
            ),
            Attribute(
                "what-is-signed",
                silent=True,
                reason="the example declares no attestation",
            ),
        ),
    )
    types = (
        TypeDecl(
            "relation",
            identity="by key",
            fields=tuple(
                FieldDecl(k, "reference", target="claim", role=k, cardinality="exactly-one")
                for k in ("source", "target", "witness")
            ),
        ),
        TypeDecl(
            "claim",
            identity="by key",
            fields=(
                FieldDecl("text", "text"),
                # status-like words on a field are an ordinary domain claim, not process state (DC-13)
                FieldDecl("stance", "value-set", value_set="claim.stance"),
            ),
        ),
    )
    domain = DomainDeclaration(
        types=types,
        value_sets={"claim.stance": ("proposed", "confirmed", "withdrawn")},
        constraints=(
            Constraint(
                "relation-complete",
                "reference-cardinality",
                hard_tier,
                "hard",
                ("relation",),
                (("relation", "source"), ("relation", "target"), ("relation", "witness")),
            ),
            Constraint(
                "claim-has-text", "field-presence", T2, "soft", ("claim",), (("claim", "text"),)
            ),
        ),
    )
    tiers = TierDeclaration(
        tiers=(
            TierDecl(T1, blocks=True, waivable=False, advisory=False),
            TierDecl(T2, blocks=False, waivable=True, advisory=False),
            TierDecl(T3, blocks=False, waivable=False, advisory=True),
        ),
        waiver_rules=(_rule(T2),),
    )
    return Pairing(
        process,
        domain,
        tiers,
        PairDeclaration(operations=frozenset({"waive"}), couplings=couplings),
    )


def only(p: Pairing, code: str) -> None:
    got = check(p).reasons
    assert {r.id for r in got} == {code}, [str(r) for r in got]


def test_worked_example_assembly_accepts_the_declarations():
    outcome = check(ant())
    assert outcome.accepted and outcome.check3_ran, [str(r) for r in outcome.reasons]
    assert isinstance(assemble(ant()).tier_set().tier(T3).advisory, bool)


def test_worked_example_assembly_a_waiver_rule_for_the_blocking_tier_is_rejected_rr_27():
    p = ant()
    only(replace(p, tiers=replace(p.tiers, waiver_rules=(_rule(T2), _rule(T1)))), "RR-27")


def test_worked_example_assembly_dropping_the_waivable_tiers_rule_is_rejected_rr_26():
    p = ant()
    only(replace(p, tiers=replace(p.tiers, waiver_rules=())), "RR-26")


def test_worked_example_assembly_a_hard_constraint_with_the_waivable_tier_is_rejected_rr_55():
    only(ant(hard_tier=T2), "RR-55")


def test_worked_example_assembly_a_waiver_declared_as_a_coupling_is_rejected_rr_61():
    waiver_as_coupling = Coupling(
        "lower-if-waived",
        "waiver",
        "claim-has-text",
        "claim",
        reason="a finding is lowered because a waiver exists",
    )
    got = check(ant(couplings=(waiver_as_coupling,))).reasons
    assert "RR-61" in {r.id for r in got}


def test_worked_example_assembly_per_action_a_tier_1_finding_cannot_be_waived_and_stays_reported():
    tool = assemble(ant())
    ledger = InMemoryLedger()
    blocking = WaiverFinding("relation-complete", "r1", T1)
    got = tool.waiver_desk(ledger).waive("ethnographer", blocking, "I know it", "ann", T0)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE
    assert got.required and got.found and got.where  # a reason (PC-25)
    (reported,) = apply_waivers([blocking], ledger, tool.tier_set(), at=LATER)
    assert reported.waived is False  # the finding stays reported


def test_worked_example_assembly_per_action_a_tier_2_waiver_is_appended_and_lapses_at_its_expiry():
    tool = assemble(ant())
    ledger = InMemoryLedger()
    soft = WaiverFinding("claim-has-text", "c1", T2)
    waiver = tool.waiver_desk(ledger).waive(
        "ethnographer", soft, "the text is in the archive, verbatim", "ann", T0, EXPIRY
    )
    assert (
        waiver.justification == "the text is in the archive, verbatim" and waiver.expires == EXPIRY
    )
    assert ledger.query("claim-has-text", "c1") == (waiver,)
    (now,) = apply_waivers([soft], ledger, tool.tier_set(), at=LATER)
    assert now.waived and now.waiver_id == waiver.id
    (lapsed,) = apply_waivers([soft], ledger, tool.tier_set(), at=LAPSED)
    assert lapsed.waived is False  # the expiry has passed: treated as none


def test_worked_example_assembly_per_action_the_machine_role_is_refused_or_only_recorded():
    soft = WaiverFinding("claim-has-text", "c1", T2)
    # where the base enforces the rule: refused, not permitted for this role (PC-22)
    got = assemble(ant(base_enforced=True)).waiver_desk().waive("mechanism", soft, "x", "bot", T0)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_PERMITTED
    # where the harness holds it (as the document declares it): the base only records the rule
    outside = assemble(ant()).permissions().check("mechanism", "waive")
    assert isinstance(outside, Permitted) and [r.role for r in outside.recorded] == ["mechanism"]


# ---- 3. the process contract: SCAT's guard on the top status, and the waiver of the second example


class _Page:
    """What the guard is handed: a page and the status the evaluator reads for it."""

    def __init__(self, status: str):
        self.status = status


def _done_guard(tool):
    ev = tool.evaluator()

    def guard(page: _Page) -> GuardVerdict:
        # the page is judged as if it were `done` before the change (PC-19); its recorded status is untouched
        graded = evaluate_as_if(
            ev, [Finding(DESCRIPTION, "p")], lambda _r: page.status, "p", instance.TOP
        )
        errors = tuple(g for g in graded if g.tier == "error")
        return GuardVerdict(
            not errors,
            f"{len(errors)} error(s) would stand at status {instance.TOP}",
            "no error at that status",
            errors,
        )

    return GuardRegistry({instance.DONE_CHECK: guard})


def test_worked_example_process_the_status_values_and_the_status_bearing_type():
    scheme = instance.STATUS_SCHEME
    assert scheme.values == ("stub", "draft", "done") and scheme.initial == "stub"
    assert "narrative" in scheme.record_types


def test_worked_example_process_a_change_to_done_is_declared_with_the_coder_as_decider_and_a_guard():
    (change,) = (c for c in scat.PAIRING.process.status_changes if c.id == "reach-done")
    assert (change.to, change.decider, change.guard) == (instance.TOP, "coder", instance.DONE_CHECK)


def test_worked_example_process_the_assistant_may_propose_and_may_not_decide():
    got = SCAT_TOOL.status_gate().decide(
        "set_status", "draft", instance.TOP, role=instance.ASSISTANT, subject=None
    )
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_PERMITTED


def test_worked_example_process_the_change_is_admitted_from_draft_and_refused_while_a_finding_stands():
    assert not isinstance(SCAT_TOOL.admissibility().check("set_status", status="draft"), Refusal)
    gate = SCAT_TOOL.status_gate(_done_guard(SCAT_TOOL))
    page = _Page("draft")
    got = gate.decide("set_status", "draft", instance.TOP, role="coder", subject=page)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.GUARD_FAILED
    # the refusal says which rule fired, where, and what is required (PC-25)
    assert got.where == "status change reach-done: draft to done"
    assert got.found and got.required == "no error at that status"
    assert [(g.constraint, g.law) for g in got.detail] == [(DESCRIPTION, "ld-SCAT-FIELD")]
    assert page.status == "draft"  # the recorded status is unchanged by the question


def test_worked_example_process_a_text_change_that_keeps_the_top_status_is_a_declared_exemption():
    assert instance.keeps_status("merge", instance.TOP) and instance.keeps_status(
        "rename", instance.TOP
    )
    assert instance.refuses_status("record_edge", instance.TOP)  # the locks refuse the others


def test_worked_example_process_the_waiver_of_the_second_example_is_the_one_run_above():
    """ANT, one finding with a waiver: tier-2 waived by the ethnographer with a justification and an expiry,
    tier-1 refused with a reason; the harness enforces, not the base (the tests of the assembly example)."""
    tool = assemble(ant())
    desk = tool.waiver_desk()
    ok = desk.waive(
        "ethnographer", WaiverFinding("claim-has-text", "c1", T2), "why", "ann", T0, EXPIRY
    )
    refused = desk.waive(
        "ethnographer", WaiverFinding("relation-complete", "r1", T1), "why", "ann", T0
    )
    assert ok.expires == EXPIRY and refused.kind is RefusalKind.NOT_WAIVABLE
    enforced = [r.enforcement for r in tool.pairing.process.permissions]
    assert enforced == [Enforcement.OUTSIDE, Enforcement.OUTSIDE]
