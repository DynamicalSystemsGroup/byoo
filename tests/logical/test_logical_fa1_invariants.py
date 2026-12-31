"""FA-1's invariants for reads (WP14d-U8a; T-5 and T-7 to T-12 of ``notes/mission-2/logical/FA-1.md``).

A read is a granted tool call that actuates, writes nothing and moves no case (I-2); reply returns the listing only
on a permissible decision, filtered to the permissible decision's move (I-3); the listing is the actor's own (I-4); the logical run
runs listing evaluation, so a granted read returns its rows with the values of Rel_a, and only section 4's resolution
alone null-fills ``reply.listing`` (I-5). The game is the letters example (``logical.examples.letters``) with a
read added by ``dataclasses.replace``: ``view`` (afforded at every stage a case has) and ``overview`` (no case).
The tests of T-1 to T-4, T-6, the execute half of T-7 and the considering half of T-9 (executes) are WP14d-U8b's,
added at the end of this file; the game's execute tests are in ``test_logical_fa1_expected_metric.py``.
"""

from __future__ import annotations

import importlib
from dataclasses import replace

import pytest
from functional.base import (
    Act,
    HeldState,
    MoveResult,
    Permissible,
    Pos,
    Read,
    Refusal,
    Ruling,
    Shock,
)
from functional.evaluate import Evaluator
from functional.examples.letters import Office, instant
from functional.model import Binding, UnfedInputError
from logical import components, listing, oracles, resolution
from logical.components import BASE
from logical.declarations import A_Y, Action, EventKind, GameDeclaration, LogRule, Rule
from logical.examples import letters as lx
from logical_listing_helpers import memory, sensing_case
from support.hookup import drop, keep

X0 = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
FULL = {"purpose": "Why", "evidence": "What", "commitment": "How"}
REQUEST = "A letter for a grant"
OPEN = ("rae", "open", "c1", {"request": REQUEST})
SUBMIT = ("rae", "submit", "c1")
WRITE = ("dov", "write", "c1", {"draft": FULL})
FINISH = ("dov", "finish", "c1")
SIGN = ("sol", "sign", "c1", {"signature": "S. O. L."})
TAKE_READING = ("sol", "a_y", None)
TO_DRAFTING = [OPEN, SUBMIT, WRITE]
TO_SIGNING = [*TO_DRAFTING, FINISH]
READ_GRANTS = frozenset({("drafter", "view", "*"), ("signer", "view", "*")})
READ_GRANTS |= {("drafter", "overview", None), ("signer", "overview", None)}
STAGES = ("intake", "drafting", "signing", "sent")


def reading(rel: frozenset[str] | None = None, ledger=None) -> GameDeclaration:
    """Letters with two reads: ``view`` of a case (its Rel_a declared or default) and ``overview`` of none."""
    base = lx.letters(grants=lx.GRANTS | READ_GRANTS)
    view = Action("view", frozenset(), STAGES, kind="read", rel=rel)
    overview = Action("overview", frozenset(), (None,), kind="read")
    return replace(
        base,
        actions=(*base.actions, view, overview),
        ledger=base.ledger if ledger is None else ledger,
    )


def machine(decl: GameDeclaration | None = None, bind=keep):
    """A fresh office and the board of ``decl`` over it, bound by ``bind`` (its persisting hookup as it is, or not)."""
    office = Office()
    return office, bind(lx.board(office, decl or reading()), office)


def ask(who, action, case, params=None, shock=None):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": shock or Shock()},
    }


def play(moves, decl=None):
    """The state after the moves, run by a throwaway office (the state carries no office)."""
    _, binding = machine(decl)
    ev, x = Evaluator(binding, **BASE), X0
    for who, action, case, *rest in moves:
        x, _ = ev.resolve(x, ask(who, action, case, *rest))
    return x


def read(x, who, action="view", case="c1", decl=None, bind=keep, params=None):
    """One read through the resolution with the listing fed: the office, the next state and every port."""
    office, binding = machine(decl, bind)
    nxt, values = listing.run_read(binding, x, f"tok-{who}", action, case, params)
    return office, binding, nxt, values


def result(values):
    return values["reply.result"]


def rows_of(values):
    return getattr(result(values), "listing", None)


# I-2


def test_logical_fa1_a_read_actuates_writing_nothing_and_moving_no_case():
    x = play([*TO_SIGNING, SIGN, TAKE_READING])
    for who, action, case in (
        ("sol", "view", "c1"),
        ("dov", "view", "c1"),
        ("dov", "overview", None),
    ):
        _, _, nxt, v = read(x, who, action, case)
        assert isinstance(v["decide.decision"], Permissible)
        assert v["actuate.move_result"] == MoveResult(
            "applied", ()
        )  # the existing move result that writes nothing
        assert nxt["world"] == x["world"]  # xi+ = w(xi): no shock, no write
        assert nxt["held"].sigma == x["held"].sigma  # no case moved
        assert nxt["held"].y == x["held"].y  # y is held
        assert nxt["held"].n == x["held"].n + 1  # a read is an action the base processed


