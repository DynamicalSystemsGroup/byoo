"""C7's checks: one credential carrier, CheckTx's refusal named whole, the settled write's entries at
its receipt, and the app hash over the state of play and the results (WP35-C7; M7a, F-15, F-14, G-Y2)."""

import json

import actors
import c5
import c6
import carrier
import drive
import drive_entry
import pytest
from app import fishery_app as fa
from app import worker
from tendermint.abci import types_pb2 as abci


def finalized(app, plan):
    rows = []
    for _, txs in plan:
        for tx in txs:
            (result,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
        rows.append(json.loads(result.data)["outcome"])
    return rows


PLANS = {
    "dock_gate.calls": lambda: actors.calls(*actors.load("dock_gate.calls")),
    "review_desk.desk": lambda: actors.calls(*actors.load("review_desk.desk")),
    "tender.tie": lambda: drive_entry.calls(*drive.load("tender.tie")),
    "gating.index": lambda: c6.calls(*drive.load("gating.index")),
    "harbour.cases": lambda: c5.calls(*drive.load("harbour.cases"))[0],
}


@pytest.mark.parametrize("name", PLANS)
def test_every_request_enters_without_its_credential_and_carries_its_actor_and_roles(name):
    for _, txs in PLANS[name]():
        request = json.loads(txs[-1])["request"]
        assert "credential" not in request and {"actor", "roles"} <= set(request)
        assert b"tok-" not in txs[-1]  # dropped at entry (C-B4.4, C-B5.29)


def test_an_identification_refused_at_entry_is_carried_and_refused_at_its_index_as_the_base():
    game, steps = drive.load("gating.index")
    plan, base = c6.calls(game, steps), c6.on_base(game, steps)
    carried = [json.loads(t[-1])["request"] for _, t in plan]
    assert carried[6]["refused"] == [["credential not verified"], ["credential"]]
    assert carried[7]["refused"] == [["authority unreachable"], ["credential"]]
    assert carried[1]["actor"] and "refused" not in carried[1]
    assert finalized(carrier.Carrier(game), plan) == base


def test_the_four_carriers_are_one():
    assert not any(hasattr(m, n) for m, n in [(actors, "ActorApp"), (drive_entry, "CredentialApp")])
    assert issubclass(c6.Carried, carrier.Carrier) and issubclass(c5.C5App, carrier.Carrier)
    assert issubclass(c6.EntryApp, carrier.Carrier)


def test_checktx_names_the_check_the_kinds_and_the_names_with_the_kinds_code():
    game, steps = drive.load("gating.entry")
    app, plan = carrier.Carrier(game), c6.calls(game, steps)
    replies = {label: app.check_tx(abci.RequestCheckTx(tx=t[-1])) for label, t in plan}
    for label, kind, name in (("cy: frob", "undeclared action", "frob"), ("bo: bid bo 0", "malformed draft", "bid bo")):  # fmt: skip
        r = replies[label]
        assert (r.code, r.codespace) == (fa.ENTRY[kind], "intake")
        assert json.loads(r.log) == {"check": "intake", "kinds": [kind], "names": [name]}
    assert replies["cy: close"].code == 0  # a case not held passes entry (C-B5.7)
    row = drive_entry.at_entry(replies["cy: frob"].log)
    assert row == ["refused", [[["undeclared action"], ["frob"]]], None, "-", None]


def through_the_worker(app, plan):
    """``plan`` through ``app``'s FinalizeBlock, WP33's worker acting in line on each actuation."""
    w = worker.Worker(app.run.decl, app.run.world, None)
    for _, txs in plan:
        for tx in txs:
            (result,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
            for e in (e for e in result.events if e.type == "actuation"):
                fields = {a.key: a.value for a in e.attributes}
                receipt = {"receipt": {"key": fields["key"], "says": w.act(fields)}}
                app.finalize_block(abci.RequestFinalizeBlock(txs=[json.dumps(receipt).encode()]))
    return app


def test_a_write_settled_at_its_receipt_writes_the_carried_paths_entries():
    game, steps = drive.load("gating.worker")
    plan = c6.calls(game, steps)
    carried = c6.Carried(game)
    finalized(carried, plan)
    app = through_the_worker(c6.GameWorkerApp(game), plan)
    assert [z.env.kind for z in app.run.ledger] == ["bid by ana", "bid by bo"]
    assert app.run.ledger == carried.run.ledger and app.sent == {}


def test_the_app_hash_covers_the_state_of_play_and_the_results_never_the_world():
    game, steps = drive.load("gating.index")
    plan = c6.calls(game, steps)
    first, again = carrier.Carrier(game), carrier.Carrier(game)
    finalized(first, plan), finalized(again, plan)
    assert first.app_hash() == again.app_hash()
    again.run.world.put((game.case, "written by the worker"), 1)  # the system of record alone
    assert first.app_hash() == again.app_hash()
    again.results = b"another"  # a result that differs: the handshake's check sees it
    assert first.app_hash() != again.app_hash()
