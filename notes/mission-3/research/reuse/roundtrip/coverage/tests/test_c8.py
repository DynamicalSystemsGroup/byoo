"""C8's checks: the worker under (g) across the games, the cursor read at FinalizeBlock, and the
"cannot say" path (WP35-C8). Each runs the node once, waiting on its state (``compare.started``)."""

import json

import c8
import pytest

BAY = [("bay", v) for v in ("gauge", "level", "stamp", "variance")]


@pytest.mark.parametrize("name", ["dock_gate.calls", "review_desk.desk", "route_choice.rules"])
def test_the_worker_under_g_gives_the_bases_decisions_and_a_replay_the_same(name):
    base, rows, _, same, (first, again) = c8.proved(name)
    assert c8.judged(name, base, rows, facts=True)[0] == [] and same  # readings: the matrix's
    assert again.run.world.missed == 0 and first.window == again.window


def test_finalize_reads_only_the_records_moved_since_the_committed_cursor():
    base, rows, _, same, (first, again) = c8.proved("stock_gauging.readings")
    assert c8.judged("stock_gauging.readings", base, rows, facts=True)[0] == [] and same
    assert first.looked[1] == (BAY, [])  # the first survey: a first look at each record
    assert first.looked[2] == (BAY[:1], BAY[1:])  # after a grow: the gauge read, the tally held
    assert sum(len(held) for _, held in first.looked) > 0
    assert again.looked == first.looked and again.kept == first.kept  # rebuilt from the blocks


def test_a_sensor_with_no_answer_by_the_bound_reads_cannot_be_determined():
    name, quiet = "stock_gauging.unrecorded", {"gauge"}
    base, rows, _, same, (first, again) = c8.proved(name, quiet)
    plain = c8.actors.on_base(*c8.actors.load(name))
    assert base != plain  # the base's sensor with no answer changes its lines
    assert c8.judged(name, base, rows, quiet)[0] == [] and same
    assert base[1][1] == [[["cannot be determined"], ["sighted"]]]
    assert first.none > 0 and first.again > 0 and again.none == first.none


def test_a_read_again_before_the_bound_carries_the_reading():
    name = "stock_gauging.unrecorded"
    base, rows, _, same, (first, _) = c8.proved(name, {"gauge"}, every=2)
    assert base == c8.actors.on_base(*c8.actors.load(name))  # answered on its second try
    assert c8.judged(name, base, rows, {"gauge"}, 2)[0] == [] and same
    assert first.again > 0 and first.none == 0


UNTAGGED = {"action": "move_a", "case": "r2", "tag": "t", "nonce": "n", "until": 2**62}
NO_FORM = [{"until": "x"}, {"nonce": ["n"]}, {"records": [["r2"]]}, {"changed": [[["r2"], "x"]]}]


@pytest.mark.parametrize("case", [None, *NO_FORM])
def test_a_proposal_of_no_form_is_rejected_not_a_crash(case):  # M7f's raised ValueError
    game, steps, who = c8.actors.load("route_choice.rules")
    app, p = c8.Worked(game, game.run().world), c8.abci.ResponseProcessProposal
    txs, first = [b"x"], c8.actors.calls(game, steps, who)[0][1][-1]
    if case and ("until" in case or "nonce" in case):  # an untagged request
        txs = [json.dumps({"request": UNTAGGED | case}).encode()]
    elif case:  # an attachment before its request
        item = json.loads(c8.rg.attachment(first, 0, {}))["attached"] | case
        txs = [json.dumps({"attached": item}).encode(), first]
    assert app.process_proposal(c8.abci.RequestProcessProposal(txs=txs)).status == p.REJECT
