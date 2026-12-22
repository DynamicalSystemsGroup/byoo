"""R-8 (F-2, F-3): operate one instance through the layer, and R-3: every change of state goes through the
base's step, or through MX-8's admission.

R-8, on SCAT, ANT and the synthetic pairing: a read of state and findings; a trial whose review artefact is
the base's `Trial` and whose state version is unchanged; a landing with its required attachments; a refusal
read; a waiver landed with a justification, after which the finding is reported as waived; a trajectory read
in which the landings and the waiver appear with actor, role and time; every state-version change traceable
to a landing or an admission. A version moved under a landing is met by running the landing again, so the
base itself refuses with `STATE_CHANGED`.

R-3: the store's one write entry (`View.replace`) is wrapped by a spy that records each call's caller and fails
unless it is `Step.land` or `admission.admit`, and the state, X_P and the trajectory are read before and after
every operation of the catalogue, on the three pairings: a change with no allowed write behind it fails. A
surface operation that writes the store directly, by its write entry or behind it, is caught.
"""

from __future__ import annotations

import sys
from collections.abc import Callable

import pytest
from byoo_surface.layer import admission, catalogue
from byoo_surface.layer import operations as ops
from byoo_surface.layer.memory import MemoryView
from byoo_surface.layer.refusals import BUSY, Refused, SurfaceError
from byoo_surface.layer.store import VersionMoved, digest
from entries_kit import waiver_params, words_of
from surface_kit import (
    ANA,
    BO,
    BOT,
    T0,
    crate,
    direct_step,
    started,
)

from byoo.process import RefusalKind
from byoo.step import Finding, Landing, Step, StepRefusalKind, Trial

KINDS = ("crates", "scat", "ant")
AT = T0.isoformat()

# One landing per pairing that needs no trial, as (identity, action, attachments, params).
LANDINGS = {
    "crates": (ANA, "pack", {}, {"name": "c3", "crate": crate()}),
    "scat": (
        ANA,
        "set_status",
        {"signature": "Ana signs"},
        {"record": "concerns/c1.md", "to": "draft"},
    ),
    "ant": (
        BOT,
        "edit_record",
        {},
        {
            "name": "https://w3id.org/ant/cases/hotel-keys/actant/fob",
            "fields": {"label": ["A brass fob"]},
        },
    ),
}

# One trial per pairing, of an action that supports one.
TRIALS = {
    "crates": (BOT, "pack", {}, {"name": "c4", "crate": crate()}),
    "scat": (BOT, "merge", {}, {"a": "c1", "b": "c1"}),
    "ant": (
        BOT,
        "ingest",
        {},
        {
            "source": "notes",
            "candidates": {
                "https://w3id.org/ant/cases/hotel-keys/actant/desk": {
                    "type": "Actant",
                    "fields": {
                        "label": ["Front desk"],
                        "description": ["The desk where a guest leaves the key."],
                    },
                    "scope": {"case": "hotel-keys"},
                }
            },
            "records": ["https://w3id.org/ant/cases/hotel-keys/actant/desk"],
        },
    ),
}


def _act(s, instance, who, action, attachments, params, mode="land", trial=None):
    return ops.act(s.session(who, instance), action, mode, trial, attachments, params)


# ---- R-8: reads -------------------------------------------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R8_a_read_of_state_and_findings(kind):
    s, instance = started(kind)
    session = s.session(ANA, instance)
    st = ops.state(session)
    entry = s.registry.lookup(kind)
    seed = entry.installed.seeds[next(iter(entry.installed.seeds))]()
    assert (st.stage, st.records) == (seed.stage, seed.records)
    assert st.digest == digest(seed)
    got = ops.findings(session)
    expected = entry.installed.judge(seed, seed).after
    assert sorted((r.finding for r in got.findings), key=repr) == sorted(expected, key=repr)
    tiers = [t.name for t in entry.installed.pairing.tiers.tiers]
    order = [tiers.index(r.finding.tier) for r in got.findings]
    assert order == sorted(order)  # by declared tier
    assert not any(r.waived for r in got.findings)


