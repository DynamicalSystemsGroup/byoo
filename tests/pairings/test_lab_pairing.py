"""WP5c R-20 and R-21: the test pairing at the pair level. Names start with `test_pairing` so that
`-k test_pairing` selects them.

A pairing of its own (`lab_pairing.py`: WP5a's process pairing reused, WP5b's shelf domain, its tiers and its
coupling) is assembled by the same entry as SCAT's and behaves by its declarations: an action SCAT's permission
rule refuses is admitted and one it admits is refused; a role may waive that may not in SCAT's; a finding is
graded by a middle threshold SCAT's code could not express; a finding at the waivable tier is waived and one at
the blocking tier is refused; and no file of `src/byoo/` is edited by any of it.
"""

from dataclasses import replace

import lab_pairing as lab
from scat_tools import pairing as scat
from scat_tools.process import instance as scat_process

from byoo.assembly import assemble, check
from byoo.coupling import Finding
from byoo.process import Admission, Permitted, Refusal, RefusalKind
from byoo.tiers import Finding as WaiverFinding
from byoo.tiers import InMemoryLedger, apply_waivers

T0 = "2026-01-01T00:00:00+00:00"
T1 = "2026-02-01T00:00:00+00:00"
T9 = "2027-01-01T00:00:00+00:00"

LAB_TOOL = assemble(lab.pairing())
SCAT_TOOL = assemble(scat.PAIRING)


def names(p) -> dict[str, set[str]]:
    """Every kind of name a pairing declares, by kind."""
    o, d = p.process, p.domain
    return {
        "roles": {r.name for r in o.roles},
        "stages": set(o.stages) | ({o.unrecorded} if o.unrecorded else set()),
        "statuses": {v for s in o.status_schemes for v in s.values},
        "record types": {t.key for t in d.types},
        "fields": {f.key for t in d.types for f in t.fields},
        "edge types": {e.key for e in d.edges},
        "rules": {c.id for c in d.constraints} | {k.id for k in d.completeness},
        "tiers": {t.name for t in p.tiers.tiers},
        "couplings": {c.id for c in p.pair.couplings},
        "guards": {g.name for g in p.pair.guards},
        "actions": {a.name for a in o.actions},
    }


# ---- R-20: assembly judges form and not policy


def test_pairing_is_accepted_by_the_same_entry_as_scats_though_it_differs_in_rule_tiers_and_stages():
    for p in (scat.PAIRING, lab.pairing()):
        outcome = check(p)
        assert outcome.accepted and outcome.check3_ran, [str(r) for r in outcome.reasons]
    a, b = scat.PAIRING, lab.pairing()
    assert set(a.process.permissions).isdisjoint(b.process.permissions)  # a permission rule
    assert [t.name for t in a.tiers.tiers] != [t.name for t in b.tiers.tiers]  # a tier set
    assert set(a.process.stages).isdisjoint(b.process.stages)  # a stage set
    assert any(t.waivable for t in b.tiers.tiers) and not any(t.waivable for t in a.tiers.tiers)


def test_pairing_shares_no_name_with_scat():
    ours, theirs = names(lab.pairing()), names(scat.PAIRING)
    shared = {kind: ours[kind] & theirs[kind] for kind in ours}
    # Three action names are shared on purpose: the same action is asked of both pairings' rules. The field
    # key `title` is a plain word of both domains. Nothing else is common.
    assert shared.pop("actions") == {"set_status", "record_edge", "stub"}
    assert shared.pop("fields") == {"title"}
    assert all(not v for v in shared.values()), shared


def test_pairing_with_no_coupling_is_accepted_and_behaves_as_two_independent_factors():
    p = lab.pairing(with_coupling=False)
    assert check(p).accepted
    ev = assemble(p).evaluator()
    own = {f.rule: f.tier for f in lab.findings()}
    for f in lab.findings():
        for status in lab.STATUSES:
            # nothing reads X_P: a status source that fails if asked is never asked (CC-1, R-2)
            def never(_record):
                raise AssertionError("a status was read though no coupling is declared")

            got = ev.evaluate([Finding(f.rule, f.record)], never)
            assert [(g.tier, g.law) for g in got] == [(own[f.rule], None)], status


# ---- R-21: the behaviour follows the pairing's own declarations


def test_pairing_an_action_scat_refuses_is_admitted_here():
    assert scat_process.refuses_status(
        "record_edge", "done"
    )  # SCAT locks a `done` narrative's rows
    assert isinstance(LAB_TOOL.admissibility().check("record_edge", status="sealed"), Admission)
    assert isinstance(SCAT_TOOL.admissibility().check("record_edge", status="done"), Refusal)


def test_pairing_an_action_scat_admits_is_refused_here():
    assert isinstance(SCAT_TOOL.admissibility().check("stub", stage="plan"), Admission)
    got = LAB_TOOL.admissibility().check("stub", stage="room")
    assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_ADMISSIBLE


