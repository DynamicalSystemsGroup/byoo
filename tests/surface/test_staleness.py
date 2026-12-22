"""R-15 (F-10): staleness of interpretations tied to the records they read, on the synthetic pairing.

**Pairing.** The extended `crates` pairing of `sets_kit`: neither SCAT's nor ANT's entry says that a record is an
interpretation resting on others (need SN-8). Its marks part makes each `reading` an interpretation whose
grounds are the records its `grounds` names; `ClaimMarks` also states each reading's claim as a checkable
statement.

Seeded with the three cases of UC-23: `r1` rests on `c1` and `c2`, and `c1` is taken away (orphaned); `r2`
rests on `c3` and `c4`, and `c4`'s figures change (drifted); `r3` rests on `c3` and claims that `c3` is the
heaviest crate, and `c4` grows heavier than it while `c3`'s figures hold (the claim no longer supported). Drift
and orphaning are read from the store's history: the act that last changed each record. The third case is met
where the pairing states its claims, and where it states none the surface says that the case is not applicable
(the ACE's ruling of 21:30, need SN-13). The product (the deliverable as the layer presents it, which the export
reads) presents none of the stale interpretations as current.
"""

from __future__ import annotations

import sys

from byoo_surface.layer import promote, staleness
from byoo_surface.layer.memory import MemoryStore, MemoryView
from byoo_surface.layer.refusals import SurfaceError
from sets_kit import ClaimMarks, held, land, started
from surface_kit import ANA, BOT, crate


def _three_cases(s, instance):
    land(s, ANA, instance, "unstow", {"record": "c1"})
    land(s, BOT, instance, "stow", {"record": "c4", "crate": crate(weight=20, colour="black")})


def test_R15_nothing_is_stale_while_the_grounds_hold():
    s, instance = started(marks=ClaimMarks())
    got = staleness.stale(s.session(BOT, instance))
    assert isinstance(got, staleness.StaleRead)
    assert (got.orphaned, got.drifted, got.unsupported) == ((), (), ())
    assert got.version == held(s, instance)[0]


def test_R15_the_three_cases_are_listed_where_the_pairing_states_its_claims():
    s, instance = started(marks=ClaimMarks())
    _three_cases(s, instance)
    got = staleness.stale(s.session(BOT, instance))
    assert [(x.name, x.missing) for x in got.orphaned] == [("r1", ("c1",))]
    assert [(x.name, x.changed) for x in got.drifted] == [("r2", ("c4",))]
    assert got.unsupported == ("r3",)
    assert got.claims == staleness.CLAIMS_STATED


def test_R15_the_product_presents_no_stale_interpretation_as_current():
    s, instance = started(marks=ClaimMarks())
    _three_cases(s, instance)
    presented = {p.name: p for p in promote.deliverable(s.session(BOT, instance)).records}
    assert not any(presented[n].current for n in ("r1", "r2", "r3"))
    assert all(presented[n].why for n in ("r1", "r2", "r3"))
    assert all(presented[n].current for n in ("c2", "c3", "c4"))


def test_R15_where_the_pairing_states_no_claims_the_third_case_is_not_applicable():
    s, instance = started()
    _three_cases(s, instance)
    got = staleness.stale(s.session(BOT, instance))
    assert [x.name for x in got.orphaned] == ["r1"] and [x.name for x in got.drifted] == ["r2"]
    assert got.unsupported == () and got.claims == staleness.NO_CLAIMS
    presented = {p.name: p for p in promote.deliverable(s.session(BOT, instance)).records}
    assert presented["r3"].current  # nothing judges the claim; the finding is recorded, not hidden


def test_R15_an_interpretation_restated_after_its_ground_changed_is_current_again():
    s, instance = started()
    _three_cases(s, instance)
    land(s, ANA, instance, "restate", {"record": "r2", "fields": {"text": "c4 is now heavier"}})
    got = staleness.stale(s.session(BOT, instance))
    assert [x.name for x in got.drifted] == [] and [x.name for x in got.orphaned] == ["r1"]


def test_R15_a_ground_changed_and_changed_back_has_still_drifted():
    s, instance = started()
    before = held(s, instance)[1].records["c3"]
    land(s, BOT, instance, "stow", {"record": "c3", "crate": crate(weight=1)})
    land(s, BOT, instance, "stow", {"record": "c3", "crate": before})
    names = [x.name for x in staleness.stale(s.session(BOT, instance)).drifted]
    assert names == ["r2", "r3"]


def test_R15_a_ground_changed_back_after_the_interpretation_was_restated_has_drifted():
    s, instance = started()
    seeded = held(s, instance)[1].records["c4"]
    land(s, BOT, instance, "stow", {"record": "c4", "crate": crate(weight=1)})
    land(s, ANA, instance, "restate", {"record": "r2", "fields": {"text": "c4 is light now"}})
    assert staleness.stale(s.session(BOT, instance)).drifted == ()
    land(s, BOT, instance, "stow", {"record": "c4", "crate": seeded})
    assert [x.name for x in staleness.stale(s.session(BOT, instance)).drifted] == ["r2"]


def test_R15_a_whole_set_and_the_same_acts_one_by_one_give_the_same_staleness():
    """N acts at one version (a bulk landing's one write) and N acts over N versions read the same."""
    from byoo_surface.layer import bulk

    acts = (
        bulk.Candidate("stow", {"record": "c4", "crate": crate(weight=20, colour="black")}),
        bulk.Candidate("stow", {"record": "c9", "crate": crate(weight=1)}),
    )
    whole, one_by_one = started(marks=ClaimMarks()), started(marks=ClaimMarks())
    s, instance = whole
    tried = bulk.trial(s.session(BOT, instance), acts)
    assert isinstance(bulk.land(s.session(BOT, instance), tried.handles), bulk.SetLanded)
    assert len({a.version for a in s.store.history(instance)[-2:]}) == 1  # one version, two acts
    t, other = one_by_one
    for c in acts:
        land(t, BOT, other, c.action, c.params)
    assert len({a.version for a in t.store.history(other)[-2:]}) == 2

    def read(surface, inst):
        got = staleness.stale(surface.session(BOT, inst))
        return ([(x.name, x.changed) for x in got.drifted], got.orphaned, got.unsupported)

    assert read(s, instance) == read(t, other) == ([("r2", ("c4",))], (), ("r3",))
    land(s, ANA, instance, "restate", {"record": "r2", "fields": {"text": "c4 is heavy"}})
    land(t, ANA, other, "restate", {"record": "r2", "fields": {"text": "c4 is heavy"}})
    assert read(s, instance) == read(t, other) == ([], (), ("r3",))


def test_R15_a_store_that_keeps_no_state_by_version_is_the_surface_s_error():
    s, instance = started(store=MemoryStore())
    got = staleness.stale(s.session(BOT, instance))
    assert isinstance(got, SurfaceError) and got.kind == staleness.NO_PAST


def test_R3_staleness_writes_nothing(monkeypatch):
    s, instance = started(marks=ClaimMarks())
    _three_cases(s, instance)
    calls, original = [], MemoryView.replace

    def replace(view, *args):
        calls.append(sys._getframe(1).f_code)
        return original(view, *args)

    monkeypatch.setattr(MemoryView, "replace", replace)
    before = held(s, instance)
    staleness.stale(s.session(BOT, instance))
    promote.deliverable(s.session(BOT, instance))
    assert calls == [] and held(s, instance) == before
