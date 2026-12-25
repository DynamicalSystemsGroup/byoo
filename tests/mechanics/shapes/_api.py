"""The adapter: every call the shapes and their conformance test make to the API that WP5f U2 and U3 add.

U1 writes the tests first, before `Attachment`, the new `Action` fields, `byoo.step` and the attachment
refusal kind exist. Each name this package assumes of them is used in this one file, so the authors of U2
and U3 adjust this file and no other. Nothing else under `tests/mechanics/` calls the new API.

ASSUMED NAMES (none exists on `dev` at 750e0b06; each is flagged `ASSUMED` where it is used below)

  byoo.process (U2)
    Attachment(name, requirement, lands, person_only, attests)
        requirement: Attribution.REQUIRED or OPTIONAL; lands: appended to X_P as a process record;
        person_only: only a person role may supply it; attests: it is a signature (PC-26), which implies
        person_only
    Action(..., writes=(record types), attachments=(Attachment, ...), supports_trial=bool, trial_default=bool)
        supports_trial: the action supports plan mode; trial_default: plan mode is its default (RR-23).
        (U2's names: the code may not hold the word `plan`, so the builders below keep the script's
        `plan_mode` and `plan_default` arguments and map them here.)
    RefusalKind.DECLARATION_UNMET = "declaration-unmet": the one tenth kind (ACE ruling, WP5f-decisions.md):
        the action's declaration is not met, for a missing, undeclared or wrongly supplied attachment and
        for an undeclared record type written. A machine role supplying a person-only attestation stays
        MACHINE_DECIDES_PERSON (PC-10, PC-21)

  byoo.step (U3)
    InMemoryTrialPort(stage=str, records=dict): attributes `.stage` and `.records`
        (name -> plain dict with at least "type"); the trial copy it hands an operation has the same two
    Step(ontology, port, operations=, guards=, enforce_deciders=)
        operations: action name -> op(trial_copy, params); guards: a `GuardRegistry`; the guard subject
        is a mapping, or an object with `.record`, `.to` and `.records`
    Request(action=, actor=, role=, attachments={name: content}, params={...})
        params: a stage move has "to"; a status change has "record" and "to"
    Step.trial(request)                -> a trial or a Refusal; changes nothing. A trial has `.touched`
                                          (names) and `.pending_attachments` (the required attachments not
                                          yet supplied, listed as information: attachments are checked at
                                          land, not at trial; a trial still carries admissibility,
                                          permission and guard refusals)
    Step.land(request, trial=None)     -> a landing or a Refusal; `trial` is the plan an earlier act made,
                                          and passing one marks this land as the second act of PC-30
    Step.trajectory()                  -> records with `.action` and `.actor`, in order
    Step.process_records()             -> the records appended to X_P, with `.name` (the attachment's
                                          name), `.content` and `.action`

Order of checks (ACE ruling): resolve, admit (admissibility, permission, guard), trial, judge; land checks
(1) for a plan-mode-by-default action, that the second act is a person's, else PLAN_WITHOUT_PERSON; (2) the
declaration: DECLARATION_UNMET, or MACHINE_DECIDES_PERSON when a machine supplies an attestation; (3) that
the state is unchanged since the trial; then applies everything at once. The first refusal in that order is
returned.

Stageless ontologies: the agentic, light and fourth shapes declare no stage. The step passes no stage for
them, and their admissibility entries are unconditional (an empty stage would count as asked).

Gates. `DECLARATIONS` is true when `byoo.process.Attachment` imports (U2 has landed); `STEP` when
`byoo.step` imports (U3 has landed). The conformance tests that need them skip with a reason that names
the missing API, only while that import fails: that is by design and no loosening, since the tests go live
by themselves when the import succeeds, with no edit. What the gates cannot see is a drifted name of the
gated class itself: if U2 names it other than `Attachment`, `DECLARATIONS` stays false and the tests skip
until U3; `test_the_step_does_not_exist_without_the_declarations` then fails when `byoo.step` imports, so
the drift is red at U3 and never silent. Every other assumed name (the `Action` fields, `Step`, `Request`,
the trial and landing attributes, the refusal kind) is used only when its gate is open, so a drift there
is a failure. Without `Attachment` the builders below leave out
the new fields, so that what the base declares today can still be run (the heavy shape's admissibility,
guards and stage engine); any test that reads a new field is gated by `DECLARATIONS`.
"""

