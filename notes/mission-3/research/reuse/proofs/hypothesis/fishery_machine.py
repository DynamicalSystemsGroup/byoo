"""The fishery driven through Hypothesis's stateful testing, against spec/ (the recommendation, section 3).

A rule-based state machine plays each call on the base (``tests/contract_examples/fishery.py`` through spec/) and
on ``Plain``, a plain-Python statement of what the call gives under the null batch, and compares the two. Its
invariants are the ones the recommendation names that spec/ implements today: the resolution index only grows
(E-6), the decision and move machines (C-B5.25), identities (C-B5.26, E-9) and each case's chain (C-B3.8), with the
fishery's metric range. It first plays the fixed sequence once and prints its outcomes beside the base's, then lets
Hypothesis generate sequences. It writes the fixed sequence's lines for the TLA+ trace check and compares them with
``proofs/tla/FisheryTrace.tla``. Run: ``uv run --with hypothesis==6.179.0 python <this file>``.
"""

from __future__ import annotations

import sys
from collections import namedtuple
from pathlib import Path
from typing import ClassVar

ROOT = Path(__file__).resolve().parents[6]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "spec")]  # import spec as the tests do

from contract_examples.fishery import CASE, START, Run, grown
from functional import base as ex
from hypothesis import settings
from hypothesis import strategies as st
from hypothesis.stateful import (
    RuleBasedStateMachine,
    invariant,
    rule,
    run_state_machine_as_test,
)

SAYS = {"done": ("done", None), "mismatch": ("mismatch", None)}
SAYS |= {s: ("declined", s) for s in ("deferred", "compensated")}
SETTLES = {"done": "applied", "mismatch": "stale", "compensated": "stale", "deferred": "queued"}
"""What each receipt makes of a queued move (C-B5.25, C-B5.27), stated apart from spec/'s table."""
GENERATED = settings(
    max_examples=300, stateful_step_count=30, deadline=None, database=None, derandomize=True
)
"""The generated run: fixed examples (derandomised), so each run prints the same counts."""
TRACE = Path(__file__).resolve().parents[1] / "tla" / "FisheryTrace.tla"
GUARDS = (
    ("under_quota", lambda p, haul: p.catch + haul > START["quota"]),
    ("stock_sighted", lambda p, haul: p.stock <= 0),
)
"""The harvest's MUST guards, in the declared order: each entry names the guard and when it fails."""


class Plain:
    """The reference: one case, one actor, the null batch (each call closes its batch), as E-1 to E-12 say."""

    def __init__(self) -> None:
        self.n, self.opened, self.catch, self.stock = 0, False, START["catch"], START["stock"]
        self.moves: dict[object, str] = {}  # each move's state, by its key (E-10)
        self.queue: dict[object, str] = {}  # the queued moves' actions
        self.spent: dict[str, object] = {}  # each spent identity's first move (E-9)

    def grow(self) -> None:
        self.stock = grown({"stock": self.stock}, 1)["stock"]

    def call(self, action, haul, ident, receipts, unreachable, outside):
        for key, says in receipts:  # each receipt clears before the request (E-5, E-7)
            if self.moves.get(key) == "queued" and SETTLES[says] != "queued":
                self.moves[key] = SETTLES[says]
                if self.queue.pop(key) == "open_season" and SETTLES[says] == "applied":
                    self.opened = True
        n, self.n = self.n, self.n + 1
        if ident in self.spent:  # a repeat: no decision taken again, nothing actuated
            out = ("admitted", (), self.moves[self.spent[ident]], n, None)
        else:
            out = self._decide(action, haul, ident, unreachable, outside is not None, n)
        if outside is not None:
            self.stock = outside  # the outside change, after the reads
        return out

    def _decide(self, action, haul, ident, unreachable, changed, n):
        read, kinds, names = (self.stock if action == "harvest" else None), [], []
        if self.opened == (action == "open_season"):
            kinds, names = ["not afforded"], [action]
        if action == "harvest":  # every kind found, as the game declares no combination (6.2)
            failed = [g for g, bad in GUARDS if bad(self, haul)]
            kinds, names = kinds + ["not admissible"] * len(failed), names + failed
        if names:
            return ("refused", ((tuple(kinds), tuple(names)),), None, n, read)
        state = "queued" if unreachable else "stale" if changed and haul else "applied"
        key = n if ident is None else ident
        self.moves[key] = state
        if state == "queued":
            self.queue[key] = action
        elif state == "applied" and haul:
            self.catch, self.stock = self.catch + haul, max(0.0, self.stock - haul)
        elif state == "applied":
            self.opened = True
        if ident is not None:
            self.spent[ident] = key
        return ("admitted", (), state, n, read)


