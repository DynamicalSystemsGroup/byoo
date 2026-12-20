"""SCAT's stage instance: the process ontology of the lifecycle, built from `contracts/lifecycle.md`.

The data block of that file stays the one source of the stages and transitions (`guides.instance()`); this
module only builds the base's frozen structures from it. The two decider roles are the person roles the
lifecycle names.
"""

from byoo.process import (
    ANY,
    Direction,
    PredicateKind,
    ProcessOntology,
    Role,
    RoleKind,
    Transition,
)

from scat_tools import guides

UNKNOWN = "unknown"
"""The unrecorded stage: no stage is recorded in `lifecycle.toml` (contracts/lifecycle.md, section 3)."""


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


def build(inst: dict) -> ProcessOntology:
    """The stage half of SCAT's process ontology, from a parsed lifecycle instance."""
    deciders = sorted({t["decides"] for t in inst["transitions"]})
    return ProcessOntology(
        roles=tuple(Role(name, RoleKind.PERSON) for name in deciders),
        unrecorded=UNKNOWN,
        stages=tuple(inst["stages"]),
        transitions=tuple(_transition(t) for t in inst["transitions"]),
    )


def ontology() -> ProcessOntology:
    """SCAT's process ontology, read afresh from the lifecycle instance."""
    return build(guides.instance())
