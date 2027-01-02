"""WP37-H3: a reading given as the unknown mark, carried typed by the coverage driver, C5 and the listing."""

import dataclasses
import json

import c5
import carrier
import drive
import queries
from functional import base as ex
from game_app import GameApp
from sequences import fishery, review_desk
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


def test_a_listing_carries_the_mark_typed_as_the_base_does(monkeypatch):
    lost = ex.UnknownFact("an unknown fact: the reports are lost")

    def sensor(name, world, reads=None, **how):  # each case's reports read as the mark
        look = lambda w, k: (got := w.record(k)) and (lost if k[1] == "reports" else got[0], got[1])
        return dataclasses.replace(Sensor(name, world, reads, **how), view=look)

    monkeypatch.setattr(review_desk, "Sensor", sensor)
    app = queries.ListingApp(queries.load("review_desk")[0])
    got = json.loads(app.query(abci.RequestQuery(path=queries.PATH, data=b"tok-ed")).value)
    base = queries.shown(queries.listing.evaluate(app.binding, app.fixed, "tok-ed"))
    assert {r[1]: r[6]["reports"] for r in got["rows"] if r[0] == "decide"}["m1"] == {
        "unknown": lost.reason
    }
    assert [r for r in got["rows"] if r[0] != "a_y"] == [r for r in base["rows"] if r[0] != "a_y"]
