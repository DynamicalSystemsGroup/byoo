"""ANT's light process, declared in the base's process contract.

A stageless process with two roles: the ethnographer, a person who confirms an ingest batch, justifies a
waiver and removes a record, and the scribe, a machine that reads, proposes, creates and edits records
(ant-rdf's own word for the assistant, `docs/facilitation.md`). The actions come from ant-rdf's commands
(`CLAUDE.md`, "Permissions"; `.claude/settings.json`):

- reading (`verify`, `compile`, `query`), always admissible;
- `ingest`, ant-rdf's `ingest notes`: a trial by default (the dry run and its review document), landed only
  on a person's second act that carries the confirmation, an attestation (PC-26) that lands in X_P;
- `upload`, ant-rdf's `ingest upload`: registers an inscription;
- `create_record` and `edit_record`, ant-rdf's `new-record` and `edit-record`, which "run freely";
- `remove_record`, ant-rdf's `remove-record`, which the scribe may not take ("ask first");
- `waive`, ant-rdf's `waive add`: a person's justification and an optional expiry, appended to X_P only, so
  its effect is that of only appending process records (PC-13, P-1), and it lists no record type.

Every action that changes X_D carries its actor (PC-23) and lists the record types it can write (PC-13); the
type names are the local names of ant-rdf's core classes (`ontology/material-semiotics-core.ttl`), which the
pairing's name map reads as the domain's type keys (PC-35, `pairing.NAMES`). The
harness's allow and deny lists are permission rules the base enforces (PC-22). The tiers are ANT's own
names for SHACL's three severities (PC-28): `tier-1` (Violation) blocks and cannot be waived, `tier-2`
(Warning) can be waived, `tier-3` (Info) advises. The ontology states its name and version (PC-34) and its
when-and-why attributes (PC-33), each citing the declarations below that make it true.
"""

from __future__ import annotations

from byoo.assembly.tiers import TierDecl, TierDeclaration
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribute,
    Attribution,
    Citation,
    Effect,
    PermissionRule,
    ProcessOntology,
    Role,
    RoleKind,
)
from byoo.tiers import WaiverRule

ETHNOGRAPHER = "ethnographer"
"""The person role: confirms an ingest batch, justifies a waiver, removes a record."""

SCRIBE = "scribe"
"""The machine role: reads, runs the dry run, uploads, creates and edits records."""

CONFIRMATION = "confirmation"
"""The ethnographer's confirmation of an ingest batch ("yes, commit these"): an attestation landing in X_P."""

JUSTIFICATION = "justification"
"""A waiver's justification, in the ethnographer's own words."""

EXPIRY = "expiry"
"""A waiver's optional expiry."""

ACTANT = "Actant"

INGESTED = (
    "Network",
    ACTANT,
    "Translation",
    "Problematization",
    "Interessement",
    "Enrolment",
    "Mobilization",
    "Perspective",
    "Characterization",
    "Inscription",
    "ImmutableMobile",
    "FluidObject",
    "ProgramOfAction",
)
"""What an ingest of notes can write: the classes a notes file declares candidates of."""

INSCRIBED = ("Inscription", "ImmutableMobile", "FluidObject")
"""What an upload can write: an inscription, of either kind."""

AUTHORED = (*INGESTED, "Practice")
"""What creating or removing a record can write: every carried class a record is made of."""

EDITED = tuple(t for t in AUTHORED if t != "Perspective")
"""What editing a record can write: a perspective is created, not edited."""

READING = ("verify", "compile", "query")
"""The reading actions: always admissible, and they write nothing."""

NAME = "ANT light process"
"""The process ontology's name (PC-34)."""

VERSION = "0.1.0+d71b34e"
"""The process ontology's version (PC-34): the first declaration, from ant-rdf at `d71b34e`."""


def _writing(name: str, writes: tuple[str, ...], **more) -> Action:
    return Action(name, Effect.RECORD, Attribution.REQUIRED, writes=writes, **more)


ACTIONS = (
    *(Action(name, Effect.READ) for name in READING),
    _writing(
        "ingest",
        INGESTED,
        attachments=(
            Attachment(
                CONFIRMATION, Attribution.REQUIRED, lands=True, person_only=True, attests=True
            ),
        ),
        supports_trial=True,
        trial_default=True,
    ),
    _writing("upload", INSCRIBED),
    _writing("create_record", AUTHORED),
    _writing("edit_record", EDITED),
    _writing("remove_record", AUTHORED),
    Action(
        "waive",
        Effect.PROCESS_RECORD,
        Attribution.REQUIRED,
        attachments=(
            Attachment(JUSTIFICATION, Attribution.REQUIRED, lands=True, person_only=True),
            Attachment(EXPIRY, Attribution.OPTIONAL, lands=True, person_only=True),
        ),
    ),
)

LEDGER_ONLY = tuple(a.name for a in ACTIONS if a.effect is Effect.PROCESS_RECORD)
"""The actions that append to X_P only and write no record type: read from their effect (PC-13, P-1)."""

_FREE = "ant-rdf's harness allows it for any role"

