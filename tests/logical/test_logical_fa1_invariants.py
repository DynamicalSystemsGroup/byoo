"""FA-1's invariants for reads (WP14d-U8a; T-5 and T-7 to T-12 of ``notes/mission-2/logical/FA-1.md``).

A read is a granted tool call that lands, writes nothing and moves no case (I-2); reply returns the listing only
on a permit, filtered to the permit's proposal (I-3); the listing is the actor's own (I-4); the logical run
runs listing evaluation, so a granted read returns its rows with the values of Rel_a, and only section 4's step
alone null-fills ``reply.listing`` (I-5). The class is the letters example (``logical.examples.letters``) with a
read added by ``dataclasses.replace``: ``view`` (afforded at every stage a case has) and ``overview`` (no case).
The tests of T-1 to T-4, T-6 and T-16 (executes) are WP14d-U8b's, added to this file.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from functional.base import Act, HeldState, Outcome, Permit, Pos, Read, Refusal, Shock
from functional.evaluate import Evaluator
from functional.examples.letters import Office
from functional.model import Binding, UnfedInputError
from logical import components, listing, step
from logical.components import BASE
from logical.declarations import A_Y, Action, ClassDecl, LogRule
from logical.examples import letters as lx

X0 = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
FULL = {"purpose": "Why", "evidence": "What", "commitment": "How"}
REQUEST = "A letter for a grant"
OPEN = ("rae", "open", "c1", {"request": REQUEST})
SUBMIT = ("rae", "submit", "c1")
WRITE = ("dov", "write", "c1", {"draft": FULL})
FINISH = ("dov", "finish", "c1")
SIGN = ("sol", "sign", "c1", {"signature": "S. O. L."})
MEASURE = ("sol", "a_y", None)
TO_DRAFTING = [OPEN, SUBMIT, WRITE]
TO_SIGNING = [*TO_DRAFTING, FINISH]
READ_GRANTS = frozenset({("drafter", "view", "*"), ("signer", "view", "*")})
READ_GRANTS |= {("drafter", "overview", None), ("signer", "overview", None)}
STAGES = ("intake", "drafting", "signing", "sent")


def reading(rel: frozenset[str] | None = None, logging=None) -> ClassDecl:
    """Letters with two reads: ``view`` of a case (its Rel_a declared or default) and ``overview`` of none."""
    base = lx.letters(grants=lx.GRANTS | READ_GRANTS)
    view = Action("view", frozenset(), STAGES, kind="read", rel=rel)
    overview = Action("overview", frozenset(), (None,), kind="read")
    return replace(
        base,
        actions=(*base.actions, view, overview),
        logging=base.logging if logging is None else logging,
    )


def machine(decl: ClassDecl | None = None, verbose: bool = True):
    """A fresh office and the board of ``decl`` over it."""
    office = Office(verbose=verbose)
    return office, lx.board(office, decl or reading())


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
        x, _ = ev.step(x, ask(who, action, case, *rest))
    return x


def read(x, who, action="view", case="c1", decl=None, verbose=True, params=None):
    """One read through the step with the listing fed: the office, the next state and every port."""
    office, binding = machine(decl, verbose)
    nxt, values = listing.run_read(binding, x, f"tok-{who}", action, case, params)
    return office, binding, nxt, values


def result(values):
    return values["reply.result"]


def rows_of(values):
    return getattr(result(values), "listing", None)


# I-2


def test_logical_fa1_a_read_lands_writing_nothing_and_moving_no_case():
    x = play([*TO_SIGNING, SIGN, MEASURE])
    for who, action, case in (
        ("sol", "view", "c1"),
        ("dov", "view", "c1"),
        ("dov", "overview", None),
    ):
        _, _, nxt, v = read(x, who, action, case)
        assert isinstance(v["decide.decision"], Permit)
        assert v["land.answer"] == Outcome(
            "no write", ()
        )  # the existing outcome that writes nothing
        assert nxt["world"] == x["world"]  # xi+ = w(xi): no shock, no write
        assert nxt["held"].sigma == x["held"].sigma  # no case moved
        assert nxt["held"].y == x["held"].y  # y is held
        assert nxt["held"].n == x["held"].n + 1  # a read is an action the base processed


def test_logical_fa1_a_write_does_move_the_case_so_the_read_check_is_not_vacuous():
    _, binding = machine()
    ev = Evaluator(binding, **BASE)
    x = play(TO_DRAFTING)
    nxt, _ = ev.step(x, ask(*FINISH))  # finish leads from drafting to signing
    assert nxt["held"].sigma != x["held"].sigma
    x = play(TO_SIGNING)
    nxt, _ = ev.step(x, ask(*SIGN))  # sign writes the signature
    assert nxt["world"] != x["world"]


def test_logical_fa1_a_read_of_a_case_not_yet_opened_is_not_afforded_and_changes_nothing():
    x = play([])
    _, _, nxt, v = read(x, "dov", "view", "c1")
    assert isinstance(v["decide.decision"], Refusal)
    assert nxt["world"] == x["world"] and nxt["held"].sigma == x["held"].sigma


# I-2, recorded exactly when named


def landings(entries):
    return [z for z in entries if z.env.kind == "landing"]


def test_logical_fa1_a_rule_naming_the_landing_kind_records_it():
    x = play(TO_SIGNING)
    named = (LogRule("landing", "case log", ("answer", "position")),)
    office, *_ = read(x, "sol", decl=reading(logging=named), verbose=False)
    (z,) = office.stores["case log"]  # the read's landing and nothing else
    assert z.env.kind == "landing" and z.env.provenance == "landed"
    assert z.payload["answer"] == Outcome("no write", ())
    assert z.payload["position"] == x["held"].sigma["c1"]  # the case did not move
    assert office.store == []  # no verbose mode, so nothing else is persisted


def test_logical_fa1_a_read_is_not_recorded_when_no_rule_names_its_kind_and_the_verbose_mode_is_off():
    x = play(TO_SIGNING)
    other = (LogRule("stage entered", "case log", ("stage",)),)
    for rules in ((), other):
        office, *_ = read(x, "sol", decl=reading(logging=rules), verbose=False)
        assert office.store == []
        assert not any(office.stores.values())


def test_logical_fa1_the_verbose_mode_records_a_reads_landing_whether_or_not_a_rule_names_it():
    x = play(TO_SIGNING)
    office, *_ = read(x, "sol", decl=reading(logging=()), verbose=True)
    assert len(landings(office.store)) == 1
    assert [z.env.kind for z in office.store] == ["decision", "landing"]


def test_logical_fa1_a_rule_naming_the_action_kind_of_a_read_records_that_event_alone():
    from logical.declarations import EventKind

    x = play(TO_SIGNING)
    decl = reading(logging=(LogRule("looked", "case log", ("answer",)),))
    decl = replace(
        decl, events=(*decl.events, EventKind("looked", action="view", fields=("answer",)))
    )
    office, *_ = read(x, "sol", "view", decl=decl, verbose=False)
    assert [z.env.kind for z in office.stores["case log"]] == ["looked"]
    office, *_ = read(x, "sol", "overview", None, decl=decl, verbose=False)
    assert not any(office.stores.values())  # a read of another name raises no such event


# I-3


def test_logical_fa1_reply_returns_a_listing_or_result_only_on_a_permit():
    x = play(TO_DRAFTING)
    *_, ok = read(x, "dov", "view")
    assert isinstance(ok["decide.decision"], Permit) and rows_of(ok) is not None
    refused = {
        "role": ("rae", "view", "c1"),  # requesters are not granted the read
        "state": ("dov", "overview", "c1"),  # overview is afforded for no case, not at drafting
        "intake": ("dov", "peek", "c1"),  # undeclared
        "identity": ("zed", "view", "c1"),  # not a verified actor
    }
    for name, (who, action, case) in refused.items():
        *_, v = read(x, who, action, case)
        assert isinstance(v["decide.decision"], Refusal), name
        assert rows_of(v) is None, name
        assert type(result(v)).__name__ == "Reply", (
            name
        )  # the decision with the answer, nothing more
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


def test_logical_fa1_reply_filters_the_result_to_the_permits_proposal():
    x = two_cases()
    *_, v = read(x, "sol", "view", "c1")
    shown = rows_of(v)
    assert {r.case for r in shown.rows} == {
        "c1",
        None,
    }  # c2's rows are not the proposal's; the measurement names none
    assert {r.action for r in shown.rows if r.case == "c1"} == {"view", "sign", "return", "send"}
    *_, w = read(x, "sol", "view", "c2")
    assert {r.case for r in rows_of(w).rows} == {"c2", None}
    # a read of no case is the whole listing, every case's rows
    *_, o = read(x, "dov", "overview", None)
    assert {r.case for r in rows_of(o).rows} >= {"c1", "c2", None}
    assert isinstance(o["decide.decision"], Permit)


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
        value, token, "letters", n
    )  # value, token, source, time
    assert by["write"].rel["draft"].value == FULL
    assert by["write"].rel["σ"] == Pos("drafting")
    assert by["view"].rel.keys() == {"σ"}  # the read's own default: no write, no guard
    measure = [r for r in shown.rows if r.action == A_Y]
    assert [(r.case, r.params) for r in measure] == [(None, ())]
    assert measure[0].rel["y"] is None  # no measurement yet


def test_logical_fa1_a_declared_rel_is_what_the_row_returns_and_y_is_exact_after_a_measurement():
    decl = reading(rel=frozenset({"draft", "request", "y"}))
    x = play([*TO_DRAFTING, ("dov", "a_y", None)], decl)
    *_, v = read(x, "dov", "view", decl=decl)
    by = {r.action: r for r in rows_of(v).rows if r.case == "c1"}
    assert by["view"].rel.keys() == {"draft", "request", "y"}  # replaces the default whole
    assert by["view"].rel["request"].value == REQUEST
    assert by["view"].rel["y"] == x["held"].y and by["view"].rel["y"][1] == 3  # (values, idx)
    obs = v["observe.observation"]
    assert by["view"].rel["draft"] == obs[("c1", "draft")]  # the read observed its own Rel_a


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


# FR-48's third case, T-12


def test_logical_fa1_section4_step_alone_null_fills_the_listing_port():
    x = play(TO_DRAFTING)
    _, binding = machine()
    assert isinstance(binding, step.LoopBinding)
    assert ("reply", "listing") in step.LOOP_FED
    reduced = binding.reduce()  # the step builds with reply.listing fed by nothing
    reply = next(b for b in reduced.blocks if b.name == "reply")
    assert any(p.name == "listing" for p in reply.inputs)
    assert not any(w.target is reply and w.target_port == "listing" for w in reduced.wires)
    with pytest.raises(
        UnfedInputError
    ):  # a binding that does not accept the loop's port refuses it
        Binding(binding.filling, binding.by, dict(binding.binds)).reduce()
    # alone, the step returns the plain reply: no listing, even on a permit to a read
    _, alone = Evaluator(binding, **BASE).step(x, ask("dov", "view", "c1"))
    assert isinstance(alone["decide.decision"], Permit)
    assert getattr(alone["reply.result"], "listing", None) is None
    # with CL-5 it is fed
    *_, fed = read(x, "dov", "view")
    assert rows_of(fed) is not None


def test_logical_fa1_a_class_declaring_no_read_returns_the_plain_reply_on_every_step():
    ev = Evaluator(lx.board(Office(), lx.letters()), **BASE)
    x = X0
    for who, action, case, *rest in TO_SIGNING:
        x, v = ev.step(x, ask(who, action, case, *rest))
        assert type(v["reply.result"]).__name__ == "Reply"
    assert components.LANDED == ("landed", "no write")
