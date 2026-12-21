"""The light shape: ANT's light process entry, a dry run, a review, then a person's confirmation before
anything lands.

The ontology is the registry entry's (`ant_entry.process.ONTOLOGY`, documented in `docs/ant/process.md`),
which replaced the sketch this fixture held before. The practice it follows is ant-rdf's ingest loop
(`ant:src/ant_rdf/ingest.py`: parse candidates, always write a review document, a dry run stops there, and
on the commit flag write each candidate; the skill adds an explicit "yes, commit these" before the commit,
`ant:.claude/skills/ant-ingest/SKILL.md`). The ingest action supports plan mode and plan mode is its
default: a trial (the review document) applies nothing. It lands only on a person's second act, and that
act carries the confirmation, an attestation that lands in X_P (the entry's choice, a strengthening of
ant-rdf, where the confirmation leaves no artefact).

The scribe (a machine role) proposes and may run the dry run; only the ethnographer (a person) confirms.
Required attachments are checked when an action lands (ACE ruling): the trial lists the confirmation as
still to be supplied, as information, and is not refused for it. A machine role's second act is refused
with `PLAN_WITHOUT_PERSON`.

The operations are plain-dict stand-ins for the domain side's, one for every action of the entry that
writes; each writes only a type the entry declares for its action. The script's beats are the sketch's,
carried over; the one changed literal is listed in `docs/ant/process.md` ("Changed tests").
"""

from ant_entry import process as ant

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
    req,
)

CONFIRMATION = ant.CONFIRMATION
CANDIDATES = ("cand-1", "cand-2", "cand-3")

ONTOLOGY = ant.ONTOLOGY


def _ingest(state, params):
    for name in params["candidates"]:
        state["records"][name] = {"type": ant.ACTANT, "from": params["source"]}


def _upload(state, params):
    state["records"][params["name"]] = {"type": "Inscription", "digest": params["digest"]}


def _create_record(state, params):
    state["records"][params["name"]] = {"type": params["type"], **params.get("fields", {})}


def _edit_record(state, params):
    state["records"][params["name"]].update(params["fields"])


def _remove_record(state, params):
    del state["records"][params["name"]]


def _waive(state, params):
    return None  # appends to X_P only: the waiver goes through the waiver desk, no record changes


OPERATIONS = {
    "ingest": _ingest,
    "upload": _upload,
    "create_record": _create_record,
    "edit_record": _edit_record,
    "remove_record": _remove_record,
    "waive": _waive,
}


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
    operations=OPERATIONS,
    seed={"stage": "", "records": {}},
    script=SCRIPT,
    intent={
        "ingest": {
            "attachments": (CONFIRMATION,),
            "lands": (CONFIRMATION,),
            "person_only": (CONFIRMATION,),
            "plan_default": True,
            "plan_mode": True,
            "writes": ant.WRITES["ingest"],
        }
    },
)
