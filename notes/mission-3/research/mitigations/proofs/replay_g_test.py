"""The proof of ``../replay.md``'s pick, (g): the reading carried on the request's item (WP35-M7f).

The node tests run the cached CometBFT v0.38.17 on 127.0.0.1 with one validator, each node started and
stopped by its own PID (``compare.started``), waiting on the node's state.
"""

import json

import pytest
import replay_g as rg
from replay_g import abci

NAMES = ["gating.worker", "fishery.fixed"]


def block(app, *txs):
    return app.finalize_block(abci.RequestFinalizeBlock(txs=list(txs))).tx_results


def test_an_attachment_enters_only_with_its_request_and_never_from_the_pool():
    game, steps = rg.drive.load("gating.worker")
    app = rg.Proposed(game, game.run().world)
    call = rg.c6.calls(game, steps)[0][1][-1]
    item = rg.attachment(call, 0, {})
    assert app.check_tx(abci.RequestCheckTx(tx=item)).code == 1
    status = [
        app.process_proposal(abci.RequestProcessProposal(txs=txs)).status
        for txs in ([call], [item, call], [rg.attachment(b"other", 0, {}), call])
    ]
    accept, reject = abci.ResponseProcessProposal.ACCEPT, abci.ResponseProcessProposal.REJECT
    assert status == [reject, accept, reject]


def test_the_copy_reads_the_system_of_record_for_the_index_and_finalize_reads_only_that():
    game, steps = rg.drive.load("gating.worker")
    system = game.run().world
    app = rg.Proposed(game, system)
    call, bid, _, close, _ = [t[-1] for _, t in rg.c6.calls(game, steps)]
    for request in (call, bid):  # each write settled by its receipt, as the worker's would be
        txs = app.prepare_proposal(abci.RequestPrepareProposal(txs=[request], max_tx_bytes=10**6))
        (result,) = block(app, *txs.txs)[1:]
        key = {a.key: a.value for e in result.events for a in e.attributes if a.key == "key"}["key"]
        block(app, json.dumps({"receipt": {"key": key, "says": "done"}}).encode())
    system.put(("t1", "bid_ana"), 5)  # the worker's write, in the system of record only
    txs = app.prepare_proposal(abci.RequestPrepareProposal(txs=[close], max_tx_bytes=10**6))
    item = json.loads(txs.txs[0])["attached"]
    assert item["at"] == app.seq and ["t1", "bid_ana", 5, 1] in item["records"]
    system.put(("t1", "bid_ana"), 6)  # changed after the proposal: finalize reads the attachment
    (result,) = block(app, *txs.txs)[1:]
    assert json.loads(result.data)["outcome"][0] == "admitted"
    assert app.run.world.values() == {} and app.run.world.missed == 0 and app.window[-1][0] == 4


def test_the_cursor_moves_with_the_committed_block_not_the_proposal():
    game, steps = rg.drive.load("gating.worker")
    system = game.run().world
    app = rg.Proposed(game, system)
    close = rg.c6.calls(game, steps)[3][1][-1]  # its guard reads the bids
    system.put(("t1", "bid_ana"), 5)
    ask = abci.RequestPrepareProposal(txs=[close], max_tx_bytes=10**6)
    refused = json.loads(app.prepare_proposal(ask).txs[0])["attached"]  # a round that never commits
    assert refused["changed"] == [["t1", "bid_ana"]] and app.cursor == {}
    txs = app.prepare_proposal(ask).txs  # the next round reads from the committed cursor again
    assert json.loads(txs[0])["attached"]["changed"] == [["t1", "bid_ana"]]
    before = app.app_hash()
    block(app, *txs)
    assert app.cursor == {("t1", "bid_ana"): 1} and app.app_hash() != before
    ask.txs[:] = [rg.c6.calls(game, steps)[3][1][-1]]  # entered anew: a committed nonce is spent
    again = json.loads(app.prepare_proposal(ask).txs[0])["attached"]
    assert again["changed"] == []


@pytest.mark.parametrize("name", NAMES)
def test_through_the_node_the_replay_rebuilds_with_no_sensor_read(name):
    base, rows, _, same, (first, again) = rg.proved(name)
    assert rg.compare_worker.differs(base, rows) == [] and same
    assert first.reads > 0 and again.reads == 0 and again.run.world.missed == 0
    assert again.run.world.served > 0  # the replay read the attachments
    assert all(at == seq for at, seq in first.window) and first.window == again.window
    assert first.cursor and again.cursor == first.cursor  # rebuilt from the blocks (C-B1.4)
