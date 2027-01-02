"""The proof of ``../replay.md``: replay through the actuator worker, today and with readings as transactions.

The node tests run the cached CometBFT v0.38.17 on 127.0.0.1 with one validator, each node started and
stopped by its own PID (``compare.started``), waiting on the node's state: a commit, the RPC, the
replayed sequence index.
"""

import json

import pytest
import replay_app as ra
from replay_app import abci, fa

NAMES = ["gating.worker", "fishery.fixed"]


def written(app, tx):
    """A request finalized, its write settled done by its receipt; its outcome."""
    reply = app._finalize(*fa.decode(tx))
    for e in reply.events:
        if e.type == ra.c6.worker_app.ACTUATION:
            key = {a.key: a.value for a in e.attributes}["key"]
            app._finalize("receipt", {"key": key, "says": "done"})
    return json.loads(reply.data)["outcome"]


def test_a_reading_is_a_signal_from_a_bound_source_and_closes_no_batch():
    game, steps = ra.drive.load("gating.worker")
    app, reader = ra.Recorded(game), ra.Reader(game.run().world)
    other = ra.Reader(game.run().world, source="gauge")
    codes = [app.check_tx(abci.RequestCheckTx(tx=r.reading())).code for r in (reader, other)]
    assert codes == [0, ra.UNBOUND]
    request = ra.c6.calls(game, steps)[0][1][-1]
    txs = [reader.reading(), request, reader.reading()]
    proposal = app.prepare_proposal(abci.RequestPrepareProposal(txs=txs, max_tx_bytes=10**6))
    assert list(proposal.txs) == txs[:2]


def test_the_observation_reads_only_the_readings_the_blocks_carry():
    game, steps = ra.drive.load("gating.worker")
    app, system = ra.Recorded(game), game.run().world
    call, bid, _, close, _ = [t[-1] for _, t in ra.c6.calls(game, steps)]
    assert written(app, call)[2] == written(app, bid)[2] == "queued"
    system.put(("t1", "bid_ana"), 5)  # the worker's write, in the system of record only
    refused = json.loads(app._finalize(*fa.decode(close)).data)["outcome"]
    assert refused[0] == "refused" and app.run.world.values() == {}
    app._finalize(*ra.decode(ra.Reader(system).reading()))
    assert app.run.world.snapshot() == system.snapshot()  # value and token, as read
    assert json.loads(app._finalize(*fa.decode(close)).data)["outcome"][0] == "admitted"


@pytest.mark.parametrize("name", NAMES)
def test_today_the_replay_halts_on_the_hash_and_then_on_the_reading_request(name):
    _, lines, same = ra.today(name)  # as C6 ran it: the hash covers the world the worker wrote
    assert not same and any("the node halts" in line for line in lines)
    game = ra.drive.load(name)[0]
    for left in (False, True):  # the world out of the hash; a fresh world, then the world as left
        make = ra.unhashed(game, left)
        _, lines, same = ra.today(name, make)
        _, first, again = ra.diverged(make)  # a request that read what the worker wrote
        assert not same and first[3] == again[3] and first != again
        assert any("the node halts" in line for line in lines)


@pytest.mark.parametrize("name", NAMES)
def test_with_readings_as_transactions_the_replay_gives_the_same_app_hash(name):
    base, rows, lines, same = ra.recorded(name)
    assert ra.compare_worker.differs(base, rows) == []
    assert same and not any("the node halts" in line for line in lines)
