"""The notes/mission-3 tests run at the gate on the lock alone (WP36-K0).

scripts/check.sh and CI run them with BYOO_LOCK_ONLY=1 and the locked roundtrip group (WP36-K4); a module the
notes conftest lists as pinned (it needs mcp and click, or starts a node on the cached CometBFT binary) skips
there with the reason naming what it needs.
"""

import importlib.util
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / "notes" / "mission-3"
RUN = r"BYOO_LOCK_ONLY=1 uv run --frozen --group roundtrip pytest .*notes/mission-3"


def _conftest():
    spec = importlib.util.spec_from_file_location("notes_lock_only", NOTES / "conftest.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_check_sh_runs_the_notes_on_the_lock_alone():
    text = (ROOT / "scripts" / "check.sh").read_text()
    assert re.search(r'^step "[^"]*" env ' + RUN, text, re.MULTILINE), text


def test_ci_runs_them_too():
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    assert re.search(r"^\s+- run: " + RUN, text, re.MULTILINE), text


def test_every_pinned_entry_names_a_folder_or_file_that_is_there():
    for entry in _conftest().PINNED:
        assert (NOTES / entry).exists(), entry


def test_a_pinned_module_skips_with_its_pins_and_is_not_imported_and_a_locked_one_runs():
    # its tests start a node on the cached binary, which the gate does not hold
    pinned = "notes/mission-3/response-paths/fishery/f2/tests/test_f2_quota.py"
    locked = "notes/mission-3/games/guild/level1/tests"
    env = {**os.environ, "BYOO_LOCK_ONLY": "1"}
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-rs", "-p", "no:cacheprovider", pinned, locked],
        check=False,
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert re.search(r"\d+ passed, 1 skipped", proc.stdout), proc.stdout
    assert re.search(r"SKIPPED .*:\d+: needs the cached CometBFT binary", proc.stdout), proc.stdout


def test_the_roundtrip_group_holds_the_four_pins_and_the_runtime_is_unchanged():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    pins = ["grpcio-tools==1.86.1", "grpcio==1.86.1", "protobuf==7.37.1", "websockets==17.4"]
    assert project["dependency-groups"]["roundtrip"] == pins
    assert "roundtrip" not in project["tool"]["uv"]["default-groups"]
    assert project["project"]["dependencies"] == []


def test_lint_and_format_name_every_notes_folder_that_holds_a_test():
    # ruff's extend-exclude skips notes/, so check.sh names these folders past it (K0, round B)
    text = (ROOT / "scripts" / "check.sh").read_text()
    named = re.search(r"^NOTES_TESTED=\(([^)]*)\)", text, re.MULTILINE)
    assert named, "check.sh names no NOTES_TESTED"
    paths = named.group(1).split()
    for tool in ("ruff check", "ruff format --check"):
        line = (
            rf'^step "[^"]*" uv run --frozen {tool} --no-force-exclude "\$\{{NOTES_TESTED\[@\]\}}"$'
        )
        assert re.search(line, text, re.MULTILINE), tool
    tested = [*NOTES.rglob("test_*.py"), *NOTES.rglob("*_test.py"), NOTES / "conftest.py"]
    for t in tested:
        rel = t.relative_to(ROOT).as_posix()
        assert any(rel == p or rel.startswith(p + "/") for p in paths), rel
