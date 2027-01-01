"""C5's checks: several cases and actors, n from the index, the count rule, the clock item's stand-in, R-1."""

import json

import c5
import carrier
import compare
import drive
import pytest
from app import fishery_app as fa
from sequences import harbour
from tendermint.abci import types_pb2 as abci


def play_in_process(app, groups, rows=None):
    """Each call's outcome, the application called as the node calls it, a block per transaction;
    a call entry refused is its line (``carrier.in_process``), kept with the others in ``rows``."""
    found = carrier.in_process(app, [txs for group in groups for _, txs in group])
    (rows if rows is not None else []).extend(found)
    return [o for o, *_ in found]


def tx(step):
    return c5.calls(harbour.GAME, [step])[0][0][1][-1]


def test_n_from_the_index_gives_wp33s_base_column_on_the_fishery_base_and_node_alike():
    game, steps = drive.load("fishery.fixed")
    assert c5.on_base(game, steps) == compare.on_base()
    assert play_in_process(c5.C5App(game), c5.calls(game, steps)) == compare.on_base()


def test_each_call_names_its_case_and_actor_and_a_receipt_its_case():
    game, steps = drive.load("harbour.cases")
    (group,) = c5.calls(game, steps)
    label, txs = group[5]
    assert [fa.decode(t)[0] for t in txs] == ["receipt", "outside", "request"]
    assert json.loads(txs[0])["receipt"]["case"] == "bay" != json.loads(txs[-1])["request"]["case"]
    assert json.loads(txs[-1])["request"]["actor"] == "ben"  # tok-ben's, dropped at entry
    assert label == "harvest 2 c2 cove ben outside=bay +done(bay:h1)"
    assert [len(g) for g in c5.calls(*drive.load("harbour.counted"))] == [3, 3, 4, 2]
    for name in harbour.COUNT:  # grouped calls are known by their hashes: none sent twice
        sent = [txs[-1] for g in c5.calls(*drive.load(f"harbour.{name}")) for _, txs in g]
        assert len(set(sent)) == len(sent)


def test_several_cases_and_actors_on_the_base_and_in_the_application():
    game, steps = drive.load("harbour.cases")
    base = c5.on_base(game, steps)
    assert [r[2] for r in base[2:5]] == [
        "queued",
        "applied",
        None,
    ]  # h1 on two cases; ben's h1 on bay
    assert base[4][1] == [[["not permissible to the role"], ["harvest"]]]  # spec/'s form (C-B5.26)
    assert (
        base[6][2] == "applied" and base[7][4] == 20.0
    )  # settled by a receipt sent with cove's call
    rows = []
    node = play_in_process(c5.C5App(game), c5.calls(game, steps), rows)
    again = carrier.without(lambda s: c5.on_base(game, s), steps)
    assert set(compare.differs(base, node)) == carrier.known(base, rows, again) == {8, 9}


def test_the_count_rule_holds_a_batch_until_its_count_and_the_item_meeting_it_closes_it():
    app = c5.C5App(harbour.GAME, count=3)
    two = [tx(harbour._h(1.0)), tx(harbour._h(2.0))]
    assert app.prepare_proposal(abci.RequestPrepareProposal(txs=two)).txs == []
    four = [
        *two,
        json.dumps({"unreachable": True}).encode(),
        tx(harbour._h(3.0)),
        tx(harbour._h(4.0)),
    ]
    assert list(app.prepare_proposal(abci.RequestPrepareProposal(txs=four)).txs) == four[:4]
    ok = app.process_proposal(abci.RequestProcessProposal(txs=four[:4])).status
    short = app.process_proposal(abci.RequestProcessProposal(txs=two)).status
    assert (ok, short) == (abci.ResponseProcessProposal.ACCEPT, abci.ResponseProcessProposal.REJECT)


def test_on_the_clock_item_a_job_at_its_bound_closes_its_batch_and_is_read_from_the_block():
    app = c5.C5App(harbour.GAME, count=3, clock=True, oracle=harbour.Oracle())
    pooled = [tx(harbour._h(2.0)), tx(harbour._s(50.0)), tx(harbour._h(1.0))]
    block = list(app.prepare_proposal(abci.RequestPrepareProposal(txs=pooled)).txs)
    (kind, item), rest = app._decode(block[0]), block[1:]
    assert kind == "clock" and rest == pooled[:2]  # closed at the survey, not at the count
    assert item["answers"] == {c5.digest(pooled[1]): None}
    accept = abci.ResponseProcessProposal.ACCEPT
    assert app.process_proposal(abci.RequestProcessProposal(txs=block)).status == accept
    assert app.process_proposal(abci.RequestProcessProposal(txs=rest)).status != accept
    app.oracle = c5.Refuses()  # FinalizeBlock reads the block, never the oracle
    for t in [*OPENED, *block]:
        result = app.finalize_block(abci.RequestFinalizeBlock(txs=[t])).tx_results[-1]
    assert json.loads(result.data)["outcome"][4] == "cannot be determined"


OPENED = [tx(step) for step in harbour.OPEN]


def test_as_it_stands_the_oracle_is_asked_in_finalize_block_and_a_warm_ask_answers():
    oracle = harbour.Oracle()
    app, steps = c5.C5App(harbour.GAME, oracle=oracle), harbour.SEQUENCES["jobs"]
    rows = play_in_process(app, c5.calls(harbour.GAME, steps))
    assert [r[4] for r in rows[2:]] == [6.0, "cannot be determined", None, "cannot be determined"]
    assert rows == c5.on_base(harbour.GAME, steps) and oracle.asked == {3.0: 1, 30.0: 1, 40.0: 1}
    again = play_in_process(c5.C5App(harbour.GAME, oracle=oracle), c5.calls(harbour.GAME, steps))
    assert [r[4] for r in again[2:]] == [6.0, 60.0, None, 80.0]  # a replay asks again (F-7)


@pytest.mark.parametrize("held", [False, True])
def test_r1_one_altered_outcome_or_a_held_call_makes_that_line_alone_differ(held):
    game, steps = drive.load("harbour.cases")
    labels = [label for g in c5.calls(game, steps) for label, _ in g]
    base = c5.on_base(game, steps)
    node = [([*row], k + 2, k) for k, row in enumerate(base)]
    assert c5.report(labels, base, node)[1] == 0
    node[3] = (None, None, None) if held else ([*base[3][:2], "stale", *base[3][3:]], 5, 3)
    lines, status = c5.report(labels, base, node)
    assert [k for k, line in enumerate(lines[2:-2]) if "DIFFERS" in line] == [3] and status == 1
    assert lines[-1].endswith("held, never committed: [4]") == held
    assert c5.report(labels, base, node, [4])[0][-1].count("held past their group: [4]") == 1
