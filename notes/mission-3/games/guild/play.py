"""The guild played (WP40-G1): ``python play.py`` plays a season of claims and credits and prints each move.

A phase 3 design test, not phase 5's examples. The moves are resolved in process on the base filling, as
``tests/closure/test_null_filling.py`` plays the dock gate: the game declares no sequencing rule, so the requests
resolve in the order they arrive, each write replied to at once with its result, and no node runs.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(p) for p in (HERE, ROOT / "tests", ROOT / "spec") if str(p) not in sys.path]

import declaration as d
import hookups as h
from functional.base import Act, HeldState, Pos, Shock
from functional.evaluate import Evaluator
from logical.components import BASE
from support.harness import emulated_bind


class Guild:
    """A rig of the guild: the emulated host, its clock and registry, and the game version in force."""

    def __init__(self, weights: str = d.WEIGHTS) -> None:
        self.host, self.clock, self.registry = h.host(), h.Clock(), h.Registry()
        self.x = {
            "world": self.host.snapshot(),
            "held": HeldState(dict.fromkeys(h.ISSUES, Pos("open"))),
        }
        self.revise(weights, rerun=True)

    def revise(self, weights: str, rerun: bool) -> None:
        """Put the game version with ``weights`` into use; ``rerun`` says the credit tool runs under them too.

        The weights are adopted under the rules of change, outside play (a revision, not a move): the held state
        carries over, and the ledger's versions in force change.
        """
        self.weights, self.decl = weights, d.guild(weights)
        tool = weights if rerun else getattr(self, "tool", d.WEIGHTS)
        self.tool = tool
        self.registry.versions = {"guild": weights}
        sensors = [h.events(self.host), h.credit(self.host, tool), h.clock_sensor(self.clock)]
        bound = emulated_bind(
            self.decl,
            sensors,
            h.assignment(self.decl, self.host, self.clock),
            h.custodian(self.registry),
        )
        self.ev = Evaluator(bound, **BASE)

    def move(self, credential: str, action: str, case: str, **params: object):
        """Resolve one request through the base alone, and give its reply."""
        request = {"credential": credential, "draft": Act(action, case, params, None)}
        self.x, v = self.ev.resolve(
            self.x,
            {
                "request": request,
                "disturbance input": {"disturbance": Shock()},
                "receipt input": {"receipts": ()},
            },
        )
        return v["reply.result"]


def line(reply) -> str:
    """A reply in one line: the decision, and the move's state or what refused it."""
    if reply.decision_state == "refused":
        why = sorted({n for _, kinds, names in reply.decision.refusals for n in (*kinds, *names)})
        return f"refused ({', '.join(why)})"
    return f"{reply.decision_state}, {reply.move_state}"


def season() -> None:
    """A season's moves and the host's events between them, each printed with its result."""
    g = Guild()

    def move(who, action, case, **p):
        args = " ".join(f"{k}={v}" for k, v in p.items())
        print(
            f"  {who:<10} {action:<7} {case} {args:<15} -> {line(g.move(who, action, case, **p))}"
        )

    def world(text, *events):
        for event in events:
            event()
        print(f"  [{text}]")

    print(
        f"guild, weights {g.weights} in force; claim limit {d.CLAIM_LIMIT}, age limit {d.AGE_LIMIT} days"
    )
    move("tok-alice", "claim", "i1", claimant="alice")
    move("tok-bob", "claim", "i1", claimant="bob")
    move("tok-alice", "claim", "i2", claimant="alice")
    move("tok-alice", "claim", "i3", claimant="alice")
    move("tok-bob", "claim", "i4", claimant="bob")
    move("tok-bob", "claim", "i3", claimant="bob")
    move("tok-cy", "credit", "i1")
    world("host: alice's pull request merged, closing i1", lambda: h.merge(g.host, "i1", "alice"))
    move("tok-cy", "credit", "i1")
    world("credit tool runs under w1: i1 5.0", lambda: h.credit_run(g.host, {"i1": 5.0}))
    move("tok-cy", "credit", "i1", amount=100.0)
    move("tok-alice", "credit", "i1")
    move("tok-cy", "credit", "i1")
    world("clock: 10 days after the claims", lambda: g.clock.advance(days=10))
    move("tok-mia", "expire", "i2")
    world(
        f"clock: {d.AGE_LIMIT + 10} days after the claims",
        lambda: g.clock.advance(days=d.AGE_LIMIT),
    )
    move("tok-mia", "expire", "i2")
    move("tok-bob", "release", "i3")
    move("tok-bob", "claim", "i2", claimant="bob")
    world("host: bob's pull request merged, closing i2", lambda: h.merge(g.host, "i2", "bob"))
    world("credit tool runs under w1: i2 4.5", lambda: h.credit_run(g.host, {"i2": 4.5}))
    world(
        "revision: weights w2 adopted; the tool still runs under w1",
        lambda: g.revise("w2", rerun=False),
    )
    move("tok-cy", "credit", "i2")
    rerun = (
        lambda: g.revise("w2", rerun=True),
        lambda: h.credit_run(g.host, {"i1": 3.0, "i2": 4.0}),
    )
    world("the credit tool reruns under w2: i1 3.0, i2 4.0", *rerun)
    move("tok-cy", "credit", "i2")
    print("registry:")
    for e in g.registry.entries:
        if e.env.kind in ("claimed", "credited"):
            print(
                f"  {e.env.kind:<8} {e.env.case} by {e.env.actor.subject:<5} {dict(e.payload)} {e.env.versions}"
            )
    print("host credited:", {c: v for (c, k), v in g.host.values().items() if k == "credited"})


if __name__ == "__main__":
    season()
