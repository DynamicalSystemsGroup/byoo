"""WP5c R-19: the composing entry of assembly, and the one reason type of every check.

The entry (`byoo.assembly`) runs check 1 (the process half of WP5a, the tier half and the name check), check 2
(the domain) independently and reports every reason; it runs check 3 (the pair) only when checks 1 and 2
accepted their instances and says it ran, and says it did not run when they did not. It accepts or rejects and
never repairs; a pairing that passes all three yields the concrete tool.

The four outcomes (R-19): all three pass; a check 1 reason; a check 2 reason, with check 3 not run; a check 3
reason. The instances are the neutral ones of `test_check3.py` (stages A, B; roles R1, M1; types T1 to T3).

Also here: RR-74 and RR-75 (two roles, stages or actions of one name; two guards or readers of one name), the
assembly side of the gaps the review of WP5a found (WP5c-U10, item 5).
"""

from dataclasses import replace

import pytest
from test_check3 import TIERS, domain, pair, process

import byoo.process as bp
from byoo.assembly import ConcreteTool, Pairing, assemble, check, reason
from byoo.assembly.domain import check_domain
from byoo.assembly.names import check_names
from byoo.assembly.pair import GuardDecl, check_pair
from byoo.assembly.reason import AssemblyError, Rejection
from byoo.assembly.tiers import TierDecl, check_tiers
from byoo.coupling import Finding
from byoo.process import Action, Effect, Role, RoleKind, check_process


def good(**over) -> Pairing:
    return replace(Pairing(process(), domain(), TIERS, pair()), **over)


# ---- one reason type


def test_one_reason_type_every_check_returns_it():
    assert Rejection is bp.Rejection and AssemblyError is bp.AssemblyError
    assert not hasattr(reason, "Reason") and not hasattr(reason, "AssemblyRefused")
    bad_process = replace(process(), roles=())  # RR-6 and more, from check 1
    bad_domain = replace(domain(), types=(replace(domain().types[0], identity=None),))
    bad_tiers = replace(TIERS, waiver_rules=())  # RR-26
    for got in (
        check_process(bad_process, ()),
        check_domain(bad_domain),
        check_tiers(bad_tiers),
        check_names(replace(process(), stages=("A", "A"))),
        check_pair(process(), domain(), TIERS, replace(pair(), operations=frozenset())),
    ):
        assert got and all(type(r) is Rejection for r in got), got


def test_one_reason_four_fields_one_form_in_every_check():
    got = check(
        good(
            process=replace(process(), roles=()),
            domain=replace(domain(), types=(replace(domain().types[0], identity=None),)),
            tiers=replace(TIERS, waiver_rules=()),
        )
    ).reasons
    heads = {r.where.split(", ")[0] + ", " + r.where.split(", ")[1] for r in got}
    assert heads == {"check 1, process ontology", "check 2, domain ontology"}
    for r in got:
        text = str(r)
        assert text.startswith(f"{r.id}: found ") and r.found and r.where and r.required
        assert text.index("found ") < text.index("; at ") < text.index("; required ")
        assert text == f"{r.id}: found {r.found}; at {r.where}; required {r.required}."


def test_the_error_carries_the_same_reasons_as_the_report():
    err = AssemblyError((Rejection("RR-1", "f", "check 1, process ontology, x", "r"),))
    assert err.rejections[0].id == "RR-1" and str(err).startswith("RR-1: found f; at check 1")


# ---- the four outcomes of the entry


