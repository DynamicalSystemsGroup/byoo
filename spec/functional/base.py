"""byoo's base at run time (WP14c, D-5): the values its resolution carries, their predicates, decide and reply.

:mod:`functional.evaluate` is generic; this module gives it what byoo's resolution needs to run, for every
game. Each data type of :mod:`functional.byoo` has a run-time form and a predicate
(:data:`CONFORMS`), each null filling's words a value (:data:`CONSTANTS`), and the two abstract
blocks, decide and reply, the base's fills; :func:`never_replayed` is the guard the resolution declares on its actuate block. :data:`BASE` passes the fills, the null fillings' values and the predicates to the evaluator. ``None``
is what a later block receives where a stage that ended the action would have given its output
(spec 4.1). A refusal on the ``metrics`` or ``estimate`` port is a :class:`Ruling` that refuses or
was not evaluated, never allowed.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass, field, fields, is_dataclass, replace
from datetime import UTC, datetime, timedelta
from typing import ClassVar, NamedTuple

from functional import byoo as b


@dataclass(frozen=True)
class Act:
    """A draft or a move: an action's name, a case, parameter values and an optional identity.

    The identity is the caller's, given where its intent is that the move cannot happen twice. With none, every call is
    a new move; with one, the move resolves once on its case (C-B5.26).
    """

    action: str
    case: str | None = None
    params: Mapping[str, object] = field(default_factory=dict)
    identity: str | None = None


@dataclass(frozen=True)
class Ruling:
    """A verdict: allowed, refused or not evaluated; its kinds (or reason), names, warnings and reads.

    Each warning is a kind with the name it concerns: a guard's (``"not met"`` or ``"cannot be determined"``), or
    under an inform-only rule a metric's, with the estimate's kind (C-K4.7). ``reasons`` holds the reason a guard
    or metric that cannot be determined, a metric that is a code failure, or a failed coupling gave, by its name
    (one that gave none has no entry), and, by fact, why a value a move gives is of the wrong shape (C-K2.3).
    ``earlier`` is set only on intake's verdict for a repeat of a spent identity: the first move's decision, which
    decide returns to the actor who spent it. ``actor`` is set on identify's verdict: the actor it verified.
    """

    status: str
    kinds: tuple[str, ...] = ()
    names: tuple[str, ...] = ()
    warnings: tuple[tuple[str, str], ...] = ()
    reads: Mapping[str, Mapping[object, object]] = field(default_factory=dict)
    reasons: Mapping[str, str] = field(default_factory=dict)
    earlier: Permissible | None = None
    actor: Who | None = field(default=None, compare=False, repr=False)


ALLOWED = Ruling("allowed")
SKIPPED = Ruling("not evaluated", ("an earlier stage ended the action",))


def refused(found: list[tuple[str, str]], **kw: object) -> Ruling:
    """A refusal of the kinds found, each with the declared name it concerns."""
    return Ruling("refused", tuple(k for k, _ in found), tuple(n for _, n in found), **kw)  # type: ignore[arg-type]


def granted(
    grants: Collection[tuple[str, str, str | None]],
    roles: Collection[str],
    action: str,
    stage: str | None,
) -> bool:
    """Whether a grant of the action at the stage (None: no case) is held by one of ``roles``, or by every role.

    Role ``"*"`` holds for every declared role and never for an actor holding none; stage ``"*"`` holds at every stage.
    """
    held = (*roles, "*") if roles else ()
    return any((r, action, s) in grants for r in held for s in (stage, "*"))


def ended(*rulings: Ruling) -> Ruling | None:
    """``not evaluated`` if a ruling read is not allowed: an earlier stage ended the action."""
    return SKIPPED if any(r.status != "allowed" for r in rulings) else None


@dataclass(frozen=True)
class Who:
    """A verified actor, with its claims."""

    subject: str
    claims: tuple[str, ...] = ()


@dataclass(frozen=True)
class Pos:
    """A position: a stage, its AICC step or none, and a status."""

    stage: str
    aicc_step: str | None = None
    status: str = "open"


@dataclass(frozen=True)
class Read:
    """A reading: a value with its record's token, its source, procedure and times (spec 1.1, C-B1.5).

    ``source`` is the system of record's declared name, a label taken as given. ``time`` is the index n of the
    resolution that read it. ``procedure`` is the sensor's declared procedure, a name, and ``taken_at`` the time the
    sensor took the reading (ISO 8601 with offset). Both default to none for a fixture's value; a sensor's reading
    that lacks either is a code failure of the adapter, raised at the read (C-B1.5).
    """

    value: object
    token: int
    source: str
    time: int
    procedure: str | None = None
    taken_at: str | None = None


def instant(n: int) -> str:
    """The time a filling's sensor took a reading at resolution ``n``: ``n`` seconds after 2026-01-01 UTC, ISO 8601."""
    return (datetime(2026, 1, 1, tzinfo=UTC) + timedelta(seconds=n)).isoformat()


@dataclass(frozen=True)
class Belief:
    """The belief x̂ a condition reads: the move's case, every position σ, the observation ξ̂
    and y, the last assessment: None before one, or where no C-K4 condition read brings it. ``forecast`` is the
    facts the condition being checked asked a forecast of, none for a condition that asked none (C-K2.3).

    ``params`` is the move's parameters and ``posterior`` the state after the move (its update applied to the
    observed state, the prior), each None in a listing row, which has neither; ``unknown`` maps each fact the move
    writes but its update does not give to the reason. A guard reads them through :meth:`param` and :meth:`after`,
    which raise :class:`Unreadable` where there is nothing to read (C-P2.6). ``actuation`` maps each case with an actuation
    sent and no receipt to ``"unknown"``, read as ``positions`` is (C-B5.16). The guard judges this belief, the
    observed state before the move; the actuator writes onto the world's values, so the two can differ where a sensor
    and the world do."""

    case: str | None
    positions: Mapping[str, Pos | None]
    observation: Mapping[tuple[str, str], Read]
    measured: tuple | None
    forecast: Mapping[str, object] = field(default_factory=dict)
    params: Mapping[str, object] | None = None
    posterior: Mapping[str, object] | None = None
    unknown: Mapping[str, str] = field(default_factory=dict)
    actuation: Mapping[str, str] = field(default_factory=dict)

    def param(self, name: str) -> object:
        """The move's parameter ``name``; a listing row has no parameters, so there it cannot be read."""
        if self.params is None:
            raise Unreadable("a listing row has no parameters")
        if name not in self.params:
            raise Unreadable(f"the move gives no parameter {name!r}")
        return self.params[name]

    def after(self, fact: str) -> object:
        """The posterior value of ``fact``: the move's update applied to the prior state.

        Cannot be read in a listing row (no posterior state), nor for a fact the move writes that its update does
        not give (``unknown``, with its reason), nor where the value is the unknown mark (with its reason, C-P2.6).
        """
        if self.posterior is None:
            raise Unreadable(NO_POSTERIOR)
        if fact in self.unknown:
            raise Unreadable(self.unknown[fact])
        if fact not in self.posterior:
            raise Unreadable(f"the posterior state holds no {fact!r}")
        if isinstance(v := self.posterior[fact], UnknownFact):
            raise Unreadable(v.reason)
        return v


