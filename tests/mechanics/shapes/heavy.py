"""The heavy shape: a small SCAT-like process (stages, statuses, permissions, a guard, a person's signature).

SCAT's process instance in miniature (`packages/scat-tools/src/scat_tools/process/instance.py`), written
with the base's public constructors only: three stages and the unrecorded one, stage moves decided by a
person, a status scheme stub < draft < done with the guarded move to the top status, an assistant that is
a machine role and never sets or leaves the top status, locks on a `done` page, and merge exempt from the
lock. What WP5f adds, as SCAT's instance will declare it (WP5f R-2, D-2): the stage move and the status
change each require a person's signature, an attestation that lands in X_P. WP5f U2 gives SCAT's own
instance those declarations; this shape is the test's own and stays a fixture.

The `done-check` guard stands for SCAT's check of a page as if it were `done`: here, that the page has text.
"""

from byoo.process import (
    ANY,
    AdmissibilityEntry,
    Direction,
    Effect,
    Exemption,
    GuardVerdict,
    PermissionRule,
    PredicateKind,
    ProcessOntology,
    Role,
    RoleKind,
    StatusChange,
    StatusScheme,
    Transition,
)

from . import (
    ATTACHMENT_MISSING,
    DECLARATION_UNMET,
    GUARD_FAILED,
    LAND,
    LANDED,
    MACHINE_DECIDES_PERSON,
    NOT_ADMISSIBLE,
    NOT_PERMITTED,
    REFUSED,
    TRIAL,
    TRIALLED,
    UNDECLARED_MOVE,
    Beat,
    Expect,
    Shape,
    _api,
    req,
)

SIGNATURE = "signature"
REMARK_NAME = "remark"
UNKNOWN = "unknown"
TOP = "done"
DONE_CHECK = "done-check"

SIGNED = _api.attachment(SIGNATURE, lands=True, attestation=True)
REMARK = _api.attachment(REMARK_NAME, required=False, lands=True, person_only=True)

ONTOLOGY = ProcessOntology(
    roles=(Role("coder", RoleKind.PERSON), Role("assistant", RoleKind.MACHINE)),
    unrecorded=UNKNOWN,
    stages=("plan", "code", "report"),
    transitions=(
        Transition(
            "L1",
            UNKNOWN,
            ANY,
            PredicateKind.PERSON,
            "coder",
            Direction.START,
            "the coder says the work has begun here",
        ),
        Transition(
            "L2",
            "plan",
            "code",
            PredicateKind.PERSON,
            "coder",
            Direction.FORWARD,
            "the coder says the plan is settled",
        ),
        Transition(
            "L3",
            "code",
            "report",
            PredicateKind.PERSON,
            "coder",
            Direction.FORWARD,
            "the coder says the code is done",
        ),
        Transition(
            "L4",
            "code",
            "plan",
            PredicateKind.PERSON,
            "coder",
            Direction.BACKWARD,
            "the coder says the plan must be reopened",
        ),
    ),
    status_schemes=(StatusScheme(("page",), ("stub", "draft", TOP), "stub"),),
    status_changes=(
        StatusChange("reach-done", ANY, TOP, "coder", guard=DONE_CHECK),
        StatusChange("leave-done", TOP, ANY, "coder"),
        StatusChange("revise", ANY, ANY, ANY),
    ),
    actions=(
        _api.action("overview", Effect.READ),
        _api.action("set_stage", Effect.STAGE, attachments=(SIGNED,)),
        _api.action(
            "set_status", Effect.STATUS, writes=("page",), attachments=(SIGNED,), plan_mode=True
        ),
        _api.action("record_edge", Effect.RECORD, writes=("page",)),
        _api.action(
            "merge",
            Effect.RECORD,
            writes=("page",),
            attachments=(REMARK,),
            plan_mode=True,
        ),
    ),
    admissibility=(
        AdmissibilityEntry("set_status", stage="code"),
        AdmissibilityEntry("set_status", stage="report"),
        AdmissibilityEntry("record_edge", stage="plan"),
        AdmissibilityEntry("record_edge", stage="code"),
        AdmissibilityEntry("merge", stage="code"),
        AdmissibilityEntry(
            "record_edge", status=TOP, admit=False, reason="a `done` page is the coder's to change"
        ),
        AdmissibilityEntry(
            "merge", status=TOP, admit=False, reason="a bare refusal by status would forbid merge"
        ),
    ),
    exemptions=(
        Exemption("merge", TOP, "merge rewrites a `done` page's text and it stays `done`"),
    ),
    always_admissible=frozenset({"overview", "set_stage"}),
    permissions=(
        PermissionRule(
            "assistant",
            "set_status",
            allow=False,
            reason="the assistant never sets a page to `done`: that is the coder's act",
            status=TOP,
        ),
        PermissionRule(
            "assistant",
            "set_status",
            allow=False,
            reason="the assistant never moves a page out of `done`: that is the coder's act",
            from_status=TOP,
        ),
    ),
)


