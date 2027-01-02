"""The fishery's application, called as the node calls it, without the node (D-3; default 5)."""

import dataclasses
import json

import compare
from app import fishery_app as fa
from contract_examples import fishery
from contract_examples.fishery import Run
from functional import base as ex
from tendermint.abci import types_pb2 as abci


def tx(**field):
    return json.dumps(field).encode()


def harvest(haul, identity=None):
    return tx(request={"action": "harvest", "params": {"haul": haul}, "identity": identity})


def test_check_tx_refuses_what_intake_refuses_naming_check_kind_and_names_and_one_of_no_form():
    app = fa.FisheryApp()
    bad = app.check_tx(abci.RequestCheckTx(tx=harvest(-1.0)))
    assert (bad.code, bad.codespace) == (fa.ENTRY["malformed draft"], fa.CHECK)  # F-15, C-B5.6
    assert json.loads(bad.log) == {
        "check": "intake",
        "kinds": ["malformed draft"],
        "names": ["harvest"],
    }
    assert app.check_tx(abci.RequestCheckTx(tx=b"not json")).code == 1
    assert app.check_tx(abci.RequestCheckTx(tx=tx(receipt={"key": "h1", "says": "no"}))).code == 1
    assert app.check_tx(abci.RequestCheckTx(tx=harvest(4.0))).code == 0


def test_a_request_on_a_case_not_held_passes_entry_and_is_refused_at_its_index():
    app, request = fa.FisheryApp(), {"action": "harvest", "case": "reef", "params": {"haul": 1.0}}
    assert app.check_tx(abci.RequestCheckTx(tx=tx(request=request))).code == 0  # C-B5.29
    got = json.loads(_finalized(app, [tx(request=request)]).tx_results[0].data)
    run = Run()
    run.x, v = run.ev.resolve(run.x, fa.inputs(fa.draft(request), [], {}, False))
    base = json.loads(json.dumps(fa.outcome(v)))
    assert got == {"seq": 0, "outcome": base}  # as spec/ resolves it
    assert got["outcome"][:2] == ["refused", [[["case not held"], ["harvest"]]]]  # C-B5.7
    after = json.loads(_finalized(app, [tx(request={"action": "open_season"})]).tx_results[0].data)
    assert (after["seq"], after["outcome"][3]) == (1, got["outcome"][3] + 1)  # its index is kept


def test_prepare_proposal_closes_the_batch_at_its_first_request_in_the_mempool_order():
    app, receipt = fa.FisheryApp(), tx(receipt={"key": "h1", "says": "done"})
    txs = [receipt, harvest(1.0), receipt, harvest(2.0)]
    made = app.prepare_proposal(abci.RequestPrepareProposal(txs=txs, max_tx_bytes=10**6))
    assert list(made.txs) == txs[:2]
    status = abci.ResponseProcessProposal
    assert app.process_proposal(abci.RequestProcessProposal(txs=txs[:2])).status == status.ACCEPT
    assert app.process_proposal(abci.RequestProcessProposal(txs=txs)).status == status.REJECT


def test_a_count_rule_closes_the_batch_at_its_count_of_items_in_the_mempool_order():
    app, receipt = fa.FisheryApp(close_at=3), tx(receipt={"key": "h1", "says": "done"})
    txs = [receipt, harvest(1.0), harvest(2.0), harvest(3.0)]
    made = app.prepare_proposal(abci.RequestPrepareProposal(txs=txs, max_tx_bytes=10**6))
    assert list(made.txs) == txs[:3]
    status = abci.ResponseProcessProposal
    assert app.process_proposal(abci.RequestProcessProposal(txs=txs[:3])).status == status.ACCEPT
    assert app.process_proposal(abci.RequestProcessProposal(txs=txs)).status == status.REJECT


def _finalized(app, txs):
    out = app.finalize_block(abci.RequestFinalizeBlock(txs=txs))
    assert len(out.tx_results) == len(txs)
    return out


def test_finalize_block_resolves_the_fixed_sequence_as_the_base_does_one_block_a_transaction():
    runs = []
    for _ in range(2):
        app, rows, hashes = fa.FisheryApp(), [], []
        for _, txs in compare.calls():
            for t in txs:
                out = _finalized(app, [t])
                hashes.append(out.app_hash)
            rows.append(json.loads(out.tx_results[0].data)["outcome"])
        runs.append((rows, hashes))
    assert runs[0][0] == compare.on_base()
    assert runs[0][1] == runs[1][1]  # the same state gives the same hash
    assert len(set(runs[0][1])) == len(runs[0][1])  # every block changes the state


def test_signals_take_sequence_indices_and_the_emulated_worlds_inputs_none():
    app = fa.FisheryApp()
    out = _finalized(app, [tx(request={"action": "open_season"})])
    assert "actuation" in {e.type for e in out.tx_results[0].events}
    out = _finalized(app, [tx(regrowth=True), tx(unreachable=True), harvest(1.0, "h1")])
    assert json.loads(out.tx_results[2].data)["seq"] == 1
    # a queued move: spec/ raises its actuation event only once the move is applied
    assert "actuation" not in {e.type for e in out.tx_results[2].events}
    out = _finalized(app, [tx(receipt={"key": "h1", "says": "done"}), harvest(1.0)])
    assert [json.loads(r.data)["seq"] for r in out.tx_results] == [2, 3]


GAUGES, MARK = fishery.gauges, ex.UnknownFact("an unknown fact: the sonar is out")


def unknown_sonar(world):
    """The fishery's gauges with a custom sonar that gives the unknown mark at the stock's token."""
    sonar, *rest = GAUGES(world)
    return [dataclasses.replace(sonar, view=lambda w, k: (MARK, w.record(k)[1])), *rest]


def test_a_harvest_read_as_the_unknown_mark_resolves_as_the_base_resolves_it(monkeypatch):
    monkeypatch.setattr(fishery, "gauges", unknown_sonar)  # WP37-H3: a TypeError before
    app, run, got, base = fa.FisheryApp(), Run(), [], []
    for t in [tx(request={"action": "open_season"}), harvest(4.0)]:
        got.append(json.loads(_finalized(app, [t]).tx_results[0].data)["outcome"])
        run.x, v = run.ev.resolve(run.x, fa.inputs(fa.draft(json.loads(t)["request"]), [], {}, 0))
        base.append(json.loads(json.dumps(fa.outcome(v))))
    assert got == base  # as spec/ resolves it, compared as compare.py compares
    assert got[1][:2] == ["refused", [[["cannot be determined"], ["stock_sighted"]]]]
    assert got[1][4] == {"unknown": MARK.reason}
    assert compare.cells(got[1]).split()[-1] == "unknown"