NO_POSTERIOR = "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"


class Unreadable(LookupError):
    """An input a guard asked of the belief that cannot be read, with its reason: the guard cannot be determined."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True)
class UnknownFact:
    """The mark of an unknown fact, with its reason: the value a reading gives for a fact the world holds no record
    of, such as ``UnknownFact("an unknown fact: no record of 'quota'")`` (C-P2.6).

    The one mark of an unknown fact a value carries: None never stands for one, though a game may declare None as a
    domain value. A guard that reads the mark cannot be determined, with its reason, and no condition tests for it.
    A metric's input value of the wrong declared shape is carried as the mark, with the shape's reason, so its metric
    cannot be determined (C-K2.3).
    """

    reason: str


class Questions(NamedTuple):
    """MeasureInputs: each metric's input values on x̂ and, for an estimate, on x̃; the reads."""

    now: object
    as_if: object | None
    reads: Mapping


class Estimated(NamedTuple):
    """Estimate: L̂ and Δ, with the reads."""

    l_hat: tuple
    delta: tuple
    reads: Mapping


class Assessment(NamedTuple):
    """MetricVector: L(x̂), each metric against its acceptable range, with the reads."""

    values: tuple
    within: tuple
    reads: Mapping


@dataclass(frozen=True)
class Permissible:
    """A permissible decision: the move, the reads its checks relied on, the warnings, and any metrics.

    ``repeat`` marks the first move's decision as returned for a repeat of its identity (C-B5.26). ``actor`` is the
    actor verified when it was decided: only that actor gets the replay.
    """

    move: Act
    reads: Mapping[str, Mapping[object, object]]
    warnings: tuple[tuple[str, str], ...] = ()
    metrics: object = None
    reasons: Mapping[str, str] = field(default_factory=dict)
    repeat: bool = False
    actor: Who | None = field(default=None, compare=False, repr=False)


@dataclass(frozen=True)
class Refusal:
    """The refusals, as (check, kinds, names), in decide's order; the stages not evaluated."""

    move: Act | None
    refusals: tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...]
    skipped: tuple[tuple[str, str], ...] = ()
    reasons: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Shock:
    """A resolution's disturbances: outside change to records, and the disposition of the systems of record."""

    change: Mapping[tuple[str, str], object] = field(default_factory=dict)
    disposition: str = "receipt"


RECEIPT_KINDS = ("done", "mismatch", "declined")
"""What a receipt says (C-B1): the write is done, the token mismatched, or the authority declined it."""
DECLARED = ("compensated", "deferred", "staged")
"""The statuses a declined write may declare (C-B5.15)."""
UNKNOWN = "unknown"
"""The status of an actuation sent that has no receipt (C-B5.16): only a receipt changes it."""


@dataclass(frozen=True)
class Receipt:
    """A receipt: what the authority returned for the actuation of the queued move ``key`` on ``case`` (C-B5.27).

    ``key`` is the move's identity or, where it has none, the index n of the resolution that sent it (C-B5.26).
    ``declared`` names the status a declined write declared.
    """

    case: str | None
    key: object
    kind: str
    declared: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in RECEIPT_KINDS:
            raise ValueError(f"a receipt's kind is one of {RECEIPT_KINDS}, not {self.kind!r}")
        if (self.kind == "declined") != (self.declared in DECLARED):
            raise ValueError(f"a declined receipt names one of {DECLARED}, no other receipt one")

    @property
    def event(self) -> str:
        """The event of the move machine this receipt is (C-B5.25)."""
        return f"the receipt is {self.kind}" + (f" as {self.declared}" if self.declared else "")


@dataclass(frozen=True)
class Queued:
    """A queued move: its ``key``, its ``move`` and what it does when done: the position ``after`` it and ``y``, or none."""

    key: object
    move: Act
    after: Pos | None = None
    y: object = None


@dataclass(frozen=True)
class HeldState:
    """The held state (σ, y, n) and the identities spent: each held case's position or none, the last assessment, the index.

    ``spent`` maps a case and an identity (C-B5.26) to the first move that spent it: its decision and its state now,
    which :func:`settle` updates (C-B5.25), none where its receipt said nothing. ``queue`` holds, per case, its
    queued moves: each has an actuation with no receipt, so its status is unknown (C-B5.16); a case with none has no entry.
    """

    sigma: Mapping[str, Pos | None]
    y: object = None
    n: int = 0
    spent: Mapping[tuple[str | None, str], tuple[Permissible, MoveResult | None]] = field(
        default_factory=dict
    )
    queue: Mapping[str, tuple[Queued, ...]] = field(default_factory=dict)


UNMATCHED = "unmatched receipt"
"""The kind of the event raised for a receipt that names no queued move (C-B5.27): observation reports it, as an
outside change is reported (W-53), and raise events raises it. It is logged only where the game's ledger rule names the
kind (C-K5); the held state keeps no list of it."""


def unmatched(stray: Sequence[Receipt]) -> tuple[Report, ...]:
    """The reports of the receipts that named no queued move, one each."""
    return tuple(Report(UNMATCHED, r.case, {"receipt": r}) for r in stray)


def key_of(move: Act, n: int) -> object:
    """The key a receipt names a move by: its identity or, with none, the index ``n`` of the resolution that sent it.

    The actuation carries it: the actuator is given the move and ``held.n``, and the queue is keyed by it (C-B5.27).
    """
    return n if move.identity is None else move.identity


