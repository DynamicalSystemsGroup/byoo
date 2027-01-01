"""The expected-metric execute (T-16 and R-9 of ``notes/mission-2/logical/FA-1.md``).

``logical.oracles.expected_metric`` is the base oracle of FA-1 item 3, filled by the metric: for one
candidate action or several (considering alternatives) it returns each one's L-hat and Delta, as the resolution computes
them where a rule is declared for the action and by spec 2.3's formula otherwise. A game declares the execute
``consider`` (``oracles.consider``) and the hooks default to it. The game is the reduced work queue
(``logical.examples.game``) with the execute added by ``dataclasses.replace``; the rig is the functional
example's floor, whose ``declared_writes`` is told that an execute declares no write.

The worked what-if is that of ``notes/mission-2/logical/crew-stations.md`` section 5; the battery (R-9) runs the
game's simulation through an execute that returns analysis data at once and through a long-running one, whose job
the hosted oracle holds and a later execute asks (18:35).
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import pytest
from functional import base as fx
from functional.base import Act, Permissible, Refusal
from functional.evaluate import Evaluator
from functional.examples import game as g
from logical import components, oracles
from logical.components import BASE
from logical.declarations import Action, Rule
from logical.examples import game as lx

EXECUTES = ("consider", "simulate", "start", "collect")
HELD_BY = ("worker", "reviewer")


@dataclass
class QueueFloor(g.Floor):
    """The functional floor, told that an execute actuates no write (its systems of record apply nothing for it)."""

    def declared_writes(self, u):
        return {} if u.action in EXECUTES else super().declared_writes(u)


def declared(nu=lx.NU, extra=(), grants=()):
    """The work queue with ``consider`` and the extra executes, granted to both roles at every stage."""
    every = {(r, a, "*") for r in HELD_BY for a in ("consider", *(x.name for x in extra))}
    base = lx.work_queue(nu, grants=frozenset(g.GRANTS) | every | set(grants))
    return replace(base, actions=(*base.actions, oracles.consider(at=(None,)), *extra))


def machine(nu=lx.NU, extra=(), hosted=None, floor=None):
    floor = floor or QueueFloor()
    decl = declared(nu, extra)
    binding = lx.board(floor, decl)
    if hosted:
        oracle_calls = components.oracle_calls(lx.MEASURES, hosted)
        binding = replace(binding, binds={**binding.binds, "oracle calls": oracle_calls})
    return floor, decl, binding, Evaluator(binding, **BASE)


def at_what_if(ev):
    """Case c1 at doing with no defects, c2 at queued: L = (5, 0, 0) (crew-stations section 5)."""
    x, _ = ev.resolve(g.x0({"c1": 0, "c2": 0}), g.ask("ana", Act("take", "c1")))
    return x


def consider(ev, x, *candidates, who="ana"):
    return ev.resolve(x, g.ask(who, Act("consider", None, {"candidates": tuple(candidates)})))


def processed(values):
    return values["reply.result"].processed


def cases(x):
    """The game measures' inputs on a state, built apart from the components (the spec's own reading)."""
    return {
        c: {"σ": x["held"].sigma[c], "defects": x["world"][(c, "defects")][0]}
        for c in x["held"].sigma
    }


def formula(x, act, nu=None):
    """L-hat and Delta by spec 2.3: the measures on the belief as if ``act`` had actuated, less the measures now."""
    now = cases(x)
    then = {c: dict(v) for c, v in now.items()}
    then[act.case]["σ"] = lx.tau(act.action, now[act.case]["σ"], act.params)
    then[act.case].update(lx.defects_value(act.params))
    l_now, l_hat = (tuple(o(s) for o in lx.MEASURES) for s in (now, then))
    return l_hat, tuple(b - a for a, b in zip(l_now, l_hat, strict=True))


SUBMIT_C1, TAKE_C2 = Act("submit", "c1"), Act("take", "c2")
FIX_C1 = Act("fix", "c1", {"defects": 2})

# the worked what-if


def test_logical_fa1_the_game_what_if_gives_the_estimates_of_crew_stations_section_5():
    _, _, _, ev = machine()
    x = at_what_if(ev)
    assert tuple(o(cases(x)) for o in lx.MEASURES) == (5, 0, 0)
    _, v = consider(ev, x, SUBMIT_C1, TAKE_C2)
    first, second = processed(v).answers
    assert (first.act, first.value.l_hat, first.value.delta) == (SUBMIT_C1, (4, 1, 0), (-1, 1, 0))
    assert (second.act, second.value.l_hat, second.value.delta) == (TAKE_C2, (4, 0, 0), (-1, 0, 0))
    nu = lx.NU["submit"]
    assert sum(n * d for n, d in zip(nu, first.value.delta, strict=True)) == -1
    assert sum(n * d for n, d in zip(nu, second.value.delta, strict=True)) == -2
    assert (
        first.ruling.status == second.ruling.status == "allowed"
    )  # both pass the directional rule


# one candidate and several


def test_logical_fa1_considering_one_candidate_returns_its_estimate_alone():
    _, _, _, ev = machine()
    x = at_what_if(ev)
    _, v = consider(ev, x, TAKE_C2)
    (only,) = processed(v).answers
    assert (only.act, only.case, only.value.delta) == (TAKE_C2, "c2", (-1, 0, 0))


def test_logical_fa1_considering_several_returns_one_answer_per_candidate_in_order():
    _, _, _, ev = machine()
    x = at_what_if(ev)
    asked = (TAKE_C2, SUBMIT_C1, FIX_C1, TAKE_C2)
    _, v = consider(ev, x, *asked)
    assert [answer.act for answer in processed(v).answers] == list(
        asked
    )  # also a repeated candidate


def test_logical_fa1_a_single_act_as_the_candidates_is_one_candidate():
    _, _, _, ev = machine()
    x = at_what_if(ev)
    _, v = ev.resolve(x, g.ask("ana", Act("consider", None, {"candidates": SUBMIT_C1})))
    assert [answer.act for answer in processed(v).answers] == [SUBMIT_C1]


# equal to the resolution's own estimate where a rule is declared


@pytest.mark.parametrize("act", [SUBMIT_C1, TAKE_C2, FIX_C1, Act("fix", "c1", {"defects": 0})])
def test_logical_fa1_the_estimate_equals_the_resolutions_own_when_a_rule_is_declared(act):
    _, _, _, ev = machine()
    x = at_what_if(ev)
    _, own = ev.resolve(x, g.ask("ana", act))  # the write driven through the evaluator
    resolution_estimate = own["metric evaluation.estimate"]
    assert resolution_estimate is not None  # a rule is declared for it
    _, v = consider(ev, x, act)
    (found,) = processed(v).answers
    assert found.value == resolution_estimate  # L-hat, Delta and the reads: the resolution's, whole
    # and the ruling is the rule check's: allowed where the resolution was permissible, the refusal's kind otherwise
    verdict = own["rule check.verdict"]
    assert (found.ruling.status, found.ruling.kinds) == (verdict.status, verdict.kinds)


def test_logical_fa1_the_estimate_equals_the_resolutions_own_on_a_state_with_outside_change():
    _, _, _, ev = machine()
    x = at_what_if(ev)
    # the outside change: the world edited directly (not by a resolution), c1 gets defects and a bumped token
    world = dict(x["world"])
    _, token = world[("c1", "defects")]
    world[("c1", "defects")] = (3, token + 1)
    x = {**x, "world": world}
    assert x["world"] != at_what_if(ev)["world"]  # the change is there
    before = at_what_if(ev)
    moved = 0
    for act in (Act("take", "c2"), Act("fix", "c1", {"defects": 0})):
        _, own = ev.resolve(x, g.ask("ana", act))
        resolution_estimate = own["metric evaluation.estimate"]
        assert resolution_estimate is not None  # a rule is declared and the act is not refused
        _, v = consider(ev, x, act)
        assert processed(v).answers[0].value == resolution_estimate
        moved += processed(consider(ev, before, act)[1]).answers[0].value != resolution_estimate
    assert moved  # the outside change shows in at least one estimate: the test is not vacuous


# by spec 2.3's formula where no rule is declared


def test_logical_fa1_without_a_rule_the_estimate_follows_the_formula_of_spec_2_3():
    _, decl, _, ev = machine(nu={})
    assert all(a.rule is None for a in decl.actions)
    x = at_what_if(ev)
    _, own = ev.resolve(x, g.ask("ana", SUBMIT_C1))
    assert (
        own["metric evaluation.estimate"] is None
    )  # the resolution computes none for an action under no rule
    asked = (SUBMIT_C1, TAKE_C2, FIX_C1)
    _, v = consider(ev, x, *asked)
    for found, act in zip(processed(v).answers, asked, strict=True):
        l_hat, delta = formula(x, act)
        assert (found.value.l_hat, found.value.delta) == (l_hat, delta)
        assert found.ruling is None  # no rule, no ruling
    assert processed(v).answers[2].value.delta == (0, 0, 2)  # fix declares its defects


def test_logical_fa1_a_candidate_under_a_rule_has_the_rulings_of_the_rule_check():
    _, _, _, ev = machine()
    x = at_what_if(ev)
    _, v = consider(ev, x, SUBMIT_C1, FIX_C1)
    ok, broken = processed(v).answers
    assert ok.ruling.status == "allowed"
    assert (broken.ruling.status, broken.ruling.kinds) == ("refused", ("improvement rule broken",))
    assert broken.ruling.names == ("fix",)


def test_logical_fa1_considering_does_not_filter_by_the_candidates_affordance():
    """A candidate not afforded at its case's stage still gets the formula's estimate (flagged F-11)."""
    _, _, _, ev = machine()
    x = at_what_if(ev)
    approve = Act("approve", "c1")  # c1 is at doing, approve is afforded at review
    _, v = consider(ev, x, approve)
    (found,) = processed(v).answers
    assert found.value.delta == formula(x, approve)[1]


def test_logical_fa1_an_unfit_candidate_is_refused_in_its_row_and_the_rest_are_computed():
    _, _, _, ev = machine()
    x = at_what_if(ev)
    bad = {
        "undeclared": Act("bogus", "c1"),
        "measurement": Act("a_y"),
        "case not held": Act("take", "c9"),
        "malformed": Act("take", "c2", {"colour": "red"}),
        "an execute": Act("consider", None, {"candidates": ()}),
    }
    _, v = consider(ev, x, *bad.values(), TAKE_C2)
    *refused, good = processed(v).answers
    assert good.value.delta == (-1, 0, 0)
    assert [answer.value for answer in refused] == [None] * len(bad)
    assert [answer.ruling.kinds[0] for answer in refused] == [
        "undeclared action",
        "not a write action",
        "case not held",
        "malformed draft",
        "not a write action",
    ]
    assert isinstance(v["decide.decision"], Permissible)  # the execute itself is permissible


WRONG_FORM = {"candidate": [Act("take", ["c2"]), Act(7, "c2")], "take": [Act("take", "c2", None)]}


@pytest.mark.parametrize(("name", "bad"), [(n, c) for n, cs in WRONG_FORM.items() for c in cs])
def test_logical_fa1_a_candidate_of_the_wrong_form_is_a_malformed_draft(name, bad):
    _, _, _, ev = machine()
    _, v = consider(ev, at_what_if(ev), bad, TAKE_C2)
    refused, good = processed(v).answers
    assert good.value.delta == (-1, 0, 0) and refused.value is None
    assert refused.ruling == fx.refused([("malformed draft", name)])  # a text action is named


def test_logical_fa1_the_direct_call_gives_what_the_execute_returns():
    _, decl, _, ev = machine()
    x = at_what_if(ev)
    _, v = consider(ev, x, SUBMIT_C1, TAKE_C2)
    obs = {
        k: fx.Read(val, tok, "work queue", 1, "queue listing")
        for k, (val, tok) in x["world"].items()
    }
    direct = oracles.expected_metric(decl, lx.MEASURES, x["held"].sigma, obs, (SUBMIT_C1, TAKE_C2))
    assert [(answer.act, answer.value.l_hat, answer.value.delta) for answer in direct.answers] == [
        (answer.act, answer.value.l_hat, answer.value.delta) for answer in processed(v).answers
    ]


def test_logical_fa1_the_expected_metric_needs_a_metric_part():
    base = lx.work_queue()
    with pytest.raises(ValueError, match="metric"):
        replace(base, metric=None, actions=(*base.actions, oracles.consider(at=(None,))))


# W-54, W-55 (T-16's last clause)


def test_logical_fa1_the_estimate_reaches_reply_on_w54_and_raise_events_on_w55():
    _, _, _, ev = machine()
    x = at_what_if(ev)
    _, v = consider(ev, x, SUBMIT_C1, TAKE_C2)
    assert processed(v) == v["metric evaluation.processed"]  # W-54: the value reaches reply
    assert (
        v["metric evaluation.estimate"] is None
    )  # no estimate on W-24's port: the resolution computes none
    assert v["metric evaluation.metrics"] is None
    (decision,) = [z for z in g.record([v]) if z.env.kind == "decision"]
    assert decision.payload["processed"] == processed(v)  # W-55: the event carries it whole
    assert decision.payload["estimate"] is None
    # and no wire takes it to decide, actuate or advance: the verdict and the world are those of no result
    assert isinstance(v["decide.decision"], Permissible)
    assert v["actuate.move_result"] == fx.MoveResult("applied", ())


def test_logical_fa1_a_refused_execute_returns_no_result_and_runs_no_oracle():
    ran, by_metric = [], oracles.metric_process(lx.MEASURES)
    _, _, _, ev = machine(hosted={"consider": lambda s: ran.append(s) or by_metric(s)})
    x = at_what_if(ev)
    for who, name, params in (
        ("cy", "consider", {"candidates": (TAKE_C2,)}),  # a reviewer is granted it, so...
        ("zed", "consider", {"candidates": (TAKE_C2,)}),  # not a verified actor
        ("ana", "consider", {"colour": "red"}),  # malformed draft
        ("ana", "consider", {"candidates": ()}),  # no candidate
    ):
        _, v = ev.resolve(x, g.ask(who, Act(name, None, params)))
        if who == "cy":
            assert isinstance(v["decide.decision"], Permissible)
            continue
        assert isinstance(v["decide.decision"], Refusal), (who, params)
        assert getattr(v["reply.result"], "processed", None) is None
        assert v["metric evaluation.processed"] is None
    assert len(ran) == 1  # only the permissible execute ran the oracle


# the battery: runs bound over an emulated world, returning analysis data directly and through a later execute


def analysis(seed: int) -> dict[str, object]:
    """One run of the work queue game bound over an emulated world: its analysis data (spec 6.5 and 6.6)."""
    floor = g.Floor(seed=seed)
    run = g.play(floor)
    diagnosis = g.diagnose(run)
    return {
        "seed": seed,
        "resolutions": len(run.resolutions),
        "measured": tuple(g.measured(run.record)),
        "residuals": tuple(w.residual for w in g.windows(run.record)),
        "failed": diagnosis.failed,
    }


def battery_extra():
    return (
        oracles.execute("simulate", at=(None,), params=frozenset({"seed"})),
        oracles.execute("start", at=(None,), params=frozenset({"seed"}), latency="later"),
        oracles.execute("collect", at=(None,), params=frozenset({"job"})),
    )


def battery_processes(jobs=None):
    jobs = jobs or oracles.Jobs(lambda params: analysis(params["seed"]))
    return {
        "simulate": lambda s: tuple(analysis(it.now["seed"]) for it in s.items),
        "start": jobs.start,
        "collect": jobs.ask,
    }


def battery():
    jobs = oracles.Jobs(lambda params: analysis(params["seed"]))
    return jobs, machine(extra=battery_extra(), hosted=battery_processes(jobs))


def run(ev, x, name, **params):
    return ev.resolve(x, g.ask("ana", Act(name, None, params)))


def test_logical_fa1_a_run_bound_over_an_emulated_world_returns_analysis_data_directly():
    _, (_, decl, _, ev) = battery()
    assert decl.action("simulate").hooks.latency == "immediate"
    for seed in (0, 1):
        _, v = run(ev, g.x0(), "simulate", seed=seed)
        (found,) = processed(v).answers
        assert found.value == analysis(seed)
        assert found.value["measured"] and found.value["resolutions"] > 1
    assert analysis(0) != analysis(1)  # the two seeds are two runs


def test_logical_fa1_a_long_running_oracle_holds_its_job_and_a_later_execute_asks_it():
    jobs, (_, decl, _, ev) = battery()
    assert decl.action("start").hooks.latency == "later"
    x = g.x0()
    tickets = {}
    for seed in (0, 1):
        x, v = run(ev, x, "start", seed=seed)  # execute 1 starts the run
        (started,) = processed(v).answers
        tickets[seed] = started.value
        assert not isinstance(started.value, dict)  # the ticket, not the result
    assert len(jobs.held) == 2  # the hosted oracle holds the jobs; the state holds none
    for seed in (0, 1):
        x, v = run(ev, x, "collect", job=tickets[seed])  # execute 2 asks that oracle
        (done,) = processed(v).answers
        assert done.value == analysis(seed)
    x, v = run(ev, x, "collect", job="job-none")
    assert processed(v).answers[0].value == "unknown job"
    # byoo stores no job result: the state is a function of the actuated writes alone
    assert set(x) == {"world", "held"} and x["world"] == g.x0()["world"]
    assert x["held"].sigma == g.x0()["held"].sigma and x["held"].y is None


def jobs_scoped(case, **now):
    return oracles.Scoped("x", (oracles.Item(None, case, now),), {})


def test_logical_fa1_a_job_is_collected_only_by_the_case_it_was_started_for():
    jobs = oracles.Jobs(lambda params: ("result", params["seed"]))
    (ticket,) = jobs.start(jobs_scoped("A", seed=1))
    assert jobs.ask(jobs_scoped("A", job=ticket)) == (("result", 1),)
    wrong = jobs.ask(jobs_scoped("B", job=ticket))
    assert wrong == ("unknown job",)
    assert wrong == jobs.ask(jobs_scoped("B", job="job-none"))  # no oracle on which tickets exist


def test_logical_fa1_a_case_less_job_is_collected_only_case_less_and_a_cased_job_not_case_less():
    jobs = oracles.Jobs(lambda params: params["seed"])
    (none_ticket,) = jobs.start(jobs_scoped(None, seed=7))
    (a_ticket,) = jobs.start(jobs_scoped("A", seed=8))
    assert jobs.ask(jobs_scoped(None, job=none_ticket)) == (7,)
    assert jobs.ask(jobs_scoped("A", job=none_ticket)) == ("unknown job",)
    assert jobs.ask(jobs_scoped(None, job=a_ticket)) == ("unknown job",)
    assert jobs.ask(jobs_scoped("A", job=a_ticket)) == (8,)


def collected(ev, x, params):
    """What the public resolution answers a collect: the refusal, or the one answer's value (never an exception)."""
    _, v = ev.resolve(x, g.ask("ana", Act("collect", None, params)))
    reply = v["reply.result"]
    if getattr(reply, "processed", None) is None:
        assert isinstance(reply.decision, Refusal)
        return "refused"
    return processed(v).answers[0].value


