"""The bidding game played against the ledger contract: what play shows of a past entry's integrity (Q7).

Each test pins what the contract does today. An entry's hash H and id come from its own content
(:func:`functional.base.entry`), and the content includes the hash of the case's previous entry, which the emulated
pipeline supplies. :func:`functional.base.intact` re-computes one entry's hash and
:func:`functional.base.check_chain` checks a case's entries in order. So an altered entry is found, a dropped,
reordered, repeated or re-made entry before the last is shown at its position by the chain, and a re-made or dropped
last entry is shown only against an anchor, a hash the custodian holds.
"""

from __future__ import annotations

from dataclasses import fields, replace

from functional import base as ex
from functional.base import HeldState, Pos
from logical import listing
from logical.declarations import LogRule

from contract_examples.tender import AWARD, CALL, CLOSE, Desk, ask, bid, call_for_bids, play

FULL = [CALL, bid("ana", 5), bid("bo", 4), CLOSE, AWARD]


def ledger(moves=FULL) -> list[ex.Entry]:
    return list(play(moves)[0].ledger)


def remake(z: ex.Entry, **payload) -> ex.Entry:
    """The entry made again from its event with altered content, its link as it was."""
    e = ex.Event(z.env.kind, z.env.case, z.env.n, z.env.actor, z.env.roles, z.payload)
    return ex.entry(e, {**z.payload, **payload}, predecessor=z.env.predecessor)


def kinds(entries) -> list[str]:
    return [z.env.kind for z in entries]


def refusals(moves):
    _, out, _ = play(moves)
    d = out[-1]["decide.decision"]
    return getattr(d, "refusals", None)


# The game.


def test_the_lowest_bid_is_awarded_and_the_award_alone_holds_the_amounts():
    z = ledger()
    assert kinds(z) == ["bid by ana", "bid by bo", "awarded"]
    assert [dict(e.payload).keys() for e in z[:2]] == [{"position"}, {"position"}]
    assert dict(z[2].payload) == {"awardee": "bo", "amount": 4}


def test_a_tie_goes_to_the_earlier_bidder_and_a_lone_bid_wins():
    assert dict(ledger([CALL, bid("bo", 4), bid("ana", 4), CLOSE, AWARD])[-1].payload) == {
        "awardee": "ana",
        "amount": 4,
    }
    assert dict(ledger([CALL, bid("bo", 9), CLOSE, AWARD])[-1].payload)["awardee"] == "bo"


def test_one_bid_each_and_only_valid_bids():
    assert refusals([CALL, bid("ana", 5), bid("ana", 3)]) == (
        ("state check", ("not admissible",), ("has_bid_ana",)),
    )
    assert refusals([CALL, bid("ana", 0)]) == (("intake", ("malformed draft",), ("bid ana",)),)
    assert refusals([CALL, bid("ana", True)]) == (("intake", ("malformed draft",), ("bid ana",)),)


def test_roles_decide_who_may_close_award_and_bid_for_whom():
    role = ("role check", ("not permissible to the role",))
    assert refusals([CALL, ("ana", "close", "t1")])[0] == (*role, ("close",))
    assert refusals([CALL, ("ana", "bid bo", "t1", {"amount": 1})]) == ((*role, ("bid bo",)),)
    assert refusals([("zed", "call", "t1")]) == ((*role, ("call",)),)
    assert refusals([CALL, CLOSE]) == (("state check", ("not admissible",), ("any_bid",)),)


def test_a_closed_call_takes_no_bid_and_a_refusal_is_a_ledger_entry():
    z = ledger([CALL, bid("ana", 5), CLOSE, bid("bo", 1)])
    assert kinds(z) == ["bid by ana", "refusal"]
    checks = [(c, kinds_) for c, kinds_, _ in z[1].payload["decision"].refusals]
    assert ("state check", ("not afforded", "not admissible")) in checks


# Q7: what the contract detects of a past entry.


def test_q7_an_entry_made_by_the_contract_is_intact_and_equal_events_give_equal_entries():
    z = ledger()
    assert all(ex.intact(e) for e in z)
    again = ledger()
    assert again == z and [e.env.id for e in again] == [e.env.id for e in z]


def test_q7_an_altered_payload_or_envelope_is_detected():
    z = ledger()
    forged = replace(z[2], payload={**z[2].payload, "awardee": "ana"})
    assert not ex.intact(forged)
    moved = replace(z[0], env=replace(z[0].env, n=9))
    assert not ex.intact(moved)
    assert [ex.intact(e) for e in (z[0], z[1], forged)] == [True, True, False]


