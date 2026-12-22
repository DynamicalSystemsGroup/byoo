"""SCAT's process instance: the process ontology of the lifecycle, built from `contracts/lifecycle.md`, and
SCAT's admissibility of actions, its status changes with the guard on the top status, and its roles and
permissions.

The data block of that file stays the one source of the stages, transitions and per-stage tools
(`guides.instance()`); this module only builds the base's frozen structures from it. The two decider roles
are the person roles the lifecycle names. The admissibility data is SCAT's own: the stage-by-action table is
the lifecycle's tools per stage, the four locks refuse a change of a `done` narrative's rows and statements,
merge and rename are exempt (they rewrite a `done` narrative's text and keep it `done`), and the reading
tools are always open. Setting the top status is a declared status change with the coder as its decider and
a guard, `DONE_CHECK`, that the pairing supplies (`ops/status.py` registers it: SCAT's existing done check); the
assistant is a machine role, and the two things it never does (set the top status, move a page out of it) are
permission rules the base enforces for the identity the MCP front-end binds.

The action declarations add what the base's step reads and SCAT's own runtime does not: a status change
requires a person's signature (an attestation attachment, PC-26, PC-32), and merge and rename support plan
mode, as a trial that is not applied (PC-30). Every action that writes also declares the record types it can
write (PC-13), the upper bound the step holds a trial to. None is plan-mode-by-default. The stage move is not a declared
action here (the stage tools are base mechanism, PC-7), so it declares no signature.

The ontology also states its name and version (PC-34; the version is that of the scat-tools package that
declares it) and its when-and-why attributes (PC-33), each answer citing the declarations of
this module that make it true, the tiers cited being those SCAT's pairing carries (`pairing.TIERS`).
"""

from functools import lru_cache
from importlib import metadata

from byoo.process import (
    ANY,
    Action,
    Admissibility,
    AdmissibilityEntry,
    Admission,
    Attachment,
    Attribute,
    Attribution,
    Citation,
    Direction,
    Effect,
    Exemption,
    GuardRegistry,
    PermissionRule,
    Permissions,
    PredicateKind,
    ProcessOntology,
    Refusal,
    Role,
    RoleKind,
    StatusChange,
    StatusGate,
    Transition,
)

from scat_tools import guides
from scat_tools.process.status import STATUS_SCHEME
from scat_tools.tbox import INDEX_TYPE, LINK_TYPE, TBOX
from scat_tools.vault import CONTRIBUTOR

UNKNOWN = "unknown"
"""The unrecorded stage: no stage is recorded in `lifecycle.toml` (contracts/lifecycle.md, section 3)."""

TOP = "done"
"""The status that locks a narrative's rows and statements."""

STAGE_TOOLS = ("which_stage", "set_stage")
"""The two stage tools: base mechanism (PC-7), offered in every stage and never gated."""

READING = (
    "overview",
    "find",
    "item",
    "narrative",
    "statements",
    "plot",
    "follow",
    "report_section",
)
"""The reading tools change nothing, so every stage offers them, and so does a vault with no stage recorded."""

ASSISTANT = "assistant"
"""The role the MCP front-end binds: a machine role that decides nothing."""

DONE_CHECK = "done-check"
"""The name of the guard on the top status: it runs SCAT's check of the page as if it were `done`."""

SET_STATUS = "set_status"
"""The action that changes a page's status."""

LOCKS = ("record_edge", "remove_edge", "record_statement", "remove_statement")
"""The four actions a `done` narrative refuses: they change its rows and its statements."""

REWRITES = ("merge", "rename")
"""The actions that rewrite a `done` narrative's links and keep it `done`: declared exemptions."""

_NODES = tuple(sorted(TBOX.layers))
_NARRATIVE = TBOX.table_type.slug
_REWRITTEN = (*_NODES, _NARRATIVE, LINK_TYPE)
"""The page types a rewrite of links reaches: the node pages and the narratives that link the node, and the
link pages that name it. A contributor page is never read or written by either action."""

