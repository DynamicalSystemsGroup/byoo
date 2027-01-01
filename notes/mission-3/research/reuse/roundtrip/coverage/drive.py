"""Play a named sequence through the pinned node and through spec/, line by line (WP35-C1, D-1; R-1).

``python drive.py <game>.<sequence>`` (default ``fishery.fixed``) loads ``sequences/<game>.py``, which
builds the game (a ``game_app.Game``) and names its sequences, each a list of calls as data. The calls
are played twice. On the base: ``spec/``'s resolution, one per request, on a fresh run of the game.
Through the node: each call's transactions (its receipts and the emulated world's inputs, then its
request) broadcast over the node's RPC on 127.0.0.1 and waited on until committed, to ``GameApp``,
WP33's application generalized. The node, its configuration, the bindings' server and the RPC are
WP33's (``compare.serving`` and ``compare.on_node``), imported unchanged. Each call's outcome is printed
from both in WP33's columns (decision, refused by, move state, n, the gauges or the game's facts) and
marked same or DIFFERS, with the node's block and sequence index; the exit status is 1 if any differs.

A step of a sequence is ``(name, args)``: ``("grow", {})`` is the world's own motion before the next
request; ``("receipt", (key, says))`` a receipt the next request carries; any other name is a request
of that action, with ``args`` holding its ``params``, its ``identity``, its ``case`` (the game's when
absent), and ``unreachable`` or ``outside`` (a change to the case's facts) for the emulated world.
"""

import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

import compare  # WP33's node, RPC and harness
from functional import base as ex
from game_app import GameApp, inputs, outcome
from node import fetch


def load(name):
    """``(game, steps)`` for ``<game>.<sequence>``; KeyError for a sequence the module does not name."""
    module, _, sequence = name.partition(".")
    found = importlib.import_module(f"sequences.{module}")
    return found.GAME, found.SEQUENCES[sequence]


def _g(value):
    return f"{value:g}" if isinstance(value, int | float) else str(value)


def calls(game, steps):
    """Each call as ``(label, transactions)`` in WP33's transaction forms, its request last."""
    out, pending = [], []
    for name, args in steps:
        if name in ("grow", "receipt"):
            key, says = args if name == "receipt" else (None, None)
            pending.append(
                {"regrowth": True} if name == "grow" else {"receipt": {"key": key, "says": says}}
            )
            continue
        params, ident = args.get("params", {}), args.get("identity")
        receipts = [
            f"+{t['receipt']['says']}({t['receipt']['key']})" for t in pending if "receipt" in t
        ]
        pending += [{"unreachable": True}] if args.get("unreachable") else []
        pending += [{"outside": args["outside"]}] if "outside" in args else []
        case = args.get("case", game.case)
        request = {"action": name, "case": case, "params": params, "identity": ident}
        label = [name, *map(_g, params.values()), ident or ""]
        label += ["unreachable"] if args.get("unreachable") else []
        label += (
            ["outside=" + ",".join(map(_g, args["outside"].values()))] if "outside" in args else []
        )
        txs = [json.dumps(t).encode() for t in [*pending, {"request": request}]]
        out.append((" ".join(" ".join(label + receipts).split()), txs))
        pending = []
    return out


def on_base(game, steps):
    """Each call's outcome on the base: ``spec/``'s resolution on a fresh run of the game."""
    run, receipts, rows = game.run(), [], []
    for name, args in steps:
        if name == "grow":
            run.grow()
        elif name == "receipt":
            receipts.append(tuple(args))
        else:
            act = ex.Act(
                name, args.get("case", game.case), args.get("params", {}), args.get("identity")
            )
            given = inputs(
                game.case, act, receipts, args.get("outside", {}), args.get("unreachable")
            )
            run.x, v = run.ev.resolve(run.x, given)
            rows.append(json.loads(json.dumps(outcome(game, v))))
            receipts = []
    return rows


def cells(o):
    """WP33's cells, with a reading that is not a number shown as it is."""
    if o[4] is None or isinstance(o[4], int | float):
        return compare.cells(o)
    return f"{compare.cells([*o[:4], None])[:-6]}{o[4]!s:>6}"


def report(labels, base, node):
    """The lines (WP33's head, a line a call, the count) and the exit status."""
    head = f"{'decision':<9} {'refused by':<12} {'move':<8} {'n':>2} {'gauges':>6}"
    lines = [f"{'call':<36}| base (spec/){' ' * 29}| node (CometBFT {fetch.PIN['tag']})"]
    lines.append(f"{'':<36}| {head} | {head} |")
    where = compare.differs(base, [n for n, _, _ in node])
    for k, (label, b, (n, height, seq)) in enumerate(zip(labels, base, node, strict=True)):
        mark = "DIFFERS" if k in where else "same"
        lines.append(f"{label:<36}| {cells(b)} | {cells(n)} | {mark:<7} block {height} seq {seq}")
    return [*lines, "", f"{len(base)} calls, {len(where)} differ"], 1 if where else 0


def main(argv):
    name = argv[0] if argv else "fishery.fixed"
    game, steps = load(name)
    plan, base = calls(game, steps), on_base(game, steps)
    with compare.serving(GameApp(game)) as home:
        node = compare.on_node(home.rpc, [txs for _, txs in plan])
    lines, status = report([label for label, _ in plan], base, node)
    print(f"sequence {name}, game {game.name}")
    print("\n".join(lines))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
