"""R-13 (F-8): snapshot and return.

A snapshot is kept and read back with the state version it holds, its digest, its pairing version and the
findings its state had when it was taken (OP-3). A return yields a state equal to the snapshot's: X_D, the stage
and the pairing version (OP-1). The return is recorded as one trajectory entry with actor, role, time and
justification, and every earlier trajectory entry, process record, signature and waiver is unchanged and in
order: the trajectory and X_P are read before and after, and the after is the before plus exactly the return's
own entry and its two records. A return is admitted when its state has no hard finding beyond those the
snapshot recorded (OP-3). Admission is the operator's grant (OP-2): a snapshot by any bound identity, a return
by an identity bound in a person role, by default. Both go through the layer's one admission routine, so the
store's one write entry is called from `admission.admit` alone (R-3).
"""

from __future__ import annotations

import dataclasses
import sys

import pytest
from byoo_surface.layer import admission
from byoo_surface.layer import operations as ops
from byoo_surface.layer import snapshot as snap
from byoo_surface.layer.admission import Admitted
from byoo_surface.layer.catalogue import GENERIC
from byoo_surface.layer.memory import MemoryView
from byoo_surface.layer.migrate import Revised
from byoo_surface.layer.migrate import migrate as migrate_op
from byoo_surface.layer.refusals import (
    NOT_GRANTED,
    NOT_INSTALLED,
    VERSION_MOVED,
    Refused,
    SurfaceError,
)
from byoo_surface.layer.store import digest
from entries_kit import waiver_params, words_of
from surface_kit import (
    ANA,
    BO,
    BOT,
    T0,
    bindings_for,
    crate,
    crate_findings,
    crates_installed,
    kind_installed,
    started,
    surface,
)

from byoo.step import Finding, StateSpaceRefusal, TrialCopy, WholeJudge

KINDS = ("crates", "scat", "ant")
AT = T0.isoformat()


def _act(s, instance, who, action, attachments=None, params=None, mode="land", trial=None):
    return ops.act(s.session(who, instance), action, mode, trial, attachments or {}, params)


def _soft(s, instance):
    return next(
        r.finding
        for r in ops.findings(s.session(ANA, instance)).findings
        if r.finding.sense == "soft"
    )


def _evidence(s, instance, kind: str) -> None:
    """Land, on `instance`, a change of state and, where the pairing declares them, a signature and a
    waiver, so that a return has records of each kind to keep."""
    if kind == "crates":
        got = _act(s, instance, ANA, "pack", params={"name": "c3", "crate": crate()})
        assert isinstance(got, ops.Landed), got
        soft = _soft(s, instance)
        words = words_of(soft.id, soft.record, "seen")
        got = _act(
            s, instance, ANA, "excuse", {"words": words}, waiver_params(soft.id, soft.record)
        )
        assert isinstance(got, ops.Landed), got
        tried = _act(
            s,
            instance,
            ANA,
            "load_all",
            {"stamp": "Ana stamps"},
            {"crates": {"c5": crate()}},
            mode="trial",
        )
        assert isinstance(tried, ops.Tried), tried
        got = _act(s, instance, ANA, "load_all", {"stamp": "Ana stamps"}, trial=tried.handle)
        assert isinstance(got, ops.Landed), got
    elif kind == "scat":
        got = _act(
            s,
            instance,
            ANA,
            "set_status",
            {"signature": "Ana signs"},
            {"record": "concerns/c1.md", "to": "draft"},
        )
        assert isinstance(got, ops.Landed), got
    else:
        got = _act(
            s,
            instance,
            BOT,
            "edit_record",
            params={
                "name": "https://w3id.org/ant/cases/hotel-keys/actant/fob",
                "fields": {"label": ["A brass fob"]},
            },
        )
        assert isinstance(got, ops.Landed), got
        soft = _soft(s, instance)
        words = words_of(soft.id, soft.record, "seen")
        got = _act(
            s, instance, ANA, "waive", {"justification": words}, waiver_params(soft.id, soft.record)
        )
        assert isinstance(got, ops.Landed), got


