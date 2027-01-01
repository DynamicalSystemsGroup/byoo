"""WP35-C3's checks: route choice, stock gauging and the tender against their sources, and the driver
grown for a credential per call and entry's refusals."""

import json

import compare
import drive
import drive_entry
import pytest
from app import fishery_app as fa
from contract_examples import route_choice as rc
from contract_examples import stock_gauging as sg
from contract_examples import tender as td
from functional import base as ex
from game_app import outcome
from tendermint.abci import types_pb2 as abci

NAMES = ["route_choice.rules", "stock_gauging.readings", "stock_gauging.unrecorded"]
NAMES += ["tender.bids", "tender.tie"]


def in_process(game, steps):
    """Each call's line as the node gives it, the application called as the node calls it."""
    app, rows = drive_entry.CredentialApp(game), []
    for _, txs in drive_entry.calls(game, steps):
        for tx in txs:
            if (checked := app.check_tx(abci.RequestCheckTx(tx=tx))).code:
                rows.append(drive_entry.at_entry(checked.log))
                break
            (result,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
        else:
            rows.append(json.loads(result.data)["outcome"])
    return rows


@pytest.mark.parametrize("name", NAMES)
def test_through_the_application_each_line_is_the_base_but_entrys_refusals(name):
    game, steps = drive.load(name)
    for _, txs in drive_entry.calls(game, steps):
        assert [fa.decode(tx)[0] for tx in txs][-1] == "request"
    base, node = drive_entry.on_base(game, steps), in_process(game, steps)
    entry = [k for k, row in enumerate(node) if row[3] is None]
    assert [k for k, (b, n) in enumerate(zip(base, node, strict=True)) if b != n] == entry
    kinds = [(base[k][1][0][0], node[k][1][0][0]) for k in entry]
    assert all(b == n and set(n) <= set(fa.ENTRY) for b, n in kinds)
    assert entry == [] or entry[-1] == len(node) - 1  # entry's refusals come last


def test_route_choice_decides_and_estimates_each_move_as_the_examples_blocks_do():
    game, steps = drive.load("route_choice.rules")
    routes = dict.fromkeys(rc.TRAVELLERS, "r1")
    for (name, args), row in zip(steps[:5], drive.on_base(game, steps), strict=False):
        case, route = args.get("case", "a"), args["params"]["route"]
        verdict, estimate = rc.play(routes, name[-1], case, route, rc.EXACT)
        assert row[0] == {"allowed": "admitted"}.get(verdict.status, "refused")
        assert row[4] == estimate.delta[rc.TRAVELLERS.index(name[-1])]
        routes = {**routes, case: route} if row[0] == "admitted" else routes


def test_stock_gauging_gives_the_examples_outcomes_call_for_call():
    game, steps = drive.load("stock_gauging.readings")
    run, readings, rows = sg.Run(), iter((44.0, 37.0, 31.0)), []
    for name, args in steps:
        if name == "grow":
            run.world.apply(ex.Shock({(sg.CASE, "gauge"): next(readings)}))
        else:
            rows.append(outcome(game, run.do(name, params=args.get("params"))))
    assert rows == drive.on_base(game, steps) and None not in [r[4] for r in rows[2:14]]


def test_the_tender_writes_the_examples_ledger_entry_for_entry():
    game, steps = drive.load("tender.tie")
    run = game.run()
    for name, args in steps:
        run.x, _ = run.ev.resolve(run.x, drive_entry.given(game, name, args, []))
    moves = [td.CALL, td.bid("bo", 4), td.bid("ana", 4), td.CLOSE, td.AWARD]
    assert [z.env.hash for z in run.ledger] == [z.env.hash for z in td.play(moves)[0].ledger]


def test_a_request_refused_at_entry_is_a_line_with_no_index_and_the_credential_rides(monkeypatch):
    refused = {"check_tx": {"code": 2, "log": "malformed draft"}}
    monkeypatch.setattr(compare, "rpc", lambda port, path: refused)
    row = (["refused", [[["malformed draft"], []]], None, None, None], "-", "-")
    assert drive_entry.on_node(0, [[json.dumps({"request": {"action": "x"}}).encode()]]) == [row]
    label, txs = drive_entry.calls(*drive.load("tender.tie"))[0]
    assert label.endswith("tok-cy") and json.loads(txs[-1])["request"]["credential"] == "tok-cy"
