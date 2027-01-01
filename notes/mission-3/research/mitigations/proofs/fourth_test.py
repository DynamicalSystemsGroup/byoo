"""The proof of ``../fourth-form.md``, option (a), on WP33's harness (WP35-M6; F-8, N-3).

A fourth-form rule of coefficient 0.5 and scale 2.0 (C-B5.35's own test numbers) binds ``cut``, whose
weighted change is minus the rate ``r``; each cut lowers the gap by ``r`` and multiplies ``r`` by its
factor. A write is applied only by its receipt, a later transaction (W-1). The node tests run the cached
CometBFT v0.38.17 on 127.0.0.1, one validator, each node started and stopped by its own PID
(``compare.started``), and wait on the application's state, never a fixed sleep. Run from the root:

    uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \\
        pytest notes/mission-3/research/mitigations/proofs/fourth_test.py -q
"""

import time

import fourth_app as fo
import pytest
from fourth_app import abci, compare, configure

needs_node = pytest.mark.skipif(
    not compare.BINARY.is_file(),
    reason="the pinned CometBFT binary is not fetched: run WP33's node/fetch.py first",
)


def block(app, *txs):
    app.finalize_block(abci.RequestFinalizeBlock(txs=list(txs)))


def test_the_fourth_form_holds_at_most_minus_the_coefficient_times_the_scale():
    rule = fo.FourthForm(coefficient=0.5, scale=2.0)
    assert [rule.holds(c) for c in (-2.0, -1.0, -0.75, 0.0)] == [True, True, False, False]
    for bad in ({"coefficient": 0.0}, {"scale": -1.0}):
        with pytest.raises(ValueError, match="positive"):
            fo.FourthForm(**{"coefficient": 0.5, "scale": 2.0} | bad)


def test_a_batch_whose_first_move_raises_the_second_change_applies_both():
    app = fo.Fourth(close_at=2)
    block(app, fo.cut("a", 1.5), fo.cut("b", 1.5))
    assert app.states() == {"a": "sent", "b": "waiting"}  # settle first: b waits on a's receipt
    block(app, fo.receipt("a"))
    assert app.states() == {"a": "applied", "b": "sent"}  # judged again: -1.5, within -1.0
    block(app, fo.receipt("b"))
    assert app.states() == {"a": "applied", "b": "applied"} and app.change() == -2.5  # <= -2.0


def test_settle_first_off_sends_both_and_the_change_breaches_the_sum():
    app = fo.Fourth(close_at=2, settle_first=False)
    block(app, fo.cut("a", 0.5), fo.cut("b", 0.5))
    assert app.states() == {"a": "sent", "b": "sent"}  # b judged against the state without a
    block(app, fo.receipt("a"))
    block(app, fo.receipt("b"))
    assert app.change() == -1.5 > -2.0  # outside the claim, as C-B5.35 says with the switch off


def until(holds, seconds=20):
    deadline = time.monotonic() + seconds
    while not holds():
        assert time.monotonic() < deadline, "not met in time"
        time.sleep(0.1)


def send(home, tx):
    r = compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{tx.hex()}")
    assert r["code"] == 0, r


@needs_node
def test_two_moves_each_within_the_bound_are_judged_again_in_block_order_and_replayed():
    with configure.node_home(compare.BINARY) as home:
        first = fo.Fourth(close_at=2)
        with compare.started(first, home):
            send(home, fo.cut("a", 0.5))
            send(home, fo.cut("b", 0.5))
            until(lambda: first.seq == 2)
            assert first.states() == {"a": "sent", "b": "waiting"}
            assert first.heights["a"] == first.heights["b"]  # one batch, in submission order
            send(home, fo.receipt("a"))
            until(lambda: first.seq == 3)
            assert first.states() == {"a": "applied", "b": "stale"}  # -0.5 against a's state
            assert first.change() == -1.0  # at most the one applied move's bound
        again = fo.Fourth(close_at=2)  # a fresh application: the stored blocks alone
        with compare.started(again, home, ready=lambda: again.seq == first.seq):
            pass
    assert again.log == first.log and again.app_hash() == first.app_hash()


@needs_node
@pytest.mark.parametrize("proposed", [False, True])
def test_under_the_null_a_write_not_yet_settled_is_not_in_the_state_the_next_reads(proposed):
    app = fo.Fourth(close_at=None, settle_across=proposed)
    with compare.serving(app) as home:
        send(home, fo.cut("a", 0.5))
        until(lambda: app.seq == 1)
        send(home, fo.cut("b", 0.5))
        until(lambda: app.seq == 2)
        assert app.heights["a"] < app.heights["b"]  # a block each
        send(home, fo.receipt("a"))
        until(lambda: app.seq == 3)
        if app.states()["b"] == "sent":
            send(home, fo.receipt("b"))
            until(lambda: app.seq == 4)
    if proposed:  # settle first under the null (G-N1's option (ii)): b waited, then found stale
        assert app.states() == {"a": "applied", "b": "stale"} and app.change() == -1.0
    else:  # today's text on the engine: b read the state without a, and the sum is breached
        assert app.states() == {"a": "applied", "b": "applied"} and app.change() == -1.5
