"""WP35-C3a's checks: route choice and stock gauging, their calls, their sources and the application."""

import json

import drive
import pytest
from app import fishery_app as fa
from contract_examples import route_choice as rc
from contract_examples import stock_gauging as sg
from functional import base as ex
from game_app import GameApp, outcome
from tendermint.abci import types_pb2 as abci

NAMES = ["route_choice.rules", "stock_gauging.readings", "stock_gauging.unrecorded"]


@pytest.mark.parametrize("name", NAMES)
def test_called_as_the_node_calls_it_the_application_gives_the_base_column(name):
    game, steps = drive.load(name)
    app, rows = GameApp(game), []
    for _, txs in drive.calls(game, steps):
        assert [fa.decode(tx)[0] for tx in txs][-1] == "request"
        for tx in txs:
            assert app.check_tx(abci.RequestCheckTx(tx=tx)).code == 0  # entry refuses none here
            (result,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
        rows.append(json.loads(result.data)["outcome"])
    assert rows == drive.on_base(game, steps)


def test_route_choice_decides_and_estimates_each_move_as_the_examples_blocks_do():
    game, steps = drive.load("route_choice.rules")
    routes, base = dict.fromkeys(rc.TRAVELLERS, "r1"), drive.on_base(game, steps)
    for (name, args), row in zip(steps[:5], base, strict=False):
        case, route = args.get("case", "a"), args["params"]["route"]
        verdict, estimate = rc.play(routes, name[-1], case, route, rc.EXACT)
        assert row[0] == {"allowed": "admitted"}.get(verdict.status, "refused")
        assert row[4] == estimate.delta[rc.TRAVELLERS.index(name[-1])]
        routes = {**routes, case: route} if row[0] == "admitted" else routes
    assert [row[0][0] for row in base] == list("aaraar")  # admitted or refused, call by call


def test_stock_gauging_gives_the_examples_outcomes_call_for_call():
    game, steps = drive.load("stock_gauging.readings")
    run, readings, rows = sg.Run(), iter((44.0, 37.0, 31.0)), []
    for name, args in steps:
        if name == "grow":
            run.world.apply(ex.Shock({(sg.CASE, "gauge"): next(readings)}))
        else:
            rows.append(outcome(game, run.do(name, params=args.get("params"))))
    assert rows == drive.on_base(game, steps) and None not in [r[4] for r in rows[2:]]


def test_r1_a_stock_level_altered_in_its_last_digit_makes_that_line_alone_differ():
    game, steps = drive.load("stock_gauging.readings")
    labels, base = [label for label, _ in drive.calls(game, steps)], drive.on_base(game, steps)
    node = [(json.loads(json.dumps(row)), k + 2, k) for k, row in enumerate(base)]
    node[2][0][4] += 1e-12  # the first corrected level, one part in about 10^13
    lines, status = drive.report(labels, base, node)
    assert [k for k, line in enumerate(lines[2:-2]) if "DIFFERS" in line] == [2] and status == 1


def test_r1_a_movers_change_in_cost_altered_makes_that_line_alone_differ():
    game, steps = drive.load("route_choice.rules")
    labels, base = [label for label, _ in drive.calls(game, steps)], drive.on_base(game, steps)
    node = [(json.loads(json.dumps(row)), k + 2, k) for k, row in enumerate(base)]
    node[1][0][4] = -1  # the zero change of move_b, altered to a fall
    lines, status = drive.report(labels, base, node)
    assert [k for k, line in enumerate(lines[2:-2]) if "DIFFERS" in line] == [1] and status == 1
