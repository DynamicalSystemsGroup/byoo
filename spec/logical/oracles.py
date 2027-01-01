"""The oracle pattern and the expected-metric execute (FA-1 item 3, I-1).

An execute is a tool call that kicks off an oracle's run, writes nothing to the domain and moves no case
(I-2). Its four hooks are read in the board's existing blocks, so no block is added:

======== ================================================== =========================================
Hook     Fixes                                              Computed by
======== ================================================== =========================================
when     the stage, affordance, grants and guards           the existing checks (``at``, ``guards``, Gamma)
scope    what the oracle is given                           measure inputs: :class:`Context` to :class:`Scoped`
process  the oracle's run                                   oracle calls: a bound slot, ``Scoped`` to output
interpret the output in context                             metric evaluation: :class:`OracleRaw` to ``processed``
======== ================================================== =========================================

``processed`` (type :class:`logical.resolution.Processed`) is metric evaluation's port. It reaches reply on W-54 and raise
events on W-55 and no other block: no oracle result is written as an assessment or an observation, and only
``a_y`` writes ``y`` (I-1).

The metric is one filling of the pattern, and :func:`expected_metric` is the first example: for each candidate
action it returns L-hat and Delta (spec 2.3). The resolution computes the same numbers for an action under a rule, with
this module's functions (:func:`questions_for`, :func:`estimate`, :func:`rule_verdict`), so the two cannot differ.
Any game with a metric declares the execute by :func:`consider`, whose hooks default to it.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, replace
from typing import NamedTuple

from functional import base as ex
from functional.base import Act

from logical.declarations import A_Y, Action, GameDeclaration, Hooks, Rule

# What flows between the hooks.


class Context(NamedTuple):
    """What the board gives scope: the move, every position and the observation (records with their tokens)."""

    move: Act
    positions: Mapping[str, ex.Pos | None]
    observation: Mapping[tuple[str, str], ex.Read]


class Item(NamedTuple):
    """One thing the oracle is asked: a candidate (``act``) or the call's own parameters.

    ``now`` is the measure inputs on the belief (or the parameters the process is given) and ``as_if`` those on the
    belief as if the candidate had actuated. ``refusal`` is set where the scope could not form the item.
    """

    act: Act | None
    case: str | None
    now: object
    as_if: object | None = None
    refusal: ex.Ruling | None = None


class Scoped(NamedTuple):
    """OracleInputs of an execute: the items for the process hook, with the reads the permissible decision relies on."""

    action: str
    items: tuple[Item, ...]
    reads: Mapping


class OracleRaw(NamedTuple):
    """Measures of an execute: the process hook's output, one entry per item, with the scoped context."""

    action: str
    scoped: Scoped
    output: tuple


@dataclass(frozen=True)
class Answer:
    """One item's result: its candidate (None for another execute), its case, the value and the ruling.

    The value is an :class:`functional.base.Estimated` for the expected-metric execute. The ruling is the rule's
    verdict on Delta where a rule is declared for the candidate's action, or the refusal the item met.
    """

    act: Act | None
    case: str | None
    value: object = None
    ruling: ex.Ruling | None = None


@dataclass(frozen=True)
class ProcessedResult:
    """A value of Processed: an execute's interpreted result, one answer per item."""

    action: str
    answers: tuple[Answer, ...] = ()

    def filtered(self, move: Act) -> ProcessedResult:
        """The answers of the move (I-3): its candidates, or else those of its case and of no case."""
        named = move.params.get("candidates")
        if named is not None:
            named = (named,) if isinstance(named, Act) else tuple(named)

        def kept(answer: Answer) -> bool:
            if named is not None and answer.act is not None:
                return answer.act in named
            return answer.case in (None, move.case)

        keep = tuple(answer for answer in self.answers if kept(answer))
        return replace(self, answers=keep)


# The metric's computations, shared with the resolution's measure and metric blocks.


def inputs(d: GameDeclaration, positions: Mapping, values: Mapping) -> tuple:
    """Each metric's input values, by case: its bound variables, or the position for ``σ``."""

    def one(c: str, k: str) -> object:
        return positions[c] if k == "σ" else values.get((c, k))

    assert d.metric is not None
    return tuple(
        {c: {k: one(c, k) for k in metric.beta} for c in positions} for metric in d.metric.metrics
    )


def base_reads(d: GameDeclaration, positions: Mapping, observation: Mapping) -> dict:
    """The reads an evaluation of the metrics relies on: each record's token, and the positions if a metric reads them."""
    assert d.metric is not None
    tokens = {
        (c, k): r.token if (r := observation.get((c, k))) else 0
        for c in positions
        for k in d.metric.variables
    }
    return {"tokens": tokens} | ({"positions": dict(positions)} if d.metric.reads_sigma else {})


