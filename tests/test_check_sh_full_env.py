"""scripts/check.sh --full exports BYOO_FULL=1 so that slow tests can skip unless it is set (WP5c-F2)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK = ROOT / "scripts" / "check.sh"


def _code_lines():
    """Lines of check.sh that are not comments."""
    return [ln for ln in CHECK.read_text().splitlines() if not ln.lstrip().startswith("#")]


def test_full_tier_exports_byoo_full():
    full_branch = [ln for ln in _code_lines() if re.match(r"\s*--full\)", ln)]
    assert len(full_branch) == 1, full_branch
    assert re.search(r"--full\)\s+full=1;\s*export BYOO_FULL=1\s*;;", full_branch[0]), full_branch[
        0
    ]


def test_fast_tier_does_not_set_it():
    assignments = [ln for ln in _code_lines() if "BYOO_FULL=" in ln]
    assert len(assignments) == 1, assignments
    assert "--full)" in assignments[0], assignments[0]
