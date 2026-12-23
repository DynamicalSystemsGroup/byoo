"""The step (MX-1 to MX-5, MX-9): resolve, admit, trial, judge; then stop with a trial, or land.

`Step.trial(request)` runs a proposed action without applying it (plan mode, PC-30) and returns a `Trial`:
the changes, the touched set, the findings the proposed state would have and the required attachments not
yet supplied (listed as information: attachments are checked when an action lands). It changes nothing and
appends nothing. A trial of an action that would be refused returns that refusal.

`Step.land(request, trial=None)` makes the trial copy the state, whole or not at all (PC-31). Passing a trial
marks the landing as the second act on it (PC-30). The order of its checks, the first refusal winning:

- the boundary (and a trial's too): every attachment's content and every parameter is replaced by its canonical
  plain copy (`byoo.step.canonical`: builtins only, read through the base types, nested at most
  `CONTENT_DEPTH` deep, integers bounded by bits), else `DECLARATION_UNMET` naming it; nothing after it reads
  the request as given, so every port is handed the same values (a subclass lands as its base kind);
0. resolve and admit, as for a trial (admissibility, actor, permission, the move's decider, the guard);
1. for an action whose default is a trial, that this is a person's act on a trial of this same request,
   else `PLAN_WITHOUT_PERSON` (landing one with no trial is refused even when a person does it);
2. the declaration: the attachments (`check_attachments`: `DECLARATION_UNMET`, or `MACHINE_DECIDES_PERSON`
   for an attestation from a machine role; an attestation with no acting identity is `ACTOR_MISSING`, a
   signature naming an identity, PC-26), then the record types the trial copy changed (`check_writes`; the
   trial copy is computed on the state as it now is, for this), then the scope values of the records it changed
   (`ScopeDeclaration`, DC-7, where the step is given one: `DECLARATION_UNMET`);
3. that the state is unchanged since the trial, when one is given (a changed state is refused with the
   step's own kind, `StepRefusalKind.STATE_CHANGED`, never overwritten);
4. the judgement of the trial copy: a hard finding the action introduces is refused (DC-16);

then it applies everything at once through the port: the state, the attachments that land (X_P) and one
trajectory record, which keeps the landing's parameters (MX-9, SN-15). A refusal the port raises (an exception
carrying a PC-25 `refusal`) is returned; any other failure of the port is raised.

A step given a waiver route (`waivers`, PC-29, MX-6) judges a landing of a waiver rule's action as a waiver,
after the declaration (2) and before the state check (3): its parameters must name a finding, the tier of that
finding in the state the landing is made on (else the rule's own) must be waivable, else `NOT_WAIVABLE`, and
its justification and expiry must be well formed (`byoo.tiers.WaiverRoute.check`).

A stageless process (no stages declared) is asked about no stage, and its admissibility entries are
unconditional. A request names the records it acts on in `params["record"]` (one) and `params["records"]`
(several): admissibility and permissions are asked at the status of every named record (MX-3), and records
the trial touches without naming them are judged by the trial's findings (DC-16). The stage or status it
moves to is `params["to"]`; every parameter is handed to the operation. The base requires no attachment of its own; the actor travels in the request's own field.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from byoo.process import (
    Admissibility,
    Effect,
    GuardRegistry,
    Permissions,
    ProcessOntology,
    Refusal,
    RefusalKind,
    RoleKind,
    StageEngine,
    StatusGate,
    check_attachments,
    check_trial_supported,
    check_writes,
    pending_attachments,
)
from byoo.process.refusal import status_kind_refusal
from byoo.process.stage import kind_refusal, not_of_kind, reads_ontology, view
from byoo.records import takes_text
from byoo.records.kinds import Refused
from byoo.shown import LISTED, quoted, shown_name, shown_names, shown_repr
from byoo.step.canonical import (
    CONTENT_DEPTH,
    KEYS_COLLIDE,
    SHARING_TOO_WIDE,
    Budget,
    Uncopyable,
    canonical,
    kind_name,
    scalar_subclass_refusal,
)
from byoo.step.judge import Finding, Judge, Judgement, refuse_outside
from byoo.step.scopes import ScopeDeclaration
from byoo.step.state import (
    ProcessRecord,
    TrajectoryEntry,
    TrialCopy,
    TrialPort,
    differs,
    params_text,
    plain_copy,
)
from byoo.tiers import WaiverRoute

Operation = Callable[[TrialCopy, Mapping[str, Any]], Any]

STATE_CHANGED = "state-changed"


class StepRefusalKind(StrEnum):
    """PC-31: the base's own refusal of a landing whose state moved after its trial was made. It is not one
    of PC-25's ten process kinds (no process rule refused it) nor DC-16's domain kind (nothing is outside X):
    a person may well have acted on the trial, and the state changed under it."""

    STATE_CHANGED = STATE_CHANGED


NOT_THIS_TRIAL = "not-a-trial-of-this-request"
NO_TRIAL = "no-trial"
NOT_A_PERSON = "not-a-person"


class MissingParam(ValueError):
    """A request for a status change or a stage move that leaves out a parameter the step reads: `param` is
    the first parameter missing (`record` or `to`) and `action` the action proposed. A `ValueError` with the
    message the step has always raised, so a caller that catches that one still does; a caller that can tell a
    client's omission from the code raising catches this one."""

    def __init__(self, message: str, *, param: str, action: str) -> None:
        super().__init__(message)
        self.param = param
        self.action = action


