"""A catalogue game runs: eligibility amendment, with an empty roles slot and no ledger part.

Each test is named for what it shows, so that the functional requirements can cite it (D-4).
"""

import pytest
from functional import base, byoo
from functional.base import BASE, Act, HeldState, Permissible, Pos, Refusal, Shock, intact
from functional.evaluate import Evaluator, ValueTypeError
from functional.examples.eligibility import V1, Board, Eligibility, derive, initial
from functional.model import Binding, Filling, Tier, WrongTierError
from support.record import record, run

V2 = {"version": 2, "min_age": 18, "max_income": 36000, "intended": ("a4",)}  # a4 meant to change
BAD = {**V2, "min_age": 16}  # also lets a1 in, which it does not declare: one unexpected change
SAME = {**V1, "version": 2}  # changes no result
AMEND = ("ivy", "amend", "p1", {"draft": V2})
SUBMIT = ("ivy", "submit", "p1")
PASS = ("ivy", "review", "p1", {"verdict": "pass"})  # the author reviews their own amendment
FAIL = ("ivy", "review", "p1", {"verdict": "fail"})
RELEASE = ("ivy", "release", "p1")
TAKE_READING = ("oto", "a_y", None)
UNDETERMINED = ("state check", ("cannot be determined",), ("within_acceptable_range",))
OVER = ("state check", ("not admissible",), ("within_acceptable_range",))


def ask(who, action, case, params=None):
    draft = Act(action, case, params or {})
    return {
        "request": {"credential": f"tok-{who}", "draft": draft},
        "disturbance input": {"disturbance": Shock()},
        "receipt input": {"receipts": ()},
    }


def play(board, moves, x0=None):
    return run(board.binding(), x0 or initial(), [ask(*m) for m in moves], **BASE)


def decision(out):
    return out["reply.result"].decision


def refusals(out):
    d = decision(out)
    return d.refusals if isinstance(d, Refusal) else ()


def value(x, k):
    return x["world"][("p1", k)][0]


def test_the_eligibility_game_fills_every_slot_and_drops_its_null_ledger_part():
    binding = Board().binding()
    tiers = {t: {b.name for b in byoo.RESOLUTION.of_tier(t)} for t in Tier}
    assert set(binding.filling.fills) == tiers[Tier.CONCRETE]  # nothing abstract filled
    assert set(binding.binds) == tiers[Tier.BOUND]
    assert binding.filling.off == {"ledger", "C-K5", "C-K6", "C-K4:binding"}
    assert not binding.folded  # roles and metrics present: nothing folded to a constant
    dropped = {"ledger rules", "ledger pipeline"}
    assert binding.nulls == dropped
    resolution = binding.reduce()
    assert {b.name for b in resolution.blocks} == {b.name for b in byoo.RESOLUTION.blocks} - dropped
    gone = {"W-25", "W-43", "W-44", "W-45", "W-46"}
    assert set(resolution.wires) == {w for k, w in byoo.WIRES.items() if k not in gone}  # spec 4.8
    assert set(resolution.cross) == set(byoo.CROSS.values())


def test_an_amendment_moves_through_review_and_an_assessment_to_release():
    r = play(Board(), [AMEND, SUBMIT, PASS, RELEASE, TAKE_READING, RELEASE])
    assert [x["held"].sigma["p1"] for x in r.trajectory] == [
        None, Pos("amend"), Pos("review"), Pos("review", status="approved"),
        Pos("review", status="approved"), Pos("review", status="approved"),
        Pos("released", status="closed"),
    ]  # fmt: skip
    assert refusals(r.outputs[3]) == (UNDETERMINED,)  # no assessment yet
    kinds = [o and o.kind for o in (out["reply.result"].move_result for out in r.outputs)]
    assert kinds == ["applied", "applied", "applied", None, "applied", "applied"]
    written = [o and o.written for o in (out["reply.result"].move_result for out in r.outputs)]
    assert [bool(w) for w in written if w is not None] == [
        True,
        False,
        False,
        False,
        True,
    ]  # the assessment writes none
    assert r.trajectory[5]["held"].y == ((0.0,), 4)
    last = r.trajectory[-1]
    assert value(last, "released") == value(last, "draft") == V2  # δ marks the draft released
    assert value(last, "cases") == value(r.trajectory[0], "cases")  # the case set is fixed
    assert [x["held"].n for x in r.trajectory] == list(range(7))