def test_logical_fa1_a_write_does_move_the_case_so_the_read_check_is_not_vacuous():
    _, binding = machine()
    ev = Evaluator(binding, **BASE)
    x = play(TO_DRAFTING)
    nxt, _ = ev.resolve(x, ask(*FINISH))  # finish leads from drafting to signing
    assert nxt["held"].sigma != x["held"].sigma
    x = play(TO_SIGNING)
    nxt, _ = ev.resolve(x, ask(*SIGN))  # sign writes the signature
    assert nxt["world"] != x["world"]


def test_logical_fa1_a_read_of_a_case_not_yet_opened_is_not_afforded_and_changes_nothing():
    x = play([])
    _, _, nxt, v = read(x, "dov", "view", "c1")
    assert isinstance(v["decide.decision"], Refusal)
    assert nxt["world"] == x["world"] and nxt["held"].sigma == x["held"].sigma


# I-2, recorded exactly when named


def actuations(entries):
    return [z for z in entries if z.env.kind == "actuation"]


def test_logical_fa1_a_rule_naming_the_actuation_kind_records_it():
    x = play(TO_SIGNING)
    named = (LogRule("actuation", "case log", ("move_result", "position")),)
    office, *_ = read(x, "sol", decl=reading(ledger=named), bind=drop)
    (z,) = office.stores["case log"]  # the read's actuation and nothing else
    assert z.env.kind == "actuation" and z.env.provenance == "actuated"
    assert z.payload["move_result"] == MoveResult("applied", ())
    assert z.payload["position"] == x["held"].sigma["c1"]  # the case did not move
    assert office.store == []  # no persisting hookup bound, so nothing else is persisted


def test_logical_fa1_a_read_is_not_recorded_when_no_rule_names_its_kind_and_no_persisting_hookup_is_bound():
    x = play(TO_SIGNING)
    other = (LogRule("stage entered", "case log", ("stage",)),)
    for rules in ((), other):
        office, *_ = read(x, "sol", decl=reading(ledger=rules), bind=drop)
        assert office.store == []
        assert not any(office.stores.values())


def test_logical_fa1_a_persisting_hookup_records_a_reads_actuation_whether_or_not_a_rule_names_it():
    x = play(TO_SIGNING)
    office, *_ = read(x, "sol", decl=reading(ledger=()), bind=keep)
    assert len(actuations(office.store)) == 1
    assert [z.env.kind for z in office.store] == ["decision", "actuation"]


def test_logical_fa1_a_rule_naming_the_action_kind_of_a_read_records_that_event_alone():
    from logical.declarations import EventKind

    x = play(TO_SIGNING)
    decl = reading(ledger=(LogRule("looked", "case log", ("move_result",)),))
    decl = replace(
        decl, events=(*decl.events, EventKind("looked", action="view", fields=("move_result",)))
    )
    office, *_ = read(x, "sol", "view", decl=decl, bind=drop)
    assert [z.env.kind for z in office.stores["case log"]] == ["looked"]
    office, *_ = read(x, "sol", "overview", None, decl=decl, bind=drop)
    assert not any(office.stores.values())  # a read of another name raises no such event


# I-3


def test_logical_fa1_reply_returns_a_listing_or_result_only_on_a_permissible_decision():
    x = play(TO_DRAFTING)
    *_, ok = read(x, "dov", "view")
    assert isinstance(ok["decide.decision"], Permissible) and rows_of(ok) is not None
    refused = {
        "role": ("rae", "view", "c1"),  # requesters are not granted the read
        "state": ("dov", "overview", "c1"),  # overview is afforded for no case, not at drafting
        "intake": ("dov", "peek", "c1"),  # undeclared
        "unheld view": ("dov", "view", "c9"),  # a case the state does not hold
        "unheld overview": ("dov", "overview", "c9"),
        "identity": ("zed", "view", "c1"),  # not a verified actor
    }
    for name, (who, action, case) in refused.items():
        *_, v = read(x, who, action, case)
        assert isinstance(v["decide.decision"], Refusal), name
        assert rows_of(v) is None, name
        assert type(result(v)).__name__ == "Reply", (
            name
        )  # the decision with the move result, nothing more
        if "unheld" in name:
            assert any("case not held" in str(r) for r in v["decide.decision"].refusals), name
    # the rule check's refusal (a write the rule refuses) returns none either, with the listing fed
    binding = machine()[1]
    short = Act("write", "c1", {"draft": {"purpose": "Why"}})
    _, v = listing.run_with_listing(binding, x, "tok-dov", short)
    assert isinstance(v["decide.decision"], Refusal)
    assert [c for c, *_ in v["decide.decision"].refusals] == ["rule check"]
    assert rows_of(v) is None


def test_logical_fa1_the_stage_state_check_refuses_a_read_whose_guard_does_not_hold():
    guarded = replace(
        reading().action("view"),
        guards=(("MUST", "measured_complete"),),  # type: ignore[union-attr]
    )
    base = reading()
    decl = replace(base, actions=tuple(guarded if a.name == "view" else a for a in base.actions))
    x = play(TO_DRAFTING)  # nothing measured yet: the condition cannot be determined
    *_, v = read(x, "dov", "view", decl=decl)
    assert isinstance(v["decide.decision"], Refusal)
    assert v["decide.decision"].refusals[0][0] == "state check"
    assert rows_of(v) is None


