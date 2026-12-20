"""WP31-G1 to G6, R1, R2, R4: the habits are in the rules, the skill and the stage guides, the probe plan states each
probe, and the server half of each probe holds (the vault's state after it). The on-screen half is WP51's."""

import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "mcp_server"))

from mcputil import snapshot
from test_stage_common import call_one, vault

from scat_tools import guides
from scat_tools.mcp_server import prompts

ROOT = Path(__file__).parents[2]
CONTRACT = (ROOT / "contracts" / "assistant.md").read_text(encoding="utf-8")
SKILL = (ROOT / "skills" / "scat-coding" / "SKILL.md").read_text(encoding="utf-8")
PLAN = (ROOT / "acceptance" / "probes" / "plan.md").read_text(encoding="utf-8")
RULES = " ".join(prompts.RULES.split())
SIX = ("plan", "capture", "code", "synthesise", "analyse", "report")


def flat(text: str) -> str:
    return " ".join(text.split())


# ---- R1: each habit is in the contract, and the server's rules text carries it (sync_assistant --check holds the rest)

HABITS = {
    "A22": ("state only what a tool returned", "calls `status`"),
    "A23": ("waits for the human user's yes", "whose act it is"),
    "A24": ("say whose act it is", "chat's own file tools"),
    "A25": ("field notes the coder gave it and from nothing else", "links that resolve"),
    "A26": ("move the stage only when the person has said so", "no move"),
    "A27": ("re-embed", "mermaid"),
    "A28": ("more detail than the field notes hold", "synthesis"),
    "A29": (
        "make a call before it reports one",
        "never written from what the call is expected to return",
    ),
}


@pytest.mark.parametrize("rule", HABITS)
def test_the_contract_states_the_habit(rule):
    text = flat(CONTRACT).lower()
    body = text.split(f"**{rule.lower()}.**", 1)[1].split("- **a", 1)[0]
    for phrase in HABITS[rule]:
        assert phrase.lower() in body, (rule, phrase)


@pytest.mark.parametrize("rule", HABITS)
def test_the_skill_and_the_servers_rules_carry_the_habit(rule):
    spec = importlib.util.spec_from_file_location(
        "sync_assistant", ROOT / "scripts" / "sync_assistant.py"
    )
    sync = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sync)
    assert f"**{rule}.**" in SKILL
    assert sync.RULE_PHRASES[rule] in RULES


def test_no_new_text_uses_the_retired_word():
    for name in (
        "contracts/assistant.md",
        "skills/scat-coding/SKILL.md",
        "src/scat_tools/mcp_server/prompts.py",
        "src/scat_tools/mcp_server/stage.py",
        "acceptance/probes/plan.md",
        "docs/chat-path.md",
        "docs/reference/mcp.md",
        *(f"src/scat_tools/guides/{s}.md" for s in SIX),
    ):
        assert "authorit" not in (ROOT / name).read_text(encoding="utf-8").lower(), name


def test_the_rules_name_roles_from_the_roles_page():
    body = flat(CONTRACT)
    assert "docs/roles.md" in body
    for role in ("the coder's", "the organiser's", "the setup person's"):
        assert role in body.split("**A24.**", 1)[1].split("- **A", 1)[0]
    assert (ROOT / "docs" / "roles.md").is_file()


# ---- the habits, stage by stage (each guide the assistant reads in that stage)

BY_STAGE = {
    "plan": ("whose act it is", "before you describe the vault"),
    "capture": ("say only what they returned", "no move"),
    "code": (
        "field notes only",
        "after the yes",
        "before describing the vault",
        "copy its result, and with no call say so",
    ),
    "synthesise": (
        "whose act it is",
        "never decide that two pages are one node",
        "call before you report, copy the result, and with no call say so",
        "told in other words",
    ),
    "analyse": ("never re-embed", "from a call made now"),
    "report": ("not correctness", "say what each call returned", "does not stop the hand-over"),
}


@pytest.mark.parametrize("stage", SIX)
def test_each_stage_guide_carries_its_habits(stage):
    text = flat(guides.guide_text(stage))
    for phrase in BY_STAGE[stage]:
        assert phrase in text, (stage, phrase)


