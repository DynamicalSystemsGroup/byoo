"""C-B3.18's one-batch fixture through the node (WP36-E4c; D-2): a refusal at entry, then the worker's
receipt and two requests in one batch under a count rule, each entry at version 2.

Phase 3 proof, not the base (R-18 as 02:21 reads it).

It builds on E4b's stamping carrier (``sequenced.py``) and the harness of WP33 and WP35, imported:

- :class:`Batched`, E4b's ``Stamped`` on WP33-U5b's worker application as WP35-C6 put it on any game
  (``c6.GameWorkerApp``): a write replies queued, and the worker's receipt settles it at the
  receipt's own index, so the entries its settling raises carry that index, batch and place;
- WP35-C5's count rule (C-P4.8, as ``c5.C5App`` holds it): a batch is held until it holds
  :data:`COUNT` sequenced items, requests and receipts, and the one that meets it closes it; entry's
  records go first in a proposal, in no batch;
- :func:`on_node`, each group's requests broadcast without waiting, as C5's ``on_node`` sends them.

M5's clock item is not built: each item's two instants are its block's time, as in E4b (G-T1, F-7).
"""

import base64
import json
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import sequenced as sq

ap, lg, c8 = sq.ap, sq.lg, sq.ap.c8
abci, c6 = c8.abci, c8.rg.c6

COUNT, SEQUENCED = 3, ("request", "receipt")
STEPS = [
    ("open_season", {}),
    ("harvest", {"credential": "tok-visitor", "params": {"haul": 1.0}}),
    ("harvest", {"credential": "tok-scientist", "params": {"haul": 1.0}}),
    ("harvest", {"credential": "tok-stranger", "params": {"haul": 1.0}}),
    ("harvest", {"credential": "tok-visitor", "params": {"haul": 2.0}}),
    ("harvest", {"credential": "tok-scientist", "params": {"haul": 2.0}}),
]
"""Three requests, the season's opening first; one refused at entry; then two, sent once the worker's
receipt of the opening is pooled, so that it and they make one batch (C-B3.18's fixture)."""


class Batched(sq.Stamped, c6.GameWorkerApp):
    """E4b's stamping carrier on the worker application, each batch closed by a count (C-P4.8)."""

    def _batch(self, txs):
        """The leading transactions that close a batch at the count, or none while it is held."""
        at = [k for k, tx in enumerate(txs) if ap.carrier.item(tx)[0] in SEQUENCED]
        return txs[: at[COUNT - 1] + 1] if len(at) >= COUNT else []

    def prepare_proposal(self, request):
        rest, now = list(self.tagged_only(request).txs), request.time.ToNanoseconds()
        first = self.carrying(request.txs, now)  # entry's records, in no batch (WP35-C7c)
        return abci.ResponsePrepareProposal(txs=[*first, *self._batch(rest)])

    def process_proposal(self, request):
        rest = self.peeled(list(request.txs), request.time.ToNanoseconds())
        ok = rest is not None and self._batch(rest) == rest  # records alone, or one whole batch
        said = abci.ResponseProcessProposal
        return said(status=said.ACCEPT if ok else said.REJECT)


GAME = sq.GAME


def waited(ask, timeout=60):
    """``ask()``'s first answer that is not None, asked again until ``timeout`` s."""
    deadline = time.monotonic() + timeout
    while (got := ask()) is None:
        if time.monotonic() > deadline:
            raise RuntimeError("the node gave no answer in time")
        time.sleep(0.1)
    return got


def sent(port, tx):
    """``tx`` broadcast without waiting for its block: its hash."""
    r = ap.compare.rpc(port, f"broadcast_tx_sync?tx=0x{tx.hex()}")
    if r["code"]:
        raise RuntimeError(f"{tx!r} refused: {r['log']}")
    return r["hash"]


