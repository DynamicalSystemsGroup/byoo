"""The review desk played against today's contracts: F1, F2, Q8 and Q9.

Each test pins what the contract does today. A change to the contract that a row recommends turns its test red.
"""

from __future__ import annotations

import dataclasses

import pytest
from functional import base as ex
from functional.base import Pos, Who
from logical import declarations, listing
from logical.declarations import Condition, Roles

from contract_examples import review_desk
from contract_examples.review_desk import (
    GRANTS,
    MU,
    PLAYBOOK,
    Desk,
    desk,
    reasons,
    refusals,
    warnings,
)

REPORT = ("accept", "accept")
OUTSTANDING = {("m1", "reports"): ("accept", None)}
SPLIT = {("m1", "reports"): ("accept", "reject")}
SETTLED = {("m1", "reports"): REPORT}
UNDETERMINED = (("state check", ("cannot be determined",), ("reports_settled",)),)


def test_the_desk_fills_roles_metric_and_ledger_and_plays_a_move_through():
    d = Desk(OUTSTANDING)
    assert d.decl.roles and d.decl.metric and d.decl.ledger
    moved = d.resolve("rae", "report", reports=REPORT)
    assert not refusals(moved) and moved["actuate.move_result"].kind == "applied"
    assert moved["actuate.move_result"].written
    assert d.world.values()[("m1", "reports")] == REPORT
    assessed = d.resolve("ed", "a_y", case=None)["decide.decision"]
    assert assessed.metrics.values == (0.0,)
    kinds = [z.env.kind for z in d.log.stores["desk log"]]
    assert kinds == ["decision", "decision"]
    d.resolve("ed", "decide")
    assert d.x["held"].sigma["m1"] == Pos("decided", status="closed")
    assert d.log.stores["desk log"][-1].env.kind == "stage entered"
    log = d.log.stores["desk log"]
    for case in {z.env.case for z in log}:  # the pipeline links each case's entries (C-B3.8)
        mine = [z for z in log if z.env.case == case]
        assert ex.check_chain(mine, mine[-1].env.hash) == ex.Chain(True, None, True)
    assert any(z.env.predecessor for z in log)


# F1: a guard may be undetermined.


def test_f1_a_must_guard_that_cannot_be_determined_refuses_and_is_not_a_false_guard():
    undetermined = refusals(Desk(OUTSTANDING).resolve("ed", "decide"))
    assert undetermined == UNDETERMINED
    assert refusals(Desk(SPLIT).resolve("ed", "decide")) == (
        ("state check", ("not admissible",), ("reports_settled",)),
    )
    assert not refusals(Desk(SETTLED).resolve("ed", "decide"))


def test_f1_a_should_guard_that_cannot_be_determined_warns_in_its_own_kind_and_is_permissible():
    for state in (OUTSTANDING, {}):  # a report outstanding, and reports never read
        v = Desk(state).resolve("ed", "advise")
        assert not refusals(v) and warnings(v) == (("cannot be determined", "reports_settled"),)
    assert warnings(Desk(SPLIT).resolve("ed", "advise")) == (("not met", "reports_settled"),)
    assert warnings(Desk(SETTLED).resolve("ed", "advise")) == ()


def test_f1_an_undetermined_guard_moves_nothing_and_writes_nothing():
    d = Desk(OUTSTANDING)
    d.resolve("ed", "decide")
    assert d.x["held"].sigma["m1"] == Pos("review")
    assert d.world.values() == OUTSTANDING


# F2: a grant names a stage, so permission reads the state.


def test_f2_the_same_referee_is_admitted_at_review_and_refused_by_the_role_at_revision():
    at_review = Desk(OUTSTANDING, stage="review").resolve("rae", "report", reports=REPORT)
    assert not refusals(at_review)
    at_revision = Desk(OUTSTANDING, stage="revision").resolve("rae", "report", reports=REPORT)
    assert refusals(at_revision) == (("role check", ("not permissible to the role",), ("report",)),)


def test_f2_the_action_is_afforded_at_both_stages_so_only_the_grant_reads_the_stage():
    report = desk().action("report")
    assert report.afforded_at(Pos("review")) and report.afforded_at(Pos("revision"))
    stages = {s for r, a, s in desk().roles.grants if (r, a) == ("referee", "report")}
    assert stages == {"review"}
    assert desk().roles.mu == {
        "authors": {"author"},
        "referees": {"referee"},
        "editors": {"editor"},
    }


# Q8: why a condition is undetermined, played as a guard condition.


