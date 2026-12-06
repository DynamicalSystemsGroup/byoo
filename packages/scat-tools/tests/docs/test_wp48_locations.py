"""WP48: every task page and activity section says its stage and role; the navigation is grouped by stage; the
synthesis guide, the purpose words and the helper statement are in; no retired word is left in a user page."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
STAGES = ("plan", "capture", "code", "synthesise", "analyse", "report", "validate")
ROLES = (
    "organiser",
    "participant liaison",
    "setup person",
    "event coordinator",
    "facilitator",
    "note-taker",
    "coder",
    "analyst",
)
ROLE = "|".join(ROLES)
LINE = re.compile(
    rf"^Stage: ({'|'.join(STAGES)})\. Done by: ({ROLE})(?:(?:, | and )(?:{ROLE}))*\.$"
)
TASK_PAGES = [
    "planning.md",
    "data-and-consent.md",
    "getting-started.md",
    "narratives.md",
    "facilitate-scenarios.md",
    "facilitate-architectures.md",
    "facilitate-claim-type.md",
    "coding-paths.md",
    "path-pros-and-cons.md",
    "coding.md",
    "chat-path.md",
    "leave-no-trace.md",
    "ide.md",
    "local-llm.md",
    "norms.md",
    "synthesis.md",
    "analysis.md",
    "report.md",
    "validation.md",
]


def _body(name: str) -> list[str]:
    text = (DOCS / name).read_text(encoding="utf-8")
    if text.startswith("---\n"):
        text = text.split("---\n", 2)[2]
    return text.lstrip("\n").splitlines()


@pytest.mark.parametrize("name", TASK_PAGES)
def test_a_task_page_opens_with_its_stage_and_role(name):
    lines = _body(name)
    assert lines[0].startswith("# "), name
    assert LINE.match(lines[2]), f"{name}: line 3 is {lines[2]!r}"


@pytest.mark.parametrize("name", TASK_PAGES)
def test_every_location_line_is_well_formed(name):
    for ln in _body(name):
        if ln.startswith("Stage:"):
            assert LINE.match(ln), f"{name}: {ln!r}"


@pytest.mark.parametrize("name", TASK_PAGES + ["capture/index.md"])
def test_the_header_lists_every_role_the_sections_name(name):
    lines = _body(name)
    header = {r for r in ROLES if re.search(rf"\b{r}\b", lines[2].split("Done by:")[1])}
    named = set()
    for ln in lines[3:]:
        if ln.startswith(("Stage:", "Done by the ")):
            named |= {r for r in ROLES if re.search(rf"\b{r}\b", ln)}
    assert named <= header, f"{name}: header lacks {sorted(named - header)}"


def test_the_navigation_is_grouped_by_the_seven_stages_in_order():
    nav = (ROOT / "mkdocs.yml").read_text(encoding="utf-8").split("nav:\n")[1]
    groups = re.findall(r"(?m)^  - ([A-Z][a-z]+):\s*$", nav)
    assert [g.lower() for g in groups if g.lower() in STAGES] == list(STAGES)
    pages = set(re.findall(r": ([\w./-]+\.md)\s*$", nav, re.MULTILINE))
    assert {p for p in TASK_PAGES} <= pages


def test_the_synthesis_guide_is_short_and_walks_the_example():
    text = "\n".join(_body("synthesis.md"))
    assert len(text.split()) <= 600
    for word in (
        "pattern",
        "synthesis",
        "abstract",
        "concrete",
        "broken drill",
        "unsafe equipment",
    ):
        assert word in text.lower()
    assert "rename" in text and "merge" in text


@pytest.mark.parametrize("name", ["coding.md", "narratives.md", "analysis.md"])
def test_the_guides_state_the_purpose_in_their_own_words(name):
    text = " ".join(_body(name)[:30]).lower()
    assert "pattern" in text and "abstract" in text, name


@pytest.mark.parametrize("name", ["chat-path.md", "coding-paths.md", "path-pros-and-cons.md"])
def test_a_technical_helper_sets_the_chat_path_up_once(name):
    flat = " ".join((DOCS / name).read_text(encoding="utf-8").split())
    assert "technical helper" in flat
    for word in ("Terminal", "Colima", "Tailscale", "SCATLAB"):
        assert word in flat, (name, word)


STALE = re.compile(
    r"five stages|split-plan|copy-share|link_suggestions|\bgroup\b.{0,20}S layer|\bstep [0-9]+\b",
    re.IGNORECASE,
)


@pytest.mark.parametrize(
    "path", sorted(p for p in DOCS.rglob("*.md") if "overrides" not in p.parts)
)
def test_no_stale_word_in_a_user_page(path):
    hits = [ln for ln in path.read_text(encoding="utf-8").splitlines() if STALE.search(ln)]
    assert not hits, f"{path.name}: {hits[:3]}"
