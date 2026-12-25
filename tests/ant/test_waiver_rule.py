"""WP6b-1 unit A6b: ANT's `tier-2` as a waiver rule, its desk results kept (R-8), and the step's region route
over ANT's cross-reference rules (DC-15, N-15).

ANT's one waiver rule was a desk-only declaration (`waiver_rules=("tier-2",)`, with a dictionary beside it
that the base never read). It is now a `WaiverRule`: tier `tier-2`, the `waive` action, its `justification`
and `expiry` attachments, and the landing's parameters `rule` and `record` that name the finding. R-8: every
finding the old desk excused stays excused, on the desk and through the step alike, on every worked case, and
every tier-1 finding stays refused. ANT reports through the route (`route.marked`).

Only counts, tiers and rule ids are compared: no record's text is restated.
"""

from __future__ import annotations

import collections
from datetime import UTC, datetime

import pytest
from ant_entry import cases, domain, pairing, process
from rdflib import URIRef

from byoo.assembly import check
from byoo.process import Refusal, RefusalKind
from byoo.step import Finding, InMemoryTrialPort, Landing, RegionJudge, Request, TrialCopy
from byoo.tiers import InMemoryLedger, Waiver, WaiverDesk, WaiverRule, waiver_finding

T0 = datetime(2026, 12, 22, 12, 0, 0, tzinfo=UTC)
AT = T0.isoformat()
WORDS = "seen, fine for now"


def test_ant_s_tier_2_is_a_waiver_rule_and_the_dictionary_is_retired():
    (rule,) = process.TIERS.waiver_rules
    assert rule == WaiverRule(
        "tier-2",
        "waive",
        process.JUSTIFICATION,
        process.EXPIRY,
        process.RULE_PARAM,
        process.RECORD_PARAM,
    )
    assert not hasattr(process, "WAIVER_RULE")
    out = check(pairing.PAIRING)
    assert out.accepted and out.check3_ran, [str(r) for r in out.reasons]


def _old_desk(ledger):
    """The desk as it was before A6b: the tiers and the permissions, no waiver rule."""
    return WaiverDesk(ledger, cases.TIER_SET, pairing.tool().permissions())


def _waive(f):
    return Request(
        "waive",
        "Ana",
        process.ETHNOGRAPHER,
        {process.JUSTIFICATION: WORDS},
        {process.RULE_PARAM: f.id, process.RECORD_PARAM: f.record},
    )


@pytest.mark.parametrize("case", sorted(domain.CASES))
def test_desk_results_are_kept_on_every_worked_case_desk_and_step_mark_the_same_findings(case):
    """R-8 over ANT's worked cases: for every finding of the case, the old desk, the new desk and the step
    give the same answer; the findings each marks waived are the same, and are the case's tier-2 findings."""
    port = cases.case_port(case)
    step = pairing.step(port, clock=lambda: T0)
    assert step.waivers is not None
    found = step.judge(port.copy(), port.copy()).after
    tier2 = {(f.id, f.record) for f in found if f.tier == "tier-2"}
    old, new = InMemoryLedger(), InMemoryLedger()
    desk = pairing.tool().waiver_desk(new)
    answers = collections.Counter()
    for f in found:
        w = waiver_finding(f)
        by_old = _old_desk(old).waive(process.ETHNOGRAPHER, w, WORDS, "Ana", AT)
        by_new = desk.waive(process.ETHNOGRAPHER, w, WORDS, "Ana", AT)
        by_step = step.land(_waive(f))
        kinds = {
            "appended" if isinstance(x, Waiver | Landing) else x.kind
            for x in (by_old, by_new, by_step)
        }
        assert len(kinds) == 1, (f.id, f.tier, by_old, by_new, by_step)
        answers[f.tier, kinds.pop()] += 1
    assert all(k == "appended" for (t, k) in answers if t == "tier-2")
    assert all(k is RefusalKind.NOT_WAIVABLE for (t, k) in answers if t != "tier-2")
    route = step.waivers
    from_step = route.ledger(port.trajectory(), port.process_records())
    marked = {
        name: {
            (r.finding.constraint, r.finding.subject)
            for r in route.marked(found, ledger, at=AT)
            if r.waived
        }
        for name, ledger in (("old", old), ("new", new), ("step", from_step))
    }
    assert marked["old"] == marked["new"] == marked["step"] == tier2
    # ANT reports through the route: what a person is shown is the findings no waiver excuses
    shown = {(f.id, f.record) for f in cases.report(found, from_step, at=AT)}
    assert shown == {(f.id, f.record) for f in found} - tier2