def _whole(s, instance) -> dict:
    """Everything the store holds of `instance`, read through one view."""
    view = s.store.open(instance)
    copy = view.copy()
    return {
        "version": view.version(),
        "stage": copy.stage,
        "records": copy.records,
        "digest": digest(copy),
        "trajectory": view.trajectory(),
        "process": view.process_records(),
        "settings": s.store.settings(instance),
        "history": s.store.history(instance),
    }


# ---- R-13: a snapshot kept and read back -----------------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R13_a_snapshot_is_kept_and_read_back_with_its_state_version(kind):
    s, instance = started(kind)
    _evidence(s, instance, kind)
    before = _whole(s, instance)
    got = snap.snapshot(s.session(BO, instance), "first", "kept before the next step")
    assert isinstance(got, Admitted), got
    after = _whole(s, instance)
    # the state is unchanged; the snapshot is one new act
    assert (after["stage"], after["records"], after["digest"]) == (
        before["stage"],
        before["records"],
        before["digest"],
    )
    assert after["version"] == got.version != before["version"]
    assert after["trajectory"][: len(before["trajectory"])] == before["trajectory"]
    entry = after["trajectory"][-1]
    assert (entry.action, entry.actor, entry.role, entry.at) == (
        "@snapshot",
        "Bo",
        s.bindings.bind(BO, instance).role,
        AT,
    )
    kept = snap.snapshot_read(s.session(ANA, instance), "first")
    assert isinstance(kept, snap.Kept), kept
    assert kept.name == "first"
    assert kept.version == before["version"]
    assert kept.digest == before["digest"]
    assert (kept.stage, kept.records) == (before["stage"], before["records"])
    assert digest(kept.copy()) == before["digest"]
    pv = ops.pairing_version(s.session(ANA, instance))
    assert (kept.entry, dict(kept.versions)) == (pv.entry, dict(pv.current))
    assert (kept.actor, kept.role, kept.at) == ("Bo", entry.role, AT)
    assert kept.justification == "kept before the next step"
    listed = snap.snapshots(s.session(ANA, instance))
    assert [k.name for k in listed] == ["first"]
    assert listed[0] == kept


def test_R13_a_snapshot_records_the_findings_its_state_had_when_taken():
    s, instance = started("crates")
    session = s.session(ANA, instance)
    copy = s.store.open(instance).copy()
    expected = tuple(crate_findings(copy))
    assert expected  # the seed has a crate with no colour: a soft finding
    assert isinstance(snap.snapshot(session, "f", "with its findings"), Admitted)
    kept = snap.snapshot_read(session, "f")
    assert kept.findings == expected
    # the findings stay those of the time of taking, after the state moves on
    _act(s, instance, ANA, "pack", params={"name": "c7", "crate": crate(colour=None)})
    assert snap.snapshot_read(session, "f").findings == expected


def test_R13_a_snapshot_name_is_unique_and_an_unknown_one_is_the_surface_s_error():
    s, instance = started("crates")
    session = s.session(ANA, instance)
    assert isinstance(snap.snapshot(session, "one", "first"), Admitted)
    before = _whole(s, instance)
    again = snap.snapshot(session, "one", "again")
    assert isinstance(again, SurfaceError) and again.kind == snap.SNAPSHOT_EXISTS
    for bad in ("", "a/b", "../up", "has space"):
        got = snap.snapshot(session, bad, "bad name")
        assert isinstance(got, SurfaceError), (bad, got)
    for missing in (
        snap.snapshot_read(session, "none"),
        snap.return_to(session, "none", "back"),
    ):
        assert isinstance(missing, SurfaceError) and missing.kind == snap.NO_SNAPSHOT
        assert missing.found and missing.where and missing.required
    assert _whole(s, instance) == before