def test_outcome_all_three_pass_and_the_concrete_tool_comes_out():
    p = good()
    report = check(p)
    assert report.accepted and report.reasons == ()
    assert report.check3_ran is True
    assert "check 3, pair, ran" in str(report)
    tool = assemble(p)
    assert isinstance(tool, ConcreteTool) and tool.pairing is p
    # the tool is the base equipped: its engines read the pairing's declarations
    refused = tool.admissibility().check("a3", stage="A")  # the pairing's table has no entry for a3
    assert isinstance(refused, bp.Refusal) and refused.cause is bp.AdmissibilityCause.NO_ENTRY
    assert isinstance(tool.permissions().check("R1", "a1"), bp.Permitted)
    graded = tool.evaluator().evaluate([Finding("c1", "r1")], lambda r: "s1")
    assert [(g.tier, g.law, g.status) for g in graded] == [("t2", "k1", "s1")]
    assert tool.evaluator().evaluate([Finding("c1", "r1")], lambda r: "s0") == ()
    assert tool.tier_set().tier("t2").waivable and not tool.tier_set().tier("t1").waivable


def test_outcome_a_check_1_reason_is_reported_and_check_3_does_not_run():
    p = good(process=replace(process(), transitions=(replace(process().transitions[0], to="Z"),)))
    report = check(p)
    assert {r.id for r in report.reasons} >= {"RR-1"}
    assert all(r.where.startswith("check 1, process ontology, ") for r in report.check1)
    assert report.check3_ran is False and report.check3 is None
    assert "check 3, pair, did not run" in str(report)
    with pytest.raises(AssemblyError) as err:
        assemble(p)
    assert err.value.rejections == report.reasons
    assert "check 3, pair, did not run" in str(err.value)


def test_outcome_a_check_2_reason_and_check_3_is_not_run():
    broken = replace(
        domain(), types=(replace(domain().types[0], identity=None), *domain().types[1:])
    )
    # the pair is also broken (no operation for a1), but check 3 is not asked while a side is malformed
    p = good(domain=broken, pair=replace(pair(), operations=frozenset()))
    report = check(p)
    assert {r.id for r in report.reasons} == {"RR-30"}
    assert report.check1 == () and len(report.check2) == 1
    assert report.check3_ran is False and report.check3 is None
    assert "check 3, pair, did not run" in str(report)
    with pytest.raises(AssemblyError) as err:
        assemble(p)
    assert [r.id for r in err.value.rejections] == ["RR-30"]
    assert "did not run" in str(err.value)


def test_outcome_a_check_3_reason_after_check_3_ran():
    p = good(
        pair=replace(pair(), operations=frozenset())
    )  # RR-50: a1 changes a record, no operation
    report = check(p)
    assert report.check3_ran is True and "check 3, pair, ran" in str(report)
    assert {r.id for r in report.reasons} == {"RR-50"}
    assert report.check1 == () and report.check2 == ()
    with pytest.raises(AssemblyError) as err:
        assemble(p)
    assert err.value.rejections == report.reasons and "check 3, pair, ran" in str(err.value)


# ---- independence, order, and no repair


def test_checks_1_and_2_and_the_tier_half_are_independent_and_report_every_reason():
    p = good(
        process=replace(process(), transitions=(replace(process().transitions[0], to="Z"),)),
        domain=replace(
            domain(), types=(replace(domain().types[0], identity=None), *domain().types[1:])
        ),
        tiers=replace(TIERS, waiver_rules=()),  # RR-26: the tier half, part of check 1
    )
    report = check(p)
    ids = [r.id for r in report.reasons]
    assert {"RR-1", "RR-26", "RR-30"} <= set(ids)
    # check 1 (process, then its tier half) before check 2
    assert ids.index("RR-1") < ids.index("RR-26") < ids.index("RR-30")
    assert report.check3_ran is False


def test_the_entry_accepts_or_rejects_and_never_repairs():
    for p in (good(), good(pair=replace(pair(), operations=frozenset()))):
        before = repr(p)
        first = check(p)
        assert repr(p) == before  # nothing in the instance was changed
        assert check(p).reasons == first.reasons  # same answer again
    with pytest.raises(AssemblyError):
        assemble(good(pair=replace(pair(), operations=frozenset())))