def test_the_worked_cases_have_waivable_findings():
    """The equivalence above is not vacuous: the worked cases have tier-2 findings to waive."""
    tiers = collections.Counter()
    for case in domain.CASES:
        port = cases.case_port(case)
        tiers.update(f.tier for f in cases.judge()(port.copy(), port.copy()).after)
    assert tiers["tier-2"] > 0, tiers


TIER_1 = sorted(rid for rid, r in domain.REGISTRY.rules.items() if r.tier == "tier-1")


@pytest.mark.parametrize("rule", TIER_1)
def test_a_tier_1_rule_stays_refused_on_the_old_desk_the_new_desk_and_the_step(rule):
    """R-8, the refusals kept: the worked cases hold no tier-1 finding, so each tier-1 rule is named on a
    record where it stands not; the step reads the rule's own tier (PC-29), the desks the finding's. All three
    refuse as not waivable, and nothing lands."""
    port = cases.case_port("hotel-keys")
    record = min(port.copy().records)
    f = Finding("constraint", rule, record, "tier-1", "hard")
    step = pairing.step(port, clock=lambda: T0)
    ledger = InMemoryLedger()
    got = [
        _old_desk(ledger).waive(process.ETHNOGRAPHER, waiver_finding(f), WORDS, "Ana", AT),
        pairing.tool()
        .waiver_desk(ledger)
        .waive(process.ETHNOGRAPHER, waiver_finding(f), WORDS, "Ana", AT),
        step.land(_waive(f)),
    ]
    assert all(isinstance(g, Refusal) and g.kind is RefusalKind.NOT_WAIVABLE for g in got), got
    assert ledger.records() == () and port.trajectory() == () and port.process_records() == ()


# ---- (6) the step's region route runs the base's checkers (DC-15, N-15) --------------------------------------


def region_judge(**kw) -> RegionJudge:
    return RegionJudge(
        domain.REGISTRY,
        domain.SHAPES,
        lambda copy: cases.graph_of(copy.records),
        tiers=domain.SEVERITY_TIERS,
        **kw,
    )


def with_checkers() -> RegionJudge:
    return region_judge(domain=domain.DOMAIN, records_of=domain.records)


def keyed(findings) -> collections.Counter:
    return collections.Counter((f.kind, f.id, f.record, f.tier) for f in findings)


XREF = {rid for rid in domain.REGISTRY.rules if rid not in domain.SHAPE_RULES}
"""The rules no shape states: the five cross-reference rules and, since WP6b-1 A11, the five reference-type rules."""


def test_ant_has_cross_reference_rules_no_shape_states():
    kinds = {r: domain.REGISTRY.rules[r].kind for r in XREF}
    assert len(XREF) == 10, XREF
    assert {r for r, k in kinds.items() if k == "completeness-reference-resolution"} == {
        r for r in XREF if r.startswith("ANT-XREF-")
    } and len([r for r in XREF if r.startswith("ANT-XREF-")]) == 5, kinds
    assert {r for r, k in kinds.items() if k == "reference-resolves"} == {
        r for r in XREF if r.startswith("ANT-REF-")
    } and len([r for r in XREF if r.startswith("ANT-REF-")]) == 5, kinds


@pytest.mark.parametrize("case", sorted(domain.CASES))
def test_through_the_step_the_region_equals_the_whole_on_each_worked_case(case):
    """Each worked case, its last records taken as the ones an ingest just wrote (the ingest's trial): the step's trial judged by the
    region route (with the domain and the reader of records) finds what the whole check finds, cross-reference
    rules included; counts and rule ids only."""
    records = cases.read_case(case)
    names = sorted(n for n, r in records.items() if r["type"] in process.INGESTED)[-3:]
    for name in names:
        before = {n: r for n, r in records.items() if n != name}
        port = InMemoryTrialPort(stage="", records=before)
        step = pairing.step(port, judge=with_checkers(), clock=lambda: T0)
        trial = step.trial(
            Request(
                "ingest", "Ana", process.ETHNOGRAPHER, {}, {"candidates": {name: records[name]}}
            )
        )
        whole = cases.judge()(TrialCopy("", records), TrialCopy("", records)).after
        if isinstance(trial, Refusal):
            # the write introduces a hard finding, so the step refuses it: judge the same change directly
            assert trial.kind == "not-in-state-space", trial
            findings = with_checkers()(TrialCopy("", before), TrialCopy("", records)).after
        else:
            findings = trial.findings
        assert keyed(findings) == keyed(whole), (case, name)