def test_pairing_a_role_may_waive_here_that_may_not_in_scats():
    finding = WaiverFinding("LIB-REVIEWER", "b2", "flag")
    ledger = InMemoryLedger()
    got = LAB_TOOL.waiver_desk(ledger).waive("editor", finding, "pending review", "ann", T0)
    assert got.constraint == "LIB-REVIEWER" and ledger.query("LIB-REVIEWER", "b2") == (got,)
    # the same ask in SCAT's pairing: no tier is waivable, whoever asks and whichever tier
    for tier in ("error", "warning"):
        scat_finding = WaiverFinding("SCAT-FIELD", "p", tier)
        refused = SCAT_TOOL.waiver_desk().waive("coder", scat_finding, "why", "ann", T0)
        assert isinstance(refused, Refusal) and refused.kind is RefusalKind.NOT_WAIVABLE
    # and a role the lab's rule does not name may not, though the tier would let it
    other = LAB_TOOL.waiver_desk().waive("author", finding, "why", "ann", T0)
    assert isinstance(other, Refusal) and other.kind is RefusalKind.NOT_PERMITTED
    assert isinstance(LAB_TOOL.permissions().check("editor", "waive"), Permitted)


def test_pairing_a_middle_threshold_grades_a_finding_that_scats_code_could_not_express():
    scat_at = {c.threshold for c in scat.PAIRING.pair.couplings if c.kind == "threshold"}
    scat_set = scat_process.STATUS_SCHEME.values
    assert scat_at <= {
        scat_set[0],
        scat_set[-1],
    }  # SCAT's laws start at the least or the top status
    middle = next(c for c in lab.couplings() if c.kind == "threshold").threshold
    assert middle not in (lab.STATUSES[0], lab.STATUSES[-1])

    ev = LAB_TOOL.evaluator()
    got = {
        s: [g.tier for g in ev.evaluate([Finding("LIB-REVIEWER", "b2")], lambda _r, s=s: s)]
        for s in lab.STATUSES
    }
    assert got == {"rough": [], "review": [], "approved": ["flag"], "sealed": ["flag"]}


def test_pairing_a_ladder_grades_a_finding_by_status_and_the_blocking_rule_is_not_graded():
    ev = LAB_TOOL.evaluator()
    by_status = {
        s: [g.tier for g in ev.evaluate([Finding("LIB-GENRE", "b2")], lambda _r, s=s: s)]
        for s in lab.STATUSES
    }
    assert by_status == {
        "rough": [],
        "review": ["advisory"],
        "approved": ["flag"],
        "sealed": ["flag"],
    }
    for s in lab.STATUSES:  # no law on the title rule: its own tier at every status
        got = ev.evaluate([Finding("LIB-TITLE", "b1")], lambda _r, s=s: s)
        assert [(g.tier, g.law) for g in got] == [("gate", None)]


def test_pairing_a_finding_at_the_waivable_tier_is_waived_and_one_at_the_blocking_tier_is_refused():
    ev = LAB_TOOL.evaluator()
    status = {"b1": "rough", "b2": "sealed"}
    graded = ev.evaluate(
        [Finding(f.rule, f.record) for f in lab.findings()], lambda r: status.get(r, "rough")
    )
    by = {(g.constraint, g.record): g.tier for g in graded}
    assert by[("LIB-TITLE", "b1")] == "gate" and by[("LIB-REVIEWER", "b2")] == "flag"
    assert ("LIB-REVIEWER", "b1") not in by  # silent in draft: below the middle threshold

    ledger = InMemoryLedger()
    desk = LAB_TOOL.waiver_desk(ledger)
    soft = WaiverFinding("LIB-REVIEWER", "b2", by[("LIB-REVIEWER", "b2")])
    hard = WaiverFinding("LIB-TITLE", "b1", by[("LIB-TITLE", "b1")])
    waiver = desk.waive("editor", soft, "the reviewer is away", "ann", T0, T9)
    refused = desk.waive("editor", hard, "the title can wait", "ann", T0)
    assert isinstance(refused, Refusal) and refused.kind is RefusalKind.NOT_WAIVABLE

    reported = apply_waivers([soft, hard], ledger, LAB_TOOL.tier_set(), at=T1)
    assert [(r.finding.constraint, r.waived) for r in reported] == [
        ("LIB-REVIEWER", True),
        ("LIB-TITLE", False),
    ]
    assert reported[0].waiver_id == waiver.id
    expired = apply_waivers([soft], ledger, LAB_TOOL.tier_set(), at="2028-01-01T00:00:00+00:00")
    assert expired[0].waived is False  # the waiver lapsed: the finding is reported as it was


def test_pairing_the_waiver_is_a_filter_and_changes_no_finding_and_no_status():
    ev = LAB_TOOL.evaluator()
    before = ev.evaluate([Finding("LIB-REVIEWER", "b2")], lambda _r: "sealed")
    desk = LAB_TOOL.waiver_desk()
    desk.waive("editor", WaiverFinding("LIB-REVIEWER", "b2", "flag"), "why", "ann", T0)
    assert ev.evaluate([Finding("LIB-REVIEWER", "b2")], lambda _r: "sealed") == before


def test_pairing_the_guard_the_pairing_names_is_the_pairings_own():
    """The pairing declares the guard `signed`; the base runs it and refuses with its evidence (PC-17)."""
    guards = lab.lab()[1]
    gate = LAB_TOOL.status_gate(guards)
    got = gate.decide("set_status", "rough", "sealed", role="editor", subject=False)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.GUARD_FAILED


def test_pairing_no_file_of_the_base_is_edited_by_any_of_it():
    before = lab.base_digest()
    for with_coupling in (True, False):
        tool = assemble(lab.pairing(with_coupling))
        tool.evaluator().evaluate([Finding("LIB-TITLE", "b1")], lambda _r: "rough")
        soft = WaiverFinding("LIB-REVIEWER", "b2", "flag")
        tool.waiver_desk().waive("editor", soft, "w", "a", T0)
    assemble(scat.PAIRING)
    lab.findings()
    assert lab.base_digest() == before