def questions_for(
    d: GameDeclaration, positions: Mapping, observation: Mapping, u: Act
) -> ex.Questions:
    """beta_i on the belief and, but for ``a_y``, on the as-if belief: tau_a and the declared write values.

    An action that is not a write (a read or an execute) moves no case and writes nothing, so its as-if belief
    is the belief (I-2).
    """
    now = {key: _fit(d, key[1], r.value) for key, r in observation.items()}
    as_if = None
    if u.action != A_Y:
        a = d.action(u.action)
        if a.kind == "write":
            moved = {**positions, u.case: d.tau(u.action, positions[u.case], u.params)}
            declared = {(u.case, k): v for k, v in a.declared(u.params).items()}
            as_if = inputs(d, moved, now | declared)
        else:
            as_if = inputs(d, positions, now)
    return ex.Questions(inputs(d, positions, now), as_if, base_reads(d, positions, observation))


def unknown(inputs: Mapping) -> ex.UnknownFact | None:
    """The first unknown mark among a metric's input values, by case and then fact in sorted order, else none:
    the functional :func:`~functional.base.unknown_input`, under its logical name."""
    return ex.unknown_input(inputs)


def metrics_of(d: GameDeclaration, raw: tuple) -> tuple | ex.Ruling:
    """cond_i on each measure's output: the metrics, or the refusal of a malformed one. An output that is the unknown
    mark or a code failure is not read, and a cond_i that fails gives its own: its metric is of that kind, with its
    reason (C-P2.6, C-B5.10)."""
    assert d.metric is not None
    pairs = list(zip(d.metric.metrics, raw, strict=True))
    vals = [v if ex.unmeasured(v) else ex.supplied(m.cond, v) for m, v in pairs]
    gone = {m.name: v for (m, _), v in zip(pairs, vals, strict=True) if ex.unmeasured(v)}
    bad = [
        (ex.unmeasured(v) or "malformed measure output", m.name)
        for (m, _), v in zip(pairs, vals, strict=True)
        if v is None or m.name in gone
    ]
    return ex.refused(bad, reasons={n: v.reason for n, v in gone.items()}) if bad else tuple(vals)


def estimate(
    d: GameDeclaration, now: tuple, as_if: tuple, reads: Mapping
) -> ex.Estimated | ex.Ruling:
    """L-hat and Delta from the measures' outputs on the belief and the as-if belief, or the refusal."""
    l_now = metrics_of(d, now)
    l_hat = metrics_of(d, as_if)
    if isinstance(failed := l_now if isinstance(l_now, ex.Ruling) else l_hat, ex.Ruling):
        return failed
    return ex.Estimated(l_hat, tuple(a - b for a, b in zip(l_hat, l_now, strict=True)), reads)


def rule_holds(rule: Rule, delta: tuple) -> bool:
    """Whether the rule holds on Delta: elementwise, directional with nu, or inform only (always)."""
    if rule.form == "elementwise":
        return all(x <= 0 for x in delta)
    if rule.form == "directional":
        return sum(n * x for n, x in zip(rule.nu, delta, strict=True)) <= 0
    assert rule.form == "inform only", rule.form  # Rule refuses any other form (C-K4.3)
    return True


def rule_verdict(d: GameDeclaration, a: Action, est: ex.Estimated) -> ex.Ruling:
    """The rule check's verdict on an action's estimate: allowed, or the rule broken."""
    assert a.rule is not None
    if rule_holds(a.rule, est.delta):
        return ex.Ruling("allowed", reads=est.reads)
    reads = est.reads if d.rule_reads else {}
    return ex.refused([("improvement rule broken", a.name)], reads=reads)


# The expected-metric execute.


def _unfit(d: GameDeclaration, positions: Mapping, c: object) -> tuple[str, str] | None:
    """Why a candidate has no estimate: the kind and name of the refusal, or None."""
    if not isinstance(c, Act):
        return ("malformed draft", "candidate")
    if not isinstance(c.action, str) or not all(
        isinstance(v, str | None) for v in (c.case, c.identity)
    ):
        return ("malformed draft", "candidate")  # a value that is not text is never named (LR-6)
    if not ex.keyed(c.params) or (d.ledger is not None and not ex.loggable(c.params)):
        return ("malformed draft", c.action)  # as intake, where the game logs its moves
    if c.action == A_Y:
        return ("not a write action", A_Y)  # x-tilde is defined off a_y (spec 2.3)
    if (a := d.action(c.action)) is None:
        return ("undeclared action", c.action)
    if a.kind != "write":
        return ("not a write action", c.action)
    if not set(c.params) <= a.params or (a.valid and not ex.holds(a.valid, c.params)):
        return ("malformed draft", c.action)
    if c.case not in positions:
        return ("case not held", c.action)
    return None


