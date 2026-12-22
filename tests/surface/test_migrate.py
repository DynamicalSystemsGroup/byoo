"""R-14 (F-9): versioned pairings and migrate, on a copy of a real entry (ANT's) with a revised version.

The instance states the pairing version it was made under and the one it has, as the entry declares it (ANT's
domain name and version, DC-14). Two revisions are copies of ANT's installed pairing, made here and never
written to disk, each with the domain version revised and a changed declaration (UC-29):

- **revision A**, which the data satisfies: the practice type's field `description` is renamed `gloss`, with a
  stricter rule that every practice has one; the completeness rule `ANT-PROGRAM-CARRIED` is dropped; its
  migration part renames the field in each practice and holds one practice with a named reason;
- **revision B**, which the data does not satisfy: every actant must have a `role`, which none has.

A look at a revision changes nothing and lists the records it would change (before and after), the records it
would hold and why, the findings under the revision and what would refuse it. A migration takes a snapshot
first, lands whole or is refused whole (with the state hashed before and after), keeps every prior process
record, signature and waiver unchanged (a waiver naming a rule the revision no longer has is reported as no
longer applying, with the reason), and is recorded with actor, role and justification. Its report is data: the
revision, the versions before and after, each record changed with its before and after, and each record held.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from collections.abc import Iterable

import pytest
from byoo_surface.layer import migrate as mig
from byoo_surface.layer import operations as ops
from byoo_surface.layer import snapshot as snap
from byoo_surface.layer.admission import ADMISSION, Admitted
from byoo_surface.layer.migrate import Carried, Revised
from byoo_surface.layer.refusals import (
    BAD_ARGUMENTS,
    NOT_GRANTED,
    NOT_INSTALLED,
    VERSION_MOVED,
    Refused,
    SurfaceError,
)
from byoo_surface.layer.store import digest
from entries_kit import waiver_params, words_of
from surface_kit import ANA, BO, BOT, T0, ant_installed, bindings_for, surface

from byoo.assembly.domain import Constraint, FieldDecl
from byoo.step import Finding, TrialCopy, WholeJudge

AT = T0.isoformat()
INSTANCE = "ant-1"
PRACTICE = "Practice"
HELD = "https://w3id.org/ant/practices/self-directed-learning"
HELD_REASON = "revision A carries no practice that no case of the instance cites"
WAIVED_RULE = "ANT-PROGRAM-CARRIED"


def _domain():
    from ant_entry import domain

    return domain


def _bump(version: str, to: int) -> str:
    head, _, _ = version.rpartition(".")
    return f"{head}.{to}"


def _versions(to: int) -> dict[str, str]:
    base = dict(ant_installed().versions)
    d = _domain()
    return {**base, "domain": f"{d.NAME} {_bump(d.VERSION, to)}"}


# ---- the two revisions, copies of the real entry ---------------------------------------------------


def _gloss_back(copy: TrialCopy) -> TrialCopy:
    """A state under revision A as the entry's own shapes read it (the field under its old name)."""
    records = {}
    for name, rec in copy.records.items():
        if rec.get("type") == PRACTICE and "gloss" in rec.get("fields", {}):
            fields = dict(rec["fields"])
            fields["description"] = fields.pop("gloss")
            rec = {**rec, "fields": fields}
        records[name] = rec
    return TrialCopy(copy.stage, records)