def test_check_3_is_judged_on_what_checks_1_and_2_accepted():
    """A pair that check 3 would refuse is not even asked while its process side is malformed."""
    p = good(
        process=replace(process(), transitions=(replace(process().transitions[0], to="Z"),)),
        pair=replace(pair(), operations=frozenset()),
    )
    assert "RR-50" not in {r.id for r in check(p).reasons}


# ---- RR-74 and RR-75: names that must pick out one declaration


@pytest.mark.parametrize(
    ("change", "what"),
    [
        (lambda o: replace(o, roles=(*o.roles, Role("R1", RoleKind.MACHINE))), "role R1"),
        (lambda o: replace(o, stages=(*o.stages, "A")), "stage A"),
        (lambda o: replace(o, actions=(*o.actions, Action("a1", Effect.READ))), "action a1"),
    ],
    ids=["role", "stage", "action"],
)
def test_rr_74_BI_77_two_declarations_of_one_name_in_the_process_ontology(change, what):
    o = change(process())
    got = check_names(o)
    assert [r.id for r in got] == ["RR-74"] and what in got[0].where
    assert got[0].where.startswith("check 1, process ontology, ")
    text = str(got[0])
    assert text.startswith("RR-74: found ") and text.index("; at ") < text.index("; required ")
    report = check(good(process=o))
    assert "RR-74" in {r.id for r in report.check1} and report.check3_ran is False


def test_rr_74_BI_77_a_process_with_unique_names_is_not_refused():
    assert check_names(process()) == ()


def test_rr_75_BI_78_two_guards_supplied_under_one_name():
    pr = replace(pair(), guards=(*pair().guards, GuardDecl("g1", kind="reader")))
    got = check_pair(process(), domain(), TIERS, pr)
    assert [r.id for r in got] == ["RR-75"]
    assert "g1" in got[0].found and "g1" in got[0].where
    assert got[0].where.startswith("check 3, pair, ")
    assert {r.id for r in check(good(pair=pr)).reasons} == {"RR-75"}


def test_the_tier_half_still_names_its_own_reasons_through_the_entry():
    tiers = replace(TIERS, tiers=(*TIERS.tiers, TierDecl("t3", True, False, False)))  # RR-72
    assert "RR-72" in {r.id for r in check(good(tiers=tiers)).reasons}


def test_a_recorded_exception_no_constraint_uses_is_reported_by_the_outcome():
    """The outcome lists each recorded exception; one no constraint uses is accepted and says so."""
    d = replace(domain(), exceptions={"written-form": "the rule checks how a record is written"})
    outcome = check(good(domain=d))
    assert outcome.accepted
    (rec,) = outcome.exceptions
    assert (rec.kind, rec.used_by) == ("written-form", ())
    assert "exception recorded: written-form (the rule checks how a record is written)" in str(
        outcome
    )
    assert "used by no constraint" in str(outcome)
    assert check(good()).exceptions == ()


def test_check_2_reports_every_reason_through_the_entry_not_the_first():
    t0, *rest = domain().types
    broken = replace(
        domain(), types=(replace(t0, identity=None), *(replace(t, identity=" ") for t in rest))
    )
    outcome = check(good(domain=broken))
    assert len(outcome.check2) >= 2 and {r.id for r in outcome.check2} == {"RR-30"}
    assert len(outcome.check2) == len(check_domain(broken)) == len(domain().types)
    assert outcome.check3_ran is False


@pytest.mark.parametrize("kind", ["written-form", "configuration", "exception"])
def test_a_blank_reason_on_a_recorded_exception_no_constraint_uses_is_refused_naming_the_kind(kind):
    for blank in ("", " ", "\t"):
        got = check_domain(replace(domain(), exceptions={kind: blank}))
        assert [r.id for r in got] == ["RR-41"], [str(r) for r in got]
        assert kind in got[0].found and "no reason" in got[0].found
        assert check(good(domain=replace(domain(), exceptions={kind: blank}))).accepted is False
