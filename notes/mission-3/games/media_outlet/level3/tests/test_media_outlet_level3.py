"""WP40-G3.3: the media outlet at level 3, played on the base with its emulated hookups; each test is named by what it
shows."""

import dataclasses
from types import SimpleNamespace as NS

import media_outlet3 as m
import pytest
from logical import listing
from logical.declarations import A_Y

JUDGEMENT = {p: f"checked for {p}" for p in m.one.PRINCIPLES}


def reviewed(o: m.Outlet, case="i1") -> str:
    o.move("tok-ed", "propose", case, topic="harbour vote", news_values="relevance")
    o.move("tok-wri", "draft", case)
    return o.move("tok-ed", "review", case, judgement=JUDGEMENT)


# The send that fails, the late receipt, and the send never made twice (S17; C-B1.14, C-B5.16, C-B5.27)


def test_a_failed_send_waits_queued_and_the_platforms_retry_settles_it_by_a_late_receipt():
    o = m.Outlet()
    reviewed(o)
    o.world.failing = True
    said = o.move("tok-ed", "send", "i1", identity="i1-weekly", segment="paid")
    assert said == "admitted and queued; i1 is reviewed"
    assert o.move("tok-ed", "send", "i1", identity="i1-weekly", segment="paid") == said
    again = o.move("tok-ed", "send", "i1", identity="i1-resend", segment="paid")
    assert again == "refused (not admissible); i1 is reviewed"  # in flight: never sent twice
    said = o.move("tok-ed", "assess", "i1", reply="r")  # granted at sent, which i1 has not reached
    assert said == "refused (not permissible to the role); i1 is reviewed"
    assert o.world.attempts == ["i1"] and ("i1", "delivered") not in o.world.values()
    o.world.failing = False
    o.retry("i1")
    assert o.move("tok-mar", "post", "p1", text="A post").startswith("admitted")
    assert o.state["held"].sigma["i1"].stage == "sent" and not o.state["held"].queue
    assert o.world.values()[("i1", "delivered")] == 180


def test_no_receipt_is_invented_a_failed_retry_stays_queued_and_a_stray_receipt_changes_nothing():
    o = m.Outlet()
    o.readers({("list", "paid"): "many"})  # a count the list does not hold: no count made up
    reviewed(o)
    assert o.move("tok-ed", "send", "i1", segment="paid") == "admitted and queued; i1 is reviewed"
    o.retry("i1")  # fails again: declined as deferred (C-B5.15)
    assert [(r.case, r.kind, r.declared) for r in o.owed] == [("i1", "declined", "deferred")]
    o.owed.append(m.Receipt("i2", "no such move", "done"))
    o.move("tok-mar", "post", "p1", text="A post")
    assert not o.owed  # each receipt given once
    assert o.state["held"].sigma["i1"].stage == "reviewed" and o.state["held"].queue["i1"]
    assert o.state["held"].sigma["i2"] is None and ("i1", "delivered") not in o.world.values()


# The feed: its refusal past the budget, and the demotion no receipt reports (S14, S20)


def test_the_feed_refuses_a_post_past_its_budget_and_the_post_waits_for_the_window():
    o = m.Outlet(points=2)
    said = o.move("tok-mar", "post", "p1", text="A post")
    assert said == "admitted with a warning (not met) and queued; p1 is not begun"
    assert o.world.values()[("account", "budget")] == 2  # nothing written, nothing debited
    o.world.put(("account", "budget"), 5000)  # the hour's window refills (S20)
    at = m.Outlet(points=m.two.POST_COST).move("tok-mar", "post", "p2", text="A post")
    assert at.startswith("admitted and applied")  # exactly the cost left: written
    o.retry("p1")
    o.move("tok-ed", A_Y, None)
    assert o.state["held"].sigma["p1"].stage == "posted"
    assert o.world.values()[("account", "budget")] == 5000 - m.two.POST_COST


