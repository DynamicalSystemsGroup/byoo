"""Check 3 of assembly: is a process ontology compatible with a domain ontology? (AX-15 to AX-20)

STUB: the declaration types are final; `check_pair` is built in the next commit.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from byoo.assembly.domain import DomainDeclaration
from byoo.assembly.reason import Reason
from byoo.assembly.tiers import TierDeclaration
from byoo.coupling import Coupling
from byoo.process import ProcessOntology

WHERE = "check 3, pair, "
QUESTIONS = ("findings-of-check", "findings-of-scope", "count-by-status", "finding-at-severity")


@dataclass(frozen=True)
class Ask:
    """One question a guard or reader puts to the domain side (PC-18, PC-19)."""

    question: str | None
    check: str | None = None
    status: str | None = None
    status_type: str | None = None


@dataclass(frozen=True)
class GuardDecl:
    """A guard (PC-17) or a reader (PC-11) and what it asks of the domain side."""

    name: str
    kind: str = "guard"
    asks: tuple[Ask, ...] = ()
    writes: bool = False


@dataclass(frozen=True)
class PairDeclaration:
    """What check 3 reads beside the two ontologies and the tiers."""

    state_fields: tuple[tuple[str, str], ...] = ()
    operations: frozenset[str] = frozenset()
    guards: tuple[GuardDecl, ...] = ()
    couplings: tuple[Coupling, ...] = ()
    derived: frozenset[str] = frozenset()
    written_by: Mapping[str, tuple[str, ...]] = field(default_factory=dict)


def check_pair(
    process: ProcessOntology,
    domain: DomainDeclaration,
    tiers: TierDeclaration,
    pair: PairDeclaration = PairDeclaration(),
) -> tuple[Reason, ...]:
    raise NotImplementedError