def test_q7_an_altered_entry_made_again_whole_is_shown_by_the_chain_unless_it_is_the_last():
    z = ledger()
    remade = [remake(z[0], edited=True), z[1], z[2]]
    assert all(ex.intact(x) for x in remade)  # each entry alone is whole
    assert (
        r := ex.check_chain(remade)
    ).position == 1 and not r.ok  # the next entry names the old hash
    last = [*z[:2], remake(z[2], awardee="ana", amount=5)]
    assert last[2].env.id != z[2].env.id and last[2].payload["awardee"] == "ana"
    assert all(ex.intact(x) for x in last)
    assert ex.check_chain(last).ok  # the ledger with the false award passes without an anchor
    r = ex.check_chain(last, z[2].env.hash)
    assert not r.ok and r.anchored is False  # and is shown against the anchor the custodian holds


def test_q7_a_dropped_entry_is_shown_where_it_leaves_a_gap_and_the_last_only_against_an_anchor():
    z = ledger()
    assert all(ex.intact(e) for e in z[:2])
    assert [ex.check_chain(z[:d] + z[d + 1 :]).position for d in range(2)] == [0, 1]
    assert ex.check_chain(z[:2]).ok  # the award dropped from the end: no gap to show
    assert ex.check_chain(z[:2], z[2].env.hash).ok is False
    # the resolution index is not a count of entries: it skips where a move wrote no entry
    assert [e.env.n for e in z] == [1, 2, 4]


def test_q7_a_reordered_entry_is_shown_at_the_first_entry_out_of_place():
    z = ledger()
    assert all(ex.intact(e) for e in reversed(z))  # each entry alone is whole
    assert ex.check_chain(list(reversed(z))).position == 0
    assert ex.check_chain([z[0], z[2], z[1]]).position == 1


def test_q7_a_repeated_entry_has_the_same_id_as_the_first_and_is_shown_at_its_position():
    z = ledger()
    twice = [*z, z[1]]
    assert all(ex.intact(e) for e in twice)
    assert twice[1].env.id == twice[3].env.id
    r = ex.check_chain(twice)
    assert (r.ok, r.position) == (False, 3)


def test_q7_each_entry_names_its_predecessor_in_the_envelope_and_no_log_rule_does():
    z = ledger()
    assert [e.env.predecessor for e in z] == [None, z[0].env.hash, z[1].env.hash]
    names = {f.name for f in fields(ex.Envelope)}
    assert names == {
        "id", "case", "n", "actor", "roles", "versions", "kind", "hash", "provenance", "predecessor", "schema",
    }  # fmt: skip
    assert {f.name for f in fields(LogRule)} == {
        "kind", "store", "fields", "sigma", "observation_variables", "derive",
    }  # fmt: skip
    assert Desk().ledger == []


# A listing row has no parameters: it never raises on an action whose writes need the amount.

OPEN = {"world": {}, "held": HeldState({"c1": Pos("open")})}


def test_the_listing_for_a_bidder_at_open_has_a_row_for_each_action_and_does_not_raise():
    rows = listing.evaluate(Desk().evaluator().binding, OPEN, "tok-ana").rows
    assert [r.action for r in rows] == ["bid ana"]


def test_the_bids_row_gives_the_checks_the_act_gives_where_they_need_no_amount():
    row = listing.evaluate(Desk().evaluator().binding, OPEN, "tok-ana").rows[0]
    desk = Desk()
    _, v = desk.evaluator().resolve(OPEN, ask("ana", "bid ana", "c1", {"amount": 5}))
    act = v["decide.decision"]
    assert isinstance(row.verdict, ex.Permissible) and isinstance(act, ex.Permissible)
    assert row.verdict.reads == act.reads and row.verdict.warnings == act.warnings


def typo_decl():
    d = call_for_bids()
    i = next(n for n, a in enumerate(d.actions) if a.name == "bid ana")
    typo = replace(d.actions[i], values=lambda p: {"bid_ana": p["tpyo"]})
    return replace(d, actions=(*d.actions[:i], typo, *d.actions[i + 1 :]))


def test_reads_with_no_parameters_read_conservatively_for_a_key_no_declared_parameter_names():
    assert typo_decl().reads("bid ana", {}) >= call_for_bids().reads("bid ana", {"amount": 5})


def test_a_key_no_declared_parameter_names_is_a_code_failure_in_a_row():
    (row,) = listing.evaluate(Desk(typo_decl()).evaluator().binding, OPEN, "tok-ana").rows
    assert ("state check", ("code failure",), ("bid ana",)) in row.verdict.refusals