WRITES = {
    "stub": (*_NODES, _NARRATIVE, CONTRIBUTOR),
    "stub_links": _NODES,
    "set_broader": _NODES,
    "link_page": (LINK_TYPE,),
    "index": (INDEX_TYPE,),
    "set_status": tuple(sorted(k for k, t in TBOX.page_types.items() if t.carries_status)),
    "record_edge": (*_NODES, _NARRATIVE),
    "remove_edge": (_NARRATIVE,),
    "record_statement": (*_NODES, _NARRATIVE),
    "remove_statement": (_NARRATIVE,),
    "merge": (*_REWRITTEN, INDEX_TYPE),
    "rename": _REWRITTEN,
}
"""The record types each writing action can change, add or remove (an upper bound, PC-13): a stub makes one
page of the type it is given; the two link makers make the node pages their rows and hops name, and a row or
statement lands in a narrative (record-edge also makes a missing narrative); a status change touches a page of a
type that carries a status; a grouping rewrites one node page; the link page and the index make their own
type; merge also makes sure the index files exist, which rename never does."""

SIGNATURE = Attachment(
    "signature", Attribution.REQUIRED, lands=True, person_only=True, attests=True
)
"""A person's signature on a move: an attestation, appended to X_P when the move lands."""

SIGNED = (SET_STATUS,)
"""The actions that require the signature: the status change."""

_STATUS_TOOL = SET_STATUS
_WRITING = (
    "stub",
    "stub_links",
    "set_broader",
    "link_page",
    "index",
    _STATUS_TOOL,
    *LOCKS,
    *REWRITES,
)


def _transition(t: dict) -> Transition:
    p = t["predicate"]
    kind = PredicateKind(p["kind"])
    return Transition(
        id=t["id"],
        from_=t["from"],
        to=ANY if t["to"] == "any" else t["to"],
        trigger=kind,
        decider=t["decides"],
        direction=Direction(t["dir"]),
        predicate=p["check"] if kind is PredicateKind.DETECT else p["says"],
    )


def _effect(tool: str) -> Effect:
    if tool == _STATUS_TOOL:
        return Effect.STATUS
    return Effect.RECORD if tool in _WRITING else Effect.READ


def _actions(inst: dict) -> tuple[Action, ...]:
    names = dict.fromkeys(t for s in inst["stages"].values() for t in s["tools"])
    names |= dict.fromkeys(READING)
    return tuple(
        Action(
            n,
            _effect(n),
            writes=WRITES.get(n, ()),
            attachments=(SIGNATURE,) if n in SIGNED else (),
            supports_trial=n in REWRITES,
        )
        for n in names
    )


def _admissibility(inst: dict) -> tuple[AdmissibilityEntry, ...]:
    table = tuple(
        AdmissibilityEntry(tool, stage=stage)
        for stage, spec in inst["stages"].items()
        for tool in spec["tools"]
    )
    locks = tuple(
        AdmissibilityEntry(
            a,
            status=TOP,
            admit=False,
            reason=f"a `{TOP}` narrative is the coder's to change, so `{a}` leaves it as it is",
        )
        for a in LOCKS
    )
    rewrites = tuple(
        AdmissibilityEntry(
            a,
            status=TOP,
            admit=False,
            reason=f"`{a}` rewrites the text of a `{TOP}` narrative, which a bare refusal by status would forbid",
        )
        for a in REWRITES
    )
    return table + locks + rewrites


STATUS_CHANGES = (
    StatusChange("reach-done", ANY, TOP, "coder", guard=DONE_CHECK),
    StatusChange("leave-done", TOP, ANY, "coder"),
    StatusChange("revise", ANY, ANY, ANY),
)
"""The status changes, most specific first: reaching the top status is guarded, leaving it is the coder's, and
any other change is open to every role."""

PERMISSIONS = (
    PermissionRule(
        ASSISTANT,
        SET_STATUS,
        allow=False,
        reason="this server never sets a page to `done`: that is the coder's act",
        remedy="the coder reads the narrative, then sets `status: done` in Obsidian",
        status=TOP,
    ),
    PermissionRule(
        ASSISTANT,
        SET_STATUS,
        allow=False,
        reason="this page is `done`, and this server never moves a page out of `done`: "
        "that is the coder's act",
        remedy="the coder sets `status: draft` in Obsidian to reopen it",
        from_status=TOP,
    ),
)
"""What the assistant never does, enforced by the base for the identity the MCP front-end binds."""


NAME = "SCAT lifecycle"
"""The process ontology's name (PC-34)."""

VERSION = metadata.version("scat-tools")
"""The process ontology's version (PC-34): the version of the scat-tools package that declares it."""


