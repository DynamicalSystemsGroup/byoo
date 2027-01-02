"""The fixed sequence through the pinned node and through spec/, line by line (WP33, D-3; R-4).

The ten calls of ``../proofs/README.md``, section 1, are played twice. On the base, as
``../proofs/hypothesis/fishery_machine.py``'s base column plays them: ``spec/``'s resolution, one per
request, with the receipts, the reachability and the outside change it carries. Through the node: each
as its own transaction, broadcast over the node's RPC on 127.0.0.1 and waited on until committed, to
the fishery's application (``app/fishery_app.py``). Each call's outcome is printed from both in the
same columns and marked same or DIFFERS; the node's block and sequence index follow. The exit status is
1 if any line differs. Run by ``run.sh``, after the tests.
"""

import base64
import contextlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app import fishery_app as fa
from bindings import server
from contract_examples.fishery import CASE, Run
from functional import base as ex
from node import configure, fetch

BINARY = fetch.cache_root() / fetch.PIN["tag"] / "cometbft"
FIXED = [
    ("open_season", {}),
    ("grow", {}),
    ("harvest", {"haul": 4.0, "ident": "h1", "unreachable": True}),
    ("receipt", ("h1", "deferred")),
    ("harvest", {"haul": 4.0, "ident": "h1"}),
    ("receipt", ("h1", "mismatch")),
    ("harvest", {"haul": 3.0, "ident": "h2"}),
    ("grow", {}),
    ("harvest", {"haul": 4.0, "outside": 30.0}),
    ("harvest", {"haul": 4.0}),
    ("harvest", {"haul": 4.0}),
    ("receipt", ("h9", "done")),
    ("harvest", {"haul": 3.0}),
    ("harvest", {"haul": 1.0}),
    ("harvest", {"haul": 4.0, "ident": "h1"}),
]
"""The fixed sequence, as ``fishery_machine.py``'s ``FIXED`` has it: ten calls, the stock's regrowth
between them, and the receipts each call carries."""


def calls(steps=FIXED):
    """Each call as ``(label, transactions)``: its signals and the emulated world's inputs, then its
    request, each a transaction's bytes."""
    out, pending = [], []
    for name, args in steps:
        if name in ("grow", "receipt"):
            key, says = args if name == "receipt" else (None, None)
            pending.append(
                {"regrowth": True} if name == "grow" else {"receipt": {"key": key, "says": says}}
            )
            continue
        haul, ident = args.get("haul"), args.get("ident")
        receipts = [
            f"+{t['receipt']['says']}({t['receipt']['key']})" for t in pending if "receipt" in t
        ]
        pending += [{"unreachable": True}] if args.get("unreachable") else []
        pending += [{"outside": {"stock": args["outside"]}}] if "outside" in args else []
        request = {"action": name, "params": {"haul": haul} if haul else {}, "identity": ident}
        label = [name, f"{haul:g}" if haul else "", ident or ""]
        label += ["unreachable"] if args.get("unreachable") else []
        label += [f"outside={args['outside']:g}"] if "outside" in args else []
        txs = [json.dumps(t).encode() for t in [*pending, {"request": request}]]
        out.append((" ".join(" ".join(label + receipts).split()), txs))
        pending = []
    return out


def on_base(steps=FIXED):
    """Each call's outcome on the base: ``spec/``'s resolution, as ``fishery_machine.py`` runs it."""
    run, receipts, rows = Run(), [], []
    for name, args in steps:
        if name == "grow":
            run.grow()
        elif name == "receipt":
            receipts.append(args)
        else:
            haul = args.get("haul")
            act = ex.Act(name, CASE, {"haul": haul} if haul else {}, args.get("ident"))
            change = {"stock": args["outside"]} if "outside" in args else {}
            given = fa.inputs(act, receipts, change, args.get("unreachable", False))
            run.x, v = run.ev.resolve(run.x, given)
            rows.append(json.loads(json.dumps(fa.outcome(v))))
            receipts = []
    return rows


