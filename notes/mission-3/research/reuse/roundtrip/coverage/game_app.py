"""WP33's application, generalized to any game's declaration by subclassing it (WP35-C1, D-1).

``app/fishery_app.py`` is imported unchanged. Its entry, batch close, sequence index, events, commit
and state hash hold for any game; three things in it are the fishery's: the run it builds, the case its
``inputs`` name, and the reading its ``outcome`` takes. ``GameApp`` replaces each with the ``Game``'s:

- the run is ``game.run()``: an object with the declaration (``decl``), the emulated world (``world``),
  the evaluator (``ev``), the state (``x``) and the world's own motion (``grow()``);
- a request is resolved through WP33's own path, with the evaluator wrapped so it is given this
  module's ``inputs`` on the game's case in place of WP33's on the bay;
- the reply's outcome is WP33's decision, refusals, move state and n, with ``game.reading`` last;
- a request transaction names its case, so WP33's ``draft`` never falls back to the bay.
"""

import json
from collections.abc import Callable
from dataclasses import dataclass
from types import SimpleNamespace

from app import fishery_app as fa
from functional import base as ex
from logical import components


@dataclass(frozen=True)
class Game:
    """A game the driver plays: its name, its case, a fresh run, and what its lines show last."""

    name: str
    case: str | None
    run: Callable[[], object]
    reading: Callable[[dict], object] = lambda v: None
    """The gauges or the game's facts from one resolution's values: a number, short text or None."""


def inputs(case, act, receipts, change, unreachable):
    """WP33's ``inputs`` on ``case``: the draft, the disturbance and the receipts it carries."""
    shock = ex.Shock(
        {(case, k): v for k, v in change.items()}, "unreachable" if unreachable else "receipt"
    )
    return {
        "request": {"credential": "any", "draft": act},
        "disturbance input": {"disturbance": shock},
        "receipt input": {"receipts": tuple(ex.Receipt(case, k, *fa.SAYS[s]) for k, s in receipts)},
    }


def outcome(game, v):
    """One resolution's outcome in WP33's form, with the game's reading, typed, in place of the bay's."""
    return [*fa.outcome(v)[:4], fa.typed(game.reading(v))]


class GameApp(fa.FisheryApp):
    """Any game on one node, with its state in memory for one run."""

    def __init__(self, game, close_at=None):
        self.game, self.close_at = game, close_at  # close_at None is the null: a block per request
        self.run, self.seq, self.commits = game.run(), 0, 0
        self.intake = components.intake(self.run.decl)
        self.receipts, self.change, self.unreachable = [], {}, False
        self.given, self.values, resolve = None, None, self.run.ev.resolve

        def on_the_game(x, _):  # WP33's inputs name the bay; the game's own are given instead
            x, self.values = resolve(x, self.given)
            return x, self.values

        self.run.ev = SimpleNamespace(resolve=on_the_game)

    def _finalize(self, kind, value):
        if kind == "request":
            held = (self.receipts, self.change, self.unreachable)
            self.given = inputs(self.game.case, fa.draft(value), *held)
        result = super()._finalize(kind, value)
        if kind == "request":
            data = json.loads(result.data) | {"outcome": outcome(self.game, self.values)}
            result.data = json.dumps(data).encode()
        return result
