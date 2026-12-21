"""The process half of the base: the structures a process ontology is declared in, and the state
port the engine reaches process state through. The stage engine, admissibility, the guard hook, status
changes and permissions; nothing here names a pairing."""

from byoo.process.admissibility import Admissibility, AdmissibilityCause, Admission
from byoo.process.assembly import AssemblyError, Rejection, assemble, check_process
from byoo.process.detect import Advice, DetectRegistry, Reader
from byoo.process.guard import Guard, GuardRegistry, GuardVerdict
from byoo.process.ontology import (
    Action,
    AdmissibilityEntry,
    Attribution,
    Direction,
    Effect,
    Enforcement,
    Exemption,
    PermissionRule,
    PredicateKind,
    ProcessOntology,
    Role,
    RoleKind,
    StatusChange,
    StatusScheme,
    Transition,
)
from byoo.process.permission import Permissions, Permitted
from byoo.process.port import InMemoryPort, StatePort
from byoo.process.refusal import Refusal, RefusalKind
from byoo.process.stage import ANY, MoveCause, Moved, ResolvedMove, StageEngine
from byoo.process.status import StatusAllowed, StatusGate

__all__ = [
    "ANY",
    "Action",
    "Admissibility",
    "AdmissibilityCause",
    "AdmissibilityEntry",
    "Admission",
    "Advice",
    "AssemblyError",
    "Attribution",
    "DetectRegistry",
    "Direction",
    "Effect",
    "Enforcement",
    "Exemption",
    "Guard",
    "GuardRegistry",
    "GuardVerdict",
    "InMemoryPort",
    "MoveCause",
    "Moved",
    "PermissionRule",
    "Permissions",
    "Permitted",
    "PredicateKind",
    "ProcessOntology",
    "Reader",
    "Refusal",
    "RefusalKind",
    "Rejection",
    "ResolvedMove",
    "Role",
    "RoleKind",
    "StageEngine",
    "StatePort",
    "StatusAllowed",
    "StatusChange",
    "StatusGate",
    "StatusScheme",
    "Transition",
    "assemble",
    "check_process",
]
