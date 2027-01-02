"""The listing through the node, as an ABCI query, compared with spec/'s (WP35-M7d; C-B5.3, C-B5.37).

``ListingApp`` is the one carrier (``carrier.py``) with a ``query`` method: at the path ``/listing``, with the
credential as its data, it answers the listing on the state the last ``Commit`` left, as CometBFT's
query connection asks (its ``QueryState``), with that block's height. It takes no sequence index and
changes no state (C-B5.37). It runs ``spec/``'s ``logical.listing.evaluate`` over a view of the binding
with the oracle out of reach, as C-B5.3 reads, where ``spec/``'s listing calls the measure's oracle for
the assessment's row: a row an estimate or a measure would need names that ``metric evaluation`` was not
evaluated and gives the first stage's verdict (C-B5.4). The base stays ``spec/``'s listing, so those rows
print as DIFFERS, tagged ``KNOWN``, and do not set the exit status. ``python queries.py <name>`` plays a
sequence of ``sequences/listings.py``: its calls through the node as ``actors.py`` plays them, and at
each ``list`` step the node's ``abci_query`` over RPC on 127.0.0.1 beside the base's listing at the same
point, a fresh run of ``spec/`` through the calls before it. Exit status 1 if any line differs.
"""

import base64
import dataclasses
import importlib
import itertools
import json
import sys
import urllib.parse
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

import actors
import carrier
import compare
from app import fishery_app as fa
from carrier import Carrier
from logical import listing
from logical.declarations import A_Y
from tendermint.abci import types_pb2 as abci

PATH = "/listing"
KNOWN = "known spec/ gap (C-B5.3; node conforms)"
UNEVALUATED = "metric evaluation"


def load(name):
    """``(game, steps, credential)`` for a sequence of ``sequences/listings.py``."""
    found = importlib.import_module("sequences.listings")
    return found.GAMES[name], found.SEQUENCES[name], found.CREDENTIALS[name]


def split(steps):
    """The calls' steps, and each listing as (the requests before it, its credential)."""
    calls, points = [], []
    for name, args in steps:
        if name == "list":
            points.append((len(actors.requests(calls)), args["credential"]))
        else:
            calls.append((name, args))
    return calls, points


def _value(x):
    if isinstance(x, dict):
        return {str(k): _value(v) for k, v in x.items()}
    return x.stage if hasattr(x, "stage") else fa.typed(getattr(x, "value", x))


def shown(rows):
    """A listing as JSON gives it back: the actor, n, and per row its action, case, verdict (allowed, or
    each refusal's kinds and names), warnings, reasons, checks not evaluated, values, estimate and plays."""
    out = []
    for r in rows.rows:
        v, e, plays = r.verdict, r.estimate, [p.text for p in r.plays]
        said = [[list(k), list(n)] for _, k, n in getattr(v, "refusals", ())] or "allowed"
        out.append([r.action, r.case, said, r.warnings, dict(v.reasons), r.unevaluated])
        out[-1] += [_value(dict(r.rel)), e and [str(x) for x in e.l_hat], plays]
    actor = rows.actor and rows.actor.subject
    return json.loads(json.dumps({"actor": actor, "n": rows.n, "rows": out}, default=str))


class ListingApp(Carrier):
    """The carrier answering the listing as a query, from the state the last commit left."""

    def __init__(self, game, close_at=None):
        kept = []

        def run():
            fresh = game.run()
            kept.append(fresh.ev.binding)
            return fresh

        super().__init__(dataclasses.replace(game, run=run), close_at)
        (self.binding,) = kept
        self.lookup = view(self.binding)
        self.fixed, self.height, self.finalizing = self.run.x, 0, 0

    def finalize_block(self, request):
        self.finalizing = request.height
        return super().finalize_block(request)

    def commit(self, request):
        self.fixed, self.height = self.run.x, self.finalizing
        return super().commit(request)

    def query(self, request):
        if request.path != PATH:
            return abci.ResponseQuery(code=1, log=f"no query at {request.path!r}")
        rows = listing.evaluate(self.lookup, self.fixed, request.data.decode())
        rows = conforming(rows, self.binding.decl)
        return abci.ResponseQuery(value=json.dumps(shown(rows)).encode(), height=self.height)


def view(b):
    """The binding with the oracle out of reach: the measure inputs, metric evaluation and rule check unfilled."""
    off = dict.fromkeys(("measure inputs", "metric evaluation", "rule check"))
    binds = {**b.binds, "oracle calls": lambda i: {"raw": None}}
    fills = SimpleNamespace(fills={**b.filling.fills, **off})  # a view: Filling refuses empty slots
    return SimpleNamespace(decl=b.decl, binds=binds, filling=fills)


def conforming(rows, decl):
    """The rows with each the measure or an estimate would need naming ``metric evaluation`` unevaluated
    (the assessment's; a write a rule binds whose values are not its parameters, with the rule check)."""

    def skipped(r):
        a = decl.action(r.action)
        if r.action == A_Y:
            return (UNEVALUATED,)
        bound = a is not None and a.kind == "write" and a.rule and not a.values
        return (UNEVALUATED, "rule check") if bound else r.unevaluated

    kept = tuple(dataclasses.replace(r, unevaluated=skipped(r)) for r in rows.rows)
    return dataclasses.replace(rows, rows=kept)