@pytest.mark.parametrize("job", [[1], {"a": 1}, ["job-0"], ("job-0",)])
def test_logical_fa1_collecting_a_malformed_ticket_is_refused_never_a_crash(job):
    jobs, (_, _, _, ev) = battery()
    x, _ = run(ev, g.x0(), "start", seed=0)
    assert jobs.held
    assert collected(ev, x, {"job": job}) == "refused"  # not a hashable scalar: a malformed draft


def test_logical_fa1_collecting_a_scalar_that_is_not_a_ticket_says_unknown_job():
    _, (_, _, _, ev) = battery()
    x, _ = run(ev, g.x0(), "start", seed=0)
    assert collected(ev, x, {"job": 3}) == "unknown job"


def test_logical_fa1_collecting_with_no_ticket_or_other_params_is_refused_never_a_crash():
    _, (_, _, _, ev) = battery()
    for params in ({}, {"job": "job-0", "extra": 1}, {"other": "job-0"}):
        assert collected(ev, g.x0(), params) == "refused"
    assert collected(ev, g.x0(), {"job": "job-none"}) == "unknown job"


def test_logical_fa1_asking_the_hosted_oracle_for_a_non_str_ticket_says_unknown_job():
    jobs = oracles.Jobs(lambda params: 1)
    for bad in ([1], {"a": 1}, 3, None):
        assert jobs.ask(jobs_scoped(None, job=bad)) == ("unknown job",)
    assert jobs.ask(oracles.Scoped("x", (oracles.Item(None, None, {}),), {})) == ("unknown job",)


