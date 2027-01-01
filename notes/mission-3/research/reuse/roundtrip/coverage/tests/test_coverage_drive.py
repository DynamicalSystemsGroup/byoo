"""The coverage driver's own checks (WP35-C1): the fishery's fixed sequence, the game application, R-1."""

import copy
import dataclasses
import json

import compare
import drive
import pytest
from app import fishery_app as fa
from game_app import GameApp
from tendermint.abci import types_pb2 as abci

OFF_BAY = [("harvest", {"params": {"haul": 1.0}, "outside": {"stock": 9.0}})]


def test_a_named_sequence_loads_its_game_and_calls_and_an_unknown_name_is_refused():
    game, steps = drive.load("fishery.fixed")
    assert game.name == "fishery" and len(drive.calls(game, steps)) == 10
    with pytest.raises(KeyError):
        drive.load("fishery.none")


def test_the_fishery_sequence_reproduces_wp33s_labels_and_base_column():
    game, steps = drive.load("fishery.fixed")
    assert [label for label, _ in drive.calls(game, steps)] == [l for l, _ in compare.calls()]
    assert drive.on_base(game, steps) == compare.on_base()


def test_each_call_is_transactions_of_wp33s_forms_its_request_last_naming_the_case():
    game, steps = drive.load("fishery.fixed")
    for _, txs in drive.calls(game, steps):
        kinds = [fa.decode(tx)[0] for tx in txs]
        assert kinds[-1] == "request" and "request" not in kinds[:-1]
        assert json.loads(txs[-1])["request"]["case"] == game.case


def test_the_game_application_called_as_the_node_calls_it_gives_the_base_column():
    game, steps = drive.load("fishery.fixed")
    app, rows = GameApp(game), []
    assert isinstance(app, fa.FisheryApp)
    for _, txs in drive.calls(game, steps):
        for tx in txs:
            assert app.check_tx(abci.RequestCheckTx(tx=tx)).code == 0
            (result,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
        rows.append(json.loads(result.data)["outcome"])
    assert rows == drive.on_base(game, steps)


def test_r1_altering_one_expected_outcome_makes_that_line_and_only_it_differ():
    game, steps = drive.load("fishery.fixed")
    labels, base = [label for label, _ in drive.calls(game, steps)], drive.on_base(game, steps)
    node = [(row, k + 2, k) for k, row in enumerate(copy.deepcopy(base))]
    lines, status = drive.report(labels, base, node)
    assert status == 0 and all("| same" in line for line in lines[2:-2])
    assert lines[-1] == "10 calls, 0 differ"
    node[4][0][2] = "applied"  # the stale harvest's move state, altered
    lines, status = drive.report(labels, base, node)
    assert [k for k, line in enumerate(lines[2:-2]) if "DIFFERS" in line] == [4]
    assert (status, lines[-1]) == (1, "10 calls, 1 differ")


def test_a_game_reading_of_facts_is_printed_in_the_gauges_column():
    o = ["admitted", [], "applied", 3, "open"]
    assert drive.cells(o).endswith("  open") and drive.cells([*o[:4], 52.0]).endswith(" 52.00")


def test_a_game_off_the_bay_is_resolved_on_its_own_case_not_wp33s():
    game = dataclasses.replace(drive.load("fishery.fixed")[0], case="cove")
    app, (_, txs) = GameApp(game), drive.calls(game, [("receipt", ("h1", "done")), *OFF_BAY])[0]
    for tx in txs:
        app.finalize_block(abci.RequestFinalizeBlock(txs=[tx]))
    (receipt,), shock = app.given["receipt input"]["receipts"], app.given["disturbance input"]
    assert app.given["request"]["draft"].case == receipt.case == game.case != fa.CASE
    assert set(shock["disturbance"].change) == {("cove", "stock")}
