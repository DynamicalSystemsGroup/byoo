"""WP40-G4: the firm's moves, played in process on the base filling; each test is named by what it shows.

The first three are R-4's core: an assignment admitted, one refused for qualifications, one for capacity.
"""

import play
import pytest
from functional.base import Pos
from hookups import ROSTER


@pytest.fixture
def firm():
    """The firm with its three items opened by the partner."""
    f = play.Firm()
    for case, params in play.OPENINGS.items():
        assert play.said(f.act("ann", "open_item", case, **params)) == "admitted, applied"
    return f


def free(f, person):
    return f.records.record(("w1", "staff"))[0][person]["free"]


def test_an_assignment_within_qualifications_and_capacity_is_admitted_and_commits_the_hours(firm):
    assert play.said(firm.act("ann", "assign", "w1", assignee="ben")) == "admitted, applied"
    assert firm.x["held"].sigma["w1"] == Pos("assigned")
    assert firm.records.values()[("w1", "assignee")] == "ben" and free(firm, "ben") == 18.0


def test_an_assignment_past_the_assignees_qualifications_is_refused(firm):
    said = play.said(firm.act("ann", "assign", "w2", assignee="ben"))
    assert said == "refused: state check not admissible qualified"
    assert firm.x["held"].sigma["w2"] == Pos("open") and free(firm, "ben") == 30.0


def test_an_assignment_past_the_assignees_free_capacity_is_refused(firm):
    firm.act("ann", "assign", "w1", assignee="ben")
    said = play.said(firm.act("ann", "assign", "w3", assignee="ben"))  # 25 hours, 18 free
    assert said == "refused: state check not admissible has_capacity"
    assert ("w3", "assignee") not in firm.records.values() and free(firm, "ben") == 18.0


def test_staff_cannot_assign_the_firm_assigns_from_above(firm):
    said = play.said(firm.act("ben", "assign", "w1", assignee="ben"))
    assert said == "refused: role check not permissible to the role assign"


def test_an_assignee_not_on_the_staff_cannot_be_determined_and_the_refusal_says_why(firm):
    reply = firm.act("ann", "assign", "w1", assignee="dee")
    assert play.said(reply).startswith("refused: state check cannot be determined")
    assert reply.decision.reasons["qualified"] == "'dee' is not on the practice records' staff"


@pytest.mark.parametrize(
    "action, case, params",
    [
        ("open_item", "w1", {"needs": frozenset({"drafting"}), "hours": "x", "due": "2027-01-15"}),
        ("open_item", "w1", {"needs": ["drafting"], "hours": 4, "due": "2027-01-15"}),
        ("open_item", "w1", {"needs": frozenset({"drafting"}), "hours": 4, "due": "tomorrow"}),
        ("open_item", "w1", {"needs": frozenset({"drafting"}), "hours": True, "due": "2027-01-15"}),
        ("assign", "w2", {"assignee": 3}),
        ("assign", "w2", {"assignee": "ben", "rate": 200}),
        ("accept", "w2", {"reviewer": "cal"}),
        ("bill", "w2", {}),
        ("assign", "w9", {"assignee": "ben"}),
    ],
)
def test_a_bad_draft_is_refused_never_a_crash(firm, action, case, params):
    assert play.said(firm.act("ann", action, case, **params)).startswith("refused: intake")


def test_accepting_gives_the_hours_back_and_the_note_rides_in_the_one_record(firm):
    firm.act("ann", "assign", "w1", assignee="ben")
    assert play.said(firm.act("ben", "deliver", "w1")) == "admitted, applied"
    assert play.said(firm.act("ben", "accept", "w1", reviewer="cal", note="x")) == (
        "refused: role check not permissible to the role accept"
    )
    note = "clear drawings; client asked for one more view"
    assert play.said(firm.act("cal", "accept", "w1", reviewer="cal", note=note)) == (
        "admitted, applied"
    )
    assert firm.x["held"].sigma["w1"] == Pos("accepted", status="closed")
    assert free(firm, "ben") == 30.0  # the records give the hours back
    last = firm.log.stores["firm record"][-1].payload["move"]
    assert last.params["note"] == note  # the judgement, beside the numbers, in the one record


def test_a_reviewer_named_as_the_assignee_is_refused_but_the_name_is_the_callers_word(firm):
    firm.act("ann", "assign", "w1", assignee="ben")
    firm.act("ben", "deliver", "w1")
    said = play.said(firm.act("cal", "accept", "w1", reviewer="ben", note="fine"))
    assert said == "refused: state check not admissible self_review"
    # said so (C-P2.6): the guard reads the name given, not who acts; the assignee's own partner could
    # accept naming someone else, and the guard cannot tell
    assert play.said(firm.act("ann", "return", "w1", note="one more view")) == "admitted, applied"
    assert firm.x["held"].sigma["w1"] == Pos("assigned")


def test_an_outside_change_between_check_and_write_leaves_the_move_stale_and_the_records_win(firm):
    booked = {(ROSTER, "ben"): 10.0}  # ben books ten hours in the records as the partner assigns
    reply = firm.act("ann", "assign", "w3", outside=booked, assignee="ben")
    assert play.said(reply) == "admitted, stale"
    assert ("w3", "assignee") not in firm.records.values() and free(firm, "ben") == 20.0
    again = play.said(firm.act("ann", "assign", "w3", assignee="ben"))
    assert again == "refused: state check not admissible has_capacity"


def test_the_partner_assesses_utilisation_from_the_records(firm):
    firm.act("ann", "assign", "w1", assignee="ben")
    firm.act("ann", "assign", "w2", assignee="cal")
    reply = firm.act("ann", "a_y")
    assert reply.decision.metrics.values == (pytest.approx(20.0 / 60.0),)
    assert (
        play.said(firm.act("ben", "a_y")) == "refused: role check not permissible to the role a_y"
    )


def test_the_one_command_plays_every_move_and_shows_the_core(capsys):
    play.main()
    out = capsys.readouterr().out
    for line in play.CORE:
        assert line in out
