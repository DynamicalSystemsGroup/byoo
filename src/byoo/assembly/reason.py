"""The rejection reason of assembly: what was found, where, and what is required (PC-25 form).

One value for every check. A reason carries its code (an `RR-n` of `docs/contracts/assembly-checks.md`),
the offending declaration, the place (the check, the ontology and the id or name of the declaration) and
the condition it had to meet. A check reports every reason it finds, so a run yields a tuple of them.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Reason:
    """One reason an assembly is refused."""

    id: str  # the RR id
    found: str  # the offending declaration, quoted
    where: str  # the check, the ontology and the declaration's id or name
    required: str  # the condition the declaration must meet

    def __str__(self) -> str:
        return f"{self.id}: found {self.found}; at {self.where}; required {self.required}."


class AssemblyRefused(ValueError):
    """Assembly refused a declaration; `reasons` holds every reason found."""

    def __init__(self, reasons: tuple[Reason, ...]):
        self.reasons = reasons
        super().__init__("\n".join(str(r) for r in reasons))
