"""WP6b-2 R-8 (B4): the registry lists the six entries and the pairings, each found by name and version, the
version the one its declaration states; the attributes are read without operating an entry; and a fourth entry
added as data changes no registry or base code.

The expected names and versions are read from each entry's own declaration (`DECLARED`, imported here from the
entries themselves), never from the registry under test.
"""

from __future__ import annotations

import builtins
import hashlib
import shutil
from importlib.metadata import version
from pathlib import Path

import pytest
from agentic_entry import process as agentic
from ant_entry import pairing as ant
from byoo_registry import catalogue
from glossary_entry import domain as glossary
from scat_tools import pairing as scat

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "packages" / "byoo-registry" / "src" / "byoo_registry"

DECLARED = {
    ("process", "heavy"): scat.PAIRING.process,
    ("process", "light"): ant.ONTOLOGY,
    ("process", "agentic"): agentic.ONTOLOGY,
    ("domain", "scat"): scat.PAIRING.domain,
    ("domain", "ant"): ant.DOMAIN,
    ("domain", "glossary"): glossary.declaration(),
}
"""The six entries: three process ontologies (heavy, light, agentic) and three domain declarations."""

PAIRINGS = {
    "scat": (scat.PAIRING, "scat-tools", "heavy", "scat"),
    "ant": (ant.PAIRING, "byoo-ant", "light", "ant"),
    "agentic-glossary": (None, "byoo-registry", "agentic", "glossary"),
    "heavy-glossary": (None, "byoo-registry", "heavy", "glossary"),
}
"""The pairings listed: each declared pairing (the two glossary pairings are the registry's own), its distribution
and its two entries."""

ENTRY_PACKAGES = (
    "scat_tools",
    "ant_entry",
    "agentic_entry",
    "glossary_entry",
    "byoo_registry.pairing",
    "byoo_registry.heavy_glossary",
)


def test_the_six_entries_are_listed_each_at_the_version_its_declaration_states():
    cat = catalogue.read()
    listed = {(e.kind, e.name, e.version) for e in cat.entries if e.kind != "pairing"}
    assert listed == {(kind, name, d.version) for (kind, name), d in DECLARED.items()}


@pytest.mark.parametrize(("kind", "name"), sorted(DECLARED))
def test_each_entry_is_found_by_name_and_version_and_names_its_own_declaration(kind, name):
    declared = DECLARED[(kind, name)]
    found = catalogue.read().find(kind, name, declared.version)
    assert (found.kind, found.name, found.version, found.title) == (
        kind,
        name,
        declared.version,
        declared.name,
    )
    assert catalogue.declared(found.declaration) == declared


def test_the_pairings_are_listed_and_found_by_name_and_by_their_entries():
    cat = catalogue.read()
    assert {p.name for p in cat.listed("pairing")} == set(PAIRINGS)
    for name, (_, dist, process, domain) in PAIRINGS.items():
        p_decl, d_decl = DECLARED[("process", process)], DECLARED[("domain", domain)]
        found = cat.find("pairing", name, version(dist))
        assert (found.distribution, found.installs) == (dist, name)
        assert found.process == (process, p_decl.version)
        assert found.domain == (domain, d_decl.version)
        p, d = cat.find("process", process), cat.find("domain", domain)
        assert cat.pairing_of(p, d) == found
        pairing = catalogue.declared(found.declaration)
        assert (pairing.process.version, pairing.domain.version) == (p_decl.version, d_decl.version)
    assert PAIRINGS["scat"][0] is catalogue.declared(cat.find("pairing", "scat").declaration)


def _refused(cat, *asked) -> str:
    try:
        cat.find(*asked)
    except LookupError as refused:
        return str(refused)
    return ""


def test_a_name_or_a_version_not_listed_is_refused_naming_what_is_listed():
    cat = catalogue.read()
    assert "agentic 0.1.0" in _refused(cat, "process", "agentic", "0.0.0-not-declared")
    assert "glossary" in _refused(cat, "domain", "no-such-domain")


def test_the_attributes_are_read_without_operating_an_entry(monkeypatch):
    real = builtins.__import__

    def guarded(name, *args, **kw):
        if any(name == p or name.startswith(p + ".") for p in ENTRY_PACKAGES):
            raise AssertionError(f"reading the registry imported {name}")
        return real(name, *args, **kw)

    monkeypatch.setattr(builtins, "__import__", guarded)
    cat = catalogue.read()
    monkeypatch.setattr(builtins, "__import__", real)
    for (kind, name), declared in DECLARED.items():
        found = cat.find(kind, name)
        if kind == "process":
            assert dict(found.attributes) == {a.key: a.answer for a in declared.attributes}
            assert len(found.attributes) == len(declared.attributes)
        else:
            assert found.record_types == tuple(sorted(t.key for t in declared.types))
        assert found.description and found.distribution


def _digests(folder: Path) -> dict[str, str]:
    return {
        str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(folder.rglob("*.py"))
    }


FOURTH = """@prefix dcat: <http://www.w3.org/ns/dcat#> .
@prefix dct:  <http://purl.org/dc/terms/> .
@prefix reg:  <https://w3id.org/byoo/registry#> .

<https://example.org/registry/process/curated/2.0> a dcat:Dataset, reg:ProcessEntry ;
    dct:identifier "curated" ; dcat:version "2.0" ; dct:title "a synthetic curated process" ;
    dct:description "Pick it to try the registry." ; reg:distribution "none" ;
    reg:declaration "none:NONE" ;
    reg:attribute [ reg:key "who-acts" ; reg:answer "people" ] .
"""


def test_a_fourth_entry_added_as_data_is_listed_with_no_registry_or_base_code_changed(tmp_path):
    code = {"registry": _digests(PACKAGE), "base": _digests(ROOT / "src" / "byoo")}
    folder = tmp_path / "descriptors"
    shutil.copytree(catalogue.HERE, folder)
    (folder / "process" / "curated.ttl").write_text(FOURTH, encoding="utf-8")
    cat = catalogue.read(folder)
    names = {e.name for e in cat.listed("process")}
    assert names == {"heavy", "light", "agentic", "curated"}
    found = cat.find("process", "curated", "2.0")
    assert found.attributes == (("who-acts", "people"),)
    assert {"registry": _digests(PACKAGE), "base": _digests(ROOT / "src" / "byoo")} == code
