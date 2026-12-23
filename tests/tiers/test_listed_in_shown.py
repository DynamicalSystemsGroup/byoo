"""The most names a text lists (`LISTED`, 50) is defined once, in the stdlib-only `byoo.shown`, so that a package that
lists names (the tiers, the step) imports no records module for it: `import byoo.tiers` pulls in no module of
`byoo.records`, no `byoo.step` and no `rdflib`. `byoo.records.kinds.LISTED` stays a documented name and is that same
value."""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src" / "byoo"
PROBE = (
    "import sys, byoo.tiers\n"
    "print(sorted(m for m in sys.modules if m.split('.')[0] in ('rdflib',) "
    "or m == 'byoo.records' or m.startswith(('byoo.records.', 'byoo.step'))))\n"
)


def test_importing_the_tiers_pulls_in_no_records_module_no_step_and_no_rdflib():
    run = subprocess.run(
        [sys.executable, "-c", PROBE], capture_output=True, text=True, timeout=10, check=False
    )
    assert run.returncode == 0, run.stderr[-300:]
    assert run.stdout.strip() == "[]", run.stdout[:300]


def test_listed_is_defined_in_shown_and_the_records_name_is_the_same_value():
    from byoo import shown
    from byoo.records import kinds

    assert getattr(shown, "LISTED", None) == 50
    assert kinds.LISTED is getattr(shown, "LISTED", None)


@pytest.mark.parametrize(
    "path",
    sorted((SRC / "tiers").glob("*.py")) + sorted((SRC / "step").glob("*.py")),
    ids=lambda p: f"{p.parent.name}/{p.name}",
)
def test_no_module_takes_listed_from_the_records(path):
    source = path.read_text()
    if "LISTED" not in source:
        return
    modules = {
        node.module
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.ImportFrom)
        and node.module
        and any(a.name == "LISTED" for a in node.names)
    }
    assert modules == {"byoo.shown"}, modules
