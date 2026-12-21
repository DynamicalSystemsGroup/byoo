"""The domain side of the base: the domain ontology's loader, rules and conformance (WP5b)."""

from byoo.domain.conform import CONFORM, conform
from byoo.domain.loader import (
    REFERENCE,
    TEXT,
    VALUE_SET,
    Domain,
    EdgeTypeDecl,
    FieldDecl,
    RecordTypeDecl,
    load_domain,
)
from byoo.domain.registry import (
    BASE_EXCEPTIONS,
    KINDS,
    SENSES,
    DeclarationError,
    Finding,
    Record,
    Refusal,
    Registry,
    Rule,
    load_registry,
    parse_declarations,
    run,
)

__all__ = [
    "BASE_EXCEPTIONS",
    "CONFORM",
    "KINDS",
    "REFERENCE",
    "SENSES",
    "TEXT",
    "VALUE_SET",
    "DeclarationError",
    "Domain",
    "EdgeTypeDecl",
    "FieldDecl",
    "Finding",
    "Record",
    "RecordTypeDecl",
    "Refusal",
    "Registry",
    "Rule",
    "conform",
    "load_domain",
    "load_registry",
    "parse_declarations",
    "run",
]
