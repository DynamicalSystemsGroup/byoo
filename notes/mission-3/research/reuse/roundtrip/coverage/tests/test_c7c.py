"""C7c's checks: M3's record on the carrier path (C-B3.8, C-B5.29), the contract base's exact tagging
rule (F-4), a resent tag refused (C-B5.2), and a keyless restart in a new process."""

import json
import subprocess
import sys
from pathlib import Path

import actors
import c5
import c6
import carrier
import compare
import drive
import drive_entry
from node import configure
from sequences import harbour
from tendermint.abci import types_pb2 as abci

COVERAGE = Path(__file__).resolve().parents[1]
CHILD = """
import sys
sys.path[:0] = sys.argv[1:3]
from pathlib import Path
import carrier, compare, drive
from node import configure
from sequences import harbour
from tendermint.abci import types_pb2 as abci
carrier.KEY = None  # this process holds no key: a replay needs none
app = carrier.Carrier(drive.load(sys.argv[3])[0])
home = configure.Home(Path(sys.argv[4]), *map(int, sys.argv[5:8]))
with compare.started(app, home, ready=lambda: app.app_hash().hex() == sys.argv[8]):
    got = compare.rpc(home.rpc, "broadcast_tx_sync?tx=0x" + sys.argv[9])
print(app.app_hash().hex(), app.seq, got["code"], got["log"])
"""


def played(name):
    """A sequence's labels, base, rows through the carrier in process, and its contract base's maker."""
    if name.startswith(("dock_gate", "review_desk")):
        game, steps, who = actors.load(name)
        plan, base_of = actors.calls(game, steps, who), lambda s: actors.on_base(game, s, who)
    else:
        game, steps = drive.load(name)
        way = c6 if name.startswith("gating") else drive_entry
        plan, base_of = way.calls(game, steps), lambda s: way.on_base(game, s)
    rows = carrier.in_process(carrier.Carrier(game), [t for _, t in plan])
    return [label for label, _ in plan], base_of(steps), rows, carrier.without(base_of, steps)


def link(reading):
    """A record's entry in the chain of no case, from its line's reading: its hash and predecessor."""
    return tuple(reading.removesuffix(f" {carrier.NO_CASE}").split()[-1].split("<"))


def test_c_b3_8_entry_and_checktx_refusals_land_in_the_chain_of_no_case_and_a_replay_rebuilds_them():
    game, steps = drive.load("tender.bids")
    plan = drive_entry.calls(game, steps)
    first, again = carrier.Carrier(game), carrier.Carrier(game)
    with configure.node_home(compare.BINARY) as home:
        with compare.started(first, home):
            rows = carrier.on_node(home.rpc, [t for _, t in plan])
        with compare.started(again, home, ready=lambda: again.app_hash() == first.app_hash()):
            pass
    assert [rows[k][1] for k in (5, 12, 13)] == [carrier.ENTRY, carrier.CHECKED, carrier.CHECKED]
    links = [link(rows[k][0][4]) for k in (5, 12, 13)]
    assert [p for _, p in links] == ["-", links[0][0], links[1][0]]  # one chain, in turn
    assert first.no_case.startswith(links[2][0]) and rows[6][0][4].endswith("<3cf808")  # t1's
    assert [z.env.case for z in first.run.ledger].count(None) == 3
    assert [z.env.hash for z in again.run.ledger] == [z.env.hash for z in first.run.ledger]


