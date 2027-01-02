"""FA-1's relevant information and the listed variables (T-13 of ``notes/mission-2/logical/FA-1.md``).

``Action.rel`` declares Rel_a; undeclared, it is what the action's guards read (K_phi, and y where a condition
reads it), its writes and the positions, and for the assessment y and the positions. A declared Rel_a replaces
the default whole. ``GameDeclaration.listed_variables(role, stage)`` is the union of Rel_a over the actions the role is granted
there (the assessment through its stage-free grant). The three reduced examples with roles give the derivation
of ``notes/mission-2/logical/crew-stations.md`` section 7.1. The execute's tests (T-14 and T-15, WP14d-U8b) are at
the end.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from functional import byoo
from functional.base import Act, HeldState, Shock
from functional.evaluate import Evaluator
from functional.examples import game as game_fx
from functional.examples import minimal as desk_fx
from functional.model import Tier
from logical import board as board_of
from logical import components, oracles, resolution
from logical.components import BASE
from logical.declarations import A_Y, Action, Condition, GameDeclaration, Hooks, Roles
from logical.examples import eligibility as eligibility_ex
from logical.examples import game as game_ex
from logical.examples import letters as letters_ex
from logical.examples import minimal as minimal_ex
from logical.examples import traceability as traceability_ex

S = "σ"


def listed_variables(decl: GameDeclaration, role: str, stage: str | None) -> set[str]:
    return set(decl.listed_variables(role, stage))


def override(decl: GameDeclaration, name: str, rel: frozenset[str]) -> GameDeclaration:
    actions = tuple(replace(a, rel=rel) if a.name == name else a for a in decl.actions)
    return replace(decl, actions=actions)


def test_logical_fa1_the_default_rel_is_guards_reads_writes_and_positions_with_y_for_a_condition_reading_it():
    d = letters_ex.letters()
    assert d.rel("write") == {"draft", S}  # writes draft; no guard
    assert d.rel("finish") == {"draft", S}  # guard has_draft reads draft
    assert d.rel("open") == {"request", S}
    assert d.rel("submit") == {S}  # no write, no guard: the position alone
    assert d.rel("send") == {"y", S}  # measured_complete reads y (C-K4's condition read)
    assert d.rel("sign") == {"signature", S}
    assert d.rel(A_Y) == {"y", S}  # a_y includes y
    # the default is a frozenset inside K u {sigma, y}
    assert isinstance(d.rel("write"), frozenset)


def test_logical_fa1_the_default_rel_of_an_action_whose_values_a_system_of_record_supplies_uses_its_fixed_wr():
    d = eligibility_ex.eligibility()
    assert d.rel("release") == {"released", "y", S}  # wr fixed; within_acceptable_range reads y
    assert d.rel("submit") == {"changed", S}  # SHOULD changes_something reads changed
    assert d.rel("review") == {S}


def test_logical_fa1_a_declared_rel_replaces_the_default_whole():
    d = override(letters_ex.letters(), "submit", frozenset({"request"}))
    assert d.rel("submit") == {"request"}  # the position is not there unless the override names it
    d = override(letters_ex.letters(), "write", frozenset({"draft", "request", "y"}))
    assert d.rel("write") == {"draft", "request", "y"}
    assert d.rel("finish") == {"draft", S}  # other actions keep their default


def test_logical_fa1_the_listed_variables_are_the_union_of_rel_over_granted_actions():
    d = letters_ex.letters()
    # the table of crew-stations 7.1, with the assessment's {y, sigma} where the role holds a_y
    assert listed_variables(d, "requester", None) == {"request", S}  # open, granted at no case
    assert listed_variables(d, "requester", "intake") == {S}  # submit
    assert listed_variables(d, "drafter", "drafting") == {
        "draft",
        "y",
        S,
    }  # write, finish, and a_y at "*"
    assert listed_variables(d, "signer", "signing") == {
        "signature",
        "y",
        S,
    }  # sign, return, send, a_y at none
    # a role at a stage it holds nothing: no listed variables
    assert listed_variables(d, "requester", "signing") == set()
    assert listed_variables(d, "nobody", "signing") == set()


def test_logical_fa1_a_stage_free_grant_reaches_the_listed_variables_at_every_stage():
    d = eligibility_ex.eligibility()  # the one role none, every action granted at "*"
    every = {"changed", "draft", "released", "y", S}
    for stage in (None, "amend", "review", "released"):
        assert listed_variables(d, "none", stage) == every


def test_logical_fa1_the_listed_variables_of_a_role_with_an_overridden_rel_are_exactly_the_union_with_it():
    d = override(letters_ex.letters(), "submit", frozenset({"request"}))
    assert listed_variables(d, "requester", "intake") == {"request"}  # replaced, no sigma
    d = override(letters_ex.letters(), "write", frozenset({"request"}))
    assert listed_variables(d, "drafter", "drafting") == {
        "request",
        "draft",
        "y",
        S,
    }  # finish keeps its default
    d = override(d, "finish", frozenset({"y"}))
    assert listed_variables(d, "drafter", "drafting") == {
        "request",
        "y",
        S,
    }  # sigma only from a_y's default
    d = override(d, "finish", frozenset({"request"}))
    d = replace(d, roles=Roles(d.roles.mu, d.roles.grants - {("drafter", A_Y, "*")}))  # type: ignore[union-attr]
    assert listed_variables(d, "drafter", "drafting") == {"request"}  # nothing but the overrides


def test_logical_fa1_the_listed_variables_of_traceability_follow_its_grants():
    d = traceability_ex.trace()
    # pass and redirect write nothing and have no guard: sigma; the assessment adds y
    assert listed_variables(d, "reviewer", "review") == {"y", S}
    assert listed_variables(d, "engineer", "attest") == {
        "attestation",
        "evidence",
        "requirements",
        "y",
        S,
    }
    assert listed_variables(d, "preparer", "analyse") == {
        "evidence",
        "requirements",
        S,
    }  # no assessment
    assert listed_variables(d, "preparer", "closed") == {
        "evidence",
        "requirements",
        S,
    }  # reopen at "*"


def test_logical_fa1_the_null_roles_slot_grants_every_action_the_process_declares():
    d = letters_ex.letters()
    bare = replace(d, roles=None)
    every = set().union(*(bare.rel(a.name) for a in bare.actions)) | bare.rel(A_Y)
    for stage in (None, "intake", "drafting", "signing", "sent"):
        assert listed_variables(bare, "none", stage) == every
    # without a metric part there is no assessment to hold
    plain = replace(bare, metric=None, ledger=None)
    with pytest.raises(KeyError):
        plain.rel(A_Y)
    assert (
        listed_variables(plain, "none", "drafting") == every - set()
    )  # y stays: send's guard reads it
    assert not plain.holds({"none"}, A_Y, None)


def test_logical_fa1_a_roles_part_with_a_null_mu_reads_its_grants_for_the_role_none():
    d = replace(letters_ex.letters(), roles=Roles(None, frozenset({("none", "write", "*")})))
    assert listed_variables(d, "none", "signing") == {"draft", S}


def test_logical_fa1_rel_names_stay_inside_k_sigma_and_y():
    d = traceability_ex.trace()
    known = {"requirements", "evidence", "attestation"}
    for a in d.actions:
        assert d.rel(a.name) <= known | {S, "y"}, a.name


def test_logical_fa1_an_action_has_a_kind_and_it_defaults_to_write():
    assert Action("x").kind == "write"
    assert Action("x", kind="read").kind == "read"
    with pytest.raises(ValueError, match="kind"):
        Action("x", kind="peek")


def test_logical_fa1_a_read_writes_nothing_and_has_no_rule():
    values = Action("v", frozenset({"a"}), ("s",), kind="read")
    assert values.written({"a": 1}) == frozenset()
    assert values.declared({"a": 1}) == {}
    with pytest.raises(ValueError, match="read"):
        Action("v", kind="read", values=lambda p: {"a": 1})
    with pytest.raises(ValueError, match="read"):
        Action("v", kind="read", wr=frozenset({"a"}))
    with pytest.raises(ValueError, match="read"):
        Action("v", kind="read", rule=object())  # type: ignore[arg-type]


def test_logical_fa1_a_condition_reading_y_puts_y_into_the_default_rel():
    never = Condition("c", lambda x: True, frozenset({"k"}), y=False)
    ready = Condition("r", lambda x: True, y=True)
    d = GameDeclaration(
        "t",
        (Action("g", at=("s",), guards=(("MUST", "c"), ("MUST", "r"))), Action("h", at=("s",))),
        lambda a, at, p: None,  # type: ignore[arg-type,return-value]
        conditions=(never, ready),
    )
    assert d.rel("g") == {"k", "y", S}
    assert d.rel("h") == {S}


# Executes (WP14d-U8b): T-14 and T-15.

PEEK = oracles.execute("peek", at=(None,))
WIRES = ("W-25", "W-26", "W-54", "W-55")


def desk_with(executes: bool):
    """The minimal example, a game with no metric part, with ``peek`` declared or not."""
    decl = minimal_ex.review()
    if executes:
        decl = replace(decl, actions=(*decl.actions, PEEK))
    binding = minimal_ex.board(desk_fx.Desk(decl))
    if executes:
        process = {"peek": lambda sc: tuple("seen" for _ in sc.items)}
        oracle_calls = components.oracle_calls((), process)
        binding = replace(binding, binds={**binding.binds, "oracle calls": oracle_calls})
    return decl, binding


def present(binding) -> set[str]:
    reduced = binding.reduce()
    return {k for k in WIRES if resolution.WIRES[k] in reduced.wires}


def test_logical_fa1_w54_and_w55_exist_exactly_with_an_execute():
    """T-14: W-54 and W-55 are present in every game with a metric part or an execute; absent only when both are null."""
    metric_only = game_ex.board(game_fx.Floor(), game_ex.work_queue())
    assert game_ex.work_queue().metric is not None and not game_ex.work_queue().has_executes
    assert present(metric_only) == set(WIRES)  # a metric part, no execute (F-12: uncoupled wires)
    decl, with_execute = desk_with(True)
    assert present(with_execute) == set(WIRES)  # even with C-K3 and C-K4 null: W-25 and W-26 stay
    assert {"C-K3", "C-K4"} <= with_execute.filling.off
    blocks = {b.name for b in with_execute.reduce().blocks}
    assert {
        "measure inputs",
        "oracle calls",
        "metric evaluation",
    } <= blocks  # filled by the hooks, not folded
    assert with_execute.filling.folded == {"role assignment", "role check", "rule check"}
    assert decl.metric is None and decl.has_executes
    _, without = desk_with(False)
    assert present(without) == set()  # the minimal game: no W-25, W-26, W-54, W-55
    assert not {"measure inputs", "oracle calls", "metric evaluation"} & {
        b.name for b in without.reduce().blocks
    }
    assert without.filling.folded == {"measure inputs", "metric evaluation", "role assignment", "role check", "rule check"}  # fmt: skip


def test_logical_fa1_w54_and_w55_exist_with_an_execute_and_a_metric_too():
    decl = replace(game_ex.work_queue(), actions=(*game_ex.work_queue().actions, oracles.consider(at=(None,))))  # fmt: skip
    binding = components.board(decl, sensors=lambda i: {}, actuators=lambda i: {}, custodian=components.Custodian(lambda i: {}))  # fmt: skip
    assert present(binding) == set(WIRES)
    assert binding.filling.nulls == frozenset(
        {"ledger rules"}
    )  # the measure and metric blocks are filled
    assert binding.filling.folded == frozenset() and decl.metric is not None


def test_logical_fa1_a_game_with_no_execute_carries_no_result_on_w54_or_w55():
    """F-12, accepted: with a metric and no execute the two wires remain, uncoupled; they carry none (FR-48's third case)."""
    binding = game_ex.board(desk_game_floor(), game_ex.work_queue())
    assert present(binding) == set(WIRES)  # resolution.py gives W-54 and W-55 no coupling to cut
    ev, x = Evaluator(binding, **BASE), game_fx.x0()
    for who, action, case in (("ana", "take", "c1"), ("cy", "a_y", None), ("ana", "submit", "c1")):
        x, v = ev.resolve(x, game_fx.ask(who, Act(action, case)))
        assert v["metric evaluation.processed"] is None
        assert getattr(v["reply.result"], "processed", None) is None


def desk_game_floor():
    return game_fx.Floor()


# T-15


def test_logical_fa1_the_new_types_have_the_abstract_tier_and_pass_the_tier_check():
    assert resolution.Processed.tier is Tier.ABSTRACT and resolution.Listing.tier is Tier.ABSTRACT
    assert resolution.OracleInputs.tier is byoo.MeasureInputs.tier is Tier.ABSTRACT
    assert resolution.OracleOutput.tier is byoo.Measures.tier is Tier.CONCRETE
    assert resolution.ReplyResult.tier is byoo.Result.tier is Tier.ABSTRACT
    for b in resolution.BLOCKS:  # a block uses no type of a tier farther out than its own
        for p in (*b.inputs, *b.outputs):
            assert p.type.tier.rank >= b.tier.rank, (b.name, p.name)
    by = {b.name: b for b in resolution.BLOCKS}
    assert by["reply"].tier is Tier.ABSTRACT
    assert {p.type for p in by["reply"].inputs} >= {resolution.Processed, resolution.Listing}
    assert by["metric evaluation"].tier is Tier.CONCRETE
    assert by["oracle calls"].tier is Tier.BOUND


def test_logical_fa1_an_executes_hooks_are_declared_by_tier_when_scope_and_interpret_concrete_process_bound():
    act = oracles.consider(at=(None,))
    assert isinstance(act.hooks, Hooks) and callable(act.hooks.scope) and callable(act.hooks.interpret)  # fmt: skip
    # scope is computed by measure inputs and interpret by metric evaluation: concrete blocks; process is oracle calls
    entries = board_of.BOARD
    assert (entries["measure inputs"].tier, entries["metric evaluation"].tier) == (
        "concrete",
        "concrete",
    )
    assert entries["oracle calls"].tier == "bound"
    by = {b.name: b for b in resolution.BLOCKS}
    assert (by["measure inputs"].tier, by["metric evaluation"].tier) == (
        Tier.CONCRETE,
        Tier.CONCRETE,
    )
    assert by["oracle calls"].tier is Tier.BOUND  # the process hook: the rig's oracle
    # and the latency is part of the declaration, one of two
    assert oracles.consider(at=(None,), latency="later").hooks.latency == "later"
    with pytest.raises(ValueError, match="latency"):
        oracles.consider(at=(None,), latency="sometime")
    # the declarations build and run: every port's type is checked per tier by the evaluator on the first resolution
    _, binding = desk_with(True)
    ev = Evaluator(binding, **BASE)
    x = {"world": {}, "held": HeldState({"c1": None})}
    _, v = ev.resolve(
        x,
        {
            "request": {"credential": "tok-ana", "draft": Act("peek")},
            "disturbance input": {"disturbance": Shock()},
            "receipt input": {"receipts": ()},
        },
    )
    assert v["metric evaluation.processed"].answers[0].value == "seen"
