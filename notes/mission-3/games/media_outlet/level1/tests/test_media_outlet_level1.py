"""WP40-G3.1: the media outlet at level 1, played on the base alone; each test is named by what it shows."""

from dataclasses import replace

import media_outlet as m

JUDGEMENT = {p: f"checked for {p}" for p in m.PRINCIPLES}


def reviewed(play) -> list[str]:
    return [
        play("tok-ed", "propose", "i1", topic="harbour vote", news_values="relevance, conflict"),
        play("tok-wri", "draft", "i1"),
        play("tok-ed", "review", "i1", judgement=JUDGEMENT),
    ]


# The core at level 1 (R-4)


def test_editorial_move_takes_an_issue_through_its_stages_to_sent():
    play = m.rig()
    said = [*reviewed(play), play("tok-ed", "send", "i1", segment="paid")]
    assert said == [
        "admitted and applied; i1 is proposed",
        "admitted and applied; i1 is drafted",
        "admitted and applied; i1 is reviewed",
        "admitted and applied; i1 is sent",
    ]
    assert (
        play("tok-ed", "assess", "i1", reply="a reader queried the date")
        == "admitted and applied; i1 is assessed"
    )


def test_marketing_move_posts():
    play = m.rig()
    assert (
        play("tok-mar", "post", "p1", text="This week: the harbour vote")
        == "admitted and applied; p1 is posted"
    )
    assert play("tok-mar", "post", "p1", text="again") == "refused (not afforded); p1 is posted"


# The sketch's rules


def test_an_issue_is_sent_only_once_reviewed():
    play = m.rig()
    play("tok-ed", "propose", "i1", topic="harbour vote", news_values="relevance")
    play("tok-wri", "draft", "i1")
    assert play("tok-ed", "send", "i1", segment="paid") == "refused (not afforded); i1 is drafted"


def test_an_issue_is_sent_once_and_a_repeat_under_its_identity_resolves_once():
    play = m.rig()
    reviewed(play)
    first = play("tok-ed", "send", "i1", identity="i1-weekly", segment="paid")
    assert play("tok-ed", "send", "i1", identity="i1-weekly", segment="paid") == first
    assert play("tok-ed", "send", "i1", segment="paid") == "refused (not afforded); i1 is sent"


# Bad inputs are refused, never a crash (the 09:55 rule)


def test_bad_inputs_are_refused_not_crashed():
    play = m.rig()
    play("tok-ed", "propose", "i1", topic="harbour vote", news_values="relevance")
    play("tok-wri", "draft", "i1")
    bad = [
        play("tok-ed", "review", "i1", judgement=dict.fromkeys(m.PRINCIPLES, 4)),  # scores
        play("tok-ed", "review", "i1", judgement={"seek truth": "two sources"}),  # one missing
        play("tok-ed", "propose", "i2", topic="", news_values="relevance"),
        play("tok-mar", "post", "p1", text="   "),
        play("tok-ed", "propose", "i2", topic="t", news_values="v", extra=1),
        play("tok-nobody", "propose", "i2", topic="t", news_values="v"),
        play("tok-ed", "retract", "i1"),
        play("tok-ed", "draft", "no-such-case"),
        play("tok-ed", "draft", ["i1"]),  # a case that is not text
        play("tok-mar", "post", "i2", text="an issue is not a post"),
        play("tok-ed", "propose", "p2", topic="t", news_values="v"),
    ]
    assert all(s.startswith("refused") for s in bad), bad
    assert play("tok-ed", "send", "i1", segment="everyone").startswith("refused")


# How a move ended, said whatever the base gives back (WP40-L1b)


def test_the_line_says_how_the_move_ended_and_with_no_result_the_decision_alone(monkeypatch):
    post = ("tok-mar", "post", "p1")
    assert m.rig()(*post, text="This week") == "admitted and applied; p1 is posted"

    class NoResult(m.Evaluator):  # a base that reports no move result yet
        def resolve(self, state, inputs):
            state, seen = super().resolve(state, inputs)
            reply = replace(seen["reply.result"], move_result=None)
            return state, {**seen, "actuate.move_result": None, "reply.result": reply}

    monkeypatch.setattr(m, "Evaluator", NoResult)
    assert m.rig()(*post, text="This week") == "admitted; p1 is posted"


def test_a_refusal_with_no_reason_says_refused_not_a_crash(monkeypatch):
    monkeypatch.setattr(m, "identify", lambda request: {"actor": None, "verdict": m.base.SKIPPED})
    assert m.rig()("tok-mar", "post", "p1", text="This week") == "refused; p1 is not begun"


def test_a_case_given_as_a_list_is_refused_with_no_stage_to_show():
    assert m.rig()("tok-ed", "draft", ["i1"]) == "refused (malformed draft)"
