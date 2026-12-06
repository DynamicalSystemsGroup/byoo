"""WP43: one rule for each condition. A rule whose severity follows status has one id; four rules are cut; a cap is
a warning for every layer. The greps read the code, the contracts, the docs and the assistant's text."""

import re
from pathlib import Path

import pytest

import scat_tools
from scat_tools.checks import SEVERITY
from scat_tools.checks.problem import BY_STATUS

ROOT = Path(__file__).parents[1]
SOURCES = [
    *sorted((ROOT / "src").rglob("*.py")),
    *sorted((ROOT / "src").rglob("*.md")),
    *sorted((ROOT / "contracts").rglob("*")),
    *sorted((ROOT / "docs").rglob("*.md")),
    *sorted((ROOT / "skills").rglob("*.md")),
    ROOT / "glossary.yml",
]
SOURCES = [p for p in SOURCES if p.is_file() and "examples" not in p.parts]
TWIN = re.compile(r"SCAT-(DRAFT|DONE)-(?!REFUSED)|SCAT-\*-")
CUT = re.compile(r"TABLE-SECOND|TABLE-DUPLICATE|SCAT-MENTION|SUGGEST-CONFIG|link_suggestions")
MERGED = (
    "SCAT-FIELD",
    "SCAT-ATTR",
    "SCAT-TABLE-HEADER",
    "SCAT-TABLE-ROW",
    "SCAT-TABLE-TYPE",
    "SCAT-TABLE-LAYERS",
    "SCAT-END-NOLINK",
    "SCAT-END-NOPAGE",
    "SCAT-END-NOTNODE",
    "SCAT-LINK-NOTINTABLE",
    "SCAT-STATEMENT",  # new with the statements: one id from the start, its severity follows status
)


def hits(pattern):
    return [
        f"{p.relative_to(ROOT)}:{n}"
        for p in SOURCES
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1)
        if pattern.search(line)
    ]


def test__r1__no_rule_id_starts_draft_or_done_but_the_refusal():
    assert hits(TWIN) == []
    assert not [r for r in SEVERITY if TWIN.match(r)]


def test__r3__the_cut_rules_exist_nowhere_in_the_code_the_contracts_or_the_docs():
    assert hits(CUT) == []


def test__r2__each_merged_id_is_one_condition_whose_severity_follows_status():
    assert {r for r, v in SEVERITY.items() if v == BY_STATUS} == set(MERGED)


@pytest.mark.parametrize("status", ["stub", "draft", "done"])
def test__r3__a_scat_toml_with_link_suggestions_is_not_an_error(tmp_path, status):
    (tmp_path / "scat.toml").write_text(
        'attribution = "disallowed"\nlink_suggestions = true\n\n[caps]\nstakeholder = 6\n'
    )
    (tmp_path / "concern").mkdir()
    (tmp_path / "concern" / "c.md").write_text(
        f'---\ntype: concern\nstatus: {status}\ntitle: "C"\ndescription: "D"\n---\nA safe word.\n'
    )
    assert scat_tools.check(root=tmp_path).problems == ()
