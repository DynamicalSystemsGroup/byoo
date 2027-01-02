"""C8c's check: a pooled request whose ``until`` is not an int is left out, not raised on (O-12)."""

import json

import carrier
import drive
from test_c7f import at


def test_a_pooled_request_with_an_instant_not_an_int_is_left_out_not_raised_on():
    game, _ = drive.load("gating.index")
    app, now = carrier.Carrier(game), 2**62
    for until in ("x", None, [1], True):  # a bool passes ``attested`` (O-7), and is past
        value = {"action": "x", "case": "c", "nonce": f"n-{until}", "until": until}
        txs = [json.dumps({"request": carrier.signed(app.key, "request", value)}).encode()]
        assert list(app.tagged_only(at("PrepareProposal", txs, now), now).txs) == []