def done_check(subject):
    """The page named by the subject has text, or the move to `done` is refused."""
    page = subject["records"][subject["record"]]
    if page.get("text"):
        return GuardVerdict(True)
    return GuardVerdict(
        False,
        found=f"page {subject['record']} has no text",
        required="text on the page before it is set to done",
    )


def _set_stage(state, params):
    state["stage"] = params["to"]


def _set_status(state, params):
    state["records"][params["record"]]["status"] = params["to"]


def _record_edge(state, params):
    state["records"][params["record"]].setdefault("edges", []).append(params["edge"])


def _merge(state, params):
    page = state["records"][params["record"]]
    page["text"] = page.get("text", "") + " (merged)"


def _overview(state, params):
    return None


SEED = {
    "stage": UNKNOWN,
    "records": {
        "p1": {"type": "page", "status": "draft", "text": ""},
        "p2": {"type": "page", "status": "draft", "text": "a narrative"},
        "p3": {"type": "page", "status": "stub", "text": "a stub"},
    },
}

OK = "the coder says so"


def _by(role, action, attachments=None, **params):
    actor = {"coder": "Ada", "assistant": "helper"}[role]
    return req(action, actor, role, attachments, **params)


def _signed(role, action, **params):
    return _by(role, action, {SIGNATURE: f"{OK}: {action} {params}"}, **params)


