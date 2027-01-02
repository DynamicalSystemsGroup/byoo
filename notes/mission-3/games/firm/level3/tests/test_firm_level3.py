"""WP40-G4.3: the firm at level 3; each test is named by what it shows. The first is R-4's core, still held.

The two ``gap`` tests are level 2's, carried: C-P2.6 lets a guard read the actor's subject and ``spec/`` cannot yet
(base defect 18)."""

import firm3
import pytest
from logical import listing


def opened() -> firm3.Firm3:
    """The firm with level 1's work list opened by a partner, each item with its client, parties and rate."""
    f = firm3.Firm3()
    assert {f.play("ann", "open_item", c, **p) for c, p in firm3.OPENINGS.items()} == {
        "admitted and applied"
    }
    return f


@pytest.fixture
def f():
    return opened()


def done(f, case, who, hours=None):
    """Assign, deliver and accept ``case`` (cal reviews), with the time recorded in the records."""
    f.play("ann", "assign", case, assignee=who)
    f.play(who, "deliver", case)
    f.play("cal", "accept", case, reviewer="cal", note="fine")
    if hours is not None:
        f.play("ben", "a_y", outside={(case, "time"): hours})  # refused; the records take the entry


def test_the_core_holds_at_level_3(f):
    assert f.play("ann", "assign", "w1", assignee="ben") == "admitted and applied"
    said = f.play("ann", "assign", "w2", assignee="ben")
    assert said == "refused (not admissible: qualified, licensed)"  # ben holds no licence either
    assert f.play("ann", "assign", "w3", assignee="ben").endswith("has_capacity)")
    assert f.play("ben", "assign", "w3", assignee="ben").startswith("refused (not permissible")


def test_the_conflict_check_refuses_an_opening_for_a_party_adverse_to_a_client(f):
    said = f.play("ann", "open_item", "w4", **firm3.CONFLICTED)
    assert said == "refused (not admissible: conflict_free)" and f.stage("w4") is None
    against = {**firm3.CONFLICTED, "client": "dyna", "adverse": frozenset({"civic"})}  # a client
    assert f.play("ann", "open_item", "w4", **against) == said
    alone = {**firm3.CONFLICTED, "adverse": frozenset()}  # bolt is adverse to acme (S9, rule 1.7)
    assert f.play("ann", "open_item", "w4", **alone) == said


@pytest.mark.parametrize("matters", [{"acme": 5}, {"acme": "bolting"}])
def test_matters_not_sets_of_names_cannot_be_determined_never_a_substring_match(f, matters):
    f.play("ben", "a_y", outside={("firm", "matters"): matters})
    said = f.play("ann", "open_item", "w4", **{**firm3.CONFLICTED, "adverse": frozenset()})
    assert said == "refused (cannot be determined: conflict_free)"


def test_the_conflict_check_with_the_matters_unreadable_refuses_never_a_crash(f):
    f.play("ben", "a_y", outside={("firm", "matters"): "x"})
    clear = {**firm3.CONFLICTED, "client": "dyna", "adverse": frozenset({"eko"})}
    assert f.play("ann", "open_item", "w4", **clear).startswith("refused (cannot be determined")


def test_sealed_work_needs_an_active_licence_on_the_boards_record(f):
    f.board.put(("licence", "cal"), "suspended")  # the board's own change, read at the next move
    assert f.play("ann", "assign", "w2", assignee="cal") == "refused (not admissible: licensed)"
    f.board.put(("licence", "cal"), "active")
    assert f.play("ann", "assign", "w2", assignee="cal") == "admitted and applied"


@pytest.mark.parametrize("status", [None, ["active"]])
def test_a_malformed_licence_status_cannot_be_determined(f, status):
    f.board.put(("licence", "cal"), status)  # on the board, but not a status
    assert (
        f.play("ann", "assign", "w2", assignee="cal") == "refused (cannot be determined: licensed)"
    )


def test_a_licence_suspended_between_check_and_write_leaves_the_move_stale(f):
    said = f.play("ann", "assign", "w2", outside={("licence", "cal"): "suspended"}, assignee="cal")
    assert said == "admitted and stale" and ("w2", "assignee") not in f.records.values()
    assert f.board.values()[("licence", "cal")] == "suspended"  # the change went to the board


