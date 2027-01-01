"""C8j's checks: stock gauging's update bounds its own span, so a bad stamp refuses the harvest as a
code failure and FinalizeBlock returns (O-21, pick (b)); each block runs in a thread under a timeout."""

import json
import threading

import c8
import carrier
import pytest
from test_c7f import at

GAME, WHO = c8.actors.load("stock_gauging.readings")[0], "any"
OPEN, HARVEST = ("open_season", {}), ("harvest", {"params": {"haul": 1.0}})
SETTLED = json.dumps({"receipt": {"key": 0, "says": "done"}}).encode()  # the season opened
FAILED, FACTS = ["refused", [[["code failure"], ["harvest"]]], None], ("level", "variance", "stamp")


def timed(finalize, txs, seconds=5):
    """The last result's outcome, or a failure if FinalizeBlock has not returned by ``seconds``."""
    got, block = [], at("FinalizeBlock", txs, 1)
    (t := threading.Thread(target=lambda: got.append(finalize(block)), daemon=True)).start()
    t.join(seconds)
    assert got, f"FinalizeBlock did not return in {seconds} s"
    return json.loads(got[0].tx_results[-1].data)["outcome"]


@pytest.mark.parametrize("stamp", [-(10**12), 0], ids=["before", "honest"])
def test_a_clients_record_with_a_stamp_before_the_run_refuses_the_next_harvest(stamp):
    app, record = carrier.Carrier(GAME), {"level": 40.0, "variance": 1.0, "stamp": stamp}
    *before, (_, txs) = c8.actors.calls(GAME, [OPEN, ("record", {"params": record}), HARVEST], WHO)
    for _, t in before:
        app.finalize_block(at("FinalizeBlock", t, 1))
    got = timed(app.finalize_block, txs)
    honest = ["admitted", [], "applied", 2, 63.48]  # today's harvest
    assert [*got[:4], got[4] and round(got[4], 2)] == (honest if stamp == 0 else [*FAILED, 2, None])


@pytest.mark.parametrize("stamp", [-(10**400), 10**400, 0], ids=["before", "after", "honest"])
def test_a_second_validators_attachment_with_a_stamp_outside_the_run_refuses_the_harvest(stamp):
    app = c8.Worked(GAME, GAME.run().world)
    for _, txs in c8.actors.calls(GAME, [OPEN, HARVEST], WHO):
        asked = {("bay", k): (v, "t") for k, v in zip(FACTS, (40.0, 25.0, stamp), strict=True)}
        block = [c8.rg.attachment(txs[-1], 0, asked), *txs]
        assert app.process_proposal(at("ProcessProposal", block, 1)).status == 1  # ACCEPT
        got = timed(app.finalize_block, block)
        app.finalize_block(at("FinalizeBlock", [SETTLED], 1))
    assert got[:3] == (["admitted", [], "queued"] if stamp == 0 else FAILED)  # queued under (g)
