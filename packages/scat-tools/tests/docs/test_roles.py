"""WP50: docs/roles.md holds the eight roles, the organiser as one person, the seven stages and the two tables
(roles to activities, activities to stages), and no tool reads a role."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "docs" / "roles.md"

ROLES = [
    "Organiser",
    "Participant liaison",
    "Setup person",
    "Event coordinator",
    "Facilitator",
    "Note-taker",
    "Coder",
    "Analyst",
]
STAGES = ["Plan", "Capture", "Code", "Synthesise", "Analyse", "Report", "Validate"]
ACTIVITIES = [
    "Set the rules and keep the promises",
    "Invite participants and set expectations",
    "Set up and maintain the vault and tools",
    "Plan the schedule, logistics, format and agenda",
    "Facilitate the sessions",
    "Take and organise the field notes",
    "Code the field notes and synthesise the codes",
    "Analyse the model",
    "Write the report",
]


def text() -> str:
    return PAGE.read_text(encoding="utf-8")


def section(heading: str) -> str:
    return re.split(rf"(?m)^## {heading}\s*$", text())[1].split("\n## ")[0]


def rows(block: str) -> list[list[str]]:
    lines = [ln for ln in block.splitlines() if ln.startswith("|")]
    return [[c.strip() for c in ln.strip("|").split("|")] for ln in lines[2:]]


def test_the_eight_roles_are_headings_in_order():
    assert re.findall(r"(?m)^### (.+?)\s*$", text()) == ROLES


def test_the_organiser_is_one_person_accountable_for_the_promises():
    org = text().split("### Organiser")[1].split("###")[0]
    assert "One person" in org and "Accountable" in org
    for word in ("data use", "release", "retention", "attribution"):
        assert word in org
    assert "](data-and-consent.md)" in org


def test_other_roles_may_have_several_people_and_one_person_may_hold_several_roles():
    body = text()
    assert "Every other role may have several people" in body
    assert "One person may hold several roles" in body


def test_it_is_planning_guidance_read_by_no_tool():
    assert re.search(r"(?i)no page, rule or tool reads a role", text())
    for path in (ROOT / "src").rglob("*.py"):
        source = path.read_text(encoding="utf-8").lower()
        named = [
            r
            for r in ("participant liaison", "setup person", "event coordinator", "note-taker")
            if r in source
        ]
        assert not named, (path, named)


def test_caps_are_upper_bounds_and_the_word_authority_is_not_used():
    body = text().lower()
    assert "upper bounds" in body and "never targets" in body
    assert "authority" not in body


def test_the_page_is_in_the_nav_and_linked_from_planning():
    assert re.search(
        r"(?m)^\s+- Roles: roles\.md\s*$", (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    )
    assert "](roles.md)" in (ROOT / "docs" / "planning.md").read_text(encoding="utf-8")


def test_roles_to_activities_covers_each_activity_under_exactly_one_role():
    table = rows(section("Activities"))
    assert [r[0] for r in table] == ROLES
    listed = [a.strip() for r in table for a in r[1].split(";")]
    assert sorted(listed) == sorted(ACTIVITIES)


def test_activities_to_stages_has_an_entry_in_each_of_the_seven_stages():
    block = section("Activities by stage")
    header = [
        c.strip()
        for c in next(ln for ln in block.splitlines() if ln.startswith("|")).strip("|").split("|")
    ]
    assert header == ["Activity", *STAGES]
    table = rows(block)
    assert [r[0] for r in table] == ACTIVITIES
    for r in table:
        assert len(r) == 8 and all(r[1:]), r[0]
        assert any(c != "-" for c in r[1:]), f"{r[0]} does nothing in any stage"
