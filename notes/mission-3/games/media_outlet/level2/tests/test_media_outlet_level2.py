"""WP40-G3.2: the media outlet at level 2, played on the base with its emulated hookups; each test is named by what it
shows."""

import media_outlet2 as m
from logical.declarations import A_Y

PRINCIPLES = m.one.PRINCIPLES
JUDGEMENT = {p: f"checked for {p}" for p in PRINCIPLES}


def reviewed(o: m.Outlet, case="i1", judgement=JUDGEMENT, ed="tok-ed", wri="tok-wri") -> str:
    o.move(ed, "propose", case, topic="harbour vote", news_values="relevance, conflict")
    o.move(wri, "draft", case)
    return o.move(ed, "review", case, judgement=judgement)


# The core (R-4)


def test_editorial_move_sends_a_reviewed_issue_and_the_list_supplies_its_receipt():
    o = m.Outlet()
    assert reviewed(o) == "admitted and applied; i1 is reviewed"
    assert o.move("tok-ed", "send", "i1", segment="paid") == "admitted and applied; i1 is sent"
    world = o.world.values()
    assert (world[("i1", "email_status")], world[("i1", "delivered")]) == ("sent", 180)
    o.readers(
        {("i1", "opened"): 131}
    )  # delivered is not read: only a later reading says who opened
    said = o.move("tok-ed", "assess", "i1", reply="a reply")
    assert said == "admitted and applied; i1 is assessed"
    assert o.seen["observation.observation"][("i1", "opened")].source == m.LIST


def test_marketing_move_posts_and_the_feed_supplies_its_uri_and_content_id():
    o = m.Outlet()
    said = o.move("tok-mar", "post", "p1", text="This week: the harbour vote")
    assert said == "admitted and applied; p1 is posted"
    world = o.world.values()
    assert world[("p1", "uri")] == "feed://outlet/post/p1" and len(world[("p1", "cid")]) == 12
    assert world[("account", "budget")] == 5000 - m.POST_COST
    said = o.move("tok-mar", "post", "p2", text="half \ud800")  # not UTF-8: hashed, not crashed
    assert said == "admitted and applied; p2 is posted"


def test_engagement_reaches_the_game_only_as_a_reading_through_the_feed_sensor():
    o = m.Outlet()
    o.move("tok-mar", "post", "p1", text="This week: the harbour vote")
    o.readers({("p1", "likes"): 41, ("p1", "views"): 900})
    assert o.move("tok-mar", "counts", "p1") == "admitted and applied; p1 is posted"
    r = o.seen["observation.observation"][("p1", "likes")]
    assert (r.value, r.source) == (41, m.FEED) and "platform-reported" in r.procedure
    assert not {k for x in o.decl.metric.metrics for k in x.beta} & set(m.MEASURES_ONLY)


def test_the_judgement_is_carried_in_words_in_the_ledger_beside_the_metrics():
    runs = []
    for said in ("checked for", "doubts on"):
        o = m.Outlet()
        reviewed(o, judgement={p: f"{said} {p}" for p in PRINCIPLES})
        o.move("tok-ed", A_Y, None)
        runs.append((o.seen["metric evaluation.metrics"].values, o.log.entries("judged")))
    (m1, (z1,)), (m2, (z2,)) = runs
    assert m1 == m2  # the words move no metric
    assert z1.payload["judgement"]["seek truth"] == "checked for seek truth"
    assert z2.payload["judgement"]["seek truth"] == "doubts on seek truth"
    assert (z1.env.provenance, z1.env.actor.subject) == ("reported", "ed")
    decl = m.game()
    read = {k for c in decl.conditions for k in c.reads} | {
        k for x in decl.metric.metrics for k in x.beta
    }
    assert not read & {"judgement", "news_values", "reply"}


# What level 2 adds: roles, metrics, the budget's warning, the send once


