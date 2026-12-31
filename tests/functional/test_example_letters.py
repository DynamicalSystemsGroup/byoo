"""The letter-of-support game runs: every part and every coupling present, on the evaluator.

Each test is named for what it shows, so that the functional requirements can cite it (D-4).
"""

import pytest
from functional import byoo
from functional.base import BASE, Act, HeldState, Permissible, Pos, Refusal, Shock
from functional.evaluate import Evaluator, ValueTypeError
from functional.examples.letters import GRANTS, Letters, Office, upsilon
from functional.model import Binding, Filling, Tier, WrongTierError
from support.hookup import with_persisting_hookup
from support.record import record, run

X0 = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
FULL = {"purpose": "Why", "evidence": "What", "commitment": "How"}
TO_SIGNING = [
    ("rae", "open", "c1", {"request": "A letter for a grant"}),
    ("rae", "submit", "c1"),
    ("dov", "write", "c1", {"draft": FULL}),
    ("dov", "finish", "c1"),
]
SIGN = ("sol", "sign", "c1", {"signature": "S. O. L."})
TAKE_READING = ("sol", "a_y", None)
SEND = ("sol", "send", "c1")
NO_ROLE = ("role check", ("not permissible to the role",), ("sign",))


def ask(who, action, case, params=None, shock=None):
    draft = Act(action, case, params or {})
    return {
        "request": {"credential": f"tok-{who}", "draft": draft},
        "disturbance input": {"disturbance": shock or Shock()},
    }


def play(office, moves, x0=X0):
    return run(office.binding(), x0, [ask(*m) for m in moves], **BASE)


def decision(out):
    return out["reply.result"].decision


def refusals(out):
    d = decision(out)
    return d.refusals if isinstance(d, Refusal) else ()


def estimates(office, r, n):
    """The estimate the decision event of index n carries, from the record of the run ``r``."""
    decisions = [z for z in record(office, r.values) if z.env.kind == "decision"]
    return [z.payload["estimate"] for z in decisions if z.env.n == n]


@pytest.mark.parametrize("hooked", [True, False])
def test_the_letters_game_fills_every_slot_and_its_reduction_keeps_every_block(hooked):
    binding = Office().binding()
    if not hooked:
        binding = with_persisting_hookup(binding, None)
    tiers = {t: {b.name for b in byoo.RESOLUTION.of_tier(t)} for t in Tier}
    assert set(binding.filling.fills) == tiers[Tier.CONCRETE]  # nothing abstract filled
    assert set(binding.binds) == tiers[Tier.BOUND]
    assert all(callable(f) for f in binding.filling.fills.values())
    assert not binding.filling.off and not binding.folded  # every part and coupling present
    resolution, dropped = binding.reduce(), set() if hooked else {"verbose persistence"}
    assert {b.name for b in resolution.blocks} == {b.name for b in byoo.RESOLUTION.blocks} - dropped
    assert set(resolution.wires) == {
        w for w in byoo.RESOLUTION.wires if w.target.name not in dropped
    }
    assert set(resolution.cross) == set(byoo.RESOLUTION.cross)


def test_a_letter_moves_from_request_to_sent_within_the_declared_dynamics():
    r = play(Office(), [*TO_SIGNING, SIGN, TAKE_READING, SEND])
    assert [x["held"].sigma["c1"] for x in r.trajectory] == [
        None, Pos("intake"), Pos("drafting"), Pos("drafting"), Pos("signing"), Pos("signing"),
        Pos("signing"), Pos("sent", status="closed"),
    ]  # fmt: skip
    assert all(isinstance(decision(o), Permissible) for o in r.outputs)
    kinds = [o["reply.result"].move_result.kind for o in r.outputs]
    assert kinds == ["applied"] * 7
    # what the moves wrote tells them apart: the stage entries and the assessment write nothing
    assert [bool(o["reply.result"].move_result.written) for o in r.outputs] == [
        True, False, True, False, True, False, False,
    ]  # fmt: skip
    assert {k: v for k, (v, _) in r.trajectory[-1]["world"].items()} == {
        ("c1", "request"): "A letter for a grant",
        ("c1", "draft"): FULL,
        ("c1", "signature"): "S. O. L.",
    }
    assert r.trajectory[-1]["held"].y == ((0.0, 5.0), 5)
    assert decision(r.outputs[5]).metrics.within == (True, False)  # against ε = (0, 0)
    assert [x["held"].n for x in r.trajectory] == list(range(8))
    assert all(upsilon(a["world"], b["world"]) for a, b in zip(r.trajectory, r.trajectory[1:]))
    empty = play(Office(), [("rae", "open", "c1", {"request": ""})])  # Aff_S keeps writes in Υ_D
    assert refusals(empty.outputs[0]) == (("state check", ("not afforded",), ("open",)),)