def outcome(v) -> tuple:
    """The base's outcome of one call: decision, refusals, the reply's move state, the index, and the gauges'
    reading where a harvest's guards read it (another call's observation may carry it as news: not compared)."""
    reply, seen = v["reply.result"], (v["observation.observation"] or {}).get((CASE, "stock_sonar"))
    read = seen.value if seen is not None and v["request.draft"].action == "harvest" else None
    refusals = tuple((k, names) for _, k, names in getattr(reply.decision, "refusals", ()))
    (n,) = {e.n for e in v["raise events.events"]}
    return (reply.decision_state, refusals, reply.move_state, n, read)


Row = namedtuple("Row", "label action haul ident receipts base plain catch repeat")


class Fishery(RuleBasedStateMachine):
    checks: ClassVar[dict[str, int]] = {}
    found: ClassVar[list[Row]] = []

    def __init__(self) -> None:
        super().__init__()
        self.run, self.plain, self.pending = Run(), Plain(), []
        self.v, self.calls, self.rows, self.findings = None, 0, [], []
        self.chains: dict[object, list] = {}  # the proof as the pipeline: each case's entries
        self.spent, self.left, self.queued_before = set(), set(), set()

    def _call(self, action, haul=None, ident=None, unreachable=False, outside=None):
        receipts, self.pending = self.pending, []
        self.queued_before = {q.key for q in self.run.x["held"].queue.get(CASE, ())}
        self.spent = set(self.run.x["held"].spent)
        draft = ex.Act(action, CASE, {"haul": haul} if haul else {}, ident)
        change = {} if outside is None else {(CASE, "stock"): outside}
        shock = ex.Shock(change, "unreachable" if unreachable else "receipt")
        sent = tuple(ex.Receipt(CASE, k, *SAYS[s]) for k, s in receipts)
        i = {
            "request": {"credential": "any", "draft": draft},
            "disturbance input": {"disturbance": shock},
            "receipt input": {"receipts": sent},
        }
        self.run.x, self.v = self.run.ev.resolve(self.run.x, i)
        self.calls, self.receipts = self.calls + 1, receipts
        for e in self.v["raise events.events"]:
            chain = self.chains.setdefault(e.case, [])
            chain.append(ex.entry(e, predecessor=chain[-1].env.hash if chain else None))
        base = outcome(self.v)
        plain = self.plain.call(action, haul, ident, receipts, unreachable, outside)
        label = " ".join(
            [action, f"{haul:g}" if haul else "", ident or "", "unreachable" if unreachable else ""]
            + ([f"outside={outside:g}"] if outside is not None else [])
            + [f"+{s}({k})" for k, s in receipts]
        )
        repeat = getattr(self.v["decide.decision"], "repeat", False)
        catch = self.run.world.values()[(CASE, "catch")]
        self.rows.append(
            Row(" ".join(label.split()), action, haul, ident, receipts, base, plain, catch, repeat)
        )
        if base != plain:  # only a repeat after its first move settled: the state kept at spending
            settled = repeat and base[2] == "queued" and plain[2] in ("applied", "stale")
            assert settled and base[:2] + base[3:] == plain[:2] + plain[3:], (base, plain)
            self.findings.append(self.rows[-1])

    def teardown(self):
        Fishery.found.extend(self.findings)

    @rule()
    def grow(self):
        self.run.grow()
        self.plain.grow()

    @rule(data=st.data(), says=st.sampled_from(sorted(SAYS)))
    def receipt(self, data, says):
        self.pending.append((data.draw(st.sampled_from([*self.plain.queue, "h9"])), says))

    @rule(unreachable=st.booleans())
    def open_season(self, unreachable):
        self._call("open_season", unreachable=unreachable)

    @rule(
        haul=st.sampled_from([1.0, 3.0, 4.0]),
        ident=st.sampled_from([None, "h1", "h2"]),
        unreachable=st.booleans(),
        outside=st.sampled_from([None, None, 0.0, 30.0]),
    )
    def harvest(self, haul, ident, unreachable, outside):
        self._call("harvest", haul, ident, unreachable, outside)

    def _checked(self, name: str) -> None:
        Fishery.checks[name] = Fishery.checks.get(name, 0) + 1

    @invariant()
    def index_only_grows(self):
        """E-6 as spec/ has it: one resolution index per call, each call's events at the one before."""
        assert self.run.x["held"].n == self.calls
        assert self.v is None or outcome(self.v)[3] == self.calls - 1
        self._checked("E-6: the resolution index only grows, by one per call")

    @invariant()
    def move_machines(self):
        """C-B5.25: a refusal makes no move; a queued move leaves the queue only as the table says, and never returns."""
        if self.v is None:
            return
        reply = self.v["reply.result"]
        queue = {q.key for q in self.run.x["held"].queue.get(CASE, ())}
        assert (reply.decision_state == "refused") == (reply.move_result is None)
        still = set(self.queued_before)  # in order: a receipt after its move left names none
        for key, says in self.receipts:
            event = ex.Receipt(CASE, key, *SAYS[says]).event
            if key in still and ex.next_state("Move", "queued", event) != "queued":
                still.discard(key)
        assert queue & self.queued_before == still
        self.left |= self.queued_before - queue
        assert not (self.left & queue)
        assert queue == set(self.plain.queue), (queue, self.plain.queue)
        self._checked("C-B5.25: the decision and move machines' transitions")

    @invariant()
    def identities(self):
        """C-B5.26, E-9: spent identities only grow; a refusal spends none; a repeat actuates nothing."""
        if self.v is None:
            return
        spent = set(self.run.x["held"].spent)
        kinds = [e.kind for e in self.v["raise events.events"]]
        assert self.spent <= spent
        if self.v["reply.result"].decision_state == "refused":
            assert spent == self.spent
        if getattr(self.v["decide.decision"], "repeat", False):
            assert "actuation" not in kinds and spent == self.spent
        self._checked("C-B5.26: identities spent once; a repeat actuates nothing")

    @invariant()
    def chains_link(self):
        """C-B3.8: each case's entries, linked from the head the proof keeps, check intact and linked."""
        assert all(ex.check_chain(chain).ok for chain in self.chains.values())
        self._checked("C-B3.8: each case's chain links")

    @invariant()
    def catch_within_quota(self):
        """The fishery's metric, overcatch, stays in its range 0.0."""
        assert self.run.world.values()[(CASE, "catch")] <= START["quota"]
        self._checked("the metric overcatch in its range")


