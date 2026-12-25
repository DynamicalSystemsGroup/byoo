"""count_core.py reproduces the M3 simplicity figures and runs on the tree and on a ref."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "count_core.py"
M3 = "5dc1b1a0"


def _has_ref(ref: str) -> bool:
    done = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
        cwd=ROOT,
        check=False,
        capture_output=True,
    )
    return done.returncode == 0


needs_m3 = pytest.mark.skipif(
    not _has_ref(M3), reason=f"commit {M3} is not in this clone (a shallow clone)"
)


def _run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], cwd=ROOT, check=False, capture_output=True, text=True
    )


@needs_m3
def test_m3_figures_in_json():
    done = _run("--ref", M3, "--json")
    assert done.returncode == 0, done.stderr
    data = json.loads(done.stdout)
    assert data["core_lines"] == 14998
    assert sorted(data["dependencies"]) == ["pyshacl", "rdflib"]
    assert {k: v["lines"] for k, v in data["process_modules"].items()} == {
        "agentic": 258,
        "light": 255,
        "heavy": 358,
    }
    assert data["process_modules"]["heavy"]["path"] == (
        "packages/scat-tools/src/scat_tools/process/instance.py"
    )
    assert set(data["packages"]) >= {"agentic-entry", "ant-entry", "scat-tools"}


@needs_m3
def test_m3_figures_in_plain_lines():
    done = _run("--ref", M3)
    assert done.returncode == 0, done.stderr
    lines = done.stdout.splitlines()
    assert "core_lines 14998" in lines
    assert "dependencies pyshacl rdflib" in lines
    assert any(l.startswith("process agentic 258 ") for l in lines)
    assert any(l.startswith("process light 255 ") for l in lines)
    assert any(l.startswith("process heavy 358 ") for l in lines)


def test_working_tree_by_default():
    done = _run("--json")
    assert done.returncode == 0, done.stderr
    data = json.loads(done.stdout)
    assert data["ref"] is None
    assert data["core_lines"] > 0
    assert "pyshacl" in data["dependencies"]


def test_missing_ref_fails_with_message():
    done = _run("--ref", "no-such-ref-anywhere")
    assert done.returncode != 0
    assert "no-such-ref-anywhere" in done.stderr
