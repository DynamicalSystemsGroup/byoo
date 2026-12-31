"""The ledger's chain (C-B3.8, C-B3.9, C-P4.4): each entry carries its predecessor's hash, the base keeps no head,
and a check over one case's entries, with an optional anchor, shows where the chain breaks."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime

import pytest
from contract_examples.tender import AWARD, CALL, CLOSE, Desk, bid, call_for_bids, play
from functional import base as ex
from logical.clock import Stamper, clock_sensor
from logical.declarations import LogRule

FULL = [CALL, bid("ana", 5), bid("bo", 4), CLOSE, AWARD]


def event(n: int, case: str = "c1", **payload) -> ex.Event:
    return ex.Event("note", case, n, None, None, payload)


def linked(events) -> list[ex.Entry]:
    """Entries as a pipeline that supplies each predecessor's hash makes them, a head per case."""
    heads: dict[str | None, str] = {}
    out = []
    for e in events:
        z = ex.entry(e, predecessor=heads.get(e.case))
        heads[e.case] = z.env.hash
        out.append(z)
    return out


def remake(z: ex.Entry, **payload) -> ex.Entry:
    """An entry made again from altered content, with the same link."""
    e = ex.Event(z.env.kind, z.env.case, z.env.n, z.env.actor, z.env.roles, z.payload)
    return ex.entry(e, {**z.payload, **payload}, predecessor=z.env.predecessor)


def chain3() -> list[ex.Entry]:
    return linked([event(1, a=1), event(2, a=2), event(3, a=3)])


# C-B3.8: the link.


def test_each_entry_carries_its_predecessors_hash_and_the_first_none():
    a, b, c = chain3()
    assert (a.env.predecessor, b.env.predecessor, c.env.predecessor) == (
        None,
        a.env.hash,
        b.env.hash,
    )


def test_the_link_is_covered_by_the_entrys_own_hash_and_id():
    a, b, _ = chain3()
    assert ex.intact(b)
    assert not ex.intact(replace(b, env=replace(b.env, predecessor="0" * 64)))
    assert not ex.intact(replace(b, env=replace(b.env, predecessor=None)))
    other = ex.entry(event(2, a=2), predecessor="1" * 64)
    assert other.env.hash != b.env.hash and other.env.id != b.env.id
    assert ex.entry(event(2, a=2), predecessor=a.env.hash) == b


def test_the_base_keeps_no_head_so_an_entry_made_with_no_predecessor_has_none():
    assert ex.entry(event(1)).env.predecessor is None
    assert ex.entry(event(2)).env.predecessor is None  # the same case, a second entry: still none


def test_two_cases_each_have_their_own_chain():
    z = linked([event(1, "c1"), event(2, "c2"), event(3, "c1"), event(4, "c2")])
    c1, c2 = [x for x in z if x.env.case == "c1"], [x for x in z if x.env.case == "c2"]
    assert [x.env.predecessor for x in c1] == [None, c1[0].env.hash]
    assert [x.env.predecessor for x in c2] == [None, c2[0].env.hash]
    assert ex.check_chain(c1).ok and ex.check_chain(c2).ok


# C-B3.9: the check.


def test_a_whole_chain_holds_and_the_check_runs_with_no_anchor():
    r = ex.check_chain(chain3())
    assert (r.ok, r.position, r.anchored) == (True, None, None)
    assert ex.check_chain([]).ok


def test_an_altered_entry_is_shown_at_its_position():
    z = chain3()
    z[1] = replace(z[1], payload={**z[1].payload, "a": 9})
    r = ex.check_chain(z)
    assert (r.ok, r.position) == (False, 1)


@pytest.mark.parametrize(
    "make, position",
    [
        (lambda z: [z[0], z[2]], 1),  # the middle dropped
        (lambda z: z[1:], 0),  # the first dropped: the next carries a predecessor
        (lambda z: [*z, z[1]], 3),  # a repeat
        (lambda z: [z[0], z[2], z[1]], 1),  # a reorder
        (lambda z: [z[2], z[0], z[1]], 0),
        (lambda z: [remake(z[0], a=7), z[1], z[2]], 1),  # a remade entry but the last
        (lambda z: [z[0], remake(z[1], a=7), z[2]], 2),
    ],
)
def test_a_dropped_repeated_reordered_or_remade_entry_is_shown_naming_the_first_position(
    make, position
):
    r = ex.check_chain(make(chain3()))
    assert (r.ok, r.position) == (False, position)


def test_a_remade_last_entry_and_a_dropped_last_entry_are_shown_only_with_the_anchor():
    z = chain3()
    anchor = z[-1].env.hash
    for case, position in (([*z[:2], remake(z[2], a=7)], 2), (z[:2], 1)):
        r = ex.check_chain(case)
        assert r.ok and r.anchored is None  # links alone decide with no anchor
        r = ex.check_chain(case, anchor)
        assert (r.ok, r.position, r.anchored) == (
            False,
            position,
            False,
        )  # links hold, the anchor is not met
    assert ex.check_chain(z, anchor) == ex.Chain(True, None, True)