def test_q8_a_guard_says_why_it_is_undetermined_and_two_reasons_give_two_refusals_each_naming_its_reason():
    outstanding = Desk(OUTSTANDING).resolve("ed", "decide")
    unread = Desk({}).resolve("ed", "decide")
    assert refusals(outstanding) == refusals(unread) == UNDETERMINED
    assert reasons(outstanding) == {"reports_settled": "a report is outstanding"}
    assert reasons(unread) == {"reports_settled": "the reports have not been read"}
    assert [f.name for f in dataclasses.fields(Condition)] == [
        "name",
        "fn",
        "reads",
        "y",
        "forecast",
        "over",
        "posterior",
    ]
    names = {f.name for f in dataclasses.fields(declarations.GameDeclaration)}
    assert {n for n in names if "coupl" in n.lower()} == {"couplings"}  # the slot, C-K7
    assert [n for n in dir(declarations) if "coupl" in n.lower()] == ["Coupling"]


# Q9: a playbook, addressed by role and stage, listed with each row.


def listed(decl, who="rae", state=OUTSTANDING):
    """The rows of the listing for ``who`` on a desk of ``decl``, by action."""
    d = Desk(state, decl=decl)
    return {r.action: r for r in listing.evaluate(d.binding, d.x, f"tok-{who}").rows}


def texts(row):
    return [p.text for p in row.plays]


def with_playbook(*plays):
    return dataclasses.replace(desk(), playbook=tuple(plays))


def bare():
    """The desk built with no playbook argument at all."""
    d = desk()
    return declarations.GameDeclaration(
        **{f.name: getattr(d, f.name) for f in dataclasses.fields(d) if f.name != "playbook"}
    )


def verdicts(decl, who, state=OUTSTANDING):
    return {
        a: (r.verdict, r.warnings, r.estimate, r.unevaluated)
        for a, r in listed(decl, who, state).items()
    }


def test_q9_the_desks_referee_at_review_sees_the_declared_plays_and_another_role_or_stage_sees_none():
    d = Desk(OUTSTANDING)
    referee, editor = (p.text for p in PLAYBOOK)
    assert d.decl.playbook == PLAYBOOK
    assert texts(listed(d.decl, "rae")["report"]) == [referee]
    assert {a: texts(r) for a, r in listed(d.decl, "ed").items() if a != "a_y"} == {
        a: [editor] for a in ("advise", "request_revision", "decide")
    }
    # another role: the editor's rows carry none of the referee's play; another stage: the referee granted
    # the report at revision (the desk's grant is for review alone) sees the case there, and no play
    assert referee not in {t for r in listed(d.decl, "ed").values() for t in texts(r)}
    granted = dataclasses.replace(
        d.decl, roles=Roles(MU, GRANTS | {("referee", "report", "revision")})
    )
    at_revision = Desk(OUTSTANDING, stage="revision", decl=granted)
    rows = listing.evaluate(at_revision.binding, at_revision.x, "tok-rae").rows
    assert [(r.action, r.plays) for r in rows] == [("report", ())]


def test_q9_an_action_keeps_its_own_guidance_apart_from_the_plays():
    rows = listing.evaluate(Desk(OUTSTANDING).binding, Desk(OUTSTANDING).x, "tok-rae").rows
    assert {f.name for f in dataclasses.fields(rows[0])} >= {"plays"}
    assert not {f.name for f in dataclasses.fields(rows[0])} & {"guidance", "playbook"}


def test_a_game_with_an_empty_playbook_and_one_with_none_assemble_and_run_alike():
    empty, none = with_playbook(), bare()
    assert empty.playbook == none.playbook == ()
    for decl in (empty, none):
        assert {a: r.plays for a, r in listed(decl, "ed").items()} == {
            a: () for a in ("advise", "request_revision", "decide", "a_y")
        }
    assert verdicts(empty, "ed") == verdicts(none, "ed")


def test_plays_at_one_address_are_listed_in_declared_order_and_an_address_with_none_lists_none():
    one, two, other = (declarations.Play(t, "referee", "review") for t in ("one", "two", "other"))
    other = declarations.Play("elsewhere", "editor", "review")
    rows = listed(with_playbook(two, other, one), "rae")
    assert texts(rows["report"]) == ["two", "one"]
    assert texts(listed(with_playbook(other), "rae")["report"]) == []


def test_a_play_with_no_role_is_for_every_role_and_one_with_no_stage_for_every_stage():
    anyrole = declarations.Play("any role", stage="review")
    anystage = declarations.Play("any stage", role="referee")
    anything = declarations.Play("anything")
    decl = with_playbook(anyrole, anystage, anything)
    assert texts(listed(decl, "rae")["report"]) == ["any role", "any stage", "anything"]
    assert texts(listed(decl, "ed")["decide"]) == ["any role", "anything"]
    granted = Roles(MU, GRANTS | {("referee", "report", "revision")})
    revised = Desk(OUTSTANDING, stage="revision", decl=dataclasses.replace(decl, roles=granted))
    rows = listing.evaluate(revised.binding, revised.x, "tok-rae").rows
    assert [texts(r) for r in rows] == [["any stage", "anything"]]


