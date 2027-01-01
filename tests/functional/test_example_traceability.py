"""The requirements-traceability catalogue game runs on the evaluator (R-11).

Each test is named for what it shows, so that the functional requirements can cite it (D-4).
"""

from dataclasses import replace
from types import SimpleNamespace

import pytest
from functional import base, byoo
from functional.base import BASE, Act, HeldState, Permissible, Pos, Refusal, Shock, intact
from functional.evaluate import Evaluator, ValueTypeError
from functional.examples.traceability import (
    GUARDS,
    METRICS,
    SHAPE,
    VERSION,
    Ev,
    Office,
    Req,
    Trace,
    all_evidenced,
    changed,
    rerun_record,
)
from functional.gds_bridge import build, verify
from functional.model import Binding, Filling, NullPartError, Tier, WrongTierError
from support.record import record, run

REQS = {"R1": Req(0.9, 1), "R2": Req(5.0, 1)}
REVISED = {"R1": Req(0.99, 2), "R2": Req(5.0, 1)}  # R1 tightened outside byoo
X0 = {"world": {("c1", "requirements"): (REQS, 1)}, "held": HeldState({"c1": None, "c2": None})}
EVIDENCE = {"R1": Ev("ev-1", 0.97, 1), "R2": Ev("ev-2", 4.0, 1)}  # R2 falls 1.0 short
TO_ATTEST = [
    ("ash", "open", "c1"),
    ("ash", "record", "c1", {"evidence": EVIDENCE}),
    ("ash", "submit", "c1"),
    ("ivy", "pass", "c1"),
]
ATTEST = ("eli", "attest", "c1", {"attestation": "Meets intent; R2 accepted at 4.0"})
TAKE_READING = ("eli", "a_y", None)
REOPEN = ("eli", "reopen", "c1")
NO_ROLE = ("role check", ("not permissible to the role",), ("attest",))


def ask(who, action, case, params=None, shock=None):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": shock or Shock()},
        "receipt input": {"receipts": ()},
    }


def play(office, moves, x0=X0):
    return run(office.binding(), x0, [m if isinstance(m, dict) else ask(*m) for m in moves], **BASE)


def decision(out):
    return out["reply.result"].decision


def refusals(out):
    d = decision(out)
    return d.refusals if isinstance(d, Refusal) else ()


def move_result_kinds(r):
    return [o["reply.result"].move_result and o["reply.result"].move_result.kind for o in r.outputs]


def stale_attest():
    """Up to the attest stage, then an attestation whose requirement changes before it actuates."""
    return [*TO_ATTEST, ask(*ATTEST, shock=Shock({("c1", "requirements"): REVISED}))]


def test_the_traceability_game_fills_every_slot_and_its_reduction_keeps_every_block():
    binding = Office().binding()
    tiers = {t: {b.name for b in byoo.RESOLUTION.of_tier(t)} for t in Tier}
    assert set(binding.filling.fills) == tiers[Tier.CONCRETE]  # nothing abstract filled
    assert set(binding.binds) == tiers[Tier.BOUND]
    assert all(callable(f) for f in binding.filling.fills.values()) and not binding.folded
    assert binding.filling.off == {"C-K4:binding", "C-K4:condition"}  # only the rule of C-K4
    resolution = binding.reduce()
    assert {b.name for b in resolution.blocks} == {b.name for b in byoo.RESOLUTION.blocks}
    gone = {byoo.WIRES["W-20"], byoo.WIRES["W-25"]}
    assert set(resolution.wires) == set(byoo.RESOLUTION.wires) - gone
    verdict = verify(*build(resolution))
    assert verdict.ok and tuple(f.check_id for f in verdict.warnings) == byoo.EXPECTED_WARNINGS


def test_a_requirement_set_moves_from_analysis_to_closed():
    r = play(Office(), [*TO_ATTEST, ATTEST, TAKE_READING])
    assert [x["held"].sigma["c1"] for x in r.trajectory] == [
        None, Pos("analyse"), Pos("analyse"), Pos("review"), Pos("attest"),
        Pos("closed", status="closed"), Pos("closed", status="closed"),
    ]  # fmt: skip
    assert move_result_kinds(r) == ["applied"] * 6
    assert [bool(o["reply.result"].move_result.written) for o in r.outputs] == [
        False, True, False, False, True, False,
    ]  # fmt: skip
    world = {k: v for k, (v, _) in r.trajectory[-1]["world"].items()}
    assert world == {
        ("c1", "requirements"): REQS,
        ("c1", "evidence"): EVIDENCE,
        ("c1", "attestation"): ATTEST[3]["attestation"],
    }
    assert r.trajectory[-1]["held"].sigma["c2"] is None  # no other case moves


