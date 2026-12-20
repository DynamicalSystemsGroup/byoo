"""Process records: kinds, an append-only store of one file per record, deterministic serialisation.

The mechanism of X_P's records (WP5d): status changes with their history and fork rule, sign-offs with their
participations, waivers, and renamings; append-only, attributed as the pairing declares, with the actor and
the clock injected. It holds no policy and no pairing vocabulary: which statuses a subject may take, whether
an actor is required, and whether a waiver is allowed come from the pairing (a `Declaration`, an append hook).
"""

from byoo.records.history import (
    Fork,
    ForkError,
    Participant,
    SignOffView,
    WaiverView,
    current_status,
    forks,
    heads,
    signoffs,
    status_changes,
    waivers_applying,
)
from byoo.records.hooks import Actor, AppendHook, resolve_actor, system_clock
from byoo.records.kinds import (
    CARRIES,
    KINDS,
    RETIRES,
    Declaration,
    Field,
    FieldType,
    KindRegistry,
    KindSpec,
    Record,
    Refused,
    StoreError,
    normalise_instant,
)
from byoo.records.ledger import RecordLedger
from byoo.records.serialize import from_turtle, record_id, to_turtle
from byoo.records.store import Problem, RecordStore, default_directory

__all__ = [
    "CARRIES",
    "KINDS",
    "RETIRES",
    "Actor",
    "AppendHook",
    "Declaration",
    "Field",
    "FieldType",
    "Fork",
    "ForkError",
    "KindRegistry",
    "KindSpec",
    "Participant",
    "Problem",
    "Record",
    "RecordLedger",
    "RecordStore",
    "Refused",
    "SignOffView",
    "StoreError",
    "WaiverView",
    "current_status",
    "default_directory",
    "forks",
    "from_turtle",
    "heads",
    "normalise_instant",
    "record_id",
    "resolve_actor",
    "signoffs",
    "status_changes",
    "system_clock",
    "to_turtle",
    "waivers_applying",
]