def row(port, h):
    """A committed request's ``(outcome, height, seq)``, or None before its block."""
    try:
        got = ap.compare.rpc(port, f"tx?hash=0x{h}")
    except RuntimeError:
        return None
    data = json.loads(base64.b64decode(got["tx_result"]["data"]))
    return data["outcome"], int(got["height"]), data["seq"]


def pooled(port):
    """True once a receipt is in the node's pool, else None."""
    txs = [base64.b64decode(t) for t in ap.compare.rpc(port, "unconfirmed_txs")["txs"] or ()]
    return True if any(ap.carrier.item(t)[0] == "receipt" for t in txs) else None


def settled(w):
    """The worker's one receipt as ``(move, height, seq)``, or None before it; a RuntimeError with
    the worker's own error once it stops, or where it acted and sent no receipt."""
    if w.errors:
        raise RuntimeError(f"the worker stopped: {w.errors}")
    if not w.done:
        return None
    if (done := next(iter(w.done.values()))) is None:
        raise RuntimeError("the worker sent no receipt for the opening")
    data = json.loads(base64.b64decode(done["tx_result"]["data"]))
    return data["move"], int(done["height"]), data["seq"]


def entered(steps):
    """Each call's label and its request through entry, made now: a refusal's record takes its
    arrival when it is made (WP35-C7c)."""
    return [(label, txs[-1]) for label, txs in ap.actors.calls(GAME, steps, ap.CREDENTIAL)]


def on_node(steps=STEPS):
    """:data:`STEPS` through the node on :class:`Batched`, the worker beside it: each call's label and
    row (``carrier.on_node``'s form), the worker's receipt as ``(move, height, seq)``, and the app."""
    app, made = Batched(GAME, [].append, sq.Pipe()), []

    def each(part):  # a group's requests sent without waiting, then their rows
        made.extend(plan := entered(part))
        return [waited(lambda h=h: row(port, h)) for h in [sent(port, t) for _, t in plan]]

    with ap.compare.serving(app) as home:
        port, w = home.rpc, c8.GameWorker(GAME, app.run, home.rpc)
        thread = threading.Thread(target=w.run, name="actuator-worker", daemon=True)
        thread.start()
        try:
            if not w.ready.wait(30) or w.errors:
                raise RuntimeError(f"the worker did not subscribe: {w.errors}")
            rows = each(steps[:3])
            waited(lambda: pooled(port))  # the worker's receipt of the opening
            made.extend(plan := entered(steps[3:4]))
            line = ap.carrier.at_entry(
                ap.carrier.refusal(plan[0][1]), ap.carrier.linked(port, plan[0][1])
            )
            rows += [(line, ap.carrier.ENTRY, "-"), *each(steps[4:])]
            receipt = waited(lambda: settled(w))
        finally:
            w.stopping.set()
            thread.join(10)
    return [label for label, _ in made], rows, receipt, app


def main():
    with sq.covering():  # the entries of version 2 are built and checked inside it
        labels, rows, (move, height, seq), app = on_node()
        print(f"C-B3.18's fixture under a count of {COUNT}, the worker beside the node")
        for label, (o, h, s) in zip(labels, rows, strict=True):
            print(f"  {label:<28} {o[0]:<9} {o[2] or '-':<8} n {o[3]!s:>2} block {h} seq {s}")
        print(
            f"  {'the worker receipt, opening':<28} {'':<9} {move:<8} {'':>4} block {height} seq {seq}"
        )
        zs = app.run.ledger
        print(f"{len(zs)} entries:", *(f"  {sq.shown(z)}" for z in zs), sep="\n")
        found = lg.checked(zs)
        print("chains:", "; ".join(f"{c or 'no case'} {v}" for c, v in found.items()))
        places = [(z.env.batch, z.env.place) for z in zs if z.env.sequence is not None]
        ok = all(v.ok for v in found.values()) and (1, 2) in places and (0, 2) in places
        return 0 if ok and rows[4][1] == rows[5][1] == height else 1


if __name__ == "__main__":
    sys.exit(main())
