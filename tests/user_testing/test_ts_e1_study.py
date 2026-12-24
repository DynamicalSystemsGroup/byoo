"""TS-E1 (the WP6e test-plan trade study): the study's marked blocks, design table, chart and fit equal
the scoring script's output.

`docs/user-testing/studies/ts-e1/ts_e1_scoring.py --check` regenerates every marked block of the study,
the design table and the Pareto chart from the frozen inputs (the coverage matrix of
`docs/user-testing/scenarios.md`, section 8.1) and the stated rates, diffs them with the committed files,
and reads back the committed tradespace fit to verify that it was made on the same designs and the same
Pareto set. It runs in byoo's own environment (standard library only); exit 1 on any difference.
"""

from __future__ import annotations

import importlib.util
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


def scoring():
    spec = importlib.util.spec_from_file_location("ts_e1_scoring", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_equal_weighted_coverage_in_another_order_is_a_tie_so_the_dearer_design_is_dominated():
    """Round 2, B1: float sums of the same weights in different orders differed in the last bit, so
    a dominated design survived. Dd6e0p1 and D15e8p1 both cover 40/53 of the weight (as floats,
    0.7547169811320755 and 0.7547169811320754); D15e8p1 costs less on all three costs."""
    m = scoring()
    designs, _ = m.enumerate_designs()
    by_id = {d["id"]: d for d in designs}
    dear, cheap = by_id["Dd6e0p1"], by_id["D15e8p1"]
    w = m.weight_vector()
    assert set(dear["cov"]) != set(cheap["cov"])
    assert m.wsum(dear, w) == m.wsum(cheap, w)
    assert all(a < b for a, b in zip(m.costs(cheap), m.costs(dear)))
    assert [d["id"] for d in m.pareto([dear, cheap], w)] == ["D15e8p1"]
    # The same criteria listed in reverse order, at a higher cost: still a tie, still dominated.
    twin = {**cheap, "id": "twin", "cov": tuple(reversed(cheap["cov"])), "days": cheap["days"] + 1}
    assert [d["id"] for d in m.pareto([twin, cheap], w)] == ["D15e8p1"]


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
