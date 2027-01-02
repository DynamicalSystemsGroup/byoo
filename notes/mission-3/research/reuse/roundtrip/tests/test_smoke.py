"""The bindings against the real node: a minimal application commits one block with one transaction (D-3).

The application answers each call with an empty result, as CometBFT v0.38.17's ABCI++ allows: CheckTx
accepts, PrepareProposal passes the transactions through, ProcessProposal accepts, FinalizeBlock gives
one empty result per transaction. The game's application is U4's.
"""

import base64
import json
import time
import tomllib
import urllib.request

import pytest
from bindings import server
from node import configure, fetch
from tendermint.abci import types_pb2 as abci

BINARY = fetch.cache_root() / fetch.PIN["tag"] / "cometbft"
pytestmark = pytest.mark.skipif(
    not BINARY.is_file(),
    reason="the pinned CometBFT binary is not fetched: run node/fetch.py (run.sh does) first",
)
TX = b"smoke-1"


class Minimal(server.Application):
    """Accepts everything and records the calls it answers, in order."""

    def __init__(self):
        self.calls, self.finalized = [], []

    def answer(self, kind, request):
        self.calls.append(kind)
        return super().answer(kind, request)

    def prepare_proposal(self, request):
        return abci.ResponsePrepareProposal(txs=request.txs)

    def process_proposal(self, request):
        return abci.ResponseProcessProposal(status=abci.ResponseProcessProposal.ACCEPT)

    def finalize_block(self, request):
        self.finalized.append(list(request.txs))
        return abci.ResponseFinalizeBlock(tx_results=[abci.ExecTxResult() for _ in request.txs])


def _rpc(home, path):
    with urllib.request.urlopen(f"http://127.0.0.1:{home.rpc}/{path}", timeout=30) as response:
        return json.load(response)["result"]


def test_the_node_commits_one_block_carrying_one_transaction():
    app = Minimal()
    with configure.node_home(BINARY) as home, server.running(app, home.abci):
        config = tomllib.loads((home.path / "config" / "config.toml").read_text())
        assert config["proxy_app"] == configure.proxy_address(home)
        proc = configure.start(BINARY, home, proxy_app=None)
        try:
            deadline = time.monotonic() + 30
            while "commit" not in app.calls:
                assert proc.poll() is None, (home.path / "node.log").read_text()[-2000:]
                assert time.monotonic() < deadline, "the node committed no block in 30 s"
                time.sleep(0.2)
            result = _rpc(home, f"broadcast_tx_commit?tx=0x{TX.hex()}")
            block = _rpc(home, f"block?height={result['height']}")["block"]
        finally:
            configure.stop(proc)
    assert result["check_tx"]["code"] == result["tx_result"]["code"] == 0
    assert block["data"]["txs"] == [base64.b64encode(TX).decode()]
    assert [TX] in app.finalized
    for kind in ("info", "init_chain", "check_tx", "prepare_proposal", "process_proposal"):
        assert kind in app.calls, kind
    after = app.calls[app.calls.index("check_tx") :]
    assert "commit" in after[after.index("finalize_block") :]
