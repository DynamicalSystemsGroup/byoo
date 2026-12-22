"""R-12 (F-5): bulk trial and land, on the synthetic pairing.

**Pairing.** The extended `crates` pairing of `sets_kit`, since neither SCAT's nor ANT's entry declares what
the set needs (a process refusal that protects reviewed work, chosen per record): see `sets_kit`'s note.

The UC-20 shape: a set holding candidates that fit, two outside the domain's shape (crates with no weight,
a hard finding) and one matching a record already reviewed (a crate sealed with a stamp, which the process
does not let `stow` rewrite). A bulk trial shows the findings and which candidates would land and which are
refused, with the base's refusal, before any write: nothing moves. It follows design 7.3: the candidates are
trialled in order on a batch view whose overlay takes each accepted trial and moves to `<pinned>+<n>`;
every candidate is trialled, each on the overlay of the earlier accepted ones only, and every refusal is
listed with its reason (the ACE's ruling on bulk trial). A set lands whole, in trial
order on a fresh batch view, in one write, or is refused whole; the reviewed record is unchanged either way.

R-3 for bulk: the store's write entries are spied. Each landing of the set is `Step.land` calling the batch
view's `replace`; the one write of the set is that `replace`'s last call; the version moves once.
"""

from __future__ import annotations

import sys

import pytest
from byoo_surface.layer import bulk
from byoo_surface.layer import operations as ops
from byoo_surface.layer.memory import MemoryStore, MemoryView
from byoo_surface.layer.refusals import Refused, SurfaceError
from sets_kit import SetView, held, land, started
from surface_kit import ANA, BO, BOT, crate

from byoo.process import RefusalKind
from byoo.step import StateSpaceRefusal, Step, StepRefusalKind

C = bulk.Candidate
BATCH_REPLACE = bulk.Batch.replace.__code__  # taken before any spy wraps it


def _reviewed(s, instance):
    """`c1` sealed by a keeper with a stamp: the reviewed record, its signature landed."""
    land(s, ANA, instance, "seal", {"record": "c1", "to": "shut"}, stamp="Ana checked c1")
    view = s.store.open(instance)
    return view.copy().records["c1"], [r for r in view.process_records() if r.name == "stamp"]


UC20 = (
    C("stow", {"record": "c5", "crate": crate(weight=2, colour=None)}),
    C("stow", {"record": "c1", "crate": crate(weight=1, colour="pink")}),
    C("stow", {"record": "c6", "crate": crate(weight=None)}),
    C("stow", {"record": "c7", "crate": crate(weight=7)}),
    C("stow", {"record": "c8", "crate": crate(weight=None, colour="white")}),
)


def test_R12_a_bulk_trial_lists_every_refusal_with_its_reason_before_any_write():
    """UC-20's shape: two candidates outside the domain's shape and one matching a reviewed record, among
    two that fit. Every candidate is trialled; each refusal is listed with the base's reason; the
    would-land and would-refuse sets are complete; nothing is written; the reviewed record is unchanged."""
    s, instance = started()
    record, stamps = _reviewed(s, instance)
    before = held(s, instance)
    got = bulk.trial(s.session(BOT, instance), UC20)
    assert isinstance(got, bulk.SetTrial)
    assert held(s, instance) == before  # nothing written, the version unchanged
    assert got.version == before[0] and not got.lands and got.handles == ()
    assert [c.candidate for c in got.candidates] == list(UC20)
    outcomes = [c.outcome for c in got.candidates]
    assert outcomes == [bulk.WOULD_LAND, bulk.REFUSED, bulk.REFUSED, bulk.WOULD_LAND, bulk.REFUSED]
    assert not any(c.outcome == "not trialled" for c in got.candidates)
    c5, c1, c6, c7, c8 = got.candidates
    assert [(f.id, f.record) for f in c5.trial.findings] == [("crate-colour", "c5")]
    assert c1.trial is None and c1.refusal.kind is RefusalKind.NOT_ADMISSIBLE
    assert "a shut crate stays as it is" in c1.refusal.required + c1.refusal.found
    for bad, name in ((c6, "c6"), (c8, "c8")):
        assert bad.trial is None and isinstance(bad.refusal, StateSpaceRefusal)
        assert [(f.id, f.record, f.sense) for f in bad.refusal.findings] == [
            ("crate-weight", name, "hard")
        ]
        assert bad.refusal.found and bad.refusal.required
    assert c7.trial is not None and c7.refusal is None
    assert c7.trial.version == f"{got.version}+1"  # judged on the overlay of the accepted c5 only
    view = s.store.open(instance)
    assert view.copy().records["c1"] == record
    assert [r for r in view.process_records() if r.name == "stamp"] == stamps