def two_cases():
    """c1 signing (the signer's), c2 at intake."""
    return play(
        [*TO_SIGNING, ("rae", "open", "c2", {"request": "Another"}), ("rae", "submit", "c2")]
    )


def test_logical_fa1_reply_filters_the_result_to_the_permissible_decisions_move():
    x = two_cases()
    *_, v = read(x, "sol", "view", "c1")
    shown = rows_of(v)
    assert {r.case for r in shown.rows} == {
        "c1",
        None,
    }  # c2's rows are not the move's; the assessment names none
    assert {r.action for r in shown.rows if r.case == "c1"} == {"view", "sign", "return", "send"}
    *_, w = read(x, "sol", "view", "c2")
    assert {r.case for r in rows_of(w).rows} == {"c2", None}
    # a read of no case is the whole listing, every case's rows
    *_, o = read(x, "dov", "overview", None)
    assert {r.case for r in rows_of(o).rows} >= {"c1", "c2", None}
    assert isinstance(o["decide.decision"], Permissible)


# I-4


def test_logical_fa1_cl5_carries_the_listing_of_the_actor_processed():
    x = play([*TO_SIGNING, ("rae", "open", "c2", {"request": "Another"})])  # c1 signing, c2 opened
    _, binding = machine()
    psi = [
        "sol",
        "dov",
        "sol",
        "rae",
        "dov",
        "sol",
    ]  # the arrival order: who is processed at index n
    own = {
        "sol": {("view", "c1"), ("sign", "c1"), ("return", "c1"), ("send", "c1"), (A_Y, None)},
        "dov": {("view", "c1"), (A_Y, None)},
    }
    for n, who in enumerate(psi):
        nxt, v = listing.run_read(binding, x, f"tok-{who}", "view", "c1")
        if who == "rae":  # requesters hold no read: refused, and no listing at all
            assert rows_of(v) is None
            continue
        shown = rows_of(v)
        assert (
            shown.actor == v["identify.actor"] and shown.actor.subject == who
        )  # psi_n's, not the other's
        assert shown.n == x["held"].n  # at its own index
        got = {(r.action, r.case) for r in shown.rows}
        assert got == own[who], (n, who)
        x = nxt


# I-5


def test_logical_fa1_a_granted_read_returns_its_rows_in_the_logical_run():
    x = play(TO_DRAFTING)
    *_, v = read(x, "dov", "view")
    shown = rows_of(v)
    assert shown is not None and shown.actor.subject == "dov"
    by = {r.action: r for r in shown.rows if r.case == "c1"}
    assert set(by) == {"write", "finish", "view"}  # afforded at drafting and granted to a drafter
    assert by["write"].params == ("draft",) and by["finish"].params == ()
    # the default Rel_a: guards' reads, writes and the positions; values are the belief's, with their records
    n = x["held"].n
    value, token = x["world"][("c1", "draft")]
    assert by["write"].rel.keys() == {"draft", "σ"}
    assert by["write"].rel["draft"] == Read(
        value, token, "letters", n, "letter register", instant(n)
    )  # value, token, source, time, procedure
    assert by["write"].rel["draft"].value == FULL
    assert by["write"].rel["σ"] == Pos("drafting")
    assert by["view"].rel.keys() == {"σ"}  # the read's own default: no write, no guard
    take_reading_rows = [r for r in shown.rows if r.action == A_Y]
    assert [(r.case, r.params) for r in take_reading_rows] == [(None, ())]
    assert take_reading_rows[0].rel["y"] is None  # no assessment yet
    assert take_reading_rows[0].rel["σ"] == x["held"].sigma  # the positions map, whole (no case)


def test_logical_fa1_a_reads_observation_is_its_own_rel_a_and_not_the_union_over_actions():
    decl = reading(rel=frozenset({"request"}))
    x = play(TO_DRAFTING, decl)
    *_, v = read(x, "dov", "view", decl=decl)
    seen = {k for k in v["observation.observation"] or {}}
    assert seen == {("c1", "request")}  # view's own Rel_a; write's draft is not read for it
    assert decl.rel_reads(decl.action("view")) == {"request"}
    assert decl.rel_reads(decl.action("write")) == {"draft"}


# The listing is computed on the state before the resolution, and rides on any permissible decision (FA-1 section 7)


def test_logical_fa1_a_permissible_write_returns_the_rows_as_they_stood_before_its_actuation():
    x = play(TO_DRAFTING)
    _, binding = machine()
    _, v = listing.run_with_listing(binding, x, "tok-dov", Act("finish", "c1"))
    assert isinstance(v["decide.decision"], Permissible)
    assert v["actuate.move_result"].kind == "applied"
    shown = rows_of(v)
    assert shown.n == x["held"].n
    write = next(r for r in shown.rows if r.action == "write" and r.case == "c1")
    assert write.rel["σ"] == Pos("drafting")  # finish moved c1 to signing; the rows do not show it