def test_roles_split_the_moves_and_one_person_may_hold_all_three():
    o = m.Outlet()
    o.move("tok-ed", "propose", "i1", topic="harbour vote", news_values="relevance")
    assert o.move("tok-mar", "draft", "i1").startswith("refused (not permissible to the role)")
    o.move("tok-mar", "post", "p1", text="A post")
    assert o.move("tok-ed", "counts", "p1").startswith("refused")  # the editor sees no post counts
    solo = m.Outlet()
    said = [
        reviewed(solo, "i2", ed="tok-solo", wri="tok-solo"),
        solo.move("tok-solo", "send", "i2", segment="all"),
        solo.move("tok-solo", "post", "p2", text="A post"),
    ]
    assert all(s.startswith("admitted and applied") for s in said), said


def test_metrics_that_grow_are_stated_as_shortfalls_and_assessed_against_their_ranges():
    o = m.Outlet()
    assert o.move("tok-ed", A_Y, None) == "admitted and applied"
    a = o.seen["metric evaluation.metrics"]
    assert [round(x, 3) for x in a.values] == [0.037, 0.15, 200.0]
    assert a.within == (True, False, True)  # the regularity shortfall lies outside its range


def test_a_post_past_the_write_budget_warns_and_is_not_refused():
    o = m.Outlet(points=2)
    said = o.move("tok-mar", "post", "p1", text="A post")
    assert said == "admitted with a warning (not met) and applied; p1 is posted"
    assert o.seen["reply.result"].decision.warnings == (("not met", "over_budget"),)
    just = m.Outlet(points=m.POST_COST).move("tok-mar", "post", "p1", text="A post")
    assert just == "admitted and applied; p1 is posted"


def test_a_send_repeated_under_its_identity_actuates_once():
    o = m.Outlet()
    reviewed(o)
    first = o.move("tok-ed", "send", "i1", identity="i1-weekly", segment="paid")
    token = o.world.record(("i1", "delivered"))[1]
    assert o.move("tok-ed", "send", "i1", identity="i1-weekly", segment="paid") == first
    assert o.world.record(("i1", "delivered"))[1] == token


# Bad inputs, from a player or from outside, are refused or left undetermined, never a crash (the 09:55 rule)


def test_bad_inputs_are_refused_not_crashed():
    o = m.Outlet()
    o.move("tok-ed", "propose", "i1", topic="harbour vote", news_values="relevance")
    o.move("tok-wri", "draft", "i1")
    bad = [
        o.move("tok-ed", "review", "i1", judgement=dict.fromkeys(PRINCIPLES, 4)),  # scores
        o.move("tok-ed", "review", "i1", judgement={"seek truth": "two sources"}),
        o.move("tok-ed", "send", "i1", segment="everyone"),
        o.move("tok-nobody", "propose", "i2", topic="t", news_values="v"),
        o.move("tok-ed", "counts", ["p1"]),
        o.move("tok-mar", "post", "i2", text="an issue is not a post"),
    ]
    assert all(s.startswith("refused") for s in bad), bad
    assert o.log.entries("judged") == ()


def test_malformed_readings_from_outside_are_refused_or_warned_not_crashed():
    o = m.Outlet()
    o.readers({("list", "paid"): "many", ("account", "budget"): "lots"})
    assert o.move("tok-ed", A_Y, None).startswith("refused (cannot be determined)")
    none_held = m.Outlet()
    none_held.readers({("list", "paid"): 0, ("list", "churned"): 0})
    assert none_held.move("tok-ed", A_Y, None).startswith("refused (cannot be determined)")
    said = o.move("tok-mar", "post", "p1", text="A post")
    assert said == "admitted with a warning (cannot be determined) and applied; p1 is posted"
    assert o.world.values()[("account", "budget")] == "lots"  # left as the feed holds it
    for share in (float("nan"), 1.5):
        none_held.readers({("list", "paid"): 180, ("list", "seen_week"): share})
        assert none_held.move("tok-ed", A_Y, None).startswith("refused (cannot be determined)")
    o.readers({("p1", "likes"): "many"})  # a count read as the measure it is, whatever its shape
    assert o.move("tok-mar", "counts", "p1") == "admitted and applied; p1 is posted"
    reviewed(o)
    assert o.move("tok-ed", "send", "i1", segment="paid") == "admitted and applied; i1 is sent"
