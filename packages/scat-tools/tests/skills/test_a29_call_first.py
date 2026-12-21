"""A29: the assistant makes a call before it reports one. The rule is in the contract and the skill, the stage table
lists its section for every stage that offers a tool, and the rules text the chat path serves says it in plain words."""

import re
from pathlib import Path

import pytest

from scat_tools.guides import instance
from scat_tools.mcp_server import prompts

ROOT = Path(__file__).parents[2]
CONTRACT = (ROOT / "contracts" / "assistant.md").read_text(encoding="utf-8")
SKILL = (ROOT / "skills" / "scat-coding" / "SKILL.md").read_text(encoding="utf-8")
SECTION = "How it hands over"


def flat(text: str) -> str:
    return " ".join(text.split())


def stage_table() -> dict[str, list[str]]:
    body = SKILL.split("\n## Stages\n", 1)[1]
    rows = re.findall(r"(?m)^\| (.+?) \| (.+?) \|$", body)
    return {a: [s.strip() for s in b.split(",")] for a, b in rows}


@pytest.mark.parametrize("text", [CONTRACT, SKILL], ids=["contract", "skill"])
def test_a29_is_in_the_contract_and_the_skill(text):
    body = flat(text).split("**A29.**", 1)[1].split("- **A", 1)[0].split("\n## ", 1)[0]
    for phrase in (
        "SHALL make a call before it reports one",
        "copying it from a result a call returned in the same reply",
        "it SHALL say it was not made",
        "the call is made first",
    ):
        assert phrase in body


def test_a29_sits_in_the_section_the_stage_table_lists():
    section = CONTRACT.split(f"## {SECTION}", 1)[1].split("\n## ", 1)[0]
    assert "**A29.**" in section


def test_the_stage_table_lists_the_section_for_every_stage_with_tools():
    stages = instance()["stages"]
    listed = stage_table()[SECTION]
    for name, stage in stages.items():
        if stage["tools"]:
            assert name in listed, name
            assert SECTION in stage["skill_sections"], name


def test_the_rules_text_carries_the_call_first_sentence():
    rules = flat(prompts.RULES)
    assert "make the call first and copy its result" in rules
    assert "never write a result from what you expect the call to return" in rules
    assert "where you made no call, say you did not" in rules
    assert not re.search(r"\b(SHALL|SHOULD|MAY)\b", rules)
