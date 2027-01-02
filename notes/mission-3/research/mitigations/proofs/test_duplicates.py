"""G-T2 and the held batch through the real node (WP35-M1; F-2, L-5).

The node is CometBFT v0.38.17 on 127.0.0.1, one validator, started and stopped by its own PID
(WP33's ``compare.serving``); WP33's files are imported, not edited.
"""

import duplicates as dp
import pytest
from tendermint.abci import types_pb2 as abci

needs_node = pytest.mark.skipif(
    not dp.compare.BINARY.is_file(),
    reason="the pinned CometBFT binary is not fetched: run node/fetch.py (run.sh does) first",
)


def test_a_nonce_makes_the_bytes_differ_and_the_rules_ignore_it():
    plain = dp.harvest(1.0)
    one, two = dp.nonced(plain), dp.nonced(plain)
    assert len({plain, one, two}) == 3
    drafts = [dp.fa.draft(dp.fa.decode(t)[1]) for t in (plain, one, two)]
    assert drafts[0] == drafts[1] == drafts[2]  # the same draft: the nonce is not read


def test_the_held_count_proposes_nothing_short_of_its_count_and_the_count_at_it():
    app = dp.HeldCount(close_at=3)
    txs = [dp.nonced(dp.harvest(1.0)) for _ in range(4)]
    short = abci.RequestPrepareProposal(txs=txs[:2], max_tx_bytes=10**6)
    full = abci.RequestPrepareProposal(txs=txs, max_tx_bytes=10**6)
    assert list(app.prepare_proposal(short).txs) == []
    assert list(app.prepare_proposal(full).txs) == txs[:3]


@needs_node
@pytest.mark.parametrize("nonce", [False, True])
def test_two_identity_less_calls_in_one_held_batch(nonce):
    run = dp.held_batch(nonce)
    assert run.new_checks == 3  # the opening and both calls reached CheckTx
    assert all(code == 0 for code in run.codes)  # and each caller was told it was taken
    moves = [o for o in run.outcomes if o["action"] == "harvest" and o["identity"] is None]
    if nonce:
        assert len(moves) == 2 and moves[0]["n"] != moves[1]["n"]  # two moves (C-B5.26)
    else:
        assert len(moves) == 1  # one move: the mempool dropped the second (G-T2)
        assert run.hashes[1] == run.hashes[2]
    assert run.empty_while_held >= 2  # an empty block each round while the batch is held (L-5)


@needs_node
def test_a_retry_under_a_new_nonce_reaches_the_rules_and_gets_the_first_state():
    first, again = dp.retry()
    assert first["hash"] != again["hash"]
    assert again["seq"] > first["seq"]  # the retry reached the application
    assert again["move"] == first["move"]  # the first move's state, by identity (C-B5.26)
    assert again["world"] == first["world"]  # and nothing actuated: the catch is not counted twice


@needs_node
def test_a_held_batch_makes_an_empty_block_each_round_at_either_wait():
    slow, fast = dp.held_rate("1s"), dp.held_rate("10ms")
    assert 0.5 <= slow <= 1.5  # about one a second at the tag's timeout_commit
    assert fast > 3 * slow  # a round is the wait plus the proposal's time
