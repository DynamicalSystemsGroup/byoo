"""The actuator worker outside FinalizeBlock, without the node (F-3; C-B1.15, C-B5.27, C-B5.34; R-4)."""

import copy
import json

import compare
import compare_worker as cw
from app import worker, worker_app
from tendermint.abci import types_pb2 as abci


def tx(**field):
    return json.dumps(field).encode()


def block(app, *txs):
    return app.finalize_block(abci.RequestFinalizeBlock(txs=list(txs))).tx_results


def fields(result):
    (event,) = [e for e in result.events if e.type == worker_app.ACTUATION]
    return {a.key: a.value for a in event.attributes}


def test_a_write_replies_queued_and_emits_its_actuation_with_c_b1_15s_fields():
    app = worker_app.WorkerApp()
    (out,) = block(app, tx(request={"action": "open_season"}))
    assert json.loads(out.data)["outcome"][2] == "queued"
    got = fields(out)
    assert set(got) == set(worker_app.FIELDS)
    assert (got["player"], got["key"], got["arrival"]) == ("warden", "0", got["source"])
    assert json.loads(got["asked"])["action"] == "open_season"
    assert app.run.world.values()[("bay", "catch")] == 0.0  # nothing written in FinalizeBlock


def test_a_receipt_settles_the_queued_move_in_its_own_block_by_its_key():
    app = worker_app.WorkerApp()
    block(app, tx(request={"action": "open_season"}))
    (out,) = block(app, tx(receipt={"key": "0", "says": "done"}))
    assert json.loads(out.data) == {"seq": 1, "key": 0, "move": "applied"}
    assert app.run.x["held"].sigma["bay"].stage == "open"
    (out,) = block(app, tx(receipt={"key": "h9", "says": "done"}))
    assert json.loads(out.data)["move"] is None  # it names no queued move and changes nothing,
    assert [e.type for e in out.events] == ["unmatched_receipt"]  # and it is recorded (C-B5.34)


def test_the_worker_acts_on_the_emulated_world_and_says_what_the_receipt_says():
    app = worker_app.WorkerApp()
    block(app, tx(request={"action": "open_season"}), tx(receipt={"key": "0", "says": "done"}))
    harvest = tx(request={"action": "harvest", "params": {"haul": 3.0}, "identity": "h2"})
    act = fields(block(app, harvest)[0])
    assert act["key"] == "h2" and ["bay", "stock", 1] in json.loads(act["tokens"])
    w = worker.Worker(app.run.decl, app.run.world, port=0)
    w.unreachable = True
    assert w.act(act) is None  # unreachable: no receipt, the move stays queued
    w.outside = {"stock": 30.0}
    assert w.act(act) == "mismatch"  # the outside change moved the token the check read
    fresh = worker_app.WorkerApp()
    block(fresh, tx(request={"action": "open_season"}), tx(receipt={"key": "0", "says": "done"}))
    act = fields(block(fresh, harvest)[0])
    assert worker.Worker(fresh.run.decl, fresh.run.world, port=0).act(act) == "done"
    assert fresh.run.world.values()[("bay", "catch")] == 3.0


def test_actuations_are_read_from_a_subscription_message_as_v0_38_sends_it():
    attrs = [{"key": "key", "value": "h2", "index": True}]
    events = [{"type": worker_app.ACTUATION, "attributes": attrs}, {"type": "other"}]
    result = {"data": {"value": {"TxResult": {"height": "7", "result": {"events": events}}}}}
    assert worker.actuations(json.dumps({"result": result})) == [{"key": "h2", "height": 7}]
    assert worker.actuations(json.dumps({"jsonrpc": "2.0", "id": 1, "result": {}})) == []


def test_the_fixed_sequence_settles_to_the_base_through_the_application_and_the_worker():
    app = worker_app.WorkerApp()
    w = worker.Worker(app.run.decl, app.run.world, port=0)
    rows = []
    for _, txs in compare.calls():
        for t in txs[:-1]:
            if not cw.emulate(w, t):
                block(app, t)
        (out,) = block(app, txs[-1])
        reply = json.loads(out.data)["outcome"]
        settled = copy.deepcopy(reply)
        for e in [e for e in out.events if e.type == worker_app.ACTUATION]:
            act = {a.key: a.value for a in e.attributes}
            if says := w.act(act):
                (r,) = block(app, tx(receipt={"key": act["key"], "says": says}))
                settled[2] = json.loads(r.data)["move"]
        rows.append((reply, settled, 0, None))
    base = compare.on_base()
    queued = [k for k, ((r, *_), b) in enumerate(zip(rows, base, strict=True)) if r[2] != b[2]]
    assert queued == [0, 3, 4, 5, 7]  # calls 1, 4, 5, 6 and 8 reply queued
    assert cw.differs(base, rows) == []


def test_the_comparison_fails_when_one_settled_outcome_is_altered():
    base = compare.on_base()
    labels = [label for label, _ in compare.calls()]
    rows = [(copy.deepcopy(b), copy.deepcopy(b), k + 2, None) for k, b in enumerate(base)]
    rows[3][0][2] = "queued"  # a reply queued that settles to the base's applied
    assert cw.differs(base, rows) == [] and cw.status(base, rows) == 0
    rows[3][1][2] = "stale"  # its settled outcome, altered
    assert cw.differs(base, rows) == [3] and cw.status(base, rows) == 1
    lines = cw.table(labels, base, rows)[2:]
    assert [k for k, line in enumerate(lines) if "DIFFERS" in line] == [3]
    rows[3][1][2] = "applied"
    rows[3][0][0] = "refused"  # a reply that differs other than by a queued move
    assert cw.differs(base, rows) == [3]