def test_a_senior_on_routine_work_warns_and_the_override_reason_rides_in_the_firm_record(f):
    said = f.play("ann", "assign", "w1", assignee="cal", reason="ben is on leave")
    assert said == "admitted with a warning (not met: suits_level) and applied"
    assert f.log.stores["firm record"][-1].payload["move"].params["reason"] == "ben is on leave"


def test_an_item_due_inside_the_band_warns_and_a_partner_releases_it_to_reassign(f):
    f.play("ben", "a_y", outside={("calendar", "today"): "2027-01-13"})  # w1 is due in 2 days
    f.play("ann", "assign", "w1", assignee="ben")
    assert f.last.decision.warnings == (("not met", "near_deadline"),)
    assert f.play("ann", "release", "w1") == "admitted and applied"
    assert f.stage("w1") == "open" and f.free("ben") == 30.0


@pytest.mark.parametrize("today, warned", [("2027-01-12", True), ("2027-01-11", False)])
def test_the_band_holds_three_days_and_no_more(f, today, warned):
    f.play("ben", "a_y", outside={("calendar", "today"): today})  # w1 is due on 15 Jan
    f.play("ann", "assign", "w1", assignee="ben")
    assert bool(f.last.decision.warnings) is warned


def test_the_playbook_gives_a_partner_the_staffing_and_deadline_plays_and_staff_none(f):
    f.play("ann", "assign", "w1", assignee="ben")
    rows = {(r.action, r.case): r for r in listing.evaluate(f.ev.binding, f.x, "tok-ann").rows}
    assert [p.text for p in rows["assign", "w2"].plays] == [p.text for p in firm3.PLAYBOOK[:2]]
    assert [p.text for p in rows["release", "w1"].plays] == [firm3.PLAYBOOK[2].text]
    staff = listing.evaluate(f.ev.binding, f.x, "tok-ben").rows
    assert [r.action for r in staff] == ["deliver"] and staff[0].plays == ()


def cost(hours, days):
    """The designer's law of the cost of inaction: rising over the horizon, doubled once the deadline passes."""
    return hours * (2.0 if days < 0 else max(0.0, 1.0 - days / firm3.HORIZON))


def test_the_cost_of_inaction_rises_as_deadlines_near_and_falls_due_when_one_passes(f):
    f.play("ann", "a_y")
    assert f.last.decision.metrics.values[1] == pytest.approx(cost(12, 5) + cost(8, 12))
    f.play("ben", "a_y", outside={("calendar", "today"): "2027-01-16"})
    f.play("ann", "a_y")
    later = f.last.decision.metrics.values[1]
    assert later == pytest.approx(cost(12, -1) + cost(8, 6) + cost(25, 13))


def test_a_delivered_item_costs_nothing_and_a_deadline_due_today_is_not_yet_doubled(f):
    f.play("ann", "assign", "w1", assignee="ben")
    f.play("ben", "deliver", "w1")
    f.play("ann", "a_y")
    assert f.last.decision.metrics.values[1] == pytest.approx(cost(8, 12))
    f.play("ben", "a_y", outside={("calendar", "today"): "2027-01-22"})  # w2 is due today
    f.play("ann", "a_y")
    assert f.last.decision.metrics.values[1] == pytest.approx(cost(8, 0) + cost(25, 7))


def test_billing_posts_the_time_recorded_at_the_items_rate_and_closes_the_item(f):
    done(f, "w1", "ben", hours=14.0)
    assert f.play("ann", "bill", "w1") == "admitted and applied"
    invoice = f.records.values()[("w1", "invoice")]
    assert invoice == {"status": "posted", "number": 1, "total": 2100.0}
    assert f.intake.lines == [{"matter": "w1", "timekeeper": "ben", "units": 14.0, "rate": 150.0}]
    assert f.stage("w1") == "billed" and f.x["held"].sigma["w1"].status == "closed"


def test_billing_with_no_time_recorded_cannot_be_determined(f):
    done(f, "w1", "ben")
    assert f.play("ann", "bill", "w1") == "refused (cannot be determined: billable)"


def test_billing_zero_time_is_not_admissible(f):
    done(f, "w1", "ben", hours=0.0)
    assert f.play("ann", "bill", "w1") == "refused (not admissible: billable)"


@pytest.mark.parametrize(
    "entry",
    [
        {("w1", "time"): float("inf")},
        {("w1", "time"): float("nan")},
        {("w1", "rate"): float("nan")},
        {("w1", "time"): 10**400},
    ],
)
def test_billing_needs_a_finite_time_and_rate(f, entry):
    done(f, "w1", "ben", hours=3.0)
    f.play("ben", "a_y", outside=entry)
    assert f.play("ann", "bill", "w1") == "refused (cannot be determined: billable)"
    assert f.intake.lines == []


