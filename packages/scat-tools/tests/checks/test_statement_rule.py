"""The rules of a narrative's `Statements` section: SCAT-STATEMENT and SCAT-NARRATIVE-PARTS.

SCAT-STATEMENT follows status: one seed set, run at `stub` and `draft` (a warning) and at `done` (an error). The
section's heading is on line 12 and its item n on line 13 + n (a note line under an item counts as a line). Test
names carry the rule id (see test_coverage).
"""

import pytest
from helpers import DESK, choose, msg, narrative, pair, report_of, rules_of, seeded

from scat_tools.graph import load

STATUSES = pytest.mark.parametrize("status", ["stub", "draft", "done"])
VERBS = (
    "`holds`, `is addressed by`, `is provided by`, `threatens`, `is raised by`, `is undermined by`, "
    "`reinforces`, `pulls against`"
)
FIX = (
    "Fix: "
    f"write the item as a path: page links with an edge type's verb between each pair ({VERBS}), each link a node "
    "page, each hop between the node types its verb joins; the nodes and the verbs are the coder's"
)
# one connected part that names every node the account links: no message
GOOD = (
    "- [[staff]] holds [[safe-handling]] reinforces [[quick-checkout]] is addressed by [[self-checkout]]",
    "  Said at the desk.",
    "- [[borrowers]] holds [[quick-checkout]]",
)


def stated(status, *items):
    return {DESK: narrative(status=status, section="## Statements\n\n" + "\n".join(items) + "\n")}


def one(make_vault, status, item, what):
    """`item` after the good statements, on line 17: exactly one message, the rule's, with its fix."""
    return seeded(
        make_vault,
        stated(status, *GOOD, item),
        msg(pair("STATEMENT", status, f"{DESK}:17:1 statement: {what}"), FIX),
    )


@STATUSES
def test__scat_statement__paths_of_one_to_three_hops_give_nothing_and_tell_their_edges(
    make_vault, status, tmp_path
):
    report = seeded(make_vault, stated(status, *GOOD))
    assert report.problems == ()
    desk = next(n for n in load(tmp_path).narratives if n.name == "desk-day")
    assert [(s.nodes, s.types, s.note) for s in desk.statements] == [
        (
            ("staff", "safe-handling", "quick-checkout", "self-checkout"),
            ("holds", "reinforces", "addressed-by"),
            "Said at the desk.",
        ),
        (("borrowers", "quick-checkout"), ("holds",), ""),
    ]
    assert {(k.type, k.from_node, k.to_node) for k in desk.edges} == {
        ("holds", "staff", "safe-handling"),
        ("reinforces", "quick-checkout", "safe-handling"),  # no direction: the ends in name order
        ("addressed-by", "quick-checkout", "self-checkout"),
        ("holds", "borrowers", "quick-checkout"),
    }


@STATUSES
def test__scat_statement__an_item_with_one_link(make_vault, status):
    one(
        make_vault,
        status,
        "- [[borrowers]]",
        "a statement names at least two nodes, with an edge type's verb between them",
    )


@STATUSES
def test__scat_statement__words_before_the_first_link(make_vault, status):
    one(
        make_vault,
        status,
        "- So [[borrowers]] holds [[quick-checkout]]",
        "a statement begins and ends with a page link; put a note on an indented line under it",
    )


@STATUSES
def test__scat_statement__a_verb_that_is_no_edge_type(make_vault, status):
    one(
        make_vault,
        status,
        "- [[borrowers]] owns [[quick-checkout]]",
        "`owns` (between `borrowers` and `quick-checkout`) is not an edge type; the edge types read "
        + VERBS,
    )


@STATUSES
def test__scat_statement__a_link_that_is_no_node_page(make_vault, status):
    one(
        make_vault,
        status,
        "- [[borrowers]] holds [[kiosk-pitch]]",
        "`kiosk-pitch` is not a node page",
    )