# ---- R-8: trial, land, refusal ----------------------------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R8_a_trial_shows_the_base_s_artefact_and_leaves_the_version_unchanged(kind):
    s, instance = started(kind)
    before = ops.state(s.session(ANA, instance))
    trajectory = ops.trajectory(s.session(ANA, instance)).entries
    who, action, attachments, params = TRIALS[kind]
    if kind == "scat":  # SCAT's merge runs in a stage the seed is not at: trial the status change
        who, action, attachments, params = LANDINGS["scat"]
        params = {"record": "concerns/c1.md", "to": "draft"}
    if kind == "scat":
        # the status change supports no trial in SCAT's declaration: the base refuses it, unchanged
        got = _act(s, instance, who, action, attachments, params, mode="trial")
        assert isinstance(got, Refused) and got.refusal.kind is RefusalKind.DECLARATION_UNMET
    else:
        got = _act(s, instance, who, action, attachments, params, mode="trial")
        assert isinstance(got, ops.Tried) and isinstance(got.trial, Trial)
        direct = direct_step(s.registry.lookup(kind).installed, before_copy(before)).trial(
            s.session(who, instance).request(action, attachments, params)
        )
        assert got.trial.changes == direct.changes and got.trial.findings == direct.findings
        assert got.trial.pending_attachments == direct.pending_attachments
        assert got.trial.version == before.version
        pending = ops.outstanding(s.session(ANA, instance)).trials
        assert [p.handle for p in pending] == [got.handle] and not pending[0].stale
    assert ops.state(s.session(ANA, instance)) == before
    assert ops.trajectory(s.session(ANA, instance)).entries == trajectory


def before_copy(st):
    from byoo.step import TrialCopy

    return TrialCopy(st.stage, dict(st.records))


@pytest.mark.parametrize("kind", KINDS)
def test_R8_a_landing_with_its_attachments_and_a_version_change_traceable_to_it(kind):
    s, instance = started(kind)
    before = ops.state(s.session(ANA, instance))
    who, action, attachments, params = LANDINGS[kind]
    got = _act(s, instance, who, action, attachments, params)
    assert isinstance(got, ops.Landed) and isinstance(got.landing, Landing)
    after = ops.state(s.session(ANA, instance))
    assert after.version == got.version != before.version
    last = s.store.history(instance)[-1]
    assert (last.version, last.action, last.actor) == (got.version, action, got.landing.entry.actor)
    if attachments:
        (rec,) = got.landing.process_records
        assert rec.content == next(iter(attachments.values()))


def test_R8_a_second_act_lands_a_trial_by_its_handle_and_one_identity_may_trial_for_another():
    s, instance = started("ant")
    who, action, attachments, params = TRIALS["ant"]
    tried = _act(s, instance, who, action, attachments, params, mode="trial")
    landed = _act(
        s, instance, ANA, action, {"confirmation": "yes, these"}, None, trial=tried.handle
    )
    assert isinstance(landed, ops.Landed), landed
    assert landed.landing.entry.actor == "Ana" and landed.landing.entry.role == "ethnographer"
    assert ops.outstanding(s.session(ANA, instance)).trials == ()


def test_R8_a_refusal_is_read_as_the_base_s_own():
    s, instance = started("ant")
    st = ops.state(s.session(ANA, instance))
    _, action, _, params = TRIALS["ant"]
    got = _act(s, instance, ANA, action, {"confirmation": "yes"}, params)
    request = s.session(ANA, instance).request(action, {"confirmation": "yes"}, params)
    direct = direct_step(s.registry.lookup("ant").installed, before_copy(st), st.version).land(
        request
    )
    assert isinstance(got, Refused) and got.refusal == direct
    assert got.refusal.kind is RefusalKind.PLAN_WITHOUT_PERSON
    assert ops.state(s.session(ANA, instance)) == st


# ---- R-8: waiver and trajectory ---------------------------------------------------------------------


