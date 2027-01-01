"""C7d's check: the custodian's expiry window on entry's tag (``profile.md`` section 2.5, trigger 1)."""

import json

import c6
import carrier
import compare
import drive
from node import configure


def test_expired_and_pruned_submissions_are_refused_seen_stays_bounded_and_replays(monkeypatch):
    game, steps = drive.load("gating.index")
    cy = json.loads(c6.calls(game, steps)[0][1][-1])["request"]  # its nonce and tag made again
    app, again, sent = carrier.Carrier(game), carrier.Carrier(game), []
    again.key, nonce = None, lambda tx: json.loads(tx)["request"]["nonce"]  # a keyless replay

    def sent_as(window, way):  # cy's call entered again, its instant ``window`` ns on
        monkeypatch.setattr(carrier, "WINDOW", window)
        tx = json.dumps({"request": carrier.tagged_as(carrier.KEY, cy)}).encode()
        return tx, compare.rpc(home.rpc, f"broadcast_tx_{way}?tx=0x{tx.hex()}")

    with configure.node_home(compare.BINARY) as home:
        with compare.started(app, home):
            stale = sent_as(-1, "sync")[1]
            while len(sent) < 40 and not (sent and nonce(sent[0]) not in app.seen):
                sent.append(sent_as(10**9, "commit")[0])  # past a 1 s window, on the state
            resent = compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{sent[0].hex()}")
        with compare.started(again, home, ready=lambda: again.app_hash() == app.app_hash()):
            pass
    assert [(r["code"], r["log"]) for r in (stale, resent)] == [(5, "expired")] * 2 and not app.held
    assert nonce(sent[0]) not in app.seen and len(app.seen) < len(sent) and again.seen == app.seen