@STATUSES
def test__scat_statement__a_hop_the_wrong_way_round(make_vault, status):
    one(
        make_vault,
        status,
        "- [[quick-checkout]] holds [[borrowers]]",
        "`quick-checkout` holds `borrowers` joins a concern to a stakeholder; `holds` joins a stakeholder "
        "to a concern",
    )


@STATUSES
def test__scat_statement__a_hop_that_skips_a_layer_names_the_hidden_layer(make_vault, status):
    report = report_of(make_vault, stated(status, *GOOD, "- [[borrowers]] holds [[self-checkout]]"))
    (p,) = report.problems
    assert (p.rule, p.line, p.severity) == (
        "SCAT-STATEMENT",
        17,
        "error" if status == "done" else "warning",
    )
    assert "a layer jump. No hop skips a layer; name the hidden concern between them." in p.what


@STATUSES
def test__scat_statement__a_hop_from_a_page_to_itself(make_vault, status):
    one(
        make_vault,
        status,
        "- [[quick-checkout]] reinforces [[quick-checkout]]",
        "`quick-checkout` reinforces `quick-checkout`: a hop joins two different pages",
    )


@STATUSES
def test__scat_statement__one_pair_told_in_favour_and_against(make_vault, status):
    one(
        make_vault,
        status,
        "- [[safe-handling]] reinforces [[quick-checkout]] pulls against [[safe-handling]]",
        "the statement tells `quick-checkout` and `safe-handling` both in favour and against; a statement has "
        "one reading: write the two as two statements",
    )


@STATUSES
def test__scat_statement__a_line_that_is_no_statement_tells_no_edge(make_vault, status, tmp_path):
    report_of(make_vault, stated(status, *GOOD, "- [[staff]] owns [[quick-checkout]]"))
    desk = next(n for n in load(tmp_path).narratives if n.name == "desk-day")
    assert len(desk.statements) == 2 and len(desk.statement_problems) == 1
    assert not [k for k in desk.edges if (k.from_node, k.to_node) == ("staff", "quick-checkout")]


def test__scat_statement__a_narrative_with_a_table_and_no_section_gives_nothing(make_vault):
    report = report_of(make_vault)
    assert not {"SCAT-STATEMENT", "SCAT-NARRATIVE-PARTS"} & set(rules_of(report))


# SCAT-NARRATIVE-PARTS

PARTS_FIX = choose(
    "write the statement that joins them, if the account relates a node of one part to a node of another (often "
    "two concerns or two affordances that reinforce or pull against each other)",
    "or leave the page as it is: a narrative need not be connected, and this warning does not block; nothing to "
    "change",
)


@STATUSES
def test__scat_narrative_parts__two_parts_no_hop_joins_is_one_warning_at_every_status(
    make_vault, status
):
    seeded(
        make_vault,
        stated(
            status,
            "- [[staff]] holds [[safe-handling]]",
            "- [[borrowers]] holds [[quick-checkout]] is addressed by [[self-checkout]]",
        ),
        msg(
            f"warning [SCAT-NARRATIVE-PARTS] {DESK}:15:1 statements: the statements make 2 parts that no hop "
            "joins: statement 1 (`staff`, `safe-handling`); statement 2 (`borrowers`, `quick-checkout`, "
            "`self-checkout`)",
            *PARTS_FIX,
        ),
    )


def test__scat_narrative_parts__a_hop_within_a_layer_joins_two_parts(make_vault):
    report = report_of(
        make_vault,
        stated(
            "done",
            "- [[staff]] holds [[safe-handling]]",
            "- [[borrowers]] holds [[quick-checkout]] is addressed by [[self-checkout]]",
            "- [[safe-handling]] pulls against [[quick-checkout]]",
        ),
    )
    assert report.problems == ()


def test__scat_narrative_parts__one_statement_is_one_part(make_vault):
    files = {
        DESK: narrative(
            account="The [[borrowers]] wanted [[quick-checkout|a quick checkout]].\n",
            section="## Statements\n\n- [[borrowers]] holds [[quick-checkout]]\n",
        )
    }
    assert report_of(make_vault, files).problems == ()