class NoSuchRecord(ValueError):
    """A request that names a record the state does not hold, raised by an operation that reads the record by that
    name. A `ValueError` (a caller that catches that one still does); its message names the record, bounded, and
    the surface answers it as a refusal of the request's arguments, not as the operation's code failing."""

    def __init__(self, name: Any) -> None:
        super().__init__(f"no record {quoted(name)} in this state")


@dataclass(frozen=True)
class Request:
    """A proposed action: what, by whom (the acting identity and its role), with which attachments (name to
    content; the actor is not one of them) and with which parameters for its operation. `guidance_version`
    is PC-27's optional reference, carried by the signatures that land with it."""

    action: str
    actor: str | None = None
    role: str | None = None
    attachments: Mapping[str, Any] = field(default_factory=dict)
    params: Mapping[str, Any] = field(default_factory=dict)
    guidance_version: str | None = None


@dataclass(frozen=True)
class GuardSubject:
    """What a guard is handed: the record, the status it moves to, and the records of the state."""

    record: str | None
    to: Any
    records: Mapping[str, Any]


@dataclass(frozen=True)
class Trial:
    """The result of running an action without applying it (PC-30's review artefact).

    `changes` maps each touched record to (before, after), None for absent; `stage` is (before, after);
    `written` the record types changed; `findings` those of the trial copy (hard findings already present
    among them); `pending_attachments` the required attachments not yet supplied; `version` the state's
    version the trial was made on.
    """

    action: str
    params: Mapping[str, Any]
    touched: frozenset[str]
    changes: Mapping[str, tuple[Any, Any]]
    stage: tuple[str, str]
    written: frozenset[str]
    findings: tuple[Finding, ...]
    pending_attachments: tuple[str, ...]
    version: str


@dataclass(frozen=True)
class Landing:
    """A landed action: the touched set, the trajectory record appended and the process records that landed."""

    action: str
    touched: frozenset[str]
    entry: TrajectoryEntry
    process_records: tuple[ProcessRecord, ...]

    @property
    def findings(self) -> tuple[Finding, ...]:
        return self.entry.findings


@dataclass(frozen=True)
class _Admitted:
    decider: str | None  # "enforced", "claimed" or None


@dataclass(frozen=True)
class _Run:
    copy: TrialCopy
    touched: frozenset[str]
    changes: Mapping[str, tuple[Any, Any]]
    written: frozenset[str]
    unnamed: tuple[Any, ...] = ()
    """The first type written that is no text (none, or one value), which no action lists."""


def _utc_now() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


class _CopyPort:
    """The stage engine's view of a trial copy: it reads the stage and never writes it."""

    def __init__(self, copy: TrialCopy, role: str | None):
        self._copy, self._role = copy, role

    def read_stage(self) -> str:
        return self._copy.stage

    def write_stage(self, stage: str) -> None:  # pragma: no cover (the step never moves through it)
        raise RuntimeError("the step moves a stage through the operation, on the trial copy")

    def read_status(self, record: str) -> Any:
        return self._copy.status_of(record)

    def records_of(self, record_type: str) -> tuple[str, ...]:
        return tuple(n for n, r in self._copy.records.items() if r.get("type") == record_type)

    def acting_role(self) -> str:
        return self._role or ""


