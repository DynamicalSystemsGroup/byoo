"""The board's base components: each block computed from a game's declarations alone (D-1, D-4).

:func:`board` takes a :class:`~logical.declarations.GameDeclaration` and the bound slots' fillings and returns
the binding, so that a game wires nothing. Seven blocks are components (intake, role assignment, role
check, measure inputs, rule check, raise events, ledger rules); three are function slots whose body here is
the base's fixed glue around the game's content (state check over the named conditions, advance over
tau, metric evaluation over cond_i). A null part takes the null filling of ``minimal`` (spec 4.8).
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterator, Mapping
from dataclasses import dataclass, replace
from typing import NamedTuple, get_args

from functional import base as ex
from functional.base import ALLOWED, Event, Pos
from functional.model import Filling, NullFill

from logical import oracles, resolution
from logical.declarations import (
    A_Y,
    Action,
    Condition,
    Coupling,
    EventKind,
    GameDeclaration,
    Play,
    Undetermined,
    refuse_envelope,
)

LoopBinding = resolution.LoopBinding


@dataclass(frozen=True)
class Declared(LoopBinding):
    """A board's binding with the declarations it was built from, which listing evaluation reads (FA-1, I-5)."""

    decl: GameDeclaration | None = None


APPLIED = ("applied",)
Fill = Callable[[Mapping[str, object]], dict]
STRONG = {"MUST": False, "MUST NOT": True, "SHOULD": False, "SHOULD NOT": True}
"""Each strength's negation flag: a NOT condition fails when it holds."""


@dataclass(frozen=True)
class Row:
    """One row of a listing: an action afforded and granted, its parameters' names, its Rel_a values.

    ``rel`` maps each variable of Rel_a to its value on the belief: a variable of K to its record (value, token,
    source and time) or None where unobserved, ``"σ"`` to the case's position (the positions of every case for a
    row of no case), ``"y"`` to the last assessment with its index. ``case`` is None for the assessment.

    ``verdict`` is the resolution's decision on the action proposed with no parameter values (G-11), on the same state,
    except where ``unevaluated`` says a check was not evaluated: a permissible decision, or a refusal with its reasons. ``warnings`` are the state check's, kind and guard name, a refused
    row's included. ``estimate`` is the rule's estimate where the action has a rule and the check reached it, else
    None; it is also None for a write whose declared values come from its parameters, since a row has none and
    would forecast nothing written (the parameterised listing form is the physical refinement of boundaries row 3).
    For such a write the rule is not evaluated: the row's verdict covers the grant, the identity and the guards,
    not the rule, and ``unevaluated`` says so. ``unevaluated`` names the checks the verdict did not evaluate:
    ``("rule check",)`` for that write where it declares a rule, empty otherwise.

    ``plays`` are the playbook's plays whose address the row meets, in declared order (C-B5.3, C-P6): chosen by the
    actor's roles and the case's stage alone, and apart from the action's own guidance.
    """

    action: str
    case: str | None
    params: tuple[str, ...]
    rel: Mapping[str, object]
    verdict: ex.Permissible | ex.Refusal
    warnings: tuple[tuple[str, str], ...]
    estimate: ex.Estimated | None
    unevaluated: tuple[str, ...] = ()
    plays: tuple[Play, ...] = ()


@dataclass(frozen=True)
class Rows:
    """Listing's value: the actor's rows at index ``n`` (FA-1, I-4): the actor, none where unverified."""

    actor: ex.Who | None
    n: int
    rows: tuple[Row, ...]

    def filtered(self, move: ex.Act) -> Rows:
        """The rows of the move's case, and those naming no case; every row for a move of no case."""
        keep = tuple(r for r in self.rows if move.case in (None, r.case) or r.case is None)
        return Rows(self.actor, self.n, keep)


@dataclass(frozen=True)
class Replied(ex.Reply):
    """Reply's result on a permissible decision with a listing: the decision with the move result and the move's rows (I-3)."""

    listing: Rows | None = None
    processed: oracles.ProcessedResult | None = None


def reply(i: Mapping[str, object]) -> dict[str, object]:
    """The base's reply, with the listing and an execute's result: returned only on a permissible decision, filtered to its move.

    ``listing`` is fed by CL-5 in the closed loop and absent in section 4's resolution alone (FR-48), where reply
    gives the decision with the move result only. ``processed`` is fed by W-54 and none unless an execute ran (I-3).
    """
    dec, move_result, shown = i["decision"], i["move_result"], i.get("listing")
    done = i.get("processed")
    if not isinstance(dec, ex.Permissible) or (shown is None and done is None):
        return {"result": ex.Reply(dec, move_result)}
    rows = None if shown is None else shown.filtered(dec.move)
    result = None if done is None else done.filtered(dec.move)
    return {"result": Replied(dec, move_result, rows, result)}