def test_only_the_engineer_attests_and_only_at_the_attest_stage():
    for who in ("ash", "ivy"):  # the assistant preparer and the reviewer
        r = play(Office(), [*TO_ATTEST, (who, *ATTEST[1:])])
        assert refusals(r.outputs[-1]) == (NO_ROLE,)  # afforded and evidenced: the role refuses
        assert r.trajectory[-1]["held"].sigma["c1"] == Pos("attest")
    early = play(Office(), [*TO_ATTEST[:2], ATTEST])
    assert NO_ROLE in refusals(early.outputs[-1])  # the engineer's grant names the attest stage
    assert isinstance(decision(play(Office(), [*TO_ATTEST, ATTEST]).outputs[-1]), Permissible)
    assert refusals(play(Office(), [("ash", "a_y", None)]).outputs[0])[0][0] == "role check"
    assert move_result_kinds(play(Office(), [("ivy", "a_y", None)])) == [
        "applied"
    ]  # the reviewer measures
    engineer = [TO_ATTEST[0], ("eli", *TO_ATTEST[1][1:]), ("eli", "submit", "c1")]
    played = play(Office(), engineer)
    assert move_result_kinds(played) == ["applied", "applied", "applied"]
    assert [bool(o["reply.result"].move_result.written) for o in played.outputs] == [
        False,
        True,
        False,
    ]
    preparer = play(Office(), [*stale_attest(), ("ash", "reopen", "c1")])
    assert preparer.trajectory[-1]["held"].sigma["c1"] == Pos("analyse")
    unheld = play(Office(), [("ash", "open", "c9")])
    assert refusals(unheld.outputs[0]) == (("intake", ("case not held",), ("open",)),)


def test_the_attest_guard_refuses_a_requirement_without_evidence():
    partial = ("ash", "record", "c1", {"evidence": {"R1": EVIDENCE["R1"]}})
    r = play(Office(), [TO_ATTEST[0], partial, *TO_ATTEST[2:], ATTEST])
    assert refusals(r.outputs[-1]) == (("state check", ("not admissible",), ("all_evidenced",)),)
    assert ("c1", "attestation") not in r.trajectory[-1]["world"]
    warned = decision(r.outputs[2]).warnings  # submit's SHOULD on the same condition only warns
    assert warned == (("not met", "all_evidenced"),)
    none = play(Office(), [TO_ATTEST[0], *TO_ATTEST[2:], ATTEST])  # no evidence record at all
    assert refusals(none.outputs[-1]) == refusals(r.outputs[-1])  # no evidence, not unknown
    bare = [(w, a, "c2", *p) for w, a, _, *p in [*TO_ATTEST[:1], *TO_ATTEST[2:], ATTEST]]
    no_reqs = play(Office(), bare)  # c2 has no requirements record: nothing is evidenced
    assert refusals(no_reqs.outputs[-1]) == refusals(r.outputs[-1])
    for run_, key, meant in (
        (none, ("c1", "evidence"), {}),
        (no_reqs, ("c2", "requirements"), None),
    ):
        seen = run_.values[-1]["observation.observation"][key]  # "no record", as its domain value
        assert (seen.value, seen.token) == (meant, 0)
    empty = {"world": {("c2", "requirements"): ({}, 1)}, "held": X0["held"]}
    assert move_result_kinds(play(Office(), bare, empty))[-1] == "applied"  # an empty record holds
    shaped = play(Office(), [TO_ATTEST[0], ("ash", "record", "c1", {"evidence": None})])
    assert refusals(shaped.outputs[-1]) == (("state check", ("not admissible",), ("evidence",)),)
    why = "the move gives 'evidence' a value of the shape NoneType, not a mapping of Ev"  # C-P1.13
    assert decision(shaped.outputs[-1]).reasons == {"evidence": why}
    blank = play(Office(), [*TO_ATTEST, ("eli", "attest", "c1", {"attestation": ""})])
    assert refusals(blank.outputs[-1]) == (
        ("state check", ("not afforded",), ("attest",)),
    )  # Aff_S