def status_of(held: HeldState) -> dict[str, str]:
    """The status of each case with an actuation sent and no receipt: ``"unknown"`` (C-B5.16)."""
    return {case: UNKNOWN for case, moves in held.queue.items() if moves}


def settle(held: HeldState, receipts: Sequence[Receipt]) -> tuple[HeldState, tuple[Receipt, ...]]:
    """The held state once ``receipts`` have settled the queued moves they name, and the receipts that named none (C-B5.27).

    A receipt settles by the move machine, and the move's state in ``spent`` with it (C-B5.26): done applies the move,
    mismatch and declined as compensated make it stale, declined as deferred or staged leave it queued. A receipt that
    names no queued move (its key unknown, or its move applied or stale) changes nothing and is returned as unmatched.
    """
    sigma, y, spent = dict(held.sigma), held.y, dict(held.spent)
    queue, stray = {c: list(q) for c, q in held.queue.items()}, []
    for r in receipts:
        if (hit := next((q for q in queue.get(r.case, ()) if q.key == r.key), None)) is None:
            stray.append(r)
        elif (state := next_state("Move", "queued", r.event)) != "queued":
            queue[r.case].remove(hit)
            if (k := (r.case, hit.move.identity)) in spent:
                spent[k] = (spent[k][0], replace(spent[k][1], kind=state))
            if state == "applied":
                sigma[r.case] = hit.after if hit.after is not None else sigma[r.case]
                y = hit.y if hit.y is not None else y
    kept = {c: tuple(q) for c, q in queue.items() if q}
    return replace(held, sigma=sigma, y=y, spent=spent, queue=kept), tuple(stray)


CHANGE_KINDS = ("move", "forecast", "observation")
"""The kind of each change to the state of play (C-P1.10)."""


@dataclass(frozen=True)
class Change:
    """A change to the state of play, with its kind: the facts it gives, and when.

    ``when`` is the index n of the move or the reading, and for a forecast the interval asked for. A move's change
    is on its move result and a forecast's on the reads of the check that asked; an observation's is a report of
    the kind ``observation``, whose facts carry the reading's source and time (C-P1.9, C-P1.11).
    """

    kind: str
    case: str | None
    facts: Mapping[str, object]
    when: object = None

    def __post_init__(self) -> None:
        if self.kind not in CHANGE_KINDS:
            raise ValueError(f"a change's kind is one of {CHANGE_KINDS}, not {self.kind!r}")


DECISION_STATES = ("admitted", "admitted with a warning", "refused")
"""The states a decision ends in (C-B5.25)."""

MOVE_STATES = ("applied", "queued", "stale")
"""A move's kinds, its states: *cannot be determined* is a guard's verdict, the adapter's reply and a pipeline's log outcome (C-B5.18), never a move's."""

ANY = "any event"
Transition = tuple[str, str, str, str]
"""A machine, the state it is in, the event, the state it goes to."""

_ADMITTED = ("admitted", "admitted with a warning")
TRANSITIONS: tuple[Transition, ...] = (
    ("Decision", "reached the decision", "every check allows", "admitted"),
    (
        "Decision",
        "reached the decision",
        "every check allows, and a SHOULD or SHOULD NOT departed",
        "admitted with a warning",
    ),
    ("Decision", "reached the decision", "a check refuses", "refused"),
    *(("Move", a, "the move has nothing to write", "applied") for a in _ADMITTED),
    *(("Move", a, "the move has a write", "queued") for a in _ADMITTED),
    ("Move", "queued", "the receipt is done", "applied"),
    ("Move", "queued", "the stale test fails at actuation", "stale"),
    ("Move", "queued", "the receipt is mismatch", "stale"),
    ("Move", "queued", "the receipt is declined as compensated", "stale"),
    ("Move", "queued", "the receipt is declined as deferred", "queued"),
    ("Move", "queued", "the receipt is declined as staged", "queued"),
    ("Move", "queued", "the system of record is unreachable", "queued"),
    ("Move", "queued", "no receipt arrives", "queued"),
    ("Move", "applied", ANY, "applied"),
    ("Move", "stale", ANY, "stale"),
)
"""The two state machines of C-B5's Interface, exactly and no others (C-B5.25). Applied and stale meet any event."""


def next_state(machine: str, state: str, event: str) -> str | None:
    """The state a machine goes to from ``state`` on ``event``: none where the table has no such transition.

    An event the machine's table does not name is no event: it raises.
    """
    if event not in {on for m, _, on, _ in TRANSITIONS if m == machine and on != ANY}:
        raise ValueError(f"{event!r} is not an event of the {machine} machine")
    for m, frm, on, to in TRANSITIONS:
        if (m, frm) == (machine, state) and on in (event, ANY):
            return to
    return None


def settled(has_write: bool, event: str | None = None) -> str:
    """The state an admitted move ends in within its resolution: queued when it has a write, then settled by ``event``.

    ``event`` is the receipt or stale-test event that settles a queued move; none leaves it queued. A move with
    nothing to write is applied (C-B5.25).
    """
    state = next_state(
        "Move", "admitted", "the move has a write" if has_write else "the move has nothing to write"
    )
    return state if event is None or state != "queued" else next_state("Move", state, event)


@dataclass(frozen=True)
class MoveResult:
    """A move's result: its state (applied, queued or stale), the variables written, and the move's
    changes where the world model's update gave them."""

    kind: str
    written: tuple[str, ...] = ()
    changes: tuple[Change, ...] = ()

    def __post_init__(self) -> None:
        if self.kind not in MOVE_STATES:
            raise ValueError(f"a move's kind is one of {MOVE_STATES}, not {self.kind!r}")


def declared_change(
    writes: Mapping[str, object], after: Pos | None, assesses: bool
) -> tuple[str, ...]:
    """What a move declares it changes: the variables it writes, its case's position, and y for an assessment.

    ``after`` is the position its declared transition leads to, none for an action with no transition. A declared
    transition is a change whatever the case's position now, a stage transition named ``σ``: the stale test reaches
    the position (C-B5.14, C-B5.16). ``assesses`` is true for the assessment, whose change is y. A move that
    declares none (a read or an execute) changes nothing.
    """
    return (
        *sorted(writes),
        *(("σ",) if after is not None else ()),
        *(("y",) if assesses else ()),
    )


