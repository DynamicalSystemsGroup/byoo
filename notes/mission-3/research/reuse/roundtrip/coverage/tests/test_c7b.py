"""C7b's checks: identity bound to entry by a keyed tag (C-B5.2), and a failed identification refused
at entry with no index, its lines tagged as F-4's known spec/ gap (C-B5.29)."""

import json
import secrets

import actors
import c5
import c6
import carrier
import compare
import drive
import drive_entry
import pytest
from tendermint.abci import types_pb2 as abci


def forged_from(tx, **claimed):
    """An entered request with a claimed actor or roles: its tag no longer holds."""
    request = json.loads(tx)["request"] | claimed
    return json.dumps({"request": request}).encode()


def test_c_b5_2_a_forged_direct_submission_is_refused_at_checktx_through_the_node():
    game, steps = drive.load("gating.index")
    plan = c6.calls(game, steps)
    good = plan[0][1][-1]  # cy's call, tagged by entry under the run's key
    forged = forged_from(plan[1][1][-1], actor="https://id.test#cy", roles=["runs the call"])
    bare = json.dumps(
        {"request": {k: v for k, v in json.loads(forged)["request"].items() if k != "tag"}}
    )
    wp33 = c6.named(game, steps)[0][1][-1]  # WP33's form, carrying its credential (C-B4.4)
    with compare.serving(carrier.Carrier(game)) as home:
        for tx in (forged, bare.encode(), wp33):  # straight to the node's RPC, past entry
            got = compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{tx.hex()}")
            assert (got["code"], got["log"]) == (carrier.UNTAGGED, carrier.FORGED)
        got = compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{good.hex()}")
        assert got["check_tx"]["code"] == got["tx_result"]["code"] == 0


def test_proposals_hold_only_tagged_requests_and_another_runs_key_is_refused():
    game, steps = drive.load("gating.index")
    good = c6.calls(game, steps)[0][1][-1]
    c5_game, c5_steps = drive.load("harbour.cases")
    c5_good = next(t for g in c5.calls(c5_game, c5_steps) for _, t in g if b'"request"' in t[-1])[
        -1
    ]
    worker, w_steps = drive.load("gating.worker")
    apps = [(carrier.Carrier(game), good), (c5.C5App(c5_game), c5_good)]
    apps.append((c6.GameWorkerApp(worker), c6.calls(worker, w_steps)[0][1][-1]))
    for app, tx in apps:  # the carrier, C5's and the worker's
        forged = forged_from(tx, actor="https://id.test#zed")
        bare = json.dumps(
            {"request": {k: v for k, v in json.loads(tx)["request"].items() if k != "tag"}}
        )
        for bad in (forged, bare.encode()):
            status = app.process_proposal(abci.RequestProcessProposal(txs=[bad])).status
            assert status == abci.ResponseProcessProposal.REJECT
            ask = abci.RequestPrepareProposal(txs=[bad], max_tx_bytes=1 << 20)
            assert list(app.prepare_proposal(ask).txs) == [] and app.seq == 0
    other = carrier.Carrier(game, key=secrets.token_bytes(32))
    assert other.check_tx(abci.RequestCheckTx(tx=good)).code == carrier.UNTAGGED
    assert carrier.KEY.hex().encode() not in good and carrier.KEY not in good  # no key in a block
    # a committed block is trusted (the ACE's revised call): FinalizeBlock resolves without the key
    (r,) = other.finalize_block(abci.RequestFinalizeBlock(txs=[good])).tx_results
    assert r.code == 0 and json.loads(r.data)["seq"] == 0


def test_c_b5_29_a_failed_identification_is_refused_at_entry_and_takes_no_index():
    game, steps = drive.load("gating.index")
    plan = c6.calls(game, steps)
    assert [carrier.refusal(t[-1]) for _, t in plan][6:8] == [
        [["credential not verified"], ["credential"]],
        [["authority unreachable"], ["credential"]],
    ]
    rows = carrier.in_process(carrier.Carrier(game), [t for _, t in plan])
    assert [r[1] for r in rows][6:8] == ["entry"] * 2 and rows[8][2] == 6  # no index taken
    base = c6.on_base(game, steps)
    assert carrier.known(base, rows) == {6, 7, 8, 9, 10, 11, 12}  # the refusals, then n alone


def test_the_known_gap_sets_exit_0_for_exactly_its_lines():
    game, steps = drive.load("gating.index")
    plan, base = c6.calls(game, steps), c6.on_base(game, steps)
    rows = carrier.in_process(carrier.Carrier(game), [t for _, t in plan])
    lines, status = carrier.report([label for label, _ in plan], base, rows)
    assert status == 0 and lines[-1] == "13 calls, 7 differ (7 the known spec/ gap, F-4)"
    assert all(carrier.KNOWN in line for line in lines[8:15])
    o, h, s = rows[9]
    rows[9] = (["refused", [], None, o[3], None], h, s)  # one altered line: it alone counts (R-1)
    lines, status = carrier.report([label for label, _ in plan], base, rows)
    assert status == 1 and lines[-1] == "13 calls, 7 differ (6 the known spec/ gap, F-4)"
    assert carrier.KNOWN not in lines[11]


def test_an_entry_refusal_is_known_with_a_state_reading_and_not_with_a_ledger_entry():
    game, steps, credential = actors.load("dock_gate.calls")  # the base reads the badges: a state
    plan, base = actors.calls(game, steps, credential), actors.on_base(game, steps, credential)
    rows = carrier.in_process(carrier.Carrier(game), [t for _, t in plan])
    assert (
        base[0][4] == "-/-" and rows[0][0][4] is None and carrier.known(base, rows) == {*range(10)}
    )
    game, steps = drive.load("tender.bids")  # the base records a refusal entry: F-6, the node's
    plan, base = drive_entry.calls(game, steps), drive_entry.on_base(game, steps)
    rows = carrier.in_process(carrier.Carrier(game), [t for _, t in plan])
    assert base[5][4] == "refusal e05cc3<3cf808" and carrier.recorded(base[5][4])
    assert 5 not in carrier.known(base, rows) and not carrier.recorded("revision")


@pytest.mark.parametrize("name", ["tender.bids", "route_choice_entry.refused"])
def test_a_line_checktx_refused_is_no_known_line_and_the_report_counts_it(name):
    game, steps = drive.load(name)
    plan, base = drive_entry.calls(game, steps), drive_entry.on_base(game, steps)
    rows = carrier.in_process(carrier.Carrier(game), [t for _, t in plan])
    lines, status = carrier.report([label for label, _ in plan], base, rows)
    assert status == 1 and not any(carrier.KNOWN in line for line in lines[-4:-2])  # CheckTx's
