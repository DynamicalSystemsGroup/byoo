"""WP37-F1: path B's picks through the node on the extended fishery; each test names its need.

Two runs of the cached CometBFT v0.38.17 on 127.0.0.1, each node started and stopped by its own PID
(WP33's ``compare.started``): the pause (N5, stress scenarios 7 and 8) with a listing as a query, and
the band (N2 on rung 0's declared band). Each call is compared with ``spec/``'s line by line.
"""

import path_b as pb
import pytest

RUNNING, REDUCED = [[["not admissible"], ["running"]]], "reduced"
ADMITTED = ["admitted", [], "applied"]


@pytest.fixture(scope="module")
def pause():
    return pb.played("pause")


@pytest.fixture(scope="module")
def band():
    return pb.played("band")


def outcomes(run):
    """The node's outcome for each call, after checking it is the base's, line by line."""
    base, node = run["base"], [o for o, _, _ in run["node"]]
    assert base == node, "\n".join(run["lines"])
    return node


def test_n5_reduced_refuses_harvest_in_every_case_with_its_reason(pause):
    """The register reads reduced: each case's harvest is refused, naming the regime's guard."""
    node = outcomes(pause)
    assert [o[:3] for o in node[3:5]] == [ADMITTED] * 2  # skippers at work before the pause
    refused = node[6:9]
    assert [o[:3] for o in refused] == [["refused", RUNNING, None]] * 3
    assert [pause["cases"][k] for k in (6, 7, 8)] == ["bay", "cove", "shoal"]
    assert all(o[4].startswith(REDUCED) for o in refused)  # each case read the one register


def test_n5_reduced_admits_restock_and_survey_then_running_admits_harvest(pause):
    node = outcomes(pause)
    assert node[9][:3] == ADMITTED and pause["cases"][9] == "shoal"  # restock stays
    assert node[10][:2] == ["admitted", []] and pause["cases"][10] == "cove"  # survey stays
    assert [o[:3] for o in node[14:16]] == [ADMITTED] * 2  # the register back to running
    assert node[14][4].startswith("running")


def test_stress_7_one_reading_pauses_every_case_with_no_move(pause):
    """A game-wide pause mid-season: no close_season, no move per case; one register reading."""
    labels = pause["labels"]
    assert not [x for x in labels if "close_season" in x]
    assert "outside=reduced" in labels[5]  # the office's register, carried on the survey's block
    node = outcomes(pause)
    assert [o[3] for o in node] == list(
        range(len(labels))
    )  # one index a call: none between 5 and 6
    assert [pause["cases"][k] for k in (6, 7, 8)] == ["bay", "cove", "shoal"]
    assert [o[:3] for o in node[6:9]] == [["refused", RUNNING, None]] * 3


def test_stress_8_the_listing_names_the_reduced_service_and_an_unread_register_refuses(pause):
    """The listing under reduced names the regime's guard in every case's harvest row; a register
    that cannot be read refuses harvest as cannot be determined under the MUST."""
    assert pause["status"] == 0, "\n".join(pause["lines"])  # only the known listing gap differs
    (listing, _), *_ = pause["listings"]
    harvests = {r[1]: r[2] for r in listing["rows"] if r[0] == "harvest"}
    assert set(harvests) == {"bay", "cove", "shoal"}
    assert all(("not admissible", "running") in zip(*v[0]) for v in harvests.values())
    node = outcomes(pause)
    assert node[12][:3] == ["refused", [[["cannot be determined"], ["running"]]], None]
    assert not node[12][4].startswith(("None", "reduced", "running"))  # no reading of the register


def test_a_stock_of_text_set_from_outside_gives_a_refusal_line_not_a_crash(pause):
    """The 09:55 rule: a reading that is not a number is shown as text, never raised on."""
    node = outcomes(pause)
    assert "outside=lots" in pause["labels"][16] and node[17][0] == "refused"
    assert node[17][4] == "running lots"


def test_n2_rung_0_in_the_band_harvest_is_admitted_with_a_warning_as_is_the_split_haul(band):
    """The declared band, a SHOULD guard read on the posterior: a haul into the band is admitted
    with a warning naming it; split in two, the part that lands in the band meets the same one."""
    node = outcomes(band)
    assert band["status"] == 0, "\n".join(band["lines"])
    warned = ["admitted with a warning", [], "applied"]
    assert node[2][:3] == warned and node[2][4] == "running 23 warn above_band"  # the whole haul
    assert node[3][:3] == ADMITTED  # the restock puts the stock back
    assert node[4][:3] == ADMITTED and node[4][4] == "running 23"  # the split's first part
    assert node[5][:3] == warned and node[5][4] == "running 21 warn above_band"  # its second