def test_an_outside_change_makes_an_attestation_stale_and_is_kept():
    r = play(Office(), stale_attest())
    out = r.outputs[-1]["reply.result"]
    assert (
        isinstance(out.decision, Permissible) and out.move_result.kind == "stale"
    )  # checked on the old
    after = r.trajectory[-1]
    assert after["world"][("c1", "requirements")] == (REVISED, 2)  # the outside value is kept
    assert ("c1", "attestation") not in after["world"]
    assert after["held"].sigma["c1"] == Pos("attest") and after["held"].n == 5
    again = play(Office(), [ATTEST], x0=after)  # re-checked on the new: the evidence is outdated
    outdated = (("state check", ("not admissible",), ("outdated",)),)
    assert refusals(again.outputs[0]) == outdated
    ruleless = play(Office(Trace(rules={})), stale_attest())  # the state check's reads alone
    assert move_result_kinds(ruleless)[-1] == "stale"
    unchanged = play(Office(), [*TO_ATTEST, ATTEST, REOPEN])  # re-entry needs a change
    assert refusals(unchanged.outputs[-1]) == outdated
    ev, x = Evaluator(Office().binding(), **BASE), play(Office(), TO_ATTEST[:3]).trajectory[-1]
    later, _ = ev.resolve(x, ask(*TO_ATTEST[3]))  # the case moves between the checks and actuation
    _, values = ev.resolve(x, ask("ivy", "redirect", "c1"), late=later)
    assert values["actuate.move_result"].kind == "stale"  # the positions read are stale-tested
    other, _ = ev.resolve(
        x, ask("ash", "open", "c2")
    )  # another case moves: c1's action is not stale
    _, values = ev.resolve(x, ask("ivy", "redirect", "c1"), late=other)
    assert values["actuate.move_result"].kind == "applied"
    assert values["actuate.move_result"].written == ()


def test_an_outside_change_is_reported_at_the_next_look_and_logs_one_rerun_record():
    office = Office()
    fresh = {"evidence": {**EVIDENCE, "R1": Ev("ev-3", 0.995, 2)}}
    moves = [*stale_attest(), REOPEN, ("ash", "record", "c1", fresh), *TO_ATTEST[2:], ATTEST]
    r = play(office, moves)
    assert [x["held"].sigma["c1"].stage for x in r.trajectory[5:]] == [
        "attest", "analyse", "analyse", "review", "attest", "closed",
    ]  # fmt: skip
    [z] = office.stores["rerun records"]
    env = z.env  # an E_D event from the adapters' report: no actor made the change
    assert (env.kind, env.case, env.n, env.provenance) == ("changed outside", "c1", 5, "observed")
    assert env.actor is env.roles is None and env.versions == VERSION
    assert z.payload == {"rerun": ("R1",)}  # Log reads ξ̂ through C-K6: what to re-run
    quiet = Office()
    play(quiet, [*TO_ATTEST, ATTEST, TAKE_READING])  # no outside change, nothing to re-run
    assert quiet.stores["rerun records"] == []
    twice = Office()  # one change, read by two later resolutions, is reported once
    play(twice, [*stale_attest(), ATTEST, REOPEN])
    assert [z.env.n for z in twice.stores["rerun records"]] == [5]
    # an unverified request ends the action: no system of record is read, nothing reported
    ended = Office()
    play(ended, [*stale_attest(), ("zed", "open", "c2"), REOPEN])
    assert [z.env.n for z in ended.stores["rerun records"]] == [6]
    aside = (
        Office()
    )  # reported on a resolution about another case: Log's reads are the adapters' own
    play(aside, [*stale_attest(), ("ash", "open", "c2")])
    assert [z.payload for z in aside.stores["rerun records"]] == [{"rerun": ("R1",)}]
    stale_only = Office()
    play(stale_only, stale_attest())  # the stale resolution read the state before the change
    assert stale_only.stores["rerun records"] == []


def test_inform_only_rules_never_refuse_a_rising_estimate():
    for trace, permissible in ((Trace(), True), (Trace(rules={"record": "elementwise"}), False)):
        ev = Evaluator(Office(trace).binding(), **BASE)
        x, _ = ev.resolve(X0, ask(*TO_ATTEST[0]))
        _, values = ev.resolve(x, ask(*TO_ATTEST[1]))
        assert values["metric evaluation.estimate"].delta == (-2.0, 1.0)  # both traced, R2 short
        assert isinstance(values["decide.decision"], Permissible) is permissible
    office = Office()
    play(office, [*TO_ATTEST, ATTEST])
    [z] = office.stores["attestations"]
    assert z.payload["estimate"].delta == (0.0, 0.0)  # the justification, logged and not gated
    assert z.payload["from"] == Pos("attest")  # σ before the resolution, read through C-K5


