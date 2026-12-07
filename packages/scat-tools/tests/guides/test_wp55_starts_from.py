"""WP55 (correction 10, 12): a stage's inputs read as where it usually starts, not as a gate; the report stage's
hand-over names no 'statement' (the reading tool `statements` apart)."""

import re
from pathlib import Path

import pytest

from scat_tools import guides

LIFECYCLE = Path(__file__).resolve().parents[2] / "contracts" / "lifecycle.md"
STAGES = list(guides.instance()["stages"])


@pytest.mark.parametrize("stage", STAGES)
def test_the_guide_says_what_the_stage_starts_from_and_does_not_say_needs(stage):
    text = guides.guide_text(stage)
    inputs = guides.instance()["stages"][stage]["required_inputs"]
    assert "Starts from: " + "; ".join(inputs) + "." in text
    assert "Needs:" not in text


def test_the_contract_says_the_inputs_advise():
    text = " ".join(LIFECYCLE.read_text(encoding="utf-8").split())
    assert "they advise and do not block" in text


def test_the_contract_speaks_of_no_statement():
    text = LIFECYCLE.read_text(encoding="utf-8").lower()
    # `statements` is a reading tool's name; `record_statement` and `remove_statement` are tools too
    assert "statement" not in re.sub(r"\bstatements\b|\b(record|remove)_statement\b", "", text)
