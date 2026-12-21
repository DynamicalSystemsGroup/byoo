"""A small test pairing for the step's tests (WP5f R-6 to R-10, R-12, DC-16).

A shelf of books, as plain data: a record is `{"type": ..., ...}`. Two roles, a person (`keeper`) and a
machine (`helper`). The actions:

- `put` writes the books given (`params["books"]`, name -> record); it supports a trial and may carry an
  optional `note` (lands) and an optional `stamp` (an attestation, lands);
- `signed` is `put` with the `stamp` required;
- `bulk` is `put` with trial as its default and the `stamp` required (a person's second act is needed);
- `stray` writes a record of a type its declaration does not list;
- `drop` removes `params["record"]`;
- `look` reads only.

`hard_title` and `soft_colour` are the domain's two rules, judged whole by a `WholeJudge`: a book with no
title is a hard finding, a book with no colour a soft one.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime

from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribution,
    Effect,
    PermissionRule,
    ProcessOntology,
    Role,
    RoleKind,
)
from byoo.step import Finding, InMemoryTrialPort, Request, Step, WholeJudge

NOTE = Attachment("note", Attribution.OPTIONAL, lands=True)
STAMP_OPTIONAL = Attachment(
    "stamp", Attribution.OPTIONAL, lands=True, person_only=True, attests=True
)
STAMP = Attachment("stamp", Attribution.REQUIRED, lands=True, person_only=True, attests=True)

ONTOLOGY = ProcessOntology(
    roles=(Role("keeper", RoleKind.PERSON), Role("helper", RoleKind.MACHINE)),
    actions=(
        Action("look", Effect.READ),
        Action(
            "put",
            Effect.RECORD,
            writes=("book",),
            attachments=(NOTE, STAMP_OPTIONAL),
            supports_trial=True,
        ),
        Action(
            "signed", Effect.RECORD, writes=("book",), attachments=(STAMP,), supports_trial=True
        ),
        Action(
            "bulk",
            Effect.RECORD,
            writes=("book",),
            attachments=(STAMP,),
            supports_trial=True,
            trial_default=True,
        ),
        Action("stray", Effect.RECORD, writes=("book",)),
        Action("drop", Effect.RECORD, writes=("book",), supports_trial=True),
    ),
    admissibility=tuple(AdmissibilityEntry(a) for a in ("put", "signed", "bulk", "stray", "drop")),
    always_admissible=frozenset({"look"}),
    permissions=(
        PermissionRule("helper", "drop", allow=False, reason="the helper removes no book"),
    ),
)


def _put(copy, params):
    for name, record in params["books"].items():
        copy.records[name] = dict(record)


def _stray(copy, params):
    copy.records[params["record"]] = {"type": "other"}


def _drop(copy, params):
    del copy.records[params["record"]]


OPERATIONS = {"put": _put, "signed": _put, "bulk": _put, "stray": _stray, "drop": _drop}


def book(title="A title", colour="red", **more):
    out = {"type": "book"}
    if title is not None:
        out["title"] = title
    if colour is not None:
        out["colour"] = colour
    out.update(more)
    return out


def shelf_findings(copy):
    """The domain's two rules over the whole state."""
    for name, rec in sorted(copy.records.items()):
        if rec.get("type") != "book":
            continue
        if not rec.get("title"):
            yield Finding("constraint", "hard_title", name, "violation", "hard", "no title")
        if not rec.get("colour"):
            yield Finding("constraint", "soft_colour", name, "warning", "soft", "no colour")


SEED = {"b1": book("One"), "b2": book("Two")}

T0 = datetime(2026, 12, 21, 12, 0, 0, tzinfo=UTC)


def fixed_clock():
    return T0


def make(records=None, *, port=None, judge=True, enforce_deciders=False):
    """A step over an in-memory port (or the port given), seeded with `records` (default `SEED`)."""
    if port is None:
        port = InMemoryTrialPort(
            stage="", records=json.loads(json.dumps(SEED if records is None else records))
        )
    step = Step(
        ONTOLOGY,
        port,
        operations=OPERATIONS,
        enforce_deciders=enforce_deciders,
        judge=WholeJudge(shelf_findings) if judge else None,
        clock=fixed_clock,
    )
    return step, port


def req(action, actor="Kim", role="keeper", attachments=None, **params):
    return Request(action, actor, role, dict(attachments or {}), params)


def put(books, **kw):
    return req("put", books=books, **kw)


def fingerprint(step, port) -> str:
    """A hash of the state, the trajectory and X_P."""
    parts = [port.stage, port.records, step.trajectory(), step.process_records()]
    blob = json.dumps(parts, sort_keys=True, default=repr)
    return hashlib.sha256(blob.encode()).hexdigest()
