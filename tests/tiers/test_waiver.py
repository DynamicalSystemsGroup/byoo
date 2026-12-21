"""R-13: waivers (PC-29, CC-10). One case per clause; time is given by the caller, never read."""

import dataclasses

import pytest

from byoo.process import Enforcement, PermissionRule, Permissions, ProcessOntology, RefusalKind
from byoo.process.refusal import Refusal
from byoo.tiers import (
    Finding,
    InMemoryLedger,
    Tier,
    TierSet,
    Waiver,
    WaiverDesk,
    apply_waivers,
)

TIERS = TierSet(
    (
        Tier("alpha", blocks=True, waivable=False, advisory=False),
        Tier("beta", blocks=False, waivable=True, advisory=False),
        Tier("gamma", blocks=False, waivable=False, advisory=True),
    )
)
ONTO = ProcessOntology(
    permissions=(
        PermissionRule(role="reviewer", action="waive", allow=True),
        PermissionRule(role="bot", action="waive", allow=False, reason="machines do not waive"),
    )
)
T0 = "2026-01-01T00:00:00+00:00"
T1 = "2026-02-01T00:00:00+00:00"
T2 = "2026-03-01T00:00:00+00:00"

SOFT_FINDING = Finding("c-1", "rec-1", "beta")
HARD_FINDING = Finding("c-2", "rec-1", "alpha")


class SpyLedger(InMemoryLedger):
    appends = 0

    def append(self, w):
        type(self).appends += 1
        return super().append(w)


def desk(ledger=None):
    return WaiverDesk(ledger if ledger is not None else InMemoryLedger(), TIERS, Permissions(ONTO))


# ---- the record


def test_a_waiver_names_constraint_and_subject_and_carries_why_who_when_expiry():
    """Elements: PC-29."""
    w = Waiver("c-1", "rec-1", "reason", "alice", T0, T2)
    assert (w.constraint, w.subject, w.justification, w.by, w.at, w.expires) == (
        "c-1",
        "rec-1",
        "reason",
        "alice",
        T0,
        T2,
    )
    assert Waiver("c-1", "rec-1", "reason", "alice", T0).expires is None


@pytest.mark.parametrize("field", ["constraint", "subject", "justification", "by"])
def test_a_waiver_needs_its_text_fields(field):
    kw = {"constraint": "c", "subject": "s", "justification": "j", "by": "b", "at": T0}
    kw[field] = " "
    with pytest.raises(ValueError, match=field):
        Waiver(**kw)


def test_a_waiver_needs_a_parseable_time_and_expiry_after_it():
    with pytest.raises(ValueError, match="at"):
        Waiver("c", "s", "j", "b", "yesterday")
    with pytest.raises(ValueError, match="expires"):
        Waiver("c", "s", "j", "b", T1, T0)


def test_a_waiver_cannot_be_edited():
    """Elements: PC-29."""
    w = Waiver("c", "s", "j", "b", T0)
    with pytest.raises(dataclasses.FrozenInstanceError):
        w.by = "x"  # type: ignore[misc]


# ---- append through the desk


def test_a_permitted_waiver_on_a_waivable_tier_is_appended():
    ledger = InMemoryLedger()
    got = desk(ledger).waive("reviewer", SOFT_FINDING, "known", "alice", T0, T2)
    assert isinstance(got, Waiver)
    assert ledger.records() == (got,)
    assert (got.constraint, got.subject, got.by, got.at, got.expires) == (
        "c-1",
        "rec-1",
        "alice",
        T0,
        T2,
    )


def test_a_waiver_against_a_non_waivable_tier_is_refused_not_waivable():
    """Elements: PC-29."""
    ledger = InMemoryLedger()
    got = desk(ledger).waive("reviewer", HARD_FINDING, "known", "alice", T0)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE
    assert got.found and got.where and got.required
    assert ledger.records() == ()


def test_an_advisory_tier_is_not_waivable_either():
    got = desk().waive("reviewer", Finding("c-3", "rec-1", "gamma"), "x", "alice", T0)
    assert got.kind is RefusalKind.NOT_WAIVABLE


def test_a_role_without_the_permission_is_refused_not_permitted_before_the_ledger_is_touched():
    SpyLedger.appends = 0
    ledger = SpyLedger()
    for role in ("bot", "stranger"):
        got = desk(ledger).waive(role, SOFT_FINDING, "x", "alice", T0)
        assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_PERMITTED
    assert SpyLedger.appends == 0 and ledger.records() == ()


def test_permission_is_checked_before_waivability():
    got = desk().waive("bot", HARD_FINDING, "x", "alice", T0)
    assert got.kind is RefusalKind.NOT_PERMITTED


