"""WP40-G3: the media outlet's moves, played in process on the base filling; each test is named by what it shows."""

import declaration as d
import hookups as h
from functional import base as ex
from logical.declarations import A_Y
from play import Outlet, outcome

JUDGEMENT = {p: f"checked for {p}" for p in d.PRINCIPLES}


def reviewed(o: Outlet, case: str = "i1", judgement=None) -> None:
    o.move("ed", "propose", case, topic="harbour rezoning", news_values="relevance, follow-up")
    o.move("wri", "draft", case)
    o.move("ed", "review", case, judgement=judgement or JUDGEMENT)


# The core (R-4)


def test_editorial_move_sends_a_reviewed_issue_and_the_platform_supplies_its_receipt():
    o = Outlet()
    reviewed(o)
    v = o.move("ed", "send", "i1", segment="paid")
    assert outcome(v) == "applied delivered,email_status"
    world = o.world.values()
    assert world[("i1", "email_status")] == "sent" and world[("i1", "delivered")] == 180
    assert (
        "i1",
        "opened",
    ) not in world  # delivered is not read: only a later reading says who opened


def test_marketing_move_posts_and_the_feed_supplies_its_uri_and_content_id():
    o = Outlet()
    v = o.move("mar", "post", "p1", text="This week: the harbour vote, explained")
    assert outcome(v) == "applied cid,uri"
    assert o.world.values()[("p1", "uri")] == "feed://outlet/post/p1"
    assert o.world.values()[("account", "budget")] == 5000 - d.POST_COST


def test_engagement_reaches_the_game_only_as_a_reading_through_the_feed_sensor():
    o = Outlet()
    o.move("mar", "post", "p1", text="This week: the harbour vote, explained")
    o.readers({("p1", "likes"): 41, ("p1", "views"): 900})
    v = o.move("mar", "counts", "p1")
    r = v["observation.observation"][("p1", "likes")]
    assert outcome(v) == "applied" and (r.value, r.source) == (41, h.FEED)
    assert "platform-reported" in r.procedure
    assert {m.name for m in o.decl.metric.metrics}.isdisjoint(d.MEASURES_ONLY)
    assert not {k for m in o.decl.metric.metrics for k in m.beta} & set(d.MEASURES_ONLY)


def test_the_judgement_is_carried_in_words_in_the_ledger_beside_the_metrics():
    runs = []
    for words in ("checked for", "doubts on"):
        o = Outlet()
        reviewed(o, judgement={p: f"{words} {p}" for p in d.PRINCIPLES})
        runs.append(
            (o.move("ed", A_Y)["metric evaluation.metrics"].values, o.log.entries("judged"))
        )
    (m1, (z1,)), (m2, (z2,)) = runs
    assert m1 == m2  # the words move no metric
    assert z1.payload["judgement"]["seek truth"] == "checked for seek truth"
    assert z2.payload["judgement"]["seek truth"] == "doubts on seek truth"
    assert z1.env.provenance == "reported" and z1.env.actor.subject == "ed"
    decl = d.outlet()
    read = {k for c in decl.conditions for k in c.reads} | {
        k for m in decl.metric.metrics for k in m.beta
    }
    assert not read & {"judgement", "news_values", "reply"}


# The sketch's rules and roles


def test_an_issue_is_sent_only_once_reviewed():
    o = Outlet()
    o.move("ed", "propose", "i1", topic="harbour rezoning", news_values="relevance")
    o.move("wri", "draft", "i1")
    assert outcome(o.move("ed", "send", "i1", segment="paid")).startswith("refused")


def test_a_send_repeated_under_its_identity_actuates_once():
    o = Outlet()
    reviewed(o)
    first = o.move("ed", "send", "i1", identity="i1-weekly", segment="paid")
    token = o.world.record(("i1", "delivered"))[1]
    again = o.move("ed", "send", "i1", identity="i1-weekly", segment="paid")
    assert outcome(first) == outcome(again) == "applied delivered,email_status"
    assert o.world.record(("i1", "delivered"))[1] == token


def test_roles_split_the_moves_and_one_person_may_hold_all_three():
    o = Outlet()
    o.move("ed", "propose", "i1", topic="harbour rezoning", news_values="relevance")
    assert outcome(o.move("mar", "draft", "i1")).startswith("refused")
    o.move("mar", "post", "p1", text="A post")
    assert outcome(o.move("ed", "counts", "p1")).startswith(
        "refused"
    )  # the editor sees no post counts
    solo = Outlet()
    reviewed_by_solo = [
        solo.move("solo", "propose", "i2", topic="t", news_values="surprise"),
        solo.move("solo", "draft", "i2"),
        solo.move("solo", "review", "i2", judgement=JUDGEMENT),
        solo.move("solo", "send", "i2", segment="all"),
        solo.move("solo", "post", "p2", text="A post"),
    ]
    assert all(outcome(v).startswith("applied") for v in reviewed_by_solo)


def test_metrics_that_grow_are_stated_as_shortfalls_and_assessed_against_their_ranges():
    a = Outlet().move("ed", A_Y)["metric evaluation.metrics"]
    assert [round(x, 3) for x in a.values] == [0.037, 0.15, 200.0]
    assert a.within == (True, False, True)  # the regularity shortfall lies outside its range


def test_a_post_past_the_write_budget_warns_and_is_not_refused():
    v = Outlet(points=2).move("mar", "post", "p1", text="A post")
    assert outcome(v) == "applied cid,uri"
    assert "over_budget" in {name for _, name in v["state check.verdict"].warnings}


# Bad inputs are refused, never a crash (the 09:55 rule)


def test_bad_inputs_are_refused_not_crashed():
    o = Outlet()
    o.move("ed", "propose", "i1", topic="harbour rezoning", news_values="relevance")
    o.move("wri", "draft", "i1")
    bad = [
        o.move(
            "ed", "review", "i1", judgement={p: 4 for p in d.PRINCIPLES}
        ),  # scores are not reasons
        o.move("ed", "review", "i1", judgement={"seek truth": "ok"}),  # a principle missing
        o.move("ed", "propose", "i2", topic="", news_values="relevance"),
        o.move("mar", "post", "p1", text="   "),
        o.move("ed", "send", "i1", segment="everyone"),
        o.move("nobody", "propose", "i3", topic="t", news_values="v"),
        o.move("ed", "retract", "i1"),
        o.move("ed", "draft", "no-such-case"),
    ]
    assert all(isinstance(v["decide.decision"], ex.Refusal) for v in bad)
    assert o.log.entries("judged") == ()
