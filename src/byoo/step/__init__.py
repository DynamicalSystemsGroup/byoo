"""The step: the base's run of one proposed action (MX-1 to MX-5, MX-9; WP5f G3, G4).

Resolve, admit (admissibility, the actor, permissions, a move's decider, the guard), trial, judge; then stop
with a trial that applies nothing (plan mode, PC-30), or land: make the trial copy the state whole or not at
all (PC-31), appending the attachments that land (X_P, PC-32; a signature, PC-26) and one trajectory record.
A result that introduces a hard finding is refused on behalf of the domain (DC-16). The step uses both
sides of the base, so it lives outside `byoo.process`, which imports nothing of the domain (R-16).

The trial port is IF-5's operations; `InMemoryTrialPort` is the reference implementation and
`RecordsTrialPort` keeps X_P and the trajectory in WP5d's records store. Nothing here names a pairing.
"""

from byoo.step.judge import (
    COMPLETENESS_RULE,
    CONSTRAINT,
    COUPLING_CONSTRAINT,
    DomainRefusalKind,
    Finding,
    Judge,
    Judgement,
    RegionJudge,
    StateSpaceRefusal,
    WholeJudge,
    introduced,
)
from byoo.step.records_port import STEP_KINDS, RecordsTrialPort
from byoo.step.scopes import SCOPES, ScopeDeclaration
from byoo.step.state import (
    InMemoryTrialPort,
    ProcessRecord,
    TrajectoryEntry,
    TrialCopy,
    TrialPort,
)
from byoo.step.step import (
    GuardSubject,
    Landing,
    MissingParam,
    NoSuchRecord,
    Operation,
    Request,
    Step,
    StepRefusalKind,
    Trial,
)

__all__ = [
    "COMPLETENESS_RULE",
    "CONSTRAINT",
    "COUPLING_CONSTRAINT",
    "SCOPES",
    "STEP_KINDS",
    "DomainRefusalKind",
    "Finding",
    "GuardSubject",
    "InMemoryTrialPort",
    "Judge",
    "Judgement",
    "Landing",
    "MissingParam",
    "NoSuchRecord",
    "Operation",
    "ProcessRecord",
    "RecordsTrialPort",
    "RegionJudge",
    "Request",
    "ScopeDeclaration",
    "StateSpaceRefusal",
    "Step",
    "StepRefusalKind",
    "TrajectoryEntry",
    "Trial",
    "TrialCopy",
    "TrialPort",
    "WholeJudge",
    "introduced",
]
