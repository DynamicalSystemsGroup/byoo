"""The glossary entry as an installable bundle: what the name `glossary` stands for.

`BUNDLE` is plain data of the base's own types: the name, the domain declaration (`domain.declaration()`), the
loaded domain and the rule registry the base's loaders read from the entry, and the versions of what it reads
(this distribution, the base and the domain). The entry is domain-only: a pairing gives it a process ontology,
its tiers and the map of the glossary's tiers to them, so the bundle holds none of them. It imports nothing from
a surface; the distribution declares it in the entry-point group `byoo_surface.entries` under the name
`glossary`.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from importlib.metadata import version

from byoo.assembly.domain import DomainDeclaration
from byoo.domain import Domain, Registry

from . import domain


@dataclass(frozen=True)
class Bundle:
    """The parts of a domain-only entry: each a base type or plain data."""

    name: str
    domain: DomainDeclaration
    loaded: Domain
    registry: Registry
    versions: Mapping[str, str]


BUNDLE = Bundle(
    name="glossary",
    domain=domain.declaration(),
    loaded=domain.DOMAIN,
    registry=domain.REGISTRY,
    versions={
        "byoo-glossary": version("byoo-glossary"),
        "byoo": version("byoo"),
        "domain": f"{domain.NAME} {domain.VERSION}",
    },
)