@pytest.mark.parametrize(
    ("form", "why"),
    [
        ("elementwize", r"C-K4\.3: the rule form 'elementwize' is outside the three"),
        ("fourth", r"C-K4\.3: the rule form 'fourth' is outside the three"),
        ("directional", r"the rule form 'directional' is not supported"),
    ],
)
def test_a_rule_form_the_game_does_not_support_is_refused_naming_it(form, why):
    with pytest.raises(ValueError, match=why):
        Trace(rules={"record": form})


def test_the_assessment_actuates_y_over_every_case():
    office = Office()
    moves = [TAKE_READING, *TO_ATTEST, TAKE_READING, *stale_attest()[4:], TAKE_READING]
    r = run(office.binding(), X0, [m if isinstance(m, dict) else ask(*m) for m in moves], **BASE)
    assert r.trajectory[1]["held"].y == ((2.0, 0.0), 0)  # nothing evidenced: both untraced
    assert r.trajectory[6]["held"].y == ((0.0, 1.0), 5)
    assert decision(r.outputs[5]).metrics.within == (True, False)  # against ε = (0, 0.5)
    assert r.trajectory[-1]["held"].y == ((1.0, 1.0), 7)  # R1's evidence outdated, and not counted
    assert r.trajectory[-1]["world"] == r.trajectory[-2]["world"]
    kept = record(office, r.values)
    kinds = [(z.env.kind, z.env.provenance) for z in kept if z.env.kind == "measurement"]
    assert kinds == [("measurement", "actuated")] * 3 and "tok-" not in repr(kept)
    assert all(z.env.versions == VERSION for z in kept)
    moved = Shock({("c1", "requirements"): REVISED})  # a read record changes before actuation
    stale = play(Office(), [ask(*TAKE_READING, shock=moved)], x0=r.trajectory[6])
    assert move_result_kinds(stale) == ["stale"] and stale.trajectory[-1]["held"].y == (
        (0.0, 1.0),
        5,
    )
    new = Shock(
        {("c2", "requirements"): REQS}
    )  # a record absent when read, created before actuation
    assert move_result_kinds(
        play(Office(), [ask(*TAKE_READING, shock=new)], x0=r.trajectory[6])
    ) == ["stale"]


def test_ledger_rules_store_attestations_refusals_and_reruns():
    office = Office()
    moves = [*stale_attest(), REOPEN, ("ivy", "submit", "c1"), ("zed", "open", "c2")]
    play(office, moves)
    logged = {s: [z.env.kind for z in zs] for s, zs in office.stores.items()}
    assert logged == {
        "attestations": [],
        "case log": ["refusal"] * 2,  # the reviewer's submit, the unverified open
        "rerun records": ["changed outside"],
    }
    entries = [z for zs in office.stores.values() for z in zs]
    assert all(intact(z) for z in entries)
    assert not intact(replace(entries[0], payload={"move_result": None}))
    assert office.stores["case log"][0].payload["move_result"] is None  # a refusal has no move
    unverified = office.stores["case log"][-1].env
    assert unverified.actor is unverified.roles is None
    assert "tok-" not in repr(office.stores)


def test_a_bad_game_whose_attest_guard_can_never_hold_builds_and_runs():
    never = (("MUST", all_evidenced), ("MUST NOT", all_evidenced))  # unsatisfiable
    game = Trace(guards={**GUARDS, "attest": never})
    r = play(Office(game), [*TO_ATTEST, ATTEST, ATTEST])
    guard = ("state check", ("not admissible",), ("all_evidenced",))
    assert refusals(r.outputs[-1]) == refusals(r.outputs[-2]) == (guard,)
    assert r.trajectory[-1]["held"].sigma["c1"] == Pos("attest")  # nothing can close


def test_a_fill_of_the_wrong_tier_or_against_the_null_couplings_is_refused():
    f, binds = Trace().filling(), Office().binding().binds
    with pytest.raises(WrongTierError, match="'observation' is bound, not concrete"):
        Filling(f.base, f.by, {**f.fills, "observation": Office().observation})
    with pytest.raises(WrongTierError, match="'rule check' is concrete, not bound"):
        Binding(f, "office", {**binds, "rule check": Trace().rule_check})
    with pytest.raises(NullPartError, match="'rule check' is filled"):
        Filling(f.base, f.by, f.fills, (), ("C-K4:rule", "C-K4:binding"))


@pytest.mark.parametrize(
    ("block", "out"),
    [("state check", {"verdict": "allowed"}), ("measure inputs", {"questions": [0]})],
)
def test_a_fill_giving_a_value_of_the_wrong_type_is_refused_at_its_port(block, out):
    f = Trace().filling()
    bad = Filling(f.base, f.by, {**f.fills, block: lambda i: out}, (), f.null_couplings)
    binding = Binding(bad, "office", Office().binding().binds)
    with pytest.raises(ValueTypeError, match=f"{block}.{next(iter(out))}"):
        run(binding, X0, [ask(*TO_ATTEST[0])], **BASE)