def _cite(kind: str, *names: str) -> Citation:
    return Citation(kind, names)


ATTRIBUTES = (
    Attribute(
        "who-acts",
        "Both. The person roles (the organiser and the coder) decide the stage moves; setting a page to "
        "done and moving it out of done are the coder's; any other status change is open to every role, "
        "the assistant, a machine role, included; the assistant never sets a page to done or moves one "
        "out of it.",
        (
            _cite("role", "organiser"),
            _cite("role", "coder"),
            _cite("role", ASSISTANT),
            _cite("status change", "reach-done"),
            _cite("status change", "leave-done"),
            _cite("status change", "revise"),
            _cite("permission rule", ASSISTANT, SET_STATUS),
        ),
    ),
    Attribute(
        "what-is-carried",
        "A status change carries a person's signature; reaching done passes the done check as its guard; "
        "a stage move by a person predicate is the say-so of its deciding role; an action on a done "
        "narrative's rows or statements is refused.",
        (
            _cite("attachment", SET_STATUS, SIGNATURE.name),
            _cite("status change", "reach-done"),
            _cite("transition", "L2"),
            _cite("admissibility entry", "record_edge"),
        ),
    ),
    Attribute(
        "how-deep",
        "A page reaches done only when SCAT's check of the page, run as if it were done, passes; moving "
        "from coding to synthesis is detected from every narrative being done with no error. Findings are "
        "graded error, which blocks, and warning, which only advises; no finding can be waived.",
        (
            _cite("status change", "reach-done"),
            _cite("transition", "L5"),
            _cite("tier", "error"),
            _cite("tier", "warning"),
        ),
    ),
    Attribute(
        "what-is-signed",
        "A status change: a person's signature, an attestation, lands with it. Leaving done is the coder's.",
        (
            _cite("attachment", SET_STATUS, SIGNATURE.name),
            _cite("status change", "leave-done"),
            _cite("role", "coder"),
        ),
    ),
)
"""The when-and-why attributes of SCAT's process (PC-33), each citing the declarations that make it true."""


def build(inst: dict) -> ProcessOntology:
    """SCAT's process ontology (stages, deciders, admissibility), from a parsed lifecycle instance."""
    deciders = sorted({t["decides"] for t in inst["transitions"]})
    return ProcessOntology(
        roles=(
            *(Role(name, RoleKind.PERSON) for name in deciders),
            Role(ASSISTANT, RoleKind.MACHINE),
        ),
        unrecorded=UNKNOWN,
        stages=tuple(inst["stages"]),
        transitions=tuple(_transition(t) for t in inst["transitions"]),
        actions=_actions(inst),
        admissibility=_admissibility(inst),
        exemptions=tuple(
            Exemption(a, TOP, f"`{a}` rewrites a `{TOP}` narrative's text and it stays `{TOP}`")
            for a in REWRITES
        ),
        always_admissible=frozenset(READING),
        status_schemes=(STATUS_SCHEME,),
        status_changes=STATUS_CHANGES,
        permissions=PERMISSIONS,
        attributes=ATTRIBUTES,
        name=NAME,
        version=VERSION,
    )


def ontology() -> ProcessOntology:
    """SCAT's process ontology, read afresh from the lifecycle instance."""
    return build(guides.instance())


@lru_cache(maxsize=1)
def admissibility() -> Admissibility:
    """The base's admissibility evaluator over SCAT's process ontology (PC-13 to PC-16)."""
    return Admissibility(ontology())


@lru_cache(maxsize=1)
def permissions() -> Permissions:
    """The base's permission check over SCAT's process ontology (PC-22)."""
    return Permissions(ontology())


def status_gate(guards: GuardRegistry | None = None) -> StatusGate:
    """The base's status-change gate over SCAT's process ontology, with the guards the caller supplies."""
    return StatusGate(ontology(), guards)


def refuses_status(action: str, status) -> bool:
    """Whether the base refuses `action` on a record in `status` (the four locks), the stage not asked."""
    return isinstance(admissibility().check(action, status=status), Refusal)


def keeps_status(action: str, status) -> bool:
    """Whether the base admits `action` on a record in `status` by a declared exemption: the text changes and
    the status is kept (merge and rename on a `done` narrative)."""
    got = admissibility().check(action, status=status)
    return isinstance(got, Admission) and got.status_kept