class Step:
    """The base's step over one process ontology and one trial port.

    `operations` maps an action name to the domain side's operation, `op(trial_copy, params)`, which changes
    the copy in place (an action that only reads, or only appends process records, needs none: PC-13). `guards` holds the guard functions a status
    change names; `enforce_deciders` says whether a move's decider is enforced or only claimed (PC-12);
    `judge` judges a trial copy (none: nothing is found); `clock` gives the time recorded; `waivers` is the
    pairing's waiver route, under which a landing of a waive action is judged as a waiver (PC-29);
    `record_names` is the record-type part of the pairing's name map (PC-35): the step compares the mapped image
    of a written record's type with the mapped images of the types the action lists (PC-13), a name with no
    entry being its own image. `scopes` is the pairing's scope declaration (DC-7): given one that declares a
    dimension, a record the trial copy changes must hold one value (a text, or a list of texts for a record
    shared between members) for each dimension its type uses, else the action is refused; none given (or none declared) asks nothing of any record.
    """

    def __init__(
        self,
        ontology: ProcessOntology,
        port: TrialPort,
        operations: Mapping[str, Operation] | None = None,
        guards: GuardRegistry | None = None,
        enforce_deciders: bool = False,
        *,
        judge: Judge | None = None,
        clock: Callable[[], datetime] | None = None,
        waivers: WaiverRoute | None = None,
        scopes: ScopeDeclaration | None = None,
        record_names: Mapping[str, str] | None = None,
    ):
        # what is handed by hand is read as the parent read it: a duck is simply called, and what it lacks is a
        # `NotReadable` where it is read; the maps are what `dict` takes
        self.ontology = ontology
        self._onto = onto = reads_ontology(ontology)
        operations = _mapped(operations, "the operations")
        record_names = _mapped(record_names, "the record names")
        self.port = port
        self.operations = operations
        self.guards = guards
        self.enforce_deciders = enforce_deciders
        self.judge = judge
        self.clock = clock or _utc_now
        self.waivers = waivers
        self.scopes = scopes
        self._status_fields = onto.status_fields()
        self.record_names: Mapping[str, str] = record_names
        self._admissibility = Admissibility(ontology)
        self._permissions = Permissions(ontology)
        self._gate = StatusGate(ontology, guards, enforce_deciders=enforce_deciders)
        self._kinds = {r.name: r.kind for r in onto.roles}

    # ---- reads

    def trajectory(self) -> tuple[TrajectoryEntry, ...]:
        return self.port.trajectory()

    def process_records(self) -> tuple[ProcessRecord, ...]:
        return self.port.process_records()

    def records_in(self, scope: Mapping[str, str]) -> dict[str, dict[str, Any]]:
        """Copies of the records of one scope of the state (`{dimension: member}`, against the declaration: a
        dimension it does not declare, or a value that is not a text or a member, is a `ValueError`); a record is
        read when its value is the member or its list holds it; an empty scope is the whole state, the one
        implicit scope of a pairing that declares no dimension."""
        asked = _scopes(self.scopes or ScopeDeclaration()).restriction(scope)
        return self.port.copy().scoped(asked)

    # ---- the two acts

    def trial(self, request: Request) -> Trial | Refusal:
        """Run `request` without applying it; nothing is changed or appended."""
        copied = _canonical_request(request)
        if isinstance(copied, Refusal):
            return copied
        request = copied
        version = self.port.version()
        before = self._state()
        if isinstance(before, Refusal):
            return before
        admitted = self._admit(request, before)
        if isinstance(admitted, Refusal):
            return admitted
        refusal = check_trial_supported(self.ontology, request.action)
        if refusal is not None:
            return refusal
        run = self._run(request, before)
        refusal = self._written(request.action, run)
        if refusal is not None:
            return refusal
        refusal = self._scoped(run)
        if refusal is not None:
            return refusal
        judgement = self._judge(before, run.copy)
        refusal = refuse_outside(request.action, judgement)
        if refusal is not None:
            return refusal
        act = self._onto.action(request.action)
        return Trial(
            action=request.action,
            params=dict(request.params),
            touched=run.touched,
            changes=run.changes,
            stage=(before.stage, run.copy.stage),
            written=run.written,
            findings=judgement.after,
            pending_attachments=pending_attachments(act, request.attachments),
            version=version,
        )

    def land(self, request: Request, trial: Trial | None = None) -> Landing | Refusal:
        """Apply `request` whole, or refuse it; `trial` is the trial this landing is the second act on."""
        copied = _canonical_request(request)
        if isinstance(copied, Refusal):
            return copied
        request = copied
        if trial is not None and not issubclass(type(trial), Trial):
            return kind_refusal(trial, "the trial", "a trial")
        if trial is not None:
            where = f"the trial's parameters of action `{shown_name(request.action)}`"
            # the trial's parameters are the values the request carries (a landing refuses another trial):
            # counted on their own against the same bound, not added to the request's total
            budget = Budget()
            trial_params = _canonical_params(trial.params, where, request.action, budget)
            if isinstance(trial_params, Refusal):
                return trial_params
            wide = _too_wide(budget)
            if wide is not None:
                return wide
            trial = replace(trial, params=trial_params)
        version = self.port.version()
        before = self._state()
        if isinstance(before, Refusal):
            return before
        admitted = self._admit(request, before)
        if isinstance(admitted, Refusal):
            return admitted
        act = self._onto.action(request.action)
        refusal = self._second_act(request, trial, act.trial_default)
        if refusal is not None:
            return refusal
        run = self._run(request, before)
        refusal = self._declaration(request, run)
        if refusal is not None:
            return refusal
        refusal = self._scoped(run)
        if refusal is not None:
            return refusal
        judgement: Judgement | None = None
        at: str | None = None
        if self.waivers is not None and _waivers(self.waivers).rules_for(request.action):
            at = self._now()
            judgement = self._judge(before, run.copy)
            refusal = _waivers(self.waivers).check(
                request.action,
                request.params,
                request.attachments,
                request.actor,
                judgement.before,
                at,
            )
            if refusal is not None:
                return refusal
        if trial is not None and (type(trial.version) is not str or trial.version != version):
            return Refusal(
                StepRefusalKind.STATE_CHANGED,  # type: ignore[arg-type]  (the step's own kind)
                found=(
                    f"the state's version at land ({_short(version)}) differs from the one the trial was "
                    f"made on ({_short(trial.version)})"
                ),
                where=f"action `{shown_name(request.action)}`" + _named_where(request.params),
                required="a state unchanged since the trial, or a new trial",
                cause=STATE_CHANGED,
            )
        if judgement is None:
            judgement = self._judge(before, run.copy)
        refusal = refuse_outside(request.action, judgement)
        if refusal is not None:
            return refusal
        if at is None:
            at = self._now()
        landed = self._landed(request, act, at)
        entry = TrajectoryEntry(
            action=request.action,
            actor=request.actor,
            role=request.role,
            decider=admitted.decider,
            at=at,
            attachments=tuple(r.name for r in landed),
            findings=judgement.after,
            params=params_text(request.params),
        )
        refusal = _unwritable(entry, landed)
        if refusal is not None:
            return refusal
        try:
            self.port.replace(run.copy, landed, entry)
        # every store refusal is a refusal, with a kind of PC-25 or without one
        except Refused as err:
            return _refusal_of(err)
        except Exception as err:
            refusal = getattr(err, "refusal", None)
            if isinstance(refusal, Refusal):
                return refusal
            raise
        return Landing(request.action, run.touched, entry, landed)

    # ---- the checks

    def _admit(self, request: Request, state: TrialCopy) -> _Admitted | Refusal:
        """Resolve and admit: admissibility, the actor, permissions, a move's decider and guard."""
        name = request.action
        declared = {a.name for a in self._onto.actions}
        if name not in declared:
            got = self._admissibility.check(name)
            if isinstance(got, Refusal):
                return got
            raise LookupError(f"action {shown_repr(name)} is always admissible and not declared")
        act = self._onto.action(name)
        if act.effect not in (Effect.READ, Effect.PROCESS_RECORD) and name not in self.operations:
            raise LookupError(f"no operation is given for action {shown_repr(name)}")
        params = request.params
        record = params.get("record")
        stage = state.stage if self._onto.stages else None
        refusal = _status_refusal(params, state)
        if refusal is not None:
            return refusal
        status = state.status_of(record) if isinstance(record, str) else None
        statuses = _named_statuses(params, state)
        for asked in statuses:
            got = self._admissibility.check(name, stage=stage, status=asked)
            if isinstance(got, Refusal):
                return got
        refusal = self._permissions.require_actor(name, _named_actor(request.actor))
        if refusal is not None:
            return refusal
        role = request.role or ""
        if act.effect is Effect.STATUS:
            if not isinstance(record, str) or "to" not in params:
                message = f"a status change `{shown_name(name)}` needs params `record` and `to`"
                missing = [p for p in ("record", "to") if p not in params]
                if missing:
                    raise MissingParam(message, param=missing[0], action=name)
                raise ValueError(message)
            subject = GuardSubject(record, params["to"], _frozen(state.records))
            decided = self._gate.decide(
                name, status, params["to"], role=role, subject=subject, stage=stage
            )
            if isinstance(decided, Refusal):
                return decided
            return _Admitted(self._decider())
        for asked in statuses:
            allowed = self._permissions.check(role, name, stage=stage, status=asked)
            if isinstance(allowed, Refusal):
                return allowed
        if act.effect is Effect.STAGE:
            if "to" not in params:
                raise MissingParam(
                    f"a stage move `{shown_name(name)}` needs the param `to`",
                    param="to",
                    action=name,
                )
            engine = StageEngine(
                self.ontology,
                _CopyPort(state, request.role),
                enforce_deciders=self.enforce_deciders,
            )
            move = engine.resolve_move(params["to"])
            if isinstance(move, Refusal):
                return move
            refusal = engine.check_decider(move.transition, role)
            if refusal is not None:
                return refusal
            return _Admitted(self._decider())
        return _Admitted(None)

    def _now(self) -> str:
        return self.clock().astimezone(UTC).replace(microsecond=0).isoformat()

    def _decider(self) -> str:
        return "enforced" if self.enforce_deciders else "claimed"

    def _second_act(
        self, request: Request, trial: Trial | None, by_default: bool
    ) -> Refusal | None:
        """PC-30: an action whose default is a trial lands only on a person's act on a trial of it."""
        name = request.action
        where = f"action `{shown_name(name)}`"
        if trial is not None and (
            type(trial.action) is not str
            or trial.action != name
            or dict(trial.params) != dict(request.params)
        ):
            return Refusal(
                RefusalKind.PLAN_WITHOUT_PERSON,
                found=f"the trial given is of `{shown_name(trial.action)}` with other parameters, not of this request",
                where=where,
                required="the second act on a trial of this same request",
                cause=NOT_THIS_TRIAL,
            )
        if not by_default:
            return None
        if trial is None:
            return Refusal(
                RefusalKind.PLAN_WITHOUT_PERSON,
                found=f"`{shown_name(name)}` landed with no trial",
                where=where,
                required="a trial of the action first, and a person's act on it",
                cause=NO_TRIAL,
            )
        if self._kinds.get(request.role) is not RoleKind.PERSON:
            return Refusal(
                RefusalKind.PLAN_WITHOUT_PERSON,
                found=f"the second act is by role `{shown_name(request.role)}`, which is not a person role",
                where=where,
                required="a person's act on the trial",
                cause=NOT_A_PERSON,
            )
        return None

    def _declaration(self, request: Request, run: _Run) -> Refusal | None:
        """The action's declaration: its attachments, then the record types the trial copy changed."""
        name = request.action
        refusal = check_attachments(self.ontology, name, request.attachments, request.role)
        if refusal is not None:
            return refusal
        act = self._onto.action(name)
        signs = [
            a.name
            for a in act.attachments
            if a.attests and request.attachments.get(a.name) is not None
        ]
        if signs and not _named_actor(request.actor):
            return Refusal(
                RefusalKind.ACTOR_MISSING,
                found=f"attestation `{shown_name(signs[0])}` supplied with no acting identity",
                where=f"action `{shown_name(name)}`",
                required="the identity that attests, named (a signature names who made it)",
                cause="attestation",
                detail=signs[0],
            )
        return self._written(name, run)

    def _written(self, action: str, run: _Run) -> Refusal | None:
        """PC-13: the refusal of a record type the trial wrote that the action does not list (`check_writes` on the
        texts), else of a type that is no text, which no action lists, else None."""
        refusal = check_writes(self.ontology, action, run.written, self.record_names)
        if refusal is not None or not run.unnamed:
            return refusal
        kind = run.unnamed[0]
        listed = shown_names(self._onto.action(action).writes, ", ", LISTED) or "none"
        return Refusal(
            RefusalKind.DECLARATION_UNMET,
            found=f"a record of type `{shown_name(kind)}` written by `{shown_name(action)}`, which does not list it",
            where=f"action `{shown_name(action)}`",
            required=f"only the record types the action declares it may write ({listed})",
            cause="write-undeclared",
            detail=kind,
        )

    def _state(self) -> TrialCopy | Refusal:
        """The port's copy of the state, reading each status-bearing type's status from the field the process
        ontology declares for it (PC-3), where it declares any; the port's refusal of a state it cannot copy."""
        try:
            copy = self.port.copy()
        except Refused as err:
            return _refusal_of(err)
        if self._status_fields:
            copy.status_fields = self._status_fields
        return copy

    def _scoped(self, run: _Run) -> Refusal | None:
        """DC-7: the scope values of the records the trial copy changed, where a declaration is given."""
        if self.scopes is None:
            return None
        return _scopes(self.scopes).refuse(run.changes, run.copy.records, self.record_names)

    # ---- the trial copy

    def _run(self, request: Request, before: TrialCopy) -> _Run:
        copy = TrialCopy(before.stage, json_copy(before.records), before.status_fields)
        op = self.operations.get(request.action)
        if op is not None:
            op(copy, dict(request.params))
        names = set(before.records) | set(copy.records)
        changes = {
            n: (before.records.get(n), copy.records.get(n))
            for n in sorted(names)
            if differs(before.records.get(n), copy.records.get(n))
        }
        written: set[str] = set()
        unnamed: list[Any] = []
        for pair in changes.values():
            for rec in pair:
                if isinstance(rec, Mapping) and "type" in rec:
                    kind = rec["type"]
                    if issubclass(type(kind), str):
                        # a text subclass is its text, as a request's texts are
                        written.add(str.__str__(kind))
                    elif not unnamed:
                        unnamed.append(kind)
        return _Run(copy, frozenset(changes), changes, frozenset(written), tuple(unnamed))

    def _judge(self, before: TrialCopy, after: TrialCopy) -> Judgement:
        if self.judge is None:
            return Judgement((), ())
        return self.judge(before, after)

    def _landed(self, request: Request, act, at: str) -> tuple[ProcessRecord, ...]:
        over = f"{request.action} {json.dumps(dict(request.params), sort_keys=True, default=str)}"
        return tuple(
            ProcessRecord(
                name=a.name,
                content=request.attachments[a.name],
                action=request.action,
                actor=request.actor,
                role=request.role,
                at=at,
                attests=a.attests,
                over=over if a.attests else "",
                guidance_version=request.guidance_version if a.attests else None,
            )
            for a in act.attachments
            if a.lands and request.attachments.get(a.name) is not None
        )


