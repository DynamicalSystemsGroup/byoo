"""Two states that are not the same state do not share a judgment.

`RegionJudge` judges the state before whole once and keeps the verdict under the digest of the state (`_digest`, the
version the port writes). When two different states had one version, the second took the verdict of the first without
being judged: a verdict nobody gave. Each pair of `step_version_pairs.PAIRS` is held as the `note` of a record in two
ports; one judge sees both, and the state before is judged whole twice (`whole_runs` 2); the judge keeps the verdict of
the last state only, so a state seen twice in a row is judged once.
"""

from __future__ import annotations

import json

import pytest
from shelf_rdf import ONTOLOGY, OPERATIONS, REGISTRY, SEED, SHAPES, graph_of, name_of
from step_version_pairs import PAIRS

from byoo.step import InMemoryTrialPort, RegionJudge, Request, Step

EDIT = Request(
    "edit",
    "Kim",
    "keeper",
    {},
    {"set": {"e": {"type": "book", "on": "s2", "title": "E", "status": "open"}}},
)
# a copy of a cycle that runs through a tuple is not made (a tuple is made whole): that pair is the version's alone
JUDGED = [p for p in PAIRS if "through a tuple" not in p[0]]


def judge():
    return RegionJudge(REGISTRY, SHAPES, graph_of, name_of=name_of)


def trial(j, note):
    records = json.loads(json.dumps(SEED))
    records["a"]["note"] = note
    port = InMemoryTrialPort(stage="", records=records)
    Step(ONTOLOGY, port, operations=OPERATIONS, judge=j).trial(EDIT)


@pytest.mark.parametrize(("label", "make_a", "make_b"), JUDGED, ids=[p[0] for p in JUDGED])
def test_two_states_that_differ_in_a_kind_are_judged_twice(label, make_a, make_b):
    j = judge()
    trial(j, make_a())
    trial(j, make_b())
    assert j.whole_runs == 2


@pytest.mark.parametrize(("label", "make_a", "make_b"), JUDGED, ids=[p[0] for p in JUDGED])
def test_a_state_seen_twice_in_a_row_is_judged_once_and_the_other_once(label, make_a, make_b):
    j = judge()
    for make in (make_a, make_a, make_b, make_b):
        trial(j, make())
    assert j.whole_runs == 2