def known(x, y, first=None):
    """Whether a differing row is the known gap: the node's names the measure unevaluated, the two agree
    on the action, the case, the values and the plays, and the node's verdict, warnings, reasons and
    estimate are the base's or those ``spec/``'s first stage gives for the row (``first``, its row)."""
    same = bool(x and y) and all(x[k] == y[k] for k in (0, 1, 6, 8))
    rest = [r for r in (x, first) if r and all(r[k] == y[k] for k in (2, 3, 4, 7))]
    return same and bool(rest) and UNEVALUATED in y[5]


def through(steps, k):
    """The steps up to and including the k-th request (those after it go with the next request)."""
    at = [i for i, (name, _) in enumerate(steps) if name not in ("grow", "receipt")]
    return steps[: at[k - 1] + 1] if k else []


def on_base(game, calls, points, credential):
    """Each listing on the base: ``spec/``'s, on a fresh run through the calls before it."""
    out = []
    for k, who in points:
        kept = []

        def run(kept=kept):
            fresh = game.run()
            kept.append((fresh, fresh.ev.binding))
            return fresh

        actors.on_base(dataclasses.replace(game, run=run), through(calls, k), credential)
        ((fresh, binding),) = kept
        out.append(shown(listing.evaluate(binding, fresh.x, who)))
        first = conforming(listing.evaluate(view(binding), fresh.x, who), binding.decl)
        out[-1]["first"] = shown(first)["rows"]
    return out


def on_node(port, plan, points):
    """Each call's outcome and each listing through the node: the calls committed, then the query."""
    rows, listings = [], []
    for k, who in [*points, (len(plan), None)]:
        rows += carrier.on_node(port, [txs for _, txs in plan[len(rows) : k]])
        if who is not None:
            ask = f"abci_query?path={urllib.parse.quote(json.dumps(PATH))}&data=0x{who.encode().hex()}"
            got = compare.rpc(port, ask)["response"]
            if got.get("code", 0):
                raise RuntimeError(f"the listing refused: {got.get('log')}")
            listings.append((json.loads(base64.b64decode(got["value"])), int(got["height"])))
    return rows, listings


def cell(row, number):
    """A row's cells: action, case, verdict, plays by their place in the playbook."""
    if row is None:
        return f"{'(none)':<57}"
    v = row[2] if row[2] == "allowed" else "refused " + "/".join(n for _, ns in row[2] for n in ns)
    v = f"{v}, warned {'/'.join(n for _, n in row[3])}" if row[3] else v
    v = f"{v}, not evaluated" if row[5] else v
    plays = ",".join(f"P{number[t]}" for t in row[-1]) or "-"
    return f"{row[0]:<16} {row[1] or '-':<3} {v:<24} {plays:<11}"


def report(game, labels, base, node, points, lists, heights):
    """``actors.drive.report``'s lines with each listing's lines after the call before it."""
    lines, status = actors.drive.report(labels, base, node)
    number = {p.text: k for k, p in enumerate(game.run().decl.playbook, 1)}
    out, where, rows, odd, gap = lines[:2], 0, 0, 0, 0
    for k, (at, who) in enumerate(points):
        out += lines[2 + where : 2 + at]
        where, (b, (n, height)) = at, (lists[k], heights[k])
        mark = "same" if (b["actor"], b["n"]) == (n["actor"], n["n"]) else "DIFFERS"
        status |= mark != "same"
        head = [f"actor {x['actor']} n {x['n']}" for x in (b, n)]
        out.append(f"{'list ' + who:<36}| {head[0]:<57} | {head[1]:<57} | {mark:<7} block {height}")
        first = {(r[0], r[1]): r for r in b.get("first", ())}
        for x, y in itertools.zip_longest(b["rows"], n["rows"]):
            gone = known(x, y, first.get(((x or y)[0], (x or y)[1])))
            status |= x != y and not gone
            label = f"  {(x or y)[0]} {(x or y)[1] or ''}"
            mark = "same" if x == y else "DIFFERS" + f" {KNOWN}" * gone
            out.append(f"{label:<36}| {cell(x, number)} | {cell(y, number)} | {mark}")
            rows, odd, gap = rows + 1, odd + (x != y), gap + gone
    out += lines[2 + where : -1]
    tail = f"{len(lists)} listings of {rows} rows, {odd} differ ({gap} the known spec/ gap)"
    return [*out, f"{lines[-1]}; {tail}"], int(status)


def main(argv):
    game, steps, credential = load(name := argv[0])
    calls, points = split(steps)
    plan = actors.calls(game, calls, credential)
    base, lists = actors.on_base(game, calls, credential), on_base(game, calls, points, credential)
    with compare.serving(ListingApp(game)) as home:
        node, heights = on_node(home.rpc, plan, points)
    lines, status = report(game, [label for label, _ in plan], base, node, points, lists, heights)
    print(f"sequence listings.{name}, game {game.name}")
    print("\n".join(lines))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