@pytest.mark.parametrize("port", ["metrics", "estimate"])
def test_a_metric_over_an_unknown_fact_is_not_measured_and_reads_cannot_be_determined(port):
    """C-P2.6, the mark planted in the questions (no sensor gives one to a metric's input): with its reason."""
    mark = base.UnknownFact("an unknown fact: no record of 'evidence'")
    now = ({"c1": {"evidence": mark, "requirements": REQS}},) * 2
    q = base.Questions(now, now if port == "estimate" else None, {})
    office = Office(measures=(lambda v: pytest.fail("the measure was called"),) * 2)
    m = Trace().metric_evaluation(office.oracle_calls({"questions": q}))[port]
    assert (m.kinds, m.names) == (("cannot be determined",) * 2, METRICS)
    assert m.reasons == dict.fromkeys(METRICS, mark.reason)


# U: a key whose text cannot be read (neither ordered nor shown), though it can be logged
U = type("Unshown", (str,), dict.fromkeys(["__str__", "__repr__"], lambda self: 1 / 0))("U")
# P: a key with no canonical form, neither shown nor ordered
P = type("Plain", (), dict.fromkeys(["__str__", "__repr__"], lambda self: 1 / 0))()
WHOSE = "dict whose entry 'R1' is of type"  # the first entry, in key order, that does not fit
CUT = {"R2": EVIDENCE["R2"], "R1": tuple.__new__(Ev, ("e",))}  # an entry with too few fields


@pytest.mark.parametrize(
    ("fact", "value", "shape"),
    [("evidence", None, "NoneType"), ("evidence", [1], "list"), ("evidence", "x", "str")]
    + [("requirements", ["R1"], "list"), ("requirements", {"R1": 3}, f"{WHOSE} int")]
    + [("evidence", {"R1": 5}, f"{WHOSE} int"), ("evidence", CUT, f"{WHOSE} Ev")]
    + [("evidence", {U: 5}, "dict"), ("requirements", {U: 3}, "dict")]
    + [("evidence", {P: 5}, "dict whose key is of type Plain")]
    + [("requirements", {"R1": REQS["R1"], object(): 3}, "dict whose key is of type object")],
)
def test_a_stored_record_of_another_shape_reads_cannot_be_determined_with_its_reason(
    fact, value, shape
):
    """C-K2.3: submit's guard over it warns, and the assessment's metrics over it are not measured."""
    x0 = {"world": {**X0["world"], ("c1", fact): (value, 1)}, "held": X0["held"]}
    r = play(Office(), [TO_ATTEST[0], TO_ATTEST[2], TAKE_READING], x0)
    why = f"the observation gives {fact!r} a value of the shape {shape}, not {SHAPE[fact].__name__}"
    d, m = decision(r.outputs[1]), r.values[-1]["metric evaluation.metrics"]
    assert d.warnings == (("cannot be determined", "all_evidenced"),)
    assert d.reasons == {"all_evidenced": why}
    assert (m.kinds, m.names) == (("cannot be determined",) * 2, METRICS)
    assert m.reasons == dict.fromkeys(METRICS, why)
    assert rerun_record(None, value) == {"rerun": ()}  # no requirements: nothing to rerun


def test_the_requirements_changed_are_read_over_ids_of_mixed_types():
    ev = Ev("ev-1", 1.0, 1)
    assert changed({1: Req(1.0, 2), "R1": Req(1.0, 2)}, {1: ev, "R1": ev}) == (1, "R1")
    assert changed({U: Req(1.0, 2)}, {U: ev}) == (U,)  # an id whose text cannot be read
    assert rerun_record({U: 3}, {})["rerun"] == (U,)  # every id, with no raise
    assert rerun_record({"R1": 3, P: 3}, {})["rerun"] == ("R1",)  # every id that can be logged


def test_a_read_of_a_fact_the_adapters_hold_no_record_of_and_give_no_meaning_is_the_mark():
    stub = SimpleNamespace(reads=lambda u, cases: [("c1", "attestation")])
    i = {"move": Act("submit", "c1"), "held": HeldState({}), "world": {}, "after": base.ALLOWED}
    seen = Office(trace=stub).observation(i)["observation"][("c1", "attestation")]
    gone = base.UnknownFact("an unknown fact: no record of 'attestation'")
    assert (seen.value, seen.token) == (gone, 0)
