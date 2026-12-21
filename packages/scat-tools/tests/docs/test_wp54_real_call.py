"""WP54-G2: the chat-path page says how the coder tells a real tool call from a reply that made none, in the
coding loop and in "When something goes wrong"."""

import re

from test_chat_guides import CHAT, MARK, _steps

TEXT = CHAT.read_text(encoding="utf-8")


def _section(heading):
    a = TEXT.index(f"## {heading}\n")
    m = re.search(r"(?m)^## ", TEXT[a + 3 :])
    return TEXT[a : a + 3 + m.start()] if m else TEXT[a:]


def _flat(s):
    return " ".join(s.split())


def test_loop_names_the_three_signs():
    loop = _flat(TEXT[TEXT.index("### The coding loop") : TEXT.index("### Stages")])
    assert '"Ran scat"' in loop
    assert "SCAT" in loop  # the server's name as "Connect the chat" gives it
    assert "another chat may word it differently" in loop
    assert "Obsidian" in loop
    assert "**Changes** list in GitHub Desktop" in loop


def test_the_server_name_matches_connect_the_chat():
    assert "`SCAT` as its name" in _section("Connect the chat")


def test_trouble_table_has_the_new_row_in_two_columns():
    rows = [
        ln
        for ln in _section("When something goes wrong").splitlines()
        if ln.startswith("|") and '"Ran scat"' in ln
    ]
    assert len(rows) == 1
    cells = [c.strip() for c in rows[0].strip("|").split("|")]
    assert len(cells) == 2 and all(cells)
    assert "no page appears" in cells[0]
    assert "Call `status`" in cells[1] or "Call status on" in cells[1]


def test_status_instruction_is_a_short_quoted_sentence():
    assert re.search(r'"Call status on [^"]+\."', TEXT)


def test_steps_still_gapless_and_each_names_a_place():
    steps = _steps(CHAT, "Use", "The session key")
    assert steps
    assert all(MARK.match(s) for s in steps)
    nums = [int(m.group(1)) for m in re.finditer(r"(?m)^\s*(\d+)\. ", _section("Use"))]
    assert nums == list(range(nums[0], nums[0] + len(nums)))
    assert not re.search(r"step [0-9]+", TEXT)
