"""WP6 R-6: ANT's light process, declared in the process contract (`ant_entry.process`).

Check 1 of assembly (the process half, the name check and the tier half) accepts the entry. The entry is
stageless with unconditional admissibility entries; its roles carry their kind (PC-10); every action declares
its effect, the record types it writes, its attachments and its trial support (PC-13, PC-32); the ingest
action is trial-by-default and lands only on a person's second act carrying the confirmation, an attestation
that lands in X_P (PC-30, OD5 (a)); three tiers (PC-28) and a waiver rule that takes a person's
justification and an optional expiry (PC-29); each permission rule states its enforcement mode (PC-22,
OD6 (a)). Each declaration matches `docs/ant/process.md`.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from ant_entry import process as ant

from byoo.assembly.names import check_names
from byoo.assembly.tiers import check_tiers
from byoo.process import (
    Admissibility,
    Admission,
    Attribution,
    Effect,
    Enforcement,
    Permissions,
    Permitted,
    Refusal,
    RefusalKind,
    RoleKind,
    check_process,
)
from byoo.step import InMemoryTrialPort, Landing, Request, Step, Trial
from byoo.tiers import Finding, InMemoryLedger, Tier, TierSet, Waiver, WaiverDesk, WaiverRule

REPO = Path(__file__).resolve().parents[2]
DOC = REPO / "docs" / "ant" / "process.md"
SNAPSHOT = Path(ant.__file__).resolve().parent / "cases"
CORE = SNAPSHOT / "ontology" / "material-semiotics-core.ttl"

NOT_CARRIED = {"Scope", "Analysis", "AnalysisReport", "ConstraintWaiver"}
"""Classes default 7 does not carry: no action may write them."""


def _ant_classes() -> set[str]:
    """The local names of the classes ant-rdf's core vocabulary declares (`a owl:Class`), read as text."""
    text = CORE.read_text()
    return set(re.findall(r"^ant:([A-Za-z]+)\s*\n\s+a owl:Class", text, flags=re.MULTILINE))


def _actions():
    return {a.name: a for a in ant.ONTOLOGY.actions}


# ---- check 1 accepts the entry ---------------------------------------------------------------------


def test_check_1_accepts_the_entry():
    assert check_process(ant.ONTOLOGY) == ()
    assert check_names(ant.ONTOLOGY) == ()
    assert check_tiers(ant.TIERS) == ()


# ---- stageless, unconditional admissibility ----------------------------------------------------------


def test_the_process_is_stageless_with_unconditional_entries():
    o = ant.ONTOLOGY
    assert o.stages == () and o.transitions == () and o.unrecorded is None
    assert o.status_schemes == () and o.status_changes == () and o.exemptions == ()
    reading = {a.name for a in o.actions if a.effect is Effect.READ}
    assert reading == set(ant.READING) == set(o.always_admissible)
    entries = {e.action: e for e in o.admissibility}
    assert set(entries) == set(_actions()) - reading
    for e in entries.values():
        assert (e.stage, e.status, e.admit) == (None, None, True), e
    adm = Admissibility(o)
    for name in _actions():
        assert isinstance(adm.check(name), Admission), name
        assert isinstance(adm.check(name, stage=""), Admission), name


# ---- roles (PC-10, PC-20; OD6 (a)) --------------------------------------------------------------------


def test_two_roles_a_person_and_a_machine():
    kinds = {r.name: r.kind for r in ant.ONTOLOGY.roles}
    assert kinds == {ant.ETHNOGRAPHER: RoleKind.PERSON, ant.SCRIBE: RoleKind.MACHINE}


# ---- every action's declaration (PC-13, PC-32) -------------------------------------------------------


def test_every_writing_action_declares_the_types_it_writes():
    """The structural test (U8's rule for SCAT, on the second instance): an action that changes X_D lists
    the record types it can write; the one action that appends only to X_P (the waiver) lists none."""
    for name, a in _actions().items():
        if a.effect is Effect.READ or name in ant.LEDGER_ONLY:
            assert a.writes == (), name
        else:
            assert a.writes, f"writing action {name!r} declares no record type"
            assert len(set(a.writes)) == len(a.writes), name
    assert set(ant.LEDGER_ONLY) == {"waive"}
    assert ant.WRITES == {n: a.writes for n, a in _actions().items() if a.effect is not Effect.READ}


def test_the_written_types_are_ant_rdf_classes_that_are_carried():
    classes = _ant_classes()
    assert ant.ACTANT in classes and len(classes) > 20, "the snapshot's core vocabulary was read"
    for name, a in _actions().items():
        assert set(a.writes) <= classes, (name, set(a.writes) - classes)
        assert not set(a.writes) & NOT_CARRIED, name
    assert set(ant.RECORD_TYPES) == {t for a in _actions().values() for t in a.writes}


