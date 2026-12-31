"""Section 4.8's minimal game runs: a synthetic document review, its refusals, record and bad games.

Each test is named for what it shows, so that the functional requirements can cite it (D-4).
"""

import pytest
from functional import byoo
from functional.base import BASE, Act, HeldState, Permissible, Pos, Refusal, Shock, intact
from functional.evaluate import Evaluator, MissingFillError
from functional.examples.minimal import GUARDS, Desk, Review
from functional.model import Tier
from support.hookup import with_persisting_hookup
from support.record import record, run

X0 = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
TO_REVIEW = [("ana", "write", "c1", {"text": "A first draft"})]
TO_REVIEW += [("ana", "write", "c1", {"text": "A first draft", "submit": True})]
ENDED = "an earlier stage ended the action"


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


def same(x, y):
    """The same world and positions, whatever the index."""
    return x["world"] == y["world"] and x["held"].sigma == y["held"].sigma


@pytest.mark.parametrize(
    ("desk", "hooked", "null"),
    [
        (Desk(), True, ()),
        (Desk(), False, ()),
        (Desk(Review(coupled=False)), True, ("C-K2",)),
    ],
)
def test_each_variant_fills_every_slot_and_reduces_to_section_4_8_s_resolution(desk, hooked, null):
    binding, spec = desk.binding(), byoo.minimal(null_couplings=null)
    if not hooked:
        binding = with_persisting_hookup(binding, None)
        spec = with_persisting_hookup(spec, None)
    tiers = {t: {b.name for b in byoo.RESOLUTION.of_tier(t)} for t in Tier}
    assert set(binding.filling.fills) == tiers[Tier.CONCRETE]
    assert set(binding.binds) == tiers[Tier.BOUND]
    ours, theirs = binding.reduce(), spec.reduce()
    assert [b.name for b in ours.blocks] == [b.name for b in theirs.blocks]
    assert set(ours.wires) == set(theirs.wires) and set(ours.cross) == set(theirs.cross)


def test_a_case_moves_through_its_stages_and_actuates_its_writes():
    accept = ("ben", "decide", "c1", {"verdict": "accept", "note": "Fine"})
    r = play(Desk(), [*TO_REVIEW, accept])
    stages = [x["held"].sigma["c1"] for x in r.trajectory]
    assert stages == [None, Pos("drafting"), Pos("review"), Pos("accepted", status="closed")]
    assert [x["held"].n for x in r.trajectory] == [0, 1, 2, 3]
    assert {k: v for k, (v, _) in r.trajectory[-1]["world"].items()} == {
        ("c1", "text"): "A first draft",
        ("c1", "note"): "Fine",
    }
    assert [o["reply.result"].move_result.kind for o in r.outputs] == ["applied"] * 3
    assert all(x["held"].sigma["c2"] is None for x in r.trajectory)  # no other case moves


def test_a_stage_is_re_entered_and_a_should_not_guard_only_warns():
    moves = [*TO_REVIEW, ("ben", "decide", "c1", {"verdict": "revise"})]
    moves += [("ana", "write", "c1", {"text": "x" * 300}), ("ana", "write", "c1", {"submit": True})]
    r = play(Desk(), moves)
    assert decision(r.outputs[0]).warnings == (("cannot be determined", "too_long"),)
    assert r.trajectory[3]["held"].sigma["c1"] == Pos("drafting")  # re-entered
    assert decision(r.outputs[-1]).warnings == (("not met", "too_long"),)
    last = r.outputs[-1]["reply.result"].move_result
    assert last.kind == "applied" and last.written == ()  # the warned move writes nothing
    assert r.trajectory[-1]["held"].sigma["c1"] == Pos("review")


@pytest.mark.parametrize(
    ("move", "refusals"),
    [
        (("zed", "write", "c1", {"text": "t"}), ("identify", ("credential not verified",), ("credential",))),
        (("ana", "write", "c9", {"text": "t"}), ("intake", ("case not held",), ("write",))),
        (("ana", "publish", "c1", {}), ("intake", ("undeclared action",), ("publish",))),
        (("ana", "write", "c1", {"colour": "red"}), ("intake", ("malformed draft",), ("write",))),
        (
            ("ana", "decide", "c2", {"verdict": "accept"}),
            ("state check", ("not afforded", "not admissible", "cannot be determined"), ("decide", "note", "has_text")),
        ),
        (("ben", "decide", "c1", {"verdict": "accept", "edit": "y"}), ("state check", ("not admissible",), ("text",))),
    ],
)  # fmt: skip
def test_each_refusal_is_typed_named_and_moves_nothing(move, refusals):
    r = play(Desk(), [*TO_REVIEW, move])
    d = decision(r.outputs[-1])
    assert isinstance(d, Refusal) and d.refusals == (refusals,)
    assert "t" not in {n for _, _, names in d.refusals for n in names}  # names, never values
    assert same(r.trajectory[-1], r.trajectory[-2])
    later = {"intake": ["identify"], "identify": []}.get(refusals[0])
    if (
        later is not None
    ):  # the action ended: every later check, null-filled ones too, not evaluated
        checks = [*later, "role check", "state check", "rule check"]
        assert d.skipped == tuple((c, ENDED) for c in checks)


