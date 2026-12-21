"""The coupling half of the base: the declared laws that bind a status to a domain constraint, their
validation, and their evaluation, including under a hypothetical status. Nothing here names a pairing or
imports either factor: a status is read through the ordered set the caller hands in.

Elements held, by module: the declaration form (CC-2, CC-11), the evaluator (CC-1, CC-3, CC-4, CC-7, CC-8),
evaluation under a hypothetical status (PC-19, CC-5), the derived aggregate (CC-6) and the well-formedness of
a declaration (CC-9)."""

from byoo.coupling.aggregate import derive_status
from byoo.coupling.declaration import (
    DIRECTION,
    KINDS,
    Coupling,
    CouplingError,
    Facts,
    OwnConstraint,
    Reason,
    Rung,
    StatusSet,
    TierSet,
)
from byoo.coupling.evaluate import Evaluator, Finding, Graded
from byoo.coupling.hypothetical import HypotheticalRefused, evaluate_as_if, overlay
from byoo.coupling.validate import check, verify_couplings

__all__ = [
    "DIRECTION",
    "KINDS",
    "Coupling",
    "CouplingError",
    "Evaluator",
    "Facts",
    "Finding",
    "Graded",
    "HypotheticalRefused",
    "OwnConstraint",
    "Reason",
    "Rung",
    "StatusSet",
    "TierSet",
    "check",
    "derive_status",
    "evaluate_as_if",
    "overlay",
    "verify_couplings",
]