def _refusal_of(err: Refused) -> Refusal:
    """A store's refusal as the step returns it: with its kind of PC-25, or without one as `DECLARATION_UNMET`."""
    refusal = err.refusal
    if refusal is not None:
        return refusal
    return Refusal(
        RefusalKind.DECLARATION_UNMET, err.found, err.where, err.required, err.cause, err.detail
    )


def _scopes(given: Any) -> Any:
    return view(given, ScopeDeclaration, "the scope declaration")


def _waivers(given: Any) -> Any:
    return view(given, WaiverRoute, "the waiver route")


def _mapped(given: Any, what: str) -> dict[str, Any]:
    """`dict(given or {})` as the parent made it (a mapping, an object with `keys`, or pairs, none given being empty).
    What `dict` itself cannot read (a text, a non-iterable, pairs that are no pairs) is a `NotReadable` of one bounded
    line; what the author's own code raises while `dict` reads it (a Python frame below this one) propagates."""
    given = given or {}
    try:
        return dict(given)
    except (TypeError, ValueError) as err:
        if err.__traceback__ is not None and err.__traceback__.tb_next is not None:
            raise  # the author's own `keys`, `__iter__` or iterator raised it
        raise not_of_kind(given, what, "a mapping, or pairs of a name and its value") from None


def json_copy(records: Mapping[str, Any]) -> dict[str, Any]:
    """A deep copy of the records (they are plain data)."""
    return plain_copy(dict(records), None, "the records of the state")