def revision_a() -> Revised:
    base = ant_installed()
    judged = base.judge

    def findings(copy: TrialCopy) -> Iterable[Finding]:
        back = _gloss_back(copy)
        for f in judged(back, back).after:
            if f.id != WAIVED_RULE:
                yield f
        for name, rec in sorted(copy.records.items()):
            if rec.get("type") == PRACTICE and not rec.get("fields", {}).get("gloss"):
                yield Finding(
                    "constraint", "ANT-PRACTICE-GLOSS", name, "tier-1", "hard", "no gloss"
                )

    judge_a = WholeJudge(lambda c: tuple(findings(c)) if c.records else ())

    def carry(copy: TrialCopy) -> Carried:
        records = {}
        for name, rec in copy.records.items():
            if name == HELD:
                continue
            if rec.get("type") == PRACTICE:
                fields = dict(rec["fields"])
                fields["gloss"] = fields.pop("description")
                rec = {**rec, "fields": fields}
            records[name] = rec
        return Carried(TrialCopy(copy.stage, records), {HELD: HELD_REASON})

    d = base.pairing.domain
    types = tuple(
        dataclasses.replace(
            t,
            fields=tuple(
                dataclasses.replace(f, key="gloss") if f.key == "description" else f
                for f in t.fields
            ),
        )
        if t.key == "practice"
        else t
        for t in d.types
    )
    domain_a = dataclasses.replace(
        d,
        types=types,
        constraints=(
            *d.constraints,
            Constraint(
                "ANT-PRACTICE-GLOSS",
                "field-presence",
                "tier-1",
                "hard",
                ("practice",),
                (("practice", "gloss"),),
            ),
        ),
        completeness=tuple(c for c in d.completeness if c.id != WAIVED_RULE),
    )
    return Revised.of(
        base,
        name="ant-a",
        pairing=dataclasses.replace(base.pairing, domain=domain_a),
        judge=judge_a,
        versions=_versions(2),
        migrations=carry,
    )


def revision_b() -> Revised:
    base = ant_installed()
    judged = base.judge

    def findings(copy: TrialCopy) -> Iterable[Finding]:
        yield from judged(copy, copy).after
        for name, rec in sorted(copy.records.items()):
            if rec.get("type") == "Actant" and not rec.get("fields", {}).get("role"):
                yield Finding("constraint", "ANT-ACTANT-ROLE", name, "tier-1", "hard", "no role")

    d = base.pairing.domain
    domain_b = dataclasses.replace(
        d,
        types=tuple(
            dataclasses.replace(t, fields=(*t.fields, FieldDecl("role")))
            if t.key == "actant"
            else t
            for t in d.types
        ),
        constraints=(
            *d.constraints,
            Constraint(
                "ANT-ACTANT-ROLE",
                "field-presence",
                "tier-1",
                "hard",
                ("actant",),
                (("actant", "role"),),
            ),
        ),
    )
    return Revised.of(
        base,
        name="ant-b",
        pairing=dataclasses.replace(base.pairing, domain=domain_b),
        judge=WholeJudge(lambda c: tuple(findings(c)) if c.records else ()),
        versions=_versions(3),
    )


@pytest.fixture(scope="module")
def revisions():
    return revision_a(), revision_b()


def _started(revisions, waive: bool = True):
    s = surface(ant_installed(), *revisions, bindings=bindings_for("ant", INSTANCE))
    got = ops.start(s.session(ANA, INSTANCE), "ant", "the first state", "hotel-keys")
    assert isinstance(got, Admitted), got
    if waive:
        soft = next(
            r.finding
            for r in ops.findings(s.session(ANA, INSTANCE)).findings
            if r.finding.id == WAIVED_RULE
        )
        words = words_of(soft.id, soft.record, "seen, fine for now")
        landed = ops.act(
            s.session(ANA, INSTANCE),
            "waive",
            "land",
            None,
            {"justification": words},
            waiver_params(soft.id, soft.record),
        )
        assert isinstance(landed, ops.Landed), landed
    return s


def _whole(s) -> dict:
    view = s.store.open(INSTANCE)
    copy = view.copy()
    return {
        "version": view.version(),
        "stage": copy.stage,
        "records": copy.records,
        "digest": digest(copy),
        "sha256": hashlib.sha256(
            json.dumps([copy.stage, copy.records], sort_keys=True).encode()
        ).hexdigest(),
        "trajectory": view.trajectory(),
        "process": view.process_records(),
        "settings": s.store.settings(INSTANCE),
        "history": s.store.history(INSTANCE),
    }