def actuation_state(has_change: bool, unreachable: bool, stale: bool) -> str:
    """The state an admitted move ends in at actuation: its path follows from what it declares it changes.

    A move that changes nothing is applied, whatever the system of record returned and whatever the stale test
    found. One that changes something is queued, then settled: unreachable leaves it queued, a failed stale test
    makes it stale, and otherwise the receipt is done.
    """
    event = "the receipt is done"
    if unreachable:
        event = "the system of record is unreachable"
    elif stale:
        event = "the stale test fails at actuation"
    return settled(has_change, event)


def earlier(held: HeldState, draft: Act, logs: bool = False) -> dict | None:
    """Intake's verdict on a draft of the wrong form (C-B5.6) or a repeat (C-B5.26), none otherwise. In a game
    that ``logs`` its moves, a ledger's, parameters Log cannot hash (:func:`loggable`) are of the wrong form."""
    a, key, p = draft.action, (draft.case, draft.identity), draft.params
    odd = not keyed(p) or (logs and not loggable(p))
    if odd or not isinstance(a, str) or not all(isinstance(v, str | None) for v in key):
        names = (a,) if isinstance(a, str) else ()  # a value that is not text is never named
        return {"move": None, "verdict": Ruling("refused", ("malformed draft",), names)}
    if draft.identity is None or key not in held.spent:
        return None
    first = replace(held.spent[key][0], repeat=True)
    return {"move": None, "verdict": Ruling("allowed", names=(a,), earlier=first)}


def with_actor(identify: Callable[[Mapping], dict]) -> Callable[[Mapping], dict]:
    """An authority's fill that also puts the actor it verified on its verdict, so that decide can compare actors."""

    def fill(i: Mapping) -> dict:
        out = identify(i)
        return {**out, "verdict": replace(out["verdict"], actor=out["actor"])}

    return fill


def first_move(held: HeldState, move: Act) -> MoveResult | None:
    """The state now of the first move that spent the move's identity on its case (:func:`settle`): what a repeat returns."""
    return held.spent[(move.case, move.identity)][1]  # type: ignore[index]


def sent(decision: object, result: MoveResult | None) -> bool:
    """Whether this resolution sent the decision's move and it is queued: an admitted first move whose result is queued."""
    return (
        isinstance(decision, Permissible)
        and not decision.repeat
        and result is not None
        and result.kind == "queued"
    )


def advanced(
    held: HeldState, decision: object, result: MoveResult | None, sigma: Mapping, y: object
) -> HeldState:
    """The held state after one resolution, given ``sigma`` and ``y`` as they would be were the move applied (C-B5.16).

    An applied move takes them. A queued one leaves them and joins its case's queue with the position and ``y`` that
    differ, which a done receipt applies (:func:`settle`). Any other leaves them. The index counts the action.
    """
    spent, moved_ = spend(held, decision, result), moved(decision, result)
    if not sent(decision, result):
        return replace(
            held,
            sigma=sigma if moved_ else held.sigma,
            y=y if moved_ else held.y,
            n=held.n + 1,
            spent=spent,
        )
    u = decision.move
    after = sigma.get(u.case) if sigma.get(u.case) != held.sigma.get(u.case) else None
    entry = Queued(key_of(u, held.n), u, after, y if y != held.y else None)
    queue = {**held.queue, u.case: (*held.queue.get(u.case, ()), entry)}
    return replace(held, n=held.n + 1, spent=spent, queue=queue)


def moved(decision: object, result: MoveResult | None) -> bool:
    """Whether this resolution applied the decision's move: a repeat applied nothing."""
    return (
        isinstance(decision, Permissible)
        and not decision.repeat
        and result is not None
        and result.kind == "applied"
    )


def spend(held: HeldState, decision: object, result: MoveResult | None) -> Mapping:
    """The identities spent once this resolution is done: an admitted decision spends its move's identity.

    A refused decision spends none, a move with no identity has none to spend, and a repeat spends no more.
    """
    if not isinstance(decision, Permissible) or decision.repeat or decision.move.identity is None:
        return held.spent
    return {**held.spent, (decision.move.case, decision.move.identity): (decision, result)}


def never_replayed(actuate: Callable[[Mapping], dict]) -> Callable[[Mapping], dict]:
    """The base's guard on any actuate fill: a repeat of a spent identity actuates nothing (C-B5.26).

    The fill never sees a repeat. It is given the outside change alone, as a refusal that has no move would give it,
    so the world takes the change and no write; the move result is the first move's, from ``spent``.
    This guarantee is a property of byoo's declaration (``byoo.RESOLUTION``), which every game and rig uses, so a
    resolution built by hand without the guard on its actuate block is not guarded.
    """

    def fill(i: Mapping) -> dict:
        d = i["decision"]
        i = {
            **i,
            "held": settle(i["held"], i["receipts"])[0],
        }  # the checks read the settled state (C-B5.27)
        if not (isinstance(d, Permissible) and d.repeat):
            return actuate(i)
        out = actuate({**i, "decision": Refusal(None, ())})
        return {**out, "move_result": first_move(i["held"], d.move)}

    return fill


def repeat_events(i: Mapping[str, object]) -> tuple[Event, ...] | None:
    """The events of a repeat: one decision event, marked a repeat, with the first move's state; none for a first move."""
    d, after = i["decision"], i["held_after"]
    if not (isinstance(d, Permissible) and d.repeat):
        return None
    payload = {"decision": d, "estimate": None, "repeat": True} | move_field(i["move_result"])
    return (Event("decision", d.move.case, after.n - 1, i["actor"], i["roles"], payload),)


def move_field(o: MoveResult | None) -> dict[str, MoveResult]:
    """The decision event's ``move_result`` field: present where there is a move, with the state it ends in."""
    return {} if o is None else {"move_result": o}


