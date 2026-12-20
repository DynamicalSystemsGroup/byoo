"""WP5b R-12: the role voice and the record-type guidance are separate artifacts, and the text SCAT's
assistants and MCP prompts return is unchanged.

`baseline/prompts.json` holds the texts as they were on `dev` before the split (the commit is recorded in
the file). The prompts module is loaded by path: it imports only the base, so no SCAT package is needed.
"""

import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCAT = ROOT / "packages" / "scat-tools" / "src" / "scat_tools"
PROMPTS = SCAT / "mcp_server" / "prompts.py"
GUIDANCE_DIR = SCAT / "guides" / "domain"
BASELINE = json.loads((Path(__file__).parent / "baseline" / "prompts.json").read_text("utf-8"))
TEXTS = BASELINE["texts"]

# Words of the assistant's permissions and of stage moves: none belongs in record-type guidance.
VOICE_WORDS = re.compile(
    r"\b(you|your|assistant|may not|never|must|stage|set_stage|done|stub|draft|status|rules?)\b|set_status",
    re.IGNORECASE,
)


@pytest.fixture(scope="module")
def prompts():
    spec = importlib.util.spec_from_file_location("scat_prompts_under_test", PROMPTS)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_baseline_was_captured_from_dev_before_the_split():
    assert re.fullmatch(r"[0-9a-f]{40}", BASELINE["captured_from_commit"])
    assert set(TEXTS) >= {"RULES", "CODE_A_NARRATIVE", "DRAFT_A_NODE_PAGE", "FILL_IN_NODE_PAGES"}


@pytest.mark.parametrize("name", sorted(TEXTS))
def test_every_prompt_is_rebuilt_from_the_two_artifacts_byte_for_byte(prompts, name):
    assert getattr(prompts, name) == TEXTS[name]


def test_the_guidance_files_are_the_pieces_the_prompts_deliver(prompts):
    files = sorted(GUIDANCE_DIR.glob("*.piece"))
    assert files, "no record-type guidance files"
    delivered = {
        (rt, "guidance", topic): prompts.DOMAIN.deliver(rt, "guidance", topic)
        for rt in prompts.DOMAIN.record_types()
        for topic in prompts.DOMAIN.topics(rt, "guidance")
    }
    assert delivered
    for text in delivered.values():
        assert text and text in "".join(TEXTS.values())


def test_the_guidance_artifact_holds_no_role_voice():
    for path in sorted(GUIDANCE_DIR.glob("*.piece")):
        found = VOICE_WORDS.findall(path.read_text("utf-8"))
        assert found == [], (path.name, found)


def test_the_voice_artifact_holds_no_record_type_guidance(prompts):
    voice = " ".join(PROMPTS.read_text("utf-8").split())
    for rt in prompts.DOMAIN.record_types():
        for topic in prompts.DOMAIN.topics(rt, "guidance"):
            piece = " ".join(prompts.DOMAIN.deliver(rt, "guidance", topic).split())
            assert piece not in voice, (rt, topic)