def test_logical_fa1_a_permissible_decision_not_actuated_still_returns_the_rows():
    x = play(TO_DRAFTING)
    _, binding = machine()
    shock = Shock(disposition="down")
    nxt, v = listing.run_with_listing(binding, x, "tok-dov", Act("finish", "c1"), shock)
    assert isinstance(v["decide.decision"], Permissible)
    assert v["actuate.move_result"].kind == "queued"
    assert nxt["held"].sigma == x["held"].sigma  # not actuated, so no move
    assert rows_of(v) is not None and rows_of(v).rows


def test_logical_fa1_an_assessment_move_gets_the_whole_listing():
    x = two_cases()
    _, binding = machine()
    _, v = listing.run_with_listing(binding, x, "tok-sol", Act(A_Y, None))
    assert isinstance(v["decide.decision"], Permissible)
    assert {r.case for r in rows_of(v).rows} >= {"c1", "c2", None}


def test_logical_fa1_a_declared_rel_is_what_the_row_returns_and_y_is_exact_after_an_assessment():
    decl = reading(rel=frozenset({"draft", "request", "y"}))
    x = play([*TO_DRAFTING, ("dov", "a_y", None)], decl)
    *_, v = read(x, "dov", "view", decl=decl)
    by = {r.action: r for r in rows_of(v).rows if r.case == "c1"}
    assert by["view"].rel.keys() == {"draft", "request", "y"}  # replaces the default whole
    assert by["view"].rel["request"].value == REQUEST
    assert by["view"].rel["y"] == x["held"].y and by["view"].rel["y"][1] == 3  # (values, idx)
    obs = v["observation.observation"]
    assert (
        by["view"].rel["draft"] == obs[("c1", "draft")]
    )  # the read's observation held its own Rel_a


def test_logical_fa1_a_row_exists_only_for_an_action_afforded_and_granted_to_the_actor():
    x = play(TO_DRAFTING)
    _, binding = machine()
    rows = listing.evaluate(binding, x, "tok-rae").rows  # c1 is at drafting, c2 not yet opened
    assert {(r.action, r.case) for r in rows} == {("open", "c2")}
    rows = listing.evaluate(binding, play([]), "tok-rae").rows
    assert {(r.action, r.case) for r in rows} == {("open", "c1"), ("open", "c2")}
    # granted at every stage but afforded at none while no case is opened: view has no row, overview has
    rows = listing.evaluate(binding, play([]), "tok-sol").rows
    assert {(r.action, r.case) for r in rows} == {
        ("overview", "c1"),
        ("overview", "c2"),
        (A_Y, None),
    }
    assert listing.evaluate(binding, x, "tok-zed").rows == ()  # an unverified credential has none
    assert listing.evaluate(binding, x, "tok-zed").actor is None


def test_logical_fa1_listing_evaluation_writes_nothing_and_leaves_the_state_as_given():
    x = play(TO_SIGNING)
    before = (dict(x["world"]), dict(x["held"].sigma), x["held"].y, x["held"].n)
    _, binding = machine()
    listing.evaluate(binding, x, "tok-sol")
    assert (dict(x["world"]), dict(x["held"].sigma), x["held"].y, x["held"].n) == before
    # nor does it change a sensor's memory: its news is the resolution's (W-53), not the listing's
    bound, held, credential, sensors = sensing_case()
    kept = [memory(s) for s in sensors]
    listing.evaluate(bound, held, credential)
    assert [memory(s) for s in sensors] == kept


# FR-48's third case, T-12


def test_logical_fa1_section4_resolution_alone_null_fills_the_listing_port():
    x = play(TO_DRAFTING)
    _, binding = machine()
    assert isinstance(binding, resolution.LoopBinding)
    assert ("reply", "listing") in resolution.LOOP_FED
    reduced = binding.reduce()  # the resolution builds with reply.listing fed by nothing
    reply = next(b for b in reduced.blocks if b.name == "reply")
    assert any(p.name == "listing" for p in reply.inputs)
    assert not any(w.target is reply and w.target_port == "listing" for w in reduced.wires)
    with pytest.raises(
        UnfedInputError
    ):  # a binding that does not accept the loop's port refuses it
        Binding(binding.filling, binding.by, dict(binding.binds)).reduce()
    # alone, the resolution returns the plain reply: no listing, even for a read
    _, alone = Evaluator(binding, **BASE).resolve(x, ask("dov", "view", "c1"))
    assert isinstance(alone["decide.decision"], Permissible)
    assert getattr(alone["reply.result"], "listing", None) is None
    # with CL-5 it is fed
    *_, fed = read(x, "dov", "view")
    assert rows_of(fed) is not None


def test_logical_fa1_a_game_declaring_no_read_returns_the_plain_reply_on_every_resolution():
    ev = Evaluator(lx.board(Office(), lx.letters()), **BASE)
    x = X0
    for who, action, case, *rest in TO_SIGNING:
        x, v = ev.resolve(x, ask(who, action, case, *rest))
        assert type(v["reply.result"]).__name__ == "Reply"
    assert components.APPLIED == ("applied",)