BASE = {
    "base": {**ex.BASE["base"], "reply": reply},
    "constants": ex.BASE["constants"],
    "conforms": {
        **ex.BASE["conforms"],
        resolution.Processed: lambda v: True,
        resolution.Listing: lambda v: True,
    },
}
"""The keyword arguments :func:`functional.evaluate.run` takes for the FA-1 resolution."""


class Raw(NamedTuple):
    """Measures: each measure's output on the belief and, for an estimate, on the as-if belief; the reads."""

    now: tuple
    as_if: tuple | None
    reads: Mapping


def oracle_calls(
    measures: tuple[Callable[[Mapping], object], ...],
    processes: Mapping[str, Callable[[oracles.Scoped], tuple]] | None = None,
) -> Fill:
    """The oracle calls' filling: measures ell_i, each on its metric's input values, and the execute's process hooks.

    A measure over the unknown mark is not called, and one that raises is a code failure (C-P2.6, C-B5.10).

    ``processes`` is the rig's process hook of each execute, by its name: ``Scoped`` to one output per item
    (the hosted oracle, FA-1 item 3). An execute with none runs the metric's measures on each item.
    """

    def fill(i: Mapping) -> dict:
        if (q := i["questions"]) is None:
            return {"raw": None}
        if isinstance(q, oracles.Scoped):
            run = (processes or {}).get(q.action) or (measures and oracles.metric_process(measures))
            if not run:
                raise LookupError(f"no process hook is bound for the execute {q.action!r}")
            # an oracle's fault is its answer for each item (C-B2.5, C-B5.37)
            out = ex.supplied(lambda s: tuple(run(s)), q)
            if ex.unmeasured(out):
                q = q._replace(
                    items=tuple(it._replace(refusal=_unanswered(q.action, out)) for it in q.items)
                )
                out = (None,) * len(q.items)
            return {"raw": oracles.OracleRaw(q.action, q, out)}

        def ell(inputs: tuple) -> tuple:
            return tuple(ex.measured(f, v) for f, v in zip(measures, inputs, strict=True))

        return {"raw": Raw(ell(q.now), None if q.as_if is None else ell(q.as_if), q.reads)}

    return fill


_oracle_calls = oracle_calls  # ``board``'s parameter of the same name hides the function inside it


def intake(d: GameDeclaration) -> Fill:
    """A, P_a and X_k: checks the draft's name, parameters and case, and returns the move."""

    def fill(i: Mapping) -> dict:
        # a spent identity is not decided again
        if (r := ex.earlier(i["held"], i["draft"], logs=d.ledger is not None)) is not None:
            return r
        dr, found, a = i["draft"], [], d.action(i["draft"].action)
        if d.metric and dr.action == A_Y:
            found = [("malformed draft", A_Y)] if dr.params else []
            found = found or ([(d.assessment_case, A_Y)] if dr.case is not None else [])
        elif a is None:
            found = [("undeclared action", dr.action)]
        elif not set(dr.params) <= a.params or (a.valid and not ex.holds(a.valid, dr.params)):
            found = [("malformed draft", dr.action)]
        elif dr.case not in i["held"].sigma and not (a.kind != "write" and dr.case is None):
            found = [("case not held", dr.action)]
        verdict = ex.refused(found) if found else ALLOWED
        return {"move": None if found else dr, "verdict": verdict}

    return fill


def role_assignment(d: GameDeclaration) -> Fill:
    """rho(alpha), the union of mu over the actor's claims (the one role none under an empty roles slot)."""
    mu = d.roles.mu if d.roles else None

    def fill(i: Mapping) -> dict:
        a = i["actor"]
        if a is None or mu is None:
            return {"roles": None if a is None else frozenset({"none"})}
        return {"roles": frozenset(r for c in a.claims for r in mu.get(c, ()))}

    return fill


def role_check(d: GameDeclaration) -> Fill:
    """Gamma: allows if a held role has a grant of the name at the case's stage, a grant with no role or no stage counting."""

    def fill(i: Mapping) -> dict:
        u, roles, positions = i["move"], i["roles"], i["positions"]
        if u is None or roles is None or positions is None:
            return {"verdict": ex.SKIPPED}
        at = (
            None if u.action == A_Y or u.case is None else positions[u.case]
        )  # the assessment, and a read of no case, read the empty position
        if d.roles and d.roles.allows(roles, u.action, at and at.stage):
            reads = {"positions": {u.case: at}} if at and d.role_reads else {}
            return {"verdict": ex.Ruling("allowed", reads=reads)}
        return {"verdict": ex.refused([("not permissible to the role", u.action)])}

    return fill


CANNOT = "cannot be determined"
HANDLINGS = ("refuse", "warn", "hold", "allow")
"""The handlings a binding's handler may return for a guard that cannot be determined (C-B5.24)."""