def test_the_signer_may_sign_only_at_the_signing_stage():
    early = play(Office(), [*TO_SIGNING[:3], SIGN])
    assert NO_ROLE in refusals(early.outputs[-1])
    assert isinstance(decision(play(Office(), [*TO_SIGNING, SIGN]).outputs[-1]), Permissible)
    drafter = play(Office(), [*TO_SIGNING, ("dov", "sign", "c1", {"signature": "D"})])
    assert refusals(drafter.outputs[-1]) == (NO_ROLE,)  # afforded, but no grant of the drafter's
    anywhere = Letters(grants=GRANTS - {("signer", "sign", "signing")} | {("signer", "sign", "*")})
    loose = play(Office(anywhere), [*TO_SIGNING[:3], SIGN])
    process = ("state check", ("not afforded", "not admissible"), ("sign", "signature"))
    assert refusals(loose.outputs[-1]) == (process,)  # stage-free: only the process refuses


def test_a_metric_reading_positions_changes_as_the_case_moves():
    moves = [
        TAKE_READING,
        TO_SIGNING[0],
        TAKE_READING,
        TO_SIGNING[1],
        TAKE_READING,
        *TO_SIGNING[2:],
        TAKE_READING,
    ]
    moves += [SIGN, TAKE_READING, SEND, TAKE_READING]
    r = play(Office(), moves)
    measured = [x["held"].y[0] for x, m in zip(r.trajectory[1:], moves) if m == TAKE_READING]
    assert measured == [(0, 8), (4, 7), (4, 6), (1, 5), (0, 5), (0, 4)]  # (missing parts, to go)


def test_the_assessment_actuates_writes_y_and_its_event_carries_y_plus():
    office = Office()
    r = play(office, [*TO_SIGNING, TAKE_READING])
    out, before, after = r.outputs[-1]["reply.result"], r.trajectory[-2], r.trajectory[-1]
    assert isinstance(out.decision, Permissible) and out.decision.metrics.values == (1.0, 5.0)
    assert out.move_result.kind == "applied" and out.move_result.written == ()
    assert after["held"].y == ((1.0, 5.0), 4) and before["held"].y is None
    assert after["world"] == before["world"] and after["held"].sigma == before["held"].sigma
    assert out.decision.metrics.within == (False, False)
    assert out.decision.reads["tokens"][("c2", "draft")] == 0  # an absent record, read as token 0
    [z] = [z for z in record(office, r.values) if z.env.kind == "measurement"]
    assert z.env.case is None and z.env.n == 4 and z.payload["y"] == ((1.0, 5.0), 4)
    by_drafter = play(Office(), [("dov", "a_y", None)])  # the drafter's grant at every stage
    assert isinstance(decision(by_drafter.outputs[0]), Permissible)
    amend = Shock({("c1", "request"): "An amended request"})  # outside change to a read input
    stale = run(Office().binding(), before, [ask(*TAKE_READING, shock=amend)], **BASE)
    assert stale.outputs[0]["reply.result"].move_result.kind == "stale"
    assert stale.trajectory[-1]["held"].y is None