# Executes (WP14d-U8b): T-1 to T-4, T-6, the execute half of T-7 and the considering half of T-9.
# The game is letters with ``consider`` (the expected-metric execute) and ``peek``, an execute of no case whose process
# hook the rig binds.

CONSIDER_GRANTS = frozenset(
    {(r, a, "*") for r in ("drafter", "signer") for a in ("consider", "peek")}
)
FINISH_ACT = Act("finish", "c1")
WRITE_ACT = Act("write", "c1", {"draft": FULL})
PEEK = oracles.execute("peek", at=(None, *STAGES), params=frozenset({"q"}))
PROCESSES = {"peek": lambda sc: tuple(("seen", dict(it.now)) for it in sc.items)}


def thinking(ledger=None, events=()) -> GameDeclaration:
    """Letters with the executes ``consider`` and ``peek`` granted to drafters and signers."""
    base = lx.letters(grants=lx.GRANTS | CONSIDER_GRANTS)
    acts = (*base.actions, oracles.consider(at=(None, *STAGES)), PEEK)
    return replace(
        base,
        actions=acts,
        ledger=base.ledger if ledger is None else ledger,
        events=(*base.events, *events),
    )


def thinker(decl=None, bind=keep):
    """A fresh office and the board of ``decl`` over it, with the process hook of ``peek`` bound."""
    office = Office()
    binding = bind(lx.board(office, decl or thinking()), office)
    oracle_calls = components.oracle_calls(office.measures, PROCESSES)
    return office, replace(binding, binds={**binding.binds, "oracle calls": oracle_calls})


def run_execute(x, who="dov", name="consider", case="c1", params=None, decl=None, bind=keep):
    """One execute through the resolution (CL-5 not fed): the office, the next state and every port."""
    office, binding = thinker(decl, bind)
    given = {"candidates": (FINISH_ACT,)} if params is None else params
    nxt, values = Evaluator(binding, **BASE).resolve(x, ask(who, name, case, given))
    return office, nxt, values


def processed_of(values):
    return getattr(result(values), "processed", None)


# T-1


def test_logical_fa1_no_processed_wire_reaches_decide_actuate_or_advance():
    from functional import byoo

    built = {
        "full": resolution.full().reduce(),
        "minimal with an execute": resolution.minimal(execute=True).reduce(),
        "letters with executes": thinker()[1].reduce(),
    }
    for name, reduced in built.items():
        for w in (*reduced.wires, *reduced.cross):
            carried = w.source_type
            if issubclass(carried, resolution.Processed):
                assert w.target.name in ("reply", "raise events"), (name, w)
            if issubclass(carried, byoo.Estimate):
                assert w.target.name in ("rule check", "raise events"), (name, w)
            if w.target.name in ("decide", "actuate", "advance"):
                assert not issubclass(carried, resolution.Processed | byoo.Estimate), (name, w)
    # and the resolution has no other way in: the three blocks' ports are not of those types
    blocks = {b.name: b for b in resolution.BLOCKS}
    for n in ("decide", "actuate", "advance"):
        assert not any(
            issubclass(p.type, resolution.Processed | byoo.Estimate) for p in blocks[n].inputs
        ), n


# T-2


def strip(x):
    """The state but for the resolution index: the world, the positions and the values of y."""
    y = x["held"].y
    return x["world"], dict(x["held"].sigma), None if y is None else y[0]


def test_logical_fa1_an_execute_never_writes_y_or_the_domain_in_letters():
    script = [*TO_DRAFTING, ("dov", "a_y", None), FINISH]
    calls = [
        ("dov", "consider", "c1", {"candidates": (FINISH_ACT, WRITE_ACT)}),
        ("sol", "consider", None, {"candidates": (Act("sign", "c1", {"signature": "S"}),)}),
        ("dov", "peek", None, {"q": 1}),
    ]
    _, binding = thinker()
    ev = Evaluator(binding, **BASE)
    plain = quiet = X0
    for move in script:
        quiet, _ = ev.resolve(quiet, ask(*move))
        plain, _ = ev.resolve(plain, ask(*move))
        for call in calls:  # any number of executes between the writes
            before = plain
            plain, v = ev.resolve(plain, ask(*call))
            assert isinstance(v["decide.decision"], Permissible), call
            assert strip(plain) == strip(before)
            assert plain["held"].n == before["held"].n + 1  # only the index and the record move
        assert strip(plain) == strip(quiet)


def _with_peek(decl, who_role, grants_role):
    """``decl`` with the execute ``peek`` declared and granted to ``grants_role`` (a null mu: the role none)."""
    grants = decl.roles.grants | {(grants_role, "peek", "*")} if decl.roles else None
    roles = replace(decl.roles, grants=grants) if decl.roles else None
    return replace(decl, actions=(*decl.actions, PEEK), roles=roles)


