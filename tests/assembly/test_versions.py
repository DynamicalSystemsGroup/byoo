"""WP6b-1 R-5: names and versions of the two ontologies, and the pairing version an assembled tool reports.

PC-34 (the process ontology's optional name and version), DC-14 (the domain declaration's, since WP6b-1 a part
of the declaration itself, N-6's domain half) and ASM-7 of `docs/architecture/logical.md` (the concrete tool
reports both labels as its pairing version, each absent where its ontology states none). The base binds
nothing on how a version is compared: a label is found by equality, so no label is refused at assembly.

The neutral instances are those of `test_check3.py` (stages A, B; roles R1, M1; types T1 to T3; tiers t1 to
t3), brought to what check 1 now requires (written types and the when-and-why attributes) by the helper
below, so that this file does not depend on the order in which the fixtures are brought to the schema.
"""

from __future__ import annotations

import dataclasses
from dataclasses import replace

import pytest
from test_check3 import TIERS, domain, pair, process

from byoo.assembly import Label, Pairing, PairingVersion, assemble, check
from byoo.assembly.domain import DomainDeclaration
from byoo.process import REQUIRED_KEYS, Attribute, Citation, Effect, ProcessOntology


def accepted_process(**over) -> ProcessOntology:
    """test_check3's process ontology with the parts check 1 now requires: written types and attributes."""
    o = process()
    actions = tuple(
        replace(a, writes=("T1",)) if a.effect in (Effect.RECORD, Effect.STATUS) else a
        for a in o.actions
    )
    attributes = tuple(
        Attribute(k, "R1 does it.", (Citation("role", ("R1",)),)) for k in REQUIRED_KEYS
    )
    return replace(o, actions=actions, attributes=attributes, **over)


def pairing(proc: ProcessOntology | None = None, dom: DomainDeclaration | None = None) -> Pairing:
    return Pairing(proc or accepted_process(), dom or domain(), TIERS, pair())


# ---- the declarations carry an optional name and version


@pytest.mark.parametrize("cls", [ProcessOntology, DomainDeclaration])
def test_each_declaration_has_an_optional_name_and_version(cls):
    fields = {f.name: f for f in dataclasses.fields(cls)}
    assert {"name", "version"} <= set(fields)
    assert cls().name is None and cls().version is None


def test_a_pairing_that_states_no_name_or_version_is_accepted_and_reports_none():
    tool = assemble(pairing())
    assert tool.pairing_version == PairingVersion(Label(None, None), Label(None, None))


def test_the_tool_reports_the_process_label_and_the_domain_label_each_from_its_own_ontology():
    proc = accepted_process(name="p-name", version="p-1")
    dom = replace(domain(), name="d-name", version="d-7")
    tool = assemble(pairing(proc, dom))
    v = tool.pairing_version
    assert isinstance(v, PairingVersion)
    assert v.process == Label("p-name", "p-1")
    assert v.domain == Label("d-name", "d-7")


def test_each_label_is_absent_where_its_own_ontology_states_none():
    proc = accepted_process(name="p-name", version="p-1")
    v = assemble(pairing(proc, domain())).pairing_version
    assert v.process == Label("p-name", "p-1") and v.domain == Label(None, None)
    v = assemble(pairing(None, replace(domain(), name="d", version=None))).pairing_version
    assert v.process == Label(None, None) and v.domain == Label("d", None)


@pytest.mark.parametrize("label", ["", "  ", "not a number", "2", "v0.0.0-draft+x"])
def test_no_label_is_refused_and_none_is_compared(label):
    """A label is found by equality; the base parses no version and refuses none (PC-34, DC-14)."""
    proc = accepted_process(name=label, version=label)
    dom = replace(domain(), name=label, version=label)
    report = check(pairing(proc, dom))
    assert report.accepted, [str(r) for r in report.reasons]
    assert assemble(pairing(proc, dom)).pairing_version == PairingVersion(
        Label(label, label), Label(label, label)
    )


def test_the_pairing_version_is_the_two_labels_and_nothing_of_the_registry():
    """ASM-7: a pairing's own version as a registry item is the registry's, outside the base."""
    assert [f.name for f in dataclasses.fields(PairingVersion)] == ["process", "domain"]
    assert [f.name for f in dataclasses.fields(Label)] == ["name", "version"]


# ---- the two entries state theirs


def test_scat_states_its_process_name_and_version():
    from scat_tools.pairing import PAIRING

    v = assemble(PAIRING).pairing_version
    assert v.process.name and v.process.name.strip()
    assert v.process.version and v.process.version.strip()


def test_scat_states_its_domain_label_from_its_ontology_header():
    """SCAT's domain label is the one `scat.ttl` states in its header (DC-14)."""
    from scat_tools.pairing import PAIRING

    v = assemble(PAIRING).pairing_version
    assert (v.domain.name, v.domain.version) == ("SCAT ontology", "0.3.0")


def test_ant_states_both_labels_and_its_domain_label_moved_into_the_declaration():
    """N-6's domain half: the name and version ANT read from its ontology header now sit in the declaration."""
    from ant_entry import domain as ant_domain
    from ant_entry.pairing import PAIRING

    assert PAIRING.domain.name == ant_domain.NAME and PAIRING.domain.version == ant_domain.VERSION
    v = assemble(PAIRING).pairing_version
    assert v.domain == Label(ant_domain.NAME, ant_domain.VERSION)
    assert v.process.name and v.process.version
    assert v.process != v.domain
