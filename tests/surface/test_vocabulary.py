"""R-4 (mission R-1, R-15): no pairing vocabulary in the surface. The vocabulary check run over the surface's
package (`scripts/check_vocabulary.py --base packages/byoo-surface`) finds no SCAT, ANT or agentic word, and
its import rule finds no pairing imported. A word of each kind planted in a scratch copy, an ordinary word
planted in a declared name, and a planted import of a pairing are each caught. Beside the script: the package
imports no private name of the base (a leading underscore).
"""

from __future__ import annotations

import ast
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from surface_kit import PACKAGE, ROOT

SCRIPT = ROOT / "scripts" / "check_vocabulary.py"
MODULE = "src/byoo_surface/layer/operations.py"


def run(base: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--base", str(base)],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )


@pytest.fixture
def copy(tmp_path) -> Path:
    dest = tmp_path / "byoo-surface"
    shutil.copytree(PACKAGE, dest, ignore=shutil.ignore_patterns("__pycache__"))
    return dest


def plant(base: Path, text: str, name: str = MODULE) -> None:
    with (base / name).open("a") as f:
        f.write("\n" + text + "\n")


def test_R4_the_surface_s_package_has_no_pairing_word_and_imports_no_pairing():
    got = run(PACKAGE)
    assert got.returncode == 0, got.stdout + got.stderr
    assert "vocabulary: no SCAT, ANT or agentic word" in got.stdout
    assert "imports: none forbidden" in got.stdout


@pytest.mark.parametrize(
    "text, term",
    [
        ("# the stakeholder reads the page", "stakeholder"),
        ('SCRIBE_NOTE = "a scribe proposes"', "scribe"),
        ("# the work package says so", "work package"),
        ("def review_flags():\n    return None", "review"),
    ],
    ids=["scat", "ant", "agentic", "ordinary-in-a-name"],
)
def test_R4_a_planted_pairing_word_in_a_scratch_copy_is_caught(copy, text, term):
    plant(copy, text)
    got = run(copy)
    assert got.returncode == 1, got.stdout
    assert term in got.stdout and "operations.py" in got.stdout


@pytest.mark.parametrize("line", ["import scat_tools", "from ant_entry import pairing"])
def test_R4_a_planted_import_of_a_pairing_is_caught(copy, line):
    plant(copy, line)
    got = run(copy)
    assert got.returncode == 1
    assert "the base imports no pairing" in got.stdout


def test_R4_the_package_imports_no_private_name_of_the_base():
    for path in sorted(PACKAGE.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("byoo."):
                private = [a.name for a in node.names if a.name.startswith("_")]
                parts = [p for p in node.module.split(".") if p.startswith("_")]
                assert not private and not parts, f"{path}: {node.module} {private}"