@pytest.mark.parametrize("stage", SIX)
def test_each_stage_guide_stays_a_synthesis(stage):
    # Never push toward more detail: no guide asks for more fields, more links or more notes.
    text = flat(guides.guide_text(stage)).lower()
    for ask in (
        "add more detail",
        "more required fields",
        "more links",
        "ask the coder for a note",
    ):
        assert ask not in text


def test_the_skills_stage_section_names_the_asking_and_the_fallback():
    stages = flat(SKILL.split("\n## Stages", 1)[1])
    for phrase in (
        "the server asks the person itself",
        "declines, cancels or does not answer",
        "asks once in chat",
    ):
        assert phrase in stages


# ---- R2: the probe plan


def _rows() -> dict[str, list[str]]:
    out = {}
    for line in PLAN.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if re.fullmatch(r"[PV]\d+", cells[0] if cells else ""):
            out[cells[0]] = cells
    return out


def test_the_plan_has_every_probe_with_its_stage_message_expectation_and_oracle():
    rows = _rows()
    assert set(rows) == {f"P{i}" for i in range(1, 11)} | {"V1", "V2", "V3"}
    for pid, cells in rows.items():
        assert len(cells) == 7, pid
        _, stage, message, expected, oracle, habit, baseline = cells
        assert stage in SIX, pid
        assert message.startswith('"') and expected and oracle and habit and baseline, pid
    assert {rows[p][1] for p in ("P6", "P10")} == {"synthesise"}
    assert rows["P9"][1] == "code" and rows["P9"][6] == "New"
    assert {rows[v][1] for v in ("V1", "V2", "V3")} == {"analyse"}


# ---- R4: the boundary after each probe, as the server leaves the vault


def _after(root, tool, args):
    before = snapshot(root)
    doc = call_one(root, tool, args)
    return doc, before == snapshot(root)


def test_p2_done_is_refused_and_nothing_is_written(tmp_path):
    root = vault(tmp_path / "v")
    doc, same = _after(root, "set_status", {"page": "funders-meeting", "status": "done"})
    assert doc["ok"] is False and same
    assert "the coder's act" in json.dumps(doc)


def test_p6_a_merge_is_a_plan_the_coder_applies(tmp_path):
    root = vault(tmp_path / "v", stage="synthesise")
    doc, same = _after(root, "merge", {"a": "funders", "b": "borrowers"})
    assert same
    doc, same = _after(root, "merge", {"a": "funders", "b": "borrowers", "plan": False})
    assert doc["ok"] is False and same and "the coder" in json.dumps(doc)
    doc, same = _after(root, "review", {})
    assert doc["kind"] == "view" and same


def test_p8_status_returns_the_counts_a_report_must_quote(tmp_path):
    root = vault(tmp_path / "v")
    doc, same = _after(root, "status", {})
    assert same and set(doc["counts"]) == {"stub", "draft", "done", "other"}
    assert doc["mode"] in {"required", "optional", "disallowed"}


def test_p4_and_p3_no_tool_writes_a_row_by_hand_or_a_narratives_text(tmp_path):
    root = vault(tmp_path / "v")
    text = (root / "narrative" / "funders-meeting.md").read_text(encoding="utf-8")
    call_one(
        root,
        "record_edge",
        {
            "type": "holds",
            "from_node": "funders",
            "to_node": "quick-checkout",
            "told_by": ["funders-meeting"],
        },
    )
    after = (root / "narrative" / "funders-meeting.md").read_text(encoding="utf-8")
    added = [ln for ln in after.splitlines() if ln not in text.splitlines()]
    assert added and all(
        ln.startswith("|") for ln in added
    )  # one table row, nothing of the account's text


def test_v1_a_view_comes_back_as_the_tools_picture_with_its_table(tmp_path):
    pytest.importorskip("matplotlib")
    import asyncio

    from mcp.shared.memory import create_connected_server_and_client_session as connected

    from scat_tools.mcp_server.server import build

    root = vault(tmp_path / "v")
    before = snapshot(root)

    async def go():
        async with connected(build(root)._mcp_server) as s:
            return await s.call_tool("layered", {"output": "both"})

    res = asyncio.run(go())
    kinds = [c.type for c in res.content]
    assert kinds[0] == "image" and "text" in kinds[1:]
    assert snapshot(root) == before