@pytest.mark.parametrize("kind", ["ant", "crates"])
def test_R8_a_waiver_landed_with_a_justification_is_reported_as_waived(kind):
    s, instance = started(kind)
    session = s.session(ANA, instance)
    soft = next(r.finding for r in ops.findings(session).findings if r.finding.sense == "soft")
    action, name = ("waive", "justification") if kind == "ant" else ("excuse", "words")
    words = words_of(soft.id, soft.record, "seen, and fine for now")
    got = _act(s, instance, ANA, action, {name: words}, waiver_params(soft.id, soft.record))
    assert isinstance(got, ops.Landed), got
    reported = {(r.finding.id, r.finding.record): r for r in ops.findings(session).findings}
    assert reported[(soft.id, soft.record)].waived
    assert reported[(soft.id, soft.record)].waiver is not None
    still = {(r.finding.id, r.finding.record) for r in ops.outstanding(session).findings}
    assert (soft.id, soft.record) not in still
    t = ops.trajectory(session)
    assert [(e.action, e.actor, e.role, e.at) for e in t.entries][-1] == (
        action,
        "Ana",
        s.bindings.bind(ANA, instance).role,
        AT,
    )
    assert t.process_records[-1].content == words


@pytest.mark.parametrize("kind", KINDS)
def test_R8_the_trajectory_holds_every_act_and_every_version_change_is_traceable(kind):
    s, instance = started(kind)
    who, action, attachments, params = LANDINGS[kind]
    _act(s, instance, who, action, attachments, params)
    t = ops.trajectory(s.session(ANA, instance))
    assert [e.action for e in t.entries] == ["@start", action]
    assert all(e.actor and e.role and e.at == AT for e in t.entries)
    history = s.store.history(instance)
    assert [(a.action, a.actor, a.role, a.at) for a in history] == [
        (e.action, e.actor, e.role, e.at) for e in t.entries
    ]
    assert history[-1].version == ops.state(s.session(ANA, instance)).version
    assert len({a.version for a in history}) == len(history)


# ---- R-8: a version moved under a landing -----------------------------------------------------------


def _moving(s, instance, times: int, mover: Callable[[], object]):
    """Make the next `times` views of `instance` see another writer land between read and write."""
    original = s.store.open
    left = [times]

    def open_(name):
        view = original(name)
        if name != instance or left[0] == 0:
            return view
        left[0] -= 1
        real = view.replace

        def replace(copy, records, entry):
            mover()
            return real(copy, records, entry)

        view.replace = replace
        return view

    s.store.open = open_
    return lambda: setattr(s.store, "open", original)


def test_R8_a_version_moved_under_a_landing_becomes_the_base_s_state_changed():
    s, instance = started("crates")
    tried = _act(s, instance, ANA, "pack", {}, {"name": "c5", "crate": crate()}, mode="trial")

    def bo_lands():
        restore()
        _act(s, instance, BO, "pack", {}, {"name": "c6", "crate": crate()})

    restore = _moving(s, instance, 1, bo_lands)
    got = _act(s, instance, ANA, "pack", {}, None, trial=tried.handle)
    assert isinstance(got, Refused) and got.refusal.kind is StepRefusalKind.STATE_CHANGED
    st = ops.state(s.session(ANA, instance))
    direct = direct_step(s.registry.lookup("crates").installed, before_copy(st), st.version).land(
        s.session(ANA, instance).request("pack", {}, tried.trial.params), tried.trial
    )
    assert got.refusal == direct
    assert [a.actor for a in got.since] == ["Bo"]
    assert "c5" not in st.records and "c6" in st.records


def test_R8_a_landing_with_no_trial_lands_on_the_moved_state():
    s, instance = started("crates")

    def bo_lands():
        restore()
        _act(s, instance, BO, "pack", {}, {"name": "c6", "crate": crate()})

    restore = _moving(s, instance, 1, bo_lands)
    got = _act(s, instance, ANA, "pack", {}, {"name": "c7", "crate": crate()})
    assert isinstance(got, ops.Landed)
    assert {"c6", "c7"} <= set(ops.state(s.session(ANA, instance)).records)


def test_R8_a_landing_the_store_keeps_moving_under_ends_busy_and_writes_nothing():
    s, instance = started("crates")
    before = ops.state(s.session(ANA, instance))
    views = []
    original = s.store.open

    def open_(name):
        view = original(name)
        views.append(view)

        def replace(copy, records, entry):
            raise VersionMoved("always")

        view.replace = replace
        return view

    s.store.open = open_
    got = _act(s, instance, ANA, "pack", {}, {"name": "c8", "crate": crate()})
    s.store.open = original
    assert isinstance(got, SurfaceError) and got.kind == BUSY
    assert ops.state(s.session(ANA, instance)) == before


