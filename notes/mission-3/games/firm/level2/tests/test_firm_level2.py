"""WP40-G4.2: the firm at level 2; each test is named by what it shows. The first four are R-4's core.

The two ``gap`` tests show what C-P2.6 lets a guard say (the actor's subject) and ``spec/`` cannot yet (base defect
18): each turns by adding one guard."""

import firm
import firm2
import pytest
from firm2 import ROSTER


@pytest.fixture
def f():
    """The firm with level 1's work list opened in the practice records by a partner."""
    f = firm2.Firm()
    for case, params in firm2.OPENINGS.items():
        assert f.play("ann", "open_item", case, **params) == "admitted and applied"
    return f


def test_a_partner_assigns_within_qualifications_and_capacity_and_the_records_commit_it(f):
    assert f.play("ann", "assign", "w1", assignee="ben") == "admitted and applied"
    assert f.stage("w1") == "assigned" and f.records.values()[("w1", "assignee")] == "ben"
    assert f.free("ben") == 18.0


def test_an_assignment_past_the_assignees_qualifications_is_refused(f):
    assert f.play("ann", "assign", "w2", assignee="ben") == "refused (not admissible: qualified)"
    assert f.stage("w2") == "open" and f.free("ben") == 30.0


def test_an_assignment_past_the_free_hours_in_the_records_is_refused(f):
    f.play("ann", "assign", "w1", assignee="ben")  # 12 of ben's 30 hours
    said = f.play("ann", "assign", "w3", assignee="ben")  # 25 more
    assert said == "refused (not admissible: has_capacity)"
    assert ("w3", "assignee") not in f.records.values() and f.free("ben") == 18.0


def test_staff_cannot_assign_partners_assign_from_above(f):
    said = f.play("ben", "assign", "w1", assignee="ben")
    assert said == "refused (not permissible to the role: assign)"


def test_an_assignee_the_records_do_not_list_cannot_be_determined_and_the_refusal_says_why(f):
    assert f.play("ann", "assign", "w1", assignee="dee").startswith("refused (cannot be determined")
    assert f.last.decision.reasons["qualified"] == "'dee' is not on the practice records' staff"


def test_accepting_gives_the_hours_back_and_the_note_rides_in_the_firm_record(f):
    f.play("ann", "assign", "w1", assignee="ben")
    assert f.play("ben", "deliver", "w1") == "admitted and applied"
    said = f.play("ben", "accept", "w1", reviewer="ben", note="x")
    assert said == "refused (not permissible to the role: accept)"  # staff do not review
    note = "clear drawings; the client asked for one more view"
    assert f.play("cal", "accept", "w1", reviewer="cal", note=note) == "admitted and applied"
    assert f.stage("w1") == "accepted" and f.free("ben") == 30.0
    assert f.log.stores["firm record"][-1].payload["move"].params["note"] == note


def test_a_reviewer_named_as_the_assignee_is_refused_and_the_work_can_be_returned(f):
    f.play("ann", "assign", "w1", assignee="ben")
    f.play("ben", "deliver", "w1")
    said = f.play("cal", "accept", "w1", reviewer="ben", note="fine")
    assert said == "refused (not admissible: self_review)"
    assert f.play("ann", "return", "w1", note="one more view") == "admitted and applied"
    assert f.stage("w1") == "assigned"


def test_gap_the_assignee_can_accept_their_own_work_by_naming_another_reviewer(f):
    f.play("ann", "assign", "w2", assignee="cal")
    f.play("cal", "deliver", "w2")
    # said so (C-P2.6 0.9; base defect 18): the guard reads the reviewer named, so cal accepts cal's own work
    assert f.play("cal", "accept", "w2", reviewer="ann", note="fine") == "admitted and applied"


def test_gap_a_staff_member_other_than_the_assignee_can_deliver(f):
    f.play("ann", "assign", "w2", assignee="cal")
    assert f.play("ben", "deliver", "w2") == "admitted and applied"  # "only the assignee" is unsaid


def test_an_outside_change_between_check_and_write_leaves_the_move_stale_and_the_records_win(f):
    booked = {(ROSTER, "ben"): 10.0}  # ben's hours change in the records as the partner assigns
    assert f.play("ann", "assign", "w3", outside=booked, assignee="ben") == "admitted and stale"
    assert ("w3", "assignee") not in f.records.values() and f.free("ben") == 20.0
    said = f.play("ann", "assign", "w3", assignee="ben")
    assert said == "refused (not admissible: has_capacity)"


