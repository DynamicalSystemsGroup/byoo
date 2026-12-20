"""WP44-R3, R4, R11: the cut and renamed commands exist nowhere, and every note slot is named where the assistant reads."""

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LIVE = (
    "src",
    "docs",
    "contracts",
    "skills",
    "ontology",
    "glossary.yml",
    "GLOSSARY.md",
    "mkdocs.yml",
    "README.md",
)
OLD = re.compile(r"split[-_ ]plan|copy[-_ ]?share", re.IGNORECASE)


def tracked(*paths: str) -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard", "--", *paths],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()
    return [
        ROOT / p
        for p in out
        if (ROOT / p).is_file() and p.endswith((".py", ".md", ".json", ".toml", ".yml", ".ttl"))
    ]


def test_the_cut_and_renamed_commands_are_in_no_live_file():
    hits = []
    for path in tracked(*LIVE):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if OLD.search(line):
                hits.append(f"{path.relative_to(ROOT)}:{n}: {line.strip()[:80]}")
    assert hits == []


GUIDANCE = {
    "contract": ROOT / "contracts" / "assistant.md",
    "skill": ROOT / "skills" / "scat-coding" / "SKILL.md",
    "code guide": ROOT / "src" / "scat_tools" / "guides" / "code.md",
}
SLOTS = {
    "the row's note": r"row's `?note`?|`note` cell|row's note",
    "the relationship annotation": r"relationship annotation",
    "the link page": r"link page",
}


@pytest.mark.parametrize("who", GUIDANCE)
@pytest.mark.parametrize("slot", SLOTS)
def test_each_slot_is_named_in_each_piece_of_guidance(who, slot):
    text = " ".join(GUIDANCE[who].read_text(encoding="utf-8").split())
    assert re.search(SLOTS[slot], text), (who, slot)


@pytest.mark.parametrize("who", GUIDANCE)
def test_each_piece_of_guidance_says_no_slot_is_required_and_the_coder_is_not_asked(who):
    text = " ".join(GUIDANCE[who].read_text(encoding="utf-8").split()).lower()
    assert "optional" in text
    assert "never asks the coder for a note" in text or "shall not ask the coder for a note" in text
