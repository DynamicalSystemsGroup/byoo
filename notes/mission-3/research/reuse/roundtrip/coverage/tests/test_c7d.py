"""C7d's check: the custodian's expiry window on entry's tag (``profile.md`` section 2.5, trigger 1)."""

import json
import time

import c6
import carrier
import compare
import drive
from google.protobuf.timestamp_pb2 import Timestamp
from node import configure
from tendermint.abci import types_pb2 as abci


def test_expired_and_pruned_submissions_are_refused_seen_stays_bounded_and_replays(monkeypatch):
    game, steps = drive.load("gating.index")
    cy = json.loads(c6.calls(game, steps)[0][1][-1])["request"]  # its nonce and tag made again
    app, again, sent, sizes = carrier.Carrier(game), carrier.Carrier(game), [], []
    again.key, nonce = None, lambda tx: json.loads(tx)["request"]["nonce"]  # a keyless replay

    def sent_as(window, way):  # cy's call entered again, its instant ``window`` ns on
        monkeypatch.setattr(carrier, "WINDOW", window)
        tx = json.dumps({"request": carrier.tagged_as(carrier.KEY, "request", cy)}).encode()
        return tx, compare.rpc(home.rpc, f"broadcast_tx_{way}?tx=0x{tx.hex()}")

    with configure.node_home(compare.BINARY) as home:
        with compare.started(app, home):
            stale = sent_as(-1, "sync")[1]
            while len(sent) < 40 and not (sent and nonce(sent[0]) not in app.seen):
                sent.append(sent_as(10**9, "commit")[0])  # past a 1 s window, on the state
            for _ in range(4):  # a few past the first prune: the set's size after each
                sent.append(sent_as(10**9, "commit")[0])
                sizes.append(len(app.seen))
            resent = compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{sent[0].hex()}")
        with compare.started(again, home, ready=lambda: again.app_hash() == app.app_hash()):
            pass
    assert [(r["code"], r["log"]) for r in (stale, resent)] == [(5, "expired")] * 2 and not app.held
    assert nonce(sent[0]) not in app.seen and max(sizes) <= 3 and again.seen == app.seen


def test_a_held_record_is_proposed_and_linked_once_after_its_nonce_is_pruned(monkeypatch):
    monkeypatch.setattr(carrier, "WINDOW", 10**9)  # a 1 s window
    app = carrier.Carrier(drive.load("gating.index")[0])
    app.held.append(carrier.recorded(app.key, app.wal, "form", ["k"], ["n"]))  # CheckTx's
    proposed, linked, now = 0, 0, time.time_ns()
    for t in (now, now + 5 * 10**8, now + 3 * 10**9, now + 4 * 10**9):  # pruned at the third
        at = Timestamp()
        at.FromNanoseconds(t)
        txs = app.prepare_proposal(abci.RequestPrepareProposal(max_tx_bytes=1 << 20, time=at)).txs
        ok = app.process_proposal(abci.RequestProcessProposal(txs=txs, time=at)).status
        done = app.finalize_block(abci.RequestFinalizeBlock(txs=txs, time=at)).tx_results
        assert ok == abci.ResponseProcessProposal.ACCEPT
        proposed += sum(carrier.item(tx)[0] == "refusal" for tx in txs)
        linked += sum(b'"refusal"' in r.data for r in done)
    assert (proposed, linked) == (1, 1)