def undetermined_guard(strength: str, handling: str | None) -> tuple[list[str], list[str]]:
    """The refusal kinds and warning kinds of a guard that cannot be determined, given its handler's handling.

    With no handler (``None``) a MUST refuses and a SHOULD warns. A handler's handling stands, except that nothing
    lets a move be actuated past a MUST guard that was not true: its ``warn``, ``hold`` and ``allow`` refuse as cannot be determined
    (a hold leaves the move with a person, so it is not actuated).
    """
    if handling is not None and handling not in HANDLINGS:
        raise ValueError(f"a handler returns one of {HANDLINGS}, not {handling!r}")
    soft = strength.startswith("SHOULD")
    if soft:
        return ([CANNOT] if handling in ("refuse", "hold") else []), (
            [CANNOT] if handling in (None, "warn") else []
        )
    return [CANNOT], ([CANNOT] if handling == "warn" else [])


def _misfit(d: GameDeclaration, fact: str, value: object, by: str) -> str | None:
    """Why ``value``, which ``by`` gave, is of the wrong shape for its kind of fact (C-P1.13), naming the fact and the
    shape found, never the value; None where it fits or where the kind declares no shape. An int fits a float shape,
    and a bool fits only a bool shape: it is never a number. None is checked like any value."""
    shape = d.shape.get(fact)
    if shape is None:
        return None
    shapes = get_args(shape) or (shape,)
    if isinstance(value, bool):
        fits = bool in shapes
    else:
        fits = isinstance(value, shape) or (isinstance(value, int) and float in shapes)
    if fits:
        return None
    return f"{by} gives {fact!r} a value of the shape {getattr(shape, 'found', _named)(value)}, not {getattr(shape, '__name__', shape)}"  # found: the record shape's own description


def _posterior(
    d: GameDeclaration, a: Action, u: ex.Act, obs: Mapping
) -> tuple[dict, dict[str, str], list[str], str | None, dict[str, str], frozenset[str]]:
    """The posterior state of a move: its update applied to the prior, the facts it writes but gives not, those beyond.

    The prior is the case's observed state, at the time of the readings. Each fact the action writes that neither its
    declared values nor its update give is unknown in the posterior, with its reason (C-P2.6); a fact the update gives
    beyond the kinds it declares it writes is returned as such, for the state check to refuse (C-K2.5). The last is the
    reason the move's parameters lack one its values or update need, else None: the check refuses the move for it. The
    fifth gives, by fact, why a value the move gives is of the wrong shape for its kind (C-K2.3): it is not admissible.
    The sixth is every fact the move gives or leaves unknown: its posterior value is the move's, not the record's.
    Where a fact the update reads is the unknown mark, the update is not called: each fact the action writes is unknown
    with the mark's reason (C-P2.6).
    """
    prior = {k: r.value for (c, k), r in obs.items() if c == u.case}
    if not (d.coupled and a.kind == "write"):
        return prior, {}, [], None, {}, frozenset()
    given, beyond, why, unfit = {}, [], None, None
    time = max((r.time for r in obs.values()), default=0)
    reads = sorted(d.updates.reads.get(a.update, ()))
    mark = next((v for k in reads if isinstance(v := prior.get(k), ex.UnknownFact)), None)
    try:
        given = _game(a.declared, u.params)
        if mark is not None:  # an update over an unknown prior is not called (C-P2.6)
            why = mark.reason
        elif a.update is not None:
            moved = dict(_game(d.updates.moves[a.update], prior, u.params, time))
            beyond = sorted(moved.keys() - d.updates.writes[a.update])
            given |= moved
        missing = _game(a.written, u.params) - (given.keys() if mark is None else set())
    except KeyError as gap:
        k, missing = gap.args[0] if gap.args else None, a.wr or frozenset()
        if o := _omitted(a, u, gap):
            why, unfit = (f := f"the move gives no parameter {o!r}"), (CANNOT, f)
        elif isinstance(k, str) and k in set(reads) - prior.keys():
            why = f"the update {a.update!r} has no prior value of {k!r}"
        else:  # a KeyError the game's code raised of its own
            given, missing, unfit = (
                {},
                frozenset(),
                ("code failure", "the game's code raised KeyError"),
            )
    except _Failed as failed:  # the game's code failed: the move is refused at the check (C-B5.10)
        given, beyond, missing, unfit = {}, [], frozenset(), failed.args
    unknown = {k: why or f"the move's update gives no value of {k!r}" for k in sorted(missing)}
    misfit = {k: r for k, v in sorted(given.items()) if (r := _misfit(d, k, v, "the move"))}
    return prior | given, unknown, beyond, unfit, misfit, frozenset(given) | frozenset(unknown)


class _Failed(Exception):
    """A call of the game's code at a check that gave no result: its kind and reason (:func:`_game`)."""


def _typed(v: object) -> object:
    """What the boundary (``ex.supplied``) gave, for a check: a KeyError raised again, for the caller to read as a
    parameter the move omits or a prior value the update lacks; any other failure as :class:`_Failed`, with its kind."""
    if isinstance(v, ex.CodeFailure) and isinstance(v.raised, KeyError):
        raise v.raised
    if kind := ex.unmeasured(v):
        raise _Failed(kind, v.reason)
    return v


def _game(f: Callable, *args: object) -> object:
    """``f(*args)``, a call of the game's code at a check, through the boundary (:func:`_typed`)."""
    return _typed(ex.supplied(f, *args))