def test_an_anchor_does_not_hide_a_break_and_an_empty_list_fails_an_anchor():
    z = chain3()
    r = ex.check_chain([z[0], z[2]], z[2].env.hash)
    assert (r.ok, r.position, r.anchored) == (False, 1, True)
    assert ex.check_chain([]).ok
    assert ex.check_chain([], "a" * 64) == ex.Chain(False, 0, False)


def test_a_chain_of_timed_entries_built_with_their_times_links_and_is_intact():
    stamper = Stamper(clock_sensor(lambda: datetime(2026, 12, 30, 9, tzinfo=UTC)))
    heads: dict[str | None, str] = {}
    built = []
    for e in [event(1, a=1), event(2, a=2), event(3, a=3)]:
        z = stamper.entry(e, predecessor=heads.get(e.case))
        heads[e.case] = z.env.hash
        built.append(z)
    assert all(z.env.time and ex.intact(z) for z in built)
    assert ex.check_chain(built) == ex.Chain(True, None, None)
    assert built[1].env.predecessor == built[0].env.hash


def test_a_changed_time_changes_the_hash_and_the_id():
    at = [datetime(2026, 12, 30, 9, tzinfo=UTC), datetime(2026, 12, 30, 10, tzinfo=UTC)]
    a, b = (Stamper(clock_sensor(lambda t=t: t)).entry(event(1, a=1)) for t in at)
    assert (a.payload, a.env.n) == (b.payload, b.env.n)
    assert a.env.time != b.env.time
    assert a.env.hash != b.env.hash and a.env.id != b.env.id


def test_an_entry_is_hashed_once_when_built_and_nothing_re_hashes_it(monkeypatch):
    calls = []
    real = ex._h
    monkeypatch.setattr(ex, "_h", lambda env, payload: calls.append(1) or real(env, payload))
    stamper = Stamper(clock_sensor(lambda: datetime(2026, 12, 30, 9, tzinfo=UTC)))
    z = stamper.entry(event(1, a=1))
    assert len(calls) == 1
    assert stamper.stamp(z) is z and len(calls) == 1
    assert (z.env.hash, z.env.id) == (stamper.stamp(z).env.hash, stamper.stamp(z).env.id)


def test_a_built_entry_without_a_time_is_refused_not_re_hashed():
    stamper = Stamper(clock_sensor(lambda: datetime(2026, 12, 30, 9, tzinfo=UTC)))
    with pytest.raises(ValueError, match="time"):
        stamper.stamp(ex.entry(event(1, a=1)))
    assert stamper.entries == ()


def test_an_entry_of_another_case_is_shown_and_the_check_never_returns_content():
    z = linked([event(1, "c1", secret="s3cret"), event(2, "c2")])
    r = ex.check_chain(z)
    assert (r.ok, r.position) == (False, 1)
    assert "s3cret" not in repr(r)
    assert {f for f in vars(r)} == {"ok", "position", "anchored"}


def test_the_tender_pipeline_supplies_each_predecessor_and_the_game_chain_holds():
    z = play(FULL)[0].ledger
    assert [e.env.predecessor for e in z] == [None, z[0].env.hash, z[1].env.hash]
    assert ex.check_chain(z, z[-1].env.hash) == ex.Chain(True, None, True)


# C-P4.4: a ledger slot can neither name nor break a chain.


@pytest.mark.parametrize("name", ["predecessor", "hash", "id"])
def test_a_ledger_slot_that_declares_a_link_or_a_hash_is_refused_naming_it(name):
    decl = call_for_bids()
    with pytest.raises(ValueError, match=r"ledger slot.*'bid by ana'.*envelope"):
        replace(decl, ledger=(LogRule("bid by ana", "ledger", (name,)), *decl.ledger[1:]))
    with pytest.raises(ValueError, match=r"ledger slot.*'bid by ana'.*envelope"):
        replace(decl, ledger=(LogRule("bid by ana", "ledger", (), observation_variables=(name,)),))


def test_a_derived_link_is_refused_at_the_resolution_and_a_plain_ledger_is_not():
    decl = call_for_bids()
    rules = tuple(
        replace(r, derive=lambda e, p, o: {"predecessor": "0" * 64}) if r.kind == "awarded" else r
        for r in decl.ledger
    )
    with pytest.raises(ValueError, match=r"ledger slot.*'awarded'.*envelope"):
        play(FULL, Desk(replace(decl, ledger=rules)))
    assert play(FULL, Desk(decl))[0].ledger