def test_the_calculation_is_a_derived_fact_computed_behind_actuate_and_never_written():
    r = play(Board(), [AMEND, SUBMIT])
    before, after = (x["world"][("p1", "changed")] for x in r.trajectory[:2])
    assert before == (frozenset(), 1) and after == (frozenset({"a4"}), 2)
    w0, w1 = (x["world"] for x in r.trajectory[:2])
    moved = {k for k in w0.keys() | w1.keys() if w0.get(k) != w1.get(k)}
    assert moved == {("p1", "draft"), ("p1", "changed")}  # its one write, and what derives from it
    assert r.trajectory[2]["world"] == r.trajectory[1]["world"]  # submit writes nothing
    assert decision(r.outputs[1]).warnings == ()
    noop = play(Board(), [("ivy", "amend", "p1", {"draft": SAME}), SUBMIT])
    assert decision(noop.outputs[1]).warnings == (("not met", "changes_something"),)
    forced = play(Board(), [("ivy", "amend", "p1", {"draft": V2, "changed": frozenset()})])
    assert refusals(forced.outputs[0]) == (("intake", ("malformed draft",), ("amend",)),)


def test_a_changed_never_derived_is_the_unknown_mark_and_no_case_set_is_no_applicants():
    x = initial()
    world = {k: v for k, v in x["world"].items() if k[1] not in ("cases", "changed")}
    r = play(Board(), [AMEND, SUBMIT], {"world": world, "held": x["held"]})
    gone, seen = base.UnknownFact("an unknown fact: no record of 'changed'"), r.values[1]
    assert seen["observation.observation"][("p1", "changed")].value == gone
    assert r.values[0]["observation.observation"][("p1", "cases")].value == {}
    assert seen["decide.decision"].warnings == (("cannot be determined", "changes_something"),)
    assert seen["decide.decision"].reasons == {"changes_something": gone.reason}


def test_under_the_empty_roles_slot_every_verified_actor_holds_none_and_the_unverified_none():
    board = Board()
    r = play(board, [TAKE_READING, AMEND, ("zed", "submit", "p1"), SUBMIT])
    kept = record(board, r.values)
    by = {z.env.actor.subject: z.env.roles for z in kept if z.env.actor}
    assert by == {"ivy": frozenset({"none"}), "oto": frozenset({"none"})}  # claims or none
    assert board.tokens["tok-ivy"].claims and not board.tokens["tok-oto"].claims
    unverified = [z for z in kept if z.env.n == 2]
    assert unverified and all(z.env.actor is z.env.roles is None for z in unverified)
    assert refusals(r.outputs[2]) == (("identify", ("credential not verified",), ("credential",)),)
    assert ("role check", "an earlier stage ended the action") in decision(r.outputs[2]).skipped
    assert r.trajectory[3]["held"] == HeldState({"p1": Pos("amend")}, ((0.0,), 0), 3)
    assert "tok-" not in repr(kept)
    assert Eligibility().role_assignment({"actor": None}) == {"roles": None}


def test_the_author_may_review_and_release_their_own_amendment():
    board = Board()
    r = play(board, [AMEND, SUBMIT, PASS, TAKE_READING, RELEASE])
    assert all(isinstance(decision(o), Permissible) for o in r.outputs)
    actuations = [z for z in record(board, r.values) if z.env.kind == "actuation"]
    actuated = {z.payload["position"]: z.env.actor.subject for z in actuations}
    assert actuated[Pos("amend")] == actuated[Pos("review", status="approved")] == "ivy"
    assert actuated[Pos("released", status="closed")] == "ivy"  # no separation of duty: it runs


