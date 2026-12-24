"""TS-E1 (the WP6e test-plan trade study): the study's marked blocks, design table, chart and fit equal
the scoring script's output.

`docs/user-testing/studies/ts-e1/ts_e1_scoring.py --check` regenerates every marked block of the study,
the design table and the Pareto chart from the frozen inputs (the coverage matrix of
`docs/user-testing/scenarios.md`, section 8.1) and the stated rates, diffs them with the committed files,
and reads back the committed tradespace fit to verify that it was made on the same designs and the same
Pareto set. It runs in byoo's own environment (standard library only); exit 1 on any difference.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "docs/user-testing/studies/ts-e1"
SCRIPT = STUDY / "ts_e1_scoring.py"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        check=False,
        capture_output=True,
        text=True,
        timeout=600,
        cwd=ROOT,
    )


def test_the_study_its_tables_chart_and_fit_equal_the_script_output():
    result = run("--check")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "equal the script output" in result.stdout, result.stdout


def test_the_study_names_three_to_five_options_and_the_tradespace_version():
    path = STUDY / "ts-e1-test-plan.md"
    assert path.is_file(), f"{path} is missing"
    text = path.read_text()
    options = [line for line in text.splitlines() if line.startswith("### Option ")]
    assert 3 <= len(options) <= 5, options
    assert "tradespace 0.3.0" in text