def test_c_b5_2_a_resent_tag_is_refused_through_the_node_and_after_a_keyless_restart_in_a_new_process():
    game, steps = drive.load("gating.index")
    plan, first = c6.calls(game, steps), carrier.Carrier(game)
    good = plan[0][1][-1]  # cy's call, as a block holds it
    with configure.node_home(compare.BINARY) as home:
        with compare.started(first, home):
            carrier.on_node(home.rpc, [t for _, t in plan])
            got = compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{good.hex()}")
            assert (got["code"], got["log"]) == (carrier.UNTAGGED, carrier.RESENT)
        where = [COVERAGE.parent, COVERAGE, "gating.index", home.path, home.rpc, home.p2p]
        args = [*map(str, where), str(home.abci), first.app_hash().hex(), good.hex()]
        done = subprocess.run(
            [sys.executable, "-c", CHILD, *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=120,
        )
    assert done.returncode == 0, done.stderr[-2000:]
    assert done.stdout.split()[-4:] == [first.app_hash().hex(), str(first.seq), "5", "resent"]


def test_a_request_resent_as_a_record_or_a_malformed_record_is_refused_and_the_request_commits():
    game, steps = drive.load("gating.index")  # the tag binds the item's kind (WP35-C7e)
    app, tx = carrier.Carrier(game), c6.calls(game, steps)[0][1][-1]  # cy's call, tagged by entry
    r = carrier.recorded(app.key, carrier.FILES / "c7e.jsonl", "form", ["k"], ["n"])
    short = {k: v for k, v in r.items() if k not in ("names", "tag")}  # a field short, or more
    b = [carrier.carried(carrier.signed(app.key, "refusal", v)) for v in (short, r | {"x": 1})]
    txs = [carrier.carried(carrier.item(tx)[1]), *b, tx]  # the real request last
    with configure.node_home(compare.BINARY) as home, compare.started(app, home):
        got = [compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{t.hex()}") for t in txs]
    assert [(g["check_tx"]["code"], g["tx_result"]["code"]) for g in got] == [(5, 0)] * 3 + [(0, 0)]
    assert {g["check_tx"]["log"] for g in got[:3]} == {carrier.FORGED} and app.peeled(b, 0) is None


def test_the_contract_base_tags_an_entry_line_only_with_its_record_and_masks_nothing():
    labels, base, rows, again = played("gating.index")
    assert carrier.known(base, rows, again) == {6, 7, 8, 9, 10, 11, 12}
    bare = [(o[:4] + [None], *at) if k in (6, 7) else (o, *at) for k, (o, *at) in enumerate(rows)]
    assert carrier.known(base, bare, again) == {8, 9, 10, 11, 12}  # no record: 6d8715, 3bec89
    labels, base, rows, again = played("review_desk.desk")
    assert carrier.known(base, rows, again) == {20} and base[20][4] == "revision"
    bare = [*rows[:20], (rows[20][0][:4] + [None], *rows[20][1:])]
    assert carrier.known(base, bare, again) == set()  # no record: decision 674606 in m1's chain
    labels, base, rows, again = played("dock_gate.calls")
    assert carrier.known(base, rows, again) == {*range(10)}
    labels, base, rows, again = played("tender.bids")
    lines, status = carrier.report(labels, base, rows, again)
    assert (status, lines[-1]) == (0, "14 calls, 9 differ (9 the known spec/ gap, F-4)")
    o, *at = rows[9]
    rows[9] = (o[:3] + [o[3] + 1, o[4]], *at)  # one altered line: it alone counts (R-1)
    assert carrier.report(labels, base, rows, again)[0][-1].endswith("(8 the known spec/ gap, F-4)")


def test_a_block_of_records_alone_on_the_clock_item_is_proposed_and_accepted():
    game, steps = drive.load("harbour.cases")
    app = c5.C5App(game, clock=True, oracle=harbour.Oracle())
    record = next(t[-1] for g in c5.calls(game, steps) for _, t in g if carrier.refusal(t[-1]))
    txs = app.prepare_proposal(abci.RequestPrepareProposal(txs=[record], max_tx_bytes=1 << 20)).txs
    assert [carrier.item(t)[0] for t in txs] == [None, "refusal"]  # the clock item, then the record
    status = app.process_proposal(abci.RequestProcessProposal(txs=txs)).status
    assert status == abci.ResponseProcessProposal.ACCEPT


def test_a_call_spec_admits_but_the_node_refuses_leaves_the_contract_base_whole():
    game, steps = drive.load("tender.bids")
    wrong = [*steps[:6], ("bid bo", steps[6][1] | {"params": {"amount": 0}}), *steps[7:]]
    rows = carrier.in_process(carrier.Carrier(game), [t for _, t in drive_entry.calls(game, wrong)])
    base, again = (
        drive_entry.on_base(game, steps),
        carrier.without(lambda s: drive_entry.on_base(game, s), steps),
    )
    assert rows[6][1] == carrier.CHECKED and rows[11][0][4].startswith("awarded ana 5")
    assert not carrier.known(base, rows, again) & {6, 7, 8, 9, 10, 11}  # F1: nothing masked


def test_a_slot_keeping_no_refusal_links_nothing_and_the_line_is_still_known():
    _, base, rows, again = played("dock_gate.calls")
    game, steps, who = actors.load("dock_gate.calls")
    app = carrier.Carrier(game)
    carrier.in_process(app, [t for _, t in actors.calls(game, steps, who)])
    assert app.no_case == "" and rows[0][0][4] == f"record 1 {carrier.NO_CASE}"
    assert 0 in carrier.known(base, rows, again)


def test_one_nonce_twice_in_a_block_is_rejected_and_proposed_once():
    game, steps = drive.load("gating.index")
    plan, app = c6.calls(game, steps), carrier.Carrier(game)
    good, record = plan[0][1][-1], plan[6][1][-1]  # a request, and entry's record of line 6
    status = app.process_proposal(abci.RequestProcessProposal(txs=[record, record])).status
    assert status == abci.ResponseProcessProposal.REJECT
    ask = abci.RequestPrepareProposal(txs=[good, good], max_tx_bytes=1 << 20)
    assert list(app.tagged_only(ask).txs) == [good]


def test_a_block_of_a_malformed_item_is_rejected_and_a_record_keeps_a_source_instant_as_sent():
    game, steps = drive.load("gating.index")
    app, no = carrier.Carrier(game), abci.ResponseProcessProposal.REJECT
    bad = json.dumps({"request": {"action": "x", "nonce": [1], "tag": "t", "until": 0}}).encode()
    for txs in ([bad], [b"junk"]):  # another proposer's block (the review of WP35-C7e)
        assert app.process_proposal(abci.RequestProcessProposal(txs=txs)).status == no
    call = json.loads(c6.named(game, steps)[0][1][-1])["request"] | {"credential": "tok-none"}
    tx = carrier.Entry(game).enter(json.dumps({"request": call | {"time": "2027"}}).encode())
    with configure.node_home(compare.BINARY) as home, compare.started(app, home):
        got = compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{tx.hex()}")
    assert (got["check_tx"]["code"], got["tx_result"]["code"]) == (0, 0)