def test_a_malformed_value_in_the_records_is_refused_never_a_crash(f):
    f.play("ben", "a_y", outside={(ROSTER, "cal"): "x"})  # refused, and the records take the change
    said = f.play("ann", "assign", "w1", assignee="ben")
    assert said == "refused (cannot be determined: qualified, has_capacity)"
    assert f.play("ann", "a_y") == "refused (malformed measure output: utilisation)"


def test_a_malformed_assignee_or_roster_value_in_the_records_is_never_a_crash(f):
    f.play("ann", "assign", "w1", assignee="ben")
    f.play("ben", "deliver", "w1")
    f.play("ben", "a_y", outside={(ROSTER, "ben"): "x", ("w2", "assignee"): ["cal"]})
    assert f.play("cal", "accept", "w1", reviewer="cal", note="n") == "admitted and applied"
    assert f.records.values()[(ROSTER, "ben")] == "x"  # no hours given back to a non-number


def test_an_assignment_that_fills_the_free_hours_exactly_is_admitted(f):
    assert f.play("ann", "assign", "w2", assignee="cal") == "admitted and applied"  # 8 of cal's 20
    assert f.play("ann", "assign", "w1", assignee="cal") == "admitted and applied"  # the other 12
    assert f.free("cal") == 0.0


def test_a_partner_assesses_utilisation_from_the_records_and_staff_cannot(f):
    f.play("ann", "assign", "w1", assignee="ben")
    f.play("ann", "assign", "w2", assignee="cal")
    assert f.play("ann", "a_y") == "admitted and applied"
    assert f.last.decision.metrics.values == (pytest.approx(20.0 / 60.0),)
    assert f.play("ben", "a_y") == "refused (not permissible to the role: a_y)"


def test_level_2_opens_level_1s_work_list_and_reads_level_1s_roster():
    assert set(firm2.OPENINGS) == set(firm.ITEMS)
    staff = firm2.PracticeRecords().record(("w1", "staff"))[0]
    assert {p: (row["quals"], row["capacity"]) for p, row in staff.items()} == firm.PEOPLE


OK = {"needs": frozenset({"drafting"}), "hours": 4, "due": "2027-01-15"}


@pytest.mark.parametrize(
    "who, action, case, params, kind",
    [
        ("ann", "open_item", "w1", {**OK, "hours": "x"}, "malformed"),
        ("ann", "open_item", "w1", {**OK, "needs": ["drafting"]}, "malformed"),
        ("ann", "open_item", "w1", {**OK, "due": "soon"}, "malformed"),
        ("ann", "open_item", "w1", {**OK, "hours": True}, "malformed"),
        ("ann", "open_item", "w1", {**OK, "hours": 0}, "malformed"),
        ("ann", "open_item", "w1", {**OK, "needs": frozenset()}, "malformed"),
        ("ann", "assign", "w2", {"assignee": 3}, "malformed"),
        ("ann", "assign", "w2", {"assignee": "ben", "rate": 200}, "malformed"),
        ("ann", "assign", ["w2"], {"assignee": "ben"}, "malformed"),
        ("cal", "accept", "w2", {"reviewer": "cal"}, "malformed"),
        ("ann", "return", "w2", {"note": ""}, "malformed"),
        ("ann", "bill", "w2", {}, "undeclared action"),
        ("ann", "assign", "w9", {"assignee": "ben"}, "case not held"),
        ("ann", "deliver", "w2", {}, "not permissible"),  # open: the grant is at assigned
        ("zed", "assign", "w2", {"assignee": "ben"}, "credential not verified"),
    ],
)
def test_a_bad_request_is_refused_never_a_crash(f, who, action, case, params, kind):
    assert f.play(who, action, case, **params).startswith(f"refused ({kind}")


def test_the_one_command_prints_the_core(capsys):
    firm2.main()
    out = capsys.readouterr().out
    assert "ann assigns w1 to ben: admitted and applied" in out
    assert "ann assigns w2 to ben: refused (not admissible: qualified)" in out
    assert "ann assigns w3 to ben: refused (not admissible: has_capacity)" in out
    assert "ben assigns w3 to ben: refused (not permissible to the role: assign)" in out