def test_a_demoted_post_gets_the_same_receipt_and_shows_only_in_later_readings():
    o = m.Outlet()
    o.move("tok-mar", "post", "p1", text="The harbour vote, explained")
    o.move("tok-mar", "post", "p2", text="Like and share if you care about the harbour")
    world = o.world.values()
    assert {k for (c, k) in world if c == "p1"} == {k for (c, k) in world if c == "p2"}
    for case in ("p1", "p2"):
        o.world.reach(case, 900)
    o.move("tok-mar", "counts", "p2")
    assert o.seen["observation.observation"][("p2", "views")].value == 90
    said = o.move("tok-mar", "note", "p2", note="a tenth of the views: likely demoted")
    assert said == "admitted and applied; p2 is read"
    (z,) = o.log.entries("noted")
    assert z.env.provenance == "reported" and z.payload["note"].endswith("likely demoted")


# Payment events and the two systems of record for a paid status (S16, S18, S19; open questions 2 and 3)


def test_payment_events_out_of_order_and_twice_settle_to_the_latest_status_and_count_once():
    o = m.Outlet()
    o.world.deliver(m.EVENTS)
    o.world.deliver([m.EVENTS[1], {"id": "evt_x"}, "not an event", {**m.EVENTS[0], "created": "x"}])
    o.world.deliver([{"id": "evt_0", "member": "m1", "status": "active", "created": 2}])  # older
    o.world.deliver(None)  # not events: dropped
    assert o.world.values()[("m1", "sub")] == "canceled"
    assert o.world.values()[("list", "churned")] == m.two.CHURNED + 1
    ev = lambda i, who, s, t: {"id": i, "member": who, "status": s, "created": t}
    o.world.deliver(
        [ev("e5", "m2", "active", 5), ev("e4", "m2", "unpaid", 4), ev("e3", "m1", "active", 3)]
    )
    v = o.world.values()  # one batch taken in time order; a fresh id at m1's last time is taken
    assert v[("m2", "sub")] == v[("m1", "sub")] == "active"
    assert v[("list", "churned")] == m.two.CHURNED + 2


def test_each_member_is_read_through_both_systems_and_a_coupling_reconciles_them_to_revoke():
    o = m.Outlet()
    assert o.move("tok-mar", "member", "m1") == "admitted and applied"
    status, sub, came = (o.seen["observation.observation"][("m1", k)] for k in m.KEYS)
    assert (status.value, status.source, came.value) == ("paid", m.two.LIST, "referral")
    assert (sub.value, sub.source) == ("active", m.two.PROCESSOR)
    assert o.move("tok-mar", "revoke", "m1") == "refused (not admissible)"  # active: still paid
    o.world.deliver(m.EVENTS)
    assert o.move("tok-mar", "revoke", "m1") == "admitted and applied"
    assert o.world.values()[("m1", "status")] == "free"
    assert o.move("tok-mar", "revoke", "m1") == "refused (not admissible)"  # the list: already free
    o.readers({("m2", "sub"): 42})
    said = o.move("tok-mar", "revoke", "m2")
    assert said == "refused (cannot be determined)"
    assert "share no known status" in o.seen["reply.result"].decision.reasons["lapsed"]


# The response path on deliverability (S12), the forecast (S4, S5, S7), the playbook and governance


def test_the_spam_band_warns_past_target_and_refuses_past_the_limit():
    said = []
    for rate in (0.001, 0.003, "high"):  # each at its threshold (S12)
        o = m.Outlet()
        o.readers({("list", "spam_rate"): rate})
        reviewed(o)
        said.append(o.move("tok-ed", "send", "i1", segment="paid"))
    assert said == [
        "admitted with a warning (not met) and applied; i1 is sent",
        "refused (not admissible); i1 is reviewed",
        "refused (cannot be determined); i1 is reviewed",
    ]


def test_the_forecast_runs_only_for_the_price_and_warns_of_a_rise_into_falling_paid_readers():
    o = m.Outlet()
    said = o.move("tok-pub", "price", "list", price=12.0, terms="annual plan at $120")
    assert said == "admitted and applied"
    got = o.seen["reply.result"].decision.reads["forecasts"]["shrinking_rise"].facts
    assert round(got["paid"], 1) == 203.3 and round(got["ltv"], 1) == 267.1
    assert o.world.values()[("list", "price")] == 12.0
    (z,) = o.log.entries("offered")
    assert z.payload["terms"] == "annual plan at $120" and z.env.provenance == "reported"
    o.move("tok-pub", A_Y, None)  # revenue at the price held, 180 at $12: no shortfall
    assert o.seen["metric evaluation.metrics"].values[2] == 0.0
    o.readers({("list", "churned"): 40})
    said = o.move("tok-pub", "price", "list", price=15.0, terms="a rise")
    assert said == "admitted with a warning (not met) and applied"
    for price in (15.0, 9.0):  # an equal price and a cut, while paid readers are forecast to fall
        assert o.move("tok-pub", "price", "list", price=price, terms="t") == "admitted and applied"
    o.readers({("list", "paid"): 0, ("list", "free"): 0})  # none to lose: the forecast equals paid
    assert o.move("tok-pub", "price", "list", price=16.0, terms="t") == "admitted and applied"
    o.readers({("list", "churned"): 0, ("list", "paid"): 0})
    said = o.move("tok-pub", "price", "list", price=16.0, terms="again")
    assert said == "admitted with a warning (cannot be determined) and applied"
    reviewed(o)
    assert "forecasts" not in o.seen["reply.result"].decision.reads