def test_ingest_is_trial_by_default_and_carries_the_confirmation():
    a = _actions()["ingest"]
    assert a.effect is Effect.RECORD
    assert a.supports_trial and a.trial_default
    assert ant.ACTANT in a.writes
    (conf,) = a.attachments
    assert conf.name == ant.CONFIRMATION
    assert conf.requirement is Attribution.REQUIRED
    assert conf.lands and conf.person_only and conf.attests
    others = [n for n, x in _actions().items() if x.trial_default and n != "ingest"]
    assert others == [], "only ingest is trial by default"


def test_only_the_confirmation_is_a_signature():
    signed = [(a.name, x.name) for a in ant.ONTOLOGY.actions for x in a.attachments if x.attests]
    assert signed == [("ingest", ant.CONFIRMATION)]
    for a in ant.ONTOLOGY.actions:
        for x in a.attachments:
            assert x.person_only, (a.name, x.name)  # every attachment ANT declares is a person's


def test_the_waive_action_carries_a_justification_and_an_optional_expiry():
    a = _actions()["waive"]
    got = {x.name: x for x in a.attachments}
    assert set(got) == {ant.JUSTIFICATION, ant.EXPIRY}
    j, e = got[ant.JUSTIFICATION], got[ant.EXPIRY]
    assert j.requirement is Attribution.REQUIRED and j.lands and j.person_only and not j.attests
    assert e.requirement is Attribution.OPTIONAL and e.lands and e.person_only and not e.attests


def test_every_writing_action_carries_its_actor():
    for a in ant.ONTOLOGY.actions:
        want = Attribution.NONE if a.effect is Effect.READ else Attribution.REQUIRED
        assert a.attribution is want, a.name


# ---- tiers and the waiver rule (PC-28, PC-29) ---------------------------------------------------------


def test_three_tiers_the_first_blocks_the_second_is_waivable_the_third_advises():
    t = ant.TIERS
    assert isinstance(t.tiers, tuple)
    got = [(x.name, x.blocks, x.waivable, x.advisory) for x in t.tiers]
    assert got == [
        ("tier-1", True, False, False),
        ("tier-2", False, True, False),
        ("tier-3", False, False, True),
    ]
    # WP6b-A6b: the one waiver rule is a `WaiverRule` (PC-29, RR-85), the dictionary beside it retired; who
    # waives (the ethnographer) is the permission rule denying the scribe `waive` (PC-22), tested below
    assert t.waiver_rules == (
        WaiverRule(
            "tier-2", "waive", ant.JUSTIFICATION, ant.EXPIRY, ant.RULE_PARAM, ant.RECORD_PARAM
        ),
    )


def _desk():
    tiers = TierSet(tuple(Tier(x.name, x.blocks, x.waivable, x.advisory) for x in ant.TIERS.tiers))
    ledger = InMemoryLedger()
    return WaiverDesk(ledger, tiers, Permissions(ant.ONTOLOGY), action="waive"), ledger


AT = "2026-12-21T16:00:00+00:00"


def test_the_waiver_rule_takes_a_persons_justification_and_an_optional_expiry():
    desk, ledger = _desk()
    finding = Finding("unanchored-translation", "tr-1", "tier-2")
    with_expiry = desk.waive(
        ant.ETHNOGRAPHER, finding, "forming, by design", "Eve", AT, "2027-01-21T00:00:00+00:00"
    )
    assert isinstance(with_expiry, Waiver) and with_expiry.expires is not None
    without = desk.waive(ant.ETHNOGRAPHER, finding, "still forming", "Eve", AT)
    assert isinstance(without, Waiver) and without.expires is None
    with pytest.raises(ValueError):
        desk.waive(ant.ETHNOGRAPHER, finding, "  ", "Eve", AT)  # a justification is required
    before = ledger.query("unanchored-translation", "tr-1")
    machine = desk.waive(ant.SCRIBE, finding, "quiet the warning", "scribe-1", AT)
    assert isinstance(machine, Refusal) and machine.kind is RefusalKind.NOT_PERMITTED
    for tier in ("tier-1", "tier-3"):
        got = desk.waive(ant.ETHNOGRAPHER, Finding("c", "r", tier), "because", "Eve", AT)
        assert isinstance(got, Refusal) and got.kind is RefusalKind.NOT_WAIVABLE, tier
    assert ledger.query("unanchored-translation", "tr-1") == before


# ---- permissions (PC-22; OD6 (a)) ---------------------------------------------------------------------


def test_each_permission_rule_states_its_enforcement_and_the_base_enforces_them():
    assert ant.ONTOLOGY.permissions
    for p in ant.ONTOLOGY.permissions:
        assert p.enforcement is Enforcement.BASE, p
        assert p.reason, p
    perms = Permissions(ant.ONTOLOGY)
    for name in _actions():
        assert isinstance(perms.check(ant.ETHNOGRAPHER, name), Permitted), name
    refused = {n for n in _actions() if isinstance(perms.check(ant.SCRIBE, n), Refusal)}
    assert refused == {"remove_record", "waive"}


