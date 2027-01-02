"""WP37-F1b: path B's plays through the node on the extended fishery; each test names its need.

Three runs of the cached CometBFT v0.38.17 on 127.0.0.1, each node started and stopped by its own PID
(WP33's ``compare.serving``): the band (N2), recovery (N3) and wind-down (N6, with N5's restock). The
base is ``spec/`` alone; the node runs E1b's rules on WP36-E2's estimate. Each call is compared with
the base line by line.
"""

import path_b_plays as pp
import pytest

ADMITTED, WARNED = ["admitted", [], "applied"], ["admitted with a warning", [], "applied"]


def refused(kind, name):
    return ["refused", [[[kind], [name]]], None]


def named(o):
    """Each refusal of an outcome as (kind, name)."""
    return {pair for kinds, names in o[1] for pair in zip(kinds, names, strict=True)}


@pytest.fixture(scope="module")
def band():
    return pp.played("band")


@pytest.fixture(scope="module")
def recovery():
    return pp.played("recovery")


@pytest.fixture(scope="module")
def wind_down():
    return pp.played("wind-down")


def outcomes(run, expected=()):
    """The node's outcome for each call, after checking it is the base's but where ``expected``."""
    assert run["differ"] == list(expected), "\n".join(run["lines"])
    return [o for o, _, _ in run["node"]]


def test_n2_the_band_coupling_warns_in_the_band_as_it_does_the_split_haul(band):
    """The band's edge at 25 answered by the band coupling under a SHOULD guard: a haul into the band
    is admitted with a warning naming it; split in two, the part that lands in the band meets it."""
    node = outcomes(band, [13])
    assert node[2][:3] == WARNED and node[2][4] == "running 27 green warn out_of_band"  # 27 to 24
    assert (
        node[4][:3] == ADMITTED and node[4][4] == "running 27 green"
    )  # 27 to 26: outside the band
    assert node[5][:3] == WARNED and node[5][4] == "running 26 green warn out_of_band"  # 26 to 24


def test_n2_the_agent_latches_amber_the_warning_holds_just_inside_and_clears_well_inside(band):
    """The agent's latch play: its ``latch`` move admitted under its role's grant; while amber a haul
    to 27, inside the edge, is warned; to 33, well inside, it is not; the agent clears the latch."""
    node = outcomes(band, [13])
    labels = band["labels"]
    assert "tok-steward latch" in labels[6] and node[6][:3] == ADMITTED
    assert node[8][:3] == WARNED and node[8][4] == "running 28 amber warn out_of_band"  # 28 to 27
    assert node[10][:3] == ADMITTED and node[10][4] == "running 34 amber"  # 34 to 33
    assert "tok-steward latch" in labels[11] and node[11][:3] == ADMITTED


def test_the_band_edge_above_the_floor_leaves_a_band_before_stock_guard_refuses(band):
    """On E1b's rules with E2's estimate every haul into the band is admitted; only a haul below the
    floor raises ``depletion``, and ``stock_guard`` refuses it where ``spec/``'s one rule admits it."""
    node = outcomes(band, [13])
    assert node[13][:3] == refused("improvement rule broken", "stock_guard")  # 21 to 19
    assert band["base"][13][:3] == WARNED


def test_n2_a_latch_outside_its_colours_is_cannot_be_determined_never_green():
    """C-K7.3: a latch reading no colour gives the band coupling no verdict, so its SHOULD warns."""
    c = pp.band_coupling("stock", pp.EDGE, pp.CLEAR, pp.LATCH)
    assert isinstance(c.fn({"stock": 27.0, pp.LATCH: "purple"}), pp.Undetermined)
    assert c.fn({"stock": 27.0, pp.LATCH: "green"}) is True


def test_n3_a_claim_withdrawn_the_agents_next_move_is_refused_as_not_permissible(band):
    """C-B4.5: the agent's claim withdrawn, ``identify`` gives it none; its next move is refused."""
    node = outcomes(band, [13])
    assert "tok-steward-withdrawn shoal latch" in band["labels"][15]
    assert node[15][:3] == refused("not permissible to the role", "latch")


def test_n3_a_gauge_fails_in_a_collapse_and_the_agent_moves_the_case_to_recovery(recovery):
    """The sonar out at a stock of 15: harvest refused as cannot be determined; the agent's recovery
    play moves the case to recovery, where harvest is not afforded and its restock of a depleted case
    is admitted on E1b's rules, read by the trawl alone."""
    node = outcomes(recovery)
    assert node[2][:3] == refused("cannot be determined", "stock_sighted")
    assert "tok-steward recover" in recovery["labels"][3] and node[3][:3] == ADMITTED
    assert node[4][0] == "refused" and ("not afforded", "harvest") in named(node[4])
    assert node[5][:3] == ADMITTED and node[5][4] == "15"  # 15 to 18, depletion 5 to 2


def test_n3_both_gauges_out_the_handler_holds_the_restock_for_the_warden_who_cannot_pass(recovery):
    """C-B5.24: with the trawl out as well, the agent's restock is held for the warden and not actuated; the
    warden's own restock meets the same MUST, refused as cannot be determined."""
    node = outcomes(recovery)
    for o in node[7:9]:
        assert o[0] == "refused" and o[2] is None
        assert ("cannot be determined", "trawl_reads") in named(o)
    assert recovery["labels"][8].startswith("restock")  # the warden, the default credential
    assert len(recovery["held"]) == 2 and all("held for the warden" in h for h in recovery["held"])


def test_n3_n6_the_agents_plays_are_offered_in_its_listing_by_stage(recovery, wind_down):
    """C-P6.5 through the node: the agent's rows at the recovery stage carry the recovery play there,
    and at the open stage its latch, recovery and wind-down plays, in declared order."""
    texts = [p.text for p in pp.PLAYS]

    def offered(run, case):
        (listing, _), *_ = run["listings"]
        return {tuple(texts.index(t) for t in r[-1]) for r in listing["rows"] if r[1] == case}

    assert recovery["status"] == 0 and wind_down["status"] == 0, "\n".join(wind_down["lines"])
    assert offered(recovery, "bay") == {(3,)}
    assert offered(wind_down, "bay") == {(0, 1, 2)}


def test_n6_draining_refuses_harvest_and_the_agent_closes_each_case_in_order(wind_down):
    """The wind-down play: under *reduced* the depleted bay's restock is admitted on E1b's rules (N5);
    under *draining* harvest is refused naming ``running``; the agent closes each case, and a closed
    case, with no write scope, affords no restock."""
    node = outcomes(wind_down)
    assert node[3][:3] == refused("not admissible", "running")
    assert node[4][:3] == ADMITTED and node[4][4] == "17"  # 17 to 20, depletion 3 to 0
    assert node[6][:3] == refused("not admissible", "running") and node[6][4].startswith("draining")
    assert [o[:3] for o in node[7:9]] == [ADMITTED] * 2
    assert node[9][0] == "refused" and ("not afforded", "restock") in named(node[9])