def test_a_price_note_or_terms_not_well_formed_is_a_malformed_draft():
    o = m.Outlet()
    o.move("tok-mar", "post", "p1", text="A post")
    prices = (float("nan"), float("inf"), 0, True, "12")
    bad = [o.move("tok-pub", "price", "list", price=v, terms="t") for v in prices]
    bad += [o.move("tok-pub", "price", "list", price=12.0, terms=" ")]
    bad += [o.move("tok-mar", "note", "p1", note=3)]
    assert all(s.startswith("refused (malformed draft)") for s in bad), bad


def test_a_spam_rate_or_a_price_held_out_of_range_cannot_be_determined():
    for rate in (float("nan"), -0.1, float("inf"), True):
        o = m.Outlet()
        o.readers({("list", "spam_rate"): rate})
        reviewed(o)
        said = o.move("tok-ed", "send", "i1", segment="paid")
        assert said == "refused (cannot be determined); i1 is reviewed", rate
    one_rate = NS(case="i1", observation={("i1", "spam_rate"): NS(value=True)})
    assert m.spam(m.SPAM_LIMIT)(one_rate) is None  # the guard itself, past the shape check
    held = [("price", v) for v in (float("nan"), float("inf"), -5.0, 10**400)] + [("paid", 10**400)]
    for k, price in held:
        o = m.Outlet()
        o.readers({("list", k): price})
        assert o.move("tok-pub", A_Y, None).startswith("refused (cannot be determined)"), price
        said = o.move("tok-pub", "price", "list", price=12.0, terms="t")
        assert said == "admitted with a warning (cannot be determined) and applied", price


def test_the_playbook_is_listed_by_role_and_stage_and_moves_no_result():
    runs = []
    for plays in (m.PLAYS, ()):
        o = m.Outlet(decl=dataclasses.replace(m.game(), playbook=plays))
        o.move("tok-mar", "post", "p1", text="A post")
        runs.append(
            (o.move("tok-mar", "revoke", "m1"), listing.evaluate(o.bound, o.state, "tok-mar"))
        )
    (said, rows), (bare, none) = runs
    assert said == bare and all(not r.plays for r in none.rows)
    plays = {p.text for r in rows.rows if r.case == "p1" for p in r.plays}
    assert any("demotion" in t for t in plays) and not any("spam" in t for t in plays)
    assert all(p.worked is None for p in m.PLAYS)  # no source says whether a play worked (C-P6.4)


def test_governance_rescopes_ranges_and_segments_as_a_new_version():
    o = m.Outlet()
    o.move("tok-pub", A_Y, None)
    assert o.seen["metric evaluation.metrics"].within[0] is True
    reviewed(o)
    assert o.move("tok-ed", "send", "i1", segment="annual").startswith("refused (malformed")
    for bad in (
        {"churn": "x"},
        {"churn": -0.1},
        {"churn": float("inf")},
        {"nope": 0.1},
        5,
        "x",
        [1],
    ):
        with pytest.raises(ValueError, match="churn|nope|ranges"):
            o.revise(ranges=bad)  # refused, and the game in force is kept
    o.revise(ranges={"churn": 0.03}, segments=(*m.one.SEGMENTS, "annual"))
    o.move("tok-pub", A_Y, None)
    assert o.seen["metric evaluation.metrics"].within[0] is False
    assert o.move("tok-ed", "send", "i1", segment="annual") == "admitted and applied; i1 is sent"
    assert o.world.values()[("i1", "delivered")] == 95