def candidates(p: Act) -> tuple:
    """The candidates an execute is asked about: its ``candidates`` parameter, one act or several."""
    c = p.params.get("candidates", ())
    return (c,) if isinstance(c, Act) else tuple(c)


def expected_metric_scope(d: GameDeclaration, ctx: Context) -> Scoped:
    """scope: for each candidate, the measure inputs on the belief and on the as-if belief (measure inputs)."""
    items = []
    for c in candidates(ctx.move):
        if why := _unfit(d, ctx.positions, c):
            items.append(
                Item(c if isinstance(c, Act) else None, None, None, None, ex.refused([why]))
            )
            continue
        q = ex.supplied(questions_for, d, ctx.positions, ctx.observation, c)
        if kind := ex.unmeasured(q):  # the candidate's own game code failed: its answer says so
            items.append(
                Item(
                    c,
                    None,
                    None,
                    None,
                    ex.refused([(kind, c.action)], reasons={c.action: q.reason}),
                )
            )
            continue
        items.append(Item(c, c.case, q.now, q.as_if))
    reads = base_reads(d, ctx.positions, ctx.observation)
    return Scoped(ctx.move.action, tuple(items), reads)


def metric_process(measures: Collection[Callable[[Mapping], object]]) -> Callable[[Scoped], tuple]:
    """process: the metric's measures ell_i on each item's inputs, now and as if (oracle calls).

    A measure over the unknown mark is not called; one that raises is a code failure (C-P2.6, C-B5.10).
    """

    def ell(given: tuple) -> tuple:
        return tuple(ex.measured(f, v) for f, v in zip(measures, given, strict=True))

    def run(s: Scoped) -> tuple:
        return tuple(
            None if it.refusal else (ell(it.now), None if it.as_if is None else ell(it.as_if))
            for it in s.items
        )

    return run


def expected_metric_interpret(d: GameDeclaration, raw: OracleRaw) -> ProcessedResult:
    """interpret: cond_i and epsilon on each item's outputs, giving its L-hat and Delta, and its ruling.

    The ruling is the rule's verdict on Delta where a rule is declared for the candidate's action.
    """
    found = []
    for it, out in zip(raw.scoped.items, raw.output, strict=True):
        if it.refusal:
            found.append(Answer(it.act, it.case, None, it.refusal))
            continue
        est = estimate(d, out[0], out[1], raw.scoped.reads)
        if isinstance(est, ex.Ruling):
            found.append(Answer(it.act, it.case, None, est))
            continue
        a = d.action(it.act.action)
        found.append(Answer(it.act, it.case, est, rule_verdict(d, a, est) if a.rule else None))
    return ProcessedResult(raw.action, tuple(found))


def expected_metric(
    d: GameDeclaration,
    measures: Collection[Callable[[Mapping], object]],
    positions: Mapping,
    observation: Mapping,
    moves: Collection[Act] | Act,
) -> ProcessedResult:
    """The expected-metric execute: L-hat and Delta of one candidate action or several.

    For an action under a rule the values are those the resolution computes; for any other (and for every candidate
    independently of its affordance) they follow spec 2.3's formula: the measures on the belief with the
    candidate's declared writes and tau_a applied, and the difference to the current metrics. Nothing is written.

    Parameters
    ----------
    d
        A game declaration with a metric part.
    measures
        The rig's measures ell_i, as :func:`metric_process` takes them.
    positions, observation
        The belief: every case's position, and the observation's records.
    moves
        The candidate or candidates, each an :class:`functional.base.Act`.

    Returns
    -------
    ProcessedResult
        One answer per candidate, in order: its estimate and, where a rule is declared, its ruling; or a refusal
        in the row of a candidate that has no estimate (undeclared, the assessment, a read or an execute,
        malformed, or of a case not held).
    """
    if d.metric is None:
        raise ValueError(f"{d.name!r} declares no metric part: no expected metric")
    cands = (moves,) if isinstance(moves, Act) else tuple(moves)
    ctx = Context(Act("consider", None, {"candidates": cands}), positions, observation)
    scoped = expected_metric_scope(d, ctx)
    return expected_metric_interpret(
        d, OracleRaw(scoped.action, scoped, metric_process(measures)(scoped))
    )


# Declaring an execute.


def _valid_candidates(p: Mapping[str, object]) -> bool:
    c = p.get("candidates")
    cs = (c,) if isinstance(c, Act) else c
    return isinstance(cs, tuple | list) and len(cs) > 0 and all(isinstance(x, Act) for x in cs)