SCRIPT = (
    Beat(
        "stage move without a signature",
        LAND,
        _by("coder", "set_stage", to="plan"),
        Expect(REFUSED, ATTACHMENT_MISSING, mentions=(SIGNATURE,)),
    ),
    Beat(
        "stage move by the assistant, signature supplied by it",
        LAND,
        _signed("assistant", "set_stage", to="plan"),
        Expect(REFUSED, MACHINE_DECIDES_PERSON),
    ),
    Beat(
        "stage move signed by the coder",
        LAND,
        _signed("coder", "set_stage", to="plan"),
        Expect(LANDED, lands=(SIGNATURE,), after={"stage": "plan"}),
    ),
    Beat(
        "a move that no transition lists",
        LAND,
        _signed("coder", "set_stage", to="report"),
        Expect(REFUSED, UNDECLARED_MOVE),
    ),
    Beat(
        "status change at a stage that does not admit it",
        LAND,
        _signed("coder", "set_status", record="p3", to="draft"),
        Expect(REFUSED, NOT_ADMISSIBLE),
    ),
    Beat(
        "a trial that carries an admissibility refusal",
        TRIAL,
        _by("coder", "merge", record="p3"),
        Expect(REFUSED, NOT_ADMISSIBLE),
    ),
    Beat(
        "stage move to code, signed",
        LAND,
        _signed("coder", "set_stage", to="code"),
        Expect(LANDED, lands=(SIGNATURE,), after={"stage": "code"}),
    ),
    Beat(
        "a trial that carries a guard refusal",
        TRIAL,
        _by("coder", "set_status", record="p1", to=TOP),
        Expect(REFUSED, GUARD_FAILED),
    ),
    Beat(
        "a trial that carries a permission refusal",
        TRIAL,
        _by("assistant", "set_status", record="p3", to=TOP),
        Expect(REFUSED, NOT_PERMITTED),
    ),
    Beat(
        "a trial of an action that does not support plan mode",
        TRIAL,
        _by("coder", "record_edge", record="p3", edge="e0"),
        Expect(REFUSED, DECLARATION_UNMET),
    ),
    Beat(
        "merge in plan mode: a trial that applies nothing",
        TRIAL,
        _by("coder", "merge", record="p3"),
        Expect(TRIALLED, touched=("p3",)),
    ),
    Beat(
        "merge landed at once (not plan-mode by default), the optional remark absent",
        LAND,
        _by("coder", "merge", record="p3"),
        Expect(LANDED, after={"records": {"p3": {"text": "a stub (merged)"}}}),
    ),
    Beat(
        "merge with a person-only remark supplied by the assistant",
        LAND,
        _by("assistant", "merge", {REMARK_NAME: "looks fine"}, record="p3"),
        Expect(REFUSED, DECLARATION_UNMET, mentions=(REMARK_NAME,)),
    ),
    Beat(
        "merge with the optional remark supplied by the coder",
        LAND,
        _by("coder", "merge", {REMARK_NAME: "checked"}, record="p3"),
        Expect(LANDED, lands=(REMARK_NAME,)),
    ),
    Beat(
        "status change signature supplied by the assistant",
        LAND,
        _signed("assistant", "set_status", record="p3", to="draft"),
        Expect(REFUSED, MACHINE_DECIDES_PERSON),
    ),
    Beat(
        "top status on a page the guard refuses",
        LAND,
        _signed("coder", "set_status", record="p1", to=TOP),
        Expect(REFUSED, GUARD_FAILED),
    ),
    Beat(
        "top status without a signature",
        LAND,
        _by("coder", "set_status", record="p2", to=TOP),
        Expect(REFUSED, ATTACHMENT_MISSING, mentions=(SIGNATURE,)),
    ),
    Beat(
        "top status, signed",
        LAND,
        _signed("coder", "set_status", record="p2", to=TOP),
        Expect(LANDED, lands=(SIGNATURE,), after={"records": {"p2": {"status": TOP}}}),
    ),
    Beat(
        "merge on the `done` page: the exemption keeps the status",
        LAND,
        _by("coder", "merge", record="p2"),
        Expect(
            LANDED,
            after={"records": {"p2": {"status": TOP, "text": "a narrative (merged)"}}},
        ),
    ),
    Beat(
        "an edge on the page that is now `done`",
        LAND,
        _by("coder", "record_edge", record="p2", edge="e1"),
        Expect(REFUSED, NOT_ADMISSIBLE),
    ),
)

SHAPE = Shape(
    name="heavy",
    ontology=ONTOLOGY,
    operations={
        "set_stage": _set_stage,
        "set_status": _set_status,
        "record_edge": _record_edge,
        "merge": _merge,
        "overview": _overview,
    },
    seed=SEED,
    script=SCRIPT,
    guards={DONE_CHECK: done_check},
    intent={
        "set_stage": {
            "attachments": (SIGNATURE,),
            "lands": (SIGNATURE,),
            "person_only": (SIGNATURE,),
            "plan_default": False,
            "writes": (),
        },
        "set_status": {
            "attachments": (SIGNATURE,),
            "lands": (SIGNATURE,),
            "person_only": (SIGNATURE,),
            "plan_default": False,
            "writes": ("page",),
        },
        "merge": {
            "attachments": (REMARK_NAME,),
            "lands": (REMARK_NAME,),
            "person_only": (REMARK_NAME,),
            "plan_default": False,
            "plan_mode": True,
            "writes": ("page",),
        },
    },
)
