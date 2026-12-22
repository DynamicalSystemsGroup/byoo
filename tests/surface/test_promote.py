"""R-12 (F-7): promotion from working material to the deliverable, on the synthetic pairing.

**Pairing.** The extended `crates` pairing of `sets_kit`: neither SCAT's nor ANT's entry tells working material
from the deliverable or declares a promotion (need SN-8). Its marks part makes a `rough` scrap working
material and crates and readings the deliverable; its `lift` action (a trial by default, stamped by a person)
turns each named scrap into a crate.

A promotion trial shows what would enter the deliverable and the findings it would have, leaves the working
material out with the marks' reason, and changes nothing. Landing it needs a person's act: the base's own check
of the second act on a trial (PC-30), so an agent's attempt is the base's refusal. A trial that names working
material is not landed by the promotion; that holds only on the promotion's own landing, since the declared
action can land the same trial directly (a promotion is offered, not forced, unless the process declares a
gate). At landing the deliverable is judged again, and the findings
reported equal a fresh read after; the deliverable then holds the promoted record and no working material.
"""

from __future__ import annotations

import sys

from byoo_surface.layer import operations as ops
from byoo_surface.layer import promote
from byoo_surface.layer.memory import MemoryView
from byoo_surface.layer.refusals import Refused, SurfaceError
from sets_kit import held, land, lifted, started
from surface_kit import ANA, BO, BOT

from byoo.process import RefusalKind
from byoo.step import Step


def test_R12_a_promotion_trial_shows_what_would_enter_and_leaves_working_material_out():
    s, instance = started()
    before = held(s, instance)
    got = promote.trial(s.session(BOT, instance), "lift", ["s1", "s2"])
    assert isinstance(got, promote.PromotionTrial), got
    assert held(s, instance)[:2] == before[:2]  # the deliverable, and the version, unchanged
    assert set(got.entering) == {lifted("s1")}
    assert got.entering[lifted("s1")]["type"] == "crate"
    assert got.left_out == (("s2", "a rough scrap is working material, not yet checked"),)
    assert got.trial.params == {"records": ["s1"]} and got.handle
    assert got.findings == got.trial.findings and got.refused is None


def test_R12_a_promotion_of_working_material_only_has_nothing_to_trial():
    s, instance = started()
    got = promote.trial(s.session(BOT, instance), "lift", ["s2"])
    assert got.trial is None and got.handle is None and got.entering == {}
    assert [name for name, _ in got.left_out] == ["s2"]


def test_R12_a_promotion_the_base_refuses_shows_the_refusal_whole():
    s, instance = started()
    got = promote.trial(s.session(BOT, instance), "lift", ["s1", "c1"])  # c1 is no scrap
    assert isinstance(got, promote.PromotionTrial) and got.trial is None and got.handle is None
    assert isinstance(got.refused, Refused)
    assert got.refused.refusal.kind is RefusalKind.NOT_ADMISSIBLE


def test_R12_the_landing_needs_a_person_s_act_and_an_agent_s_attempt_is_refused():
    s, instance = started()
    tried = promote.trial(s.session(BOT, instance), "lift", ["s1", "s2"])
    before = held(s, instance)
    by_agent = promote.land(s.session(BOT, instance), tried.handle, {"stamp": "Bot stamps"})
    assert isinstance(by_agent, Refused)
    assert by_agent.refusal.kind is RefusalKind.PLAN_WITHOUT_PERSON
    assert held(s, instance) == before
    by_person = promote.land(s.session(BO, instance), tried.handle, {"stamp": "Bo promotes s1"})
    assert isinstance(by_person, ops.Landed), by_person
    records = held(s, instance)[1].records
    assert lifted("s1") in records and "s1" not in records and records["s2"]["status"] == "rough"


def test_R12_at_landing_the_deliverable_is_judged_again_and_equals_a_fresh_read():
    s, instance = started()
    tried = promote.trial(s.session(ANA, instance), "lift", ["s1"])
    got = promote.land(s.session(ANA, instance), tried.handle, {"stamp": "Ana promotes s1"})
    fresh = ops.findings(s.session(ANA, instance))
    assert tuple(r.finding for r in fresh.findings) == got.landing.findings
    product = promote.deliverable(s.session(ANA, instance))
    names = {p.name for p in product.records}
    assert lifted("s1") in names and not names & {"s1", "s2"}
    assert product.version == held(s, instance)[0] == got.version  # current after the promotion


def test_R12_a_trial_naming_working_material_is_not_landed_by_the_promotion():
    s, instance = started()
    direct = ops.act(s.session(ANA, instance), "lift", "trial", params={"records": ["s1", "s2"]})
    assert isinstance(direct, ops.Tried)
    before = held(s, instance)
    got = promote.land(s.session(ANA, instance), direct.handle, {"stamp": "Ana stamps"})
    assert isinstance(got, SurfaceError) and got.kind == promote.WORKING
    assert "s2" in got.found
    assert held(s, instance) == before


def test_R12_working_material_checked_since_the_trial_is_promotable():
    s, instance = started()
    land(s, BOT, instance, "check", {"record": "s2", "to": "fair"})
    got = promote.trial(s.session(BOT, instance), "lift", ["s1", "s2"])
    assert set(got.entering) == {lifted("s1"), lifted("s2")} and got.left_out == ()


def test_R3_a_promotion_writes_only_through_the_step(monkeypatch):
    s, instance = started()
    calls, original = [], MemoryView.replace

    def replace(view, *args):
        calls.append(sys._getframe(1).f_code)
        return original(view, *args)

    monkeypatch.setattr(MemoryView, "replace", replace)
    tried = promote.trial(s.session(BOT, instance), "lift", ["s1", "s2"])
    assert calls == []
    promote.land(s.session(BOT, instance), tried.handle, {"stamp": "Bot stamps"})
    assert calls == []  # refused by the base before any write
    promote.land(s.session(ANA, instance), tried.handle, {"stamp": "Ana stamps"})
    assert calls == [Step.land.__code__]
