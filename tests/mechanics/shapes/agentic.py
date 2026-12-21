"""The agentic shape: a process whose weight is on how each decision is justified and logged.

A sketch from byoo's own practice (WP5f default 4; mission amendment 1: the agentic process "its weight is
on how each decision is justified and logged"), not the registry entry of WP6b. A deciding action must
carry a justification and a log entry; both are attachments that land in X_P as process records. An agent
(a machine role) makes the decision and supplies both. The base is told none of these words: it checks
that each required attachment is present and names no other.
"""

from byoo.process import (
    AdmissibilityEntry,
    Attribution,
    Effect,
    ProcessOntology,
    Role,
    RoleKind,
)

from . import (
    ACTOR_MISSING,
    ATTACHMENT_MISSING,
    ATTACHMENT_UNDECLARED,
    DECLARATION_UNMET,
    LAND,
    LANDED,
    REFUSED,
    TRIAL,
    Beat,
    Expect,
    Shape,
    _api,
    req,
)

JUSTIFICATION = "justification"
LOG_ENTRY = "log-entry"

ONTOLOGY = ProcessOntology(
    roles=(Role("agent", RoleKind.MACHINE), Role("overseer", RoleKind.PERSON)),
    actions=(
        _api.action("inspect", Effect.READ),
        _api.action(
            "decide",
            Effect.RECORD,
            attribution=Attribution.REQUIRED,
            writes=("choice",),
            attachments=(
                _api.attachment(JUSTIFICATION, lands=True),
                _api.attachment(LOG_ENTRY, lands=True),
            ),
        ),
    ),
    # stageless: the step passes no stage, and the entry is unconditional
    admissibility=(AdmissibilityEntry("decide"),),
    always_admissible=frozenset({"inspect"}),
)


def _decide(state, params):
    state["records"][params["record"]] = {"type": "choice", "value": params["value"]}


def _inspect(state, params):
    return None


WHY = "the alternative costs more and no step of the plan depends on it"
LOG = "chose adopt for c1 after reading the two options"
CHOSEN = {"records": {"c1": {"type": "choice", "value": "adopt"}}}


def _decide_req(actor="agent-7", attachments=None):
    return req("decide", actor, "agent", attachments, record="c1", value="adopt")


SCRIPT = (
    Beat(
        "a trial of an action that does not support plan mode",
        TRIAL,
        _decide_req(attachments={JUSTIFICATION: WHY, LOG_ENTRY: LOG}),
        Expect(REFUSED, DECLARATION_UNMET),
    ),
    Beat(
        "neither attachment",
        LAND,
        _decide_req(),
        Expect(REFUSED, ATTACHMENT_MISSING, mentions_any=(JUSTIFICATION, LOG_ENTRY)),
    ),
    Beat(
        "justification without a log entry",
        LAND,
        _decide_req(attachments={JUSTIFICATION: WHY}),
        Expect(REFUSED, ATTACHMENT_MISSING, mentions=(LOG_ENTRY,)),
    ),
    Beat(
        "log entry without a justification",
        LAND,
        _decide_req(attachments={LOG_ENTRY: LOG}),
        Expect(REFUSED, ATTACHMENT_MISSING, mentions=(JUSTIFICATION,)),
    ),
    Beat(
        "both attachments, no actor",
        LAND,
        _decide_req(actor=None, attachments={JUSTIFICATION: WHY, LOG_ENTRY: LOG}),
        Expect(REFUSED, ACTOR_MISSING),
    ),
    Beat(
        "both attachments and one the action does not declare",
        LAND,
        _decide_req(attachments={JUSTIFICATION: WHY, LOG_ENTRY: LOG, "rationale": "extra"}),
        Expect(REFUSED, ATTACHMENT_UNDECLARED, mentions=("rationale",)),
    ),
    Beat(
        "both attachments",
        LAND,
        _decide_req(attachments={JUSTIFICATION: WHY, LOG_ENTRY: LOG}),
        Expect(LANDED, lands=(JUSTIFICATION, LOG_ENTRY), after=CHOSEN),
    ),
)

SHAPE = Shape(
    name="agentic",
    ontology=ONTOLOGY,
    operations={"decide": _decide, "inspect": _inspect},
    seed={"stage": "", "records": {}},
    script=SCRIPT,
    intent={
        "decide": {
            "attachments": (JUSTIFICATION, LOG_ENTRY),
            "lands": (JUSTIFICATION, LOG_ENTRY),
            "person_only": (),
            "plan_default": False,
            "writes": ("choice",),
        }
    },
)