def test_the_release_guard_reads_only_the_measured_metric_and_needs_it_within_acceptable_range():
    inform = Board(Eligibility(rules={"amend": "inform only"}))
    moves = [("ivy", "amend", "p1", {"draft": BAD}), SUBMIT, PASS, TAKE_READING, RELEASE]
    moves += [FAIL, AMEND, SUBMIT, PASS, RELEASE, TAKE_READING, RELEASE]
    r = play(inform, moves)
    assert r.trajectory[4]["held"].y == ((1.0,), 3)
    assert refusals(r.outputs[4]) == (OVER,)  # one unexpected change, against ε = 0
    assert r.trajectory[6]["held"].sigma["p1"] == Pos("amend")  # a failed review re-enters amend
    assert refusals(r.outputs[9]) == (OVER,)  # fixed, but the last assessment still says 1
    assert r.trajectory[11]["held"].y == ((0.0,), 10)
    assert isinstance(decision(r.outputs[11]), Permissible)
    assert decision(r.outputs[11]).reads["index"] == {"y": 10}
    assert decision(r.outputs[11]).reads["tokens"] == {}  # the guard reads y alone, no variable
    ev, x = Evaluator(Board().binding(), **BASE), r.trajectory[11]
    later, _ = ev.resolve(
        x, ask(*TAKE_READING)
    )  # a new assessment actuates between the checks and actuation
    _, values = ev.resolve(x, ask(*RELEASE), late=later)
    assert (
        isinstance(values["decide.decision"], Permissible)
        and values["actuate.move_result"].kind == "stale"
    )


def test_the_elementwise_rule_refuses_an_amendment_that_raises_the_metric():
    board = Board()
    r = play(board, [AMEND, ("ivy", "amend", "p1", {"draft": BAD})])
    kept = record(board, r.values)
    estimates = [z.payload["estimate"] for z in kept if z.env.kind == "decision"]
    assert [e.delta for e in estimates] == [(0.0,), (1.0,)]
    assert estimates[1].l_hat == (1.0,)
    assert refusals(r.outputs[1]) == (("rule check", ("improvement rule broken",), ("amend",)),)
    assert value(r.trajectory[-1], "draft") == V2  # the refused draft was never written
    first = play(Board(), [("ivy", "amend", "p1", {"draft": BAD})])
    assert refusals(first.outputs[0]) == refusals(r.outputs[1])
    assert r.trajectory[-1]["held"].y is None  # an estimate is never written to X


def test_the_metric_reads_every_held_case_not_only_the_move_s():
    x = initial()
    world = {**x["world"], **{("p2", k): v for (_, k), v in x["world"].items()}}
    world[("p2", "draft")] = (BAD, 2)  # a second, unstarted case: one unexpected change
    x0 = {"world": derive(world), "held": HeldState({"p1": None, "p2": None})}
    board = Board()
    r = play(board, [AMEND, TAKE_READING], x0)
    estimate = next(
        z.payload["estimate"] for z in record(board, r.values) if z.env.kind == "decision"
    )
    assert estimate.l_hat == (1.0,) and estimate.delta == (0.0,)  # p2's change counts for p1's
    assert r.trajectory[-1]["held"].y == ((1.0,), 1)


def test_a_re_amendment_enters_no_stage_and_a_late_change_to_changed_makes_submit_stale():
    board = Board()
    r = play(board, [AMEND, ("ivy", "amend", "p1", {"draft": SAME})])
    kept = record(board, r.values)
    assert [z.env.kind for z in kept if z.env.n == 1] == ["decision", "actuation"]
    assert [o["reply.result"].move_result.written for o in r.outputs] == [("draft",)] * 2
    ev, x = Evaluator(Board().binding(), **BASE), r.trajectory[1]
    _, values = ev.resolve(x, ask(*SUBMIT), late=r.trajectory[2])  # changed moved after the check
    assert values["decide.decision"].reads["tokens"] == {("p1", "changed"): 2}
    assert values["actuate.move_result"].kind == "stale"


@pytest.mark.parametrize(
    "draft",
    [{k: v for k, v in V2.items() if k != "intended"}, "text", None, {**V2, "min_age": True}],
)
def test_intake_refuses_a_draft_value_outside_x_draft_as_malformed(draft):
    r = play(Board(), [("ivy", "amend", "p1", {"draft": draft})])
    assert refusals(r.outputs[0]) == (("intake", ("malformed draft",), ("amend",)),)
    assert r.trajectory[1]["world"] == r.trajectory[0]["world"]


