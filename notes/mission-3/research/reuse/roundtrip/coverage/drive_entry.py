"""``drive.py`` grown for two things, by subclassing and wrapping, with no edit to it (WP35-C3b, D-1).

- **A credential per call.** A request step may give ``credential`` (``any`` if absent, as WP33's
  application has it). It is shown last in the call's label and given to the game's authority on both
  sides: on the base in the inputs, before the node by entry, which drops it and puts the actor and
  roles in the request's transaction (``carrier.py``; WP35-C7, M7a's shape).
- **Entry's refusals as lines** (``carrier.on_node``). WP33's ``on_node`` stops on a transaction
  ``CheckTx`` refuses. Here such a request is a line: refused, with the kinds and names from
  ``CheckTx``'s log, no move, n "-" and no block, where ``spec/`` resolves it at an index (F-4). After
  each, the base's n runs one ahead of the node's, so a later line differs in n alone. A failed
  identification is such a line too, made at entry. Each such line shows its record's entry in the
  chain of no case, and it and the lines after it are judged against the contract base, ``spec/``
  with those calls left out (``carrier.known``; WP35-C7c).

Run as ``drive.py`` is: ``python drive_entry.py <game>.<sequence>``.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

import compare  # WP33's node, RPC and harness
import drive
from carrier import Carrier, Entry, on_node, report, without
from functional import base as ex
from game_app import inputs, outcome


def given(game, name, args, receipts):
    """One request's inputs on the base: ``game_app.inputs`` with the step's credential."""
    act = ex.Act(name, args.get("case", game.case), args.get("params", {}), args.get("identity"))
    i = inputs(game.case, act, receipts, args.get("outside", {}), args.get("unreachable"))
    i["request"]["credential"] = args.get("credential", "any")
    return i


def calls(game, steps):
    """``drive.calls``, each request through entry with its credential, its label naming it."""
    requests = [args for name, args in steps if name not in ("grow", "receipt")]
    out = []
    for (label, txs), args in zip(drive.calls(game, steps), requests, strict=True):
        if "credential" not in args:
            out.append((label, txs))
            continue
        tx = json.loads(txs[-1])
        tx["request"]["credential"] = args["credential"]
        out.append((f"{label} {args['credential']}", [*txs[:-1], json.dumps(tx).encode()]))
    return Entry(game)(out)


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


def main(argv):
    game, steps = drive.load(argv[0])
    plan, base = calls(game, steps), on_base(game, steps)
    with compare.serving(Carrier(game)) as home:
        node = on_node(home.rpc, [txs for _, txs in plan])
    again = without(lambda s: on_base(game, s), steps)  # the contract base (WP35-C7c)
    lines, status = report([label for label, _ in plan], base, node, again)
    print(f"sequence {argv[0]}, game {game.name}")
    print("\n".join(lines))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