def _omitted(a: Action, u: ex.Act, gap: KeyError) -> str | None:
    """The parameter the move omits that a KeyError from the game's code names, else None."""
    k = gap.args[0] if gap.args else None
    return k if isinstance(k, str) and k in a.params - u.params.keys() else None


def _unanswered(name: str, failed: object) -> ex.Ruling:
    """An execute's answer where its hook or its oracle failed: a code failure where it raised, cannot be determined
    where it timed out or could not be reached, with the reason (C-B2.5, C-B5.37)."""
    return ex.refused([(ex.unmeasured(failed), name)], reasons={name: failed.reason})


def _named(x: object) -> str:
    try:
        return type(x).__name__
    except Exception:  # noqa: BLE001  a type whose name cannot be read is still a type
        return "object"


def _shown(x: object, show: Callable[[object], str]) -> str:
    """``show(x)``, or the type's name and a fixed phrase where showing it raises: a reason is never the failure."""
    try:
        return show(x)
    except Exception:  # noqa: BLE001  a reason that cannot be printed is still a reason
        return f"a {_named(x)} that could not be shown"


CANNOT_SAY = ex.CANNOT_SAY
"""What answers and times out or cannot be reached: cannot be determined, never a fault (C-B2.5, C-B2.6, C-K7.5)."""


class Failed(NamedTuple):
    """A coupling's failure, which gives its guard no verdict: ``"malformed answer"`` or ``"code failure"`` (C-K7.5)."""

    kind: str
    reason: str


def _read_value(d: GameDeclaration, fact: str, r: ex.Read) -> object:
    """A fact's observed value, read as a guard reads it: the unknown mark, a shape declared or not, cannot be
    determined with its reason (C-P2.6), and so can a value of the wrong shape, with that reason (C-K2.3)."""
    if isinstance(r.value, ex.UnknownFact):
        raise ex.Unreadable(r.value.reason)
    if wrong := _misfit(d, fact, r.value, "the observation"):
        raise ex.Unreadable(wrong)
    return r.value


class _Prior(Mapping):
    """The observed state as a condition that reads the posterior reads it: the record of a fact the move gives or
    leaves unknown is checked when the condition reads that prior, since its posterior is the move's (C-P2.6, C-K2.3)."""

    def __init__(
        self, d: GameDeclaration, obs: Mapping, case: str | None, moved: Collection[str]
    ) -> None:
        self._d, self._obs, self._case, self._moved = d, obs, case, moved

    def __getitem__(self, key: tuple[str, str]) -> ex.Read:
        r = self._obs[key]
        if key[0] == self._case and key[1] in self._moved:
            _read_value(self._d, key[1], r)
        return r

    def __iter__(self) -> Iterator[tuple[str, str]]:
        return iter(self._obs)

    def __len__(self) -> int:
        return len(self._obs)


def _facts(
    d: GameDeclaration, c: Coupling, phi: Condition, x: ex.Belief, moved: Collection[str]
) -> dict[str, object]:
    """The facts a coupling reads, by its declared names, through the read its condition uses (C-K7.1): the posterior
    for a condition that reads it (C-P2.6), else the case's observed state. Every fact whose read cannot be determined,
    an absent record under a declared shape or a value of the wrong shape included, goes to the coupling as cannot be
    determined with its reason, never as false or a default, and the coupling's answer is the guard's (C-K7.3, C-K2.3).
    A posterior fact in ``moved`` is the move's value, checked as admissible, or unknown, so its record is not read."""

    def read(k: str) -> object:
        if phi.posterior and k in moved:
            return x.after(k)
        r = x.observation.get((x.case, k))
        value = (
            None if r is None else _read_value(d, k, r)
        )  # as the state check reads it, posterior or not
        if phi.posterior:
            return x.after(k)
        if r is None:
            raise ex.Unreadable(f"no value of {k!r} is held")
        return value

    given: dict[str, object] = {}
    for k in c.facts:
        try:
            given[k] = read(k)
        except ex.Unreadable as cannot:
            given[k] = Undetermined(cannot.reason)
    return given


def ask(c: Coupling, facts: Mapping[str, object]) -> bool | Undetermined | None | Failed:
    """The coupling's answer, or its failure: a fault raised is a code failure, and an answer outside the three values
    or its declared schema is a malformed answer; neither shows a value (C-K7.2, C-K7.5, C-B2.5)."""
    try:
        v = c.fn(facts)
    except CANNOT_SAY as cannot:
        return Undetermined(f"what answers could not say: {_named(cannot)}")
    except Exception as failed:  # noqa: BLE001  a fault in what answers is its code failure
        return Failed("code failure", f"what answers raised {_named(failed)}")
    kind = type(v)  # the real type: an answer's ``__class__`` is its own claim
    try:
        fits = v is None or kind is bool or issubclass(kind, Undetermined)
        fits = fits and c.answer(v) is True
    except Exception:  # noqa: BLE001  a schema that cannot test the answer does not pass it
        fits = False
    return v if fits else Failed("malformed answer", "the answer is outside its declared schema")


