"""byoo's agentic process, declared in the base's process contract.

The practice the repository is run by, as data: agents do the work and decide under a person's mandate, each
landed change and each decision carrying a justification and a log entry, and a person's attestation sits
where the practice has one. Three roles: the chief engineer, a person who accepts a record (by merging, in the
practice), an attestation that lands in X_P (PC-26); the ACE, a machine that approves and waives under the
chief engineer's mandate; the PM, a machine that runs delivery. The actions:

- `inspect`, reading, always admissible;
- `add_entry`, `revise_entry` and `retire_entry`, which change a record: any role, each carrying its actor, a
  justification and a log entry that land in X_P, and each may be trialled first (PC-30);
- `approve`, a decision under the mandate (a scope approved, a call made): it appends to X_P only (PC-13) its
  justification and log entry. The PM may not take it;
- `accept`, the one status change, from `draft` to `accepted`, decided by the chief engineer and carrying the
  acceptance, the one signature;
- `waive`, a waiver of a `gap` finding (PC-29) with a justification, a log entry and an optional expiry,
  appended to X_P only. The PM may not take it.

Every record the actions write has the status `draft` until it is accepted. Statuses are affordances (UC-8):
nothing waits on one, and the one gate is declared: an accepted record is not revised or retired but fixed
forward by a new one (`LOCKED`). The process declares no stage. The record types the actions write are given by
the pairing (`ontology(written=...)`); `WRITTEN`, the practice's own records, is the default. The tiers are the
practice's words for a review's findings: a `block` refuses and is not waived, a `gap` may be waived, an
`observation` advises. The ontology states its name and version (PC-34) and its when-and-why attributes
(PC-33), each citing the declarations below that make it true.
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
    StatusChange,
    StatusScheme,
)
from byoo.tiers import WaiverRule

CHIEF_ENGINEER = "chief-engineer"
"""The person role: accepts a record, the practice's signature."""

ACE = "ace"
"""A machine role: approves and waives under the chief engineer's mandate, and changes records."""

PM = "pm"
"""A machine role: runs delivery and changes records; it neither approves nor waives."""

JUSTIFICATION = "justification"
"""Why a change, an approval or a waiver is made, in the actor's own words."""

LOG_ENTRY = "log-entry"
"""What was done and on what evidence, as the log keeps it."""

ACCEPTANCE = "acceptance"
"""The chief engineer's acceptance of a record: an attestation that lands in X_P."""

EXPIRY = "expiry"
"""A waiver's optional expiry."""

DRAFT = "draft"
"""The initial status of every record the actions write."""

ACCEPTED = "accepted"
"""The top status: the record is accepted, and is fixed forward from then on."""

WRITTEN = ("scope-of-work", "brief", "review")
"""The record types the practice writes, the default where a pairing gives none."""

READING = ("inspect",)
"""The reading action: always admissible, and it writes nothing."""

CHANGING = ("add_entry", "revise_entry", "retire_entry")
"""The actions that change a record."""

LOCKED = ("revise_entry", "retire_entry")
"""The actions refused at `accepted`: an accepted record is fixed forward by a new one, not edited."""

FIX_FORWARD = "an accepted record is fixed forward: add a new one"
"""The reason the lock gives."""

NAME = "byoo agentic process"
"""The process ontology's name (PC-34)."""

VERSION = "0.1.0"
"""The process ontology's version (PC-34): the first declaration."""


def _carried(*more: Attachment) -> tuple[Attachment, ...]:
    return (Attachment(JUSTIFICATION, lands=True), Attachment(LOG_ENTRY, lands=True), *more)


def _actions(written: tuple[str, ...]) -> tuple[Action, ...]:
    def changing(name: str) -> Action:
        req = Attribution.REQUIRED
        return Action(
            name, Effect.RECORD, req, writes=written, attachments=_carried(), supports_trial=True
        )

    return (
        *(Action(name, Effect.READ) for name in READING),
        *(changing(name) for name in CHANGING),
        Action("approve", Effect.PROCESS_RECORD, Attribution.REQUIRED, attachments=_carried()),
        Action(
            "accept",
            Effect.STATUS,
            Attribution.REQUIRED,
            writes=written,
            attachments=(Attachment(ACCEPTANCE, lands=True, person_only=True, attests=True),),
        ),
        Action(
            "waive",
            Effect.PROCESS_RECORD,
            Attribution.REQUIRED,
            attachments=_carried(Attachment(EXPIRY, Attribution.OPTIONAL, lands=True)),
        ),
    )


PERMISSIONS = (
    PermissionRule(
        PM,
        "approve",
        allow=False,
        reason="the ACE holds the gates under the chief engineer's mandate",
        remedy="the ACE approves, or the chief engineer",
    ),
    PermissionRule(
        PM,
        "waive",
        allow=False,
        reason="a finding is ruled on by the ACE under the mandate",
        remedy="the ACE waives the finding, or the chief engineer",
    ),
)