def _example(name):
    """(binding with ``peek`` bound, the initial state, a script of writes, the actor who peeks)."""
    from functional.examples import eligibility as efx
    from functional.examples import minimal as mfx
    from functional.examples import traceability as tfx
    from logical.examples import eligibility as ex_el
    from logical.examples import minimal as ex_min
    from logical.examples import traceability as ex_tr

    def bind(binding, measures=()):
        oracle_calls = components.oracle_calls(measures, PROCESSES)
        return replace(binding, binds={**binding.binds, "oracle calls": oracle_calls})

    if name == "minimal":
        decl = replace(ex_min.review(), actions=(*ex_min.review().actions, PEEK))
        board = bind(ex_min.board(mfx.Desk(decl)))
        write = {"text": "A first draft"}
        script = [("ana", "write", "c1", write), ("ana", "write", "c1", {**write, "submit": True})]
        script += [("ben", "decide", "c1", {"verdict": "accept", "note": "Fine"})]
        return board, X0, script, "ana"
    if name == "eligibility":
        office, decl = efx.Board(), ex_el.eligibility()
        board = ex_el.board(office, _with_peek(decl, "none", "none"))
        v2 = {"version": 2, "min_age": 18, "max_income": 36000, "intended": ("a4",)}
        script = [("ivy", "amend", "p1", {"draft": v2}), ("ivy", "submit", "p1")]
        script += [("ivy", "review", "p1", {"verdict": "pass"}), ("oto", "a_y", None)]
        script += [("ivy", "release", "p1")]
        return bind(board, (office.measure,)), efx.initial(), script, "ivy"
    office, decl = tfx.Office(), ex_tr.trace()
    reqs = {"R1": tfx.Req(0.9, 1), "R2": tfx.Req(5.0, 1)}
    ev = {"R1": tfx.Ev("ev-1", 0.97, 1), "R2": tfx.Ev("ev-2", 4.0, 1)}
    x0 = {"world": {("c1", "requirements"): (reqs, 1)}, "held": HeldState({"c1": None})}
    script = [("ash", "open", "c1"), ("ash", "record", "c1", {"evidence": ev})]
    script += [("ash", "submit", "c1"), ("ivy", "pass", "c1"), ("eli", "a_y", None)]
    script += [("eli", "attest", "c1", {"attestation": "Meets intent"})]
    board = ex_tr.board(office, _with_peek(decl, "preparer", "preparer"))
    return bind(board, office.measures), x0, script, "ash"


@pytest.mark.parametrize("name", ["minimal", "eligibility", "traceability"])
def test_logical_fa1_an_execute_never_writes_y_or_the_domain_in_each_reduced_example(name):
    binding, x0, script, peeker = _example(name)
    ev = Evaluator(binding, **BASE)
    plain = quiet = x0
    for who, action, case, *rest in script:
        quiet, a = ev.resolve(quiet, ask(who, action, case, *rest))
        plain, _ = ev.resolve(plain, ask(who, action, case, *rest))
        for k in range(2):  # any number of executes between the resolutions
            before = plain
            plain, v = ev.resolve(plain, ask(peeker, "peek", None, {"q": k}))
            assert isinstance(v["decide.decision"], Permissible), (name, action)
            assert v["actuate.move_result"] == MoveResult("applied", ())
            assert strip(plain) == strip(before)
            assert plain["held"].n == before["held"].n + 1
        assert strip(plain) == strip(quiet), (name, action)
        assert a["decide.decision"] is not None


# T-3


def test_logical_fa1_a_result_reaches_a_decision_only_through_a_declared_check():
    """The same considering, then the same write: only a declared rule reading Delta changes the verdict."""
    x = play(TO_DRAFTING)
    bad = Act(
        "write", "c1", {"draft": {"purpose": "Why"}}
    )  # fewer parts than before: Delta is positive
    for rules, verdict in (({"write": "directional"}, Refusal), ({}, Permissible)):
        decl = thinking()
        decl = replace(
            decl,
            actions=tuple(
                replace(a, rule=Rule(rules["write"], (1.0, 1.0)) if rules else None)
                if a.name == "write"
                else a
                for a in decl.actions
            ),
        )
        _, binding = thinker(decl)
        ev = Evaluator(binding, **BASE)
        _, alone = ev.resolve(x, ask("dov", "write", "c1", bad.params))
        after, shown = ev.resolve(x, ask("dov", "consider", "c1", {"candidates": (bad,)}))
        _, then = ev.resolve(after, ask("dov", "write", "c1", bad.params))
        assert isinstance(alone["decide.decision"], verdict)  # the rule's check, or none
        assert isinstance(then["decide.decision"], verdict)  # the same with the result in hand
        # the result is in hand, and says what the rule will: Delta is positive either way
        assert processed_of_resolution(shown).answers[0].value.delta[0] > 0
        assert then["rule check.verdict"] == alone["rule check.verdict"]
        assert then["metric evaluation.estimate"] == alone["metric evaluation.estimate"]


def processed_of_resolution(values):
    return values["metric evaluation.processed"]


# T-4


