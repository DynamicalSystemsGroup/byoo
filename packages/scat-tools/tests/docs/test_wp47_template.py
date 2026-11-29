"""WP47-R2: the template gives the assistant the same answer on status as the contract."""


def flat(text: str) -> str:
    return " ".join(text.split())


def test_the_template_gives_the_same_answer_on_status(template):
    agents = flat((template / "AGENTS.md").read_text(encoding="utf-8"))
    ide = flat((template / ".claude/skills/scat-ide-setup/SKILL.md").read_text(encoding="utf-8"))
    assert "never run `uv run scat set-status`" not in agents
    assert "to `stub` or `draft`" in agents and "Never set a narrative to `done`" in agents
    assert "Never run `uv run scat set-status` at all" not in ide
    assert (
        "`uv run scat set-status NAME stub` or `draft` is allowed (A3)" in ide
        and "never run it with `done`" in ide
    )
