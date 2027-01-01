"""Play a sequence whose calls name their actor's credential (WP35-C2; D-1 grown by subclassing).

A call may name its ``credential`` where ``drive.py`` gives ``any``; a sequence module may give a
default (``CREDENTIAL``) and a game per sequence (``GAMES``). The transaction carries it, so the
blocks keep it (G-R2; these are synthetic). ``python actors.py <game>.<sequence>``, as ``drive.py``.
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
from game_app import GameApp


def load(name):
    """``(game, steps, credential)`` for ``<game>.<sequence>``: the sequence's game, else the module's."""
    module, _, sequence = name.partition(".")
    found = importlib.import_module(f"sequences.{module}")
    game = getattr(found, "GAMES", {}).get(sequence, found.GAME)
    return game, found.SEQUENCES[sequence], getattr(found, "CREDENTIAL", "any")


def requests(steps):
    return [args for name, args in steps if name not in ("grow", "receipt")]


def calls(game, steps, credential):
    """``drive.calls``, each request naming its credential, a label its credential and case if not the default."""
    out = []
    for (label, txs), args in zip(drive.calls(game, steps), requests(steps), strict=True):
        who, case = args.get("credential", credential), args.get("case", game.case)
        request = json.loads(txs[-1])
        request["request"]["credential"] = who
        head = [who] if who != credential else []
        head += [str(case)] if case != game.case else []
        out.append((" ".join([*head, label]), [*txs[:-1], json.dumps(request).encode()]))
    return out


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


class ActorApp(GameApp):
    """``GameApp`` with each request resolved under the credential its transaction names."""

    def __init__(self, game, close_at=None):
        super().__init__(game, close_at)
        self.credential, inner = "any", self.run.ev.resolve

        def named(x, given):
            self.given = as_named(self.given, self.credential)
            return inner(x, given)

        self.run.ev = SimpleNamespace(resolve=named)

    def _finalize(self, kind, value):
        if kind == "request":
            self.credential = value.get("credential", "any")
        return super()._finalize(kind, value)


def main(argv):
    game, steps, credential = load(name := argv[0])
    plan, base = calls(game, steps, credential), on_base(game, steps, credential)
    with compare.serving(ActorApp(game)) as home:
        node = compare.on_node(home.rpc, [txs for _, txs in plan])
    lines, status = drive.report([label for label, _ in plan], base, node)
    print(f"sequence {name}, game {game.name}")
    print("\n".join(lines))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
