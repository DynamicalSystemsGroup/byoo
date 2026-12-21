"""WP5f R-12: the checked region is widened over both states, so that what a change took away and what it put in
are both reached.

An edge that exists only in the state before (a reference that was dropped) or only in the state after (one that was
added) is the edge of a record that changed, so that record is touched; the records it joins are neighbours of the
change. A region widened over the state after alone would miss the record a reference was moved away from; one
widened over the state before alone would miss the record it was moved to; either record's own neighbours (at a
reach of 2) are missed with it. Each case is tested directly, so that a region that drops either state is red.
"""

from rdflib import RDF, Graph, Namespace
from scat_tools.checks.problem import REGISTRY

from byoo.domain.region import checked_region

EX = Namespace("urn:example:region:")


def state(points_to) -> Graph:
    """T is a record that refers to one record; each of P, Q has a neighbour of its own (P2, Q2)."""
    g = Graph()
    for n in (EX.T, EX.P, EX.Q, EX.P2, EX.Q2):
        g.add((n, RDF.type, EX.Record))
    g.add((EX.T, EX.refers, points_to))
    g.add((EX.P, EX.refers, EX.P2))
    g.add((EX.Q, EX.refers, EX.Q2))
    return g


BEFORE, AFTER = state(EX.P), state(EX.Q)


def test_what_is_touched_is_the_record_that_was_re_pointed_and_nothing_else():
    region = checked_region(REGISTRY, BEFORE, AFTER)
    assert region.touched == {EX.T}


def test_one_hop_reaches_where_the_edge_pointed_before_and_where_it_points_after():
    around = checked_region(REGISTRY, BEFORE, AFTER).around[1]
    assert EX.P in around, (
        "the record the reference was moved away from (an edge of the state before only)"
    )
    assert EX.Q in around, "the record it was moved to (an edge of the state after only)"
    assert EX.P2 not in around and EX.Q2 not in around


def test_two_hops_reach_the_neighbours_of_both():
    around = checked_region(REGISTRY, BEFORE, AFTER).around[2]
    assert {EX.P, EX.Q, EX.P2, EX.Q2} <= around


def test_the_widening_does_not_depend_on_the_direction_of_the_change():
    went = checked_region(REGISTRY, BEFORE, AFTER)
    back = checked_region(REGISTRY, AFTER, BEFORE)
    assert went.touched == back.touched
    assert dict(went.around) == dict(back.around)