@pytest.mark.parametrize(
    "hours", [-5.0, float("nan"), float("inf"), pytest.param(10**400, id="10**400")]
)
def test_assigned_hours_not_a_finite_amount_make_capacity_cannot_be_determined(f, hours):
    f.play("ann", "assign", "w1", assignee="ben")
    f.play("ben", "a_y", outside={("w1", "hours"): hours})
    said = f.play("ann", "assign", "w3", assignee="ben")
    assert said.startswith("refused (cannot be determined: qualified, has_capacity")
    assert f.play("ann", "a_y") == "refused (malformed measure output: utilisation, inaction)"


def test_billing_while_the_intake_is_down_leaves_the_move_queued_and_invents_no_receipt(f):
    done(f, "w1", "ben", hours=14.0)
    f.intake.down = True
    assert f.play("ann", "bill", "w1") == "admitted and queued"
    assert ("w1", "invoice") not in f.records.values() and f.stage("w1") == "accepted"


def test_two_partners_on_the_last_free_hours_one_is_refused_or_stale_never_both(f):
    assert f.play("ann", "assign", "w3", assignee="ben") == "admitted and applied"  # 25 of 30
    assert f.play("dan", "assign", "w1", assignee="ben").endswith("has_capacity)")
    g = opened()  # ann's write, from another seat, lands between dan's check and write
    landed = {("w3", "assignee"): "ben"}
    assert g.play("dan", "assign", "w1", outside=landed, assignee="ben") == "admitted and stale"
    assert ("w1", "assignee") not in g.records.values() and g.free("ben") == 5.0


def test_committed_hours_reconcile_to_the_records_on_every_read(f):
    f.play("ann", "assign", "w1", assignee="ben")
    f.play("ben", "a_y", outside={("w1", "hours"): 14.0})  # the estimate corrected in the records
    assert f.free("ben") == 16.0
    f.play("ben", "a_y", outside={("w1", "hours"): "x"})
    assert f.play("ann", "assign", "w3", assignee="cal").startswith("refused (cannot be determined")
    f.play("ben", "deliver", "w1")
    f.play("cal", "accept", "w1", reviewer="cal", note="fine")
    assert f.free("ben") == 30.0  # an accepted item's hours are given back, whatever their value


def test_gap_the_assignee_can_accept_their_own_work_by_naming_another_reviewer(f):
    f.play("ann", "assign", "w2", assignee="cal")
    f.play("cal", "deliver", "w2")
    assert f.play("cal", "accept", "w2", reviewer="ann", note="fine") == "admitted and applied"


def test_gap_a_staff_member_other_than_the_assignee_can_deliver(f):
    f.play("ann", "assign", "w2", assignee="cal")
    assert f.play("ben", "deliver", "w2") == "admitted and applied"


OK = {**firm3.CONFLICTED, "client": "dyna", "adverse": frozenset()}


@pytest.mark.parametrize(
    "who, action, case, params, kind",
    [
        ("ann", "open_item", "w4", {**OK, "client": ""}, "malformed"),
        ("ann", "open_item", "w4", {**OK, "adverse": ["eko"]}, "malformed"),
        ("ann", "open_item", "w4", {**OK, "rate": "x"}, "malformed"),
        ("ann", "open_item", "w4", {**OK, "rate": -1}, "malformed"),
        ("ann", "open_item", "w4", {**OK, "rate": 0}, "malformed"),
        ("ann", "assign", "w1", {"assignee": "ben", "reason": ""}, "malformed"),
        ("ann", "bill", "w1", {"rate": 300}, "malformed"),
        ("ann", "release", "w1", {}, "not permissible"),  # open: the grant is at assigned
        ("ben", "bill", "w1", {}, "not permissible"),
    ],
)
def test_a_bad_request_is_refused_never_a_crash(f, who, action, case, params, kind):
    assert f.play(who, action, case, **params).startswith(f"refused ({kind}")


def test_the_one_command_prints_level_3(capsys):
    firm3.main()
    out = capsys.readouterr().out
    assert "ann opens w4 for bolt: refused (not admissible: conflict_free)" in out
    assert "ann bills w1; the calendar moves to 27 Jan: admitted and applied" in out
