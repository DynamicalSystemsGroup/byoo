"""C7b's checks: identity bound to entry by a keyed tag (C-B5.2), and a failed identification refused
at entry with no index, its lines tagged as F-4's known spec/ gap (C-B5.29)."""

import json
import secrets

import actors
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


def test_finalize_block_refuses_an_untagged_request_with_no_index_and_another_runs_key_is_refused():
    game, steps = drive.load("gating.index")
    app, good = carrier.Carrier(game), c6.calls(game, steps)[0][1][-1]
    forged = forged_from(good, actor="https://id.test#ana")
    (r,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[forged])).tx_results
    assert (r.code, r.log, app.seq) == (carrier.UNTAGGED, carrier.FORGED, 0)
    status = app.process_proposal(abci.RequestProcessProposal(txs=[forged])).status
    assert status == abci.ResponseProcessProposal.REJECT
    other = carrier.Carrier(game, key=secrets.token_bytes(32))
    assert other.check_tx(abci.RequestCheckTx(tx=good)).code == carrier.UNTAGGED
    assert carrier.KEY.hex().encode() not in good and carrier.KEY not in good  # no key in a block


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
    game, steps, credential = actors.load("dock_gate.calls")
    plan, base = actors.calls(game, steps, credential), actors.on_base(game, steps, credential)
    rows = carrier.in_process(carrier.Carrier(game), [t for _, t in plan])
    lines, status = carrier.report([label for label, _ in plan], base, rows)
    assert status == 0 and lines[-1] == "10 calls, 10 differ (10 the known spec/ gap, F-4)"
    assert lines[2].endswith(carrier.KNOWN) and all(carrier.KNOWN in line for line in lines[2:12])
    o, h, s = rows[4]
    rows[4] = (["refused", [], None, o[3], None], h, s)  # one altered line: it alone counts (R-1)
    lines, status = carrier.report([label for label, _ in plan], base, rows)
    assert status == 1 and lines[-1] == "10 calls, 10 differ (9 the known spec/ gap, F-4)"
    assert carrier.KNOWN not in lines[6]


@pytest.mark.parametrize("name", ["tender.bids", "route_choice_entry.refused"])
def test_a_line_checktx_refused_is_no_known_line_and_the_report_counts_it(name):
    game, steps = drive.load(name)
    plan, base = drive_entry.calls(game, steps), drive_entry.on_base(game, steps)
    rows = carrier.in_process(carrier.Carrier(game), [t for _, t in plan])
    lines, status = carrier.report([label for label, _ in plan], base, rows)
    assert status == 1 and not any(carrier.KNOWN in line for line in lines[-4:-2])  # CheckTx's
