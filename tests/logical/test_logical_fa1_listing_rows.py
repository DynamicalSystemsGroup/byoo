"""A listing's rows carry the verdict, the warnings and the estimate of their action (WP14d-U26; spec 4.10, FA-1 item 2).

A row is computed by the act's own blocks, intake to rule check, and stops before decide (spec 4.10). Rows are
for the actor's parameters unknown (G-11), so a row's verdict is the resolution's decision on the action proposed with no
parameter values, on the same state; its estimate is the one the resolution's measure and metric blocks give for it. Twenty rows, drawn
at random over letters, eligibility, the game and tuning, are each compared with the real resolution run on that
move.
"""

from __future__ import annotations

import random
from dataclasses import fields, replace

from functional.base import ALLOWED, Act, Estimated, Permissible, Refusal, Shock, never_replayed
from functional.evaluate import Evaluator
from functional.examples import eligibility as fe
from functional.examples import game as fg
from logical import listing, oracles
from logical.components import BASE
from logical.examples import eligibility as le
from test_logical_example_eligibility import AMEND as E_AMEND
from test_logical_example_eligibility import SAME
from test_logical_example_eligibility import ask as e_ask
from test_logical_example_game import Reduced
from test_logical_example_game import ask as g_ask
from test_logical_fa1_crew_loop import TOKEN as TUNING_TOKEN
from test_logical_fa1_crew_loop import Run as TuningRun
from test_logical_fa1_crew_loop import world as tuning_world
from test_logical_fa1_invariants import TO_DRAFTING, machine, play


def letters():
    x = play(TO_DRAFTING)
    return [(machine()[1], x, who) for who in ("rae", "dov", "sol")]


def eligibility():
    new = fe.Board()
    binding = le.board(new, le.eligibility())
    x, _ = Evaluator(binding, **BASE).resolve(fe.initial(), e_ask(*E_AMEND))
    noop, _ = Evaluator(binding, **BASE).resolve(
        fe.initial(), e_ask("ivy", "amend", "p1", {"draft": SAME})
    )
    rows = [(binding, x, who) for who in ("ivy", "oto")]
    return [
        *rows,
        (binding, fe.initial(), "ivy"),
        (binding, noop, "ivy"),
    ]  # the no-op amendment warns


def game():
    binding = Reduced().binding()
    ev, x = Evaluator(binding, **BASE), fg.x0()
    for move in [("ana", "take", "c1"), ("ana", "fix", "c1", {"defects": 0}), ("bo", "take", "c2")]:
        x, _ = ev.resolve(x, g_ask(*move))
    return [(binding, x, who) for who in ("ana", "bo", "cy")]


def tuning():
    run = TuningRun(tuning_world())
    run.interval()
    run.adjust(3.0)
    return [(run.binding, run.x, TUNING_TOKEN)]


SCENARIOS = {"letters": letters, "eligibility": eligibility, "game": game, "tuning": tuning}


def listed():
    """Every (scenario, binding, state, credential, row) the four games' states give."""
    out = []
    for name, make in SCENARIOS.items():
        for binding, x, who in make():
            cred = who if who.startswith("tok-") else f"tok-{who}"
            out += [(name, binding, x, cred, r) for r in listing.evaluate(binding, x, cred).rows]
    return out


ROWS = listed()


def proposed(binding, x, cred, row):
    """The resolution's decision on the row's action proposed with no parameter values, on the same state."""
    given = {
        "request": {"credential": cred, "draft": Act(row.action, row.case, {})},
        "disturbance input": {"disturbance": Shock()},
    }
    _, v = Evaluator(binding, **BASE).resolve(x, given)
    return v


def without_the_rule(v, row):
    """The resolution's decision on the move with the rule held out: the grant, the identity and the guards alone."""
    return BASE["base"]["decide"](
        {
            "move": Act(row.action, row.case, {}),
            "intake": ALLOWED,
            "identity": v["identify.verdict"],
            "role": v["role check.verdict"],
            "state": v["state check.verdict"],
            "rule": ALLOWED,
            "metrics": None,
        }
    )["decision"]


