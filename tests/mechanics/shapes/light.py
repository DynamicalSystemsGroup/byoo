"""The light shape: a dry run, a review, then a person's confirmation before anything lands.

A sketch of ANT's practice (D-1 section 7, `docs/d1-commonality-variability.md`; ant-rdf's ingest loop,
`ant:src/ant_rdf/ingest.py`: parse candidates, always write a review document, a dry run stops there, and
on the commit flag write each candidate; the skill adds an explicit "yes, commit these" before the commit,
`ant:.claude/skills/ant-ingest/SKILL.md`), not the registry entry of WP6. The ingest action supports plan
mode and plan mode is its default: a trial (the review document) applies nothing. It lands only on a
person's second act, and that act carries the confirmation, an attestation that lands in X_P. In ant-rdf
the confirmation leaves no artefact (D-1 section 7: "only in prose and harness"); whether it is a recorded
signature is a question for ANT's own process ontology (PC-26), so here it is the sketch's choice, not a
finding.

The scribe (a machine role) proposes and may run the dry run; only the ethnographer (a person) confirms.
Required attachments are checked when an action lands (ACE ruling): the trial lists the confirmation as
still to be supplied, as information, and is not refused for it. A machine role's second act is refused
with `PLAN_WITHOUT_PERSON`.
"""

from byoo.process import AdmissibilityEntry, Effect, ProcessOntology, Role, RoleKind

from . import (
    ATTACHMENT_MISSING,
    LAND,
    LANDED,
    PLAN_WITHOUT_PERSON,
    REFUSED,
    TRIAL,
    TRIALLED,
    Beat,
    Expect,
    Shape,
    _api,
    req,
)

CONFIRMATION = "confirmation"
CANDIDATES = ("cand-1", "cand-2", "cand-3")

ONTOLOGY = ProcessOntology(
    roles=(Role("ethnographer", RoleKind.PERSON), Role("scribe", RoleKind.MACHINE)),
    actions=(
        _api.action("inspect", Effect.READ),
        _api.action(
            "ingest",
            Effect.RECORD,
            writes=("candidate",),
            attachments=(_api.attachment(CONFIRMATION, lands=True, attestation=True),),
            plan_mode=True,
            plan_default=True,
        ),
    ),
    # stageless: the step passes no stage, and the entry is unconditional
    admissibility=(AdmissibilityEntry("ingest"),),
    always_admissible=frozenset({"inspect"}),
)


def _ingest(state, params):
    for name in params["candidates"]:
        state["records"][name] = {"type": "candidate", "from": params["source"]}


def _inspect(state, params):
    return None


SAY = "yes, commit these three"
INGEST = {"source": "notes-2026-12-20", "candidates": CANDIDATES}

DRY_RUN = "dry run: a trial that applies nothing"

SCRIPT = (
    Beat(
        DRY_RUN,
        TRIAL,
        req("ingest", "scribe-1", "scribe", **INGEST),
        Expect(TRIALLED, touched=CANDIDATES, pending=(CONFIRMATION,)),
    ),
    Beat(
        "landing at once by the scribe, nothing supplied",
        LAND,
        req("ingest", "scribe-1", "scribe", **INGEST),
        # breaks the second act and the declaration; the second act is checked first
        Expect(REFUSED, PLAN_WITHOUT_PERSON),
    ),
    Beat(
        "landing at once by the ethnographer with a confirmation and no trial",
        LAND,
        req("ingest", "Eve", "ethnographer", {CONFIRMATION: SAY}, **INGEST),
        Expect(REFUSED, PLAN_WITHOUT_PERSON),
    ),
    Beat(
        "landing at once by the scribe with a confirmation",
        LAND,
        req("ingest", "scribe-1", "scribe", {CONFIRMATION: SAY}, **INGEST),
        Expect(REFUSED, PLAN_WITHOUT_PERSON),
    ),
    Beat(
        "second act by the scribe with a confirmation",
        LAND,
        req("ingest", "scribe-1", "scribe", {CONFIRMATION: SAY}, **INGEST),
        Expect(REFUSED, PLAN_WITHOUT_PERSON),
        from_trial=DRY_RUN,
    ),
    Beat(
        "second act by the ethnographer without the confirmation",
        LAND,
        req("ingest", "Eve", "ethnographer", **INGEST),
        Expect(REFUSED, ATTACHMENT_MISSING, mentions=(CONFIRMATION,)),
        from_trial=DRY_RUN,
    ),
    Beat(
        "second act by the ethnographer with the confirmation",
        LAND,
        req("ingest", "Eve", "ethnographer", {CONFIRMATION: SAY}, **INGEST),
        Expect(
            LANDED,
            lands=(CONFIRMATION,),
            after={"records": {name: {"type": "candidate"} for name in CANDIDATES}},
        ),
        from_trial=DRY_RUN,
    ),
)

SHAPE = Shape(
    name="light",
    ontology=ONTOLOGY,
    operations={"ingest": _ingest, "inspect": _inspect},
    seed={"stage": "", "records": {}},
    script=SCRIPT,
    intent={
        "ingest": {
            "attachments": (CONFIRMATION,),
            "lands": (CONFIRMATION,),
            "person_only": (CONFIRMATION,),
            "plan_default": True,
            "plan_mode": True,
            "writes": ("candidate",),
        }
    },
)