@dataclass(frozen=True)
class Reply:
    """Reply's result: the decision and, where there is a move, the move's state (C-B5.25).

    A refused decision has no move: its move result is none (C-B5.11).
    """

    decision: Permissible | Refusal
    move_result: MoveResult | None

    def __post_init__(self) -> None:
        if isinstance(self.decision, Refusal) and self.move_result is not None:
            raise ValueError("a refused decision has no move result")

    @property
    def decision_state(self) -> str:
        """Admitted, admitted with a warning or refused."""
        if isinstance(self.decision, Refusal):
            return "refused"
        return "admitted with a warning" if self.decision.warnings else "admitted"

    @property
    def move_state(self) -> str | None:
        """The move's state: none where the decision is refused or no move was made."""
        return None if self.move_result is None else self.move_result.kind


@dataclass(frozen=True)
class Event:
    """A raw event: its kind, case, index, actor and roles, and its payload.

    ``reported`` is true only for an event :func:`reported` raised from an adapter's report, so
    that :func:`entry` persists it as observed whatever its kind: E_D need not be disjoint from the
    base's kinds.
    """

    kind: str
    case: str | None
    n: int
    actor: Who | None
    roles: frozenset[str] | None
    payload: Mapping[str, object]
    reported: bool = False


@dataclass(frozen=True)
class Report:
    """An outside change an adapter reports: its domain event kind, in E_D, its case and the change."""

    kind: str
    case: str | None
    change: Mapping[str, object] = field(default_factory=dict)


def reported(reports: tuple[Report, ...] | None, n: int) -> tuple[Event, ...]:
    """The E_D events raise events raises from observation's reports at index n, one per report.

    No actor made an outside change, so its event carries neither actor nor roles (spec 2.4). Each
    is marked reported, so that :func:`entry` persists it with provenance ``"observed"``: an
    adapter observed the change, and ``"reported"`` is a participant's report with evidence (R-8).
    """
    return tuple(Event(r.kind, r.case, n, None, None, dict(r.change), True) for r in reports or ())


@dataclass(frozen=True)
class Envelope:
    """Env(e): an id from content, the case, the index as time, the actor and roles, the versions in
    force, the kind, the content hash H, the provenance and the predecessor's hash (spec 2.4, C-B3).

    The predecessor is the hash of the case's previous entry in resolution order, None for a case's first
    (C-B3.8); H covers it. ``schema`` is the envelope's version (C-B3.14): H covers the fields
    :data:`COVERED` names for it, and from version 2 on that list includes ``schema``. A subclass
    that adds a field puts it under H only by declaring it in ``covered_extra`` (C-B3.14); a field
    it does not declare is not covered.
    """

    id: str
    case: str | None
    n: int
    actor: Who | None
    roles: frozenset[str] | None
    versions: Mapping[str, str]
    kind: str
    hash: str
    provenance: str
    predecessor: str | None = None
    schema: int = 1
    covered_extra: ClassVar[tuple[str, ...]] = ()


@dataclass(frozen=True)
class Entry:
    """A persisted entry z_e = (Env(e), payload)."""

    env: Envelope
    payload: Mapping[str, object]


PROVENANCES = ("actuated", "observed", "reported", "deviation")
"""What an entry's provenance may be (C-B3.2)."""
_PROVENANCE = {"actuation": "actuated", "measurement": "actuated", "deviation": "deviation"}


def canonical(v: object) -> object:
    """The type-tagged, JSON-ready form of a value that H serialises.

    None, booleans, integers, floats and strings stand for themselves, so ``1`` and ``1.0``, and
    ``True`` and ``1``, hash differently. Sequences are tagged ``"seq"``, mappings ``"map"`` and
    sets ``"set"``, the last two sorted, so neither order counts and no two kinds collide; bytes are
    ``"bytes"`` with their hex, and a dataclass ``"dc"`` with its name and fields.

    Raises
    ------
    TypeError
        For any other value: nothing is serialised by ``repr``.
    """
    if v is None or isinstance(v, str | bool | int | float):
        return v
    if isinstance(v, bytes):
        return ["bytes", v.hex()]
    if is_dataclass(v) and not isinstance(v, type):
        return [
            "dc",
            type(v).__name__,
            [[f.name, canonical(getattr(v, f.name))] for f in fields(v)],
        ]
    if isinstance(v, Mapping):
        return ["map", sorted(([canonical(k), canonical(x)] for k, x in v.items()), key=_dump)]
    if isinstance(v, set | frozenset):
        return ["set", sorted((canonical(x) for x in v), key=_dump)]
    if isinstance(v, tuple | list):
        return ["seq", [canonical(x) for x in v]]
    raise TypeError(f"{type(v).__name__} has no canonical form")


def _dump(v: object) -> str:
    return json.dumps(v, separators=(",", ":"), allow_nan=False)


def keyed(p: object) -> bool:
    """Whether ``p`` is a mapping whose every key is text; one whose keys or entries cannot be read is not."""
    try:
        return isinstance(p, Mapping) and all(isinstance(k, str) for k, _ in p.items())
    except Exception:  # noqa: BLE001  a mapping's own iteration may raise anything
        return False


def loggable(v: object) -> bool:
    """Whether Log can hash ``v``: nested at most 64 deep, a fixed bound and never the interpreter's recursion limit,
    with a canonical form and every number in it finite. A value whose walk raises anything cannot be hashed."""

    def within(v: object, n: int) -> bool:
        if is_dataclass(v) and not isinstance(v, type):
            v = [getattr(v, f.name) for f in fields(v)]
        elif isinstance(v, Mapping):
            v = [*v.keys(), *v.values()]
        if not isinstance(v, list | tuple | set | frozenset):
            return True
        return n > 0 and all(within(x, n - 1) for x in v)

    try:  # Log's own serialisation, so the two cannot drift
        return within(v, 64) and bool(_dump(canonical(v)))
    except Exception:  # noqa: BLE001  a value's own mapping or fields may raise anything
        return False


COVERED: dict[int, tuple[str, ...]] = {
    1: ("case", "n", "actor", "roles", "versions", "kind", "provenance", "predecessor"),
}
"""The envelope fields H covers, per schema version (C-B3.14). Version 1's list is the fields of
the envelope before ``schema`` existed, so its hashes do not move; every later list includes
``schema`` itself, so from version 2 on the version is covered."""


def _h(env: Envelope, payload: Mapping[str, object]) -> str:
    """H over the fields :data:`COVERED` names for the envelope's schema version, the fields the
    envelope's ``covered_extra`` declares, and the payload.

    Raises
    ------
    KeyError
        If the envelope's schema names no known version: it is never hashed over another list.
    """
    covered = [[n, getattr(env, n)] for n in (*COVERED[env.schema], *env.covered_extra)]
    return hashlib.sha256(_dump(canonical([covered, payload])).encode()).hexdigest()


