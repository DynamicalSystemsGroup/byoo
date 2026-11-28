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
