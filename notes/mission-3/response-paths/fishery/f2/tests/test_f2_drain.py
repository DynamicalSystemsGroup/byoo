"""WP37-F2b, N8's first part: the drain guard on each write, reading F1's register, through the node.

Two runs of the cached CometBFT v0.38.17 on 127.0.0.1, each node started and stopped by its own PID
(WP33's ``compare.started``): the drain with a listing as a query, every write guarded; and a landing
queued before the drain, on the worker under (g), with the recovery move spared. Each call is
compared with ``spec/``'s line by line.
"""

import drain as dr
import pytest

DRAINING = [[["not admissible"], ["not_draining"]]]
UNKNOWN = [[["cannot be determined"], ["not_draining"]]]
ADMITTED = ["admitted", [], "applied"]


@pytest.fixture(scope="module")
def drained():
    return dr.played()


@pytest.fixture(scope="module")
def queued():
    return dr.proved()


def outcomes(run):
    """The node's outcome for each call, after checking it is the base's, line by line."""
    base, node = run["base"], [o for o, _, _ in run["node"]]
    assert base == node, "\n".join(run["lines"])
    return node


def test_n8_the_drain_guard_is_a_must_on_each_write_and_no_read():
    decl = dr.Run().decl
    writes = {a.name for a in decl.actions if a.kind == "write"}
    assert writes == {"open_season", "harvest", "restock", "close_season", "set_quota"}
    guarded = {a.name for a in decl.actions if ("MUST", "not_draining") in a.guards}
    assert guarded == writes
    assert ("MUST", "not_draining") not in dr.Run(dr.SPARED).decl.action("restock").guards
    guard = next(c for c in decl.conditions if c.name == "not_draining")
    assert guard.reads == frozenset({dr.pb.KIND})  # F1's one build of regime


def test_n8_draining_refuses_each_write_with_its_reason_in_every_stage(drained):
    """The register reads draining: harvest, restock, set_quota and close_season at the open stage,
    and open_season where the case has none, each refused naming the drain guard."""
    node = outcomes(drained)
    assert [o[:3] for o in node[:3]] == [ADMITTED] * 3  # at work before the drain
    assert drained["actions"][4:9] == [
        *("harvest", "restock", "set_quota", "close_season", "open_season")
    ]
    assert [o[:3] for o in node[4:9]] == [["refused", DRAINING, None]] * 5
    assert all(o[4] == "draining" for o in node[4:9])  # each read the one register
    assert drained["cases"][8] == "shoal"


def test_n8_reads_are_returned_while_draining_and_running_admits_writes_again(drained):
    node = outcomes(drained)
    assert node[9][:2] == ["admitted", []] and drained["cases"][9] == "cove"  # the survey
    assert [o[:3] for o in node[15:17]] == [ADMITTED] * 2  # harvest, close_season
    assert node[15][4] == "running"


def test_n8_the_listing_names_the_drain_guard_in_each_write_row(drained):
    """Each write row of the warden's listing under draining is refused naming the drain guard,
    in each case it lists; no other row names it."""
    assert drained["status"] == 0, "\n".join(drained["lines"])  # only the known listing gap
    (listing, _), *_ = drained["listings"]
    decl = dr.Run().decl
    kinds = {a.name: a.kind for a in decl.actions}
    writes = [r for r in listing["rows"] if kinds.get(r[0]) == "write"]
    assert {r[0] for r in writes} == set(kinds) - {"survey"}
    assert all(("not admissible", "not_draining") in zip(*r[2][0]) for r in writes)
    others = [r[2] for r in listing["rows"] if kinds.get(r[0]) != "write"]
    assert others and all(v == "allowed" or "not_draining" not in v[0][1] for v in others)


def test_n8_a_register_unread_or_of_no_known_reading_refuses_as_cannot_be_determined(drained):
    """C-B5.9 under the MUST; the 09:55 rule: a register of text it does not know gives a refusal
    line, not a crash."""
    node = outcomes(drained)
    assert "outside=lots" in drained["labels"][10] and node[11][:3] == ["refused", UNKNOWN, None]
    assert node[11][4] == "lots"
    assert "outside=None" in drained["labels"][12] and node[13][:3] == ["refused", UNKNOWN, None]
    assert node[13][4] is None


def test_n8_a_landing_queued_before_the_drain_settles_by_its_late_receipt(queued):
    """The guard never reaches an admitted move: h1, queued under running, is settled by the actuator
    adapter's late receipt while the register reads draining (C-B1.14, C-B5.27), stale, since its
    check read the register's token (C-B5.14)."""
    base, rows, _, same, _, worker = queued
    assert dr.q.compare_worker.differs(base, rows) == [], "\n".join(dr.report(queued))
    node = [s for _, s, _, _ in rows]
    assert rows[1][1][2] == "queued"  # h1: no receipt within its call
    assert node[3][:2] == ["refused", DRAINING]  # a new landing under draining
    assert node[4][:3] == ADMITTED and node[4][4] is None  # spared: it reads no register
    (says, moved, _), *more = worker.late.values()
    assert not more and list(worker.late) == ["h1"]
    assert (says, moved) == dr.LATE
    assert node[6][:3] == ADMITTED and node[6][4] == "running"
    assert same  # a fresh application given the stored blocks gives every result again


def test_n8_a_write_to_the_register_alone_makes_a_queued_move_stale():
    """h1 held; the register set draining, then running; cove's open_season releases h1, and it goes
    stale (C-B5.14). The control, with nothing moved, applies it."""
    for steps, late in ((dr.MOVED, ("mismatch", "stale")), (dr.STILL, ("done", "applied"))):
        base, rows, _, _, _, worker = season = dr.proved(steps)
        assert dr.q.compare_worker.differs(base, rows) == [], "\n".join(dr.report(season, steps))
        assert {k: v[:2] for k, v in worker.late.items()} == {"h1": late}
