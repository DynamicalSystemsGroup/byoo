"""The actuator worker's receipts held in the open batch, through the real node (WP35-M2; F-11, G-W2).

On WP33's harness, imported and not edited. ``OpenBatch`` is U5b's application (``worker_app.py``)
with one change: a receipt is carried in its block but held in the open batch, as the null holds a
signal for the next request (C-B5.31), and the next request closes the batch, the receipt first at its
own index (C-B5.27, C-B5.34). ``Keyed`` is U5b's worker with each actuation's receipt kept under
C-B1.15's key, as a system of record keeps an idempotency key's first result (G-W2). The node is
CometBFT v0.38.17 on 127.0.0.1, one validator, started and stopped by its own PID. Run by the command
in ``../worker.md``, section 5.3.
"""

import copy
import json
import sys
import threading
import time
from pathlib import Path

ROUNDTRIP = Path(__file__).resolve().parents[2] / "reuse" / "roundtrip"
sys.path.insert(0, str(ROUNDTRIP))

import compare
import compare_worker as cw
from app import fishery_app as fa
from app import worker, worker_app
from functional import base as ex
from tendermint.abci import types_pb2 as abci

SETTLED = "settled"
"""The event a request's result carries for each receipt its batch cleared before it."""


def fields(result):
    """The one actuation event's fields in a transaction's result, as the worker reads them."""
    (event,) = [e for e in result.events if e.type == worker_app.ACTUATION]
    return {a.key: a.value for a in event.attributes}


class OpenBatch(worker_app.WorkerApp):
    """U5b's application, each receipt held in the open batch until a request closes it."""

    def _finalize(self, kind, value):
        if (
            kind == "receipt"
        ):  # carried in the block, in the app hash (``self.receipts``), no index yet
            key = self.keys.get(str(value["key"]), value["key"])
            self.receipts.append((key, value["says"]))
            return abci.ExecTxResult(data=json.dumps({"held": key}).encode())
        if kind != "request":
            return super()._finalize(kind, value)
        queued = self._queued()
        cleared = [(self.seq + k, key, says) for k, (key, says) in enumerate(self.receipts)]
        self.seq += len(cleared)  # the batch's receipts take their indices before its request
        result = super()._finalize(kind, value)  # spec/ settles them before the checks (C-B5.27)
        for seq, key, says in cleared:
            event = ex.Receipt(fa.CASE, key, *fa.SAYS[says]).event
            move = ex.next_state("Move", "queued", event) if key in queued else None
            attrs = {"key": str(key), "seq": str(seq), "move": str(move)}
            result.events.append(
                abci.Event(
                    type=SETTLED,
                    attributes=[abci.EventAttribute(key=k, value=v) for k, v in attrs.items()],
                )
            )
        return result


class Keyed(worker.Worker):
    """U5b's worker, keeping each actuation's receipt under its key: a repeat gets the first one."""

    def __init__(self, decl, world, port):
        super().__init__(decl, world, port)
        self.record = {}

    def act(self, fields):
        key = fields["key"]
        if key not in self.record:
            says = super().act(fields)
            if says is None:  # unreachable: nothing written, nothing kept, acted on again later
                return None
            self.record[key] = says
        return self.record[key]


def _attrs(event):
    return {a["key"]: a["value"] for a in event["attributes"]}


def on_node(app, w, port, plan, timeout=30):
    """Each call as ``[reply, settled, block, settled at]``, and for each receipt the worker sent: its
    block, the pool's size once it committed, and whether its move was still queued there."""
    rows, held, waiting = [], [], {}
    for k, txs in enumerate(plan):
        for t in txs[:-1]:
            if not cw.emulate(w, t):
                w.broadcast(t)
        result = w.broadcast(txs[-1])
        height, events = int(result["height"]), result["tx_result"]["events"]
        for s in (_attrs(e) for e in events if e["type"] == SETTLED):
            if s["key"] in waiting:
                j, h = waiting.pop(s["key"])
                rows[j][1][2], rows[j][3] = s["move"], height
                h["settled_at"] = height
        reply = cw._data(result)["outcome"]
        rows.append([reply, copy.deepcopy(reply), height, None])
        for key in (_attrs(e)["key"] for e in events if e["type"] == worker_app.ACTUATION):
            deadline = time.monotonic() + timeout
            while key not in w.done:  # the worker's receipt committed, or no receipt sent
                if w.errors or time.monotonic() > deadline:
                    raise RuntimeError(f"no action on the actuation {key}: {w.errors}")
                time.sleep(0.05)  # a bounded poll on the worker's record, with the deadline above
            if receipt := w.done[key]:
                pool = int(compare.rpc(port, "num_unconfirmed_txs")["n_txs"])
                h = {"call": k + 1, "key": key, "block": int(receipt["height"]), "pool": pool}
                h |= {"queued": app.keys[key] in app._queued(), "settled_at": None}
                held.append(h)
                waiting[str(app.keys[key])] = (k, h)
    return rows, held


def run():
    """The fixed sequence through the node, ``OpenBatch`` and the worker: labels, base, rows, receipts."""
    plan, base = compare.calls(), compare.on_base()
    app = OpenBatch()
    with compare.serving(app) as home:
        w = worker.Worker(app.run.decl, app.run.world, home.rpc)
        thread = threading.Thread(target=w.run, name="actuator-worker", daemon=True)
        thread.start()
        try:
            if not w.ready.wait(30) or w.errors:
                raise RuntimeError(f"the worker did not subscribe: {w.errors}")
            rows, held = on_node(app, w, home.rpc, [txs for _, txs in plan])
        finally:
            w.stopping.set()
            thread.join(10)
    return [label for label, _ in plan], base, rows, held


def main():
    labels, base, rows, held = run()
    print(time.strftime("%a %d %b %Y, %H:%M %Z"), "| CometBFT", compare.fetch.PIN["tag"])
    print("receipts held in the open batch (F-11, option (c))")
    print(f"{'call':<28}| base (spec/){' ' * 29}| reply   | settled{' ' * 34}|")
    where = cw.differs(base, rows)
    for k, (label, b, (r, s, at, sat)) in enumerate(zip(labels, base, rows, strict=True)):
        cells = f"{compare.cells(b)} | {r[2] or '-':<7} | {compare.cells(s)}"
        tail = f", settled in block {sat}" if sat else ""
        print(f"{label:<28}| {cells} | {'DIFFERS' if k in where else 'same':<7} block {at}{tail}")
    print(f"\n{len(base)} calls, {len(where)} differ")
    for h in held:
        print(
            f"call {h['call']}: receipt {h['key']} in block {h['block']}, pool {h['pool']} after it,"
            f" move {'queued' if h['queued'] else 'settled'} there, settled in block {h['settled_at']}"
        )
    return cw.status(base, rows)


if __name__ == "__main__":
    sys.exit(main())
