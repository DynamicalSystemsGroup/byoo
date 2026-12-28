"""UT-17 (test design 2): PD-1, PD-8, R-2, the import graph, as far as it runs against the spec.

No module of ``spec/logical/`` or ``spec/functional/`` imports ``mcp``, ``rdflib`` or ``pyshacl`` (the spec is
representation-free and free of the MCP and command-line adapter, so a physical binding is added to it, never built
into it). The scan reads the syntax tree, so an import inside a function or under ``TYPE_CHECKING``, and a dynamic
``import_module`` or ``__import__`` of one of them by a constant name, are found as well as a top-level statement.

Phase 4 extends the case to ``src/byoo`` (one seam file of the adapter imports ``mcp``; ``import byoo`` loads none of
the three; ``byoo/stores/_sqlite.py`` is defined once and imported by the held-state store and the SQLite adapter).
That half needs the phase-4 modules and is not built here.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

SPEC = Path(__file__).resolve().parents[2] / "spec"
FORBIDDEN = frozenset({"mcp", "rdflib", "pyshacl"})
LAYERS = ("logical", "functional")


def forbidden_imports(source: str) -> set[str]:
    """The top-level package names of FORBIDDEN that a module's source imports, statically or by a constant name."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module]
        elif (
            isinstance(node, ast.Call)
            and (
                (isinstance(node.func, ast.Name) and node.func.id == "__import__")
                or (isinstance(node.func, ast.Attribute) and node.func.attr == "import_module")
            )
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            names = [node.args[0].value]
        else:
            continue
        found |= {n.split(".")[0] for n in names} & FORBIDDEN
    return found


def spec_modules() -> list[Path]:
    return sorted(p for layer in LAYERS for p in (SPEC / layer).rglob("*.py"))


def test_the_scan_reads_the_whole_spec_and_finds_each_form_of_a_forbidden_import():
    modules = spec_modules()
    assert {p.parent.name for p in modules} >= {"logical", "functional", "examples"}
    assert len(modules) > 30
    forms = {
        "import mcp": {"mcp"},
        "import rdflib.graph as g": {"rdflib"},
        "from pyshacl import validate": {"pyshacl"},
        "from mcp.server import fastmcp": {"mcp"},
        "def f():\n    import rdflib": {"rdflib"},
        "import importlib\nimportlib.import_module('pyshacl.x')": {"pyshacl"},
        "__import__('mcp')": {"mcp"},
        "import json, os\nfrom . import base\nfrom .mcp_like import x": set(),
        "from functional import base": set(),
    }
    for source, expected in forms.items():
        assert forbidden_imports(source) == expected, source


@pytest.mark.parametrize("path", spec_modules(), ids=lambda p: str(p.relative_to(SPEC)))
def test_no_spec_module_imports_the_mcp_sdk_or_a_representation_library(path):
    assert forbidden_imports(path.read_text()) == set()