from __future__ import annotations

import hashlib
import importlib
import json
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass
from typing import Any

from byoo.process import (
    Action,
    Attribution,
    Effect,
    GuardRegistry,
    ProcessOntology,
    Refusal,
    RefusalKind,
)

from . import Beat, Req, Shape

try:  # ASSUMED (U2)
    from byoo.process import Attachment

    DECLARATIONS = True
except ImportError:
    Attachment = None
    DECLARATIONS = False

try:  # ASSUMED (U3)
    _step = importlib.import_module("byoo.step")
    STEP = True
except ModuleNotFoundError as missing:
    if missing.name != "byoo.step":
        raise
    _step = None
    STEP = False

ASSUMED_PUBLIC = {
    "byoo.process": ("Attachment",),
    "byoo.step": ("InMemoryTrialPort", "Step", "Request"),
}
"""The public names this adapter assumes, by module; a test checks each against the module's `__all__`
once the module exists."""

_DECLARATION_UNMET = "declaration-unmet"
_ATTACHMENT_KEYS = ("attachment-missing", "attachment-undeclared")


def skip_reason(*, step: bool) -> str:
    """The reason a conformance test skips; empty when it can run. Each clause is true only while that one
    import fails. A renamed name inside the API once its import works is a failure of the test, not a skip;
    a renamed `Attachment` or `byoo.step` itself is caught by the standing test in test_shapes.py."""
    missing = []
    if not DECLARATIONS:
        missing.append("`from byoo.process import Attachment` fails (WP5f U2)")
    if step and not STEP:
        missing.append("`import byoo.step` fails (WP5f U3)")
    if not missing:
        return ""
    return "red until the API lands: " + "; ".join(missing)


# ---- declarations -------------------------------------------------------------------------------------


def attachment(
    name: str,
    *,
    required: bool = True,
    lands: bool = False,
    person_only: bool = False,
    attestation: bool = False,
):
    """An attachment declaration; `None` while the base has no `Attachment` (see `action`)."""
    if not DECLARATIONS:
        return None
    return Attachment(  # ASSUMED
        name=name,
        requirement=Attribution.REQUIRED if required else Attribution.OPTIONAL,
        lands=lands,
        person_only=person_only or attestation,
        attests=attestation,
    )


def action(
    name: str,
    effect: Effect,
    *,
    attribution: Attribution = Attribution.NONE,
    writes: tuple[str, ...] = (),
    attachments: tuple = (),
    plan_mode: bool = False,
    plan_default: bool = False,
) -> Action:
    """An action declaration. The fields the base does not have yet are left out until it has them."""
    if not DECLARATIONS:
        return Action(name, effect, attribution)
    return Action(  # ASSUMED
        name,
        effect,
        attribution,
        writes=writes,
        attachments=tuple(attachments),
        supports_trial=plan_mode,
        trial_default=plan_default,
    )


def declaration(ontology: ProcessOntology, name: str) -> dict[str, Any]:
    """What the base reads of one action's declaration, in the form `Shape.intent` states it."""
    a = ontology.action(name)
    atts = a.attachments  # ASSUMED
    return {
        "attachments": tuple(x.name for x in atts),
        "lands": tuple(x.name for x in atts if x.lands),
        "person_only": tuple(x.name for x in atts if x.person_only),
        "plan_default": bool(a.trial_default),
        "plan_mode": bool(a.supports_trial),
        "writes": tuple(a.writes),
    }


def refusal_kind(key: str) -> RefusalKind:
    """The base's refusal kind for a script's symbolic key."""
    if (
        key in _ATTACHMENT_KEYS
    ):  # both scripts' keys are the one kind; a wrong name fails, it does not skip
        return RefusalKind(_DECLARATION_UNMET)
    return RefusalKind(key)