def test_R12_a_refused_candidate_does_not_enter_the_overlay_of_later_candidates():
    """Reading: each candidate is judged on the state with the EARLIER ACCEPTED candidates applied, and
    no refused one. Here a refused candidate would have made `c9` a shut crate; the later `stow c9` is
    judged as if it never came, so it would land, and the set is still refused whole."""
    s, instance = started()
    shut_no_weight = crate(weight=None, status="shut")
    set_ = (
        C("stow", {"record": "c9", "crate": shut_no_weight}),
        C("stow", {"record": "c9", "crate": crate(weight=3)}),
    )
    got = bulk.trial(s.session(BOT, instance), set_)
    first, later = got.candidates
    assert first.outcome == bulk.REFUSED and isinstance(first.refusal, StateSpaceRefusal)
    assert later.outcome == bulk.WOULD_LAND and later.trial.version == got.version
    assert later.trial.changes["c9"][0] is None  # c9 did not exist in the state it was judged on
    assert not got.lands and got.handles == ()
    # the control: had the first been accepted, the second meets a shut crate and is refused
    accepted = bulk.trial(
        s.session(BOT, instance),
        (C("stow", {"record": "c9", "crate": crate(weight=1, status="shut")}), set_[1]),
    )
    assert [c.outcome for c in accepted.candidates] == [bulk.WOULD_LAND, bulk.REFUSED]


def test_R12_a_set_that_would_land_lands_whole_in_one_write():
    s, instance = started()
    good = (UC20[0], C("stow", {"record": "c7", "crate": crate(weight=8)}))
    tried = bulk.trial(s.session(BOT, instance), good)
    assert tried.lands and len(tried.handles) == 2
    assert [(f.id, f.record) for f in tried.findings] == [("crate-colour", "c5")]
    entries, moved = len(held(s, instance)[3]), len(s.store.history(instance))
    got = bulk.land(s.session(BOT, instance), tried.handles)
    assert isinstance(got, bulk.SetLanded), got
    version, copy, _, trajectory = held(s, instance)
    assert got.version == version and {"c5", "c7"} <= set(copy.records)
    assert [e.action for e in trajectory[entries:]] == ["stow", "stow"]
    assert all(e.actor == "Bot" for e in trajectory[entries:])
    assert s.store.wholes == 1  # one write for the set
    acts = s.store.history(instance)[moved:]
    assert len(acts) == 2 and {a.version for a in acts} == {version}  # one act holds the set
    assert [k.landed for k in ops.trials.all_kept(s.store, instance)] == [version, version]


def test_R12_each_trial_carries_the_version_it_meets_at_landing():
    """Two candidates whose action is a trial by default: the second is trialled on the overlay at
    `<pinned>+1`, so at landing it meets the version its trial carries (design 7.3's example)."""
    s, instance = started()
    pair = (
        C("hoist", {"record": "c5", "crate": crate(weight=2)}),
        C("hoist", {"record": "c6", "crate": crate(weight=3)}),
    )
    tried = bulk.trial(s.session(ANA, instance), pair)
    pinned = tried.version
    assert [c.trial.version for c in tried.candidates] == [pinned, f"{pinned}+1"]
    stamps = ({"stamp": "Ana stamps c5"}, {"stamp": "Ana stamps c6"})
    got = bulk.land(s.session(BO, instance), tried.handles, stamps)  # another person decides
    assert isinstance(got, bulk.SetLanded), got
    assert {"c5", "c6"} <= set(held(s, instance)[1].records)
    assert [r.content for r in held(s, instance)[2] if r.name == "stamp"][-2:] == [
        "Ana stamps c5",
        "Ana stamps c6",
    ]


