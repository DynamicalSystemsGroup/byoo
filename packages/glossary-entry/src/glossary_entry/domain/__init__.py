"""The glossary entry's domain: an empty skeleton (the red commit of WP6b-2 B2; the green commit fills it)."""

from __future__ import annotations

from pathlib import Path

from rdflib import Graph, Namespace

from byoo.assembly.domain import DomainDeclaration
from byoo.domain import Domain, Registry

HERE = Path(__file__).resolve().parent
TTL = HERE / "glossary.ttl"
RULES = HERE / "rules.ini"
PUBLISHED_ONTOLOGY = HERE.parent / "published" / "ontology.ttl"
PUBLISHED_SHAPES = HERE.parent / "published" / "shapes.ttl"
GLOSSARYS = Namespace("https://example.org/glossary/shape#")
KCS = Namespace("https://w3id.org/kc/shape#")
TIERS: tuple[str, ...] = ()
IDENTITY = ""
SHAPE_RULES: dict = {}
MAPPED: dict = {}
CODE_HELD: dict = {}
CHECKS: dict = {}
CLASS_OF: dict = {}
FIELD_PREDICATES: dict = {}
NAME = VERSION = ""
DOMAIN = Domain({}, {})
REGISTRY = Registry({}, {})
ONTOLOGY = Graph()
SHAPES = Graph()


def declaration() -> DomainDeclaration:
    return DomainDeclaration()


def records(graph: Graph) -> tuple:
    return ()


def findings(graph: Graph, **replaced) -> tuple:
    return ()