def test_a_false_guard_refuses_as_not_admissible():
    empty = [("ana", "write", "c2", {"text": ""}), ("ana", "write", "c2", {"submit": True})]
    r = play(Desk(), [*empty, ("ben", "decide", "c2", {"verdict": "accept"})])
    d = decision(r.outputs[-1])
    assert d.refusals == (("state check", ("not admissible",), ("has_text",)),)
    assert r.trajectory[-1]["held"].sigma["c2"] == Pos("review")


def test_actuate_refuses_as_stale_when_outside_change_moves_a_read_token():
    edit = Shock({("c1", "text"): "Changed outside"})
    x = play(Desk(), TO_REVIEW).trajectory[-1]
    y = run(Desk().binding(), x, [ask("ben", "decide", "c1", {"verdict": "accept"}, edit)], **BASE)
    out, last = y.outputs[-1]["reply.result"], y.trajectory[-1]
    assert isinstance(out.decision, Permissible) and out.move_result.kind == "stale"
    assert last["held"].sigma == x["held"].sigma
    assert last["world"][("c1", "text")][0] == "Changed outside"  # w(ξ), never overwritten


def test_actuate_refuses_as_stale_when_outside_change_creates_a_record_read_as_absent():
    create = Shock({("c1", "text"): "Made outside"})
    r = run(Desk().binding(), X0, [ask("ana", "write", "c1", {"text": "Mine"}, create)], **BASE)
    assert decision(r.outputs[0]).reads["tokens"] == {("c1", "text"): 0}
    assert r.outputs[0]["reply.result"].move_result.kind == "stale"
    assert r.trajectory[-1]["world"] == {("c1", "text"): ("Made outside", 1)}


def test_actuate_gives_cannot_be_determined_when_the_systems_of_record_do_not_answer_and_nothing_moves():
    x = play(Desk(), TO_REVIEW).trajectory[-1]
    silent = Shock(disposition="no answer")
    y = run(
        Desk().binding(), x, [ask("ben", "decide", "c1", {"verdict": "accept"}, silent)], **BASE
    )
    out, last = y.outputs[-1]["reply.result"], y.trajectory[-1]
    assert isinstance(out.decision, Permissible) and out.move_result.kind == "cannot be determined"
    assert same(last, x) and last["held"].y == x["held"].y  # σ, y and ξ as they were


def test_interleaved_checks_on_a_stale_listing_are_refused_as_stale_and_match_the_serial_run():
    desk = Desk()
    x2 = play(desk, TO_REVIEW).trajectory[-1]
    ben = ask("ben", "decide", "c1", {"verdict": "accept"})
    x3 = run(desk.binding(), x2, [ben], **BASE).trajectory[-1]
    ev = Evaluator(desk.binding(), **BASE)
    ana = ask("ana", "decide", "c1", {"verdict": "revise"})
    x4, values = ev.resolve(
        x2, ana, late=x3
    )  # ana's checks read x2; her actuation meets x3 (DEP-11)
    assert isinstance(values["decide.decision"], Permissible)
    assert values["actuate.move_result"].kind == "stale" and same(
        x4, x3
    )  # as the serial run of ben's
    _, serial = ev.resolve(x3, ana)  # the same move on the current state: its own checks refuse
    assert "not afforded" in serial["decide.decision"].refusals[0][1]


def test_proposition_3_two_interleaved_actuations_match_the_serial_run_of_the_actuated_moves():
    desk = Desk()
    drafts = [("ana", "write", c, {"text": t}) for c, t in (("c1", "One"), ("c2", "Two"))]
    x = play(desk, drafts).trajectory[-1]  # both cases at drafting
    ana = ask("ana", "write", "c1", {"text": "One, revised"})  # one write, position kept
    refused = ask("ben", "decide", "c1", {"verdict": "accept"})  # not afforded at drafting
    ben = ask("ben", "write", "c2", {"text": "Two, revised"}, Shock({("c2", "note"): "outside"}))
    ev = Evaluator(desk.binding(), **BASE)
    xa, a = ev.resolve(x, ana)
    xr, r = ev.resolve(xa, refused)
    xb, b = ev.resolve(
        x, ben, late=xr
    )  # ben's checks read x, before ana actuated; his actuation meets xr
    assert a["actuate.move_result"].kind == b["actuate.move_result"].kind == "applied"
    assert a["actuate.move_result"].written and b["actuate.move_result"].written
    assert isinstance(r["decide.decision"], Refusal)
    serial = run(desk.binding(), x, [ana, ben], **BASE).trajectory[-1]  # the actuated, in order
    assert xb["world"] == serial["world"] and xb["held"].sigma == serial["held"].sigma
    assert xb["held"].y == serial["held"].y
    assert xb["held"].n - 1 == serial["held"].n  # n up to renumbering of the refused resolution


