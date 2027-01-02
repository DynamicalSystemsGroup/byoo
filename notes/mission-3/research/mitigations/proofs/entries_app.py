"""WP35-M7c's proof: a settled write's entries at its receipt's index, and entry's refusal named whole.

Two changes to WP35-C6's applications (``coverage/c6.py``), each by subclassing; nothing is edited:

- ``Entries``, over C6's worker application: when a receipt settles a queued move at its own index, the
  move's events are raised there, as ``spec/``'s ``raise events`` raises them for a move settled in its
  own resolution: its decision event again, marked settled, with the move's final state, and for an
  applied move its actuation and the declared kinds that fire. The ledger's rules and the game's
  pipeline then write their entries, in the case's chain, from its head as it stands (C-B3.8, C-B5.33,
  C-P1.10, C-K6.6). What the events need is kept with the queued move and dropped when it settles.
- ``Naming``, over either: CheckTx's refusal names the check (intake, as the codespace and in the log),
  the kinds and the declared names, as ``spec/``'s verdict carries them, never a value (C-B5.6).

``proof()`` runs both through the node (``entries.md``, section 5).
"""

import json
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[2] / "reuse" / "roundtrip" / "coverage")]

import c6
import compare
import compare_worker
import drive
import game_app
from app import fishery_app as fa
from app import worker
from functional import base as ex
from tendermint.abci import types_pb2 as abci

__all__ = ["abci", "c6", "drive", "ex", "fa", "game_app"]

CHECK = "intake"
"""The check entry's form runs: CheckTx's codespace (C-B5.6)."""


def named(reply):
    """A CheckTx refusal as ``[check, kinds, names]``."""
    r = json.loads(reply.log)
    return [r["check"], r["kinds"], r["names"]]


class Naming:
    """CheckTx's refusal naming the check, the kinds and the declared names of ``spec/``'s verdict."""

    def check_tx(self, request):
        try:
            kind, value = fa.decode(request.tx)
        except ValueError:
            kind = None
        if kind == "request":
            verdict = self.intake({"held": self.run.x["held"], "draft": fa.draft(value)})["verdict"]
            found = [(k, n) for k, n in zip(verdict.kinds, verdict.names) if k != fa.AT_INDEX]
            if verdict.status == "refused" and found:
                kinds, names = [k for k, _ in found], [n for _, n in found]
                log = json.dumps({"check": CHECK, "kinds": kinds, "names": names})
                code = fa.ENTRY.get(kinds[0], 1)
                return abci.ResponseCheckTx(code=code, codespace=CHECK, log=log)
        return super().check_tx(request)


class Named(Naming, c6.Carried):
    """C6's carried path, its CheckTx naming the refusal whole."""


class Entries(Naming, c6.GameWorkerApp):
    """C6's worker application, which writes each settled move's entries since WP35-C7 moved this
    proof's change into it; ``settled`` keeps the events each settlement raised."""

    def __init__(self, game):
        super().__init__(game)
        self.settled = []

    def _raise(self, hit, state):
        self.settled.append(events := super()._raise(hit, state))
        return events


def receipts(w, result, says):
    """A receipt transaction for each actuation a result sends: what WP33's worker's act on the
    emulated world says, or ``says`` in its place."""
    for e in (e for e in result.events if e.type == "actuation"):
        fields = {a.key: a.value for a in e.attributes}
        said = says or w.act(fields)
        yield json.dumps({"receipt": {"key": fields["key"], "says": said}}).encode()


def offline(app, plan, says=None):
    """``plan`` through ``app``'s FinalizeBlock with no node, the worker acting beside it in line."""
    w = worker.Worker(app.run.decl, app.run.world, None)
    for txs in plan:
        for tx in txs:
            (result,) = app.finalize_block(abci.RequestFinalizeBlock(txs=[tx])).tx_results
            for receipt in receipts(w, result, says):
                app.finalize_block(abci.RequestFinalizeBlock(txs=[receipt]))
    return app


def carried_ledger(game, plan):
    """The ledger WP33's path writes for ``plan``, each write settled in its own resolution."""
    app = c6.Carried(game)
    for txs in plan:
        for tx in txs:
            app.finalize_block(abci.RequestFinalizeBlock(txs=[tx]))
    return app.run.ledger


def described(name, ledger):
    last = ledger[-1].env.hash[:16] if ledger else "-"
    return f"  {name:<22} {len(ledger)} entries {[z.env.kind for z in ledger]}, the last {last}"


def worker_run():
    """``gating.worker`` through the node and the worker; the lines and whether all agree."""
    game, steps = drive.load("gating.worker")
    plan = c6.calls(game, steps)
    labels, txs = [label[:27] for label, _ in plan], [t for _, t in plan]
    base, carried, app = c6.on_base(game, steps), carried_ledger(game, txs), Entries(game)
    with compare.serving(app) as home, c6.acting(app, home) as w:
        rows = compare_worker.on_node(w, txs)
    where = compare_worker.differs(base, rows)
    same = app.run.ledger == carried
    lines = [
        *compare_worker.table(labels, base, rows),
        "",
        f"{len(base)} calls, {len(where)} differ",
    ]
    lines += [
        "",
        described("through the worker", app.run.ledger),
        described("on the carried path", carried),
        f"  ledger: {'same' if same else 'DIFFER'}",
    ]
    return lines, not where and same


def entry_run():
    """``gating.entry`` on the carried path, CheckTx naming each refusal; the lines and the verdict."""
    game, steps = drive.load("gating.entry")
    plan, base, lines, ok = c6.calls(game, steps), c6.on_base(game, steps), [], True
    with compare.serving(Named(game)) as home:
        for (label, txs), b in zip(plan, base, strict=True):
            if c6.carrier.refusal(txs[-1]) is not None:  # refused at entry since WP35-C7b
                continue
            for tx in txs:
                r = compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{tx.hex()}")["check_tx"]
            if r.get("code", 0):
                node = json.loads(r["log"])
                node = [node["check"], node["kinds"], node["names"]]
                match = node[0] == CHECK and [node[1:]] == b[1]
                ok = ok and match
                lines.append(
                    f"{label:<14} code {r['code']} codespace {r.get('codespace')} {json.dumps(node)}"
                    f" | base: {json.dumps(b[1])} | {'same' if match else 'DIFFERS'}"
                )
    return lines, ok and len(lines) == 2


def proof():
    """Both runs: their lines and whether both hold."""
    a, first = worker_run()
    b, second = entry_run()
    return ["sequence gating.worker, path worker, with Entries", *a, "", *b], first and second


if __name__ == "__main__":
    out, ok = proof()
    print("\n".join(out))
    sys.exit(0 if ok else 1)
