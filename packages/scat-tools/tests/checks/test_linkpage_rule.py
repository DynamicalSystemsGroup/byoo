"""WP44-G7, R8, R9: the link page and its one rule, SCAT-LINKPAGE. A link page is optional and never required."""

import itertools

import pytest
from helpers import DESK, base, report_of, rules_of

import scat_tools

LINK = "link/desk-day-staff.md"


@pytest.fixture
def make_vault(tmp_path):
    counter = itertools.count()

    def make(files):
        root = tmp_path / f"vault{next(counter)}"
        for rel, content in files.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content.encode("utf-8"))
        return root

    return make


def page(narrative='"[[desk-day]]"', node='"[[staff]]"', body="\nNotes here.\n") -> str:
    lines = ["---", "type: link"]
    if narrative is not None:
        lines.append(f"narrative: {narrative}")
    if node is not None:
        lines.append(f"node: {node}")
    return "\n".join(lines) + "\n---\n" + body


def test__scat_linkpage__a_good_link_page_gives_nothing(make_vault):
    assert report_of(make_vault, {LINK: page()}).problems == ()


def test__scat_linkpage__a_vault_with_none_gives_nothing_for_any_page(make_vault):
    report = report_of(make_vault)
    assert "SCAT-LINKPAGE" not in rules_of(report) and not report.problems


def test__scat_linkpage__an_empty_body_and_no_status_are_fine(make_vault):
    assert report_of(make_vault, {LINK: page(body="")}).problems == ()


@pytest.mark.parametrize(
    "kwargs,what",
    [
        ({"narrative": None}, "missing"),
        ({"node": None}, "missing"),
        ({"narrative": '"[[ghost]]"'}, "`[[ghost]]` reaches no page"),
        ({"narrative": '"[[staff]]"'}, "`[[staff]]` reaches a page that is not a narrative page"),
        ({"node": '"[[desk-day]]"'}, "`[[desk-day]]` reaches a page that is not a node page"),
        ({"node": "staff"}, "`staff` is not a link"),
    ],
)
def test__scat_linkpage__a_field_that_is_no_good_link_is_an_error(make_vault, kwargs, what):
    report = report_of(make_vault, {LINK: page(**kwargs)})
    (p,) = report.problems
    assert (p.rule, p.severity, p.file) == ("SCAT-LINKPAGE", "error", LINK)
    assert p.what.startswith(what)
    assert [o.kind for o in p.fix_data.options] == ["manual", "exact"]


def test__scat_linkpage__a_node_no_row_ends_at_is_an_error(make_vault):
    report = report_of(make_vault, {LINK: page(node='"[[briefing]]"')})
    (p,) = report.problems
    assert p.rule == "SCAT-LINKPAGE" and p.where == "field `node`"
    assert p.what == "`[[briefing]]` is not an end of a row of `[[desk-day]]`"


def test__scat_linkpage__the_delete_option_removes_the_file(make_vault):
    report = report_of(make_vault, {LINK: page(node='"[[briefing]]"')})
    (p,) = report.problems
    assert p.fix_data.options[1].edits[0].action == "delete-file"


def test__scat_linkpage__a_narrative_and_a_node_without_one_get_no_message(make_vault):
    files = base()
    assert DESK in files
    assert "SCAT-LINKPAGE" not in rules_of(report_of(make_vault, files))


def test__scat_linkpage__scat_check_runs_on_it(make_vault):
    root = make_vault({**base(), LINK: page(node='"[[briefing]]"')})
    assert not scat_tools.check(LINK, root=root).ok
