"""C8d's checks: four blocks FinalizeBlock raised on are rejected first (O-6, O-18 to O-20)."""

import json

import c5
import c8
import carrier
import drive
import pytest
from sequences import harbour
from tendermint.abci import types_pb2 as abci
from test_c7f import at

P, KEYS = abci.ResponseProcessProposal, [[1, "gauge"], ["bay", "gauge"]]
OUTSIDE = json.dumps({"outside": {"bay": 5}}).encode()
CRASHES = ["O-6", "O-18", '{"unreachable": true}', '{"regrowth": true}', "O-20"]


def block(crash):
    """The application and the block of each crash, as the fresh review sent it."""
    game, steps, who = c8.actors.load("route_choice.rules")
    app, first = c8.Worked(game, game.run().world), c8.actors.calls(game, steps, who)[0][1][-1]
    item = json.loads(c8.rg.attachment(first, 0, {}))["attached"]
    if crash == "O-6":  # a record naming NaN, signed under the key: ValueError in `_link`
        app = carrier.Carrier(drive.load("tender.bids")[0])
        r = {"r": 1, "check": "intake", "kinds": ["x"], "names": [float("nan")], "case": None}
        r |= {"arrived": 1, "source": 1, "nonce": "n1", "until": 2**62}
        return app, [carrier.carried(carrier.signed(app.key, "refusal", r))]
    if crash == "O-18":  # attachment keys of two types: TypeError in `sorted`
        item |= {"records": [[*k, 5, f"t{j}"] for j, k in enumerate(KEYS)], "changed": KEYS}
        return app, [json.dumps({"attached": item}).encode(), first]
    if crash == "O-20":  # an outside change of no form: AttributeError in `_finalize`
        return c5.C5App(harbour.GAME), [OUTSIDE]
    return app, [c8.rg.attachment(first, 0, {}), crash.encode(), first]  # O-19: AttributeError


@pytest.mark.parametrize("crash", CRASHES)
def test_a_block_finalize_raised_on_is_rejected_first(crash):
    app, txs = block(crash)
    if (status := app.process_proposal(at("ProcessProposal", txs, 1)).status) == P.ACCEPT:
        app.finalize_block(at("FinalizeBlock", txs, 1))  # as the node would: C8c raised here
    assert status == P.REJECT
    assert crash != "O-20" or app.check_tx(abci.RequestCheckTx(tx=OUTSIDE)).code  # refused too


def test_write_values_that_overflow_are_carried_as_none():  # C8e: OverflowError in `_valued`
    app = c8.Worked(game := c8.actors.load("stock_gauging.readings")[0], game.run().world)
    asked = {"action": "harvest", "case": "bay", "params": {"haul": 5}}
    (event := abci.Event(type="actuation")).attributes.add(key="asked", value=json.dumps(asked))
    state = {("bay", k): (x, "t") for k, x in (("level", 10**400), ("variance", 1.0), ("stamp", 0))}
    app._valued(result := abci.ExecTxResult(events=[event]), state, 3)  # a gauge no float holds
    assert result.events[0].attributes[-1].value == "null"


@pytest.mark.parametrize("app", [c8.Worked, c8.rg.Proposed])
def test_a_faulty_block_of_an_outside_change_not_finite_is_given_code_1(app):  # WP36-K5b
    game, tx = c8.actors.load("route_choice.rules")[0], b'{"outside": {"stock": NaN}}'
    (done,) = app(game, game.run().world).finalize_block(at("FinalizeBlock", [tx], 1)).tx_results
    assert done.code == 1


def test_a_faulty_block_of_no_form_is_rejected_by_proposed_and_given_code_1_by_c5():
    game, tx = c8.actors.load("route_choice.rules")[0], b'{"outside": {"stock": NaN}}'
    proposed = c8.rg.Proposed(game, game.run().world)
    assert proposed.process_proposal(at("ProcessProposal", [tx], 1)).status == P.REJECT
    (done,) = c5.C5App(harbour.GAME).finalize_block(at("FinalizeBlock", [OUTSIDE], 1)).tx_results
    assert done.code == 1
