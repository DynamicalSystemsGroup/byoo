"""``drive.py`` grown for two things, by subclassing and wrapping, with no edit to it (WP35-C3b, D-1).

- **A credential per call.** A request step may give ``credential`` (``any`` if absent, as WP33's
  application has it). It rides in the request's transaction, as a call reaches WP33's node today
  (M7a's gap, ``../../mitigations/credentials.md``), is shown last in the call's label, and is given to
  the game's authority on both sides: ``CredentialApp`` puts it in the inputs ``GameApp`` builds.
- **Entry's refusals as lines.** WP33's ``on_node`` stops on a transaction ``CheckTx`` refuses. Here
  such a request is a line: refused, with the kinds from ``CheckTx``'s log, no names, no move, n "-"
  and no block, where ``spec/`` resolves it at an index (F-4). After each, the base's n runs one ahead
  of the node's, so a later line differs in n alone.

Run as ``drive.py`` is: ``python drive_entry.py <game>.<sequence>``.
"""

import base64
import json
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

import compare  # WP33's node, RPC and harness
import drive
from functional import base as ex
from game_app import GameApp, inputs, outcome


def given(game, name, args, receipts):
    """One request's inputs on the base: ``game_app.inputs`` with the step's credential."""
    act = ex.Act(name, args.get("case", game.case), args.get("params", {}), args.get("identity"))
    i = inputs(game.case, act, receipts, args.get("outside", {}), args.get("unreachable"))
    i["request"]["credential"] = args.get("credential", "any")
    return i


def calls(game, steps):
    """``drive.calls``, each request's transaction and label carrying its credential."""
    requests = [args for name, args in steps if name not in ("grow", "receipt")]
    out = []
    for (label, txs), args in zip(drive.calls(game, steps), requests, strict=True):
        if "credential" not in args:
            out.append((label, txs))
            continue
        tx = json.loads(txs[-1])
        tx["request"]["credential"] = args["credential"]
        out.append((f"{label} {args['credential']}", [*txs[:-1], json.dumps(tx).encode()]))
    return out


def on_base(game, steps):
    """``drive.on_base``, with each request's credential."""
    run, receipts, rows = game.run(), [], []
    for name, args in steps:
        if name == "grow":
            run.grow()
        elif name == "receipt":
            receipts.append(tuple(args))
        else:
            run.x, v = run.ev.resolve(run.x, given(game, name, args, receipts))
            rows.append(json.loads(json.dumps(outcome(game, v))))
            receipts = []
    return rows


class CredentialApp(GameApp):
    """``GameApp``, giving the game's authority the credential each request carries."""

    def __init__(self, game, close_at=None):
        super().__init__(game, close_at)
        self.credential, resolve = "any", self.run.ev.resolve

        def as_caller(x, given):
            self.given["request"]["credential"] = self.credential
            return resolve(x, given)

        self.run.ev = SimpleNamespace(resolve=as_caller)

    def _finalize(self, kind, value):
        if kind == "request":
            self.credential = value.get("credential", "any")
        return super()._finalize(kind, value)


def at_entry(log):
    """The line of a request ``CheckTx`` refused: its kinds, and nothing a resolution gives; its n is
    shown as "-", since WP33's ``compare.cells`` prints no n of None."""
    return ["refused", [[log.split(", "), []]], None, "-", None]


def on_node(port, txs_by_call):
    """``compare.on_node``, with a request ``CheckTx`` refuses as a line of no block and no index."""
    rows = []
    for txs in txs_by_call:
        for tx in txs:
            result = compare.rpc(port, f"broadcast_tx_commit?tx=0x{tx.hex()}")
            if result["check_tx"]["code"] != 0 and "request" in json.loads(tx):
                rows.append((at_entry(result["check_tx"]["log"]), "-", "-"))
                break
            for phase in ("check_tx", "tx_result"):
                if result[phase]["code"] != 0:
                    raise RuntimeError(f"{tx!r} refused at {phase}: {result[phase]['log']}")
        else:
            data = json.loads(base64.b64decode(result["tx_result"]["data"]))
            rows.append((data["outcome"], int(result["height"]), data["seq"]))
    return rows


def main(argv):
    game, steps = drive.load(argv[0])
    plan, base = calls(game, steps), on_base(game, steps)
    with compare.serving(CredentialApp(game)) as home:
        node = on_node(home.rpc, [txs for _, txs in plan])
    lines, status = drive.report([label for label, _ in plan], base, node)
    print(f"sequence {argv[0]}, game {game.name}")
    print("\n".join(lines))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
