"""The node field `broader` and its one rule, SCAT-BROADER; a cap counts top-level nodes only."""

import pytest
from helpers import doc, report_of, rules_of

STAFF = "stakeholder/staff.md"


def staff(broader: str) -> dict[str, str]:
    return {STAFF: doc("stakeholder", "Staff", extra=f"broader: {broader}")}


def test__scat_broader__a_node_under_a_node_of_its_type_gives_nothing(make_vault):
    assert report_of(make_vault, staff('"[[borrowers]]"')).problems == ()


def test__scat_broader__a_vault_with_none_gives_nothing(make_vault):
    assert "SCAT-BROADER" not in rules_of(report_of(make_vault))


@pytest.mark.parametrize(
    "value,what",
    [
        ('"[[ghost]]"', "`[[ghost]]` reaches no page"),
        (
            '"[[safe-handling]]"',
            "reaches a page that is not a stakeholder page (its type is concern)",
        ),
        ('"[[staff]]"', "the page names itself"),
        ("borrowers", "`borrowers` is not a link"),
        ('["[[borrowers]]"]', "is not one link in text"),
    ],
)
def test__scat_broader__a_bad_value_is_one_error(make_vault, value, what):
    problems = [p for p in report_of(make_vault, staff(value)).problems if p.rule == "SCAT-BROADER"]
    assert len(problems) == 1 and problems[0].severity == "error" and what in problems[0].what


def test__scat_broader__a_loop_is_an_error_on_each_page_of_it_and_not_on_a_page_leading_in(
    make_vault,
):
    files = {
        STAFF: doc("stakeholder", "Staff", extra='broader: "[[borrowers]]"'),
        "stakeholder/borrowers.md": doc("stakeholder", "Borrowers", extra='broader: "[[staff]]"'),
        "stakeholder/night-staff.md": doc(
            "stakeholder", "Night staff", extra='broader: "[[staff]]"'
        ),
    }
    found = {p.file for p in report_of(make_vault, files).problems if p.rule == "SCAT-BROADER"}
    assert found == {STAFF, "stakeholder/borrowers.md"}


def test__scat_cap__counts_top_level_nodes_only(make_vault):
    extra = {
        f"stakeholder/s{i}.md": doc("stakeholder", f"S{i}", extra='broader: "[[staff]]"')
        for i in range(4)
    }
    assert "SCAT-CAP" not in rules_of(report_of(make_vault, extra))  # 2 top-level, cap 3
    over = {f"stakeholder/t{i}.md": doc("stakeholder", f"T{i}") for i in range(2)}
    report = report_of(make_vault, over)  # 4 top-level, cap 3
    assert "SCAT-CAP" in rules_of(report)
