"""R-6 (PC-19, CC-5): evaluation under a hypothetical status, for the call only."""

import copy

import pytest

from byoo.coupling import Evaluator, Finding, HypotheticalRefused, evaluate_as_if
from byoo.process import GuardRegistry, GuardVerdict

from .shelf import FACTS, ladder, threshold

STATE = {"p1": "bud", "p2": "seed"}
FINDINGS = [Finding("c2", "p1"), Finding("c1", "p2")]
DECLS = (
    threshold("c2", "bloom"),
    ladder("c1", [("seed", None), ("sprout", "note"), ("bloom", "flag")]),
)


def test_state_is_unchanged_and_threshold_and_ladder_are_reached():
    """Elements: PC-19, CC-5, CC-7 (b)."""
    ev = Evaluator(DECLS, FACTS)
    before = copy.deepcopy(STATE)
    plain = ev.evaluate(FINDINGS, STATE.__getitem__)
    assert plain == ()
    hypo = evaluate_as_if(ev, FINDINGS, STATE.__getitem__, "p1", "bloom")
    assert [(g.constraint, g.tier, g.status) for g in hypo] == [("c2", "block", "bloom")]
    hypo = evaluate_as_if(ev, FINDINGS, STATE.__getitem__, "p2", "bloom")
    assert [(g.constraint, g.tier, g.status) for g in hypo] == [("c1", "flag", "bloom")]
    assert STATE == before
    assert (
        ev.evaluate(FINDINGS, STATE.__getitem__) == plain
    )  # a later call sees the recorded status


def test_other_records_keep_their_recorded_status():
    """Elements: PC-19, CC-5."""
    ev = Evaluator(DECLS, FACTS)
    out = evaluate_as_if(ev, FINDINGS, STATE.__getitem__, "p1", "bloom")
    assert all(g.record != "p2" for g in out)


def test_status_not_in_the_set_is_refused_with_a_reason():
    """Elements: PC-19, CC-5."""
    ev = Evaluator(DECLS, FACTS)
    with pytest.raises(HypotheticalRefused) as info:
        evaluate_as_if(ev, FINDINGS, STATE.__getitem__, "p1", "fruit")
    r = info.value.reason
    assert "fruit" in r.found and r.where and "seed" in r.required
    assert STATE == {"p1": "bud", "p2": "seed"}


def test_a_guard_refuses_while_a_top_tier_finding_stands_under_the_substituted_status():
    """Elements: PC-19, CC-5."""
    ev = Evaluator(DECLS, FACTS)

    def guard(subject):
        record, to = subject
        stands = [
            g
            for g in evaluate_as_if(ev, FINDINGS, STATE.__getitem__, record, to)
            if g.tier == "block"
        ]
        return GuardVerdict(
            not stands, found=f"{len(stands)} blocking", required="none", account=stands
        )

    reg = GuardRegistry()
    reg.register("no-block-at-target", guard)
    assert not reg.run("no-block-at-target", ("p1", "bloom")).passes
    assert reg.run("no-block-at-target", ("p1", "bud")).passes
    assert STATE == {"p1": "bud", "p2": "seed"}
