"""R-9 (mission R-3): assembly accepts ANT's pairing and refuses broken ANT instances, each with its named RR.

ANT's domain entry with ANT's light process entry assembles: checks 1 and 2 accept their instances, check 3
runs and accepts the pair, and no coupling is declared (CC-1). Then, for each of the three checks, broken
copies of an ANT entry, each built here by changing a copy (`dataclasses.replace`; the entry on disk is never
touched), and each refused with its named reason, in the check that owns it, one test per reason:

- check 1: an attestation suppliable by the machine role (RR-77); trial by default without trial support
  (RR-23);
- check 2: ant-rdf's waiver class carried into the domain (DC-13, RR-47); a scope used and not declared
  (RR-39); a shared actant whose identity names a field the type lacks (RR-40);
- check 3: a constraint whose tier the process does not declare (AX-18, RR-54); a Tier-1 constraint made
  waivable (AX-18, RR-55).
"""

from __future__ import annotations

import dataclasses
from pathlib import Path

import ant_entry
import pytest
from ant_entry import domain, operations, pairing, process
from rdflib import Graph, Namespace
from rdflib.namespace import RDFS

from byoo.assembly import AssemblyError, Pairing, assemble, check
from byoo.assembly.domain import FieldDecl, TypeDecl
from byoo.assembly.tiers import TierDecl, TierDeclaration
from byoo.process import Attachment, Effect

ANT = Namespace("https://w3id.org/ant#")
CORE = (
    Path(ant_entry.__file__).resolve().parent / "cases" / "ontology" / "material-semiotics-core.ttl"
)


def _ids(reasons) -> list[str]:
    return [r.id for r in reasons]


def _broken(**parts) -> Pairing:
    return dataclasses.replace(pairing.PAIRING, **parts)


def _refused_in(p: Pairing, which: str, rr: str):
    """The outcome of `p`, refused with `rr` only, in check `which`, and nowhere else."""
    out = check(p)
    assert not out.accepted
    found = {"check1": out.check1, "check2": out.check2, "check3": out.check3 or ()}
    assert found[which] and set(_ids(found[which])) == {rr}, str(out)
    for other, reasons in found.items():
        if other != which:
            assert reasons == (), str(out)
    with pytest.raises(AssemblyError) as raised:
        assemble(p)
    assert rr in str(raised.value)
    return out


# ---- the pairing assembles -----------------------------------------------------------------------------


def test_the_pairing_assembles_with_check_3_run_and_no_reason():
    out = check(pairing.PAIRING)
    assert out.check1 == () and out.check2 == ()
    assert out.check3_ran and out.check3 == ()
    assert out.accepted, str(out)
    assert pairing.tool().pairing is pairing.PAIRING


def test_no_coupling_is_declared():
    assert pairing.PAIRING.pair.couplings == ()
    assert pairing.PAIRING.pair.derived == frozenset()
    assert pairing.tool().evaluator().facts.statuses == {}  # no status for a coupling to read


def test_the_bundle_is_the_two_entries_and_nothing_else():
    p = pairing.PAIRING
    assert p.process is process.ONTOLOGY
    assert p.tiers is process.TIERS
    assert p.domain == domain.declaration()
    assert p.readers == ()
    assert p.pair.guards == () and p.pair.state_fields == ()


def test_every_writing_action_has_its_operation_and_no_other_is_supplied():
    # WP6b-1 (P-1): the waiver appends to X_P only and has that effect; the step still runs its operation
    writing = {
        a.name
        for a in process.ONTOLOGY.actions
        if a.effect in (Effect.RECORD, Effect.PROCESS_RECORD)
    }
    assert set(pairing.PAIRING.pair.operations) == writing == set(operations.OPERATIONS)
    assert set(process.WRITES) == writing


def test_a_pairing_with_an_operation_missing_is_refused_rr_50():
    """The operations are what check 3 reads (AX-16): one taken away is seen."""
    pair = dataclasses.replace(pairing.PAIR, operations=pairing.PAIR.operations - {"remove_record"})
    out = _refused_in(_broken(pair=pair), "check3", "RR-50")
    assert "remove_record" in str(out)


# ---- check 1: the process entry ------------------------------------------------------------------------


def _with_action(name: str, **changes):
    actions = tuple(
        dataclasses.replace(a, **changes) if a.name == name else a for a in process.ONTOLOGY.actions
    )
    return dataclasses.replace(process.ONTOLOGY, actions=actions)


def test_rr_77_an_attestation_the_machine_role_may_supply_is_refused():
    ingest = process.ONTOLOGY.action("ingest")
    attachments = tuple(
        dataclasses.replace(a, person_only=False) if a.attests else a for a in ingest.attachments
    )
    out = _refused_in(
        _broken(process=_with_action("ingest", attachments=attachments)), "check1", "RR-77"
    )
    assert process.CONFIRMATION in str(out)


def test_rr_23_trial_by_default_without_trial_support_is_refused():
    out = _refused_in(
        _broken(process=_with_action("ingest", supports_trial=False)), "check1", "RR-23"
    )
    assert "ingest" in str(out)


def test_rr_77_is_not_raised_by_the_entry_as_it_is():
    (confirmation,) = [a for a in process.ONTOLOGY.action("ingest").attachments if a.attests]
    assert isinstance(confirmation, Attachment) and confirmation.person_only


# ---- check 2: the domain entry -------------------------------------------------------------------------


def _waiver_properties() -> tuple[str, ...]:
    """ant-rdf's waiver properties, read from the snapshot's core vocabulary (their domain is the class)."""
    core = Graph().parse(CORE)
    return tuple(
        sorted(str(p).rsplit("#", 1)[-1] for p in core.subjects(RDFS.domain, ANT.ConstraintWaiver))
    )


