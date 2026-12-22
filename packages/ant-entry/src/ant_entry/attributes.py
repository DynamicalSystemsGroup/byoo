"""The when-and-why attributes of ANT's light process, stated provisionally as plain data.

Four questions, each answered in words and backed by the declarations of `ant_entry.process` that make the
answer true. A citation is a tuple: its kind (role, action, attachment, tier, waiver rule, permission,
admissibility) and the names that pick the declaration out. Nothing here is checked or refused: the schema
these answers will be held to is not written yet, so the answers are provisional.
"""

from __future__ import annotations

from ant_entry.process import (
    CONFIRMATION,
    ETHNOGRAPHER,
    EXPIRY,
    JUSTIFICATION,
    SCRIBE,
)

PROVISIONAL = True
"""The answers are stated before the schema that will hold them exists."""

ATTRIBUTES = {
    "who acts, agents or people": {
        "answer": (
            "Both. The scribe, a machine, reads, runs the dry run of an ingest, uploads inscriptions and "
            "creates and edits records. The ethnographer, a person, confirms an ingest batch, removes "
            "records and waives findings."
        ),
        "cites": (
            ("role", ETHNOGRAPHER),
            ("role", SCRIBE),
            ("permission", "*", "create_record"),
            ("permission", "*", "edit_record"),
            ("permission", SCRIBE, "remove_record"),
            ("permission", SCRIBE, "waive"),
        ),
    },
    "what a decision must carry to be admitted": {
        "answer": (
            "Every action that changes the record carries its actor. An ingest lands only on the "
            "ethnographer's second act after a dry run, carrying the confirmation. A waiver carries the "
            "ethnographer's justification and may carry an expiry. No stage or status gates an action."
        ),
        "cites": (
            ("action", "ingest"),
            ("attachment", "ingest", CONFIRMATION),
            ("attachment", "waive", JUSTIFICATION),
            ("attachment", "waive", EXPIRY),
            ("admissibility", "ingest"),
            ("admissibility", "waive"),
        ),
    },
    "how deep review goes": {
        "answer": (
            "Light. A person reviews an ingest batch as a whole, from its dry run, before it lands; "
            "records created or edited one at a time are not reviewed before they land. Findings are "
            "judged in three tiers: tier-1 blocks and cannot be waived, tier-2 may be waived by the "
            "ethnographer, tier-3 only advises."
        ),
        "cites": (
            ("action", "ingest"),
            ("action", "create_record"),
            ("tier", "tier-1"),
            ("tier", "tier-2"),
            ("tier", "tier-3"),
            ("waiver rule", "tier-2"),
        ),
    },
    "what is signed and by whom": {
        "answer": (
            "One thing: the ethnographer's confirmation of an ingest batch, a signature that lands in the "
            "process record. A waiver's justification lands too, and is a person's, but is not a signature."
        ),
        "cites": (
            ("attachment", "ingest", CONFIRMATION),
            ("role", ETHNOGRAPHER),
            ("attachment", "waive", JUSTIFICATION),
        ),
    },
}
"""The four questions, each with its answer and the declarations it cites."""