def c2_unstarted(x):
    return x.positions.get("c2") is None


def test_an_actuation_on_another_case_a_guard_read_makes_the_permissible_decision_stale():
    desk = Desk(Review(guards={**GUARDS, "decide": (("MUST", c2_unstarted),)}))
    ev = Evaluator(desk.binding(), **BASE)
    x2 = play(desk, TO_REVIEW).trajectory[-1]
    x3, _ = ev.resolve(x2, ask("ana", "write", "c2", {"text": "Another"}))  # c2 starts
    _, values = ev.resolve(x2, ask("ben", "decide", "c1", {"verdict": "accept"}), late=x3)
    assert values["decide.decision"].reads["positions"] == x2["held"].sigma  # every position read
    assert values["actuate.move_result"].kind == "stale"


def test_the_assessment_does_not_exist_with_a_null_metric():
    binding = Desk().binding()
    assert {"measure inputs", "oracle calls", "metric evaluation", "rule check"} <= binding.folded
    resolution = binding.reduce()
    assert byoo.WIRES["W-20"] not in resolution.wires and byoo.WIRES["W-30"] not in resolution.wires
    r = play(Desk(), [("ana", "a_y", None, {})])
    assert decision(r.outputs[0]).refusals == (("intake", ("undeclared action",), ("a_y",)),)
    assert r.trajectory[-1]["held"].y is None  # Y_∅ = {∅}


def test_with_a_persisting_hookup_bound_every_event_and_every_actuation_is_persisted():
    desk = Desk()
    ev, x, raised, outs = Evaluator(desk.binding(), **BASE), X0, [], []
    for move in [*TO_REVIEW, ("zed", "write", "c1", {})]:
        x, values = ev.resolve(x, ask(*move))
        raised += values["raise events.events"]
        outs.append(values)
    assert desk.store == [z for v in outs for z in v["verbose persistence.entries"]]
    assert [z.payload for z in desk.store] == [e.payload for e in raised]  # every event, whole
    assert all(intact(z) and z.env.versions == {"document review": "1"} for z in desk.store)
    store = [z.env for z in desk.store]  # each envelope names the kind, index, actor and roles
    actuated = sum(v["actuate.move_result"] is not None for v in outs)
    assert [e.kind for e in store].count("actuation") == actuated == 2
    assert [e.n for e in store if e.kind == "decision"] == [0, 1, 2]
    verified = [e for e in store if e.actor]
    assert {e.actor.subject for e in verified} == {"ana"}
    assert all(e.roles == frozenset({"none"}) for e in verified)
    assert all(e.roles is None for e in store if not e.actor)  # zed: no actor, no roles
    kept = [v[k] for v in outs for k in v if not k.startswith("request.")]
    assert "tok-" not in repr(kept)  # the credential is never kept past identify


def test_with_no_persisting_hookup_bound_and_no_rules_nothing_is_persisted_and_the_writes_are_the_record():
    desk = Desk()
    unbound = with_persisting_hookup(desk.binding(), None)
    r = run(unbound, X0, [ask(*m) for m in TO_REVIEW], **BASE)
    assert desk.store == [] and all(set(o) == {"reply.result"} for o in r.outputs)
    assert r.trajectory[-1]["world"][("c1", "text")][0] == "A first draft"


def test_the_positions_only_variant_runs_and_no_action_writes():
    desk = Desk(Review(coupled=False))
    r = play(desk, [*TO_REVIEW, ("ben", "decide", "c1", {"verdict": "accept"})])
    assert r.trajectory[-1]["held"].sigma["c1"] == Pos("accepted", status="closed")
    assert r.trajectory[-1]["world"] == {}
    assert {o["reply.result"].move_result.kind for o in r.outputs} == {"applied"}
    assert {o["reply.result"].move_result.written for o in r.outputs} == {()}  # none writes
    assert "observation" not in {w.target_port for w in desk.binding().reduce().wires}


def never(belief):
    return False


def test_a_bad_game_runs_every_move_refused_and_the_record_still_kept():
    desk = Desk(Review(guards={"write": (("MUST", never),), "decide": (("MUST", never),)}))
    r = play(desk, [*TO_REVIEW, ("ben", "decide", "c1", {"verdict": "accept"})])
    assert all(isinstance(decision(o), Refusal) for o in r.outputs)
    assert all(same(x, X0) for x in r.trajectory)
    assert [z.env.kind for z in record(desk, r.values)] == ["decision", "refusal"] * 3


def test_the_word_fills_of_byoo_minimal_cannot_run():
    with pytest.raises(MissingFillError, match="no callable fill"):
        Evaluator(byoo.minimal(), **BASE)