def test_ant_rdfs_waiver_class_has_the_five_properties_carried_below():
    assert _waiver_properties() == (
        "waivedBy",
        "waiverExpires",
        "waiverJustification",
        "waivesForTarget",
        "waivesShape",
    )


def _waiver_type() -> TypeDecl:
    """The class as a record type, each property a text field (its targets are shapes, records of any type
    and agents, none of them one declared type)."""
    return TypeDecl(
        "constraint-waiver",
        identity=domain.IDENTITY,
        fields=tuple(FieldDecl(k, "text") for k in _waiver_properties()),
    )


def test_rr_47_ant_rdfs_waiver_class_carried_into_the_domain_is_refused():
    """DC-13: a waiver says who excuses a finding (`waivedBy`, a decider) in a justification that person
    gives and answers for (`waiverJustification`, a signature). Carried into the domain as what it is, it is
    refused: both declarations are process."""
    decl = dataclasses.replace(
        pairing.DOMAIN,
        types=(*pairing.DOMAIN.types, _waiver_type()),
        deciders=("constraint-waiver.waivedBy",),
        signatures=("constraint-waiver.waiverJustification",),
    )
    out = _refused_in(_broken(domain=decl), "check2", "RR-47")
    assert len(out.check2) == 2
    assert {"decider", "signature"} == {r.found.split()[1] for r in out.check2}


def test_a_waiver_class_carried_as_a_plain_record_type_is_not_seen_by_check_2():
    """The limit of RR-47, recorded in docs/ant/needs.md: the base infers nothing from a name (DC-13), so
    the class carried as an ordinary type, with no decider or signature declared, is accepted by check 2."""
    decl = dataclasses.replace(pairing.DOMAIN, types=(*pairing.DOMAIN.types, _waiver_type()))
    assert check(_broken(domain=decl)).accepted


def test_rr_39_a_scope_used_and_not_declared_is_refused():
    """The perspective dimension left out while the types still use it."""
    dims = {k: v for k, v in pairing.DOMAIN.dimensions.items() if k != "perspective"}
    out = _refused_in(
        _broken(domain=dataclasses.replace(pairing.DOMAIN, dimensions=dims)), "check2", "RR-39"
    )
    using = {t.key for t in pairing.DOMAIN.types if "perspective" in t.scopes}
    assert len(out.check2) == len(using) and "actant" in using


def test_rr_40_a_shared_actant_whose_identity_names_a_field_it_lacks_is_refused():
    """ADR-0003 of ant-rdf names the label and the description; a copy naming `rdfs:comment`, which an actant
    does not carry, is refused."""
    types = tuple(
        dataclasses.replace(t, identity_fields=("label", "comment")) if t.key == "actant" else t
        for t in pairing.DOMAIN.types
    )
    out = _refused_in(
        _broken(domain=dataclasses.replace(pairing.DOMAIN, types=types)), "check2", "RR-40"
    )
    assert "comment" in str(out)


def test_rr_40_a_shared_actant_with_no_dimension_declared_is_refused():
    types = tuple(dataclasses.replace(t, scopes=()) for t in pairing.DOMAIN.types)
    decl = dataclasses.replace(pairing.DOMAIN, types=types, dimensions={})
    out = _refused_in(_broken(domain=decl), "check2", "RR-40")
    assert "no scope dimension declared" in str(out)


# ---- check 3: the pair ---------------------------------------------------------------------------------


def test_rr_54_a_constraint_whose_tier_the_process_does_not_declare_is_refused():
    """A rule left at ant-rdf's own severity name, which the alignment maps and the copy does not."""
    constraints = tuple(
        dataclasses.replace(c, tier="Warning") if c.id == "ANT-ACTANT-LABEL" else c
        for c in pairing.DOMAIN.constraints
    )
    decl = dataclasses.replace(pairing.DOMAIN, constraints=constraints)
    out = _refused_in(_broken(domain=decl), "check3", "RR-54")
    assert len(out.check3) == 1 and "ANT-ACTANT-LABEL" in str(out)


def test_rr_55_a_tier_1_constraint_made_waivable_is_refused():
    """tier-1 declared waivable, with a waiver rule so that check 1 accepts the tiers: every hard rule of
    the domain is refused in check 3."""
    tiers = TierDeclaration(
        tuple(
            TierDecl(t.name, t.blocks, True, t.advisory) if t.name == "tier-1" else t
            for t in process.TIERS.tiers
        ),
        # WP6b-A6b: a full rule (RR-85), so that check 1 accepts the tiers and check 3 runs
        waiver_rules=(
            dataclasses.replace(process.TIERS.waiver_rules[0], tier="tier-1"),
            *process.TIERS.waiver_rules,
        ),
    )
    out = _refused_in(_broken(tiers=tiers), "check3", "RR-55")
    hard = {c.id for c in pairing.DOMAIN.constraints if c.sense == "hard"}
    assert {r.where.rsplit(" ", 1)[-1] for r in out.check3} == hard
    assert "ANT-ACTANT-IDENTITY" in hard


# ---- the copies leave the entry as it is ---------------------------------------------------------------


def test_the_entry_is_unchanged_by_the_broken_copies():
    assert pairing.PAIRING.domain == domain.declaration()
    assert check(pairing.PAIRING).accepted


def test_every_type_an_action_writes_is_a_type_of_the_domain():
    """Check 3 does not compare an action's written types with the domain's (docs/ant/needs.md): the
    pairing's reader maps the process's names (ant-rdf's class local names) onto the domain's type keys, and
    every written type has its domain type."""
    from ant_entry import cases

    declared = {t.key for t in pairing.DOMAIN.types}
    for t in process.RECORD_TYPES:
        assert cases.LOCAL[t] in declared, t