def _frozen(records: Mapping[str, Any]) -> Mapping[str, Any]:
    """A copy of the records for a guard to read: a guard writes nothing, and could not reach the state."""
    return json_copy(records)


def _named(params: Mapping[str, Any]) -> list[str]:
    """The records a request names: `params["record"]` and the names in `params["records"]`, in order."""
    out: list[str] = []
    # the names as plain texts: a name is judged by its characters, and no call is made into it
    seen: set[str] = set()
    several = params.get("records")
    walk = () if several is None or isinstance(several, str) else several
    for n in (params.get("record"), *walk):
        if isinstance(n, str) and (text := str.__str__(n)) not in seen:
            seen.add(text)
            out.append(n)
    return out


def _status_refusal(params: Mapping[str, Any], state: TrialCopy) -> Refusal | None:
    """The refusal of the first named record whose status is not exactly a text (or none), else None: asked once,
    before any status is judged (a status is a declared name, AX-4)."""
    for name in _named(params):
        refusal = status_kind_refusal(
            state.status_of(name), f"the status of record `{shown_name(name)}`"
        )
        if refusal is not None:
            return refusal
    return None


def _named_statuses(params: Mapping[str, Any], state: TrialCopy) -> list[str | None]:
    """The statuses admissibility and permissions are asked at: each named record's own status (MX-3), in
    order, once each; a record with no status, or one the state does not hold, has the status None and is
    asked at None. A request that names no record is asked at None once. Each status is a text or none: a
    record that holds another kind was refused before (`_status_refusal`)."""
    out: list[str | None] = []
    seen: set[str | None] = set()
    for name in _named(params):
        status = state.status_of(name)
        if status not in seen:
            seen.add(status)
            out.append(status)
    return out or [None]