def rpc(port, path):
    """The ``result`` of one call to the node's RPC on 127.0.0.1; RuntimeError on its error."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/{path}", timeout=30) as response:
            return json.load(response)["result"]
    except urllib.error.HTTPError as err:
        raise RuntimeError(f"{path}: {json.load(err).get('error')}") from None


def answers(port):
    """Whether the node's RPC on 127.0.0.1 answers ``status``."""
    try:
        rpc(port, "status")
    except (OSError, RuntimeError, ValueError):  # refused, not yet serving, or its error
        return False
    return True


def on_node(port, txs_by_call):
    """Each call's outcome through the node, with its block and sequence index: every transaction is
    broadcast and waited on until committed, the request last."""
    rows = []
    for txs in txs_by_call:
        for tx in txs:
            result = rpc(port, f"broadcast_tx_commit?tx=0x{tx.hex()}")
            for phase in ("check_tx", "tx_result"):
                if result[phase]["code"] != 0:
                    raise RuntimeError(f"{tx!r} refused at {phase}: {result[phase]['log']}")
        data = json.loads(base64.b64decode(result["tx_result"]["data"]))
        rows.append((data["outcome"], int(result["height"]), data["seq"]))
    return rows


@contextlib.contextmanager
def started(app, home, ready=None):
    """Serve ``app`` at the node's ``proxy_app`` and start the node in ``home``; yield its process once
    ``ready()`` holds (by default, a first commit) and the node's RPC answers; stop the node by its own
    PID after, then the server. The RPC is waited on whatever ``ready`` says: after a restart the
    handshake replays the stored blocks to the application before the node opens its RPC."""
    with server.running(app, home.abci):
        proc = configure.start(BINARY, home, proxy_app=None)
        try:
            deadline = time.monotonic() + 30
            while not ((ready() if ready else app.commits) and answers(home.rpc)):
                if proc.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError((home.path / "node.log").read_text()[-2000:])
                time.sleep(0.2)
            yield proc
        finally:
            configure.stop(proc)


@contextlib.contextmanager
def serving(app, timeout_commit=None):
    """A node in a fresh home with ``app`` at its ``proxy_app``, running; yield the home."""
    with configure.node_home(BINARY, timeout_commit) as home, started(app, home):
        yield home


def differs(base, node):
    """The positions of the calls whose outcomes differ."""
    return [k for k, (b, n) in enumerate(zip(base, node, strict=True)) if b != n]


def status(base, node):
    """The exit status: 1 if any call's outcomes differ, else 0."""
    return 1 if differs(base, node) else 0


def cells(o):
    """One side's outcome as table cells: decision, refused by, move, n, gauges."""
    refused = "/".join(name for _, names in o[1] for name in names) or "-"
    read = "-" if o[4] is None else "unknown" if isinstance(o[4], dict) else f"{o[4]:.2f}"
    return f"{o[0]:<9} {refused:<12} {o[2] or '-':<8} {o[3]:>2} {read:>6}"


def table(labels, base, node):
    """The comparison's lines: a head, then each call's base and node outcomes and their mark."""
    head = f"{'decision':<9} {'refused by':<12} {'move':<8} {'n':>2} {'gauges':>6}"
    lines = [f"{'call':<36}| base (spec/){' ' * 29}| node (CometBFT {fetch.PIN['tag']})"]
    lines.append(f"{'':<36}| {head} | {head} |")
    where = differs(base, [x[0] for x in node])
    for k, (label, b, (n, height, seq)) in enumerate(zip(labels, base, node, strict=True)):
        mark = "DIFFERS" if k in where else "same"
        lines.append(f"{label:<36}| {cells(b)} | {cells(n)} | {mark:<7} block {height} seq {seq}")
    return lines


def main():
    plan, base = calls(), on_base()
    with serving(fa.FisheryApp()) as home:
        node = on_node(home.rpc, [txs for _, txs in plan])
    print("\n".join(table([label for label, _ in plan], base, node)))
    outcomes = [n for n, _, _ in node]
    print(f"\n{len(base)} calls, {len(differs(base, outcomes))} differ")
    return status(base, outcomes)


if __name__ == "__main__":
    sys.exit(main())
