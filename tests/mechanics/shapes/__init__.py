"""The process shapes of WP5f R-5, as plain Python data (WP5f default 5).

A shape is a process ontology built with the base's public constructors, the plain-data operations that
stand for the domain side's operations, the state it starts from and a scripted trajectory: a list of
beats, each a proposed action and what the base must do with it (refuse it with a named kind, hand back a
trial that applies nothing, or land it). The conformance test (`tests/mechanics/test_shapes.py`) takes a
shape as its one parameter, so a registry entry (the light process of WP6, the agentic process of WP6b)
is added by pointing the same test at its instance and its own script.

The shape files are fixtures: they may use process words (decide, justification, signature, ingest). The
base may not (mission R-1); the test code uses none of these words.

Refusal kinds are named in the script by a symbolic key (`ATTACHMENT_MISSING` and the others below; the
two attachment keys and `DECLARATION_UNMET` are the one kind of that name). The
adapter, `_api.py`, turns a key into the base's `RefusalKind`, so a change of name in the base is one edit.

Order of checks (WP5f ACE ruling): resolve, admit (admissibility, permission, guard), trial, judge. Land
then checks (1) for a plan-mode-by-default action, that the second act is a person's, else
`PLAN_WITHOUT_PERSON`; (2) the declaration: `DECLARATION_UNMET`, or `MACHINE_DECIDES_PERSON` when a machine
supplies an attestation; (3) that the state is unchanged since the trial; then it applies everything at
once. The first refusal in that order is returned, so a beat that breaks two rules expects the first, and
the scripts break one rule per beat otherwise.

Operations. `op(state, params)` changes a plain dict state in place, `{"stage": str, "records":
{name: {"type": str, ...}}}`, and returns nothing: it is the domain side's operation that the base maps an
action to (MX-2). The step runs it on a trial copy.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

from byoo.process import ProcessOntology

# The symbolic refusal kinds of a script. The first nine are PC-25's; the two attachment keys are the
# one kind the base adds under WP5f OD6 (a), DECLARATION_UNMET: the adapter maps both keys to it.
NOT_ADMISSIBLE = "not-admissible"
NOT_PERMITTED = "not-permitted"
GUARD_FAILED = "guard-failed"
UNDECLARED_MOVE = "undeclared-move"
MACHINE_DECIDES_PERSON = "machine-decides-person"
ACTOR_MISSING = "actor-missing"
PLAN_WITHOUT_PERSON = "plan-without-person"
DECLARATION_UNMET = "declaration-unmet"
ATTACHMENT_MISSING = "attachment-missing"
ATTACHMENT_UNDECLARED = "attachment-undeclared"

REFUSED = "refused"
TRIALLED = "trialled"
LANDED = "landed"

TRIAL = "trial"
LAND = "land"

Operation = Callable[[dict, Mapping[str, Any]], None]


@dataclass(frozen=True)
class Req:
    """A proposed action: what, by whom (identity and role), with which attachments (name to content)
    and with which parameters for its operation."""

    action: str
    actor: str | None
    role: str
    attachments: Mapping[str, str] = field(default_factory=dict)
    params: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Expect:
    """What must come of a beat.

    `kind` is the symbolic refusal kind of a refusal; `mentions` are words every one of which the refusal
    must carry (what was missing), `mentions_any` words at least one of which it must carry. `touched` is
    the touched set a trial must report, `pending` the required attachments not yet supplied that it lists
    as information (a trial is not refused for them: attachments are checked at land, WP5f ACE ruling).
    `lands` are the attachments appended to X_P by a landing, in
    order; `after` is a subset of the plain state a landing must leave. A refusal and a trial leave the
    state, the trajectory and X_P byte-identical, and a landing appends exactly one trajectory record:
    the test checks both for every beat, so a script does not repeat them.
    """

    outcome: str
    kind: str | None = None
    mentions: tuple[str, ...] = ()
    mentions_any: tuple[str, ...] = ()
    touched: tuple[str, ...] = ()
    pending: tuple[str, ...] = ()
    lands: tuple[str, ...] = ()
    after: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Beat:
    """One step of a scripted trajectory: a proposed action, run as a trial or landed, and what must come
    of it. `from_trial` names the label of an earlier trial beat that this landing follows (the second act
    of plan mode, PC-30)."""

    label: str
    mode: str
    req: Req
    expect: Expect
    from_trial: str | None = None


@dataclass(frozen=True)
class Shape:
    """A process shape: the ontology, the operations, the guards, the starting state and the script.

    `intent` says, per action, what its declaration must carry (attachment names, those that land in X_P,
    those only a person may supply, whether plan mode is the default), so that the test can check the
    base's own reading of the declaration against what the shape meant. `guards` take a plain mapping
    `{"record": name, "to": status, "records": {...}}` and answer a `GuardVerdict`.
    """

    name: str
    ontology: ProcessOntology
    operations: Mapping[str, Operation]
    seed: Mapping[str, Any]
    script: tuple[Beat, ...]
    intent: Mapping[str, Mapping[str, Any]] = field(default_factory=dict)
    guards: Mapping[str, Callable[[Any], Any]] = field(default_factory=dict)
    enforce_deciders: bool = True


def req(
    action: str,
    actor: str | None,
    role: str,
    attachments: Mapping[str, str] | None = None,
    **params: Any,
) -> Req:
    """A request, with the operation's parameters as keywords."""
    return Req(action, actor, role, dict(attachments or {}), params)
