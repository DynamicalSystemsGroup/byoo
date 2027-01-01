"""The engine's operating profile on the game through the real node (WP33-U5; R-5 to R-8, F-2).

PC1's four points and F-2's fifth, each sent through v0.38.17 to the fishery's application (U4's),
the node started and stopped by its own PID (``compare.serving``).
"""

import base64
import json
import time

import compare
import pytest
from app import fishery_app as fa
from tendermint.abci import types_pb2 as abci

pytestmark = pytest.mark.skipif(
    not compare.BINARY.is_file(),
    reason="the pinned CometBFT binary is not fetched: run node/fetch.py (run.sh does) first",
)
IDLE = 4.0  # seconds with no traffic, four times the default timeout_commit of 1 s


def tx(**field):
    return json.dumps(field).encode()


def harvest(haul, identity):
    return tx(request={"action": "harvest", "params": {"haul": haul}, "identity": identity})


def height(home):
    return int(compare.rpc(home.rpc, "status")["sync_info"]["latest_block_height"])


def block_txs(home, at):
    return compare.rpc(home.rpc, f"block?height={at}")["block"]["data"]["txs"] or []


def sent(home, txs):
    """Broadcast each transaction without waiting; return each one's result once all are committed."""
    hashes = []
    for t in txs:
        r = compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{t.hex()}")
        assert r["code"] == 0, r["log"]
        hashes.append(r["hash"])
    out, deadline = {}, time.monotonic() + 60
    while len(out) < len(hashes):
        assert time.monotonic() < deadline, f"{len(out)} of {len(hashes)} committed in 60 s"
        for h in set(hashes) - set(out):
            try:
                out[h] = compare.rpc(home.rpc, f"tx?hash=0x{h}")
            except RuntimeError:  # not committed yet
                pass
        time.sleep(0.2)
    return [out[h] for h in hashes]


def place(result):
    return int(result["height"]), int(result["index"])


@pytest.fixture(scope="module")
def game():
    app = fa.FisheryApp()
    with compare.serving(app) as home:
        yield home, app


@pytest.fixture(scope="module")
def counted():
    app = fa.FisheryApp(close_at=3)
    with compare.serving(app) as home:
        yield home, app


def test_r5_no_gas_a_large_and_a_small_transaction_neither_refused_nor_reordered(game):
    home, app = game
    large = tx(receipt={"key": "k" * 50_000, "says": "done"})
    small = harvest(1.0, "g1")
    results = sent(home, [large, small])
    for r in results:
        assert r["tx_result"]["code"] == 0
        assert int(r["tx_result"].get("gas_wanted", 0)) == 0
        assert int(r["tx_result"].get("gas_used", 0)) == 0
    assert place(results[0]) < place(results[1])  # the large first, as sent
    assert app.check_tx(abci.RequestCheckTx(tx=large)).gas_wanted == 0
    genesis = compare.rpc(home.rpc, "genesis")["genesis"]
    assert genesis["consensus_params"]["block"]["max_gas"] == "-1"


def test_r6_each_request_its_own_block_and_no_block_while_idle_but_the_proof_block(game):
    home, _ = game
    results = sent(home, [harvest(1.0, f"b{k}") for k in range(3)])
    heights = [place(r)[0] for r in results]
    assert heights == sorted(set(heights))  # the null: a block per request, in order
    for at in heights:
        kinds = [fa.decode(base64.b64decode(t))[0] for t in block_txs(home, at)]
        assert kinds.count("request") == 1 and kinds[-1] == "request"
    time.sleep(IDLE)
    # The last request changed the app hash, so one empty block follows to carry it
    # (needProofBlock, consensus/state.go at v0.38.17); the empty block changes no state, so none after.
    assert height(home) == heights[-1] + 1
    time.sleep(IDLE)
    assert height(home) == heights[-1] + 1


def test_r7_one_validator(game):
    home, _ = game
    assert compare.rpc(home.rpc, "validators")["total"] == "1"
    assert len(compare.rpc(home.rpc, "genesis")["genesis"]["validators"]) == 1


def test_r8_under_a_count_rule_block_order_is_submission_order(counted):
    home, _ = counted
    assert "priority" not in abci.ResponseCheckTx.DESCRIPTOR.fields_by_name  # v0.38 removed it
    txs = [harvest(1.0, f"o{k}") for k in range(9)]
    results = sent(home, txs)
    assert [place(r) for r in results] == sorted(place(r) for r in results)
    sizes = [len(block_txs(home, at)) for at in sorted({place(r)[0] for r in results})]
    assert max(sizes) <= 3 and max(sizes) > 1, sizes  # the count closes at 3, and it did batch


def test_f2_a_byte_identical_repeat_reaches_the_application(game):
    home, _ = game
    t = harvest(1.0, "f1")
    first, again = (compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{t.hex()}") for _ in "12")
    assert again["check_tx"]["code"] == again["tx_result"]["code"] == 0
    assert int(again["height"]) > int(first["height"])
    seqs = [json.loads(base64.b64decode(r["tx_result"]["data"]))["seq"] for r in (first, again)]
    assert seqs[1] > seqs[0]
