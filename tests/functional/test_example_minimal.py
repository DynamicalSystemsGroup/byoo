"""Section 4.8's minimal class runs: a synthetic document review, its refusals, record and bad games.

Each test is named for what it shows, so that the functional requirements can cite it (D-4).
"""

import pytest
from functional import byoo
from functional.evaluate import Evaluator, MissingFillError, run
from functional.examples import BASE, Act, HeldState, Permit, Pos, Refusal, Shock
from functional.examples.minimal import Desk, Review

X0 = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
TO_REVIEW = [("ana", "write", "c1", {"text": "A first draft"})]
TO_REVIEW += [("ana", "write", "c1", {"text": "A first draft", "submit": True})]


def ask(who, action, case, params=None, shock=None):
    draft = Act(action, case, params or {})
    return {
        "request": {"credential": f"tok-{who}", "draft": draft},
        "disturbance input": {"disturbance": shock or Shock()},
    }


def play(desk, moves, x0=X0):
    return run(desk.binding(), x0, [ask(*m) for m in moves], **BASE)


def decision(out):
    return out["reply.result"].decision


def test_a_case_moves_through_its_stages_and_lands_its_writes():
    accept = ("ben", "decide", "c1", {"verdict": "accept", "note": "Fine"})
    r = play(Desk(), [*TO_REVIEW, accept])
    stages = [x["held"].sigma["c1"] for x in r.trajectory]
    assert stages == [None, Pos("drafting"), Pos("review"), Pos("accepted", status="closed")]
    assert {k: v for k, (v, _) in r.trajectory[-1]["world"].items()} == {
        ("c1", "text"): "A first draft",
        ("c1", "note"): "Fine",
    }
    assert [o["reply.result"].answer.kind for o in r.outputs] == ["landed"] * 3
    assert all(x["held"].sigma["c2"] is None for x in r.trajectory)  # no other case moves


def test_a_stage_is_re_entered_and_a_should_not_guard_only_warns():
    long = "x" * 300
    moves = [*TO_REVIEW, ("ben", "decide", "c1", {"verdict": "revise"})]
    r = play(Desk(), [*moves, ("ana", "write", "c1", {"text": long}), ("ana", "write", "c1", {})])
    assert r.trajectory[3]["held"].sigma["c1"] == Pos("drafting")
    assert decision(r.outputs[-1]).warnings == ("too_long",)


@pytest.mark.parametrize(
    ("move", "check", "kinds"),
    [
        (("zed", "write", "c1", {"text": "t"}), "identify", ("credential not verified",)),
        (("ana", "write", "c9", {"text": "t"}), "intake", ("case not held",)),
        (("ana", "publish", "c1", {}), "intake", ("undeclared action",)),
        (("ana", "write", "c1", {"colour": "red"}), "intake", ("malformed draft",)),
        (("ana", "decide", "c2", {"verdict": "accept"}), "state check", ("not afforded",)),
        (("ben", "decide", "c1", {"verdict": "accept", "edit": "y"}), "state check", ("not permitted",)),
    ],
)
def test_each_refusal_is_typed_named_and_moves_nothing(move, check, kinds):
    r = play(Desk(), [*TO_REVIEW, move])
    d = decision(r.outputs[-1])
    assert isinstance(d, Refusal) and d.refusals[0][:2] == (check, kinds)
    assert r.trajectory[-1] == r.trajectory[-2]
    if check in ("intake", "identify"):  # the action ends: later checks are not evaluated
        assert ("state check", "an earlier stage ended the action") in d.skipped


def test_a_false_guard_refuses_as_not_permitted():
    empty = [("ana", "write", "c2", {"text": ""}), ("ana", "write", "c2", {"submit": True})]
    r = play(Desk(), [*empty, ("ben", "decide", "c2", {"verdict": "accept"})])
    d = decision(r.outputs[-1])
    assert d.refusals == (("state check", ("not permitted",), ("has_text",)),)
    assert r.trajectory[-1]["held"].sigma["c2"] == Pos("review")


