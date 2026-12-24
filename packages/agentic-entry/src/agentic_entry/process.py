"""byoo's agentic process, declared in the base's process contract (to be declared)."""

from __future__ import annotations

from byoo.assembly.tiers import TierDeclaration
from byoo.process import ProcessOntology

CHIEF_ENGINEER, ACE, PM = "chief-engineer", "ace", "pm"
JUSTIFICATION, LOG_ENTRY, ACCEPTANCE = "justification", "log-entry", "acceptance"
ACCEPTED = "accepted"
CHANGING: tuple[str, ...] = ()
LOCKED: tuple[str, ...] = ()


def ontology(written: tuple[str, ...] = ()) -> ProcessOntology:
    return ProcessOntology()


ONTOLOGY = ontology()
TIERS = TierDeclaration()