def state_check(d: GameDeclaration, handler: Callable | None = None) -> Fill:
    """Aff_P, Sc and Wr, then the guards over the named conditions; its reads are what the permissible decision relied on.

    ``handler`` is the binding's, ``(move, (strength, guard name), reason) -> one of`` :data:`HANDLINGS`, asked
    for each guard that cannot be determined; with none a MUST refuses and a SHOULD warns (C-B5.24). Where a coupling
    answers a guard's condition, the guard reads its answer (:func:`ask`); its failure refuses a MUST and warns on a
    SHOULD with its type, naming the coupling, and no handler is asked (C-P2.5, C-K7.5).
    """
    coupled = {c.condition: c for c in d.couplings}

    def fill(i: Mapping) -> dict:
        u = i["move"]
        if u is None or i["positions"] is None:
            return {"verdict": ex.SKIPPED}
        if u.action == A_Y:  # a_y is always in U_P^1
            return {"verdict": ALLOWED}
        a, at = d.action(u.action), i["positions"].get(u.case)
        found, warn, why = [], [], {}
        if not a.afforded_at(at) or not i["afforded"]:
            found.append(("not afforded", u.action))
        row = bool(i.get("row"))  # a listing row has no parameters and no posterior state
        wr, lacking, to = frozenset(), None, None
        try:
            wr = (
                (_typed(d.wr_of(a, True)) if row else _game(a.written, u.params))
                if d.coupled
                else wr
            )
            # tau_a, run here on the inputs advance gives it, so that a fault in it refuses the move;
            # a row runs it where the estimate (a rule's write, no values) or the C-K2 scope does
            est, bare = a.rule and not a.values, at is None and (d.coupled or not row)
            writes = a.kind == "write" and (bare or not (found or (row and not est)))
            to = _game(d.tau, u.action, at, u.params) if writes else None
            # with C-K2 null the state check reads no values, but the estimate (questions_for) does
            if writes and not (d.coupled or row):
                _game(a.declared, u.params)
        except KeyError as gap:  # the values need a parameter the draft omits, or fail
            k = _omitted(a, u, gap)
            lacking = (CANNOT, f"the move gives no parameter {k!r}") if k else None
            lacking = lacking or ("code failure", "the game's code raised KeyError")
        except _Failed as failed:
            lacking = failed.args
        scope = (  # a read or an execute writes nothing and has no tau: it needs no scope
            set(d.scope.get(s.stage, ()))
            if d.coupled and a.kind == "write" and (s := at or to) is not None
            else set()
        )
        found += [("not admissible", k) for k in sorted(wr - scope)]
        obs = i.get("observation") or {}
        post, unknown, beyond, unfit, misfit, moved = (
            (None, {}, (), None, {}, ()) if row else _posterior(d, a, u, obs)
        )
        found += [("not admissible", k) for k in (*beyond, *misfit)]
        why |= misfit
        unfit = unfit or lacking
        if unfit:  # an update that needs a parameter the draft omits, or game code that fails, is refused here
            found.append((unfit[0], a.update or a.name))
            why[a.update or a.name] = unfit[1]
        x = ex.Belief(
            u.case,
            i["positions"],
            obs,
            i.get("last"),
            params=None if row else u.params,
            posterior=post,
            unknown=unknown,
            actuation=i.get("status") or {},
        )
        conds = [(s, d.condition(n)) for s, n in a.guards]
        asked = {}  # forecasts run only where a condition reads one (C-P1.11)
        for strength, phi in conds:
            seen = (
                replace(x, observation=_Prior(d, obs, u.case, moved))
                if phi.posterior
                else replace(x, posterior=None)
            )
            ran, coupling = "condition", coupled.get(phi.name)
            try:
                # a fact the condition reads that an observation gave a value of the wrong shape (C-K2.3)
                for k in sorted(phi.reads):
                    # the unknown mark is an unknown fact, not a value of a shape
                    # a fact the guard's coupling reads is read by _facts and given to it (C-K7.3)
                    # a posterior fact the move gives or leaves unknown is read as the move's, not the record's
                    if (r := obs.get((u.case, k))) and (
                        (coupling is None or k not in coupling.facts)
                        and not (phi.posterior and k in moved)
                    ):
                        _read_value(d, k, r)
                if phi.forecast:
                    ran = "forecast"
                    state = {k: r.value for (c, k), r in x.observation.items() if c == u.case}
                    # a forecast over an unknown fact is not called (C-P2.6)
                    for k in sorted(state):
                        if isinstance(state[k], ex.UnknownFact):
                            raise ex.Unreadable(state[k].reason)
                    got = {
                        k: v
                        for k, v in d.updates.forecast(state, phi.over).items()
                        if k in phi.forecast
                    }
                    asked[phi.name] = ex.Change("forecast", u.case, got, phi.over)
                    seen = replace(seen, forecast=got)
                    ran = "condition"
                v = (
                    phi.fn(seen)
                    if coupling is None
                    else ask(coupling, _facts(d, coupling, phi, seen, moved))
                )
            except ex.Unreadable as cannot:
                v = Undetermined(cannot.reason)
            except Exception as failed:  # noqa: BLE001  a failed computation cannot be determined (C-K2.3)
                v = Undetermined(f"the {ran} failed: {_named(failed)}: {_shown(failed, str)}")
            soft = strength.startswith("SHOULD")
            if coupling is not None and isinstance(v, Failed):  # no verdict (C-P2.5, C-K7.5)
                (warn if soft else found).append((v.kind, coupling.name))
                why[coupling.name] = v.reason
                continue
            kind = type(v)  # the real type: a verdict's ``__class__`` is its own claim
            if v is not None and kind is not bool and not issubclass(kind, Undetermined):
                v = Undetermined(f"the condition gave a malformed verdict: {_shown(v, repr)}")
            if v is None or isinstance(v, Undetermined):
                reason = getattr(v, "reason", None)
                why |= {} if reason is None else {phi.name: reason}
                handling = handler(u, (strength, phi.name), reason) if handler else None
                refuse, warns = undetermined_guard(strength, handling)
                found += [(k, phi.name) for k in refuse]
                warn += [(k, phi.name) for k in warns]
            elif v == STRONG[strength]:
                (warn if soft else found).append(
                    ("not met" if soft else "not admissible", phi.name)
                )
        keys = [
            (u.case, k) for k in (d.phi_reads_all() if d.token_reads == "game" else d.phi_reads(a))
        ]
        tokens = {key: r.token if (r := x.observation.get(key)) else 0 for key in keys}
        reads = {
            "positions": x.positions if d.sigma_reads == "all" else {u.case: at},
            "tokens": tokens,
        }
        if asked:
            reads["forecasts"] = asked
        if any(phi.y for _, phi in conds):
            reads["index"] = {"y": None if x.measured is None else x.measured[1]}
        kw = {"warnings": tuple(warn), "reads": reads, "reasons": why}
        return {"verdict": ex.refused(found, **kw) if found else ex.Ruling("allowed", **kw)}

    return fill


