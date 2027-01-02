"""The proof of ``../refusals.md``, option (b), on WP33's harness (WP35-M3; F-4, F-6).

A request refused at entry is replied to at once, written to the rig's own file before the reply, and
carried by the next block as a record that takes no index; the head of the chain of no case is then
part of the state the app hash covers, so a replay of the blocks rebuilds it. The node tests run the
cached CometBFT v0.38.17 on 127.0.0.1, each node started and stopped by its own PID
(``compare.started``). Run from the repository's root:

    uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \\
        pytest notes/mission-3/research/mitigations/proofs/refusals_test.py -q
"""

import base64
import json
import threading
import time

import pytest
import refusals_app as ra
from refusals_app import abci, compare, configure, fa

SECRET = "secret-c1"
REFUSED = json.dumps(
    {"request": {"action": "harvest", "params": {"haul": -1.0}, "credential": SECRET}}
).encode()
needs_node = pytest.mark.skipif(
    not compare.BINARY.is_file(),
    reason="the pinned CometBFT binary is not fetched: run WP33's node/fetch.py first",
)


def tx(**field):
    return json.dumps(field).encode()


def check(app, t, kind=abci.CheckTxType.NEW):
    return app.check_tx(abci.RequestCheckTx(tx=t, type=kind))


def proposal(app, txs):
    prepared = app.prepare_proposal(abci.RequestPrepareProposal(txs=txs, max_tx_bytes=1 << 20))
    return list(prepared.txs)


def accepted(app, txs):
    status = app.process_proposal(abci.RequestProcessProposal(txs=txs)).status
    return status == abci.ResponseProcessProposal.ACCEPT


def test_a_refusal_at_entry_is_written_before_the_reply_with_no_credential(tmp_path):
    app = ra.Recorded(tmp_path / "rig.wal")
    out = check(app, REFUSED)
    assert (out.code, json.loads(out.log)["kinds"]) == (
        fa.ENTRY["malformed draft"],
        ["malformed draft"],
    )
    (line,) = (tmp_path / "rig.wal").read_text().splitlines()
    record = json.loads(line)
    assert record["r"] == 1 and record["kinds"] == ["malformed draft"]
    assert record["arrived"] == record["source"]  # no time of its own: its arrival (C-B5.28)
    assert SECRET not in line  # C-B4.4
    assert check(app, REFUSED, abci.CheckTxType.RECHECK).code and len(app.held) == 1


def test_a_case_not_held_passes_entry_and_is_refused_at_its_index(tmp_path):
    app = ra.Recorded(tmp_path / "rig.wal")
    t = tx(request={"action": "harvest", "case": "elsewhere", "params": {"haul": 1.0}})
    assert check(app, t).code == 0 and not app.held  # C-B5.7: read at the index
    assert fa.FisheryApp().check_tx(abci.RequestCheckTx(tx=t)).code == 0  # G-R1, fixed by WP33-U7


def test_the_proposal_carries_each_record_first_once_and_in_turn(tmp_path):
    app = ra.Recorded(tmp_path / "rig.wal")
    check(app, REFUSED)
    request, wake = tx(request={"action": "open_season"}), tx(wake=1)
    txs = proposal(app, [wake, request])
    assert [ra.kind(t) for t in txs] == ["refusal", "wake", None] and accepted(app, txs)
    assert not accepted(app, [txs[2], txs[0]])  # a record after a request
    forged = tx(refusal={**json.loads(txs[0])["refusal"], "kinds": ["undeclared action"]})
    assert not accepted(app, [forged, request])  # a record the rig does not hold
    app.finalize_block(abci.RequestFinalizeBlock(txs=txs))
    assert app.last == 1 and not accepted(app, txs)  # recorded once
    assert [ra.kind(t) for t in proposal(app, [request])] == [None]


def test_the_chain_check_names_an_altered_record(tmp_path):
    records = [{"r": 1, "kinds": ["malformed draft"]}, {"r": 2, "kinds": ["undeclared action"]}]
    entries = ra.chain(records)
    assert ra.check(entries) is None
    entries[0]["record"]["kinds"] = ["altered"]
    assert ra.check(entries) == 0