_CONTENT = (
    "a content that is a text, a number, a truth value, none, bytes, or a list, tuple, set, frozenset or "
    "mapping of these (with no cycle)"
)
_PARAMETER = (
    "a parameter that is a text, a number, a truth value, none, or a list, tuple or mapping with text keys "
    "of these (with no cycle): what canonical JSON holds"
)


def _canonical_request(request: Request) -> Request | Refusal:
    """The boundary: `request` with every attachment's content and every parameter replaced by its canonical
    plain copy (`byoo.step.canonical`), or `DECLARATION_UNMET` naming the one that cannot be copied. Everything
    the step does after it reads the copy only, so every port is handed the same builtin values."""
    if not issubclass(type(request), Request):
        return kind_refusal(request, "the request", "a request")
    budget = Budget()
    texts = _plain_texts(request)
    if isinstance(texts, Refusal):
        return texts
    request = replace(request, **texts)
    action = shown_name(request.action)
    pairs = _named_pairs(request.attachments)
    if isinstance(pairs, str):
        where = f"the attachments of action `{action}`"
        return Refusal(RefusalKind.DECLARATION_UNMET, pairs, where, _NAMED)
    attachments: dict[str, Any] = {}
    for name, value in pairs:
        try:
            attachments[name] = (
                None if value is None else canonical(value, params=False, budget=budget)
            )
            budget.mark((f"attachment `{shown_name(name)}` of action `{action}`", _CONTENT, name))
        except Uncopyable as err:
            where = f"attachment `{shown_name(name)}` of action `{action}`"
            found = err.found_at(f"attachment `{shown_name(name)}`")
            return Refusal(RefusalKind.DECLARATION_UNMET, found, where, _CONTENT, detail=name)
    params = _canonical_params(
        request.params, f"the parameters of action `{action}`", request.action, budget
    )
    if isinstance(params, Refusal):
        return params
    # after every value was copied and none had a problem
    wide = _too_wide(budget)
    if wide is not None:
        return wide
    return replace(request, attachments=attachments, params=params)