def test_logical_fa1_the_battery_is_the_same_direct_or_through_a_later_execute():
    _, (_, _, _, ev) = battery()
    x = g.x0()
    for seed in (0, 1):
        x, direct = run(ev, x, "simulate", seed=seed)
        x, began = run(ev, x, "start", seed=seed)
        ticket = processed(began).answers[0].value
        x, later = run(ev, x, "collect", job=ticket)
        assert processed(direct).answers[0].value == processed(later).answers[0].value


# T-2 and T-3 on the game


def strip(x):
    """The state but for the resolution index: the world, the positions and the values of y."""
    y = x["held"].y
    return x["world"], dict(x["held"].sigma), None if y is None else y[0]


def test_logical_fa1_considering_and_simulating_never_write_y_or_the_domain_in_the_game():
    _, _, _, ev = machine(extra=battery_extra(), hosted=battery_processes())
    script = [
        ("ana", Act("take", "c1")),
        ("cy", Act("a_y")),
        ("ana", Act("fix", "c1", {"defects": 0})),
        ("ana", Act("submit", "c1")),
        ("cy", Act("approve", "c1")),
        ("cy", Act("a_y")),
    ]
    calls = [
        ("ana", Act("consider", None, {"candidates": (SUBMIT_C1, TAKE_C2, FIX_C1)})),
        ("cy", Act("consider", None, {"candidates": (Act("approve", "c1"),)})),
        ("ana", Act("simulate", None, {"seed": 0})),
    ]
    plain = quiet = g.x0()
    for who, move in script:
        quiet, _ = ev.resolve(quiet, g.ask(who, move))
        plain, _ = ev.resolve(plain, g.ask(who, move))
        for who2, call in calls:
            before = plain
            plain, v = ev.resolve(plain, g.ask(who2, call))
            assert isinstance(v["decide.decision"], Permissible)
            assert strip(plain) == strip(before) and plain["held"].n == before["held"].n + 1
        assert strip(plain) == strip(quiet), move
    assert (
        plain["held"].y[0] == quiet["held"].y[0]
    )  # the assessment is a_y's alone, whatever the executes


