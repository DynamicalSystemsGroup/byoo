"""C-B2.8 (4.6): an oracle's answer is never a reading or an observation and is wired to no actuator.

That is the whole of the base's hold. Over the wiring, the answer (``processed``) reaches reply and raise events and
no other block, so no path leads from it to the observation or to the actuator; it has a type that is no ``Read`` and
no observation accepts; and a binding that offers an oracle as a sensor or as an actuator cannot be built by the
checks that exist. What a machine behind an oracle does to a system of record is not the base's to see or refuse.

The reading held: C-B2.8 bars an execute's answer from being a reading, an observation or an actuator's input. It does
not bar a metric's estimate, computed from an oracle's output, from deciding a move through the rule check: that is
C-K4's estimate, and a decision is not an actuator. So the oracle's output reaches a decision only through metric
evaluation's estimate and metrics, never directly (``oracle calls`` is wired to metric evaluation alone), and the answer
is a different port, ``processed``, wired to reply and raise events alone.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import replace
from types import SimpleNamespace

import pytest
import test_logical_scoped_context as sc
from functional import base as ex
from functional import byoo
from functional.base import Act, Permissible
from functional.evaluate import Evaluator
from functional.examples import game as g
from functional.examples import sensing as sx
from functional.model import Wire, WireTypeError
from logical import binding as bd
from logical import components, oracles, resolution
from logical.components import BASE
from logical.examples import game as lx
from logical.examples import sensing as ls
from support.world import Actuator, EmulatedWorld, Sensor

# The wiring: where an answer can go.


WIRES = (*resolution.RESOLUTION.wires, *resolution.RESOLUTION.cross)


def reachable(start: str, wires=WIRES) -> set[str]:
    """Every block an output of ``start`` reaches, a block counted as passing on any of its inputs."""
    onward = defaultdict(set)
    for w in wires:
        onward[w.source.name].add(w.target.name)
    seen, todo = set(), [start]
    while todo:
        for b in onward[todo.pop()] - seen:
            seen.add(b)
            todo.append(b)
    return seen


def fed_by_answer(wires=WIRES) -> set[str]:
    """The blocks the port ``processed`` of metric evaluation is wired to, inside a resolution and across."""
    return {
        w.target.name
        for w in wires
        if (w.source.name, w.source_port) == ("metric evaluation", "processed")
    }


def test_the_answer_port_is_wired_to_reply_and_raise_events_alone():
    assert fed_by_answer() == {"reply", "raise events"}


def beyond_answer(wires=WIRES) -> set[str]:
    fed = fed_by_answer(wires)
    return fed | set().union(*(reachable(b, wires) for b in fed))


def edge(source, target, port="processed"):
    return SimpleNamespace(
        source=SimpleNamespace(name=source),
        source_port=port,
        target=SimpleNamespace(name=target),
    )


def test_no_path_leads_from_the_answer_to_the_observation_or_the_actuator():
    assert not beyond_answer() & {"observation", "actuate", "advance", "decide"}
    assert "observation" in reachable("actuate")  # the check is not blind: the world loops to it


def test_the_check_sees_a_path_where_one_is_planted():
    assert "observation" in reachable("reply", (*WIRES, edge("reply", "observation")))
    # an answer wired into the observation or the actuator, across resolutions or inside one
    for block in ("observation", "actuate"):
        planted = (*WIRES, edge("metric evaluation", block))
        assert block in beyond_answer(planted)


def test_an_oracles_output_reaches_a_decision_only_through_the_metrics_estimate_and_metrics():
    """The one way from ``oracle calls`` on is metric evaluation; its estimate and metrics are C-K4's, not an answer."""
    not_through_the_metric = [w for w in WIRES if w.source.name != "metric evaluation"]
    assert reachable("oracle calls", not_through_the_metric) == {"metric evaluation"}
    planted = (*not_through_the_metric, edge("oracle calls", "advance", "raw"))
    assert "advance" in reachable("oracle calls", planted)


@pytest.mark.parametrize(
    ("target", "port"), [("observation", "world"), ("observation", "move"), ("actuate", "decision")]
)
def test_a_wire_from_the_answer_into_the_observation_or_the_actuator_cannot_be_built(target, port):
    blocks = {b.name: b for b in resolution.BLOCKS}
    with pytest.raises(WireTypeError):
        Wire(blocks["metric evaluation"], "processed", blocks[target], port)


# The type: an answer is no reading.


