"""The region judge judges a state once, whatever kinds the state holds: its digest is that of the content.

`RegionJudge` judges the state before whole once per state and keeps the verdict under the digest of the stage and the
records (`_digest`, which is the version the port writes). The step hands it a copy of the port's state at every trial,
and a copy is made of new objects: a deque, or a set of tuples, which the digest wrote by the identity of the object, had a
new digest each time, so the state was judged whole again at every trial (`whole_runs` went from 1 to 3 after three
trials: the probe `judge_cache.py` of the A18b review). The digest is a function of the content, so the state is
judged once.
"""

from __future__ import annotations

import json
from collections import OrderedDict, defaultdict, deque

import pytest
from shelf_rdf import ONTOLOGY, OPERATIONS, REGISTRY, SEED, SHAPES, graph_of, name_of

from byoo.step import InMemoryTrialPort, Judgement, RegionJudge, Request, Step, TrialCopy
from byoo.step.judge import _digest

EDIT = Request(
    "edit",
    "Kim",
    "keeper",
    {},
    {"set": {"e": {"type": "book", "on": "s2", "title": "E", "status": "open"}}},
)


class LoudSet(set):
    def __iter__(self):
        raise RuntimeError("the iteration of a subclass ran")


NOTES = {
    "a deque": lambda: deque([1, "a", (2, 3)]),
    "a deque with a bound": lambda: deque([1, 2], maxlen=3),
    "a deque of mappings": lambda: deque([{"k": [1]}, {"j": (2,)}]),
    "a set of tuples": lambda: {(1, 2), (3, 4)},
    "a frozen set of tuples": lambda: frozenset({(1, 2), (3, 4)}),
    "a set of whole numbers that collide": lambda: {1, 9, 17, 25},
    "a set of texts": lambda: {"a", "b", "c"},
    "a byte array": lambda: bytearray(b"ab"),
    "an ordered mapping": lambda: OrderedDict([("b", 1), ("a", 2)]),
    "a default mapping": lambda: defaultdict(list, k=[1]),
    "a tuple key": lambda: {("a", "b"): 1, ("c",): 2},
    "a subclass of a set": lambda: LoudSet({(1, 2)}),
    "a plain list": lambda: [1],
}


def judge():
    return RegionJudge(REGISTRY, SHAPES, graph_of, name_of=name_of)


def held(note):
    records = json.loads(json.dumps(SEED))
    records["a"]["note"] = note
    return records


@pytest.mark.parametrize("name", NOTES)
def test_the_state_before_is_judged_whole_once_over_three_trials(name):
    j = judge()
    port = InMemoryTrialPort(stage="", records=held(NOTES[name]()))
    step = Step(ONTOLOGY, port, operations=OPERATIONS, judge=j)
    for _ in range(3):
        step.trial(EDIT)
    assert j.whole_runs == 1


@pytest.mark.parametrize("name", NOTES)
def test_the_state_before_is_judged_whole_once_over_two_trials_and_the_landing_of_the_same_request(
    name,
):
    j = judge()
    port = InMemoryTrialPort(stage="", records=held(NOTES[name]()))
    step = Step(ONTOLOGY, port, operations=OPERATIONS, judge=j)
    step.trial(EDIT)
    step.trial(EDIT)
    assert j.whole_runs == 1
    step.land(EDIT)
    assert j.whole_runs == 1


@pytest.mark.parametrize("name", NOTES)
def test_the_judge_keeps_the_verdict_of_a_state_before_that_is_a_copy_of_another(name):
    j = judge()
    after = TrialCopy("", json.loads(json.dumps(SEED)))
    port = InMemoryTrialPort(stage="", records=held(NOTES[name]()))
    for _ in range(3):
        assert isinstance(j(port.copy(), after), Judgement)
    assert j.whole_runs == 1


@pytest.mark.parametrize("name", NOTES)
def test_the_digest_of_a_state_is_that_of_a_copy_of_it_and_the_version_the_port_writes(name):
    port = InMemoryTrialPort(stage="", records=held(NOTES[name]()))
    first = _digest(TrialCopy(port.stage, port.records))
    assert _digest(port.copy()) == first
    assert _digest(port.copy()) == first
    assert port.version() == first
