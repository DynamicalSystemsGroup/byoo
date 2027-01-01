"""C8b's checks: a stray receipt logged, the actuation carrying the engine's values (option (a)),
and C8's cursor hold shown apart (WP35-C8b). The node tests wait on its state (``compare.started``)."""

import json

import c8


def test_a_stray_receipt_is_logged_by_the_games_rule_through_the_worker():
    base, rows, _, same, _ = c8.proved("dock_gate.calls")
    assert [rows[k][1][4] for k in (5, 6)] == [base[k][4] for k in (5, 6)] == ["in/- logged"] * 2
    assert same  # the lines' logged rebuilt from the blocks (dock gate's run keeps no ledger)


def test_the_actuation_carries_the_values_the_engine_computed():
    base, rows, _, same, _ = c8.proved("stock_gauging.readings")
    assert rows[5][1][4] == base[5][4] and round(base[5][4], 2) == 77.59  # a harvest's check
    assert [r[1][4] for r in rows[5:7]] == [b[4] for b in base[5:7]] and same


def test_a_record_not_moved_is_read_from_the_state_of_play_not_the_attachment():
    game = c8.actors.load("stock_gauging.readings")[0]
    app = c8.Worked(game, game.run().world)
    app.kept = {("bay", "gauge"): (1.0, 1)}
    value = {"for": "", "at": 0, "records": [["bay", "gauge", 9.0, 1]], "changed": []}
    app._finalize("attached", value)
    assert app.run.world.attached == {("bay", "gauge"): (1.0, 1)}


def test_a_stray_receipt_with_no_canonical_key_is_recorded_not_a_crash():
    app = c8.Worked(game := c8.actors.load("dock_gate.calls")[0], game.run().world)
    result = app._finalize("receipt", {"key": float("nan"), "says": "done"})
    assert [e.type for e in result.events] == ["unmatched_receipt"] and app.logged == []


def test_write_values_that_cannot_be_determined_are_carried_as_none_not_a_crash():
    app = c8.Worked(game := c8.actors.load("stock_gauging.readings")[0], game.run().world)
    asked = {"action": "harvest", "case": "bay", "params": {"haul": 6.0}, "identity": None}
    event = c8.abci.Event(type="actuation")
    event.attributes.add(key="asked", value=json.dumps(asked))
    app._valued(result := c8.abci.ExecTxResult(events=[event]), {("bay", "level"): (40.0, 1)}, 4)
    assert result.events[0].attributes[-1].value == "null"  # no stamp nor variance record
    (w := c8.GameWorker(game, game.run(), 0)).unreachable = True
    assert w.act({"values": "null"}) is None and not w.unreachable  # no receipt: left queued
