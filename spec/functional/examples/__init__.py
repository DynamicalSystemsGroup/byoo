"""The worked examples' run-time side of byoo's step (WP14c, R-11): values, predicates and the base.

:mod:`functional.evaluate` is generic; this module gives it what byoo's step needs to run. Each data
type of :mod:`functional.byoo` has a run-time form and a predicate (:data:`CONFORMS`), each null
filling's words a value (:data:`CONSTANTS`), and the two abstract blocks, decide and reply, the base's
fills. :data:`BASE` passes all three to the evaluator. ``None`` is what a later block receives where a
stage that ended the action would have given its output (spec 4.1). Every example is synthetic.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from functional import byoo as b


@dataclass(frozen=True)
class Act:
    """A draft or a proposal: an action's name, a case and parameter values."""

    action: str
    case: str | None = None
    params: Mapping[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class Ruling:
    """A verdict: permit, refused or not evaluated; its kinds (or reason), names, warnings and reads."""

    status: str
    kinds: tuple[str, ...] = ()
    names: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    reads: Mapping[str, Mapping[object, object]] = field(default_factory=dict)


PERMIT = Ruling("permit")


def refused(found: list[tuple[str, str]], **kw: object) -> Ruling:
    """A refusal of the kinds found, each with the declared name it concerns."""
    return Ruling("refused", tuple(k for k, _ in found), tuple(n for _, n in found), **kw)  # type: ignore[arg-type]


def ended(*rulings: Ruling) -> Ruling | None:
    """``not evaluated`` if a ruling read is not a permit: an earlier stage ended the action."""
    stop = any(r.status != "permit" for r in rulings)
    return Ruling("not evaluated", ("an earlier stage ended the action",)) if stop else None


@dataclass(frozen=True)
class Who:
    """A verified actor, with its claims."""

    subject: str
    claims: tuple[str, ...] = ()


@dataclass(frozen=True)
class Pos:
    """A position: a stage, its AICC step or none, and a status."""

    stage: str
    step: str | None = None
    status: str = "open"


@dataclass(frozen=True)
class Read:
    """An observed value with its record's token and its source."""

    value: object
    token: int
    source: str = "systems"


@dataclass(frozen=True)
class Permit:
    """A permit: the proposal, the reads its checks relied on, the warnings, and any losses."""

    proposal: Act
    reads: Mapping[str, Mapping[object, object]]
    warnings: tuple[str, ...] = ()
    losses: object = None


@dataclass(frozen=True)
class Refusal:
    """The refusals, as (check, kinds, names), in decide's order; the stages not evaluated."""

    proposal: Act | None
    refusals: tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...]
    skipped: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class Shock:
    """A step's disturbances: outside change to records, and the systems' disposition."""

    change: Mapping[tuple[str, str], object] = field(default_factory=dict)
    disposition: str = "answer"


@dataclass(frozen=True)
class HeldState:
    """The instance's held state (σ, y): every case's position or none, and the last measurement."""

    sigma: Mapping[str, Pos | None]
    y: object = None


@dataclass(frozen=True)
class Outcome:
    """The systems' answer: landed, no write, stale or cannot be determined; the variables written."""

    kind: str
    written: tuple[str, ...] = ()


@dataclass(frozen=True)
class Reply:
    """Reply's result: the decision with the answer."""

    decision: Permit | Refusal
    answer: Outcome | None


@dataclass(frozen=True)
class Event:
    """A raw event: its kind, case, actor and roles, and its payload."""

    kind: str
    case: str | None
    actor: Who | None
    roles: frozenset[str] | None
    payload: Mapping[str, object]


def _is(*types: type, none: bool = False):
    return lambda v: (none and v is None) or isinstance(v, types)


def _all(t: type):
    return lambda v: isinstance(v, tuple) and all(isinstance(e, t) for e in v)


CONFORMS = {
    b.Credential: _is(str), b.Draft: _is(Act), b.Proposal: _is(Act, none=True),
    b.Verdict: _is(Ruling), b.Actor: _is(Who, none=True), b.RoleSet: _is(frozenset, none=True),
    b.Positions: _is(Mapping, none=True), b.Observation: _is(Mapping, none=True),
    b.Measured: _is(int, tuple, none=True), b.Affordance: _is(bool, none=True),
    b.OracleInputs: _is(tuple, none=True), b.RawLosses: _is(tuple, none=True),
    b.Estimate: _is(tuple, none=True), b.Losses: _is(tuple, none=True),
    b.Decision: _is(Permit, Refusal), b.Disturbance: _is(Shock), b.World: _is(Mapping),
    b.Held: _is(HeldState), b.Answer: _is(Outcome, none=True), b.Result: _is(Reply),
    b.Events: _all(Event), b.Payloads: _is(tuple), b.Entries: _all(Event),
}  # fmt: skip
"""A predicate per data type of byoo's step."""

CONSTANTS = {"{none}": frozenset({"none"}), "permit": PERMIT, "no query": (), "none": None}
CONSTANTS["the empty family"] = ()
"""The value of each null filling's words in :func:`functional.byoo.minimal`."""

_CHECKS = {"intake": "intake", "identity": "identify", "role": "role check", "state": "state check"}
_CHECKS["rule"] = "rule check"


def decide(i: Mapping[str, object]) -> dict[str, object]:
    """The base's decide: a permit if every check permits, else the refusals in the fixed order."""
    rulings = [(check, i[port]) for port, check in _CHECKS.items()]
    if all(r.status == "permit" for _, r in rulings):
        reads: dict[str, dict] = {}
        for _, r in rulings:
            for key, value in r.reads.items():
                reads.setdefault(key, {}).update(value)
        warnings = tuple(w for _, r in rulings for w in r.warnings)
        return {"decision": Permit(i["proposal"], reads, warnings, i["losses"])}
    found = tuple((c, r.kinds, r.names) for c, r in rulings if r.status == "refused")
    skipped = tuple((c, r.kinds[0]) for c, r in rulings if r.status == "not evaluated")
    return {"decision": Refusal(i["proposal"], found, skipped)}


def reply(i: Mapping[str, object]) -> dict[str, object]:
    """The base's reply: the decision with the answer."""
    return {"result": Reply(i["decision"], i["answer"])}


BASE = {"base": {"decide": decide, "reply": reply}, "constants": CONSTANTS, "conforms": CONFORMS}
"""The keyword arguments :func:`functional.evaluate.run` takes for byoo's step."""
