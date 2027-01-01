"""C7g's check: C5's application judged, and its set pruned, on the clock item's instant."""

import json
from types import SimpleNamespace

import c5
import carrier
import drive
from sequences import harbour
from tendermint.abci import types_pb2 as abci
from test_c7f import at


def test_c5_rejects_passes_over_and_prunes_on_the_clock_items_instant(monkeypatch):
    game, steps = drive.load("harbour.cases")
    request, t, ok, got = json.loads(c5.calls(game, steps)[0][0][1][-1])["request"], 1e9, [], []
    monkeypatch.setattr(carrier, "time", SimpleNamespace(time_ns=lambda: round(t * 1e9)))
    monkeypatch.setattr(carrier, "WINDOW", 10**8)  # a 0.1 s window; every header's time is 0
    app = c5.C5App(game, clock=True, oracle=harbour.Oracle(), source=lambda: t)
    p = abci.ResponseProcessProposal
    for k in range(13):  # the first clock item past its request's instant, then twelve 0.05 s apart
        txs = [json.dumps({"request": carrier.tagged_as(carrier.KEY, request)}).encode()]
        t += 0.2 if k == 0 else 0.05
        txs = app.prepare_proposal(at("PrepareProposal", txs, 0)).txs
        ok.append(app.process_proposal(at("ProcessProposal", txs, 0)).status)
        done = app.finalize_block(at("FinalizeBlock", txs, 0)).tx_results
        got.append(([(r.code, r.log) for r in done], len(app.seen)))
    assert ok == [p.REJECT] + [p.ACCEPT] * 12 and got[0] == ([(0, ""), (5, "expired")], 0)
    assert max(size for _, size in got) <= 3 and app.seq == 12
