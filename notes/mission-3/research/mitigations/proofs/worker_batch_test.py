"""The worker's gaps on WP33's harness, imported and not edited (WP35-M2; F-11, G-W2).

The node is CometBFT v0.38.17 on 127.0.0.1, one validator, started and stopped by its own PID
(WP33's ``configure``); the other tests run without it.
"""

import json

import pytest
import worker_batch as wb
from tendermint.abci import types_pb2 as abci

needs_node = pytest.mark.skipif(
    not wb.compare.BINARY.is_file(),
    reason="the pinned CometBFT binary is not fetched: run node/fetch.py (run.sh does) first",
)


def tx(**field):
    return json.dumps(field).encode()


def block(app, *txs):
    return app.finalize_block(abci.RequestFinalizeBlock(txs=list(txs))).tx_results


def settled(result):
    return [{a.key: a.value for a in e.attributes} for e in result.events if e.type == wb.SETTLED]


def test_a_lone_receipt_is_carried_in_its_block_and_held_in_the_open_batch():
    app = wb.OpenBatch()
    block(app, tx(request={"action": "open_season"}))
    hash_before = app.app_hash()
    (out,) = block(app, tx(receipt={"key": "0", "says": "done"}))
    assert json.loads(out.data) == {"held": 0}  # no index yet, and nothing settled
    assert app._queued() == {0} and app.run.x["held"].sigma["bay"] is None  # not yet open
    assert app.app_hash() != hash_before  # the open batch is in the state the app hash covers


def test_the_next_request_closes_the_batch_the_receipt_first_at_its_own_index():
    app = wb.OpenBatch()
    block(app, tx(request={"action": "open_season"}))
    block(app, tx(receipt={"key": "0", "says": "done"}))
    harvest = tx(request={"action": "harvest", "params": {"haul": 3.0}, "identity": "h2"})
    (out,) = block(app, harvest)
    data = json.loads(out.data)
    assert data["outcome"][0] == "admitted"  # afforded: the season opened before the checks
    assert settled(out) == [{"key": "0", "seq": "1", "move": "applied"}]
    assert data["seq"] == 2  # the receipt took index 1, before the request (C-B5.34)


def test_a_receipt_naming_no_queued_move_is_settled_to_nothing_and_recorded():
    app = wb.OpenBatch()
    block(app, tx(receipt={"key": "h9", "says": "done"}))
    (out,) = block(app, tx(request={"action": "open_season"}))
    assert settled(out) == [{"key": "h9", "seq": "0", "move": "None"}]


def test_a_re_acted_actuation_says_mismatch_for_a_write_already_done():
    app = wb.worker_app.WorkerApp()
    block(app, tx(request={"action": "open_season"}))
    block(app, tx(receipt={"key": "0", "says": "done"}))
    (out,) = block(app, tx(request={"action": "harvest", "params": {"haul": 3.0}}))
    act = wb.fields(out)
    w = wb.worker.Worker(app.run.decl, app.run.world, port=0)
    assert w.act(act) == "done"
    assert (
        w.act(act) == "mismatch"
    )  # G-W2: the write is in the system of record, the move goes stale


def test_keyed_by_c_b1_15s_key_a_re_acted_actuation_gets_its_first_receipt_and_writes_nothing():
    app = wb.worker_app.WorkerApp()
    block(app, tx(request={"action": "open_season"}))
    block(app, tx(receipt={"key": "0", "says": "done"}))
    (out,) = block(app, tx(request={"action": "harvest", "params": {"haul": 3.0}}))
    act = wb.fields(out)
    w = wb.Keyed(app.run.decl, app.run.world, port=0)
    assert w.act(act) == "done"
    catch = app.run.world.values()[("bay", "catch")]
    assert w.act(act) == "done" and app.run.world.values()[("bay", "catch")] == catch
    w.unreachable = True
    other = act | {"key": "99"}
    assert w.act(other) is None and "99" not in w.record  # nothing written, nothing kept


@needs_node
def test_the_fixed_sequence_through_the_node_with_each_receipt_held_in_the_open_batch():
    _, base, rows, held = wb.run()
    assert wb.cw.differs(base, rows) == []
    assert [k for k, (r, *_) in enumerate(rows) if r[2] == "queued"] == [0, 1, 2, 3, 4, 5, 7]
    assert (
        len(held) == 5
    )  # calls 1, 4, 5, 6 and 8: each receipt held, the pool empty, the move queued
    assert all(h["pool"] == 0 and h["queued"] and h["settled_at"] > h["block"] for h in held)