# ---- the step reads the declarations (PC-30, PC-26, PC-27) --------------------------------------------


def _ops():
    def ingest(copy, params):
        for n in params["names"]:
            copy.records[n] = {"type": ant.ACTANT}

    return {"ingest": ingest}


def _step():
    return Step(ant.ONTOLOGY, InMemoryTrialPort(), _ops())


INGEST = {"names": ("a1", "a2")}


def test_ingest_lands_only_on_the_ethnographers_second_act_with_the_confirmation():
    step = _step()
    trial = step.trial(Request("ingest", "scribe-1", ant.SCRIBE, params=INGEST))
    assert isinstance(trial, Trial) and trial.pending_attachments == (ant.CONFIRMATION,)
    machine = step.land(
        Request("ingest", "scribe-1", ant.SCRIBE, {ant.CONFIRMATION: "yes"}, INGEST), trial
    )
    assert isinstance(machine, Refusal) and machine.kind is RefusalKind.PLAN_WITHOUT_PERSON
    bare = step.land(Request("ingest", "Eve", ant.ETHNOGRAPHER, params=INGEST), trial)
    assert isinstance(bare, Refusal) and bare.kind is RefusalKind.DECLARATION_UNMET
    landed = step.land(
        Request(
            "ingest",
            "Eve",
            ant.ETHNOGRAPHER,
            {ant.CONFIRMATION: "yes, commit these"},
            INGEST,
            guidance_version="ant-domain 0.1",
        ),
        trial,
    )
    assert isinstance(landed, Landing)
    (signature,) = step.process_records()
    assert signature.name == ant.CONFIRMATION and signature.attests
    assert (signature.actor, signature.role) == ("Eve", ant.ETHNOGRAPHER)
    assert signature.guidance_version == "ant-domain 0.1"  # PC-27: allowed, carried when given


def test_a_type_outside_the_declaration_is_refused_at_trial():
    def stray(copy, params):
        copy.records["x"] = {"type": "ConstraintWaiver"}

    step = Step(ant.ONTOLOGY, InMemoryTrialPort(), {"ingest": stray})
    got = step.trial(Request("ingest", "scribe-1", ant.SCRIBE, params=INGEST))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.DECLARATION_UNMET


# ---- each declaration matches docs/ant/process.md ------------------------------------------------------


def _table(heading: str) -> list[list[str]]:
    """The rows of the first table under `## heading` in the document, cells stripped."""
    text = DOC.read_text()
    m = re.search(rf"^## {re.escape(heading)}\s*$", text, flags=re.MULTILINE)
    assert m, f"{DOC.name}: no section {heading!r}"
    rows = []
    for line in text[m.end() :].splitlines():
        if line.startswith("## "):
            break
        if line.startswith("|"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    assert len(rows) > 2, f"{DOC.name}: no table under {heading!r}"
    return rows[2:]  # header and separator


def _names(cell: str) -> tuple[str, ...]:
    return tuple(re.findall(r"`([^`]+)`", cell))


def _yes(cell: str) -> bool:
    assert cell in ("yes", "no"), cell
    return cell == "yes"


def test_the_document_states_every_action_as_declared():
    rows = _table("Actions")
    doc = {_names(r[0])[0]: r for r in rows}
    assert set(doc) == set(_actions())
    for name, a in _actions().items():
        r = doc[name]
        assert r[1] == a.effect.value, name
        assert r[2] == a.attribution.value, name
        assert _names(r[3]) == a.writes, name
        assert _names(r[4]) == tuple(x.name for x in a.attachments), name
        assert _yes(r[5]) == a.supports_trial, name
        assert _yes(r[6]) == a.trial_default, name


def test_the_document_states_every_attachment_as_declared():
    rows = _table("Attachments")
    doc = {(_names(r[0])[0], _names(r[1])[0]): r for r in rows}
    declared = {(a.name, x.name): x for a in ant.ONTOLOGY.actions for x in a.attachments}
    assert set(doc) == set(declared)
    for key, x in declared.items():
        r = doc[key]
        assert r[2] == x.requirement.value, key
        assert (_yes(r[3]), _yes(r[4]), _yes(r[5])) == (x.lands, x.person_only, x.attests), key


def test_the_document_states_the_roles_tiers_and_permissions():
    roles = {_names(r[0])[0]: r[1] for r in _table("Roles")}
    assert roles == {r.name: r.kind.value for r in ant.ONTOLOGY.roles}
    tiers = [(_names(r[0])[0], _yes(r[1]), _yes(r[2]), _yes(r[3])) for r in _table("Tiers")]
    assert tiers == [(t.name, t.blocks, t.waivable, t.advisory) for t in ant.TIERS.tiers]
    perms = [(_names(r[0])[0], _names(r[1])[0], r[2], r[3]) for r in _table("Permission rules")]
    assert perms == [
        (p.role, p.action, "allow" if p.allow else "deny", p.enforcement.value)
        for p in ant.ONTOLOGY.permissions
    ]