def test_a_row_of_no_case_meets_only_plays_with_no_stage():
    staged = declarations.Play("staged", "editor", "review")
    unstaged = declarations.Play("unstaged", "editor")
    assessment = listed(with_playbook(staged, unstaged), "ed")["a_y"]
    assert assessment.case is None and texts(assessment) == ["unstaged"]


def test_a_play_naming_an_undeclared_role_or_stage_is_refused_at_assembly_naming_the_playbook():
    with pytest.raises(ValueError, match=r"playbook.*undeclared role 'janitor'"):
        with_playbook(declarations.Play("x", role="janitor"))
    with pytest.raises(ValueError, match=r"playbook.*undeclared stage 'lunch'"):
        with_playbook(declarations.Play("x", stage="lunch"))
    for role, stage in (("referee", None), (None, "decided"), ("editor", "revision"), (None, None)):
        assert with_playbook(declarations.Play("x", role, stage)).playbook


def test_a_play_with_an_empty_text_or_a_fourth_value_for_whether_it_worked_is_refused():
    for text in ("", "  "):
        with pytest.raises(ValueError, match=r"playbook.*empty text"):
            with_playbook(declarations.Play(text))
    with pytest.raises(ValueError, match=r"playbook.*'maybe'"):
        with_playbook(declarations.Play("x", worked="maybe"))
    for worked in (None, "yes", "no", "cannot be determined"):
        assert with_playbook(declarations.Play("x", worked=worked)).playbook[0].worked == worked


def run(decl):
    """The desk's real move sequence on ``decl``: each move's checks, then the held state and the world."""
    d, out = Desk(OUTSTANDING, decl=decl), []
    for who, action, params in (
        ("ann", "submit", {"manuscript": "m"}),
        ("rae", "report", {"reports": REPORT}),
        ("rae", "advise", {}),
        ("ed", "decide", {}),
        ("ed", "decide", {}),
    ):
        v = d.resolve(who, action, **params)
        out.append((v["decide.decision"], v["state check.verdict"], v["role check.verdict"]))
    return out, d.x["held"], d.world.values()


def test_what_a_play_says_and_whether_it_worked_change_neither_the_listing_nor_any_moves_result():
    a = with_playbook(declarations.Play("Read it once.", "referee", "review", "yes"))
    b = with_playbook(declarations.Play("Do something else entirely.", "referee", "review", "no"))
    assert verdicts(a, "rae") == verdicts(b, "rae")
    assert texts(listed(a, "rae")["report"]) != texts(listed(b, "rae")["report"])
    assert run(a) == run(b) == run(desk())


def test_one_fixture_with_and_without_its_playbook_gives_every_move_the_same_result():
    assert run(desk()) == run(dataclasses.replace(desk(), playbook=())) == run(bare())


def test_plays_with_each_value_for_whether_they_worked_and_none_are_listed_alike_in_declared_order():
    values = ("no", None, "yes", "cannot be determined")
    plays = [declarations.Play(f"p{i}", "referee", "review", w) for i, w in enumerate(values)]
    assert texts(listed(with_playbook(*plays), "rae")["report"]) == ["p0", "p1", "p2", "p3"]


@pytest.mark.parametrize("field", ["role", "stage"])
@pytest.mark.parametrize("name", ["report", "reports_settled", "reports outstanding", "decision"])
def test_a_play_naming_an_action_condition_metric_or_ledger_kind_is_refused_naming_the_playbook(
    name, field
):
    with pytest.raises(ValueError, match=r"playbook.*undeclared (role|stage)"):
        with_playbook(declarations.Play("x", **{field: name}))


def test_a_game_with_no_roles_slot_accepts_a_play_at_the_role_none_and_refuses_another():
    d = dataclasses.replace(desk(), roles=None, playbook=())
    kept = dataclasses.replace(d, playbook=(declarations.Play("for none", role="none"),))
    assert kept.playbook[0].role == "none"
    assert all(texts(r) == ["for none"] for r in listed(kept, "rae").values())
    with pytest.raises(ValueError, match=r"playbook.*undeclared role 'referee'"):
        dataclasses.replace(d, playbook=(declarations.Play("x", role="referee"),))


def test_a_player_holding_two_roles_meets_the_plays_of_both():
    decl = with_playbook(*PLAYBOOK, declarations.Play("for neither", "author"))
    saved = dict(review_desk.TOKENS)
    review_desk.TOKENS["tok-rae"] = Who("rae", ("referees", "editors"))
    try:
        rows = listed(decl, "rae")
    finally:
        review_desk.TOKENS.clear()
        review_desk.TOKENS.update(saved)
    both = [p.text for p in PLAYBOOK]
    assert texts(rows["report"]) == texts(rows["decide"]) == both


def test_the_ledger_and_the_event_kinds_hold_no_field_for_whether_a_play_worked():
    for kind in (declarations.LogRule, declarations.EventKind):
        names = {f.name for f in dataclasses.fields(kind)}
        assert not {n for n in names if "work" in n.lower() or "play" in n.lower()}