_TEXT_FIELDS = (
    ("action", "the action", False),
    ("actor", "the actor", True),
    ("role", "the role", True),
    ("guidance_version", "the guidance version", True),
)
_UNHELD_TEXT = (
    "a text the records cannot hold (blank, or holding a control character, U+FFFE, U+FFFF or a lone "
    "surrogate)"
)
_PLAIN_TEXT = "a plain text for the action, and a plain text or none for the actor, the role and the guidance version"


def _blank(value: str) -> bool:
    """Whether `value` is blank (empty or whitespace only) and holds nothing else the records refuse: PC-23 reads
    such an actor as none."""
    return not str.strip(value) and takes_text("x" + value)


def _named_actor(actor: str | None) -> str | None:
    """The actor PC-23 reads: none for a blank one."""
    return None if actor is None or _blank(actor) else actor


def _unwritable(entry: TrajectoryEntry, landed: tuple[ProcessRecord, ...]) -> Refusal | None:
    """`DECLARATION_UNMET` for an actor, role or guidance version the records cannot hold (`takes_text`) that this
    landing would write (the entry's actor and role, an attestation's guidance version), else None: the same on
    every port. This is the only place such a text is refused: exactly where the store would raise, after every
    check that refused the request before (a trial never refuses it, and a version nothing writes lands)."""
    written = [("the actor", entry.actor), ("the role", entry.role)]
    written += [("the guidance version", r.guidance_version) for r in landed]
    for field_name, value in written:
        if value is not None and not takes_text(value):
            return Refusal(
                RefusalKind.DECLARATION_UNMET,
                f"{field_name}: {_UNHELD_TEXT}",
                "the request",
                _PLAIN_TEXT,
            )
    return None