def _xref_seed():
    """A neighbour seed on hotel-keys: a record R whose field names another record X; removing X makes a
    cross-reference finding on R, which the removal does not touch."""
    records = cases.read_case("hotel-keys")
    whole_before = keyed(cases.judge()(TrialCopy("", records), TrialCopy("", records)).after)
    for name, rec in sorted(records.items()):
        for values in rec.get("fields", {}).values():
            for v in values:
                target = v.get("@id") if isinstance(v, dict) else None
                if target in records and target != name:
                    after = {n: r for n, r in records.items() if n != target}
                    whole = cases.judge()(TrialCopy("", after), TrialCopy("", after)).after
                    new = keyed(whole) - whole_before
                    if any(k[1] in XREF and k[2] == name for k in new):
                        return records, after, whole, name
    raise AssertionError("no cross-reference seed found on hotel-keys")


def test_the_region_route_finds_a_cross_reference_break_on_an_untouched_neighbour():
    before, after, whole, referrer = _xref_seed()
    judgement = with_checkers()(TrialCopy("", before), TrialCopy("", after))
    assert keyed(judgement.after) == keyed(whole)
    assert any(f.id in XREF and f.record == referrer for f in judgement.after)
    # the state before is judged the same way: its cross-reference findings are there too
    assert keyed(judgement.before) == keyed(
        cases.judge()(TrialCopy("", before), TrialCopy("", before)).after
    )


def test_a_cross_reference_finding_standing_before_outside_the_region_is_carried():
    """The state before is judged whole with the base's checkers too: a cross-reference break standing in it,
    on a record the change does not reach, is carried into the trial copy's findings. The change adds one
    record that names nothing, with an invented IRI in an example namespace."""
    _, broken, whole_broken, referrer = _xref_seed()
    template = next(r for r in broken.values() if r["type"] == "Actant")
    fresh = {
        "type": "Actant",
        "fields": {
            k: [v for v in vs if not isinstance(v, dict)]
            for k, vs in template.get("fields", {}).items()
            if any(not isinstance(v, dict) for v in vs)
        },
        "scope": dict(template.get("scope", {})),
    }
    after = {**broken, "https://example.org/byoo-a6b-seed#lone": fresh}
    judgement = with_checkers()(TrialCopy("", broken), TrialCopy("", after))
    assert keyed(judgement.before) == keyed(whole_broken)
    whole_after = cases.judge()(TrialCopy("", after), TrialCopy("", after)).after
    assert keyed(judgement.after) == keyed(whole_after)
    assert any(f.id in XREF and f.record == referrer for f in judgement.after)


def test_without_the_domain_the_region_route_misses_the_cross_reference_break():
    """The control: the route as it was (no domain, no reader) misses the break, so the test above is not
    vacuous; one without the other is refused."""
    before, after, _, referrer = _xref_seed()
    judgement = region_judge()(TrialCopy("", before), TrialCopy("", after))
    assert not any(f.id in XREF and f.record == referrer for f in judgement.after)
    with pytest.raises(ValueError):
        region_judge(domain=domain.DOMAIN)(TrialCopy("", before), TrialCopy("", after))
    assert URIRef(referrer)  # an IRI, named by the base as the state names it


# ---- the fix round: the report through the route, the region judge's guard at construction ------------


def test_ant_s_report_marks_through_the_pairing_s_route(monkeypatch):
    """`cases.report` asks the route (`route.marked`), not the filter by itself."""
    route = cases._route()
    calls = []

    class Spy:
        def marked(self, findings, ledger, *, at):
            calls.append(at)
            return route.marked(findings, ledger, at=at)

    monkeypatch.setattr(cases, "_route", lambda: Spy())
    port = cases.case_port("hotel-keys")
    found = cases.judge()(port.copy(), port.copy()).after
    assert cases.report(found, InMemoryLedger(), at=AT) == found
    assert calls == [AT]


@pytest.mark.parametrize("given", ["domain", "records_of"])
def test_a_region_judge_given_one_of_the_domain_and_the_reader_is_refused_at_construction(given):
    kw = {"domain": domain.DOMAIN} if given == "domain" else {"records_of": domain.records}
    with pytest.raises(ValueError):
        region_judge(**kw)
