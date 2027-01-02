"""WP36-E4c: C-B3.18's one-batch fixture through the node; each test names its clause.

One run of the cached CometBFT v0.38.17 on 127.0.0.1, its node started and stopped by its own PID
(WP33's ``compare.serving``), the actuator worker beside it, under a count of three: three requests
sent without waiting, one batch; a request refused at entry; then the worker's receipt of the
season's opening and two requests sent without waiting, one batch again.
"""

import dataclasses
from types import SimpleNamespace

import batched as bt
import pytest
import sequenced as sq
from functional import base as ex


@pytest.fixture(scope="module")
def run():
    with sq.covering():
        _, rows, receipt, app = bt.on_node()
        yield rows, receipt, app.run.ledger


def batch(ledger, k):
    return [z.env for z in ledger if z.env.schema == 2 and z.env.batch == k]


def test_c_p4_8_a_count_of_three_sent_without_waiting_closes_each_batch_at_its_third_item(run):
    """The three first requests, sent without waiting, are one block; the refusal at entry's record is
    a block of its own, in no batch; the worker's receipt and the two later requests are one block,
    the receipt first: each batch closes at its third sequenced item and nowhere else."""
    rows, (move, height, seq), _ = run
    first, (entry,), later = rows[:3], rows[3:4], rows[4:]
    assert len({h for _, h, _ in first}) == 1 and entry[1:] == (bt.ap.carrier.ENTRY, "-")
    assert [s for *_, s in first] == [0, 1, 2] and (move, seq) == ("applied", 3)
    assert {h for _, h, _ in later} == {height} and height > first[0][1]
    assert [s for *_, s in later] == [4, 5]


def test_c_b3_18_the_worker_s_receipt_and_two_requests_in_one_batch_each_carry_their_fields(run):
    """In the batch of the receipt and two requests, each entry carries its item's index, the
    batch's number and its place, the indices growing by one with the places, and both instants, one
    block's time; the receipt's entry is the opening it settles; the first batch likewise shows two
    items, the opening raising no entry until its receipt."""
    ledger = run[2]
    later = batch(ledger, 1)
    assert [(e.sequence, e.place) for e in later] == [(3, 0), (4, 1), (5, 2)]
    assert later[0].kind == "staged" and [e.kind for e in later[1:]] == ["refusal"] * 2
    assert len({(e.arrived, e.source) for e in later}) == 1 and later[0].arrived == later[0].source
    assert [(e.sequence, e.place, e.kind) for e in batch(ledger, 0)] == [
        (1, 1, "refusal"),
        (2, 2, "refusal"),
    ]
    for e in later:  # each field under the hash (C-B3.4)
        z = next(z for z in ledger if z.env is e)
        for f in (*sq.SEQUENCE, "schema"):
            assert not ex.intact(
                ex.Entry(dataclasses.replace(e, **{f: getattr(e, f) + 1}), z.payload)
            )


def test_c_b3_18_the_refusal_at_entry_before_the_batch_carries_its_instants_and_the_last_n(run):
    """The refusal at entry's entry, written between the two batches, carries its record's two
    instants, no index, batch or place, and the $n$ of the last resolution before it; each chain
    holds across both batches (C-B3.9)."""
    ledger = run[2]
    (e,) = [z.env for z in ledger if z.env.kind == "refusal" and z.env.case is None]
    assert e.sequence is e.batch is e.place is None and e.n == 2
    assert type(e.arrived) is int and type(e.source) is int
    assert batch(ledger, 0)[0].arrived < e.arrived < batch(ledger, 1)[0].arrived
    kinds = [(z.env.batch, z.env.case) for z in ledger]
    assert kinds.index((None, None)) == len(batch(ledger, 0))
    assert all(v.ok for v in bt.lg.checked(ledger).values())


def test_c_p4_13_each_request_in_a_batch_reads_the_state_the_previous_index_left(run):
    """Within each batch of several, $n$ goes up by one: 0, 1 and 2, then 3 and 4 after the receipt,
    where the batch's opening state would give 0, 0 and 0, then 3 and 3."""
    rows = run[0]
    assert [o[3] for o, *_ in rows[:3]] == [0, 1, 2] and [o[3] for o, *_ in rows[4:]] == [3, 4]


def test_the_fixture_stops_at_the_worker_s_error_or_a_missing_receipt():
    """The last wait raises the worker's own error once it stops, and a RuntimeError for no receipt."""
    with pytest.raises(RuntimeError, match="the worker stopped: .*no answer"):
        bt.settled(SimpleNamespace(errors=[OSError("no answer")], done={}))
    with pytest.raises(RuntimeError, match="no receipt"):
        bt.settled(SimpleNamespace(errors=[], done={"0": None}))
    assert bt.settled(SimpleNamespace(errors=[], done={})) is None


def test_c_p4_8_a_proposal_short_of_the_count_or_past_it_is_rejected():
    """In process, as the node asks: ProcessProposal takes entry's records alone, or records then one
    whole batch, and rejects a batch short of the count or past it."""
    app, txs = bt.Batched(bt.GAME, [].append), [t for _, t in bt.entered(bt.STEPS)]
    ok = bt.abci.ResponseProcessProposal.ACCEPT

    def said(block):
        return app.process_proposal(bt.abci.RequestProcessProposal(txs=block)).status

    assert said(txs[3:4]) == said(txs[:3]) == said([txs[3], *txs[:3]]) == ok
    assert ok not in {said(txs[:2]), said([*txs[:3], txs[4]])}
