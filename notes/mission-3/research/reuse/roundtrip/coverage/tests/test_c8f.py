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
GAME = c8.actors.load("route_choice.rules")[0]
ROUTE = functools.partial(c8.Worked, GAME, GAME.run().world)
ASK = {"action": "harvest", "case": "bay", "params": {"haul": 4}, "roles": [], "actor": "a"}


def signed(**kw):  # a request tagged under the key, with ``kw`` changed (... drops a field)
    v = {k: x for k, x in (ASK | kw | {"nonce": repr(kw), "until": 2**62}).items() if x is not ...}
    return json.dumps({"request": carrier.signed(carrier.KEY, "request", v)}).encode()


CASES = {  # each crash's application and item
    "O-22 says": (HARBOUR, b'{"receipt": {"key": 0, "says": []}}'),
    "O-23 roles": (HARBOUR, signed(roles=None)),
    "O-24 actor gone": (HARBOUR, signed(actor=...)),
    "O-24 roles gone": (HARBOUR, signed(roles=...)),
    "O-25 actor": (ROUTE, signed(actor=1, action="move_a", case="a", params={"route": "r2"})),
    "O-26 case": (HARBOUR, signed(case={"at": 1})),
}


@pytest.mark.parametrize("crash", CASES)
def test_a_malformed_item_is_refused_and_dropped_not_raised(crash):
    make, tx = CASES[crash]
    if (status := (app := make()).process_proposal(at("ProcessProposal", [tx], 1)).status) == 1:
        app.finalize_block(at("FinalizeBlock", [tx], 1))  # a validator's block: it raised here
    assert tx not in make().prepare_proposal(at("PrepareProposal", [tx], 1)).txs  # if pooled
    assert status == P.REJECT and make().check_tx(c8.abci.RequestCheckTx(tx=tx)).code  # CheckTx
