"""WP37-F1c: F1's rows that waited on WP36-E4, through the node on E4's ledger; each test names its need.

Three runs of the cached CometBFT v0.38.17 on 127.0.0.1, each node started and stopped by its own PID
(WP33's ``compare.started``): the assessments (N1) and the register reading *unrecorded* (N10) on E4's
logging carrier, and the closing (N6's chain part) through the worker under (g) with its replay.
"""

import dataclasses
import hashlib

import path_b_ledger as pl
import pytest
from functional import base as ex

lg = pl.lg
ADMITTED, RUNNING = ["admitted", [], "applied"], [[["not admissible"], ["running"]]]


@pytest.fixture(scope="module")
def assessments():
    return pl.logged("assessments")


@pytest.fixture(scope="module")
def unrecorded():
    return pl.logged("unrecorded")


@pytest.fixture(scope="module")
def closing():
    return pl.closed()


def test_n1_each_assessment_is_recorded_and_read_out_of_the_export_with_json_alone(assessments):
    """C-K5 and C-P4.2: each assessment is an entry in the chain of no case, with the versions in force;
    a reader given the export and the acceptable ranges, with ``json`` alone, finds depletion out of
    its range in the second assessment only, as each reply's ``within`` says."""
    run = assessments
    assert run["status"] == 0, "\n".join(run["lines"])
    zs = [z for z in run["ledger"] if z.env.kind == "measurement"]
    assert len(zs) == 3 and {z.env.case for z in zs} == {None}
    assert all(z.env.versions == {**lg.VERSIONS, "metric vector": "1"} for z in zs)
    read = pl.assessed(lg.exported(run["ledger"]), pl.RANGES)
    assert [out for _, _, out in read] == [[], ["depletion"], []]
    replies = [o[4] for o, _, _ in run["node"] if o[4] and "depletion=" in o[4]]
    assert [" out" in r for r in replies] == [bool(out) for _, _, out in read]
    assert read[1][1]["depletion"] == pytest.approx(8.0)


def test_n1_an_altered_assessment_is_refused_by_the_reader_at_its_place(assessments):
    """The reader reads only an export whose check holds: an assessment's value altered in the text
    is named by its chain and position, never read out."""
    export = lg.exported(assessments["ledger"])
    k = next(j for j, x in enumerate(export) if '"measurement"' in x)
    bent = [*export[:k], export[k].replace("0.0", "9.0", 1), *export[k + 1 :]]
    assert pl.assessed(bent, pl.RANGES) == {None: ex.Chain(False, 0)}


@pytest.mark.parametrize(
    ("payload", "versions"),
    [({"z": 1}, None), ({"y": None}, None), ({"y": [[0.0]]}, None), ({"y": [["a", "b"]]}, None)]
    + [({"y": [[10**400, 0.0]]}, None), ({"y": [[0.0, 8.0]]}, {"extended fishery": "1"})],
)
def test_n1_a_malformed_assessment_is_refused_at_its_line(assessments, payload, versions):
    """WP35's crash rule (09:55): an assessment remade with its chain sound but no finite metric vector
    of the ranges' version is refused at its line, never read out and never a crash."""
    z = next(z for z in assessments["ledger"] if z.env.kind == "measurement")
    env = dataclasses.replace(z.env, versions=versions or z.env.versions)
    h = hashlib.sha256(lg.text(ex.Entry(env, payload)).encode()).hexdigest()
    bent = ex.Entry(dataclasses.replace(env, id=f"z-{h[:16]}", hash=h), payload)
    assert pl.assessed(lg.exported([bent]), pl.RANGES) == {("assessment",): ex.Chain(False, 0)}


def test_n6_a_queued_harvest_settles_by_its_late_receipt_before_the_closing_write(closing):
    """h1, queued under running, is settled by the actuator adapter's late receipt after the office
    writes draining: mismatch, the move stale (its check read the register's token), in a block before
    the warden's closing write; every call as the base's."""
    base, rows, _, same, _, w = closing
    assert not pl.q.compare_worker.differs(base, rows) and same
    (late, moved, block), closing_write = w.late["h1"], rows[-1]
    assert (late, moved) == ("mismatch", "stale")
    assert closing_write[1][:3] == ADMITTED and block < closing_write[2]  # settled, its block
    assert rows[3][1][:3] == ["refused", RUNNING, None]  # a new harvest under draining


def test_n6_the_closed_chain_checks_against_the_holders_anchor(closing):
    """The bay's chain ends in the closing write's entry; checked from its export against the anchor
    the holder took, it holds and meets it; with that entry dropped, the anchor shows it; the replay
    exports the same."""
    *_, (first, again), _ = closing
    export, bay = lg.exported(first.run.ledger), lg.chains(first.run.ledger)["bay"]
    assert bay[-1].env.kind == "staged" and bay[-1].payload["stage"] == "closed"
    anchor = {"bay": bay[-1].env.hash}
    assert lg.check_export(export, anchor)["bay"] == ex.Chain(True, None, True)
    dropped = [x for x in export if bay[-1].env.hash not in x]
    assert lg.check_export(dropped)["bay"].ok
    assert lg.check_export(dropped, anchor)["bay"] == ex.Chain(False, len(bay) - 2, False)
    assert lg.exported(again.run.ledger) == export


def test_n10_unrecorded_refuses_harvest_and_the_window_before_it_is_open(unrecorded):
    """The sink down for calls 2 to 5: the harvest before the monitor writes unrecorded applies, its
    log outcome cannot be determined; under unrecorded harvest is refused naming running, and the
    unguarded restock still applies unrecorded; back to running, a harvest is emitted. No result
    changes (S11, answer 4), and the entries are still committed."""
    run = unrecorded
    assert run["status"] == 0, "\n".join(run["lines"])
    node = [o for o, _, _ in run["node"]]
    assert run["said"] == ["emitted"] * 2 + ["cannot be determined"] * 4 + ["emitted"] * 2
    assert node[2][:3] == ADMITTED and node[2][4].startswith("running")  # the window
    assert node[4][:3] == ["refused", RUNNING, None] and node[4][4].startswith("unrecorded")
    assert node[5][:3] == ADMITTED and node[7][:3] == ADMITTED
    assert all(v.ok for v in lg.checked(run["ledger"]).values())