def measure_inputs(d: GameDeclaration) -> Fill:
    """beta_i on the belief and, for a rule's action, on the as-if belief (tau_a and the declared values).

    For an execute it is the scope hook's: what the oracle is given (FA-1 item 3), computed after the first
    stage as the estimate is (W-24).
    """

    def fill(i: Mapping) -> dict:
        u, after, positions = i["move"], i["after"], i["positions"]
        a = u and d.action(u.action)
        if u is None or after.status != "allowed":
            return {"questions": None}  # W-24: stage 5 runs only after the first stage allows
        if a and a.kind == "execute":
            q = ex.supplied(a.hooks.scope, d, oracles.Context(u, positions, i["observation"]))
            if ex.unmeasured(q):  # a scope that fails asks one item, refused with its kind
                q = oracles.Scoped(
                    u.action,
                    (oracles.Item(None, u.case, None, None, _unanswered(u.action, q)),),
                    {},
                )
            return {"questions": q}
        if d.metric is None or not (u.action == A_Y or (a and a.rule)):
            return {"questions": None}  # stage 5 runs only for a rule's action and the assessment
        return {"questions": oracles.questions_for(d, positions, i["observation"], u)}

    return fill


def metric_evaluation(d: GameDeclaration) -> Fill:
    """cond_i and epsilon: the assessment L(x) with each metric against its acceptable range, or the estimate and its delta.

    For an execute it is the interpret hook's: the output in context, as ``processed`` (W-54, W-55), and neither
    ``estimate`` nor ``metrics`` (I-1: an oracle result is neither the rule's estimate nor an assessment).
    """
    eps = tuple(metric.eps for metric in d.metric.metrics) if d.metric else ()

    def fill(i: Mapping) -> dict:
        none = {"estimate": None, "metrics": None, "processed": None}
        if (raw := i["raw"]) is None:
            return none
        if isinstance(raw, oracles.OracleRaw):
            got = ex.supplied(d.action(raw.action).hooks.interpret, d, raw)
            if ex.unmeasured(got):  # an interpret that fails: each item refused with its kind
                no = _unanswered(raw.action, got)
                got = oracles.ProcessedResult(
                    raw.action,
                    tuple(oracles.Answer(it.act, it.case, None, no) for it in raw.scoped.items),
                )
            return none | {"processed": got}
        now = oracles.metrics_of(d, raw.now)
        if raw.as_if is None:  # the assessment: L(x), or the refusal, on metrics
            if isinstance(now, ex.Ruling):
                return none | {"metrics": now}
            within = tuple(v <= e for v, e in zip(now, eps, strict=True))
            return none | {"metrics": ex.Assessment(now, within, raw.reads)}
        return none | {"estimate": oracles.estimate(d, raw.now, raw.as_if, raw.reads)}

    return fill


