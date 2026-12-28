"""LR-30 (WP14d-U20): the board attaches the scoped context, and the user's processor does not.

An execute is named by its hooks (FA-1 item 3). The board's loss inputs run the scope hook on the context the resolution
holds (the proposal, the positions and the observation) and hand the processor the scoped items alone; the user's
processor returns plain output, one entry per item; the board's measure calls wrap that output with the scoped
items it was given, and loss evaluation runs the interpret hook on the two together. The processor never takes the
context and never returns it.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from functional.base import Act, Permit
from functional.evaluate import Evaluator
from functional.examples import game as g
from logical import components, processors
from logical.components import BASE
from logical.examples import game as lx

PROBE = "probe"
HELD_BY = ("worker", "reviewer")
PLAIN = ("plain output",)


@dataclass
class QueueFloor(g.Floor):
    """The functional floor, told that the probe actuates no write."""

    def effect(self, u):
        return {} if u.action == PROBE else super().effect(u)


def rig():
    """The work queue with one execute whose three hooks record what they are given."""
    seen = {"scope": [], "process": [], "interpret": []}

    def scope(d, ctx):
        seen["scope"].append(ctx)
        return processors.Scoped(
            ctx.proposal.action, (processors.Item(None, None, dict(ctx.proposal.params)),), {}
        )

    def process(scoped):
        seen["process"].append(scoped)
        return PLAIN  # the user's processor: one plain output per item, no context

    def interpret(d, raw):
        seen["interpret"].append(raw)
        return processors.ProcessedResult(raw.action, ())

    every = {(r, PROBE, "*") for r in HELD_BY}
    base = lx.work_queue(grants=frozenset(g.GRANTS) | every)
    probe = processors.execute(
        PROBE, at=(None,), params=frozenset({"seed"}), scope=scope, interpret=interpret
    )
    decl = replace(base, actions=(*base.actions, probe))
    floor = QueueFloor()
    binding = lx.board(floor, decl)
    measure_calls = components.measure_calls(lx.MEASURES, {PROBE: process})
    binding = replace(binding, binds={**binding.binds, "measure calls": measure_calls})
    return seen, Evaluator(binding, **BASE)


def test_the_hooks_name_an_execute_and_the_board_attaches_the_scoped_context():
    seen, ev = rig()
    x = g.x0({"c1": 0, "c2": 0})
    x, _ = ev.resolve(
        x, g.ask("ana", Act("take", "c1"))
    )  # a state with a position and a record to scope
    _, v = ev.resolve(x, g.ask("ana", Act(PROBE, None, {"seed": 3})))
    assert isinstance(v["decide.decision"], Permit)
    (ctx,), (given,), (raw,) = seen["scope"], seen["process"], seen["interpret"]
    # the board gave scope the resolution's own context
    assert ctx.proposal == Act(PROBE, None, {"seed": 3})
    assert dict(ctx.positions) == dict(x["held"].sigma)
    assert set(ctx.observation) <= {(c, k) for c in x["held"].sigma for k in ("defects",)}
    # the processor was given the scoped items, and not the context
    assert isinstance(given, processors.Scoped) and not isinstance(given, processors.Context)
    assert given.items[0].now == {"seed": 3}
    # it returned plain output; the board attached the scoped items it had been given
    assert PLAIN == raw.output and not isinstance(raw.output, processors.Scoped)
    assert isinstance(raw, processors.ProcessorRaw) and raw.scoped is given
    assert raw.action == PROBE


def test_a_refused_execute_attaches_nothing_and_runs_no_processor():
    seen, ev = rig()
    _, v = ev.resolve(g.x0(), g.ask("zed", Act(PROBE, None, {"seed": 1})))  # not a verified actor
    assert not isinstance(v["decide.decision"], Permit)
    assert seen["process"] == [] and seen["interpret"] == []
