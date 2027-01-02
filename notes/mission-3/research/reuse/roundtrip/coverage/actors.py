"""Play a sequence whose calls name their actor's credential (WP35-C2; D-1 grown by subclassing).

A call may name its ``credential`` where ``drive.py`` gives ``any``; a sequence module may give a
default (``CREDENTIAL``) and a game per sequence (``GAMES``). Entry drops it before the node and the
transaction carries the actor and roles (``carrier.py``; WP35-C7). ``python actors.py <game>.<sequence>``,
as ``drive.py``.
"""

import dataclasses
import importlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

import compare
import drive
from carrier import Carrier, Entry, on_node, report, without


def load(name):
    """``(game, steps, credential)`` for ``<game>.<sequence>``: the sequence's game, else the module's."""
    module, _, sequence = name.partition(".")
    found = importlib.import_module(f"sequences.{module}")
    game = getattr(found, "GAMES", {}).get(sequence, found.GAME)
    return game, found.SEQUENCES[sequence], getattr(found, "CREDENTIAL", "any")


def requests(steps):
    return [args for name, args in steps if name not in ("grow", "receipt")]


def calls(game, steps, credential):
    """``drive.calls``, each request through entry with its credential, a label naming its credential and
    case if not the default."""
    out = []
    for (label, txs), args in zip(drive.calls(game, steps), requests(steps), strict=True):
        who, case = args.get("credential", credential), args.get("case", game.case)
        request = json.loads(txs[-1])
        request["request"]["credential"] = who
        head = [who] if who != credential else []
        head += [str(case)] if case != game.case else []
        out.append((" ".join([*head, label]), [*txs[:-1], json.dumps(request).encode()]))
    return Entry(game)(out)


def on_base(game, steps, credential):
    """``drive.on_base`` on ``spec/``, each request's credential given to identification in turn."""
    named = iter([args.get("credential", credential) for args in requests(steps)])

    def run():
        fresh = game.run()
        inner = fresh.ev.resolve
        fresh.ev = SimpleNamespace(resolve=lambda x, given: inner(x, as_named(given, next(named))))
        return fresh

    return drive.on_base(dataclasses.replace(game, run=run), steps)


def as_named(given, credential):
    """A resolution's inputs with the request's credential in place of ``any``."""
    return given | {"request": given["request"] | {"credential": credential}}


def main(argv):
    game, steps, credential = load(name := argv[0])
    plan, base = calls(game, steps, credential), on_base(game, steps, credential)
    with compare.serving(Carrier(game)) as home:
        node = on_node(home.rpc, [txs for _, txs in plan])
    again = without(lambda s: on_base(game, s, credential), steps)  # the contract base
    lines, status = report([label for label, _ in plan], base, node, again)
    print(f"sequence {name}, game {game.name}")
    print("\n".join(lines))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
