"""migrate-stakeholder: an old-shape vault becomes a new-shape vault, and nothing else changes."""

import json

import pytest
from opsutil import fm

import scat_tools
from scat_tools.checks import check_vault
from scat_tools.cli import main as scat_main
from scat_tools.vault import read_vault

OLD_TOML = (
    'attribution = "disallowed"\r\nstakeholder_group_cap = 3  # at most three\r\n\r\n# end\r\n'
)
OLD_INDEX = (
    'filters:\n  and:\n    - note.type == "group"\nviews:\n  - type: table\n    name: Groups\n'
)

FILES = {
    "scat.toml": OLD_TOML,
    "index/group.base": OLD_INDEX,
    "group/borrowers.md": fm(
        "group",
        "Borrowers",
        extra='description: "Who borrows."\n',
        body="\nA group of borrowers.\r\n",
    ),
    "group/funders.md": fm("'group'", "Funders", extra='description: "Who funds."\n').replace(
        "type: 'group'", "type: 'group'"
    ),
    "concern/access.md": fm("concern", "Access", extra='description: "Reach."\n'),
    "narrative/a-day.md": fm(
        "narrative",
        "A day",
        extra="kind: scenario\nclaim_type: actual\n",
        body="\nSee [[borrowers]] and the group at [[funders]].\n",
    ),
}


def write(root, files):
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
    return root


def snapshot(root):
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def test_the_old_shape_is_refused_by_check_with_the_migration_as_the_fix(tmp_path):
    root = write(tmp_path, FILES)
    report = check_vault(read_vault(root))
    old = [p for p in report.problems if p.rule == "SCAT-OLD-SHAPE"]
    assert len(old) == 1
    assert "`scat migrate-stakeholder`" in old[0].fix


def test_the_migration_changes_the_four_things_and_no_other_byte(tmp_path):
    root = write(tmp_path, FILES)
    before = snapshot(root)
    result = scat_tools.migrate_stakeholder(root=root)
    assert result.ok
    after = snapshot(root)
    expect = {
        "scat.toml": b'attribution = "disallowed"\r\n\r\n# end\r\n\r\n[caps]\r\nstakeholder = 3  # at most three\r\n',
        "index/stakeholder.base": OLD_INDEX.replace('"group"', '"stakeholder"')
        .replace("Groups", "Stakeholders")
        .encode(),
        "stakeholder/borrowers.md": before["group/borrowers.md"].replace(
            b"type: group", b"type: stakeholder"
        ),
        "stakeholder/funders.md": before["group/funders.md"].replace(
            b"type: 'group'", b"type: 'stakeholder'"
        ),
    }
    moved = {"index/group.base", "group/borrowers.md", "group/funders.md"}
    assert set(after) == (set(before) - moved) | set(expect)
    for rel, data in expect.items():
        assert after[rel] == data, rel
    for rel in set(before) - moved - {"scat.toml"}:
        assert after[rel] == before[rel], rel  # links, statuses, bodies: untouched


def test_the_migrated_vault_has_no_error_the_old_one_lacked(tmp_path):
    root = write(tmp_path, FILES)
    scat_tools.migrate_stakeholder(root=root)
    report = check_vault(read_vault(root))
    assert not [p for p in report.problems if p.severity == "error"], report.render()


def test_a_second_run_says_unchanged_and_writes_nothing(tmp_path):
    root = write(tmp_path, FILES)
    scat_tools.migrate_stakeholder(root=root)
    before = snapshot(root)
    again = scat_tools.migrate_stakeholder(root=root)
    assert again.ok and not again.changed
    assert again.unchanged == ("stakeholder", "index/stakeholder.base", "scat.toml")
    assert "unchanged scat.toml" in str(again)
    assert snapshot(root) == before


def test_plan_writes_nothing_and_says_what_it_would_do(tmp_path):
    root = write(tmp_path, FILES)
    before = snapshot(root)
    result = scat_tools.migrate_stakeholder(plan=True, root=root)
    assert result.ok and not result.changed
    text = str(result)
    assert "rename the folder `group/` to `stakeholder/`" in text
    assert "2 page(s)" in text and "`[caps]`" in text
    assert snapshot(root) == before


@pytest.mark.parametrize(
    "extra",
    [{"stakeholder/x.md": fm("stakeholder", "X")}],
)
def test_both_folders_refuse_and_write_nothing(tmp_path, extra):
    root = write(tmp_path, FILES | extra)
    before = snapshot(root)
    result = scat_tools.migrate_stakeholder(root=root)
    assert not result.ok
    assert "both folders exist" in str(result)
    assert snapshot(root) == before


def test_both_cap_places_refuse_and_write_nothing(tmp_path):
    toml = "stakeholder_group_cap = 3\n\n[caps]\nstakeholder = 4\n"
    root = write(tmp_path, FILES | {"scat.toml": toml})
    before = snapshot(root)
    result = scat_tools.migrate_stakeholder(root=root)
    assert not result.ok and snapshot(root) == before


def test_an_existing_caps_table_receives_the_entry(tmp_path):
    toml = "stakeholder_group_cap = 3\nlink_suggestions = true\n\n[caps]\nconcern = 9\n"
    root = write(tmp_path, {"scat.toml": toml})
    scat_tools.migrate_stakeholder(root=root)
    text = (root / "scat.toml").read_text()
    assert text == "link_suggestions = true\n\n[caps]\nstakeholder = 3\nconcern = 9\n"


def test_the_command_runs_from_the_cli_and_reports_json(tmp_path, capsys):
    root = write(tmp_path, FILES)
    assert scat_main(["migrate-stakeholder", "--plan", "--root", str(root)]) == 0
    assert (root / "group").is_dir()
    capsys.readouterr()
    assert scat_main(["migrate-stakeholder", "--json", "--root", str(root)]) == 0
    doc = json.loads(capsys.readouterr().out)
    assert doc["operation"] == "migrate-stakeholder" and doc["ok"] is True
    assert "scat.toml" in doc["changed"] and "stakeholder/borrowers.md" in doc["changed"]
    assert (root / "stakeholder").is_dir() and not (root / "group").exists()


def test_a_caps_header_on_the_last_line_receives_the_entry_on_its_own_line(tmp_path):
    root = write(tmp_path, {"scat.toml": "stakeholder_group_cap = 3\n[caps]"})
    scat_tools.migrate_stakeholder(root=root)
    assert (root / "scat.toml").read_text() == "[caps]\nstakeholder = 3\n"


def test_a_cap_key_inside_another_table_is_not_the_old_cap(tmp_path):
    root = write(tmp_path, {"scat.toml": "[other]\nstakeholder_group_cap = 3\n"})
    before = snapshot(root)
    result = scat_tools.migrate_stakeholder(root=root)
    assert result.ok and snapshot(root) == before
