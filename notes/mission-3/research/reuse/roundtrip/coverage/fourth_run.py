"""Fourth-form rules on the engine, as WP35-M6's proof runs them (WP35-C4b; C-P3.5, C-B5.35, C-P4.13).

``spec/`` builds no fourth form and no batch's state (G-N2), so these runs have no base column: that
side is printed as cannot run. The rule is run on M6's application, ``mitigations/proofs/fourth_app.py``,
imported, not copied: one potential, the gap ``g``; ``cut <key> <f>`` has a weighted change of minus the
rate ``r`` (1 at the start) and multiplies ``r`` by ``f``; a fourth-form rule of coefficient 0.5 and
scale 2.0 binds it; a write is applied only by its receipt (W-1). Today's switches are run: *settle
first* on, and off where a run says so, acting under the batch's state only (his ruling of 17:16 (4)
standing; H15). Each run is played through the node, a group of transactions at a time, each waited on
until the application has taken it, and compared with the same application called in process with a
block per group; the line shows each move's state, and the potential's change once nothing is pending.

``python fourth_run.py [<run> ...]`` (default: every run) prints the lines; the exit status is 1 if any
line differs.
"""

import sys
import time
from pathlib import Path

PROOFS = Path(__file__).resolve().parents[3] / "mitigations" / "proofs"
sys.path.insert(0, str(PROOFS))

import fourth_app as fo  # WP35-M6's application, and WP33's node through it
from fourth_app import abci, compare

RUNS = {
    "batch": (2, True, [[fo.cut("a", 0.5), fo.cut("b", 0.5)], [fo.receipt("a")]]),
    "batch_both": (
        2,
        True,
        [[fo.cut("a", 1.5), fo.cut("b", 1.5)], [fo.receipt("a")], [fo.receipt("b")]],
    ),
    "batch_settle_off": (
        2,
        False,
        [[fo.cut("a", 0.5), fo.cut("b", 0.5)], [fo.receipt("a")], [fo.receipt("b")]],
    ),
    "null": (
        None,
        True,
        [[fo.cut("a", 0.5)], [fo.cut("b", 0.5)], [fo.receipt("a")], [fo.receipt("b")]],
    ),
    "zero": (None, True, [[fo.cut("a", 0.0)], [fo.receipt("a")], [fo.cut("b", 0.5)]]),
    "inside": (None, True, [[fo.cut("a", 0.75)], [fo.receipt("a")], [fo.cut("b", 0.5)]]),
}
"""Each run: the count that closes a batch (None, the null), *settle first*, and its groups of transactions."""


def app_for(name):
    close_at, settle_first, _ = RUNS[name]
    return fo.Fourth(close_at=close_at, settle_first=settle_first)


def state(app):
    """Each move's state, and the potential's change once no move is sent or waiting."""
    moves = ", ".join(f"{k} {s}" for k, s in app.states().items())
    settled = not set(app.states().values()) & set(fo.PENDING)
    return moves + (f"; change {app.change():g}" if settled else "")


def label(group):
    shown = []
    for tx in group:
        kind, value = fo.decode(tx)
        shown.append(
            f"cut {value['key']} {value['factor']:g}"
            if kind == "request"
            else f"receipt {value['key']}"
        )
    return ", ".join(shown)


def in_process(name):
    """The states after each group, M6's application called as the node calls it, a block per group."""
    app, out = app_for(name), []
    for group in RUNS[name][2]:
        app.finalize_block(abci.RequestFinalizeBlock(txs=group))
        out.append(state(app))
    return out


def on_node(name, seconds=30):
    """The states after each group through the node, each transaction broadcast and its group waited on."""
    app, out, sent = app_for(name), [], 0
    with compare.serving(app) as home:
        for group in RUNS[name][2]:
            for tx in group:
                result = compare.rpc(home.rpc, f"broadcast_tx_sync?tx=0x{tx.hex()}")
                if result["code"] != 0:
                    raise RuntimeError(f"{tx!r} refused at entry: {result['log']}")
            sent += len(group)
            deadline = time.monotonic() + seconds
            while app.seq < sent:  # the application's own state, never a fixed sleep
                if time.monotonic() > deadline:
                    raise RuntimeError(f"{name}: not taken in {seconds} s")
                time.sleep(0.1)
            out.append(state(app))
    return out


def report(name, node):
    """The lines (a head, a line a group, the count) and the exit status."""
    want, groups = in_process(name), RUNS[name][2]
    lines = [f"run {name}", f"{'group':<26}| {'base (spec/)':<18}| {'M6, in process':<34}| node"]
    where = [k for k, (w, n) in enumerate(zip(want, node, strict=True)) if w != n]
    for k, (group, w, n) in enumerate(zip(groups, want, node, strict=True)):
        mark = "DIFFERS" if k in where else "same"
        lines.append(f"{label(group):<26}| cannot run (G-N2) | {w:<34}| {n:<34}| {mark}")
    return [*lines, "", f"{len(groups)} groups, {len(where)} differ"], 1 if where else 0


def main(argv):
    status = 0
    for name in argv or RUNS:
        lines, one = report(name, on_node(name))
        print("\n".join(lines), end="\n\n")
        status |= one
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