def test_land_refuses_as_stale_when_outside_change_moves_a_read_token():
    edit = Shock({("c1", "text"): "Changed outside"})
    r = play(Desk(), TO_REVIEW)
    x, y = r.trajectory[-1], None
    y = run(Desk().binding(), x, [ask("ben", "decide", "c1", {"verdict": "accept"}, edit)], **BASE)
    out, last = y.outputs[-1]["reply.result"], y.trajectory[-1]
    assert isinstance(out.decision, Permit) and out.answer.kind == "stale"
    assert last["held"] == x["held"] and last["world"][("c1", "text")][0] == "Changed outside"


def test_interleaved_checks_on_a_stale_listing_are_refused_as_stale_and_match_the_serial_run():
    desk = Desk()
    x2 = play(desk, TO_REVIEW).trajectory[-1]
    ben = ask("ben", "decide", "c1", {"verdict": "accept"})
    x3 = run(desk.binding(), x2, [ben], **BASE).trajectory[-1]
    ev = Evaluator(desk.binding(), **BASE)
    ana = ask("ana", "decide", "c1", {"verdict": "revise"})
    x4, values = ev.step(x2, ana, late=x3)  # ana's checks read x2; her landing meets x3 (DEP-11)
    assert isinstance(values["decide.decision"], Permit)
    assert values["land.answer"].kind == "stale" and x4 == x3
    _, serial = ev.step(x3, ana)  # the same proposal on the current state: its own checks refuse
    assert serial["decide.decision"].refusals[0][1] == ("not afforded",)


def test_the_measurement_does_not_exist_with_a_null_metric():
    r = play(Desk(), [("ana", "a_y", None, {})])
    assert decision(r.outputs[0]).refusals[0][:2] == ("intake", ("undeclared action",))
    assert r.trajectory[-1]["held"].y is None  # Y_∅ = {∅}


def test_with_verbose_on_every_event_and_every_landing_is_persisted():
    desk = Desk()
    r = play(desk, [*TO_REVIEW, ("zed", "write", "c1", {})])
    landed = sum(o["reply.result"].answer is not None for o in r.outputs)
    assert [e.kind for e in desk.store].count("landing") == landed == 2
    assert desk.store == [e for o in r.outputs for e in o["verbose persistence.entries"]]
    assert all(e.roles == frozenset({"none"}) for e in desk.store)
    assert {e.actor.subject for e in desk.store if e.actor} == {"ana"}
    assert "tok-" not in repr(r.outputs)  # the credential is never kept


def test_with_verbose_off_and_no_rules_nothing_is_persisted_and_the_writes_are_the_record():
    desk = Desk(verbose=False)
    r = play(desk, TO_REVIEW)
    assert desk.store == [] and all(set(o) == {"reply.result"} for o in r.outputs)
    assert r.trajectory[-1]["world"][("c1", "text")][0] == "A first draft"


def test_the_positions_only_variant_runs_and_no_action_writes():
    desk = Desk(Review(coupled=False))
    r = play(desk, [*TO_REVIEW, ("ben", "decide", "c1", {"verdict": "accept"})])
    assert r.trajectory[-1]["held"].sigma["c1"] == Pos("accepted", status="closed")
    assert r.trajectory[-1]["world"] == {}
    assert {o["reply.result"].answer.kind for o in r.outputs} == {"no write"}
    assert "observation" not in {w.target_port for w in desk.binding().reduce().wires}


def never(belief):
    return False


def test_a_bad_game_runs_every_proposal_refused_and_the_record_still_kept():
    desk = Desk(Review(guards={"write": (("MUST", never),), "decide": (("MUST", never),)}))
    r = play(desk, [*TO_REVIEW, ("ben", "decide", "c1", {"verdict": "accept"})])
    assert all(isinstance(decision(o), Refusal) for o in r.outputs)
    assert all(x == X0 for x in r.trajectory)
    assert [e.kind for e in desk.store] == ["decision", "refusal"] * 3


def test_the_word_fills_of_byoo_minimal_cannot_run():
    with pytest.raises(MissingFillError):
        Evaluator(byoo.minimal(), **BASE)
