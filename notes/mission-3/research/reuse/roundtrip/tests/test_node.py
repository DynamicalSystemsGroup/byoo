"""The node's profile, run with CometBFT's built-in kvstore application (WP33-decisions, 00:29 (3)).

R-3 (localhost only), R-5's configuration (no block gas limit), R-6's idle count and R-7's count of
validators. The profile's tests against the game's application are U5's.
"""

import json
import shutil
import subprocess
import time
import tomllib
import urllib.request

import pytest
from node import configure, fetch

BINARY = fetch.cache_root() / fetch.PIN["tag"] / "cometbft"
pytestmark = pytest.mark.skipif(
    not BINARY.is_file(),
    reason="the pinned CometBFT binary is not fetched: run node/fetch.py (run.sh does) first",
)
LOCAL = "tcp://127.0.0.1:"
IDLE = 4.0  # seconds with no traffic, four times the default timeout_commit of 1 s
# Block 1 is always made at the initial height (needProofBlock, consensus/state.go at v0.38.17).
# kvstore's app hash after an empty block equals the one its InitChain gives (eight zero bytes,
# abci/example/kvstore/kvstore.go), so no proof block follows: idle, the height stays at 1.
IDLE_HEIGHT = 1


def _height(home):
    with urllib.request.urlopen(f"http://127.0.0.1:{home.rpc}/status", timeout=5) as response:
        return int(json.load(response)["result"]["sync_info"]["latest_block_height"])


@pytest.fixture(scope="module")
def node():
    with configure.node_home(BINARY) as home:
        proc = configure.start(BINARY, home)
        try:
            deadline = time.monotonic() + 30
            while True:
                try:
                    if _height(home) >= IDLE_HEIGHT:
                        break
                except OSError:
                    pass
                assert proc.poll() is None, (home.path / "node.log").read_text()[-2000:]
                assert time.monotonic() < deadline, "the node made no block in 30 s"
                time.sleep(0.2)
            yield home, proc
        finally:
            configure.stop(proc)


def test_the_configuration_binds_localhost_and_sets_the_profile(node):
    home, _ = node
    config = tomllib.loads((home.path / "config" / "config.toml").read_text())
    assert config["proxy_app"].startswith(LOCAL)
    assert config["rpc"]["laddr"] == f"{LOCAL}{home.rpc}"
    assert config["p2p"]["laddr"] == f"{LOCAL}{home.p2p}"
    assert config["rpc"]["grpc_laddr"] == config["rpc"]["pprof_laddr"] == ""
    assert config["p2p"]["pex"] is False
    assert config["instrumentation"]["prometheus"] is False
    assert config["consensus"]["create_empty_blocks"] is False
    assert config["mempool"]["type"] == "flood"
    assert config["mempool"]["cache_size"] == 0  # F-2: no transaction refused as a copy


def test_every_network_address_of_the_node_is_localhost(node):
    home, proc = node
    if shutil.which("lsof") is None:
        pytest.skip("lsof is needed to list the node's network addresses")
    out = subprocess.run(
        ["lsof", "-nP", "-a", "-p", str(proc.pid), "-i"],
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    ).stdout
    rows = [line.split() for line in out.splitlines()[1:]]
    assert rows, out
    local = [row[8].split("->")[0] for row in rows]
    assert all(addr.startswith("127.0.0.1:") for addr in local), out
    listening = {row[8] for row in rows if row[-1] == "(LISTEN)"}
    assert {f"127.0.0.1:{home.rpc}", f"127.0.0.1:{home.p2p}"} <= listening, out


def test_genesis_has_one_validator_and_no_block_gas_limit(node):
    home, _ = node
    genesis = json.loads((home.path / "config" / "genesis.json").read_text())
    assert len(genesis["validators"]) == 1
    assert genesis["consensus_params"]["block"]["max_gas"] == "-1"


def test_no_block_is_made_while_idle(node):
    home, _ = node
    time.sleep(2.0)
    before = _height(home)
    time.sleep(IDLE)
    assert before == _height(home) == IDLE_HEIGHT