PERMISSIONS = (
    PermissionRule(
        "*", "ingest", reason=f"{_FREE}; the landing needs the ethnographer's second act"
    ),
    PermissionRule("*", "upload", reason=_FREE),
    PermissionRule("*", "create_record", reason=_FREE),
    PermissionRule("*", "edit_record", reason=_FREE),
    PermissionRule(
        SCRIBE,
        "remove_record",
        allow=False,
        reason="ant-rdf asks first before a record is removed",
        remedy="the ethnographer removes the record",
    ),
    PermissionRule(
        SCRIBE,
        "waive",
        allow=False,
        reason="a waiver carries the ethnographer's own justification",
        remedy="the ethnographer waives the finding, in their own words",
    ),
)


def _cite(kind: str, *names: str) -> Citation:
    return Citation(kind, names)


ATTRIBUTES = (
    Attribute(
        "who-acts",
        "Both. The scribe, a machine, reads, runs the dry run of an ingest, uploads inscriptions and "
        "creates and edits records. The ethnographer, a person, confirms an ingest batch, removes "
        "records and waives findings.",
        (
            _cite("role", ETHNOGRAPHER),
            _cite("role", SCRIBE),
            _cite("permission rule", "*", "create_record"),
            _cite("permission rule", "*", "edit_record"),
            _cite("permission rule", SCRIBE, "remove_record"),
            _cite("permission rule", SCRIBE, "waive"),
        ),
    ),
    Attribute(
        "what-is-carried",
        "Every action that changes the record carries its actor. An ingest lands only on the "
        "ethnographer's second act after a dry run, carrying the confirmation. A waiver carries the "
        "ethnographer's justification and may carry an expiry. No stage or status gates an action.",
        (
            _cite("action", "ingest"),
            _cite("attachment", "ingest", CONFIRMATION),
            _cite("attachment", "waive", JUSTIFICATION),
            _cite("attachment", "waive", EXPIRY),
            _cite("admissibility entry", "ingest"),
            _cite("admissibility entry", "waive"),
        ),
    ),
    Attribute(
        "how-deep",
        "Light. A person reviews an ingest batch as a whole, from its dry run, before it lands; "
        "records created or edited one at a time are not reviewed before they land. Findings are "
        "judged in three tiers: tier-1 blocks and cannot be waived, tier-2 may be waived by the "
        "ethnographer, tier-3 only advises.",
        (
            _cite("action", "ingest"),
            _cite("action", "create_record"),
            _cite("tier", "tier-1"),
            _cite("tier", "tier-2"),
            _cite("tier", "tier-3"),
            _cite("waiver rule", "tier-2"),
        ),
    ),
    Attribute(
        "what-is-signed",
        "One thing: the ethnographer's confirmation of an ingest batch, a signature that lands in the "
        "process record. A waiver's justification lands too, and is a person's, but is not a signature.",
        (
            _cite("attachment", "ingest", CONFIRMATION),
            _cite("role", ETHNOGRAPHER),
            _cite("attachment", "waive", JUSTIFICATION),
        ),
    ),
)
"""The when-and-why attributes (PC-33): the four questions, each answered and citing its declarations. The
tiers and the waiver rule cited are those this entry carries (`TIERS`, below)."""

ONTOLOGY = ProcessOntology(
    roles=(Role(ETHNOGRAPHER, RoleKind.PERSON), Role(SCRIBE, RoleKind.MACHINE)),
    actions=ACTIONS,
    # stageless: the step passes no stage, and every entry is unconditional
    admissibility=tuple(AdmissibilityEntry(a.name) for a in ACTIONS if a.effect is not Effect.READ),
    always_admissible=frozenset(READING),
    permissions=PERMISSIONS,
    attributes=ATTRIBUTES,
    name=NAME,
    version=VERSION,
)

WRITES = {a.name: a.writes for a in ACTIONS if a.effect is not Effect.READ}
"""Each writing action and the record types it can write."""

RECORD_TYPES = tuple(dict.fromkeys(t for a in ACTIONS for t in a.writes))
"""Every record type some action can write."""

RULE_PARAM = "rule"
"""The parameter of a `waive` landing that names the rule of the finding excused (PC-29)."""

RECORD_PARAM = "record"
"""The parameter of a `waive` landing that names the record of the finding excused (PC-29)."""

TIERS = TierDeclaration(
    (
        TierDecl("tier-1", blocks=True, waivable=False, advisory=False),
        TierDecl("tier-2", blocks=False, waivable=True, advisory=False),
        TierDecl("tier-3", blocks=False, waivable=False, advisory=True),
    ),
    waiver_rules=(WaiverRule("tier-2", "waive", JUSTIFICATION, EXPIRY, RULE_PARAM, RECORD_PARAM),),
)
"""The tiers and the one waiver rule (PC-28, PC-29): a tier-2 finding is waived by a landing of `waive` whose
parameters `rule` and `record` name it, carrying the ethnographer's justification and an optional expiry. The
scribe's deny rule on `waive` makes it a person's. The step lands it (MX-6); the desk goes through the same
rule."""
