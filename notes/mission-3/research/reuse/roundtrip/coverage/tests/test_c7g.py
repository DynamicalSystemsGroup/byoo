"""C7g's and C7h's checks: C5's application judged, and its set pruned, on the clock item's
instant; a held record tagged again."""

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
        txs = [json.dumps({"request": carrier.tagged_as(carrier.KEY, "request", request)}).encode()]
        t += 0.2 if k == 0 else 0.05
        txs, mine = app.prepare_proposal(at("PrepareProposal", txs, 0)).txs, txs
        if k == 0:  # left out by the clock item's instant, though live by the header's (WP35-C7h)
            assert list(txs) == []
            txs = [json.dumps({"clock": {"at": t, "answers": {}}}).encode(), *mine]
        ok.append(app.process_proposal(at("ProcessProposal", txs, 0)).status)
        done = app.finalize_block(at("FinalizeBlock", txs, 0)).tx_results
        got.append(([(r.code, r.log) for r in done], len(app.seen)))
    assert ok == [p.REJECT] + [p.ACCEPT] * 12 and got[0] == ([(0, ""), (5, "expired")], 0)
    assert max(size for _, size in got) <= 2 and app.seq == 12


def test_a_held_record_past_its_instant_is_carried_accepted_and_linked_once(monkeypatch):
    game, t, ok = drive.load("harbour.cases")[0], 1e9, []
    monkeypatch.setattr(carrier, "time", SimpleNamespace(time_ns=lambda: round(t * 1e9)))
    app = c5.C5App(game, clock=True, oracle=harbour.Oracle(), source=lambda: t)
    app.held.append(carrier.recorded(app.key, app.wal, "form", ["k"], ["n"]))  # CheckTx's, at t
    wake, header, t = json.dumps({"wake": "x"}).encode(), round(t * 1e9), t + 700  # idle 700 s
    for _ in range(3):  # three rounds at one height, the header's time fixed (the review's probe)
        txs, t = app.prepare_proposal(at("PrepareProposal", [wake], header)).txs, t + 5
        ok.append(app.process_proposal(at("ProcessProposal", txs, header)).status)
    done = app.finalize_block(at("FinalizeBlock", txs, header)).tx_results
    again = c5.C5App(game, clock=True, oracle=harbour.Oracle(), source=lambda: t)  # a restart:
    again.held = [json.loads(line) for line in app.wal.read_text().splitlines()]  # the rig's file
    replay = again.finalize_block(at("FinalizeBlock", txs, header)).tx_results  # height 0 on
    linked = [sum(b'"refusal"' in r.data for r in b) for b in (done, replay)]
    assert ok == [abci.ResponseProcessProposal.ACCEPT] * 3 and linked == [1, 1]
    assert not (app.held or again.held or app.prepare_proposal(at("PrepareProposal", [], 0)).txs)


def test_c5_rejects_a_clock_item_out_of_range_or_malformed():  # O-1 (the review of WP35-C7e)
    app = c5.C5App(drive.load("harbour.cases")[0], clock=True, oracle=harbour.Oracle())
    bad = [{"at": a, "answers": {}} for a in (float("inf"), 1e300, 10**400, "0", None)]
    for v in [*bad, {"at": 5}, {"at": 5, "answers": 3}, 5]:
        txs = [json.dumps({"clock": v}).encode()]
        assert app.process_proposal(at("ProcessProposal", txs, 0)).status == 2  # REJECT
    assert not app._execute({"action": "undeclared"})  # in another proposer's block, no raise
