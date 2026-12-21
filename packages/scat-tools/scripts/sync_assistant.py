"""Keep the assistant's rules in one source: `contracts/assistant.md`.

    python3 scripts/sync_assistant.py            write the rules into skills/scat-coding/SKILL.md
    python3 scripts/sync_assistant.py --check    write nothing; exit 1 if the skill differs, or if
                                                 `prompts.RULES` lacks a rule of the contract

The skill carries the contract's body (the text after its title) word for word, between the skill's title and its
first section of its own (`## Edges told`). `prompts.RULES` is the same rules told as one paragraph for a chat, so
it cannot be copied; the script holds, for each rule id of the contract, a phrase that `RULES` must contain, and
fails when the contract has a rule with no phrase, or `RULES` has lost one.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "contracts" / "assistant.md"
SKILL = ROOT / "skills" / "scat-coding" / "SKILL.md"
PROMPTS = ROOT / "src" / "scat_tools" / "mcp_server" / "prompts.py"
TITLE = "# SCAT coding: the assistant's skill\n\n"
END = "\n## Edges told"

# One phrase of `prompts.RULES` for each rule of the contract, whitespace folded.
RULE_PHRASES = {
    "A1": "draft narrative text for the coder to read and edit",
    "A2": "propose which nodes and links an account names",
    "A3": "set a page's status to `stub` or `draft`",
    "A4": "(including `evidence`, `review` and `recurrence`) and report what they return",
    "A5": "explain a problem and the fix the tool offers",
    "A6": "propose edits for the coder to apply",
    "A7": "set a narrative to `done` or move one out of `done`",
    "A8": "write a narrative's text through the tool",
    "A9": 'hand-write a statement, or a row of an "Edges told" table',
    "A10": "resolve doubt about an interpretation",
    "A11": "claim a narrative is correct because the check passed",
    "A12": "touch the field notes, other than reading what the coder gave you",
    "A13": "Report what you did as the tool's results",
    "A14": "quote a problem as the tool reports it",
    "A15": "end each step by naming the coder's next act",
    "A16": "draft one node page as text in your reply",
    "A17": "write a node page's body through the tool",
    "A18": "show a merge or rename plan",
    "A19": "apply a merge, a rename or a split",
    "A20": "present a pair of pages that may be one node as a prompt to look",
    "A21": "Notes are optional and never asked for",
    "A22": "State only what a tool returned in this conversation",
    "A23": "wait for the human user's yes before you record",
    "A24": "say whose act it is, by role",
    "A25": "take its facts from the field notes the coder gave you and from nothing else",
    "A26": "a decline, a cancel or no answer means no move",
    "A27": "never re-embed it or draw a diagram of your own",
    "A28": "Do not ask for more detail than the field notes hold",
    "A29": "make the call first and copy its result",
}


def source_rules(source: Path = SOURCE) -> str:
    """The contract's body: everything after its title line and the blank line under it."""
    return source.read_text(encoding="utf-8").split("\n", 2)[2]


def skill_rules(text: str) -> str:
    """The rules as the skill carries them."""
    if TITLE not in text or END not in text:
        raise ValueError("the rules anchors are missing from SKILL.md")
    return text.split(TITLE, 1)[1].split(END, 1)[0]


def synced_skill(text: str, rules: str) -> str:
    """The skill text with its rules replaced by `rules`."""
    head, rest = text.split(TITLE, 1)
    return head + TITLE + rules + END + rest.split(END, 1)[1]


def rule_ids(rules: str) -> list[str]:
    return re.findall(r"(?m)^- \*\*(A\d+)\.\*\*", rules)


def prompt_rules(prompts: Path = PROMPTS) -> str:
    """`RULES` of the prompts module, loaded from its file (it imports nothing)."""
    spec = importlib.util.spec_from_file_location("_scat_prompts", prompts)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.RULES


def problems(source: Path = SOURCE, skill: Path = SKILL, prompts: Path = PROMPTS) -> list[str]:
    """Every way the skill or the prompts have left the contract; empty when they agree."""
    out = []
    rules = source_rules(source)
    if skill_rules(skill.read_text(encoding="utf-8")) != rules:
        out.append(f"{skill.name} differs from {source.name}: run scripts/sync_assistant.py")
    ids = rule_ids(rules)
    flat = " ".join(prompt_rules(prompts).split())
    for rid in ids:
        if rid not in RULE_PHRASES:
            out.append(f"{rid} is in the contract and has no phrase in RULE_PHRASES")
        elif RULE_PHRASES[rid] not in flat:
            out.append(f"{rid} is not carried by prompts.RULES: expected `{RULE_PHRASES[rid]}`")
    for rid in RULE_PHRASES:
        if rid not in ids:
            out.append(f"{rid} has a phrase in RULE_PHRASES and is not in the contract")
    return out


def main(argv: list[str]) -> int:
    if argv not in ([], ["--check"]):
        print(__doc__)
        return 2
    if argv == ["--check"]:
        found = problems()
        for line in found:
            print(line)
        return 1 if found else 0
    text = SKILL.read_text(encoding="utf-8")
    SKILL.write_text(synced_skill(text, source_rules()), encoding="utf-8")
    found = [p for p in problems() if "RULE_PHRASES" in p or "prompts.RULES" in p]
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