def _cite(kind: str, *names: str) -> Citation:
    return Citation(kind, names)


ATTRIBUTES = (
    Attribute(
        "who-acts",
        "Both, mostly agents. The ACE and the PM, machines, add, revise, retire and trial records; the ACE "
        "approves and waives under the chief engineer's mandate, which the PM may not. The chief engineer, "
        "a person, accepts a record.",
        (
            _cite("role", ACE),
            _cite("role", PM),
            _cite("role", CHIEF_ENGINEER),
            _cite("permission rule", PM, "approve"),
            _cite("permission rule", PM, "waive"),
            _cite("status change", "accept"),
        ),
    ),
    Attribute(
        "what-is-carried",
        "Every change to a record, every approval and every waiver carries its actor, a justification and "
        "a log entry, and lands both. An acceptance carries the chief engineer's acceptance. No stage gates "
        "an action; a status gates only the revision and retirement of an accepted record.",
        (
            _cite("attachment", "add_entry", JUSTIFICATION),
            _cite("attachment", "add_entry", LOG_ENTRY),
            _cite("attachment", "approve", JUSTIFICATION),
            _cite("attachment", "approve", LOG_ENTRY),
            _cite("attachment", "accept", ACCEPTANCE),
            _cite("admissibility entry", "revise_entry"),
        ),
    ),
    Attribute(
        "how-deep",
        "Light per change, firm at acceptance. A change may be trialled before it lands and is not reviewed "
        "by a person first; a person reviews a record when accepting it. Findings are judged in three "
        "tiers: a block refuses and cannot be waived, a gap may be waived with a justification, an "
        "observation advises. An accepted record is fixed forward, not edited.",
        (
            _cite("action", "add_entry"),
            _cite("action", "accept"),
            _cite("tier", "block"),
            _cite("tier", "gap"),
            _cite("tier", "observation"),
            _cite("waiver rule", "gap"),
            _cite("admissibility entry", "retire_entry"),
        ),
    ),
    Attribute(
        "what-is-signed",
        "One thing: the chief engineer's acceptance of a record, a person's signature that lands in the "
        "process record. The ACE's approvals and waivers are decisions carrying a justification and a log "
        "entry, not signatures.",
        (
            _cite("attachment", "accept", ACCEPTANCE),
            _cite("role", CHIEF_ENGINEER),
            _cite("action", "approve"),
            _cite("attachment", "waive", JUSTIFICATION),
        ),
    ),
)
"""The when-and-why attributes (PC-33), each answered and citing its declarations; the tiers and the waiver
rule cited are those this entry carries (`TIERS`)."""


def ontology(written: tuple[str, ...] = WRITTEN) -> ProcessOntology:
    """The agentic process over the record types `written`, which its actions write and which bear a status."""
    actions = _actions(written)
    return ProcessOntology(
        roles=(
            Role(CHIEF_ENGINEER, RoleKind.PERSON),
            Role(ACE, RoleKind.MACHINE),
            Role(PM, RoleKind.MACHINE),
        ),
        status_schemes=(StatusScheme(written, (DRAFT, ACCEPTED), DRAFT),),
        status_changes=(StatusChange("accept", DRAFT, ACCEPTED, CHIEF_ENGINEER),),
        actions=actions,
        # stageless: every entry admits at any status, and the lock refuses at the top one
        admissibility=(
            *(AdmissibilityEntry(a.name) for a in actions if a.effect is not Effect.READ),
            *(
                AdmissibilityEntry(n, status=ACCEPTED, admit=False, reason=FIX_FORWARD)
                for n in LOCKED
            ),
        ),
        always_admissible=frozenset(READING),
        permissions=PERMISSIONS,
        attributes=ATTRIBUTES,
        name=NAME,
        version=VERSION,
    )


ONTOLOGY = ontology()
"""The agentic process over the practice's own records."""

RULE_PARAM = "rule"
"""The parameter of a `waive` landing that names the rule of the finding excused (PC-29)."""

RECORD_PARAM = "record"
"""The parameter of a `waive` landing that names the record of the finding excused (PC-29)."""

TIERS = TierDeclaration(
    (
        TierDecl("block", blocks=True, waivable=False, advisory=False),
        TierDecl("gap", blocks=False, waivable=True, advisory=False),
        TierDecl("observation", blocks=False, waivable=False, advisory=True),
    ),
    waiver_rules=(WaiverRule("gap", "waive", JUSTIFICATION, EXPIRY, RULE_PARAM, RECORD_PARAM),),
)
"""The tiers and the one waiver rule (PC-28, PC-29): a `gap` finding is waived by a landing of `waive` whose
parameters `rule` and `record` name it, carrying a justification and an optional expiry."""
