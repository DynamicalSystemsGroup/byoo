"""WP32's gaps through the real node (WP33-U5; R-9): P-4, L-6 and L-7 (N-3 is a finding, F-8).

Each runs v0.38.17 with an application at its ``proxy_app``, started and stopped by its own PID.
"""

import base64
import hashlib
import json
import time

import compare
import pytest
from app import fishery_app as fa
from app import readings
from node import configure
from test_profile import harvest, sent, tx

pytestmark = pytest.mark.skipif(
    not compare.BINARY.is_file(),
    reason="the pinned CometBFT binary is not fetched: run node/fetch.py (run.sh does) first",
)


def commit(home, t):
    r = compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{t.hex()}")
    assert r["check_tx"]["code"] == r["tx_result"]["code"] == 0, r
    return r


def reading(sensor, variable, value):
    return tx(reading={"sensor": sensor, "variable": variable, "value": value})


def test_p4_readings_enter_apart_and_combine_only_by_a_declared_fusion():
    app = readings.ReadingsApp({"stock": readings.Fusion("stock", ("sonar", "trawl"))})
    with compare.serving(app) as home:
        sent(home, [reading("sonar", "stock", 30.0), reading("trawl", "stock", 34.0)])
        sent(home, [reading("sonar", "depth", 8.0), reading("lead", "depth", 9.0)])
        held, facts = dict(app.readings), dict(app.facts)
        sent(home, [reading("sonar", "stock", 40.0)])
    assert held == {
        ("stock", "sonar"): (30.0, 0),
        ("stock", "trawl"): (34.0, 1),
        ("depth", "sonar"): (8.0, 2),
        ("depth", "lead"): (9.0, 3),
    }  # both kept, each with its source and its index
    assert facts == {"stock": 32.0}  # depth declares no fusion: no fact from its two readings
    assert app.readings[("stock", "sonar")] == (40.0, 4)  # a reading replaces its own sensor's only
    assert app.readings[("stock", "trawl")] == (34.0, 1)
    assert app.facts == {"stock": 37.0}


class Chained(fa.FisheryApp):
    """Links each refusal at entry into the chain of no case (C-B3.8, C-B5.29), as the base would. The
    head is the application's memory, outside the state the app hash covers: CheckTx may not change
    that state, which every replay of the blocks must rebuild alike."""

    head = b""

    def check_tx(self, request):
        out = super().check_tx(request)
        if out.code:
            self.head = hashlib.sha256(self.head + request.tx).digest()
        return out


def test_l6_a_refusal_at_entry_is_in_no_block_and_its_link_is_lost_on_a_replay():
    refused = harvest(-1.0, "r1")
    with configure.node_home(compare.BINARY) as home:
        first = Chained()
        with compare.started(first, home):
            commit(home, tx(request={"action": "open_season"}))
            r = compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{refused.hex()}")
            assert (r["code"], json.loads(r["log"])["kinds"]) == (
                fa.ENTRY["malformed draft"],
                ["malformed draft"],
            )
            last = int(commit(home, harvest(1.0, "r2"))["height"])
            blocks = [compare.rpc(home.rpc, f"block?height={h}") for h in range(1, last + 1)]
        assert first.head != Chained.head  # the refusal moved the head of no case
        again = Chained()  # a fresh application: the node replays its stored blocks to it
        with compare.started(again, home, ready=lambda: again.seq == first.seq):
            pass
    carried = [base64.b64decode(t) for b in blocks for t in b["block"]["data"]["txs"] or []]
    assert refused not in carried and len(carried) == 2
    assert again.app_hash() == first.app_hash()  # the indices and the state are rebuilt
    assert again.head == Chained.head  # the refusal's link is not: the loss, F-6


class Timed(fa.FisheryApp):
    """Records, at each FinalizeBlock, the block's time and the wall clock, in seconds."""

    def __init__(self):
        super().__init__()
        self.times = []

    def finalize_block(self, request):
        self.times.append((request.time.ToNanoseconds() / 1e9, time.time()))
        return super().finalize_block(request)


def test_l7_after_an_idle_spell_the_block_time_predates_the_request_it_carries():
    idle, app = 5.0, Timed()
    with compare.serving(app) as home:
        commit(home, harvest(1.0, "t1"))
        time.sleep(idle)
        arrived = time.time()
        at = int(commit(home, harvest(1.0, "t2"))["height"])
        block = compare.rpc(home.rpc, f"block?height={at}")["block"]
    block_time, finalized = app.times[-1]
    assert json.loads(base64.b64decode(block["data"]["txs"][0]))["request"]["identity"] == "t2"
    # BFT time: the block's time is the median of its last commit's vote times, the votes that
    # committed the block before the idle spell (spec/consensus/bft-time.md at v0.38.17)
    assert block_time < arrived - (idle - 2.0)
    assert finalized - block_time > idle - 2.0  # a bound read on block time reads the wait short