def test_an_unsupported_rule_form_is_refused_when_the_game_is_declared():
    with pytest.raises(ValueError, match="directional"):
        Eligibility(rules={"amend": "directional"})


def test_an_assessment_is_refused_as_stale_when_a_draft_it_read_changes_before_it_actuates():
    ev, x = Evaluator(Board().binding(), **BASE), initial()
    later, _ = ev.resolve(x, ask(*AMEND))  # an amendment actuates between the checks and actuation
    _, values = ev.resolve(x, ask(*TAKE_READING), late=later)
    assert ("p1", "draft") in values["decide.decision"].reads[
        "tokens"
    ]  # the metric's reads, merged
    assert values["actuate.move_result"].kind == "stale" and values["advance.held"].y is None


def test_with_the_ledger_null_the_run_s_record_holds_every_event_and_its_entries_are_intact():
    board = Board()
    ev, x, kept = Evaluator(board.binding(), **BASE), initial(), []
    for m in [TAKE_READING, AMEND, ("zed", "submit", "p1"), SUBMIT, PASS, RELEASE]:
        x, values = ev.resolve(x, ask(*m))
        kept.append(values)
    entries = record(board, kept)
    assert [(z.env.kind, z.payload) for z in entries] == [
        (e.kind, e.payload) for v in kept for e in v["raise events.events"]
    ]
    assert ev.outputs == ("reply.result",)  # no ledger pipeline: nothing else leaves the resolution
    kinds = {"decision", "actuation", "stage entered", "measurement", "refusal"}
    assert {z.env.kind for z in entries} == kinds
    assert all(intact(z) and z.env.versions == {"eligibility amendment": "1"} for z in entries)


def test_a_fill_of_the_wrong_tier_is_refused_for_the_eligibility_game():
    f, binds = Eligibility().filling(), Board().binding().binds
    with pytest.raises(WrongTierError, match="'observation' is bound, not concrete"):
        Filling(f.base, f.by, {**f.fills, "observation": Board().observation}, f.null_parts)
    with pytest.raises(WrongTierError, match="'reply' is abstract, not concrete"):
        Filling(f.base, f.by, {**f.fills, "reply": Eligibility().advance}, f.null_parts)
    with pytest.raises(WrongTierError, match="'role check' is concrete, not bound"):
        Binding(f, "board", {**binds, "role check": Eligibility().role_check})


@pytest.mark.parametrize(
    ("block", "out"),
    [
        ("role assignment", {"roles": {"none"}}),  # a set, not a frozenset
        ("oracle calls", {"raw": [0]}),
    ],
)
def test_a_fill_giving_a_wrong_type_is_refused_at_its_port_for_the_eligibility_game(block, out):
    board, f = Board(), Eligibility().filling()
    binds = dict(board.binding().binds)
    fills = dict(f.fills)
    (binds if block in binds else fills)[block] = lambda i: out
    bad = Binding(Filling(f.base, f.by, fills, f.null_parts, f.null_couplings), "board", binds)
    with pytest.raises(ValueTypeError, match=f"{block}.{next(iter(out))}"):
        run(bad, initial(), [ask(*AMEND)], **BASE)


def test_a_metric_over_an_unknown_fact_is_not_measured_and_reads_cannot_be_determined():
    """C-P2.6, the mark planted in the questions (no sensor gives one to a metric's input): with its reason."""
    mark = base.UnknownFact("an unknown fact: no record of 'draft'")
    q = base.Questions(({"p1": {"cases": {}, "draft": mark, "released": V1}},), None, {})
    board = Board(measure=lambda v: pytest.fail("the measure was called"))
    m = Eligibility().metric_evaluation(board.oracle_calls({"questions": q}))["metrics"]
    assert (m.kinds, m.names, m.reasons) == (
        ("cannot be determined",),
        ("unexpected changes",),
        {"unexpected changes": mark.reason},
    )
