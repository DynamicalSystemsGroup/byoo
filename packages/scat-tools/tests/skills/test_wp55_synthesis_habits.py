"""WP55 G3: synthesis has four habits of its own, and the stage guide, the skill and the duplicates prompt say them
in the same words. Each habit is a loose stem; another check extends HABITS with the docs page."""

import re
from pathlib import Path

import pytest

from scat_tools import guides
from scat_tools.mcp_server import prompts

ROOT = Path(__file__).parents[2]
SKILL = (ROOT / "skills" / "scat-coding" / "SKILL.md").read_text(encoding="utf-8")

# habit -> a stem (lower case, whitespace flattened) found in every place that says it
HABITS = {
    "reread": "re-read each narrative",
    "recur": "expect a node to recur",
    "other_words": "told in other words",
    "joined": "say what would be joined",
    "two_into_one": "two different things would become one",
    "missed_row": "a statement a narrative tells",
    "back_to_code": "back to code",
}
# the habits the duplicates prompt carries
PROMPT_HABITS = ("recur", "other_words", "joined", "two_into_one")


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


def skill_section() -> str:
    body = SKILL.split("\n## Possible duplicates and merging", 1)[1]
    return flat(body.split("\n## ", 1)[0])


@pytest.mark.parametrize("habit", HABITS)
def test_the_stage_guide_names_the_habit(habit):
    assert HABITS[habit] in flat(guides.guide_text("synthesise"))


@pytest.mark.parametrize("habit", [h for h in HABITS if h != "back_to_code"])
def test_the_skill_section_names_the_habit(habit):
    assert HABITS[habit] in skill_section()


def test_the_skill_section_sends_the_coder_back_to_the_code_stage():
    assert "back to the code stage" in skill_section()


@pytest.mark.parametrize("habit", PROMPT_HABITS)
def test_the_duplicates_prompt_carries_the_habit(habit):
    assert HABITS[habit] in flat(prompts.LOOK_FOR_DUPLICATES)


def test_the_prompt_and_the_skill_ask_for_review_one_node_type_at_a_time():
    assert "one node type at a time" in flat(prompts.LOOK_FOR_DUPLICATES)
    assert "one node type at a time" in skill_section()
    assert "`node_type` and `node`" in skill_section()


@pytest.mark.parametrize("habit", HABITS)
def test_the_docs_page_names_the_habit(habit):
    page = (ROOT / "docs" / "synthesis.md").read_text(encoding="utf-8")
    assert HABITS[habit] in flat(page)