def unevaluated_rule(binding, row):
    """The checks a row's verdict leaves out: the rule, for a write whose values come from parameters and has a rule."""
    a = binding.decl.action(row.action)
    return ("rule check",) if has_values(binding, row) and a.rule else ()


def has_values(binding, row):
    """Whether the action's declared write values come from its parameters, which a row has none of."""
    a = binding.decl.action(row.action)
    return bool(a and a.kind == "write" and a.values)


def test_a_row_carries_a_verdict_warnings_an_estimate_and_the_checks_it_did_not_evaluate():
    assert [f.name for f in fields(listing.Row)][-5:] == [
        "verdict",
        "warnings",
        "estimate",
        "unevaluated",
        "plays",
    ]


def test_a_row_names_the_rule_check_as_unevaluated_exactly_when_its_write_values_come_from_parameters():
    """A player can tell a verdict that covers the grant and guards only from one the rule also decided."""
    assert {"fix", "adjust"} <= {r.action for *_, r in ROWS if r.unevaluated}
    for n, b, _, _, r in ROWS:
        assert r.unevaluated == unevaluated_rule(b, r), (n, r.action)
    assert any(
        has_values(b, r) and not r.unevaluated for _, b, _, _, r in ROWS
    )  # no rule: nothing left out
    game_rows = {(r.action, r.case): r for n, _, _, _, r in ROWS if n == "game"}
    assert game_rows["fix", "c1"].unevaluated == ("rule check",)
    assert all(r.unevaluated == () for (a, _), r in game_rows.items() if a in ("take", "submit"))


def test_the_rows_drawn_cover_refused_permissible_warned_and_estimated_rows():
    kinds = {type(r.verdict) for *_, r in ROWS}
    assert kinds == {Permissible, Refusal}
    assert any(r.warnings for *_, r in ROWS)
    assert any(isinstance(r.estimate, Estimated) for *_, r in ROWS)


def test_a_write_whose_values_come_from_its_parameters_has_no_estimate_on_its_row():
    """Nothing is declared written with no parameter values, and a delta of zero would mislead a player."""
    parameterised = {(n, r.action) for n, b, _, _, r in ROWS if has_values(b, r)}
    assert {("tuning", "adjust"), ("game", "fix"), ("letters", "write")} <= parameterised
    for n, b, x, cred, r in ROWS:
        if has_values(b, r):
            assert r.estimate is None, (n, r.action)
    adjust = next(r for n, _, _, _, r in ROWS if (n, r.action) == ("tuning", "adjust"))
    assert adjust.estimate is None


def test_a_write_whose_values_are_not_the_parameters_keeps_its_exact_estimate():
    """Game take and submit, letters finish: the estimate is the resolution's, to the value."""
    exact = [
        (n, b, x, cred, r)
        for n, b, x, cred, r in ROWS
        if (n, r.action) in {("game", "take"), ("game", "submit"), ("letters", "finish")}
    ]
    assert {(n, r.action) for n, *_, r in exact} == {
        ("game", "take"),
        ("game", "submit"),
        ("letters", "finish"),
    }
    for n, b, x, cred, r in exact:
        est = proposed(b, x, cred, r)["metric evaluation.estimate"]
        assert isinstance(r.estimate, Estimated) and r.estimate == est, (n, r.action, r.case)


def test_a_row_s_verdict_is_the_decision_the_real_resolution_gives_when_the_action_is_proposed():
    pick = random.Random(26).sample(ROWS, 20)
    for name, binding, x, cred, row in pick:
        v = proposed(binding, x, cred, row)
        resolution_says = v["decide.decision"]
        if isinstance(resolution_says, Refusal) and resolution_says.refusals[0][0] == "intake":
            continue  # the move with no values is malformed for the resolution's intake; the row has no values to check
        if has_values(
            binding, row
        ):  # a row's values come from parameters: the rule is not evaluated
            resolution_says = without_the_rule(v, row)
        assert row.verdict == resolution_says, (name, row.action, row.case)
        assert row.unevaluated == unevaluated_rule(binding, row)
        assert row.warnings == (v["state check.verdict"].warnings), (name, row.action)
        if isinstance(row.verdict, Refusal):
            assert row.verdict.refusals, (name, row.action)  # the reasons
        est = v["metric evaluation.estimate"]
        if has_values(binding, row):
            assert row.estimate is None, (name, row.action)
        else:
            assert row.estimate == (est if isinstance(est, Estimated) else None), (name, row.action)


