"""WP6b-2 default 2 (B1): the agentic entry declares an entry point in the group `byoo_surface.entries` and
exports a bundle of the base's own types carrying the agentic process.

The name is resolved by the one resolver the surface uses (`byoo_surface.layer.discover.resolve`), through the
installed distribution's own metadata. The entry is process-only: its bundle holds the process ontology and the
tiers it carries, and a pairing gives the domain. The entry depends on the base only and imports no surface.
"""

from __future__ import annotations

import ast
import tomllib
from importlib.metadata import entry_points
from pathlib import Path

from agentic_entry import process as ag
from byoo_surface.layer import discover

from byoo.assembly.tiers import TierDeclaration
from byoo.process import ProcessOntology

NAME = "agentic"
PACKAGE = Path(__file__).resolve().parents[2] / "packages" / "agentic-entry"


def test_the_distribution_declares_the_entry_point_by_name():
    points = [p for p in entry_points(group=discover.GROUP) if p.name == NAME]
    assert [p.dist.name for p in points if p.dist] == ["byoo-agentic"], points
    declared = tomllib.loads((PACKAGE / "pyproject.toml").read_text())["project"]
    assert declared.get("entry-points", {}).get(discover.GROUP) == {NAME: points[0].value}


def test_the_name_resolves_to_a_bundle_of_the_base_s_own_types_carrying_the_process():
    assert NAME in {p.name for p in entry_points(group=discover.GROUP)}, "no entry point"
    bundle = discover.resolve(NAME)
    assert bundle.name == NAME
    assert isinstance(bundle.process, ProcessOntology) and bundle.process is ag.ONTOLOGY
    assert isinstance(bundle.tiers, TierDeclaration) and bundle.tiers is ag.TIERS
    assert bundle.attributes == ag.ONTOLOGY.attributes
    assert {"byoo-agentic", "byoo", "process"} <= set(bundle.versions)
    assert bundle.versions["process"] == f"{ag.NAME} {ag.VERSION}"
    assert all(bundle.versions.values())


def test_the_entry_depends_on_the_base_only_and_imports_no_surface():
    declared = tomllib.loads((PACKAGE / "pyproject.toml").read_text())["project"]
    assert [d.split(">")[0].split("=")[0].strip() for d in declared["dependencies"]] == ["byoo"]
    for source in (PACKAGE / "src" / "agentic_entry").rglob("*.py"):
        for node in ast.walk(ast.parse(source.read_text())):
            if isinstance(node, ast.Import | ast.ImportFrom):
                names = (
                    [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module]
                )
                assert not any((n or "").startswith("byoo_surface") for n in names), source