def rule_check(d: GameDeclaration, handler: Callable | None = None) -> Fill:
    """rule(a) in its form: elementwise, directional with nu, or inform only, under which an estimate with no value
    warns as a SHOULD guard that cannot be determined does, asking ``handler`` (C-K4.7, C-B5.24)."""

    def fill(i: Mapping) -> dict:
        u, est = i["move"], i["estimate"]
        if u is None:
            return {"verdict": ex.SKIPPED}
        if (a := d.action(u.action)) is None or a.rule is None:
            return {"verdict": ALLOWED}
        if isinstance(est, ex.Ruling) and a.rule.form == "inform only":
            found, warn = [], []
            for k, n in zip(est.kinds, est.names, strict=True):
                h = handler(u, ("SHOULD", n), est.reasons.get(n)) if handler else None
                refuse, warns = undetermined_guard("SHOULD", h)
                (found if refuse else warn if warns else []).append((k, n))
            kw = {"warnings": tuple(warn), "reasons": est.reasons}
            return {"verdict": ex.refused(found, **kw) if found else ex.Ruling("allowed", **kw)}
        if isinstance(est, ex.Ruling):  # a malformed measure output: the rule check's own refusal
            return {"verdict": est}
        if est is None:  # the state check refused, so no estimate was computed
            return {"verdict": ex.Ruling("not evaluated", (d.not_evaluated,))}
        return {"verdict": oracles.rule_verdict(d, a, est)}

    return fill


def advance(d: GameDeclaration) -> Fill:
    """Applies tau_a at an actuation (or y at the assessment's) and increments n."""

    def fill(i: Mapping) -> dict:
        dec, o = i["decision"], i["move_result"]
        held, _ = ex.settle(i["held"], i["receipts"])
        sigma, y = dict(held.sigma), held.y
        if ex.moved(dec, o) or ex.sent(dec, o):  # the state as it would be were the move applied
            u = dec.move
            if u.action == A_Y:
                y = (dec.metrics.values, held.n)  # y+ = (L(x), n)
            elif d.action(u.action).kind == "write":  # a read or an execute moves no case (I-2)
                sigma[u.case] = d.tau(u.action, held.sigma[u.case], u.params)
        return {"held": ex.advanced(held, dec, o, sigma, y)}  # n counts the actions processed

    return fill


def _fires(
    k: EventKind,
    u: ex.Act,
    o: ex.MoveResult,
    before: Pos | None,
    now: Pos | None,
    read: bool = False,
) -> bool:
    if read:  # a read moves no case and writes no variable: only an action trigger can name it
        return k.action == u.action
    if k.stage:
        return (before or Pos("")).stage != now.stage
    return u.action == k.action if k.action else k.variable in o.written


def raise_events(d: GameDeclaration) -> Fill:
    """E_B always, E_P from an actuation, E_D from declared actuated writes and from observation's reports."""

    def fill(i: Mapping) -> dict:
        # a repeat raises its decision event alone
        if (events := ex.repeat_events(i)) is not None:
            return {"events": events}
        dec, o, after = i["decision"], i["move_result"], i["held_after"]
        who = (after.n - 1, i["actor"], i["roles"] if i["actor"] else None)  # unverified: no roles
        u = dec.move
        case = u.case if u else None
        made = i.get("processed")  # W-55: an execute's result, recorded only by a rule
        payload = {"decision": dec, "estimate": i["estimate"]} | (
            {} if made is None else {"processed": made}
        )
        payload |= ex.move_field(o)
        events = [Event("decision", case, *who, payload)]
        if o is not None and o.kind in APPLIED and d.metric and u.action == A_Y:
            events.append(Event("measurement", None, *who, {"move_result": o, "y": after.y}))
        elif o is not None and o.kind in APPLIED:
            read = d.action(u.action).kind != "write"
            now = after.sigma.get(case)  # a read of no case has none
            events.append(Event("actuation", case, *who, {"move_result": o, "position": now}))
            ctx = {**u.params, "decision": dec, "estimate": i["estimate"], "move_result": o}
            ctx["processed"] = made
            ctx |= {"position": now, "stage": now.stage if now else None}
            for k in d.events:
                if _fires(k, u, o, dec.reads["positions"].get(case), now, read):
                    payload = {f: ctx[f] for f in k.fields} | _derived(k.derive, ctx)
                    events.append(Event(k.kind, case, *who, payload))
        elif isinstance(dec, ex.Refusal):
            events.append(Event("refusal", case, *who, {"decision": dec, "move_result": o}))
        events += ex.reported(i["reports"], after.n - 1)  # E_D, from W-53
        return {"events": tuple(events)}

    return fill


def _field(ctx: Mapping, name: str) -> object:
    """A log rule's field: ``processed`` is none for a decision that came with no result (W-55)."""
    return ctx.get(name) if name == "processed" else ctx[name]