def entry(
    e: Event,
    payload: Mapping[str, object] | None = None,
    *,
    versions: Mapping[str, str] | None = None,
    provenance: str | None = None,
    predecessor: str | None = None,
    schema: int = 1,
    envelope: type[Envelope] = Envelope,
    **extra: object,
) -> Entry:
    """Persist an event: its envelope and payload, the event's own payload by default.

    The provenance is by default observed for an event raised from an adapter's report (C-B3.2),
    and otherwise the event kind's: actuated for an actuation or an assessment's actuation, deviation for
    a deviation, observed otherwise. H is SHA-256 (:mod:`hashlib`) over the
    JSON serialisation of :func:`canonical` applied to every envelope field but the id and H, and
    to the payload; the id is ``"z-"`` and H's first 16 hex digits. Both come from content alone,
    so equal events give equal entries. The envelope carries ``predecessor``, the hash of the case's
    previous entry (C-B3.8), and H covers it. The base keeps no head: the pipeline the custodian binds
    supplies each predecessor's hash, and an entry made with none has none.
    The envelope carries ``schema``, the version of the hash's byte form (C-B3.14): :data:`COVERED`
    names the fields H covers for each version, and an envelope change raises the version, so
    entries of earlier versions stay readable and intact.
    A subclass of the envelope is built through ``envelope`` with its extra fields in ``extra``, so
    that H covers them once, at build (C-B3.14); an ``extra`` name the type lacks raises ``TypeError``.

    Raises
    ------
    ValueError
        If the provenance is not one of :data:`PROVENANCES`, the schema is not a known version
        (:data:`COVERED`), or a float in the content is not
        finite.
    TypeError
        If the content holds a value with no canonical form.
    """
    payload = e.payload if payload is None else payload
    if provenance is None:
        provenance = "observed" if e.reported else _PROVENANCE.get(e.kind, "observed")
    if provenance not in PROVENANCES:
        raise ValueError(f"provenance {provenance!r} is not one of {PROVENANCES}")
    if schema not in COVERED:
        raise ValueError(f"schema {schema!r} is not a known version {tuple(COVERED)}")
    env = envelope(
        "",
        e.case,
        e.n,
        e.actor,
        e.roles,
        dict(versions or {}),
        e.kind,
        "",
        provenance,
        predecessor,
        schema,
        **extra,
    )
    h = _h(env, payload)
    return Entry(replace(env, id=f"z-{h[:16]}", hash=h), payload)


def intact(z: Entry) -> bool:
    """Whether an entry's envelope and payload still give its hash H and id.

    An envelope whose schema names no known version is not intact (C-B3.14).
    """
    if z.env.schema not in COVERED:
        return False
    h = _h(z.env, z.payload)
    return z.env.hash == h and z.env.id == f"z-{h[:16]}"


@dataclass(frozen=True)
class Chain:
    """What :func:`check_chain` says: whether the entries hold, link and meet the anchor, the position of the
    first failure (None if none), and whether the last entry is the one the anchor names (None with no anchor).

    ``ok`` False with ``anchored`` False and the last position means the links hold and the anchor is not met.
    It holds no entry's content (C-B3.9).
    """

    ok: bool
    position: int | None = None
    anchored: bool | None = None


def check_chain(entries: Sequence[Entry], anchor: str | None = None) -> Chain:
    """Check one case's entries, in order: each content hash holds and each entry links to the one before.

    The first entry of the list is a case's first and names no predecessor; an entry of another case fails
    too. ``position`` is the index of the first failure. With an ``anchor``, a hash the custodian holds, the
    last entry must also be the one it names, which no check of the entries alone can say of a remade or
    dropped last entry: if the links hold and it is not, the check fails at the last position (0 for an empty
    list) with ``anchored`` False. With no anchor the links alone decide. The anchor is never required and never
    kept (C-B3.9).
    """
    position = None
    for i, z in enumerate(entries):
        before = entries[i - 1].env.hash if i else None
        if not intact(z) or z.env.predecessor != before or z.env.case != entries[0].env.case:
            position = i
            break
    anchored = None if anchor is None else bool(entries) and entries[-1].env.hash == anchor
    if position is None and anchored is False:
        position = max(len(entries) - 1, 0)
    return Chain(position is None, position, anchored)


OPERATIONS = ("declarations", "listing", "act", "case", "state")
"""The base's five operations (C-B5.1), the only values a call's line takes as its operation."""

LINE_BOUND = 480
"""The most characters a call's line may hold. WP28 study S11 settled it (WP28-decisions): a line and its newline
stay within POSIX's 512-byte atomic pipe write, and 480 is RFC 5424's minimum. The byte form stays ASCII key=value."""

CASE_CUT = 64
"""The most characters of a case id the line keeps before its digest."""

OTHER = "other"
"""What a kind the line does not know becomes, so that no free text of a result reaches the line."""

KINDS = frozenset(
    {*DECISION_STATES, *MOVE_STATES, "not met", "not a write action", "undeclared action"}
    | {"malformed draft", "case not held", "not afforded", "not admissible", "cannot be determined"}
    | {"improvement rule broken", "malformed measure output", "not permissible to the role"}
    | {"credential not verified", "authority unreachable", "conformance finding", "code failure"}
    | {"malformed answer"}
)
"""The kinds a line names: the states, the refusal types the contracts name (contracts README section 5) and the
kinds the spec raises (``refused(`` and the checks' found lists, and a guard's warning ``not met``). Any other
result kind is written as :data:`OTHER`."""

_HEX = frozenset("0123456789abcdef")
_SAFE = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._:/-")


def _case_text(case: str) -> str:
    """The case id as one safe token: unsafe characters become ``?``, and a cut or changed id keeps a digest."""
    safe = "".join(c if c in _SAFE else "?" for c in case)
    if len(safe) <= CASE_CUT and safe == case:
        return safe
    return (
        f"{safe[:CASE_CUT]}~{hashlib.sha256(case.encode(errors='surrogatepass')).hexdigest()[:8]}"
    )