def test_R12_a_trial_of_a_set_cannot_land_outside_it():
    s, instance = started()
    pair = (UC20[0], C("stow", {"record": "c7", "crate": crate(weight=8)}))
    tried = bulk.trial(s.session(BOT, instance), pair)
    before = held(s, instance)
    got = ops.act(s.session(BOT, instance), "stow", "land", trial=tried.handles[1])
    assert isinstance(got, Refused) and got.refusal.kind is StepRefusalKind.STATE_CHANGED
    assert held(s, instance) == before


def test_R12_a_refusal_at_landing_leaves_no_part_of_the_set_in_the_state():
    s, instance = started()
    pair = (
        C("hoist", {"record": "c5", "crate": crate(weight=2)}),
        C("hoist", {"record": "c6", "crate": crate(weight=3)}),
    )
    tried = bulk.trial(s.session(ANA, instance), pair)
    before = held(s, instance)
    got = bulk.land(s.session(ANA, instance), tried.handles, ({"stamp": "Ana stamps c5"}, {}))
    assert isinstance(got, bulk.SetRefused) and got.place == 1
    assert got.refused.refusal.kind is RefusalKind.DECLARATION_UNMET
    assert held(s, instance) == before and s.store.wholes == 0  # c5 is not in the state either


def test_R12_a_person_s_act_is_the_base_s_check_for_each_candidate():
    s, instance = started()
    pair = (C("hoist", {"record": "c5", "crate": crate(weight=2)}),)
    tried = bulk.trial(s.session(BOT, instance), pair)
    before = held(s, instance)
    got = bulk.land(s.session(BOT, instance), tried.handles, ({"stamp": "Bot stamps"},))
    assert isinstance(got, bulk.SetRefused)
    assert got.refused.refusal.kind is RefusalKind.PLAN_WITHOUT_PERSON
    assert held(s, instance) == before


def test_R12_the_reviewed_record_is_unchanged_by_a_trial_a_refusal_and_a_landing():
    s, instance = started()
    record, stamps = _reviewed(s, instance)
    session = s.session(ANA, instance)
    bulk.trial(session, UC20)
    refused = bulk.trial(session, (UC20[1],))
    assert refused.candidates[0].outcome == bulk.REFUSED
    landed = bulk.land(session, bulk.trial(session, (UC20[0],)).handles)
    assert isinstance(landed, bulk.SetLanded)
    view = s.store.open(instance)
    assert view.copy().records["c1"] == record
    assert [r for r in view.process_records() if r.name == "stamp"] == stamps


def test_R12_a_store_moved_since_the_trial_refuses_the_whole_set_by_the_base():
    s, instance = started()
    tried = bulk.trial(s.session(BOT, instance), (UC20[0],))
    land(s, BO, instance, "stow", {"record": "c8", "crate": crate()})
    before = held(s, instance)
    got = bulk.land(s.session(BOT, instance), tried.handles)
    assert isinstance(got, bulk.SetRefused) and got.place == 0
    assert got.refused.refusal.kind is StepRefusalKind.STATE_CHANGED
    assert [a.action for a in got.refused.since] == ["stow"]
    assert held(s, instance) == before


@pytest.mark.parametrize("whole", [False, True])
def test_R12_a_refused_set_carries_every_act_landed_since_its_trial(whole):
    """Two acts land after the set's trial, as two versions or as one whole set at one version: the base's
    STATE_CHANGED carries both in `since`, in order."""
    s, instance = started()
    tried = bulk.trial(s.session(BOT, instance), (UC20[0],))
    moves = (
        C("stow", {"record": "c8", "crate": crate(weight=8)}),
        C("stow", {"record": "c9", "crate": crate(weight=9)}),
    )
    if whole:
        other = bulk.trial(s.session(BO, instance), moves)
        assert isinstance(bulk.land(s.session(BO, instance), other.handles), bulk.SetLanded)
    else:
        for c in moves:
            land(s, BO, instance, c.action, c.params)
    got = bulk.land(s.session(BOT, instance), tried.handles)
    assert isinstance(got, bulk.SetRefused)
    assert got.refused.refusal.kind is StepRefusalKind.STATE_CHANGED
    assert [(a.action, a.actor) for a in got.refused.since] == [("stow", "Bo"), ("stow", "Bo")]
    assert len({a.version for a in got.refused.since}) == (1 if whole else 2)


