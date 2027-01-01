"""C7f's checks: an item past its instant, judged in the proposal path (``profile.md`` 2.5, trigger 1)."""

import json

import c5
import c6
import carrier
import drive
from sequences import harbour
from tendermint.abci import types_pb2 as abci


def at(kind, txs, ns):
    """An ABCI request of ``kind`` holding ``txs``, its header's instant ``ns``."""
    more = {"max_tx_bytes": 1 << 20} if kind == "PrepareProposal" else {}
    request = getattr(abci, f"Request{kind}")(txs=txs, **more)
    request.time.FromNanoseconds(ns)
    return request


def test_a_block_past_an_instant_is_rejected_left_out_and_passed_over_on_the_carrier_and_c5():
    game, steps = drive.load("gating.index")
    plan, app = c6.calls(game, steps), carrier.Carrier(game)
    txs = [plan[6][1][-1], plan[0][1][-1]]  # entry's record of line 6, then cy's request
    h_game, h_steps = drive.load("harbour.cases")
    opened = c5.calls(h_game, h_steps)[0][0][1][-1]  # open_season's request, from the pool
    past = max(json.loads(t).popitem()[1]["until"] for t in [*txs, opened]) + 1
    status = [app.process_proposal(at("ProcessProposal", txs, t)).status for t in (0, past)]
    assert status == [abci.ResponseProcessProposal.ACCEPT, abci.ResponseProcessProposal.REJECT]
    assert list(app.prepare_proposal(at("PrepareProposal", txs, past)).txs) == []
    done = app.finalize_block(at("FinalizeBlock", txs, past)).tx_results
    assert ([(r.code, r.log) for r in done], app.seq, app.seen) == ([(5, "expired")] * 2, 0, {})
    clock = {"source": lambda: past / 1e9 + 1}  # the clock item's instant past too (WP35-C7h)
    apps = [c5.C5App(h_game, clock=c, oracle=harbour.Oracle(), **clock) for c in (False, True)]
    assert not any(a.prepare_proposal(at("PrepareProposal", [opened], past)).txs for a in apps)
