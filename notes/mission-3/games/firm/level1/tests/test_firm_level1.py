"""WP40-G4.1: the firm at level 1, a bare game on the base alone; each test is named by what it shows.

The first three are R-4's core at level 1: an assignment admitted, one refused for qualifications, one for capacity.
"""

from dataclasses import replace

import firm
import pytest


@pytest.fixture
def play():
    return firm.rig()


def test_an_assignment_within_qualifications_and_capacity_is_admitted(play):
    assert play("tok-ann", "assign", "w1", assignee="ben") == "admitted and applied; w1 is with ben"


def test_an_assignment_past_the_assignees_qualifications_is_refused(play):
    said = play("tok-ann", "assign", "w2", assignee="ben")  # ben holds drafting only
    assert said == "refused (not admissible: qualified); w2 is unassigned"


def test_an_assignment_past_the_assignees_free_capacity_is_refused(play):
    play("tok-ann", "assign", "w1", assignee="ben")  # 12 of ben's 30 hours
    said = play("tok-ann", "assign", "w3", assignee="ben")  # 25 more
    assert said == "refused (not admissible: has_capacity); w3 is unassigned"


def test_completing_an_item_frees_its_hours(play):
    play("tok-ann", "assign", "w1", assignee="ben")
    assert play("tok-ben", "complete", "w1") == "admitted and applied; w1 is done"
    assert play("tok-ann", "assign", "w3", assignee="ben") == "admitted and applied; w3 is with ben"


def test_an_item_with_someone_or_done_cannot_be_assigned_again(play):
    play("tok-ann", "assign", "w2", assignee="cal")
    said = play("tok-ann", "assign", "w2", assignee="ann")
    assert said == "refused (not afforded: assign); w2 is with cal"
    play("tok-cal", "complete", "w2")
    assert play("tok-ann", "assign", "w2", assignee="ann").startswith("refused (not afforded")


def test_at_level_1_anyone_may_assign_partners_only_is_level_2s(play):
    assert play("tok-ben", "assign", "w1", assignee="ben") == "admitted and applied; w1 is with ben"


@pytest.mark.parametrize(
    "card, action, item, params, kind",
    [
        ("tok-ann", "assign", "w1", {"assignee": "dee"}, "malformed draft"),  # not on the roster
        ("tok-ann", "assign", "w1", {"assignee": 3}, "malformed draft"),
        ("tok-ann", "assign", "w1", {}, "malformed draft"),  # no assignee given
        ("tok-ann", "assign", "w1", {"assignee": "ben", "rate": 200}, "malformed draft"),
        ("tok-ann", "bill", "w1", {}, "undeclared action"),
        ("tok-ann", "assign", "w9", {"assignee": "ben"}, "case not held"),
        ("tok-ann", "assign", ["w1"], {"assignee": "ben"}, "malformed draft"),  # a case, not a name
        ("tok-ann", "complete", "w1", {}, "not afforded"),  # never assigned
        ("tok-zed", "assign", "w1", {"assignee": "ben"}, "card not known"),
    ],
)
def test_a_bad_request_is_refused_never_a_crash(play, card, action, item, params, kind):
    assert play(card, action, item, **params).startswith(f"refused ({kind}")


def test_the_line_says_how_the_move_ended_and_with_no_result_the_decision_alone(monkeypatch):
    assign = ("tok-ann", "assign", "w1")
    assert firm.rig()(*assign, assignee="ben") == "admitted and applied; w1 is with ben"

    class NoResult(firm.Evaluator):  # a base that reports no move result yet
        def resolve(self, state, inputs):
            state, seen = super().resolve(state, inputs)
            reply = replace(seen["reply.result"], move_result=None)
            return state, {**seen, "actuate.move_result": None, "reply.result": reply}

    monkeypatch.setattr(firm, "Evaluator", NoResult)
    assert firm.rig()(*assign, assignee="ben") == "admitted; w1 is with ben"


def test_a_refusal_with_no_reason_says_refused_not_a_crash(monkeypatch):
    unsure = {"actor": None, "verdict": firm.base.SKIPPED}
    monkeypatch.setattr(firm, "identify", lambda request: unsure)
    assert firm.rig()("tok-ann", "assign", "w1", assignee="ben") == "refused; w1 is unassigned"


def test_an_item_given_as_a_list_is_refused_with_no_stage_to_show(play):
    assert play("tok-ann", None, "w1") == "refused (malformed draft); w1 is unassigned"
    assert play("tok-ann", "assign", ["w1"], assignee="ben") == "refused (malformed draft: assign)"


def test_the_one_command_prints_the_core(capsys):
    firm.main()
    out = capsys.readouterr().out
    assert "ann assigns w1 to ben: admitted and applied; w1 is with ben" in out
    assert "ann assigns w2 to ben: refused (not admissible: qualified)" in out
    assert "ann assigns w3 to ben: refused (not admissible: has_capacity)" in out