def _practices(records) -> set[str]:
    return {n for n, r in records.items() if r.get("type") == PRACTICE}


# ---- R-14: the pairing version ---------------------------------------------------------------------


def test_R14_the_instance_states_the_pairing_version_it_was_made_under_and_has(revisions):
    s = _started(revisions, waive=False)
    got = ops.pairing_version(s.session(ANA, INSTANCE))
    d = _domain()
    assert got.entry == "ant"
    assert got.made_under["domain"] == f"{d.NAME} {d.VERSION}"
    assert d.VERSION == "0.1.0-draft+d71b34e.1"
    assert dict(got.current) == dict(got.made_under) == dict(ant_installed().versions)


# ---- R-14: a look changes nothing ------------------------------------------------------------------


def test_R14_a_look_at_the_revision_the_data_satisfies_lists_what_it_would_bring(revisions):
    s = _started(revisions)
    before = _whole(s)
    look = mig.migrate_look(s.session(BOT, INSTANCE), "ant-a")
    assert _whole(s) == before  # nothing written, by any identity
    assert isinstance(look, mig.Look), look
    assert look.refusal is None and look.lands
    m = look.summary
    assert m.revision == "ant-a"
    assert (m.entry_before, m.entry_after) == ("ant", "ant-a")
    assert dict(m.versions_before) == dict(ant_installed().versions)
    assert dict(m.versions_after) == _versions(2)
    assert m.looked_at == before["version"]
    assert m.digest_before == before["digest"]
    # each record it would change, with before and after
    changed = {c.record: c for c in m.changed}
    assert set(changed) == _practices(before["records"]) - {HELD}
    for name, c in changed.items():
        assert c.before == before["records"][name]
        assert c.after["fields"]["gloss"] == before["records"][name]["fields"]["description"]
        assert "description" not in c.after["fields"]
    # the record it would hold, with its reason, and every other record unchanged
    assert [(h.record, h.reason) for h in m.held] == [(HELD, HELD_REASON)]
    assert m.held[0].content == before["records"][HELD]
    assert set(m.unchanged) == set(before["records"]) - set(changed) - {HELD}
    # the findings under the revision: the dropped rule's are gone; none refuses
    assert m.findings and all(not f.hard for f in m.findings)
    assert WAIVED_RULE not in {f.id for f in m.findings}
    assert m.refused_by == ()
    # every process record kept; the waiver on the dropped rule no longer applies, with the reason
    assert m.process_records == len(before["process"])
    assert [(w.constraint, w.subject) for w in m.not_applying] == [
        (WAIVED_RULE, w.subject) for w in m.not_applying
    ]
    assert len(m.not_applying) == 1 and m.not_applying[0].reason


def test_R14_a_look_at_the_revision_the_data_does_not_satisfy_lists_its_refusal(revisions):
    s = _started(revisions)
    before = _whole(s)
    look = mig.migrate_look(s.session(ANA, INSTANCE), "ant-b")
    assert _whole(s) == before
    assert isinstance(look, mig.Look), look
    assert not look.lands and look.refusal is not None
    actants = {n for n, r in before["records"].items() if r.get("type") == "Actant"}
    assert {f.record for f in look.summary.refused_by} == actants
    assert {f.id for f in look.summary.refused_by} == {"ANT-ACTANT-ROLE"}
    assert look.summary.changed == () and look.summary.held == ()


