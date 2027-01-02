"""The proof of ``../credentials.md`` on WP33's harness (WP35-M7a; G-R2).

Entry identifies the caller beside the node and drops the credential; the transaction it submits holds
the verified actor, the roles and intake's tag, and the node refuses any request intake did not tag.
One test shows the gap on WP33's own path: a credential sent in the request lands in the block and
in the node's files. Every value here is synthetic. The node tests run the cached CometBFT v0.38.17 on
127.0.0.1, each node started and stopped by its own PID (``compare.started``), and wait on the node's
state, never on a clock. Run from the repository's root:

    uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \\
        pytest notes/mission-3/research/mitigations/proofs/credentials_test.py -q
"""

import base64
import json
import secrets

import credentials_app as ca
import pytest
from credentials_app import abci, compare, configure, fa

SYNTHETIC = "synthetic-credential-m7a-0001"  # a test value, verified by the stand-in below alone
OTHER = "synthetic-credential-m7a-0002"
MAPPING = {"fisheries": "warden"}  # claim name to the game's role (C-B4.5)
needs_node = pytest.mark.skipif(
    not compare.BINARY.is_file(),
    reason="the pinned CometBFT binary is not fetched: run WP33's node/fetch.py first",
)


def authority():
    return ca.Authority(
        {
            SYNTHETIC: {"issuer": "https://id.test", "subject": "w1", "claims": ["fisheries", "x"]},
            OTHER: {"issuer": "https://other.test", "subject": "w1", "claims": ["fisheries"]},
        }
    )


def intake(key):
    return ca.Intake(authority(), MAPPING, key)


def call(action, credential=SYNTHETIC, **params):
    return {"action": action, "params": params, "credential": credential}


def check(app, t):
    return app.check_tx(abci.RequestCheckTx(tx=t, type=abci.CheckTxType.NEW))


def accepted(app, txs):
    status = app.process_proposal(abci.RequestProcessProposal(txs=txs)).status
    return status == abci.ResponseProcessProposal.ACCEPT


def test_entry_drops_the_credential_and_carries_the_actor_and_roles():
    key = secrets.token_bytes(32)
    t, refusal = intake(key).enter(call("open_season"))
    request = json.loads(t)["request"]
    assert refusal is None and SYNTHETIC.encode() not in t and "credential" not in request
    assert (request["actor"], request["roles"]) == ("https://id.test#w1", ["warden"])  # x ignored
    assert ca.attested(key, request)
    other = json.loads(intake(key).enter(call("open_season", OTHER))[0])["request"]
    assert other["actor"] != request["actor"]  # one subject, two issuers: two actors (C-B4.3)


def test_entry_refuses_with_each_type_and_submits_nothing():
    gate = intake(secrets.token_bytes(32))
    assert gate.enter(call("open_season", "synthetic-unknown")) == (None, "credential not verified")
    gate.authority.reachable = False
    assert gate.enter(call("open_season")) == (None, "authority unreachable")  # C-B4.2


def test_the_node_refuses_a_request_intake_did_not_tag():
    key = secrets.token_bytes(32)
    app, good = ca.Verified(key), intake(key).enter(call("open_season"))[0]
    request = json.loads(good)["request"]
    plain = json.dumps({"request": {**call("open_season"), "params": {}}}).encode()  # WP33's form
    forged = json.dumps({"request": {**request, "actor": "https://id.test#w2"}}).encode()
    widened = json.dumps({"request": {**request, "roles": ["warden", "chief"]}}).encode()
    assert check(app, good).code == 0
    for t in (plain, forged, widened):
        assert (check(app, t).code, check(app, t).log) == (ca.UNTAGGED, "not from intake")
    assert accepted(app, [good]) and not accepted(app, [forged])
    assert check(ca.Verified(None), good).code == ca.UNTAGGED  # no key, no entry


def test_resolution_reads_the_carried_actor_and_a_replay_needs_no_key():
    key = secrets.token_bytes(32)
    gate, first, again = intake(key), ca.Verified(key), ca.Verified(None)
    txs = [gate.enter(call(a, **p))[0] for a, p in [("open_season", {}), ("harvest", {"haul": 1})]]
    for app in (first, again):
        for t in txs:
            app.finalize_block(abci.RequestFinalizeBlock(txs=[t]))
    assert first.identified == again.identified == ["https://id.test#w1"] * 2
    assert again.app_hash() == first.app_hash() and first.seq == 2


def commit(home, t):
    r = compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{t.hex()}")
    assert r["check_tx"]["code"] == r["tx_result"]["code"] == 0, r
    return int(r["height"])


def carried(home, last):
    blocks = [compare.rpc(home.rpc, f"block?height={h}")["block"] for h in range(1, last + 1)]
    return [base64.b64decode(t) for b in blocks for t in b["data"]["txs"] or []]


@needs_node
def test_the_gap_wp33s_path_keeps_the_credential_in_the_block_and_the_nodes_files():
    with configure.node_home(compare.BINARY) as home:
        with compare.started(fa.FisheryApp(), home):
            plain = json.dumps({"request": {**call("open_season"), "params": {}}}).encode()
            txs = carried(home, commit(home, plain))
        holding = ca.holding(home.path, SYNTHETIC)
    assert any(SYNTHETIC.encode() in t for t in txs)
    stores = {p.split("/")[1] for p in holding if p.startswith("data/")}
    assert stores >= {"blockstore.db", "cs.wal", "tx_index.db"}, holding


@needs_node
def test_no_block_or_file_of_the_node_holds_the_credential_and_a_replay_rebuilds_the_state():
    key = secrets.token_bytes(32)
    gate, first = intake(key), ca.Verified(key)
    with configure.node_home(compare.BINARY) as home:
        with compare.started(first, home):
            commit(home, gate.enter(call("open_season"))[0])
            t = gate.enter(call("harvest", haul=1.0))[0]
            last = commit(home, t)
            forged = json.dumps({"request": {**json.loads(t)["request"], "actor": "x#y"}})
            r = compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{forged.encode().hex()}")
            assert (r["code"], r["log"]) == (ca.UNTAGGED, "not from intake")
            txs = carried(home, last)
        assert ca.holding(home.path, SYNTHETIC) == []
        again = ca.Verified(None)  # a fresh application: no key, no authority, the blocks alone
        with compare.started(again, home, ready=lambda: again.seq == first.seq):
            pass
        assert ca.holding(home.path, SYNTHETIC) == []
    requests = [json.loads(t)["request"] for t in txs]
    assert [q["actor"] for q in requests] == ["https://id.test#w1"] * 2
    assert again.app_hash() == first.app_hash() and again.identified == first.identified