def test_a_permission_rule_enforced_outside_the_base_does_not_refuse():
    onto = ProcessOntology(
        permissions=(PermissionRule("bot", "waive", allow=False, enforcement=Enforcement.OUTSIDE),)
    )
    d = WaiverDesk(InMemoryLedger(), TIERS, Permissions(onto))
    assert isinstance(d.waive("bot", SOFT_FINDING, "x", "alice", T0), Waiver)


def test_an_unknown_tier_on_a_finding_is_refused_loudly():
    with pytest.raises(KeyError):
        desk().waive("reviewer", Finding("c", "s", "zeta"), "x", "alice", T0)


def test_the_desk_offers_no_edit_or_remove():
    names = {n for n in dir(desk()) if not n.startswith("_")}
    assert names == {"waive"}


# ---- the report is a filter


def test_a_waived_finding_is_still_reported_marked_waived():
    """Elements: PC-29.

    Elements: CC-10.
    """
    ledger = InMemoryLedger()
    w = desk(ledger).waive("reviewer", SOFT_FINDING, "known", "alice", T0, T2)
    out = apply_waivers([SOFT_FINDING, HARD_FINDING], ledger, TIERS, at=T1)
    assert [r.finding for r in out] == [SOFT_FINDING, HARD_FINDING]
    assert [r.waived for r in out] == [True, False]
    assert out[0].waiver_id == w.id and out[1].waiver_id is None


def test_an_expired_waiver_counts_as_none_at_the_time_given():
    """Elements: PC-29."""
    ledger = InMemoryLedger()
    desk(ledger).waive("reviewer", SOFT_FINDING, "known", "alice", T0, T1)
    assert apply_waivers([SOFT_FINDING], ledger, TIERS, at=T0)[0].waived
    assert not apply_waivers([SOFT_FINDING], ledger, TIERS, at=T1)[0].waived  # at expiry: expired
    assert not apply_waivers([SOFT_FINDING], ledger, TIERS, at=T2)[0].waived


def test_a_waiver_without_expiry_never_expires():
    ledger = InMemoryLedger()
    desk(ledger).waive("reviewer", SOFT_FINDING, "known", "alice", T0)
    assert apply_waivers([SOFT_FINDING], ledger, TIERS, at="2099-01-01T00:00:00+00:00")[0].waived


def test_a_waiver_does_not_apply_before_it_was_given():
    ledger = InMemoryLedger()
    desk(ledger).waive("reviewer", SOFT_FINDING, "known", "alice", T1)
    assert not apply_waivers([SOFT_FINDING], ledger, TIERS, at=T0)[0].waived


def test_a_waiver_names_constraint_and_subject_exactly():
    ledger = InMemoryLedger()
    desk(ledger).waive("reviewer", SOFT_FINDING, "known", "alice", T0)
    other_subject = Finding("c-1", "rec-2", "beta")
    other_constraint = Finding("c-9", "rec-1", "beta")
    out = apply_waivers([other_subject, other_constraint], ledger, TIERS, at=T1)
    assert [r.waived for r in out] == [False, False]


def test_a_stored_waiver_on_a_non_waivable_tier_does_not_waive():
    ledger = InMemoryLedger()
    ledger.append(Waiver("c-2", "rec-1", "forced into the store", "mallory", T0))
    assert not apply_waivers([HARD_FINDING], ledger, TIERS, at=T1)[0].waived


def test_a_waiver_changes_no_finding_and_no_other_result():
    """Elements: PC-29, CC-10."""
    ledger = InMemoryLedger()
    findings = (SOFT_FINDING, HARD_FINDING, Finding("c-4", "rec-3", "beta"))
    before = apply_waivers(findings, ledger, TIERS, at=T1)
    desk(ledger).waive("reviewer", SOFT_FINDING, "known", "alice", T0)
    after = apply_waivers(findings, ledger, TIERS, at=T1)
    assert tuple(r.finding for r in after) == findings  # same findings, same order, unedited
    assert [r.finding for r in before] == [r.finding for r in after]
    assert [r.waived for r in before] == [False, False, False]
    assert [r.waived for r in after] == [True, False, False]  # only the one named changes


def test_applying_waivers_leaves_the_ledger_unchanged():
    ledger = InMemoryLedger()
    desk(ledger).waive("reviewer", SOFT_FINDING, "known", "alice", T0)
    before = ledger.records()
    apply_waivers([SOFT_FINDING], ledger, TIERS, at=T1)
    assert ledger.records() == before


def test_the_latest_applicable_waiver_is_the_one_named():
    ledger = InMemoryLedger()
    d = desk(ledger)
    d.waive("reviewer", SOFT_FINDING, "first", "alice", T0, T1)
    second = d.waive("reviewer", SOFT_FINDING, "second", "bob", T0, T2)
    out = apply_waivers([SOFT_FINDING], ledger, TIERS, at=T1)[0]
    assert out.waived and out.waiver_id == second.id