# ---- R-13: a return --------------------------------------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R13_a_return_yields_the_snapshot_s_state_and_loses_no_record(kind):
    s, instance = started(kind)
    assert isinstance(snap.snapshot(s.session(ANA, instance), "base", "the start"), Admitted)
    kept = snap.snapshot_read(s.session(ANA, instance), "base")
    _evidence(s, instance, kind)
    before = _whole(s, instance)
    assert before["digest"] != kept.digest
    got = snap.return_to(s.session(BO, instance), "base", "back to the start")
    assert isinstance(got, Admitted), got
    after = _whole(s, instance)
    # the state equals the snapshot's
    assert after["digest"] == kept.digest
    assert (after["stage"], after["records"]) == (kept.stage, kept.records)
    # every earlier entry, signature and waiver is kept, in order, and one entry is added
    assert after["trajectory"][:-1] == before["trajectory"]
    assert len(after["trajectory"]) == len(before["trajectory"]) + 1
    entry = after["trajectory"][-1]
    assert (entry.action, entry.actor, entry.role, entry.at) == (
        "@return",
        "Bo",
        s.bindings.bind(BO, instance).role,
        AT,
    )
    assert after["process"][: len(before["process"])] == before["process"]
    added = after["process"][len(before["process"]) :]
    assert [(r.name, r.action) for r in added] == [
        ("justification", "@return"),
        ("admission", "@return"),
    ]
    assert added[0].content == "back to the start"
    # the version is new: a trial made before the return cannot land after it
    assert after["version"] not in {before["version"], kept.version}
    assert after["history"][: len(before["history"])] == before["history"]
    assert after["history"][-1].version == after["version"]


@pytest.mark.parametrize("kind", ["crates", "scat", "ant"])
def test_R13_signatures_and_waivers_landed_after_the_snapshot_survive_the_return(kind):
    s, instance = started(kind)
    snap.snapshot(s.session(ANA, instance), "base", "the start")
    _evidence(s, instance, kind)
    landed = [r for r in _whole(s, instance)["process"] if not r.action.startswith(admission.MARK)]
    assert landed  # a signature, a stamp or a waiver
    snap.return_to(s.session(ANA, instance), "base", "back")
    kept = [r for r in _whole(s, instance)["process"] if not r.action.startswith(admission.MARK)]
    assert kept == landed


def test_R13_a_return_restores_the_stage():
    s, instance = started("crates")
    snap.snapshot(s.session(ANA, instance), "in-yard", "before the move")
    got = _act(s, instance, ANA, "move", params={"to": "dock"})
    assert isinstance(got, ops.Landed), got
    assert ops.state(s.session(ANA, instance)).stage == "dock"
    assert isinstance(snap.return_to(s.session(ANA, instance), "in-yard", "back"), Admitted)
    assert ops.state(s.session(ANA, instance)).stage == "yard"


def _revision_of_crates(**changes) -> Revised:
    return Revised.of(
        crates_installed(),
        name="crates-2",
        versions={"process": "crates-process 1", "domain": "crates-domain 2"},
        **changes,
    )


def test_R13_a_return_restores_the_pairing_version_the_snapshot_holds():
    from byoo_surface.layer import migrate

    instance = "crates-1"
    s = surface(
        crates_installed(), _revision_of_crates(), bindings=bindings_for("crates", instance)
    )
    assert isinstance(ops.start(s.session(ANA, instance), "crates", "first", "two"), Admitted)
    snap.snapshot(s.session(ANA, instance), "v1", "under the first version")
    got = migrate.migrate(s.session(ANA, instance), "crates-2", "to the second version")
    assert isinstance(got, migrate.Migrated), got
    moved = ops.pairing_version(s.session(ANA, instance))
    assert moved.entry == "crates-2" and moved.current["domain"] == "crates-domain 2"
    assert isinstance(snap.return_to(s.session(ANA, instance), "v1", "back"), Admitted)
    back = ops.pairing_version(s.session(ANA, instance))
    assert back.entry == "crates"
    assert dict(back.current) == {"process": "crates-process 1", "domain": "crates-domain 1"}
    assert dict(back.made_under) == dict(back.current)


