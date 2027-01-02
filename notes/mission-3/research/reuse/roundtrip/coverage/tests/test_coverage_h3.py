"""WP37-H3: a reading given as the unknown mark, carried typed through the coverage driver and C5."""

import dataclasses
import json

import c5
import carrier
import drive
from functional import base as ex
from game_app import GameApp
from sequences import fishery
from support.world import Sensor
from tendermint.abci import types_pb2 as abci

MARK = ex.UnknownFact("an unknown fact: the sonar is out")
STEPS = [("open_season", {}), ("harvest", {"params": {"haul": 4.0}})]


def unknown_sonar(name, world, reads, **how):
    """The kit's sensor, but a custom sonar that gives the unknown mark at the stock's token."""
    made = Sensor(name, world, reads, **how)
    mark = dataclasses.replace(made, view=lambda w, k: (MARK, w.record(k)[1]))
    return mark if name == "sonar" else made


def test_the_game_application_carries_the_mark_typed_as_the_base_does(monkeypatch):
    monkeypatch.setattr(fishery, "Sensor", unknown_sonar)
    game, _ = drive.load("fishery.fixed")
    app, rows = GameApp(game), []
    for _, txs in drive.calls(game, STEPS):
        for tx in txs:
            (result,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
        rows.append(json.loads(result.data)["outcome"])
    assert rows == drive.on_base(game, STEPS)
    assert rows[1][0] == "refused" and rows[1][4] == {"unknown": MARK.reason}
    assert drive.cells(rows[1]).split()[-1] == "unknown"


def test_c5_carries_the_mark_typed_as_the_base_does(monkeypatch):
    monkeypatch.setattr(fishery, "Sensor", unknown_sonar)
    game, _ = drive.load("fishery.fixed")
    txs = [txs for group in c5.calls(game, STEPS) for _, txs in group]
    rows = [o for o, *_ in carrier.in_process(c5.C5App(game), txs)]
    assert rows == c5.on_base(game, STEPS)
    assert rows[1][4] == {"unknown": MARK.reason}