def test_R12_a_store_moved_under_the_set_s_write_is_re_run_and_refused_by_the_base(monkeypatch):
    s, instance = started()
    tried = bulk.trial(s.session(BOT, instance), (UC20[0],))
    original, moved = SetView.replace_whole, []

    def racing(view, copy, records, entries):
        if not moved:
            moved.append(land(s, BO, instance, "stow", {"record": "c8", "crate": crate()}))
        return original(view, copy, records, entries)

    monkeypatch.setattr(SetView, "replace_whole", racing)
    got = bulk.land(s.session(BOT, instance), tried.handles)
    assert isinstance(got, bulk.SetRefused)
    assert got.refused.refusal.kind is StepRefusalKind.STATE_CHANGED
    assert "c5" not in held(s, instance)[1].records and s.store.wholes == 0


def test_R12_bulk_land_on_a_store_with_no_whole_write_is_the_surface_s_error_and_writes_nothing():
    s, instance = started(store=MemoryStore())
    tried = bulk.trial(s.session(BOT, instance), (UC20[0],))
    assert tried.lands
    before = held(s, instance)
    got = bulk.land(s.session(BOT, instance), tried.handles)
    assert isinstance(got, SurfaceError) and got.kind == bulk.NO_WHOLE
    assert held(s, instance) == before


def test_R12_an_empty_set_is_the_surface_s_error():
    s, instance = started()
    got = bulk.land(s.session(BOT, instance), ())
    assert isinstance(got, SurfaceError) and got.kind.startswith("surface:")


# ---- R-3 for bulk -----------------------------------------------------------------------------------


class Spy:
    """Records the caller of every write entry: the core view's `replace`, the batch view's `replace` and
    the store's whole write."""

    def __init__(self, monkeypatch):
        self.calls: list[tuple[str, object]] = []
        for owner, name in ((MemoryView, "replace"), (bulk.Batch, "replace")):
            self._wrap(monkeypatch, owner, name)
        self._wrap(monkeypatch, SetView, "replace_whole")

    def _wrap(self, monkeypatch, owner, name):
        original, calls = getattr(owner, name), self.calls

        def wrapped(view, *args):
            calls.append((f"{owner.__name__}.{name}", sys._getframe(1).f_code))
            return original(view, *args)

        monkeypatch.setattr(owner, name, wrapped)


@pytest.mark.parametrize("people", [False, True])
def test_R3_a_bulk_landing_writes_through_the_step_once_for_the_whole_set(monkeypatch, people):
    s, instance = started()
    spy = Spy(monkeypatch)
    action, who = ("hoist", ANA) if people else ("stow", BOT)
    set_ = tuple(C(action, {"record": f"c{n}", "crate": crate(weight=n)}) for n in (5, 6, 7))
    tried = bulk.trial(s.session(who, instance), set_)
    assert spy.calls == []  # the trial phase writes nothing
    versions = len({a.version for a in s.store.history(instance)})
    stamps = tuple({"stamp": "Ana stamps"} for _ in set_) if people else None
    got = bulk.land(s.session(who, instance), tried.handles, stamps)
    assert isinstance(got, bulk.SetLanded), got
    batch = [code for name, code in spy.calls if name == "Batch.replace"]
    whole = [code for name, code in spy.calls if name == "SetView.replace_whole"]
    core = [code for name, code in spy.calls if name == "MemoryView.replace"]
    assert batch == [Step.land.__code__] * 3  # each landing of the set is the base's step
    assert whole == [BATCH_REPLACE]  # the set's one write is the batch view's last call
    assert core == []
    assert len({a.version for a in s.store.history(instance)}) == versions + 1  # one move


def test_R3_a_refused_set_makes_no_write(monkeypatch):
    s, instance = started()
    spy = Spy(monkeypatch)
    _reviewed(s, instance)
    spy.calls.clear()
    tried = bulk.trial(s.session(BOT, instance), UC20)
    assert not tried.lands and spy.calls == []