def test_every_row_the_resolution_does_not_refuse_at_intake_gives_the_resolutions_decision():
    checked = 0
    for name, binding, x, cred, row in ROWS:
        v = proposed(binding, x, cred, row)
        resolution_says = v["decide.decision"]
        if isinstance(resolution_says, Refusal) and resolution_says.refusals[0][0] == "intake":
            continue
        if has_values(
            binding, row
        ):  # the rule is not evaluated for a row whose values come from parameters
            resolution_says = without_the_rule(v, row)
        assert row.verdict == resolution_says, (name, row.action, row.case)
        checked += 1
    assert checked >= 20


def test_an_estimate_equals_the_value_of_the_oracles_questions_and_estimate():
    seen = 0
    for _, binding, x, cred, row in ROWS:
        if row.estimate is None:
            continue
        assert not has_values(binding, row)
        d, u = binding.decl, Act(row.action, row.case, {})
        sensed = listing._reading(binding.binds["observation"])(
            {"move": u, "after": ALLOWED, "held": x["held"], "world": x["world"]}
        )
        q = oracles.questions_for(d, sensed["positions"], sensed["observation"], u)
        raw = binding.binds["oracle calls"]({"questions": q})["raw"]
        assert row.estimate == oracles.estimate(d, raw.now, raw.as_if, raw.reads)
        seen += 1
    assert seen


def test_an_action_not_granted_to_the_actor_is_still_absent_from_the_listing():
    binding, x, _ = letters()[0]
    rae = {(r.action, r.case) for r in listing.evaluate(binding, x, "tok-rae").rows}
    assert not any(a in ("sign", "finish", "write") for a, _ in rae)


def test_a_parameterised_write_s_row_does_not_evaluate_the_rule_and_is_decided_by_grant_and_guards():
    """The game's ``fix c1`` row: the rule is not run (so no Permissible is claimed from it), nor are its measure inputs."""
    binding, x, who = next(t for t in game() if t[2] == "ana")
    fills, spied = dict(binding.filling.fills), []

    def spy(block):
        real = fills[block]
        fills[block] = lambda given: (spied.append((block, given["move"].action)), real(given))[1]

    for block in ("rule check", "measure inputs"):
        spy(block)
    spied_binding = replace(binding, filling=replace(binding.filling, fills=fills))
    rows = listing.evaluate(spied_binding, x, f"tok-{who}").rows
    fix = next(r for r in rows if r.action == "fix" and r.case == "c1")
    assert fix.action == "fix" and fix.estimate is None
    assert ("rule check", "take") in spied  # the spy sees the rows that do have a rule to run
    assert not [b for b in spied if b[1] == "fix"]  # nothing of the rule's chain ran for fix
    v = proposed(binding, x, f"tok-{who}", fix)
    assert fix.verdict == without_the_rule(
        v, fix
    )  # grant and guards alone, as the resolution's checks give them
    if isinstance(fix.verdict, Refusal):
        assert all(src != "rule" for src, *_ in fix.verdict.refusals)


def test_the_base_is_the_guarded_one_and_the_listing_run_hands_the_evaluator_it(monkeypatch):
    assert BASE["base"].around == {"actuate": never_replayed}
    seen = {}

    class Spy:
        def __init__(self, binding, **kw):
            seen.update(kw)

        def resolve(self, state, given):
            return state, {}

    monkeypatch.setattr(listing, "Evaluator", Spy)
    monkeypatch.setattr(listing, "evaluate", lambda *a: None)
    listing.run_with_listing(None, {}, "tok", None)
    assert getattr(seen["base"], "around", {}) == {"actuate": never_replayed}