def test_a_guard_on_the_measured_metric_blocks_until_an_assessment_shows_it_at_zero():
    r = play(Office(), [*TO_SIGNING, SEND, TAKE_READING, SEND, SIGN, TAKE_READING, SEND])
    undetermined = ("state check", ("cannot be determined",), ("measured_complete",))
    assert refusals(r.outputs[4]) == (undetermined,)  # nothing measured yet
    assert refusals(r.outputs[6]) == (("state check", ("not admissible",), ("measured_complete",)),)
    assert isinstance(decision(r.outputs[9]), Permissible)
    assert decision(r.outputs[9]).reads["index"] == {"y": 8}
    assert r.trajectory[-1]["held"].sigma["c1"] == Pos("sent", status="closed")
    office = Office()
    ev, x = Evaluator(office.binding(), **BASE), r.trajectory[9]
    later, _ = ev.resolve(
        x, ask(*TAKE_READING)
    )  # a new assessment actuates between the checks and actuation
    _, values = ev.resolve(x, ask(*SEND), late=later)
    assert (
        isinstance(values["decide.decision"], Permissible)
        and values["actuate.move_result"].kind == "stale"
    )


def test_the_inform_only_estimate_is_logged_as_justification_and_never_written():
    office = Office()
    r = play(office, [*TO_SIGNING, SIGN])
    [estimate] = estimates(office, r, 4)
    assert estimate.l_hat == (0.0, 5.0) and estimate.delta == (-1.0, 0.0)
    logged = {z.env.n: z.payload["estimate"] for z in office.stores["justifications"]}
    assert logged == {n: estimates(office, r, n)[0] for n in range(5)}
    assert logged[4] == estimate and all(logged[n] for n in (2, 3, 4))  # write, finish, sign
    assert logged[1] is None  # submit has no rule, so no estimate
    assert estimates(office, r, 3)[0].delta == (0.0, -1.0)  # finish's x̃ moves the case by τ_a
    assert decision(r.outputs[-1]).metrics is None and r.trajectory[-1]["held"].y is None
    assert "Estimated" not in repr(r.trajectory)  # never written to X


def test_the_directional_rule_refuses_a_write_that_raises_the_weighted_metric():
    office = Office()
    shorter = ("dov", "write", "c1", {"draft": {"purpose": "Why"}})
    r = play(office, [*TO_SIGNING[:3], shorter])
    assert estimates(office, r, 2)[0].delta == (-3.0, 0.0)  # the first write lowered it
    assert estimates(office, r, 3)[0].delta == (2.0, 0.0)
    assert refusals(r.outputs[-1]) == (("rule check", ("improvement rule broken",), ("write",)),)
    assert r.trajectory[-1]["world"] == r.trajectory[-2]["world"]
    early = play(Office(), [TO_SIGNING[0], TO_SIGNING[2]])  # a write at intake: no estimate
    assert decision(early.outputs[-1]).skipped == (("rule check", "an earlier check refused"),)


OPEN = ("rae", "open", "c1", {"request": "A letter for a grant"})  # Δ = (4, -1)


@pytest.mark.parametrize(
    ("form", "nu", "allowed"),
    [
        ("elementwise", (1.0, 1.0), False),
        ("directional", (1.0, 1.0), False),
        ("directional", (0.0, 1.0), True),  # a mixed-sign Δ elementwise would refuse
        ("inform only", (1.0, 1.0), True),  # Δ_1 > 0, shown and not gated
    ],
)
def test_each_rule_form_gates_a_mixed_sign_estimate_as_declared(form, nu, allowed):
    office = Office(Letters(rules={"open": form}, nu=nu))
    r = play(office, [OPEN])
    assert estimates(office, r, 0)[0].delta == (4.0, -1.0)
    broken = (("rule check", ("improvement rule broken",), ("open",)),)
    assert refusals(r.outputs[0]) == (() if allowed else broken)


def test_a_malformed_measure_output_refuses_on_the_port_it_reaches():
    negative = Office(measures=(lambda cases: -3, lambda cases: 0))
    r = play(negative, [TAKE_READING])
    malformed = ("malformed measure output",)
    assert refusals(r.outputs[0]) == (("metric evaluation", malformed, ("missing parts",)),)
    assert r.trajectory[-1]["held"].y is None  # no y outside the non-negative reals
    unreadable = Office(measures=(lambda cases: 0, lambda cases: "n/a"))
    r = play(unreadable, TO_SIGNING[:3])
    assert refusals(r.outputs[2]) == (("rule check", malformed, ("stages to go",)),)
    assert ("c1", "draft") not in r.trajectory[-1]["world"]


