"""WP35-M7d's checks: the listing answered as an ABCI query and compared with spec/'s (C-B5.3, C-B5.37)."""

import copy
import json

import pytest
import queries
from sequences import listings, review_desk
from tendermint.abci import types_pb2 as abci

NAMES = ["dock_gate", "review_desk", "plays"]


def on_app(name):
    """Each call's outcome and each listing from ``ListingApp``, called as the node calls it."""
    game, steps, credential = queries.load(name)
    calls, points = queries.split(steps)
    plan = queries.actors.calls(game, calls, credential)
    app, rows, listings, height = queries.ListingApp(game), [], [], 0
    for k, who in [*points, (len(plan), None)]:
        for _, txs in plan[len(rows) : k]:
            for tx in txs:
                height += 1
                block = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx], height=height))
                app.commit(abci.RequestCommit())
            rows.append(json.loads(block.tx_results[0].data)["outcome"])
        if who is not None:
            got = app.query(abci.RequestQuery(path=queries.PATH, data=who.encode()))
            assert (got.code, got.height) == (0, height)
            listings.append(json.loads(got.value))
    return app, rows, listings


@pytest.mark.parametrize("name", NAMES)
def test_the_application_answers_each_listing_as_the_base_gives_it_at_that_point(name):
    game, steps, credential = queries.load(name)
    calls, points = queries.split(steps)
    _, rows, listings = on_app(name)
    base, lists = (
        queries.actors.on_base(game, calls, credential),
        queries.on_base(game, calls, points, credential),
    )
    assert rows == base
    gap = [[r for r in x["rows"] if r[0] == "a_y"] for x in (*lists, *listings)]
    assert [[r for r in x["rows"] if r[0] != "a_y"] for x in listings] == [
        [r for r in x["rows"] if r[0] != "a_y"] for x in lists
    ]  # the assessment's row is the known spec/ gap (C-B5.3), apart below
    labels = [label for label, _ in queries.actors.calls(game, calls, credential)]
    node = [(o, k + 2, k) for k, o in enumerate(rows)]
    lines, status = queries.report(
        game, labels, base, node, points, lists, [(x, 1) for x in listings]
    )
    odd = [line for line in lines if "DIFFERS" in line]
    assert status == 0 and len(odd) == sum(map(len, gap)) // 2
    assert all(line.startswith("  a_y") and queries.KNOWN in line for line in odd)


@pytest.mark.parametrize("who", ["tok-rae", "tok-ed", "tok-ann", "tok-zed"])
def test_the_nodes_listing_calls_no_oracle_where_spec_s_calls_the_measures(monkeypatch, who):
    calls = []
    real = review_desk.outstanding
    monkeypatch.setattr(review_desk, "outstanding", lambda cases: calls.append(1) or real(cases))
    app = queries.ListingApp(queries.load("review_desk")[0])
    got = json.loads(app.query(abci.RequestQuery(path=queries.PATH, data=who.encode())).value)
    assert calls == []
    queries.listing.evaluate(app.binding, app.fixed, who)  # spec/'s own listing, for the count
    assert len(calls) == (who == "tok-ed")
    if who == "tok-ed":
        (a_y,) = [r for r in got["rows"] if r[0] == "a_y"]
        assert (a_y[2], a_y[5], a_y[7]) == ("allowed", ["metric evaluation"], None)


def test_a_query_takes_no_index_changes_no_state_and_an_unknown_path_is_refused():
    app, _, _ = on_app("review_desk")
    before = (app.app_hash(), app.seq, app.run.x["held"].n)
    for who in ("tok-ed", "tok-rae", "tok-zed"):
        app.query(abci.RequestQuery(path=queries.PATH, data=who.encode()))
    assert (app.app_hash(), app.seq, app.run.x["held"].n) == before
    assert app.query(abci.RequestQuery(path="/case", data=b"m1")).code == 1


def test_the_query_reads_the_state_the_last_commit_left_not_the_block_being_finalized():
    game, _, credential = queries.load("review_desk")
    app = queries.ListingApp(game)
    plan = queries.actors.calls(game, [("request_revision", {})], credential)
    app.finalize_block(abci.RequestFinalizeBlock(txs=plan[0][1], height=1))
    ask = abci.RequestQuery(path=queries.PATH, data=b"tok-rae")
    assert [r[:2] for r in json.loads(app.query(ask).value)["rows"]] == [
        ["report", "m1"],
        ["report", "m2"],
    ]
    app.commit(abci.RequestCommit())
    assert [r[:2] for r in json.loads(app.query(ask).value)["rows"]] == [["report", "m2"]]


def test_each_role_sees_its_own_actions_and_each_row_the_plays_that_meet_it_in_declared_order():
    game, steps, credential = queries.load("review_desk")
    rae, ed, ann, zed, *_ = queries.on_base(game, *queries.split(steps), credential)
    referee = "Read the manuscript and give one verdict."
    assert [(r[0], r[1], r[-1]) for r in rae["rows"]] == [
        ("report", c, [referee]) for c in ("m1", "m2")
    ]
    assert {r[0] for r in ed["rows"]} == {"advise", "request_revision", "decide", "a_y"}
    assert [r[-1] for r in ed["rows"] if r[0] == "a_y"] == [[]]  # a row of no case: no stage's play
    assert [(r[0], r[1], r[-1]) for r in ann["rows"]] == [("submit", "m3", [])]
    assert zed == {"actor": None, "n": 0, "rows": []}
    game, steps, credential = queries.load("plays")
    rae, ed, ann, revised = queries.on_base(game, *queries.split(steps), credential)
    number = {p.text: k for k, p in enumerate(listings.PLAYS, 1)}
    assert {tuple(number[t] for t in r[-1]) for r in rae["rows"]} == {(1, 2, 3, 5)}
    assert [tuple(number[t] for t in r[-1]) for r in ed["rows"] if r[0] == "a_y"] == [(1, 4)]
    assert [tuple(number[t] for t in r[-1]) for r in ann["rows"]] == [(1,)]
    assert [r[1] for r in revised["rows"]] == ["m2"]  # at revision the referee holds no grant
    two = [queries.on_base(g, *queries.split(s), c)[:2] for g, s, c in map(queries.load, NAMES[1:])]
    assert [[r[:6] for r in x["rows"]] for x in two[0]] == [
        [r[:6] for r in x["rows"]] for x in two[1]
    ]


def test_r1_altering_one_row_of_one_listing_makes_that_line_and_only_it_differ():
    game, steps, credential = queries.load("review_desk")
    calls, points = queries.split(steps)
    base, lists = (
        queries.actors.on_base(game, calls, credential),
        queries.on_base(game, calls, points, credential),
    )
    labels = [label for label, _ in queries.actors.calls(game, calls, credential)]
    node = [(o, k + 2, k) for k, o in enumerate(base)]
    heights = [(copy.deepcopy(x), 1) for x in lists]
    lines, status = queries.report(game, labels, base, node, points, lists, heights)
    assert status == 0 and not any("DIFFERS" in line for line in lines)
    heights[1][0]["rows"][2][2] = "allowed"  # the editor's decide on m1, refused, altered
    lines, status = queries.report(game, labels, base, node, points, lists, heights)
    assert status == 1 and [line.split("|")[0].strip() for line in lines if "DIFFERS" in line] == [
        "decide m1"
    ]
