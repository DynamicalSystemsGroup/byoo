"""WP35-C3b's checks: the tender against its source, and the driver grown for a credential per call
and entry's refusals."""

import json

import carrier
import compare
import drive
import drive_entry
import pytest
from app import fishery_app as fa
from contract_examples import tender as td
from sequences import stock_gauging as sg

NAMES = ["tender.bids", "tender.tie", "route_choice_entry.refused", "stock_gauging_entry.refused"]


def in_process(game, steps):
    """Each call's line as the node gives it, the application called as the node calls it."""
    plan = [txs for _, txs in drive_entry.calls(game, steps)]
    return [o for o, *_ in carrier.in_process(carrier.Carrier(game), plan)]


@pytest.mark.parametrize("name", NAMES)
def test_through_the_application_entrys_refusals_differ_and_later_lines_in_n(name):
    game, steps = drive.load(name)
    for _, txs in drive_entry.calls(game, steps):  # a request, or entry's refusal (C-B5.29)
        assert carrier.refusal(txs[-1]) or [fa.decode(tx)[0] for tx in txs][-1] == "request"
    base, node, behind = drive_entry.on_base(game, steps), in_process(game, steps), 0
    for b, n in zip(base, node, strict=True):
        if n[3] == "-":  # refused at entry: the same kinds, of entry's, and no index
            assert b[0] == n[0] == "refused" and b[1][0][0] == n[1][0][0]
            assert set(n[1][0][0]) <= {*fa.ENTRY, "credential not verified"}
            behind += 1
        else:
            assert b[:3] == n[:3] and b[3] == n[3] + behind
            # the gauges read n; the tender's refusal entry, which the base writes at its index,
            # is not in the node's chain, so the links after it differ (L-6)
            assert b[4] == n[4] or name in ("stock_gauging_entry.refused", "tender.bids")
    assert behind == {"tender.tie": 0, "tender.bids": 3}.get(name, 2)


def test_a_harvest_after_entrys_refusals_is_carried_over_the_bases_n_not_the_nodes():
    game, steps = drive.load("stock_gauging_entry.refused")
    base, node = drive_entry.on_base(game, steps)[-1], in_process(game, steps)[-1]
    start = {"level": 40.0, "variance": 25.0, "stamp": 0}
    level = [sg.harvested(start, {"haul": 6.0}, n)["level"] for n in (base[3], node[3])]
    assert (base[3], node[3]) == (3, 1) and [base[4], node[4]] == level == [level[0], 46.0]


def test_the_tender_writes_the_examples_ledger_entry_for_entry():
    game, steps = drive.load("tender.tie")
    run = game.run()
    for name, args in steps:
        run.x, _ = run.ev.resolve(run.x, drive_entry.given(game, name, args, []))
    moves = [td.CALL, td.bid("bo", 4), td.bid("ana", 4), td.CLOSE, td.AWARD]
    assert [z.env.hash for z in run.ledger] == [z.env.hash for z in td.play(moves)[0].ledger]


def test_the_tender_refuses_as_the_example_does_each_kind_it_refuses_by():
    base = drive_entry.on_base(*drive.load("tender.bids"))
    kinds = {k for row in base for kind, _ in row[1] for k in kind}
    assert kinds == {
        "not admissible", "not permissible to the role", "credential not verified",
        "not afforded", "malformed draft",
    }  # fmt: skip
    examples = [
        [td.CALL, td.bid("ana", 5), td.bid("ana", 3)],
        [td.CALL, td.bid("ana", 5), ("ana", "bid bo", "t1", {"amount": 1})],
        [td.CALL, td.bid("ana", 0)],
    ]
    for line, moves in zip((2, 3, 12), examples, strict=True):
        refusals = td.play(moves)[1][-1]["decide.decision"].refusals
        assert base[line][1] == [[list(k), list(n)] for _, k, n in refusals]
    assert base[11][4].startswith("awarded bo 4")


def test_a_request_refused_at_entry_is_a_line_with_no_index_and_the_credential_is_dropped(
    monkeypatch,
):
    log = json.dumps({"check": "intake", "kinds": ["malformed draft"], "names": []})
    said = {"broadcast": {"check_tx": {"code": 2, "log": log}, "height": "1"}}
    said["block_results"] = {"txs_results": []}  # the wake's block: no record to read
    rpc = lambda port, path: said["block_results" if "block_results" in path else "broadcast"]
    monkeypatch.setattr(compare, "rpc", rpc)
    row = (["refused", [[["malformed draft"], []]], None, "-", None], carrier.CHECKED, "-")
    assert drive_entry.on_node(0, [[json.dumps({"request": {"action": "x"}}).encode()]]) == [row]
    base = [["refused", [[["malformed draft"], ["bid ana"]]], None, 3, None]]
    lines, status = drive.report(["bid ana 0"], base, [row])  # prints, where None would raise
    assert status == 1 and "| refused   -            -         -      - | DIFFERS" in lines[2]
    label, txs = drive_entry.calls(*drive.load("tender.tie"))[0]
    request = json.loads(txs[-1])["request"]  # the credential named, then dropped at entry
    assert label.endswith("tok-cy") and "credential" not in request and request["actor"]
