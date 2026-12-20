"""WP49-R4 and the stage: every message of every seeded defect says, in its first line of fix, who decides the
remedy, in words the assistant can quote (contracts/assistant.md, A14); and the commands the fixes name are all
offered by a stage (`code`), so a fix that tells the coder to run one works once the vault is there."""

import re

import pytest
from indep_kit import options_of
from test_seeded_defects import SEEDS

from scat_tools import guides

TOOL = re.compile(r"scat_tools\.(\w+)\(")
UNGATED = {"migrate_stakeholder"}  # a one-off, never refused for the stage


def _problems(make_base, fn, st):
    v = make_base(st)
    fn(v, st)
    return v.check()


@pytest.mark.parametrize("fn,st,allow", SEEDS)
def test_every_message_says_who_decides(make_base, fn, st, allow):
    for p in _problems(make_base, fn, st):
        lines = p.raw["text"].split("\n")[1:]
        head = lines[0].strip()
        assert head.startswith("Fix ("), (
            f"{p.rule}: the fix does not open with who decides:\n{p.fix_text}"
        )
        who = head[len("Fix (") : head.index("):")]
        fix = p.raw["fix"]
        options = fix["options"]
        if len(options) > 1 and not fix.get("sequence"):
            assert who.startswith("the coder chooses"), f"{p.rule}: {head}"
        elif all(e["action"] == "delete-line" for e in options[0].get("edits", ())) and options[
            0
        ].get("edits"):
            assert who.startswith("the coder's judgement, the only edit offered"), (
                f"{p.rule}: {head}"
            )
        else:
            kind = options[0]["kind"]
            want = {
                "exact": "conformance, apply as written",
                "slot": "the coder writes the part marked (author)",
                "advisory": "the coder's judgement, no edit offered",
                "manual": "the coder's judgement, no edit offered",
            }[kind]
            assert who.startswith(want), f"{p.rule}: a {kind} fix says {who!r}"


@pytest.mark.parametrize("fn,st,allow", SEEDS)
def test_the_commands_a_fix_names_are_offered_by_the_code_stage(make_base, fn, st, allow):
    offered = set(guides.instance()["stages"]["code"]["tools"])
    for p in _problems(make_base, fn, st):
        for option in options_of(p):
            command = option.get("command")
            if command:
                tool = TOOL.match(command["repl"]).group(1)
                assert tool in offered | UNGATED, (
                    f"{p.rule}: `{tool}` is in no way offered by the code stage"
                )