def test_R13_a_return_to_a_pairing_version_no_longer_installed_is_refused():
    instance = "crates-1"
    store = None
    s = surface(crates_installed(), bindings=bindings_for("crates", instance))
    store = s.store
    ops.start(s.session(ANA, instance), "crates", "first", "two")
    snap.snapshot(s.session(ANA, instance), "v1", "under the first version")
    # the operator now installs `crates` at another version under the same name
    other = crates_installed(versions={"process": "crates-process 1", "domain": "crates-domain 9"})
    s2 = surface(other, bindings=bindings_for("crates", instance), store=store)
    before = _whole(s2, instance)
    got = snap.return_to(s2.session(ANA, instance), "v1", "back")
    assert isinstance(got, SurfaceError) and got.kind == NOT_INSTALLED, got
    assert _whole(s2, instance) == before


def test_R13_a_return_is_refused_on_a_hard_finding_the_snapshot_did_not_record():
    s, instance = started("crates")
    snap.snapshot(s.session(ANA, instance), "base", "the start")
    _act(s, instance, ANA, "pack", params={"name": "c3", "crate": crate()})
    kept = snap.snapshot_read(s.session(ANA, instance), "base")
    assert not any(f.hard for f in kept.findings)

    # The same pairing at the same version, whose judge now finds a light crate hard (as a judge that reads the
    # date might): the snapshot's state has a hard finding it did not record.
    def stricter(copy: TrialCopy):
        yield from crate_findings(copy)
        for name, rec in sorted(copy.records.items()):
            if rec.get("weight", 0) < 5:
                yield Finding("constraint", "crate-light", name, "stop", "hard", "too light")

    other = crates_installed(judge=WholeJudge(stricter))
    s2 = surface(other, bindings=bindings_for("crates", instance), store=s.store)
    before = _whole(s2, instance)
    got = snap.return_to(s2.session(ANA, instance), "base", "back")
    assert not isinstance(got, Admitted), got
    assert _whole(s2, instance) == before
    # refused by the base's own refusal, the new finding passed through unchanged
    assert isinstance(got, Refused) and isinstance(got.refusal, StateSpaceRefusal), got
    assert {f.id for f in got.refusal.findings} == {"crate-light"}


def test_R13_a_return_with_a_moved_look_is_the_surface_s_error():
    s, instance = started("crates")
    snap.snapshot(s.session(ANA, instance), "base", "the start")
    looked = ops.state(s.session(ANA, instance)).version
    _act(s, instance, BO, "pack", params={"name": "c3", "crate": crate()})
    before = _whole(s, instance)
    got = snap.return_to(s.session(ANA, instance), "base", "back", looked_at=looked)
    assert isinstance(got, SurfaceError) and got.kind == VERSION_MOVED, got
    assert _whole(s, instance) == before
    now = ops.state(s.session(ANA, instance)).version
    assert isinstance(snap.return_to(s.session(ANA, instance), "base", "back", now), Admitted)


# ---- OP-2: the operator's grant --------------------------------------------------------------------


def test_R13_any_bound_identity_may_take_a_snapshot_and_only_a_person_may_return_by_default():
    s, instance = started("crates")
    assert isinstance(snap.snapshot(s.session(BOT, instance), "by-bot", "an agent keeps"), Admitted)
    before = _whole(s, instance)
    got = snap.return_to(s.session(BOT, instance), "by-bot", "an agent goes back")
    assert isinstance(got, SurfaceError) and got.kind == NOT_GRANTED, got
    assert _whole(s, instance) == before
    assert isinstance(snap.return_to(s.session(ANA, instance), "by-bot", "a person"), Admitted)


def test_R13_the_operator_s_grant_decides_who_may_snapshot_and_return():
    instance = "crates-1"
    bindings = bindings_for("crates", instance, bot=frozenset({"return"}), bo=frozenset({"start"}))
    s = surface(crates_installed(), bindings=bindings)
    ops.start(s.session(ANA, instance), "crates", "first", "two")
    # bo holds a grant that does not name the snapshot: refused, though any bound identity has it by default
    got = snap.snapshot(s.session(BO, instance), "by-bo", "kept")
    assert isinstance(got, SurfaceError) and got.kind == NOT_GRANTED, got
    assert snap.snapshots(s.session(ANA, instance)) == ()
    assert isinstance(snap.snapshot(s.session(ANA, instance), "by-ana", "kept"), Admitted)
    # bot, an agent, holds the operator's grant of the return
    assert isinstance(snap.return_to(s.session(BOT, instance), "by-ana", "granted"), Admitted)


