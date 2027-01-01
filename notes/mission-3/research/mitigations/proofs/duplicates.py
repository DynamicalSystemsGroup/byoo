"""G-T2 and the held batch through the real node (WP35-M1; F-2, L-5), on WP33's harness, imported.

Two identity-less harvests, byte for byte the same, are sent into one batch that a count rule holds
open, with and without a per-submission nonce; then a retry with an identity under a new nonce. The
node is CometBFT v0.38.17 on 127.0.0.1, one validator, with no cache (F-2), started and stopped by
its own PID (``compare.serving``). Run by the command in ``../profile.md``, section 2.6.
"""

import base64
import json
import secrets
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROUNDTRIP = Path(__file__).resolve().parents[2] / "reuse" / "roundtrip"
sys.path.insert(0, str(ROUNDTRIP))

import compare
from app import fishery_app as fa
from node import configure
from tendermint.abci import types_pb2 as abci

HOLD = 4.0  # seconds the batch is held short of its count: four of the default timeout_commit


def request(action, identity=None, **params):
    value = {"action": action, "params": params, "identity": identity}
    return json.dumps({"request": value}).encode()


def harvest(haul, identity=None):
    return request("harvest", identity, haul=haul)


def nonced(tx):
    """The transaction with a fresh nonce in its request: the bytes differ, the draft does not."""
    ((kind, value),) = json.loads(tx).items()
    return json.dumps({kind: {**value, "nonce": secrets.token_hex(8)}}).encode()


class HeldCount(fa.FisheryApp):
    """The fishery under a count rule that holds the batch open until its count is pooled."""

    def __init__(self, close_at):
        super().__init__(close_at=close_at)
        self.new_checks, self.empty = 0, 0

    def check_tx(self, request):
        self.new_checks += request.type == abci.CheckTxType.Value("NEW")
        return super().check_tx(request)

    def prepare_proposal(self, request):
        if len(request.txs) < self.close_at:
            return abci.ResponsePrepareProposal(txs=[])
        return super().prepare_proposal(request)

    def finalize_block(self, request):
        self.empty += not request.txs
        return super().finalize_block(request)


@dataclass
class Held:
    """What one held batch showed: each broadcast's label, CheckTx code and hash; the application's
    new CheckTx calls and empty blocks while held; and each committed transaction's outcome."""

    labels: list = field(default_factory=list)
    codes: list = field(default_factory=list)
    hashes: list = field(default_factory=list)
    new_checks: int = 0
    empty_while_held: int = 0
    outcomes: list = field(default_factory=list)


def broadcast(home, run, label, tx):
    r = compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{tx.hex()}")
    run.labels.append(label), run.codes.append(r["code"]), run.hashes.append(r["hash"])


def committed(home, h):
    try:
        r = compare.rpc(home.rpc, f"tx?hash=0x{h}")
    except RuntimeError:  # not committed yet
        return None
    value = json.loads(base64.b64decode(r["tx"]))["request"]
    data = json.loads(base64.b64decode(r["tx_result"]["data"]))
    _, _, move, n, _ = data["outcome"]
    seq, height = data["seq"], int(r["height"])
    return {
        "action": value["action"],
        "identity": value["identity"],
        "n": n,
        "move": move,
        "seq": seq,
        "height": height,
        "hash": h,
    }


def waited(home, h, timeout=10):
    """The committed transaction's outcome, once the node's index has it."""
    deadline = time.monotonic() + timeout
    while (got := committed(home, h)) is None:
        assert time.monotonic() < deadline, f"{h} not committed in {timeout} s"
        time.sleep(0.2)
    return got


def held_batch(nonce, close_at=4):
    """Send the opening and the same identity-less harvest twice; hold; add fillers until it closes."""
    stamp = nonced if nonce else (lambda t: t)
    app, run = HeldCount(close_at), Held()
    with compare.serving(app) as home:
        broadcast(home, run, "open_season", stamp(request("open_season")))
        for _ in "12":
            broadcast(home, run, "harvest 1 (no identity)", stamp(harvest(1.0)))
        run.new_checks, before = app.new_checks, app.empty
        time.sleep(HOLD)
        run.empty_while_held = app.empty - before
        for k in range(close_at):
            if committed(home, run.hashes[0]):
                break
            broadcast(home, run, f"harvest 1 f{k} (filler)", stamp(harvest(1.0, f"f{k}")))
            time.sleep(1.5)
        waited(home, run.hashes[0])
        got = [committed(home, h) for h in dict.fromkeys(run.hashes)]
    run.outcomes = sorted((o for o in got if o), key=lambda o: (o["height"], o["seq"]))
    return run


def retry():
    """Under the null, a harvest with an identity, then the same call under a new nonce; each with the
    emulated world's values after it."""
    app = fa.FisheryApp()
    with compare.serving(app) as home:
        compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{request('open_season').hex()}")
        out = []
        for _ in "12":
            t = nonced(harvest(1.0, "r1"))
            r = compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{t.hex()}")
            world = {"/".join(map(str, k)): v for k, v in app.run.world.values().items()}
            out.append(waited(home, r["hash"]) | {"world": world})
    return out


def held_rate(timeout_commit, close_at=2):
    """Empty blocks a second while one harvest waits under a count of ``close_at``, at ``timeout_commit``."""
    app = HeldCount(close_at)
    with configure.node_home(compare.BINARY) as home:
        config = home.path / "config" / "config.toml"
        text = configure.set_key(
            config.read_text(), "consensus", "timeout_commit", f'"{timeout_commit}"'
        )
        config.write_text(text)
        with compare.started(app, home):
            broadcast(home, Held(), "harvest 1", harvest(1.0, "w1"))
            before = app.empty
            time.sleep(HOLD)
            return (app.empty - before) / HOLD


def lines(run):
    yield "| sent | CheckTx code | hash |"
    yield "|---|---|---|"
    for label, code, h in zip(run.labels, run.codes, run.hashes, strict=True):
        yield f"| {label} | {code} | {h[:12]} |"
    yield f"new CheckTx calls before the fillers: {run.new_checks}"
    yield f"empty blocks in {HOLD:g} s held short of the count: {run.empty_while_held}"
    yield "| block | seq | action | identity | n | move |"
    yield "|---|---|---|---|---|---|"
    for o in run.outcomes:
        yield f"| {o['height']} | {o['seq']} | {o['action']} | {o['identity']} | {o['n']} | {o['move']} |"


def main():
    print(
        time.strftime("%a %d %b %Y, %H:%M %Z"),
        "| CometBFT",
        compare.fetch.PIN["tag"],
        "| count of 4",
    )
    for nonce in (False, True):
        print(f"\nwith a nonce: {'yes' if nonce else 'no'}")
        print("\n".join(lines(held_batch(nonce))))
    for wait in ("1s", "10ms"):
        print(f"held one harvest under a count of 2, timeout_commit {wait}:", end=" ")
        print(f"{held_rate(wait):.1f} empty blocks a second")
    print("\nretry under a new nonce (the null):")
    for o in retry():
        print(
            f"hash {o['hash'][:12]} seq {o['seq']} n {o['n']} move {o['move']} world {o['world']}"
        )


if __name__ == "__main__":
    main()
