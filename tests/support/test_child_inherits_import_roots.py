"""A child process a test starts imports from the tests' shared folders as the test does.

pytest puts the folders the tests share on its own path (`pythonpath` in `pyproject.toml`); the root `conftest.py`
puts the same folders first on `PYTHONPATH` when the session starts, ahead of any entries already there, so every
child that inherits the environment has them too. `child_roots_probe.py` is a module a child loads that imports
`budgets` from `support`. Each way a test starts a child runs it, `run_child` and `subprocess.run` of
`sys.executable` on the file, and the child must read what the test reads and have every folder on its path. A
child given an environment of its own (`env=`) sets its own path.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import budgets
from child import run_child

PROBE = Path(__file__).resolve().parent / "child_roots_probe.py"
HANG = 10  # seconds: the rule for a child that may hang
REPORT = "import json, child_roots_probe\nprint(json.dumps(child_roots_probe.report()))\n"


def _roots(config) -> list[str]:
    """The folders pytest's `pythonpath` puts on this process's path, in order."""
    return [str(path) for path in config.getini("pythonpath")]


def _check(report: dict, roots: list[str]) -> None:
    assert report["ceiling"] == budgets.CHILD_CEILING
    assert [root for root in roots if root not in report["path"]] == []


def test_the_environment_a_child_inherits_puts_the_import_roots_first(pytestconfig):
    roots = _roots(pytestconfig)
    assert roots
    assert os.environ.get("PYTHONPATH", "").split(os.pathsep)[: len(roots)] == roots


def test_a_child_started_by_run_child_imports_from_support(pytestconfig):
    done = run_child(REPORT, timeout=HANG)
    assert done.outcome == "ok", done.stderr[-600:]
    _check(done.data, _roots(pytestconfig))


def test_a_child_started_on_the_file_imports_from_support(pytestconfig):
    done = subprocess.run(
        [sys.executable, str(PROBE)], capture_output=True, text=True, timeout=HANG, check=False
    )
    assert done.returncode == 0, done.stderr[-600:]
    _check(json.loads(done.stdout.strip().splitlines()[-1]), _roots(pytestconfig))