# ---- R-3: through the admission routine ------------------------------------------------------------


def test_R13_snapshot_and_return_write_only_through_the_admission_routine(monkeypatch):
    callers = []
    real = MemoryView.replace

    def spy(self, copy, records, entry):
        callers.append(sys._getframe(1).f_code)
        return real(self, copy, records, entry)

    monkeypatch.setattr(MemoryView, "replace", spy)
    s, instance = started("crates")
    callers.clear()
    snap.snapshot(s.session(ANA, instance), "base", "kept")
    _act(s, instance, ANA, "pack", params={"name": "c3", "crate": crate()})
    snap.return_to(s.session(ANA, instance), "base", "back")
    from byoo.step import Step

    assert callers == [
        admission.admit.__code__,
        Step.land.__code__,
        admission.admit.__code__,
    ]


# ---- generic operations ----------------------------------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R13_the_operations_are_generic_and_the_same_for_every_pairing(kind):
    from byoo_surface.layer import migrate

    specs = (*snap.SPECS, *migrate.SPECS)
    names = [spec.name for spec in specs]
    assert names == [
        GENERIC + "snapshot",
        GENERIC + "snapshots",
        GENERIC + "snapshot-read",
        GENERIC + "return",
        GENERIC + "migrate-look",
        GENERIC + "migrate",
    ]
    assert all(spec.source == ("generic", spec.name[len(GENERIC) :]) for spec in specs)
    calls = {**snap.CALLS, **migrate.CALLS}
    assert set(calls) == {spec.source[1] for spec in specs}
    # each is reached by name through its call, for every pairing alike
    s, instance = started(kind)
    session = s.session(ANA, instance)
    assert isinstance(calls["snapshot"](session, {"name": "n", "justification": "j"}), Admitted)
    assert [k.name for k in calls["snapshots"](session, {})] == ["n"]
    assert calls["snapshot-read"](session, {"name": "n"}).name == "n"
    assert isinstance(calls["return"](session, {"name": "n", "justification": "j"}), Admitted)
    installed = kind_installed(kind)
    assert installed.pairing is not None  # the specs read no declaration
    assert dataclasses.is_dataclass(specs[0])


# ---- OP-3: a snapshot records its state as it is, hard findings included --------------------------
#
# No fixture reaches a state with a standing hard finding (a start admits only a state wholly in X, and the
# step refuses a landing that introduces one), so these tests install the crates pairing with a judge whose
# weight rule is set after the start, as a rule that reads the date would be: the finding then stands, and
# landings that leave it standing are admitted by the base (it is present, not introduced). Findings are
# named as the base names them (DC-16: kind, rule id and record).


def _banded(rule: dict):
    def findings(copy: TrialCopy):
        yield from crate_findings(copy)
        if rule["on"]:
            for name, rec in sorted(copy.records.items()):
                if rule["band"](rec.get("weight", 0)):
                    yield Finding("constraint", "crate-band", name, "stop", "hard", "out of band")

    return WholeJudge(findings)


def _standing(rule: dict, seed: dict | None = None):
    """A crates instance whose state has one standing hard finding, on `c1`."""
    instance = "crates-1"
    seeds = {"mixed": lambda: TrialCopy("yard", seed or {"c1": crate(3), "c2": crate(9)})}
    s = surface(
        crates_installed(judge=_banded(rule), seeds=seeds),
        _revision_of_crates(judge=_banded(rule), seeds=seeds),
        bindings=bindings_for("crates", instance),
    )
    assert isinstance(ops.start(s.session(ANA, instance), "crates", "first", "mixed"), Admitted)
    rule["on"] = True
    return s, instance


