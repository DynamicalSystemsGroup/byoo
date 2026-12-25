"""WP6b-2 default 2 (B2): the glossary entry declares an entry point in the group `byoo_surface.entries` and
exports a bundle of the base's own types carrying the domain.

The name resolves through the one resolver the surface uses (`byoo_surface.layer.discover.resolve`), from the
installed distribution's own metadata. The entry is domain-only: its bundle holds the domain declaration, the
loaded domain, the rule registry and the versions; a pairing gives the process. It depends on the base (and on
rdflib, which the base itself depends on) and imports no surface.
"""

from __future__ import annotations

import ast
import tomllib
from importlib.metadata import entry_points, requires
from pathlib import Path

from byoo_surface.layer import discover
from glossary_entry import domain as entry

from byoo.assembly.domain import DomainDeclaration
from byoo.domain import Domain, Registry

NAME = "glossary"
PACKAGE = Path(__file__).resolve().parents[2] / "packages" / "glossary-entry"


def test_the_distribution_declares_the_entry_point_by_name():
    points = [p for p in entry_points(group=discover.GROUP) if p.name == NAME]
    assert [p.dist.name for p in points if p.dist] == ["byoo-glossary"], points
    declared = tomllib.loads((PACKAGE / "pyproject.toml").read_text())["project"]
    assert declared.get("entry-points", {}).get(discover.GROUP) == {NAME: points[0].value}


def test_the_name_resolves_to_a_bundle_of_the_base_s_own_types_carrying_the_domain():
    bundle = discover.resolve(NAME)
    assert bundle.name == NAME
    assert isinstance(bundle.domain, DomainDeclaration) and bundle.domain == entry.declaration()
    assert isinstance(bundle.loaded, Domain) and bundle.loaded is entry.DOMAIN
    assert isinstance(bundle.registry, Registry) and bundle.registry is entry.REGISTRY
    assert bundle.versions["domain"] == f"{entry.NAME} {entry.VERSION}"
    assert {"byoo-glossary", "byoo", "domain"} <= set(bundle.versions)
    assert all(bundle.versions.values())


def test_the_entry_depends_on_the_base_only_and_imports_no_surface():
    declared = tomllib.loads((PACKAGE / "pyproject.toml").read_text())["project"]
    names = [d.split(">")[0].split("=")[0].strip() for d in declared["dependencies"]]
    base = {d.split(">")[0].split("=")[0].strip() for d in requires("byoo") or ()}
    assert names[0] == "byoo" and set(names[1:]) <= base  # nothing the base does not already bring
    for source in (PACKAGE / "src" / "glossary_entry").rglob("*.py"):
        for node in ast.walk(ast.parse(source.read_text())):
            if isinstance(node, ast.Import | ast.ImportFrom):
                found = (
                    [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module]
                )
                assert not any((n or "").startswith("byoo_surface") for n in found), source