def test_R14_a_look_at_a_revision_that_is_not_offered_is_refused_with_its_reasons(revisions):
    broken = Revised.of(
        revisions[0],
        name="ant-broken",
        pairing=dataclasses.replace(
            revisions[0].pairing,
            tiers=dataclasses.replace(revisions[0].pairing.tiers, waiver_rules=("tier-9",)),
        ),
    )
    s = surface(ant_installed(), broken, bindings=bindings_for("ant", INSTANCE))
    ops.start(s.session(ANA, INSTANCE), "ant", "first", "hotel-keys")
    before = _whole(s)
    for got in (
        mig.migrate_look(s.session(ANA, INSTANCE), "ant-broken"),
        mig.migrate(s.session(ANA, INSTANCE), "ant-broken", "go"),
        mig.migrate_look(s.session(ANA, INSTANCE), "nowhere"),
    ):
        assert isinstance(got, SurfaceError) and got.kind == NOT_INSTALLED, got
    assert _whole(s) == before


# ---- R-14: a migration the data satisfies ----------------------------------------------------------


def test_R14_a_migration_the_data_satisfies_lands_whole_after_a_snapshot(revisions):
    s = _started(revisions)
    before = _whole(s)
    look = mig.migrate_look(s.session(ANA, INSTANCE), "ant-a")
    got = mig.migrate(s.session(BO, INSTANCE), "ant-a", "the practices take a gloss")
    assert isinstance(got, mig.Migrated), got
    after = _whole(s)
    # a snapshot of the state before exists, taken first
    kept = snap.snapshot_read(s.session(ANA, INSTANCE), got.snapshot)
    assert isinstance(kept, snap.Kept), kept
    assert (kept.version, kept.digest) == (before["version"], before["digest"])
    assert kept.entry == "ant" and dict(kept.versions) == dict(ant_installed().versions)
    # the state is the look's, whole: changed records changed, the held one gone, the rest as they were
    for c in look.summary.changed:
        assert after["records"][c.record] == c.after
    assert HELD not in after["records"]
    for name in look.summary.unchanged:
        assert after["records"][name] == before["records"][name]
    assert set(after["records"]) == set(before["records"]) - {HELD}
    assert after["digest"] == look.summary.digest_after == got.summary.digest_after
    # the pairing version is the revision's; the one it was made under stays
    pv = ops.pairing_version(s.session(ANA, INSTANCE))
    assert pv.entry == "ant-a"
    assert dict(pv.current) == _versions(2)
    assert dict(pv.made_under) == dict(ant_installed().versions)
    # recorded: every earlier entry and record kept; a snapshot entry, then the migration's
    assert after["trajectory"][: len(before["trajectory"])] == before["trajectory"]
    added = after["trajectory"][len(before["trajectory"]) :]
    role = s.bindings.bind(BO, INSTANCE).role
    assert [(e.action, e.actor, e.role, e.at) for e in added] == [
        ("@snapshot", "Bo", role, AT),
        ("@migrate", "Bo", role, AT),
    ]
    assert after["process"][: len(before["process"])] == before["process"]
    last = after["process"][-2:]
    assert [(r.name, r.action) for r in last] == [
        ("justification", "@migrate"),
        (ADMISSION, "@migrate"),
    ]
    assert last[0].content == "the practices take a gloss"
    # the report is data, kept with the migration's record
    m = got.summary
    assert m == dataclasses.replace(look.summary, digest_after=m.digest_after)
    facts = json.loads(last[1].content)
    assert facts["revision"] == "ant-a"
    assert facts["versions before"] == dict(ant_installed().versions)
    assert facts["versions after"] == _versions(2)
    assert facts["snapshot"] == got.snapshot
    assert {c["record"] for c in facts["changed"]} == {c.record for c in m.changed}
    for c in facts["changed"]:
        assert c["before"] == before["records"][c["record"]]
        assert c["after"] == after["records"][c["record"]]
    assert [(h["record"], h["reason"], h["content"]) for h in facts["held"]] == [
        (HELD, HELD_REASON, before["records"][HELD])
    ]
    assert len(facts["not applying"]) == 1
    # the findings are now judged under the revision
    now = {r.finding.id for r in ops.findings(s.session(ANA, INSTANCE)).findings}
    assert WAIVED_RULE not in now