def test_logical_fa1_a_result_reaches_a_decision_only_through_a_declared_rule_in_the_game():
    verdicts = {}
    for label, nu in (("rule", lx.NU), ("no rule", {})):
        _, _, _, ev = machine(nu=nu)
        x = at_what_if(ev)
        _, alone = ev.resolve(x, g.ask("ana", FIX_C1))
        after, shown = consider(ev, x, FIX_C1)  # the result says Delta is (0, 0, 2) in both
        _, then = ev.resolve(after, g.ask("ana", FIX_C1))
        assert processed(shown).answers[0].value.delta == (0, 0, 2)
        verdicts[label] = (alone["decide.decision"], then["decide.decision"])
        assert (
            then["rule check.verdict"] == alone["rule check.verdict"]
        )  # the result changes no check
    assert all(isinstance(d, Refusal) for d in verdicts["rule"])  # the rule reads Delta (its own)
    assert all(isinstance(d, Permissible) for d in verdicts["no rule"])
    assert [c for c, *_ in verdicts["rule"][1].refusals] == ["rule check"]


def test_logical_fa1_an_execute_without_a_bound_process_hook_or_measures_says_so():
    oracle_calls = components.oracle_calls((), {})
    q = oracles.Scoped("peek", (oracles.Item(None, None, {}),), {})
    with pytest.raises(LookupError, match="peek"):
        oracle_calls({"questions": q})


def test_logical_fa1_a_read_or_an_execute_has_its_as_if_equal_to_its_belief_and_carries_no_rule():
    _, decl, _, ev = machine()
    x = at_what_if(ev)
    obs = {k: fx.Read(v, t, "world", 0, "world lookup") for k, (v, t) in x["world"].items()}
    view = Action("view", frozenset(), (None,), kind="read", rel=frozenset({"defects"}))
    d = replace(decl, actions=(*decl.actions, view))
    for name in ("consider", "view"):
        q = oracles.questions_for(d, x["held"].sigma, obs, Act(name, "c2", {"candidates": ()}))
        assert q.as_if == q.now  # no case moves and nothing is written (I-2)
    write = oracles.questions_for(d, x["held"].sigma, obs, Act("take", "c2"))
    assert write.as_if != write.now  # the contrast: a write moves the case
    for kind in ("read", "execute"):  # and a rule cannot be carried by either
        with pytest.raises(ValueError, match="no rule"):
            Action("x", frozenset(), (None,), kind=kind, rule=Rule("inform only"))
