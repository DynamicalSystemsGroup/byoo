"""The bidding game played against the ledger contract: what play shows of a past entry's integrity (Q7).

Each test pins what the contract does today. An entry's hash H and id come from its own content
(:func:`functional.base.entry`), :func:`functional.base.intact` re-computes them, and no entry names its predecessor
(the link is provisional and not kept). So an altered entry is found, and a dropped, reordered, repeated or
re-made one is not.
"""

from __future__ import annotations

from dataclasses import fields, replace

from functional import base as ex
from logical.declarations import LogRule

from contract_examples.tender import AWARD, CALL, CLOSE, Desk, bid, play

FULL = [CALL, bid("ana", 5), bid("bo", 4), CLOSE, AWARD]


def ledger(moves=FULL) -> list[ex.Entry]:
    return list(play(moves)[0].ledger)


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


def test_q7_an_altered_entry_made_again_whole_is_not_detected():
    z = ledger()
    e = z[2]
    event = ex.Event(e.env.kind, e.env.case, e.env.n, e.env.actor, e.env.roles, e.payload)
    remade = ex.entry(event, {**e.payload, "awardee": "ana", "amount": 5})
    assert remade.env.id != e.env.id and remade.payload["awardee"] == "ana"
    assert all(ex.intact(x) for x in [*z[:2], remade])  # the ledger with the false award passes


def test_q7_a_dropped_entry_leaves_the_rest_intact_and_shows_no_gap():
    z = ledger()
    for dropped in range(3):
        rest = z[:dropped] + z[dropped + 1 :]
        assert all(ex.intact(e) for e in rest)
    assert all(ex.intact(e) for e in z[:2])  # the award dropped from the end
    # the resolution index is not a count of entries: it skips where a move wrote no entry
    assert [e.env.n for e in z] == [1, 2, 4]


def test_q7_a_reordered_entry_leaves_every_entry_intact():
    z = ledger()
    assert all(ex.intact(e) for e in reversed(z))
    assert all(ex.intact(e) for e in [z[2], z[0], z[1]])


def test_q7_a_repeated_entry_is_intact_and_has_the_same_id_as_the_first():
    z = ledger()
    twice = [*z, z[1]]
    assert all(ex.intact(e) for e in twice)
    assert twice[1].env.id == twice[3].env.id


def test_q7_no_entry_and_no_log_rule_names_a_predecessor():
    names = {f.name for f in fields(ex.Envelope)}
    assert names == {
        "id", "case", "n", "actor", "roles", "versions", "kind", "hash", "provenance",
    }  # fmt: skip
    assert {f.name for f in fields(LogRule)} == {
        "kind", "store", "fields", "sigma", "observation_variables", "derive",
    }  # fmt: skip
    assert Desk().ledger == []
