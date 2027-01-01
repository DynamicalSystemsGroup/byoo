"""C8f's checks: the property test's five crashes (O-22 to O-26) are refused or dropped, not raised."""

import functools
import json

import c5
import c8
import carrier
import pytest
from sequences import harbour
from test_c7f import at
from test_c8d import P

HARBOUR = functools.partial(c5.C5App, harbour.GAME)  # and Worked on route choice
CLOCK = functools.partial(HARBOUR, clock=True, oracle=harbour.Oracle(), source=lambda: 1.0)
GAME = c8.actors.load("route_choice.rules")[0]
ROUTE = functools.partial(c8.Worked, GAME, GAME.run().world)
ASK = {"action": "harvest", "case": "bay", "params": {"haul": 4}, "roles": [], "actor": "a"}
TENDER = c8.actors.load("tender.bids")  # a game that reads roles
BID = json.loads(c8.actors.calls(*TENDER)[1][1][-1])["request"]


def signed(**kw):  # a request tagged under the key, with ``kw`` changed (... drops a field)
    v = {k: x for k, x in (ASK | kw | {"nonce": repr(kw), "until": 2**62}).items() if x is not ...}
    return json.dumps({"request": carrier.signed(carrier.KEY, "request", v)}).encode()


CASES = {  # each crash's application, item and CheckTx code: 5 forged, 2 intake's with its record
    "O-22 says": (HARBOUR, b'{"receipt": {"key": 0, "says": []}}', 1),
    "O-23 roles": (HARBOUR, signed(roles=None), 5),
    "O-23 roles of text": (
        functools.partial(carrier.Carrier, TENDER[0]),
        signed(**BID | {"roles": [[1]]}),
        5,
    ),
    "O-24 actor gone": (HARBOUR, signed(actor=...), 5),
    "O-24 roles gone": (HARBOUR, signed(roles=...), 5),
    "O-25 actor": (ROUTE, signed(actor=1, action="move_a", case="a", params={"route": "r2"}), 5),
    "O-26 case": (HARBOUR, signed(case={"at": 1}), 2),
    "O-29 receipt's case": (HARBOUR, b'{"receipt": {"key": 0, "says": "done", "case": [1]}}', 1),
    "O-29 on the clock": (CLOCK, b'{"receipt": {"key": 0, "says": "done", "case": {"a": 1}}}', 1),
}


@pytest.mark.parametrize("crash", CASES)
def test_a_malformed_item_is_refused_and_dropped_not_raised(crash):
    make, tx, code = CASES[crash]
    if (status := (app := make()).process_proposal(at("ProcessProposal", [tx], 1)).status) == 1:
        app.finalize_block(at("FinalizeBlock", [tx, signed()], 1))  # a validator's: it raised here
    assert tx not in make().prepare_proposal(at("PrepareProposal", [tx], 1)).txs  # if pooled
    checked = (app := make()).check_tx(c8.abci.RequestCheckTx(tx=tx)).code
    assert status == P.REJECT and checked == code
    assert len(app.held) == (code == 2)  # a client's case is intake's, its refusal recorded (F1)


def test_held_lines_not_records_are_left_out_not_raised_on(tmp_path):  # O-27
    (wal := tmp_path / "rig.jsonl").write_text('[1, 2]\n"x"\n{"r": 1}\n')  # no object, no nonce
    record = {"r": 1, "check": "i", "kinds": [], "names": [], "case": None, "arrived": 1}
    record |= {"source": 1, "nonce": "n", "until": 2**62}
    app, txs = (
        carrier.Carrier(TENDER[0], wal=wal),
        [carrier.carried(carrier.signed(carrier.KEY, "refusal", record))],
    )
    assert not app.prepare_proposal(
        at("PrepareProposal", [], 1)
    ).txs  # no held record is well formed
    app.finalize_block(at("FinalizeBlock", txs, 1))  # a committed record, linked past them
