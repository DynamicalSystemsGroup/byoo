"""WP37-F2, N7: a bounded quota changed inside the game while landings are queued, through the node.

One run of the cached CometBFT v0.38.17 on 127.0.0.1, its node started and stopped by its own PID
(WP33's ``compare.started``), then a replay of its stored blocks by a fresh application. Two tests
need no node: the declaration's bounds and grant.
"""

import pytest
import quota as q
from functional import base as ex


@pytest.fixture(scope="module")
def season():
    """The quota sequence through the node with the holding worker, then a replay of its blocks."""
    return q.proved()


def test_c_k1_3_set_quota_is_granted_to_the_warden_alone_at_the_open_stage():
    decl = q.Run().decl
    assert {g for g in decl.roles.grants if g[1] == "set_quota"} == {
        ("warden", "set_quota", "open")
    }
    assert "quota" in decl.scope["open"]  # C-K2.7: the open stage's write scope names it


def test_c_p2_5_the_bounds_are_a_must_guard_on_the_posterior():
    decl = q.Run().decl
    assert ("MUST", "quota_in_bounds") in decl.action("set_quota").guards
    guard = next(c for c in decl.conditions if c.name == "quota_in_bounds")
    assert guard.posterior and guard.reads == frozenset({"quota"})
    lo, hi = q.BOUNDS
    for value, held in ((lo, True), (hi, True), (lo - 1, False), (hi + 1, False)):
        belief = ex.Belief("bay", {}, {}, None, posterior={"quota": value})
        assert guard.fn(belief) is held


def test_n7_each_call_matches_the_base_line_by_line(season):
    """C-K2.3 and C-B4.6 through the node: out of bounds not admissible, a skipper not permitted."""
    base, rows, *_ = season
    assert q.compare_worker.differs(base, rows) == [], "\n".join(q.report(season))
    node = [s for _, s, _, _ in rows]
    assert node[3][:2] == ["refused", [[["not admissible"], ["quota_in_bounds"]]]]
    assert node[4][:2] == ["refused", [[["not permissible to the role"], ["set_quota"]]]]
    assert rows[5][0][2] == "queued" and node[5][2] == "applied"  # settled at its receipt


def test_n7_queued_landings_go_stale_when_the_quota_they_read_changes(season):
    """C-B5.14 and C-B1.2: each landing's write carries the quota's token its check read; the
    warden's change moves it first, so the system of record answers mismatch and each is stale."""
    _, rows, _, _, _, worker = season
    assert [rows[k][1][2] for k in (1, 2)] == ["queued", "queued"]  # no receipt within the call
    late = {key: (says, moved) for key, (says, moved, _) in worker.late.items()}
    assert late == {"h1": ("mismatch", "stale"), "h2": ("mismatch", "stale")}
    value, token = worker.world.record(("bay", "quota"))
    assert (value, token) == (8.0, 2)  # the record's version moved once, by set_quota
    assert worker.world.record(("bay", "catch"))[0] == 2.0  # h3's haul alone: h1 and h2 wrote none
    assert rows[6][1][0] == "admitted" and rows[6][1][4] == 8.0  # the next call reads the new quota


def test_n7_replay_is_exact_at_each_resolution_index(season):
    """C-B5.14, C-B5.34: a fresh application given the stored blocks gives every result again,
    index by index, reading no sensor (C-B1.4)."""
    _, _, lines, same, (first, again), _ = season
    assert same and "results, ledger, app hash: same, same, same" in lines[-1]
    assert len(first.log) == len(again.log) > 0
    assert [k for k, (a, b) in enumerate(zip(first.log, again.log)) if a != b] == []
    assert again.reads == 0 and again.run.world.missed == 0
