"""The release evidence table has one filled row for each of R-1 to R-23, and says met or not met."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TABLE = (ROOT / "acceptance" / "release" / "evidence.md").read_text(encoding="utf-8")
ROWS = [ln for ln in TABLE.splitlines() if re.match(r"\| \*\*R-\d+\*\*:", ln)]


def test_one_row_for_each_requirement():
    assert [re.match(r"\| \*\*(R-\d+)\*\*", r).group(1) for r in ROWS] == [
        f"R-{i}" for i in range(1, 24)
    ]


def test_no_row_is_blank_and_each_says_met_or_not_met():
    for row in ROWS:
        cells = [c.strip() for c in row.strip().strip("|").split(" | ")]
        assert len(cells) == 3, row[:40]
        assert all(cells), row[:40]
        assert re.match(r"(met|not met)\b", cells[2]), row[:40]


def test_not_met_rows_give_a_reason_and_the_counts_agree():
    met = sum(1 for r in ROWS if re.search(r" \| met\b[^|]*\|$", r))
    not_met = [r for r in ROWS if re.search(r" \| not met: \S[^|]*\|$", r)]
    assert met + len(not_met) == 23
    assert f"Counts: {met} met, {len(not_met)} not met." in TABLE


def test_requirements_are_the_missions_words():
    mission = (ROOT / "MISSION.md").read_text(encoding="utf-8")
    for row in ROWS:
        text = re.match(r"\| \*\*R-\d+\*\*: (.*?) \| ", row).group(1)
        assert text in mission