def test_R14_a_return_after_a_migration_brings_back_the_state_and_the_pairing_version(revisions):
    s = _started(revisions)
    before = _whole(s)
    got = mig.migrate(s.session(ANA, INSTANCE), "ant-a", "the practices take a gloss")
    assert isinstance(got, mig.Migrated), got
    mid = _whole(s)
    back = snap.return_to(s.session(ANA, INSTANCE), got.snapshot, "back to the first version")
    assert isinstance(back, Admitted), back
    after = _whole(s)
    assert (after["records"], after["digest"]) == (before["records"], before["digest"])
    assert HELD in after["records"]
    pv = ops.pairing_version(s.session(ANA, INSTANCE))
    assert pv.entry == "ant" and dict(pv.current) == dict(ant_installed().versions)
    assert after["trajectory"][:-1] == mid["trajectory"]
    assert after["process"][: len(mid["process"])] == mid["process"]


# ---- R-14: a migration the data does not satisfy ---------------------------------------------------


def test_R14_a_migration_the_data_does_not_satisfy_is_refused_whole(revisions):
    s = _started(revisions)
    before = _whole(s)
    got = mig.migrate(s.session(ANA, INSTANCE), "ant-b", "every actant takes a role")
    assert not isinstance(got, mig.Migrated), got
    after = _whole(s)
    assert after["sha256"] == before["sha256"]
    assert after == before  # state, X_P, trajectory, settings, history: nothing written
    assert snap.snapshots(s.session(ANA, INSTANCE)) == ()
    # the refusal lists the findings, so the data can be fixed first
    found = got.refusal.findings if isinstance(got, Refused) else got.detail
    actants = {n for n, r in before["records"].items() if r.get("type") == "Actant"}
    assert {f.record for f in found} == actants
    pv = ops.pairing_version(s.session(ANA, INSTANCE))
    assert pv.entry == "ant" and dict(pv.current) == dict(ant_installed().versions)


# ---- OP-2, a moved look, and arguments -------------------------------------------------------------


def test_R14_a_migration_is_by_default_a_person_s_act(revisions):
    s = _started(revisions)
    before = _whole(s)
    got = mig.migrate(s.session(BOT, INSTANCE), "ant-a", "an agent migrates")
    assert isinstance(got, SurfaceError) and got.kind == NOT_GRANTED, got
    assert _whole(s) == before


def test_R14_a_migration_after_a_moved_look_is_the_surface_s_error(revisions):
    s = _started(revisions, waive=False)
    look = mig.migrate_look(s.session(ANA, INSTANCE), "ant-a")
    ops.act(
        s.session(BOT, INSTANCE),
        "edit_record",
        "land",
        None,
        {},
        {
            "name": "https://w3id.org/ant/cases/hotel-keys/actant/fob",
            "fields": {"label": ["A brass fob"]},
        },
    )
    before = _whole(s)
    got = mig.migrate(s.session(ANA, INSTANCE), "ant-a", "go", looked_at=look.summary.looked_at)
    assert isinstance(got, SurfaceError) and got.kind == VERSION_MOVED, got
    assert _whole(s) == before


def test_R14_a_migration_to_the_pairing_version_the_instance_has_is_refused(revisions):
    s = _started(revisions, waive=False)
    before = _whole(s)
    got = mig.migrate(s.session(ANA, INSTANCE), "ant", "to itself")
    assert isinstance(got, SurfaceError) and got.kind == BAD_ARGUMENTS, got
    assert _whole(s) == before


def test_R14_the_revisions_are_copies_made_in_the_test_and_the_entry_is_unchanged(revisions):
    a, b = revisions
    base = ant_installed()
    assert base.pairing.domain != a.pairing.domain != b.pairing.domain
    assert base.pairing.process is a.pairing.process is b.pairing.process
    assert dict(base.versions)["domain"].endswith(_domain().VERSION)