def call_line(
    time: str,
    operation: str,
    case: str | None,
    kinds: Sequence[str] = (),
    entry_hash: str | None = None,
) -> str:
    """The one line a call gives, whatever its result: time, operation, case, the result's kinds and a hash.

    A pure function of the call and its result, not a block (C-B3.16). It takes no value of the call and no
    credential: ``kinds`` are the kinds of the result (``"refused"``, ``"not afforded"``, ``"applied"`` ...),
    and nothing else of a result is a parameter. The line is one line of at most :data:`LINE_BOUND` characters
    for any input. Kinds that do not fit become ``+n``, n being how many were left out.

    ``entry_hash`` is the hash of the call's last entry, the one the next call of the case chains from
    (C-B3.8, C-B3.16): the caller passes ``entries[-1].env.hash``, none where the call made no entry.

    The case id is escaped: any character outside ``[A-Za-z0-9._:/-]`` (a line break, another control
    character, a space or ``=``) becomes ``?``, so an id cannot forge a second line. An id cut at
    :data:`CASE_CUT` characters, or changed by the escape, ends with ``~`` and the first 8 hex digits of the
    SHA-256 of the whole id, so long ids that share a prefix stay distinct. The digest separates ids; it is not a secret.

    Logging is the last step of a call, after any actuation (C-B5.18), so the line never raises on what a
    result carries: a kind it does not know is written as :data:`OTHER`, a hash that is not 64 lowercase
    hex digits is left out, and a case is escaped and cut, never refused. A case is the game's own identifier,
    which C-B3.16 requires on the line and which is not a value of the call; a game that puts a secret in a
    case id puts it on the line, and no function of the line can tell.

    Raises
    ------
    ValueError
        Only for a programming error: an ``operation`` outside :data:`OPERATIONS`, or a ``time`` that is not
        an ISO 8601 instant with an offset of at most 40 characters, which the base itself makes.
    """
    if operation not in OPERATIONS:
        raise ValueError(f"operation {operation!r} is not one of {OPERATIONS}")
    try:
        ok = (
            len(time) <= 40
            and time.isprintable()
            and " " not in time
            and datetime.fromisoformat(time).tzinfo is not None
        )
    except ValueError:
        ok = False
    if not ok:
        raise ValueError(f"time {time!r} is not an ISO 8601 instant with an offset")
    named = "-" if case is None else _case_text(case)
    stamp = (
        f" hash={entry_hash}"
        if entry_hash and len(entry_hash) == 64 and _HEX.issuperset(entry_hash)
        else ""
    )
    head = f"time={time} op={operation} case={named} kinds="
    room = LINE_BOUND - len(head) - len(stamp) - 10  # 10: room for the "+n" of the kinds left out
    out, used = [], 0
    for i, k in enumerate(kinds):
        k = k if k in KINDS else OTHER
        if used + len(k) + 1 > room:
            out.append(f"+{len(kinds) - i}")
            break
        out.append(k)
        used += len(k) + 1
    return head + ",".join(out) + stamp


def _refusal_or(*types: type):
    """A value of the types, none, or a Ruling that refuses or was not evaluated: never allowed."""
    return lambda v: (
        v is None or isinstance(v, types) or (isinstance(v, Ruling) and v.status != "allowed")
    )


def _is(*types: type, none: bool = False):
    return lambda v: (none and v is None) or isinstance(v, types)


def _all(t: type):
    return lambda v: isinstance(v, tuple) and all(isinstance(e, t) for e in v)


def _reads(v: object) -> bool:
    """None, or a mapping of reads, each with its token, source and time (spec 1.1)."""
    return v is None or (isinstance(v, Mapping) and all(isinstance(r, Read) for r in v.values()))


CONFORMS = {
    b.Credential: _is(str), b.Draft: _is(Act), b.Move: _is(Act, none=True),
    b.Verdict: _is(Ruling), b.Actor: _is(Who, none=True), b.RoleSet: _is(frozenset, none=True),
    b.Positions: _is(Mapping, none=True), b.Observation: _reads,
    b.Measured: _is(int, tuple, none=True), b.Affordance: _is(bool, none=True),
    b.Receipts: _all(Receipt),
    b.Reports: lambda v: v is None or _all(Report)(v),
    b.MeasureInputs: _is(tuple, none=True), b.Measures: _is(tuple, none=True),
    b.Estimate: _refusal_or(tuple), b.MetricVector: _refusal_or(tuple),
    b.Decision: _is(Permissible, Refusal), b.Disturbance: _is(Shock), b.World: _is(Mapping),
    b.Held: _is(HeldState), b.MoveResult: _is(MoveResult, none=True), b.Result: _is(Reply),
    b.Events: _all(Event), b.Payloads: _is(tuple), b.Entries: _all(Entry),
}  # fmt: skip
"""A predicate per data type of byoo's resolution."""

CONSTANTS = {"{none}": frozenset({"none"}), "allowed": ALLOWED, "no question": (), "none": None}
CONSTANTS["the empty family"] = ()
"""The value of each null filling's words in :func:`functional.byoo.minimal`."""

_CHECKS = {"intake": "intake", "identity": "identify", "role": "role check", "state": "state check"}
_CHECKS["rule"] = "rule check"