# ---- a world to run a script in -----------------------------------------------------------------------


@dataclass(frozen=True)
class Outcome:
    """What the base did with one beat: `refusal` is set for a refusal, `touched` for a trial or landing."""

    refusal: Refusal | None
    touched: frozenset[str] = frozenset()
    pending: frozenset[str] = frozenset()

    @property
    def refused(self) -> bool:
        return self.refusal is not None

    def text(self) -> str:
        r = self.refusal
        return "" if r is None else f"{r.found} | {r.where} | {r.required}".lower()


def _plain_subject(raw: Any) -> Mapping[str, Any]:
    """The guard subject as the shapes' guards read it."""
    if isinstance(raw, Mapping):
        return raw
    return {  # ASSUMED: the step's subject object
        "record": getattr(raw, "record", None),
        "to": getattr(raw, "to", None),
        "records": getattr(raw, "records", {}),
    }


def _operation(op):
    """A shape's operation (on a plain dict state) as the step wants it (on a trial copy)."""

    def run(copy, params):
        state = {
            "stage": copy.stage,
            "records": copy.records,
        }  # ASSUMED: the trial copy's attributes
        op(state, params)
        copy.stage = state["stage"]

    return run


def _guard(fn):
    return lambda subject: fn(_plain_subject(subject))


class World:
    """One shape's step over its own in-memory port, started from the shape's seed."""

    def __init__(self, shape: Shape):
        if not (DECLARATIONS and STEP):
            raise RuntimeError(skip_reason(step=True))
        self.shape = shape
        self._trials: dict[str, Any] = {}
        seed = deepcopy(dict(shape.seed))
        self.port = _step.InMemoryTrialPort(stage=seed["stage"], records=seed["records"])  # ASSUMED
        self.step = _step.Step(  # ASSUMED
            shape.ontology,
            self.port,
            operations={n: _operation(op) for n, op in shape.operations.items()},
            guards=GuardRegistry({n: _guard(g) for n, g in shape.guards.items()}),
            enforce_deciders=shape.enforce_deciders,
        )

    def _request(self, r: Req):
        return _step.Request(  # ASSUMED
            action=r.action,
            actor=r.actor,
            role=r.role,
            attachments=dict(r.attachments),
            params=dict(r.params),
        )

    # reads
    def stage(self) -> str:
        return self.port.stage  # ASSUMED

    def record(self, name: str) -> dict | None:
        return self.port.records.get(name)  # ASSUMED

    def state(self) -> dict[str, Any]:
        return {"stage": self.stage(), "records": self.port.records}  # ASSUMED

    def trajectory(self) -> tuple[tuple[str, str | None], ...]:
        return tuple((e.action, e.actor) for e in self.step.trajectory())  # ASSUMED

    def process_records(self) -> tuple[tuple[str, str, str], ...]:
        return tuple((r.name, r.content, r.action) for r in self.step.process_records())  # ASSUMED

    def fingerprint(self) -> str:
        """A hash of the state, the trajectory and X_P: equal before and after anything that applies nothing."""
        parts = [self.stage(), self.port.records, self.trajectory(), self.process_records()]
        blob = json.dumps(parts, sort_keys=True, default=repr)
        return hashlib.sha256(blob.encode()).hexdigest()

    # acts
    def run(self, beat: Beat) -> Outcome:
        request = self._request(beat.req)
        if beat.mode == "trial":
            got = self.step.trial(request)  # ASSUMED
            if isinstance(got, Refusal):
                return Outcome(got)
            self._trials[beat.label] = got
            pending = frozenset(getattr(got, "pending_attachments", ()))  # ASSUMED
            return Outcome(None, frozenset(getattr(got, "touched", ())), pending)
        else:
            plan = self._trials[beat.from_trial] if beat.from_trial else None
            got = self.step.land(request, trial=plan)  # ASSUMED
            if isinstance(got, Refusal):
                return Outcome(got)
        return Outcome(None, frozenset(getattr(got, "touched", ())))


def open_world(shape: Shape) -> World:
    return World(shape)
