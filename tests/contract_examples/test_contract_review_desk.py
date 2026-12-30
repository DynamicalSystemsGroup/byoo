"""The review desk played against today's contracts: F1, F2, Q8 and Q9.

Each test pins what the contract does today. A change to the contract that a row recommends turns its test red.
"""

from __future__ import annotations

import dataclasses

import pytest
from functional import base as ex
from functional.base import Pos
from logical import declarations, listing
from logical.declarations import Condition

from contract_examples.review_desk import (
    GUIDANCE,
    Desk,
    desk,
    reasons,
    refusals,
    warnings,
)

REPORT = ("accept", "accept")
OUTSTANDING = {("m1", "reports"): ("accept", None)}
SPLIT = {("m1", "reports"): ("accept", "reject")}
SETTLED = {("m1", "reports"): REPORT}
UNDETERMINED = (("state check", ("cannot be determined",), ("reports_settled",)),)


def test_the_desk_fills_roles_metric_and_ledger_and_plays_a_move_through():
    d = Desk(OUTSTANDING)
    assert d.decl.roles and d.decl.metric and d.decl.ledger
    moved = d.resolve("rae", "report", reports=REPORT)
    assert not refusals(moved) and moved["actuate.move_result"].kind == "applied"
    assert moved["actuate.move_result"].written
    assert d.world.values()[("m1", "reports")] == REPORT
    assessed = d.resolve("ed", "a_y", case=None)["decide.decision"]
    assert assessed.metrics.values == (0.0,)
    kinds = [z.env.kind for z in d.log.stores["desk log"]]
    assert kinds == ["decision", "decision"]
    d.resolve("ed", "decide")
    assert d.x["held"].sigma["m1"] == Pos("decided", status="closed")
    assert d.log.stores["desk log"][-1].env.kind == "stage entered"
    log = d.log.stores["desk log"]
    for case in {z.env.case for z in log}:  # the pipeline links each case's entries (C-B3.8)
        mine = [z for z in log if z.env.case == case]
        assert ex.check_chain(mine, mine[-1].env.hash) == ex.Chain(True, None, True)
    assert any(z.env.predecessor for z in log)


# F1: a guard may be undetermined.


def test_f1_a_must_guard_that_cannot_be_determined_refuses_and_is_not_a_false_guard():
    undetermined = refusals(Desk(OUTSTANDING).resolve("ed", "decide"))
    assert undetermined == UNDETERMINED
    assert refusals(Desk(SPLIT).resolve("ed", "decide")) == (
        ("state check", ("not admissible",), ("reports_settled",)),
    )
    assert not refusals(Desk(SETTLED).resolve("ed", "decide"))


def test_f1_a_should_guard_that_cannot_be_determined_warns_in_its_own_kind_and_is_permissible():
    for state in (OUTSTANDING, {}):  # a report outstanding, and reports never read
        v = Desk(state).resolve("ed", "advise")
        assert not refusals(v) and warnings(v) == (("cannot be determined", "reports_settled"),)
    assert warnings(Desk(SPLIT).resolve("ed", "advise")) == (("not met", "reports_settled"),)
    assert warnings(Desk(SETTLED).resolve("ed", "advise")) == ()


def test_f1_an_undetermined_guard_moves_nothing_and_writes_nothing():
    d = Desk(OUTSTANDING)
    d.resolve("ed", "decide")
    assert d.x["held"].sigma["m1"] == Pos("review")
    assert d.world.values() == OUTSTANDING


# F2: a grant names a stage, so permission reads the state.


def test_f2_the_same_referee_is_admitted_at_review_and_refused_by_the_role_at_revision():
    at_review = Desk(OUTSTANDING, stage="review").resolve("rae", "report", reports=REPORT)
    assert not refusals(at_review)
    at_revision = Desk(OUTSTANDING, stage="revision").resolve("rae", "report", reports=REPORT)
    assert refusals(at_revision) == (("role check", ("not permissible to the role",), ("report",)),)


def test_f2_the_action_is_afforded_at_both_stages_so_only_the_grant_reads_the_stage():
    report = desk().action("report")
    assert report.afforded_at(Pos("review")) and report.afforded_at(Pos("revision"))
    stages = {s for r, a, s in desk().roles.grants if (r, a) == ("referee", "report")}
    assert stages == {"review"}
    assert desk().roles.mu == {
        "authors": {"author"},
        "referees": {"referee"},
        "editors": {"editor"},
    }


# Q8: why a condition is undetermined, played as a guard condition.


def test_q8_a_guard_says_why_it_is_undetermined_and_two_reasons_give_two_refusals_each_naming_its_reason():
    outstanding = Desk(OUTSTANDING).resolve("ed", "decide")
    unread = Desk({}).resolve("ed", "decide")
    assert refusals(outstanding) == refusals(unread) == UNDETERMINED
    assert reasons(outstanding) == {"reports_settled": "a report is outstanding"}
    assert reasons(unread) == {"reports_settled": "the reports have not been read"}
    assert [f.name for f in dataclasses.fields(Condition)] == [
        "name",
        "fn",
        "reads",
        "y",
        "forecast",
        "over",
        "posterior",
    ]
    names = {f.name for f in dataclasses.fields(declarations.GameDeclaration)}
    assert not {n for n in names if "coupl" in n.lower()}
    assert not [n for n in dir(declarations) if "coupl" in n.lower()]


# Q9: what keys a playbook, attempted with guidance held in this module.


def test_q9_the_specification_has_no_place_to_declare_guidance_and_the_listing_carries_none():
    with pytest.raises(TypeError):
        dataclasses.replace(desk(), playbooks=GUIDANCE)  # type: ignore[call-arg]
    names = {f.name for f in dataclasses.fields(declarations.GameDeclaration)}
    assert not {n for n in names if n.lower().startswith(("playbook", "guidance", "advice"))}
    assert not [n for n in dir(declarations) if n.lower().startswith(("playbook", "guidance"))]
    d = Desk(OUTSTANDING)
    rows = listing.evaluate(d.binding, d.x, "tok-rae").rows
    assert rows and not {f.name for f in dataclasses.fields(rows[0])} & {"guidance", "playbook"}
    assert GUIDANCE[("referee", "review")]  # held here, keyed by role and stage, read by nothing