CALM = {"ident": None, "unreachable": False, "outside": None}
"""A harvest's defaults: no identity, a reachable system of record, no outside change."""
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
"""The fixed sequence: the season opened, the gauges' readings, harvests within and past the quota, their receipts."""


def tla_lines(m: Fishery) -> list[str]:
    """The fixed sequence's base outcomes as FisheryTrace.tla's lines: each receipt, the request, the close."""
    lines = []
    for r in m.rows:
        lines += [f'TRcpt("{k}", "{s}")' for k, s in r.receipts]
        act = "open" if r.action == "open_season" else r.action
        lines.append(f'TReq("{act}", {int(r.haul or 0)}, "{r.ident or "none"}")')
        how = r.base[2] if r.base[0] == "admitted" and not r.repeat else "applied"
        ret = r.base[2] or "-"
        lines.append(f'TClose("{how}", "{r.base[0]}", "{ret}", {r.base[3]}, {int(r.catch)})')
    return lines


def fixed() -> Fishery:
    """The fixed sequence played once, every invariant checked after each call."""
    m = Fishery()
    for name, args in FIXED:
        if name == "receipt":
            m.pending.append(args)
            continue
        defaults = {"open_season": {"unreachable": False}, "grow": {}}.get(name, CALM)
        getattr(m, name)(**defaults | args)
        m.index_only_grows(), m.move_machines(), m.identities(), m.chains_link()
        m.catch_within_quota()
    return m


def cells(o) -> str:
    """One side's outcome as table cells."""
    refused = "/".join(n for _, names in o[1] for n in names) or "-"
    read = "-" if o[4] is None else f"{o[4]:.2f}"
    return f"{o[0]:<9} {refused:<12} {o[2] or '-':<8} {o[3]:>2} {read:>6}"


def show(r: Row) -> str:
    """One call's row: the call, the base's outcome, Plain's, and whether they are the same."""
    same = "same" if r.base == r.plain else "DIFFERS"
    return f"{r.label:<36}| {cells(r.base)} | {cells(r.plain)} | {same}"


def main() -> int:
    m = fixed()
    head = f"{'decision':<9} {'refused by':<12} {'move':<8} {'n':>2} {'gauges':>6}"
    print(f"The fixed sequence, played once\n{'call':<36}| base (spec/){' ' * 29}| Plain")
    print(f"{'':<36}| {head} | {head} |")
    for r in m.rows:
        print(show(r))
    lines, text = tla_lines(m), TRACE.read_text()
    block = text[text.index("Trace == <<") :].split(">>", 1)[0].splitlines()[1:]
    same = [ln.strip(" ,") for ln in block] == lines
    print(f"\nThe base's {len(lines)} trace lines are FisheryTrace.tla's: {same}")
    Fishery.checks.clear()
    run_state_machine_as_test(Fishery, settings=GENERATED)
    runs, steps = GENERATED.max_examples, GENERATED.stateful_step_count
    print(f"\nGenerated: {runs} sequences of up to {steps} steps; checks of each invariant:")
    for name, count in Fishery.checks.items():
        print(f"  {count:>6}  {name}")
    print(
        f"Repeats replying with the state kept at spending, not the settled one: {len(Fishery.found)}"
    )
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