def commit(home, t):
    r = compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{t.hex()}")
    assert r["check_tx"]["code"] == r["tx_result"]["code"] == 0, r
    return int(r["height"])


def waker(home):
    """The custodian's wake (``../time.md``): a wake item sent over the RPC, off the server's thread."""

    def wake(r):
        path = f"broadcast_tx_async?tx=0x{tx(wake=r).hex()}"
        threading.Thread(target=compare.rpc, args=(home.rpc, path), daemon=True).start()

    return wake


def until(holds, seconds=15):
    deadline = time.monotonic() + seconds
    while not holds():
        assert time.monotonic() < deadline, "not met in time"
        time.sleep(0.2)


def height(home):
    return int(compare.rpc(home.rpc, "status")["sync_info"]["latest_block_height"])


def answering(home):
    """Whether the node's RPC answers. After a restart the handshake replays the stored blocks to the
    application before the RPC opens, so the replay can be done while the RPC still refuses."""
    try:
        return height(home) >= 0
    except (OSError, RuntimeError):
        return False


def carried(home, heights):
    blocks = [compare.rpc(home.rpc, f"block?height={h}")["block"] for h in heights]
    return [base64.b64decode(t) for b in blocks for t in b["data"]["txs"] or []]


@needs_node
def test_a_replay_of_the_blocks_alone_rebuilds_the_head(tmp_path):
    with configure.node_home(compare.BINARY) as home:
        first = ra.Recorded(tmp_path / "first.wal", wake=waker(home))
        with compare.started(first, home):
            commit(home, tx(request={"action": "open_season"}))
            r = compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{REFUSED.hex()}")
            assert (r["code"], json.loads(r["log"])["kinds"]) == (
                fa.ENTRY["malformed draft"],
                ["malformed draft"],
            )
            until(lambda: first.last == 1)  # the wake's block carried the record
            last = commit(home, tx(request={"action": "harvest", "params": {"haul": 1.0}}))
            txs = carried(home, range(1, last + 1))
        again = ra.Recorded(tmp_path / "again.wal")  # a fresh application and no file: the blocks
        with compare.started(again, home, ready=lambda: (again.seq, again.last) == (first.seq, 1)):
            pass
    records = [json.loads(t)["refusal"] for t in txs if ra.kind(t) == "refusal"]
    assert REFUSED not in txs and not any(SECRET.encode() in t for t in txs)
    assert len(records) == 1 and first.head != b""
    assert again.head == first.head and again.app_hash() == first.app_hash()
    assert ra.chain(records) == first.entries == again.entries and ra.check(first.entries) is None


@needs_node
def test_a_restart_before_any_block_keeps_the_refusal_in_the_rigs_file(tmp_path):
    wal = tmp_path / "rig.wal"
    with configure.node_home(compare.BINARY) as home:
        first = ra.Recorded(wal)  # no wake: the timer is down
        with compare.started(first, home):
            at = commit(home, tx(request={"action": "open_season"}))
            until(lambda: height(home) > at)  # the empty block that carries its app hash
            assert compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{REFUSED.hex()}")["code"]
            time.sleep(2.5)  # a window of two rounds: nothing is pooled, so no block carries it
            kinds = [ra.kind(t) for t in carried(home, range(1, height(home) + 1))]
            assert first.last == 0 and "refusal" not in kinds and 1 in first.held
        again = ra.Recorded(wal)  # a fresh application over the same file
        ready = lambda: again.seq == first.seq and answering(home)
        with compare.started(again, home, ready=ready):
            at = commit(home, tx(request={"action": "harvest", "params": {"haul": 1.0}}))
            txs = carried(home, [at])
    assert [ra.kind(t) for t in txs] == ["refusal", None]  # the record first, then the request
    assert again.last == 1 and again.head == bytes.fromhex(ra.chain([first.held[1]])[-1]["hash"])
