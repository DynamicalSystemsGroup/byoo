"""The domain side of the base: the domain ontology's loader, rules and conformance (WP5b)."""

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

__all__ = [
    "REFERENCE",
    "TEXT",
    "VALUE_SET",
    "Domain",
    "EdgeTypeDecl",
    "FieldDecl",
    "RecordTypeDecl",
    "load_domain",
]