def decide(i: Mapping[str, object]) -> dict[str, object]:
    """The base's decide: a permissible decision if every check allows, else the refusals in the fixed order.

    A repeat of a spent identity, once identify allows, is the exception: the actor who spent it gets the first move's
    decision as is, and any other actor a refusal that shows nothing of the first move.

    The order is intake, identify, role check, state check, rule check, then a refusal on
    ``metrics``, raised by metric evaluation. When intake or identify ends the action, every later
    check is reported not evaluated, a null-filled one included, whatever constant it gives. A
    permissible decision carries the reads of every verdict, the rule check's (and so the estimate's) included,
    and of the metrics where they carry ``reads``, so that actuate stale-tests them all (DEP-11).
    """
    first, who = i["intake"].earlier, i["identity"]
    if first is not None and who.status == "allowed":
        # a repeat by the actor who spent the identity runs no check again; anyone else is refused and sees nothing
        if (
            who.actor is not None
            and first.actor is not None
            and who.actor.subject == first.actor.subject
        ):
            return {"decision": first}
        refusal = (("role check", ("not permissible to the role",), i["intake"].names),)
        return {"decision": Refusal(None, refusal)}
    rulings = [(check, i[port]) for port, check in _CHECKS.items()]
    if isinstance(metrics := i["metrics"], Ruling):
        if metrics.status == "allowed":
            raise TypeError("an allowed ruling is not a value of the metrics port")
        rulings.append(("metric evaluation", metrics))
    end = next((k for k, (_, r) in enumerate(rulings[:2]) if r.status != "allowed"), None)
    if end is not None:  # intake (0) or identify (1) ended the action
        rulings = [(c, r if k <= end else SKIPPED) for k, (c, r) in enumerate(rulings)]
    reasons = {k: v for _, r in rulings for k, v in r.reasons.items()}
    if all(r.status == "allowed" for _, r in rulings):
        reads: dict[str, dict] = {}
        for r in [r.reads for _, r in rulings] + [getattr(metrics, "reads", {})]:
            for key, value in r.items():
                reads.setdefault(key, {}).update(value)
        warnings = tuple(w for _, r in rulings for w in r.warnings)
        return {
            "decision": Permissible(
                i["move"], reads, warnings, metrics, reasons, actor=i["identity"].actor
            )
        }
    found = tuple((c, r.kinds, r.names) for c, r in rulings if r.status == "refused")
    skipped = tuple((c, r.kinds[0]) for c, r in rulings if r.status == "not evaluated")
    return {"decision": Refusal(i["move"], found, skipped, reasons)}


def reply(i: Mapping[str, object]) -> dict[str, object]:
    """The base's reply: the decision with the move result."""
    return {"result": Reply(i["decision"], i["move_result"])}


BASE = {
    "base": {"decide": decide, "reply": reply},
    "constants": CONSTANTS,
    "conforms": CONFORMS,
}
"""The keyword arguments :func:`functional.evaluate.run` takes for byoo's resolution."""


def unknown_reason(observation: Mapping, case: str | None, facts: Collection[str]) -> str | None:
    """The reason of the first of ``facts``, in sorted order, whose reading is :class:`UnknownFact`, else none: a state
    check reads it before a condition runs, so the guard cannot be determined with that reason (C-P2.6)."""
    for k in sorted(facts):
        if (r := observation.get((case, k))) is not None and isinstance(r.value, UnknownFact):
            return r.value.reason
    return None


def unknown_input(inputs: Mapping) -> UnknownFact | None:
    """The first unknown mark among a metric's input values, by case and then fact in sorted order, else none: the
    metric's measure is not called, and the metric cannot be determined, with the mark's reason (C-P2.6)."""
    values = [inputs[c][k] for c in sorted(inputs) for k in sorted(inputs[c])]
    return next((v for v in values if isinstance(v, UnknownFact)), None)


def informed(est: Ruling) -> Ruling:
    """An inform-only rule's verdict on an estimate with no value: allowed, warning with each of its kinds and names and
    keeping its reasons, as a SHOULD guard that cannot be determined warns; it never refuses (C-K4.7)."""
    return Ruling("allowed", warnings=tuple(zip(est.kinds, est.names)), reasons=est.reasons)


@dataclass(frozen=True)
class CodeFailure:
    """What a game's code gives where it raised (:func:`supplied`): a measure's metric is a code failure, with this
    reason (C-B5.10). ``raised`` is what it raised, for the caller alone: it is never compared or shown."""

    reason: str
    raised: BaseException | None = field(default=None, compare=False, repr=False)


import http.client  # noqa: F401  its import loads the name resolver, whose error is read by its name below

(_UNRESOLVED,) = (c for c in OSError.__subclasses__() if c.__name__ == "gaierror")
CANNOT_SAY = (TimeoutError, ConnectionError, _UNRESOLVED)
"""What a measure or what answers raises where it times out or cannot be reached, a name that will not resolve
among them: it cannot say (C-B2.5, C-B2.6, C-K7.5)."""


@dataclass(frozen=True)
class Malformed:
    """What a measure gives where its output is a number that is not finite or is negative: its metric is a
    malformed measure output, with this reason, on every call (C-B2.4, C-P3.3)."""

    reason: str


def _named(x: BaseException) -> str:
    try:
        return type(x).__name__
    except Exception:  # noqa: BLE001  a type whose name cannot be read is still an exception
        return "an exception"


def measured(f: Callable[[Mapping], object], inputs: Mapping) -> object:
    """A measure's output on a metric's input values: the unknown mark among them, without calling it (C-P2.6), the
    mark where it times out or cannot be reached (C-B2.5, C-B2.6), a :class:`CodeFailure` where it raises (C-B5.10),
    or :class:`Malformed` where it gives a number that is not finite or is negative (C-B2.4)."""
    if (mark := unknown_input(inputs)) is not None:
        return mark
    out = supplied(f, inputs, what="the measure")
    if isinstance(out, int | float) and not isinstance(out, bool) and not 0 <= out < float("inf"):
        return Malformed("the measure gave a number that is not finite or is negative")
    return out


def supplied(f: Callable[..., object], *args: object, what: str = "the game's code") -> object:
    """The one boundary of a call from the base into code a game supplies: its result, the unknown mark where it
    times out or cannot be reached (C-B2.5, C-B2.6), or a :class:`CodeFailure` where it raises (C-B5.10). Only the
    game's call is inside it; :func:`unmeasured` reads the kind of what it gives."""
    try:
        return f(*args)
    except CANNOT_SAY as cannot:  # cannot say (C-B2.5, C-B2.6)
        return UnknownFact(f"{what} could not say: {_named(cannot)}")
    except Exception as failed:  # noqa: BLE001  a fault in the game's code is its code failure
        return CodeFailure(f"{what} raised {_named(failed)}", failed)


def unmeasured(output: object) -> str | None:
    """The kind of a metric whose measure gave nothing to read: cannot be determined, code failure, malformed measure
    output, or none."""
    if isinstance(output, UnknownFact):
        return "cannot be determined"
    if isinstance(output, Malformed):
        return "malformed measure output"
    return "code failure" if isinstance(output, CodeFailure) else None


def holds(check: Callable[[object], object], values: object) -> bool:
    """Whether a game's check of a draft's values (X_k) holds on them. A check that raises on them does not hold, so
    the draft is malformed and nothing raises out of intake."""
    return supplied(lambda v: bool(check(v)), values) is True