def test_an_answer_is_no_reading_and_no_observation_takes_it_for_one():
    answer = oracles.Answer(None, None, "an answer")
    assert not issubclass(oracles.Answer, ex.Read)
    assert not issubclass(oracles.ProcessedResult, ex.Read)
    read = ex.Read(1.0, 1, "world", 0, "world lookup")
    observation_ok = ex.CONFORMS[byoo.Observation]
    assert observation_ok({("c1", "v"): read})
    assert not observation_ok({("c1", "v"): answer})
    assert not observation_ok({("c1", "v"): oracles.ProcessedResult("probe", (answer,))})
    assert not hasattr(answer, "token") and not hasattr(answer, "source")


# The binding: an oracle offered as a sensor or an actuator cannot be built.


def a_batch_oracle(batch):
    return [(0.0,) for _ in batch]


ORACLES = (a_batch_oracle, oracles.Jobs(lambda p: p), SimpleNamespace(run=lambda batch: batch))


def custodian():
    post = sx.Post()
    return components.Custodian(post.identify, None, post.ledger_pipeline)


@pytest.mark.parametrize("oracle", ORACLES)
def test_an_oracle_offered_as_a_sensor_cannot_be_bound(oracle):
    decl, world = ls.watch(), EmulatedWorld({("c1", "reading_a"): 1.0})
    with pytest.raises(AttributeError, match="claims"):
        bd.bind(decl, [oracle], Actuator(decl, world), custodian())


@pytest.mark.parametrize("oracle", ORACLES)
def test_an_oracle_offered_as_an_actuator_cannot_be_bound(oracle):
    with pytest.raises(AttributeError, match="actuate"):
        bd.bind(ls.watch(), [], oracle, custodian())


# The hold's limit: what an oracle does on its own is not the base's.


def test_an_oracle_that_writes_to_a_system_of_record_on_its_own_is_neither_seen_nor_refused():
    record = {}

    def process(scoped):
        record["written"] = "MARK-7"  # the machine behind the oracle writes, by its own means
        return ("answered",)

    ev = _evaluator(process)
    x, _ = ev.resolve(g.x0({"c1": 0}), g.ask("ana", Act("take", "c1")))
    after, v = ev.resolve(x, g.ask("ana", Act(sc.PROBE, None, {"seed": 3})))
    assert record == {"written": "MARK-7"}  # it happened, outside
    assert isinstance(v["decide.decision"], Permissible)  # the base refused nothing
    assert "MARK-7" not in repr(after) and "MARK-7" not in repr(v["raise events.events"])
    assert (
        v["verbose persistence.entries"] is not None
    )  # this rig drops the ledger; the entries are its record
    assert "MARK-7" not in repr(v["verbose persistence.entries"])
    assert after["world"] == x["world"] and after["held"].sigma == x["held"].sigma


def _evaluator(process):
    """The scoped-context rig, with its oracle process replaced by ``process``."""
    base = lx.work_queue(grants=frozenset(lx.GRANTS) | {(r, sc.PROBE, "*") for r in sc.HELD_BY})
    probe = oracles.execute(sc.PROBE, at=(None,), params=frozenset({"seed"}))
    decl = replace(base, actions=(*base.actions, probe))
    binding = lx.board(sc.QueueFloor(), decl)
    calls = components.oracle_calls(lx.MEASURES, {sc.PROBE: process})
    return Evaluator(replace(binding, binds={**binding.binds, "oracle calls": calls}), **BASE)


def test_an_execute_leaves_the_observation_and_the_assessment_as_they_were():
    ev = _evaluator(lambda scoped: ("answered",))
    x, _ = ev.resolve(g.x0({"c1": 0}), g.ask("ana", Act("take", "c1")))
    _, v = ev.resolve(x, g.ask("ana", Act(sc.PROBE, None, {"seed": 3})))
    assert v["metric evaluation.estimate"] is None and v["metric evaluation.metrics"] is None
    assert isinstance(v["metric evaluation.processed"], oracles.ProcessedResult)
    assert not any(
        isinstance(r, oracles.Answer | oracles.ProcessedResult)
        for r in (v["observation.observation"] or {}).values()
    )


def test_the_kits_own_sensor_and_actuator_bind_where_the_oracles_do_not(emulated_bind):
    decl, world = ls.watch(), EmulatedWorld({("c1", "reading_a"): 1.0})
    sensor = Sensor("world", world, {"reading_a": "reading_a"}, procedure="emulated read")
    assert isinstance(emulated_bind(decl, [sensor], Actuator(decl, world), custodian()), bd.Bound)
