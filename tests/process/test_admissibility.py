"""The admissibility evaluator (PC-13 to PC-16, PC-25) on a pairing of the test's own.

The pairing has rules unlike SCAT's: a stage-by-action table with a status condition, a status that
refuses writes with an exemption for rewriting, an always-open set, and a status-only action.
"""

import pytest

from byoo.process import (
    Action,
    Admissibility,
    AdmissibilityCause,
    AdmissibilityEntry,
    Admission,
    Effect,
    Exemption,
    ProcessOntology,
    Refusal,
    RefusalKind,
)

NOWHERE = "nowhere"


def pairing(**over) -> ProcessOntology:
    base: dict = {
        "unrecorded": NOWHERE,
        "stages": ("s1", "s2", "s3"),
        "actions": (
            Action("peek", Effect.READ),
            Action("write", Effect.RECORD),
            Action("rewrite", Effect.RECORD),
            Action("publish", Effect.STATUS),
            Action("flag", Effect.RECORD),
            Action("orphan", Effect.RECORD),
        ),
        "admissibility": (
            AdmissibilityEntry("write", stage="s1"),
            AdmissibilityEntry("write", stage="s3"),
            AdmissibilityEntry("write", status="sealed", admit=False, reason="sealed is read-only"),
            AdmissibilityEntry("rewrite", stage="s1"),
            AdmissibilityEntry(
                "rewrite", status="sealed", admit=False, reason="sealed is read-only"
            ),
            AdmissibilityEntry("publish", stage="s2", status="ready"),
            AdmissibilityEntry("flag", status="open"),
        ),
        "exemptions": (Exemption("rewrite", "sealed", "rewriting keeps the seal"),),
        "always_admissible": frozenset({"peek"}),
    }
    return ProcessOntology(**(base | over))


ADM = Admissibility(pairing())


def refused(r) -> Refusal:
    assert isinstance(r, Refusal), r
    assert r.kind is RefusalKind.NOT_ADMISSIBLE
    return r


def test_pc16_an_always_admissible_action_is_admitted_everywhere_without_the_table():
    for stage in ("s1", "s2", NOWHERE, None):
        for status in ("open", "sealed", None):
            assert ADM.check("peek", stage=stage, status=status) == Admission()


def test_pc16_the_always_admissible_set_is_data_the_base_holds_none():
    bare = Admissibility(pairing(always_admissible=frozenset()))
    assert refused(bare.check("peek", stage="s1")).cause is AdmissibilityCause.NO_ENTRY


def test_pc16_the_always_open_set_can_be_asked_without_a_stage():
    assert ADM.always_open("peek") and not ADM.always_open("write")


def test_pc14_an_action_is_admitted_where_an_entry_admits_it_and_refused_elsewhere():
    assert ADM.check("write", stage="s1") == Admission()
    assert ADM.check("write", stage="s3") == Admission()
    r = refused(ADM.check("write", stage="s2"))
    assert r.cause is AdmissibilityCause.NO_ENTRY and "write" in r.found and "s2" in r.found


def test_pc7_the_unrecorded_stage_offers_only_what_an_entry_names():
    r = refused(ADM.check("write", stage=NOWHERE))
    assert r.cause is AdmissibilityCause.UNRECORDED_STAGE


def test_pc14_a_refusing_entry_refuses_by_status_and_its_reason_is_what_is_required():
    r = refused(ADM.check("write", stage="s1", status="sealed"))
    assert r.cause is AdmissibilityCause.REFUSED_BY_ENTRY and r.required == "sealed is read-only"
    assert ADM.check("write", stage="s1", status="open") == Admission()


def test_pc14_a_status_condition_on_an_admitting_entry_needs_both_dimensions_to_match():
    assert ADM.check("publish", stage="s2", status="ready") == Admission()
    for stage, status in (("s2", "open"), ("s1", "ready"), ("s3", "sealed")):
        assert refused(ADM.check("publish", stage=stage, status=status)).cause is (
            AdmissibilityCause.NO_ENTRY
        )


def test_pc15_an_exemption_admits_the_action_in_the_refused_status_and_reports_it_kept():
    got = ADM.check("rewrite", stage="s1", status="sealed")
    assert got == Admission(status_kept=True, reason="rewriting keeps the seal")
    plain = ADM.check("rewrite", stage="s1", status="open")
    assert plain == Admission() and not plain.status_kept


def test_pc15_an_exemption_is_for_its_own_action_and_status_only():
    other = pairing(exemptions=(Exemption("rewrite", "archived"),))
    assert isinstance(Admissibility(other).check("rewrite", stage="s1", status="sealed"), Refusal)
    # `write` is refused at sealed and has no exemption
    assert isinstance(ADM.check("write", stage="s1", status="sealed"), Refusal)


def test_pc15_an_exemption_does_not_open_a_stage_the_action_is_not_offered_in():
    assert refused(ADM.check("rewrite", stage="s2", status="sealed")).cause is (
        AdmissibilityCause.NO_ENTRY
    )


def test_a_status_alone_can_be_asked_when_the_caller_does_not_know_the_stage():
    assert ADM.check("write", status="open") == Admission()
    assert refused(ADM.check("write", status="sealed")).cause is AdmissibilityCause.REFUSED_BY_ENTRY
    assert ADM.check("rewrite", status="sealed").status_kept is True


def test_an_action_with_only_status_entries_is_closed_on_status():
    assert ADM.check("flag", status="open") == Admission()
    assert refused(ADM.check("flag", status="sealed")).cause is AdmissibilityCause.NO_ENTRY


def test_pc14_a_declared_action_with_no_entry_is_refused_when_asked_about():
    assert refused(ADM.check("orphan", stage="s1")).cause is AdmissibilityCause.NO_ENTRY
    assert refused(ADM.check("orphan", status="open")).cause is AdmissibilityCause.NO_ENTRY


def test_pc13_an_undeclared_action_is_refused():
    assert refused(ADM.check("nonexistent", stage="s1")).cause is AdmissibilityCause.UNDECLARED


def test_the_refusal_says_what_was_found_where_and_what_is_required():
    r = refused(ADM.check("publish", stage="s1", status="open"))
    assert "publish" in r.found and "s1" in r.where and "open" in r.where
    assert "publish" in r.required


def test_the_stages_that_admit_an_action_come_in_the_ontologys_order():
    assert ADM.stages_admitting("write") == ("s1", "s3")
    assert ADM.stages_admitting("publish") == ("s2",)
    assert ADM.stages_admitting("peek") == ("s1", "s2", "s3")
    assert ADM.stages_admitting("orphan") == ()
    anywhere = Admissibility(pairing(admissibility=(AdmissibilityEntry("write"),)))
    assert anywhere.stages_admitting("write") == ("s1", "s2", "s3")


def test_a_pairing_with_no_stages_is_decided_by_status_alone():
    onto = ProcessOntology(
        actions=(Action("act", Effect.RECORD),),
        admissibility=(
            AdmissibilityEntry("act", status="a"),
            AdmissibilityEntry("act", status="b"),
        ),
    )
    adm = Admissibility(onto)
    assert adm.check("act", status="a") == Admission()
    assert isinstance(adm.check("act", status="c"), Refusal)
    assert adm.stages_admitting("act") == ()


@pytest.mark.parametrize("action", ["write", "rewrite", "publish", "flag", "orphan", "peek"])
def test_asking_nothing_never_refuses_a_declared_action(action):
    assert ADM.check(action) == Admission()
