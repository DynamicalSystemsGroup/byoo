"""The fixed sequence through the node with the actuator worker, against the base (WP33-U5b; F-3; R-4).

The ten calls of ``../proofs/README.md``, section 1, as ``compare.py`` plays them, but to
``app/worker_app.py``, which actuates nothing in FinalizeBlock, with ``app/worker.py`` beside the node.
The emulated world's inputs go to the worker; the fixed sequence's receipts and each request are
broadcast over the RPC on 127.0.0.1 and waited on until committed; for each actuation the request sent,
the harness waits for the worker's receipt to commit. Each call prints the base's outcome, the reply's
move state, and the outcome settled on the receipt's block, marked same or DIFFERS; the exit status is 1
if any call differs. A call is the same when its settled outcome is the base's and its reply differs
from the base's at most by a queued move (W-1). Run by the command in ``worker.md``.
"""

import base64
import copy
import json
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import compare
from app import fishery_app as fa
from app import worker, worker_app
from bindings import server
from node import configure, fetch


def emulate(w, tx):
    """Give the worker an emulated world's input; false for a transaction the node takes."""
    kind, value = fa.decode(tx)
    if kind == "regrowth":
        w.grow()
    elif kind == "outside":
        w.outside = value
    elif kind == "unreachable":
        w.unreachable = True
    return kind in ("regrowth", "outside", "unreachable")


def _data(result):
    return json.loads(base64.b64decode(result["tx_result"]["data"]))


def on_node(w, plan, timeout=30):
    """Each call as ``(reply, settled, block, receipt's block)`` through the node and the worker."""
    rows = []
    for txs in plan:
        for tx in txs[:-1]:
            if not emulate(w, tx):
                w.broadcast(tx)
        result = w.broadcast(txs[-1])
        reply = _data(result)["outcome"]
        settled, at = copy.deepcopy(reply), None
        for e in result["tx_result"]["events"]:
            if e["type"] != worker_app.ACTUATION:
                continue
            key = {a["key"]: a["value"] for a in e["attributes"]}["key"]
            deadline = time.monotonic() + timeout
            while key not in w.done:
                if w.errors or time.monotonic() > deadline:
                    raise RuntimeError(f"no action on the actuation {key}: {w.errors}")
                time.sleep(0.05)
            if receipt := w.done[key]:
                settled[2], at = _data(receipt)["move"] or settled[2], int(receipt["height"])
        rows.append((reply, settled, int(result["height"]), at))
    return rows


def same(b, reply, settled):
    """The settled outcome is the base's, and the reply differs from it at most by a queued move."""
    return settled == b and (
        reply == b or (reply[2] == "queued" and reply[:2] + reply[3:] == b[:2] + b[3:])
    )


def differs(base, rows):
    """The positions of the calls that differ."""
    return [
        k for k, (b, (r, s, _, _)) in enumerate(zip(base, rows, strict=True)) if not same(b, r, s)
    ]


def status(base, rows):
    """The exit status: 1 if any call differs, else 0."""
    return 1 if differs(base, rows) else 0


def table(labels, base, rows):
    """A head, then each call's base outcome, reply's move, settled outcome and mark."""
    head = f"{'decision':<9} {'refused by':<12} {'move':<8} {'n':>2} {'gauges':>6}"
    lines = [f"{'call':<28}| base (spec/){' ' * 29}| reply   | settled through the worker"]
    lines.append(f"{'':<28}| {head} | move    | {head} |")
    where = differs(base, rows)
    for k, (label, b, (r, s, at, rat)) in enumerate(zip(labels, base, rows, strict=True)):
        mark, receipt = "DIFFERS" if k in where else "same", f", receipt {rat}" if rat else ""
        cells = f"{compare.cells(b)} | {r[2] or '-':<7} | {compare.cells(s)}"
        lines.append(f"{label:<28}| {cells} | {mark:<7} block {at}{receipt}")
    return lines


def main():
    plan, base = compare.calls(), compare.on_base()
    app = worker_app.WorkerApp()
    with configure.node_home(compare.BINARY) as home, server.running(app, home.abci):
        proc = configure.start(compare.BINARY, home, proxy_app=None)
        w = worker.Worker(app.run.decl, app.run.world, home.rpc)
        thread = threading.Thread(target=w.run, name="actuator-worker", daemon=True)
        try:
            deadline = time.monotonic() + 30
            while app.commits == 0:
                if proc.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError((home.path / "node.log").read_text()[-2000:])
                time.sleep(0.2)
            thread.start()
            if not w.ready.wait(30) or w.errors:
                raise RuntimeError(f"the worker did not subscribe: {w.errors}")
            rows = on_node(w, [txs for _, txs in plan])
        finally:
            w.stopping.set()
            thread.join(10) if thread.is_alive() else None
            configure.stop(proc)
    print(f"CometBFT {fetch.PIN['tag']}, the actuator worker outside FinalizeBlock")
    print("\n".join(table([label for label, _ in plan], base, rows)))
    print(f"\n{len(base)} calls, {len(differs(base, rows))} differ")
    return status(base, rows)


if __name__ == "__main__":
    sys.exit(main())