def _plain_texts(request: Request) -> dict[str, Any] | Refusal:
    """The request's own texts (action, actor, role, guidance version) as plain `str` (a `StrEnum` member read
    through `str`), or `DECLARATION_UNMET` naming the field: a `str` subclass is refused as content is, and a
    value that is not a text (or none, where none is allowed) is refused naming its kind. A text the records cannot
    hold passes here: it is refused only where a landing writes it (`_unwritable`). No method runs."""
    out: dict[str, Any] = {}
    for name, field_name, may_be_none in _TEXT_FIELDS:
        value = getattr(request, name)
        t = type(value)
        if value is None and may_be_none:
            continue
        found = None
        if t is not str and issubclass(t, str):
            refused = scalar_subclass_refusal(t, str)
            if refused is None:
                value = out[name] = str.__str__(value)
            else:
                found = f"{field_name}: {refused}"
        elif t is not str:
            found = f"{field_name}: {Uncopyable(f'a value of kind {kind_name(t)}').found}"
        if found is not None:
            return Refusal(RefusalKind.DECLARATION_UNMET, found, "the request", _PLAIN_TEXT)
    return out


def _too_wide(budget: Budget) -> Refusal | None:
    """`DECLARATION_UNMET` for a request whose values, taken together, hold parts in several places so that their
    copies would hold more than `SHARING_EXTRA` values beyond those they hold once, naming the value at which
    the running total passed it; the check is made after every value was copied, so that any other problem in
    the request is the first one."""
    if not budget.over:
        return None
    where, required, detail = budget.culprit
    return Refusal(RefusalKind.DECLARATION_UNMET, SHARING_TOO_WIDE, where, required, detail=detail)


def _canonical_params(
    given: Any, where: str, action: str, budget: Budget | None = None
) -> dict[str, Any] | Refusal:
    """A request's (or a trial's) parameters as their canonical plain copy, or `DECLARATION_UNMET`; each is
    counted into `budget`, which the caller settles (`_too_wide`)."""
    pairs = _named_pairs(given)
    if isinstance(pairs, str):
        return Refusal(RefusalKind.DECLARATION_UNMET, pairs, where, _NAMED)
    params: dict[str, Any] = {}
    for key, value in pairs:
        named = f"parameter `{shown_name(key)}` of action `{shown_name(action)}`"
        try:
            params[key] = canonical(value, params=True, budget=budget)
            if budget is not None:
                budget.mark((named, _PARAMETER, key))
        except Uncopyable as err:
            found = err.found_at(f"parameter `{shown_name(key)}`")
            return Refusal(RefusalKind.DECLARATION_UNMET, found, named, _PARAMETER, detail=key)
    return params


_NOT_NAMED = "a name that is not a text, or a mapping that cannot be read"
_NOT_A_DICT = "a mapping that is not a dict: pass a dict"
_NAMED = "a dict of texts to values"


def _named_pairs(given: Any) -> list[tuple[str, Any]] | str:
    """The (name, value) pairs of a request's dict, each name a plain text, read through `dict`'s own items (a
    mapping that is not a dict is never read); else what was found."""
    try:
        if not issubclass(type(given), dict):
            return _NOT_A_DICT
        out: list[tuple[str, Any]] = []
        for key, value in list(dict.items(given)):
            kt = type(key)
            if not issubclass(kt, str):
                return _NOT_NAMED
            if kt is not str:
                refused = scalar_subclass_refusal(kt, str)
                if refused is not None:
                    return f"a name: {refused}"
            out.append((key if kt is str else str.__str__(key), value))
    except Exception:  # noqa: BLE001
        return _NOT_NAMED
    if len({key for key, _ in out}) != len(out):
        return KEYS_COLLIDE
    return out


def _named_where(params: Mapping[str, Any]) -> str:
    names = _named(params)
    return f" on records {shown_names(names, ', ', LISTED)}" if names else ""


def _short(version: Any) -> str:
    """The first twelve characters of a state's version, as a name is shown."""
    return shown_name(version)[:12]


__all__ = [
    "CONTENT_DEPTH",
    "NOT_A_PERSON",
    "NOT_THIS_TRIAL",
    "NO_TRIAL",
    "STATE_CHANGED",
    "GuardSubject",
    "Landing",
    "Operation",
    "Request",
    "Step",
    "StepRefusalKind",
    "Trial",
    "json_copy",
]
