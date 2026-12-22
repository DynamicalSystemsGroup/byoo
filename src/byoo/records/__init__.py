"""Process records: kinds, an append-only store of one file per record, deterministic serialisation.

The mechanism of X_P's records (WP5d): status changes with their history and fork rule, sign-offs with their
participations, waivers, and renamings; append-only, attributed as the pairing declares, with the actor and
the clock injected. It holds no policy and no pairing vocabulary: which statuses a subject may take, whether
an actor is required, and whether a waiver is allowed come from the pairing (a `Declaration`, an append hook).
"""

from byoo.records.command import (
    EMPTY_STORE_MARKER,
    Appended,
    CheckResult,
    InitResult,
    append_kind,
    check_store,
    has_store,
    init_store,
    subcommand_name,
    subcommand_names,
)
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
    takes_text,
)
from byoo.records.ledger import RecordLedger
from byoo.records.port import ForkFound, RecordsStatePort, RecordStatusReader, StatusRead
from byoo.records.reconcile import (
    Finding,
    Fix,
    Names,
    PagePort,
    check,
    fork_finding,
    heads_of,
    reconcile_records,
)
from byoo.records.serialize import from_turtle, record_id, to_turtle
from byoo.records.store import SUBJECT_CARRIED_AWAY, Problem, RecordStore, default_directory
from byoo.records.view import JoinedGraph, NodeNames, names_of

__all__ = [
    "CARRIES",
    "EMPTY_STORE_MARKER",
    "KINDS",
    "RETIRES",
    "SUBJECT_CARRIED_AWAY",
    "Actor",
    "AppendHook",
    "Appended",
    "CheckResult",
    "Declaration",
    "Field",
    "FieldType",
    "Finding",
    "Fix",
    "Fork",
    "ForkError",
    "ForkFound",
    "InitResult",
    "JoinedGraph",
    "KindRegistry",
    "KindSpec",
    "Names",
    "NodeNames",
    "PagePort",
    "Participant",
    "Problem",
    "Record",
    "RecordLedger",
    "RecordStatusReader",
    "RecordStore",
    "RecordsStatePort",
    "Refused",
    "SignOffView",
    "StatusRead",
    "StoreError",
    "WaiverView",
    "append_kind",
    "check",
    "check_store",
    "current_status",
    "default_directory",
    "fork_finding",
    "forks",
    "from_turtle",
    "has_store",
    "heads",
    "heads_of",
    "init_store",
    "names_of",
    "normalise_instant",
    "reconcile_records",
    "record_id",
    "resolve_actor",
    "signoffs",
    "status_changes",
    "subcommand_name",
    "subcommand_names",
    "system_clock",
    "takes_text",
    "to_turtle",
    "waivers_applying",
]