def _derived(derive: Callable | None, *args: object) -> dict:
    """More payload from a game's ``derive``: the one place an event kind's or a log rule's is called. It runs after
    the write, on the move's result and the position after it, so no check can run it first: it is outside the
    boundary."""
    return dict(derive(*args)) if derive else {}


def ledger_rules(d: GameDeclaration) -> Fill:
    """T(e) and Log: for each event of a named kind, its payload and store."""
    rules = {r.kind: r for r in d.ledger or ()}

    def fill(i: Mapping) -> dict:
        positions, obs, out = i["positions"] or {}, i["observation"] or {}, []
        for e in (e for e in i["events"] if e.kind in rules):
            r, ctx = rules[e.kind], dict(e.payload)
            if "decision" in ctx:
                ctx["move"] = ctx["decision"].move
            payload = ctx if r.fields is None else {f: _field(ctx, f) for f in r.fields}
            if r.sigma:  # Log reads sigma before the resolution (C-K5)
                payload["from"] = positions.get(e.case)
            for k in r.observation_variables:  # Log reads the observation (C-K6)
                payload[k] = (v := obs.get((e.case, k))) and v.value
            derived = _derived(r.derive, e, positions, obs)
            refuse_envelope(r.kind, derived)
            payload |= derived
            out.append((e, payload, (r.store,)))
        return {"payloads": tuple(out)}

    return fill


class Custodian(NamedTuple):
    """The custodian's adapters: the authority (identify) and the ledger's pipeline (None: dropped)."""

    identify: Fill
    pipeline: Fill | None = None


def filling(d: GameDeclaration, handler: Callable | None = None) -> Filling:
    """The game's filling of the FA-1 resolution: components and glue, null fillings where a part is null.

    ``handler`` is the binding's, for the state check and the rule check."""
    fills: dict[str, object] = {
        "intake": intake(d),
        "state check": state_check(d, handler),
    }
    fills |= {"advance": advance(d), "raise events": raise_events(d), "ledger rules": None}
    fills |= {"role assignment": NullFill("{none}"), "role check": NullFill("allowed")}
    fills |= {"measure inputs": NullFill("no question"), "metric evaluation": NullFill("none")}
    fills |= {"rule check": NullFill("allowed")}
    hooked = d.has_executes  # with an execute the measure and metric blocks are filled by the hooks, not null-filled (FR-12)
    null = [
        p
        for p, part in (("role", d.roles), ("metric", d.metric), ("ledger", d.ledger))
        if part is None and not (p == "metric" and hooked)
    ]
    cut = d.off
    if (
        d.metric is None and hooked
    ):  # a game with no metric: W-25 and W-26 stay, C-K3 and C-K4 are null
        cut = (*d.off, *(c for c in ("C-K3", "C-K4") if c not in d.off))
    if d.roles:
        d.check_grants()
        fills |= {"role assignment": role_assignment(d), "role check": role_check(d)}
    if d.metric or hooked:
        fills |= {"measure inputs": measure_inputs(d), "metric evaluation": metric_evaluation(d)}
    if d.metric:
        fills |= {"rule check": rule_check(d, handler)}
    if d.ledger is not None:
        fills["ledger rules"] = ledger_rules(d)
    return Filling(resolution.RESOLUTION, d.name, fills, tuple(null), cut)


def board(
    d: GameDeclaration,
    *,
    sensors: Fill,
    actuators: Fill,
    oracle_calls: Fill | None = None,
    custodian: Custodian,
    handler: Callable | None = None,
) -> Declared:
    """The binding of a game's declarations and a rig's bound slots: the game wires nothing.

    Parameters
    ----------
    d
        The game's declarations.
    sensors, actuators
        observation's and actuate's fillings.
    oracle_calls
        Oracle calls' filling (see :func:`oracle_calls`); none with the metric part null.
    custodian
        The identity and the ledger's pipeline.
    handler
        The binding's handler of a guard that cannot be determined (see :func:`state_check` and :func:`rule_check`,
        which under an inform-only rule asks it of an estimate with no value, by the metric's name); none by default.

    Returns
    -------
    Declared
        The binding (a :class:`LoopBinding`), whose reduced resolution is the game's; it keeps ``decl``.
    """
    if d.ledger is not None and custodian.pipeline is None:
        raise ValueError(f"{d.name!r} declares a ledger: the custodian needs a pipeline")
    if d.ledger is None and custodian.pipeline is not None:
        raise ValueError(
            f"{d.name!r} declares no ledger: a bound ledger pipeline has nothing to run (drop it, or declare ledger rules)"
        )
    binds: dict[str, object] = {
        "request": "the agent",
        "disturbance input": "the world and the systems of record",
        "receipt input": "the actuators",
    }
    binds |= {
        "identify": ex.with_actor(custodian.identify),
        "observation": sensors,
        "actuate": actuators,
    }
    binds["oracle calls"] = oracle_calls or (
        _oracle_calls(()) if d.has_executes else NullFill("the empty family")
    )
    binds["ledger pipeline"] = custodian.pipeline
    return Declared(filling(d, handler), f"{d.name} rig", binds, d)
