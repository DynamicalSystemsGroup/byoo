"""SCAT's process instance: the process ontology of the lifecycle, built from `contracts/lifecycle.md`, and
SCAT's admissibility of actions.

The data block of that file stays the one source of the stages, transitions and per-stage tools
(`guides.instance()`); this module only builds the base's frozen structures from it. The two decider roles
are the person roles the lifecycle names. The admissibility data is SCAT's own: the stage-by-action table is
the lifecycle's tools per stage, the four locks refuse a change of a `done` narrative's rows and statements,
merge and rename are exempt (they rewrite a `done` narrative's text and keep it `done`), and the reading
tools are always open.
"""

from functools import lru_cache

from byoo.process import (
    ANY,
    Action,
    Admissibility,
    AdmissibilityEntry,
    Admission,
    Direction,
    Effect,
    Exemption,
    PredicateKind,
    ProcessOntology,
    Refusal,
    Role,
    RoleKind,
    Transition,
)

from scat_tools import guides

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

LOCKS = ("record_edge", "remove_edge", "record_statement", "remove_statement")
"""The four actions a `done` narrative refuses: they change its rows and its statements."""

REWRITES = ("merge", "rename")
"""The actions that rewrite a `done` narrative's links and keep it `done`: declared exemptions."""

_STATUS_TOOL = "set_status"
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
    return tuple(Action(n, _effect(n)) for n in names)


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


def build(inst: dict) -> ProcessOntology:
    """SCAT's process ontology (stages, deciders, admissibility), from a parsed lifecycle instance."""
    deciders = sorted({t["decides"] for t in inst["transitions"]})
    return ProcessOntology(
        roles=tuple(Role(name, RoleKind.PERSON) for name in deciders),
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
    )


def ontology() -> ProcessOntology:
    """SCAT's process ontology, read afresh from the lifecycle instance."""
    return build(guides.instance())


@lru_cache(maxsize=1)
def admissibility() -> Admissibility:
    """The base's admissibility evaluator over SCAT's process ontology (PC-13 to PC-16)."""
    return Admissibility(ontology())


def refuses_status(action: str, status) -> bool:
    """Whether the base refuses `action` on a record in `status` (the four locks), the stage not asked."""
    return isinstance(admissibility().check(action, status=status), Refusal)


def keeps_status(action: str, status) -> bool:
    """Whether the base admits `action` on a record in `status` by a declared exemption: the text changes and
    the status is kept (merge and rename on a `done` narrative)."""
    got = admissibility().check(action, status=status)
    return isinstance(got, Admission) and got.status_kept