def test_logical_fa1_w55_records_the_processed_result_when_named_or_a_persisting_hookup_is_bound():
    x = play(TO_DRAFTING)
    named = (LogRule("decision", "case log", ("move", "processed")),)
    office, _, v = run_execute(x, decl=thinking(ledger=named), bind=drop)
    (z,) = office.stores["case log"]  # the decision's entry, under the declared kind alone
    assert z.env.kind == "decision" and z.payload["processed"] == processed_of_resolution(v)
    assert z.payload["processed"].answers[0].act == FINISH_ACT
    assert office.store == []
    # without the field the decision is recorded and the result is not
    unnamed = (LogRule("decision", "case log", ("move", "estimate")),)
    office, _, v = run_execute(x, decl=thinking(ledger=unnamed), bind=drop)
    (z,) = office.stores["case log"]
    assert set(z.payload) == {"move", "estimate"} and processed_of_resolution(v) is not None
    # the persisting hookup records it whole in the decision's event, and in no other
    office, _, v = run_execute(x, decl=thinking(ledger=()), bind=keep)
    kinds = {z.env.kind: z.payload for z in office.store}
    assert kinds["decision"]["processed"] == processed_of_resolution(v)
    assert all("processed" not in p for k, p in kinds.items() if k != "decision")
    # neither a rule nor a persisting hookup bound: nothing is persisted
    other = (LogRule("stage entered", "case log", ("stage",)),)
    office, _, v = run_execute(x, decl=thinking(ledger=other), bind=drop)
    assert office.store == [] and not any(office.stores.values())
    assert processed_of_resolution(v) is not None  # it was computed, and returned
    # a ledger rule may also name the decision's kind for a write: the result is none there
    office, *_ = run_execute(
        x, "dov", "write", "c1", {"draft": FULL}, decl=thinking(ledger=named), bind=drop
    )
    assert office.stores["case log"][0].payload["processed"] is None


def test_logical_fa1_an_event_kind_declaring_processed_carries_it_under_that_kind_only():
    x = play(TO_DRAFTING)
    asked = EventKind("considered", action="consider", fields=("processed",))
    rule = (LogRule("considered", "case log"),)
    office, _, v = run_execute(x, decl=thinking(ledger=rule, events=(asked,)), bind=drop)
    (z,) = office.stores["case log"]
    assert z.env.kind == "considered" and z.payload["processed"] == processed_of_resolution(v)
    office, *_ = run_execute(
        x,
        name="peek",
        case=None,
        params={"q": 1},
        bind=drop,
        decl=thinking(ledger=rule, events=(asked,)),
    )
    assert not any(office.stores.values())  # another execute raises no such event


# T-6, T-7 (execute half)


def test_logical_fa1_an_execute_actuates_writing_nothing_and_moving_no_case():
    x = play([*TO_SIGNING, SIGN, TAKE_READING])
    for who, name, case, params in (
        ("sol", "consider", "c1", {"candidates": (Act("send", "c1"),)}),
        ("dov", "consider", None, {"candidates": (FINISH_ACT, WRITE_ACT)}),
        ("dov", "peek", None, {"q": 2}),
        ("sol", "peek", "c1", {"q": 3}),
    ):
        _, nxt, v = run_execute(x, who, name, case, params)
        assert isinstance(v["decide.decision"], Permissible), name
        assert v["actuate.move_result"] == MoveResult("applied", ())
        assert nxt["world"] == x["world"]  # xi+ = w(xi): no shock, no write
        assert nxt["held"].sigma == x["held"].sigma  # no case moved
        assert nxt["held"].y == x["held"].y  # y is held
        assert nxt["held"].n == x["held"].n + 1  # the base processed an action


def test_logical_fa1_a_rule_naming_the_actuation_kind_records_an_executes_actuation():
    x = play(TO_SIGNING)
    named = (LogRule("actuation", "case log", ("move_result", "position")),)
    office, *_ = run_execute(x, "sol", decl=thinking(ledger=named), bind=drop)
    (z,) = office.stores["case log"]
    assert z.env.kind == "actuation" and z.payload["move_result"] == MoveResult("applied", ())
    assert z.payload["position"] == x["held"].sigma["c1"]  # the case did not move
    assert office.store == []
    other = (LogRule("stage entered", "case log", ("stage",)),)
    for rules in ((), other):  # a rule naming another kind, or none, and no persisting hookup bound
        office, *_ = run_execute(x, "sol", decl=thinking(ledger=rules), bind=drop)
        assert office.store == [] and not any(office.stores.values())
    office, *_ = run_execute(x, "sol", decl=thinking(ledger=()), bind=keep)
    assert [z.env.kind for z in office.store] == [
        "decision",
        "actuation",
    ]  # the persisting hookup records both


# T-9 (considering half)

FAMILY = (
    oracles.Answer(FINISH_ACT, "c1", "kept", None),
    oracles.Answer(WRITE_ACT, "c1", "kept too", Ruling("refused", ("improvement rule broken",))),
    oracles.Answer(Act("sign", "c1", {"signature": "S"}), "c1", "another", Ruling("allowed")),
    oracles.Answer(Act("write", "c2"), "c2", "the other case's", None),
)


def family_execute():
    """An execute whose oracle holds a family of results, beyond what a call asks for."""
    return oracles.execute(
        "family",
        at=(None, *STAGES),
        params=frozenset({"candidates"}),
        valid=lambda p: set(p) == {"candidates"},  # structured parameters: not the scalar default
        interpret=lambda d, raw: oracles.ProcessedResult(raw.action, FAMILY),
    )


