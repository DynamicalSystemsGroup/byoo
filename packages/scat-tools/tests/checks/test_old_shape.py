"""SCAT-OLD-SHAPE: a vault that still names the S layer `group` is refused, and the fix is the migration. Test names
carry the rule id."""

import pytest
from helpers import report_of, rules_of

from scat_tools.fix import Command


@pytest.mark.parametrize(
    "files, found",
    [
        ({"index/group.base": "filters:\n"}, "the index file `index/group.base`"),
        (
            {"scat.toml": 'attribution = "disallowed"\nstakeholder_group_cap = 3\n'},
            "the key `stakeholder_group_cap` in scat.toml",
        ),
    ],
)
def test__scat_old_shape__each_old_thing_is_refused_with_the_migration(make_vault, files, found):
    report = report_of(make_vault, files)
    (p,) = [p for p in report.problems if p.rule == "SCAT-OLD-SHAPE"]
    assert found in p.what
    assert p.fix == (
        "Fix: run `scat migrate-stakeholder` (REPL: `scat_tools.migrate_stakeholder()`) once; it renames the "
        "folder, the page types, the index file and the cap, and nothing else"
    )
    (option,) = p.fix_data.options
    assert option.command == Command(("migrate-stakeholder",), "scat_tools.migrate_stakeholder()")


def test__scat_old_shape__the_new_shape_is_not_reported(make_vault):
    assert "SCAT-OLD-SHAPE" not in rules_of(report_of(make_vault))


def test__scat_old_shape__a_narrative_with_the_old_key_timeframe_is_flagged(make_vault):
    page = (
        '---\ntype: narrative\nstatus: draft\ntitle: "Desk"\ntimeframe: past\n---\n'
        "A short account.\n"
    )
    report = report_of(make_vault, {"narrative/desk.md": page})
    (p,) = [p for p in report.problems if p.rule == "SCAT-OLD-SHAPE"]
    assert (
        p.severity == "error" and p.file == "narrative/desk.md" and p.where == "field `timeframe`"
    )
    assert "`claim_type`" in p.what
    texts = [o.text for o in p.fix_data.options]
    assert [t.rsplit("`", 2)[1] for t in texts] == ["actual", "hypothetical", "unclassified"]
    for o in p.fix_data.options:
        assert [e.action for e in o.edits] == ["set-field", "delete-field"]


def test__scat_old_shape__a_narrative_with_claim_type_is_not_flagged(make_vault):
    page = (
        '---\ntype: narrative\nstatus: draft\ntitle: "Desk"\nclaim_type: actual\n---\n'
        "A short account.\n"
    )
    report = report_of(make_vault, {"narrative/desk.md": page})
    assert "SCAT-OLD-SHAPE" not in rules_of(report)


def test__scat_old_shape__the_timeframe_fix_head_reads_like_the_others(make_vault):
    page = '---\ntype: narrative\nstatus: draft\ntitle: "Desk"\ntimeframe: past\n---\nAn account.\n'
    report = report_of(make_vault, {"narrative/desk.md": page})
    (p,) = [p for p in report.problems if p.rule == "SCAT-OLD-SHAPE"]
    assert p.fix_data.head is None  # the default head, as every other rule has