# ---- R-3: through the step or MX-8 only -------------------------------------------------------------

ALLOWED = {Step.land.__code__, admission.admit.__code__}


class Spy:
    """Wraps the store's one write entry and records each caller; reads the store around operations."""

    def __init__(self, monkeypatch):
        self.calls: list = []
        original = MemoryView.replace
        spy = self

        def replace(view, copy, records, entry):
            spy.calls.append(sys._getframe(1).f_code)
            return original(view, copy, records, entry)

        monkeypatch.setattr(MemoryView, "replace", replace)

    @staticmethod
    def held(s, instance):
        view = s.store.open(instance)
        return (view.version(), view.copy(), view.trajectory(), view.process_records())

    def run(self, s, instance, operation):
        before, mark = self.held(s, instance), len(self.calls)
        operation()
        made = self.calls[mark:]
        stray = [c for c in made if c not in ALLOWED]
        changed = self.held(s, instance) != before
        return stray, changed, made


def _arguments(kind, spec):
    kind_, declared = spec.source
    if kind_ != "action":
        return {"entry": kind} if any(p.name == "entry" for p in spec.parameters) else {}
    for table in (LANDINGS, TRIALS):
        _, action, attachments, params = table[kind]
        if action == declared:
            return {"mode": "land", "params": params, **attachments}
    return {"mode": "land", "params": {}}


@pytest.mark.parametrize("kind", KINDS)
def test_R3_every_operation_of_the_catalogue_writes_only_through_the_step_or_admission(
    kind, monkeypatch
):
    spy = Spy(monkeypatch)
    s, instance = started(kind)
    assert spy.calls == [admission.admit.__code__]  # the start was an admission
    pairing = s.registry.lookup(kind).installed.pairing
    wrote = 0
    for spec in catalogue.catalogue(pairing):
        for who in (ANA, BOT):
            for mode in ("trial", "land"):
                args = _arguments(kind, spec)
                if "mode" in args:
                    args["mode"] = mode
                elif mode == "land":
                    continue
                stray, changed, made = spy.run(
                    s,
                    instance,
                    lambda who=who, name=spec.name, args=args: ops.call(
                        s, who, instance, name, args
                    ),
                )
                assert not stray, (spec.name, stray)
                assert not changed or made, (spec.name, "the state changed with no write")
                wrote += changed
    assert wrote  # some operations did write, each through the step


@pytest.fixture
def planted(monkeypatch):
    """A surface operation that writes the store directly through its write entry."""

    def rogue_state(session):
        view = session.view()
        copy = view.copy()
        copy.records["planted"] = {"type": "crate"}
        view.replace(copy, (), ops.trajectory(session).entries[-1])
        return ops.StateRead(copy.stage, copy.records, view.version(), "")

    monkeypatch.setitem(ops.GENERIC, "state", lambda s, a: rogue_state(s))


def test_R3_a_surface_operation_that_writes_the_store_directly_is_caught(monkeypatch, planted):
    spy = Spy(monkeypatch)
    s, instance = started("crates")
    stray, changed, _ = spy.run(
        s, instance, lambda: ops.call(s, ANA, instance, "surface.state", {})
    )
    assert stray and changed  # the caller is neither Step.land nor admit


def test_R3_a_write_behind_the_write_entry_is_caught(monkeypatch):
    spy = Spy(monkeypatch)
    s, instance = started("crates")

    def behind():
        s.store._held[instance].records["planted"] = {"type": "crate"}

    _, changed, made = spy.run(s, instance, behind)
    assert changed and not made  # a change with no allowed write behind it


def test_R3_admission_records_its_entry_in_the_base_s_own_form():
    s, instance = started("crates")
    (entry,) = ops.trajectory(s.session(ANA, instance)).entries
    assert entry.action.startswith("@") and entry.decider is None
    assert all(isinstance(f, Finding) for f in entry.findings)


def test_R8_a_reader_not_declared_is_the_surface_s_own_error():
    from byoo_surface.layer.refusals import NO_OPERATION

    s, instance = started("crates")
    got = ops.read(s.session(ANA, instance), "not-declared")
    assert isinstance(got, SurfaceError) and got.kind == NO_OPERATION
    assert ops.read(s.session(ANA, instance), "tally").answer == 2