def test_ledger_rules_persist_exactly_the_kinds_they_name_and_the_persisting_hookup_keeps_the_rest():
    moves = [*TO_SIGNING, SIGN, TAKE_READING, SEND, ("zed", "open", "c2", {"request": "x"})]
    quiet, loud = Office(Letters(rules={})), Office(Letters(rules={}))
    run(with_persisting_hookup(quiet.binding(), None), X0, [ask(*m) for m in moves], **BASE)
    play(loud, moves)
    assert quiet.store == [] and quiet.stores == loud.stores
    assert [z.env.kind for z in quiet.stores["justifications"]] == ["decision"] * 8
    log = quiet.stores["case log"]
    entered = ["stage entered"] * 2
    assert [z.env.kind for z in log] == [*entered, "draft written", *entered]
    assert log[0].payload == {"stage": "intake", "from": None}  # σ read through C-K5
    assert log[1].payload == {"stage": "drafting", "from": Pos("intake")}
    assert log[2].payload == {
        "sections": ("commitment", "evidence", "purpose"),
        "request": "A letter for a grant",  # ξ̂ read through C-K6, with no rule's read
    }
    kinds = {"decision", "actuation", "stage entered", "draft written", "measurement", "refusal"}
    assert {z.env.kind for z in loud.store} == kinds
    assert [z.env.kind for z in loud.store].count("actuation") == 6


def test_events_carry_the_actor_and_its_roles():
    office = Office()
    r = play(office, [*TO_SIGNING, SIGN, ("zed", "open", "c2", {"request": "x"})])
    kept = record(office, r.values)
    by = {z.env.actor.subject: z.env.roles for z in kept if z.env.actor}
    assert by == {
        "rae": frozenset({"requester"}),
        "dov": frozenset({"drafter"}),
        "sol": frozenset({"signer"}),
    }
    assert all(z.env.actor is z.env.roles is None for z in kept if z.env.n == 5)
    assert all(z.env.actor is not None for z in office.stores["case log"])  # envelopes too
    assert "tok-" not in repr(kept) + repr(office.stores)


def test_a_bad_game_with_a_grant_to_a_role_no_one_holds_builds_and_runs():
    nobody = {("auditor", "send", "signing")}
    game = Letters(grants=GRANTS - {("signer", "send", "signing")} | nobody)
    r = play(Office(game), [*TO_SIGNING, SIGN, TAKE_READING, SEND, SEND])
    send = ("role check", ("not permissible to the role",), ("send",))
    assert refusals(r.outputs[-1]) == refusals(r.outputs[-2]) == (send,)
    assert r.trajectory[-1]["held"].sigma["c1"] == Pos("signing")  # a deadlock, never a refusal


def test_a_fill_of_the_wrong_tier_is_refused():
    f, binds = Letters().filling(), Office().binding().binds
    with pytest.raises(WrongTierError, match="'identify' is bound, not concrete"):
        Filling(f.base, f.by, {**f.fills, "identify": Office().identify})
    with pytest.raises(WrongTierError, match="'decide' is abstract, not concrete"):
        Filling(f.base, f.by, {**f.fills, "decide": Letters().advance})
    with pytest.raises(WrongTierError, match="'advance' is concrete, not bound"):
        Binding(f, "office", {**binds, "advance": Letters().advance})


@pytest.mark.parametrize(
    ("block", "out"),
    [
        ("role assignment", {"roles": ["signer"]}),
        ("metric evaluation", {"estimate": [0.0], "metrics": None}),
    ],
)
def test_a_fill_giving_a_value_of_the_wrong_type_is_refused_at_its_port(block, out):
    f = Letters().filling()
    bad = Filling(f.base, f.by, {**f.fills, block: lambda i: out})
    binding = Binding(bad, "office", Office().binding().binds)
    port = f"{block}.{next(iter(out))}"
    with pytest.raises(ValueTypeError, match=port):
        run(binding, X0, [ask(*TO_SIGNING[0])], **BASE)