def consider(
    name: str = "consider",
    *,
    at: Collection[object],
    guards: tuple[tuple[str, str], ...] = (),
    latency: str = "immediate",
    rel: frozenset[str] | None = None,
) -> Action:
    """The execute that considers alternatives, its hooks defaulting to :func:`expected_metric`.

    Its parameter ``candidates`` carries the candidate acts (one or several) in the draft's payload; no new type.
    ``at`` is where it is afforded (``None`` in it for no case); the game grants it by role like any action.
    """
    hooks = Hooks(expected_metric_scope, expected_metric_interpret, latency, metric=True)
    return Action(
        name,
        frozenset({"candidates"}),
        at,
        valid=_valid_candidates,
        guards=guards,
        kind="execute",
        rel=rel,
        hooks=hooks,
    )


def params_scope(d: GameDeclaration, ctx: Context) -> Scoped:
    """scope: the call's own parameters, as the one item the process is given."""
    p = ctx.move
    return Scoped(p.action, (Item(None, p.case, dict(p.params)),), {})


def passthrough(d: GameDeclaration, raw: OracleRaw) -> ProcessedResult:
    """interpret: each item's output, as an answer of its own."""
    return ProcessedResult(
        raw.action,
        tuple(
            Answer(it.act, it.case, None if it.refusal else out, it.refusal)
            for it, out in zip(raw.scoped.items, raw.output, strict=True)
        ),
    )


SCALARS = (str, int, float, bool)


def params_valid(declared: frozenset[str]) -> Callable[[Mapping[str, object]], bool]:
    """The default ``valid`` of an execute: exactly its declared parameters, each a hashable scalar."""

    def valid(p: Mapping[str, object]) -> bool:
        return set(p) == declared and all(isinstance(v, SCALARS) for v in p.values())

    return valid


def execute(
    name: str,
    *,
    at: Collection[object],
    params: frozenset[str] = frozenset(),
    guards: tuple[tuple[str, str], ...] = (),
    latency: str = "immediate",
    scope: Callable[[GameDeclaration, Context], Scoped] = params_scope,
    interpret: Callable[[GameDeclaration, OracleRaw], object] = passthrough,
    reads: frozenset[str] = frozenset(),
    rel: frozenset[str] | None = None,
    valid: Callable[[Mapping[str, object]], bool] | None = None,
) -> Action:
    """An execute of a game's own: its hooks (scope and interpret) and its latency, declared with it.

    The process hook is bound: the rig's ``processes`` entry for ``name`` in
    :func:`logical.components.oracle_calls`.
    """
    return Action(
        name,
        params,
        at,
        valid=valid or params_valid(frozenset(params)),
        guards=guards,
        kind="execute",
        rel=rel,
        hooks=Hooks(scope, interpret, latency, reads=reads),
    )


_UNKNOWN = object()


class Jobs:
    """The custodian-hosted oracle of a long-running run: it holds each job, and a later execute asks it.

    ``run`` is the oracle's work on the parameters it was started with. :meth:`start` and :meth:`ask` are
    ``process`` hooks (they take the :class:`Scoped` items); byoo's state holds no job and no job result (18:35).
    """

    def __init__(self, run: Callable[[Mapping[str, object]], object]) -> None:
        self.run = run
        self.held: dict[str, tuple[str | None, object]] = {}

    def start(self, s: Scoped) -> tuple:
        """Execute 1: start a job per item and return its ticket."""
        tickets = []
        for it in s.items:
            tickets.append(ticket := f"job-{len(self.held)}")
            self.held[ticket] = (it.case, self.run(it.now))
        return tuple(tickets)

    def ask(self, s: Scoped) -> tuple:
        """Execute 2: ask the oracle for each item's job (``job`` is the ticket) or say it is unknown.

        A job is bound to the case it was started for (``None`` for a case-less item): collecting it is a read and
        stays inside the asker's scope. A ticket of another case answers as a ticket that does not exist.
        """
        out = []
        for it in s.items:
            ticket = it.now.get("job")
            case, result = (
                self.held.get(ticket, (None, _UNKNOWN))
                if isinstance(ticket, str)
                else (None, _UNKNOWN)
            )
            out.append(result if result is not _UNKNOWN and case == it.case else "unknown job")
        return tuple(out)


def _fit(d: GameDeclaration, fact: str, value: object) -> object:
    """A metric's input value as its measure reads it: one of the wrong declared shape is the mark, with that reason,
    so the measure is not called and the metric cannot be determined with it (C-K2.3, C-P2.6)."""
    from logical.components import _misfit  # components imports this module

    wrong = not isinstance(value, ex.UnknownFact) and _misfit(d, fact, value, "the observation")
    return ex.UnknownFact(wrong) if wrong else value