def test_R13_a_snapshot_of_a_state_with_a_standing_hard_finding_is_kept_and_returned_to():
    rule = {"on": False, "band": lambda w: w < 5}
    s, instance = _standing(rule)
    got = snap.snapshot(s.session(BOT, instance), "as-is", "the state as it is")
    assert isinstance(got, Admitted), got
    kept = snap.snapshot_read(s.session(ANA, instance), "as-is")
    assert [f.key for f in kept.findings if f.hard] == [("constraint", "crate-band", "c1")]
    # a landing that leaves the finding standing is admitted by the base
    landed = _act(s, instance, ANA, "pack", params={"name": "c3", "crate": crate(9)})
    assert isinstance(landed, ops.Landed), landed
    before = _whole(s, instance)
    back = snap.return_to(s.session(ANA, instance), "as-is", "back to it")
    assert isinstance(back, Admitted), back
    after = _whole(s, instance)
    assert (after["records"], after["digest"]) == (kept.records, kept.digest)
    assert after["trajectory"][:-1] == before["trajectory"]
    assert after["process"][: len(before["process"])] == before["process"]
    assert len(after["process"]) == len(before["process"]) + 2


def test_R13_a_return_is_refused_on_a_new_hard_finding_beside_the_recorded_one():
    rule = {"on": False, "band": lambda w: w < 5}
    s, instance = _standing(rule)
    snap.snapshot(s.session(ANA, instance), "as-is", "the state as it is")
    rule["band"] = lambda w: w < 10  # c2 (9) is now out of band too
    before = _whole(s, instance)
    got = snap.return_to(s.session(ANA, instance), "as-is", "back")
    assert isinstance(got, Refused) and isinstance(got.refusal, StateSpaceRefusal), got
    assert [f.key for f in got.refusal.findings] == [("constraint", "crate-band", "c2")]
    assert _whole(s, instance) == before


def test_R13_a_return_is_refused_when_the_recorded_finding_is_gone_and_another_stands():
    rule = {"on": False, "band": lambda w: w < 5}
    s, instance = _standing(rule)
    snap.snapshot(s.session(ANA, instance), "as-is", "the state as it is")
    rule["band"] = lambda w: w > 5  # c1 now in band, c2 out: as many hard findings, another one
    before = _whole(s, instance)
    got = snap.return_to(s.session(ANA, instance), "as-is", "back")
    assert isinstance(got, Refused) and isinstance(got.refusal, StateSpaceRefusal), got
    assert [f.key for f in got.refusal.findings] == [("constraint", "crate-band", "c2")]
    assert _whole(s, instance) == before


def test_R13_a_snapshot_with_no_finding_returns_as_before():
    rule = {"on": False, "band": lambda w: False}
    s, instance = _standing(rule, seed={"c1": crate(9)})
    snap.snapshot(s.session(ANA, instance), "clean", "no finding")
    assert snap.snapshot_read(s.session(ANA, instance), "clean").findings == ()
    _act(s, instance, ANA, "pack", params={"name": "c3", "crate": crate(9)})
    assert isinstance(snap.return_to(s.session(ANA, instance), "clean", "back"), Admitted)
    assert set(ops.state(s.session(ANA, instance)).records) == {"c1"}


def test_R13_start_and_migrate_still_admit_only_a_state_wholly_in_x():
    rule = {"on": False, "band": lambda w: w < 5}
    s, instance = _standing(rule)
    snap.snapshot(s.session(ANA, instance), "as-is", "the state as it is")
    # a migration from a state with a standing hard finding is refused, with the finding listed
    before = _whole(s, instance)
    got = migrate_op(s.session(ANA, instance), "crates-2", "onward")
    assert isinstance(got, Refused) and isinstance(got.refusal, StateSpaceRefusal), got
    assert [f.key for f in got.refusal.findings] == [("constraint", "crate-band", "c1")]
    assert _whole(s, instance) == before
    # a start from a seed with a hard finding is refused, with the finding listed
    other = "crates-2"
    s2 = surface(crates_installed(), bindings=bindings_for("crates", other))
    got = ops.start(s2.session(ANA, other), "crates", "first", "weightless")
    assert not isinstance(got, Admitted), got
    assert isinstance(got, Refused) and [f.key for f in got.refusal.findings] == [
        ("constraint", "crate-weight", "c9")
    ]
    assert s2.store.settings(other) is None