def test_logical_fa1_reply_filters_the_considered_result_to_the_permissible_decisions_move():
    base = thinking()
    decl = replace(
        base,
        actions=(*base.actions, family_execute()),
        roles=replace(base.roles, grants=base.roles.grants | {("drafter", "family", "*")}),
    )
    _, binding = thinker(decl)
    binding = replace(
        binding,
        binds={
            **binding.binds,
            "oracle calls": components.oracle_calls((), {"family": lambda s: (None,)}),
        },
    )
    ev, x = Evaluator(binding, **BASE), play(TO_DRAFTING)
    asked = (FINISH_ACT, Act("sign", "c1", {"signature": "S"}))
    _, v = ev.resolve(x, ask("dov", "family", "c1", {"candidates": asked}))
    assert processed_of_resolution(v).answers == FAMILY  # the oracle held four
    shown = processed_of(v)
    assert [answer.act for answer in shown.answers] == list(
        asked
    )  # the permissible decision's move names two
    assert [answer.ruling for answer in shown.answers] == [None, Ruling("allowed")]
    both = (FINISH_ACT, WRITE_ACT)  # a ruling is returned on the same terms, for the rows kept only
    _, w = ev.resolve(x, ask("dov", "family", "c1", {"candidates": both}))
    assert [answer.ruling for answer in processed_of(w).answers] == [None, FAMILY[1].ruling]
    # a refused move returns no result at all (I-3)
    _, r = ev.resolve(x, ask("rae", "family", "c1", {"candidates": asked}))
    assert isinstance(r["decide.decision"], Refusal) and processed_of(r) is None


def test_logical_fa1_a_result_not_naming_candidates_is_filtered_to_the_moves_case():
    done = oracles.ProcessedResult(
        "x",
        (
            oracles.Answer(None, "c1", 1),
            oracles.Answer(None, "c2", 2),
            oracles.Answer(None, None, 3),
        ),
    )
    assert [answer.value for answer in done.filtered(Act("x", "c1")).answers] == [1, 3]
    assert [answer.value for answer in done.filtered(Act("x", None)).answers] == [3]


def test_a_move_that_changes_nothing_is_applied_whatever_the_actuator_found():
    x = play([*TO_SIGNING, SIGN, TAKE_READING])
    _, binding = machine()
    ev = Evaluator(binding, **BASE)
    sent, _ = ev.resolve(
        x, ask("sol", "send", "c1")
    )  # the case moves between the checks and actuation
    for who, action, case in (("dov", "view", "c1"), ("dov", "overview", None)):
        for shock, late in ((Shock(disposition="down"), None), (None, sent)):
            _, v = ev.resolve(x, ask(who, action, case, shock=shock), late=late)
            assert isinstance(v["decide.decision"], Permissible)
            assert v["actuate.move_result"] == MoveResult("applied", ())


def test_a_move_whose_only_change_is_the_stage_is_queued_when_unreachable_and_stale_when_the_case_moved():
    x = play([*TO_SIGNING, SIGN, TAKE_READING])
    _, binding = machine()
    ev = Evaluator(binding, **BASE)
    sent, _ = ev.resolve(x, ask("sol", "send", "c1"))
    _, v = ev.resolve(x, ask("sol", "return", "c1", shock=Shock(disposition="down")))
    assert v["actuate.move_result"] == MoveResult("queued")
    _, v = ev.resolve(x, ask("sol", "return", "c1"), late=sent)
    assert v["actuate.move_result"] == MoveResult("stale")


def test_a_stage_only_move_is_stale_even_where_a_late_move_put_the_case_at_its_target():
    x = play([*TO_SIGNING, SIGN, TAKE_READING])
    _, binding = machine()
    ev = Evaluator(binding, **BASE)
    back, _ = ev.resolve(x, ask("sol", "return", "c1"))  # c1 is at drafting, where return leads
    _, v = ev.resolve(x, ask("sol", "return", "c1"), late=back)
    assert v["actuate.move_result"] == MoveResult("stale")


@pytest.mark.parametrize("example", ["letters", "traceability", "eligibility"])
@pytest.mark.parametrize("shock", [Shock(), Shock(disposition="down")])
def test_an_action_declaring_no_stage_transition_and_no_write_is_applied_whatever_the_actuator_found(
    monkeypatch, example, shock
):
    module = importlib.import_module(f"functional.examples.{example}")
    monkeypatch.setitem(module.PARAMS, "note", set())  # declared, with no transition and no write
    tau = module.tau  # a position for "note" too, as a declaration that reached tau would give
    monkeypatch.setattr(module, "tau", lambda a, at, p: at if a == "note" else tau(a, at, p))
    rig = getattr(module, "Board" if example == "eligibility" else "Office")()
    held = HeldState({"c1": Pos("amend") if example == "eligibility" else Pos("intake")})
    decision = Permissible(
        Act("note", "c1", {}), {"positions": {"c1": Pos("elsewhere")}}
    )  # a stale read
    out = rig.actuate({"decision": decision, "held": held, "disturbance": shock, "world": {}})
    assert out["move_result"] == MoveResult("applied", ())
