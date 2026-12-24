"""The agentic entry as an installable bundle: what the name `agentic` stands for.

`BUNDLE` is plain data of the base's own types: the name, the process ontology (`process.ONTOLOGY`), the tiers
and waiver rule it carries (`process.TIERS`), its when-and-why attributes as the ontology states them, and the
versions of what it reads (this distribution, the base and the process). The entry is process-only: a pairing
gives it a domain ontology, the record types it writes and the operations of its writing actions, so the bundle
holds none of them. It imports nothing from a surface; the distribution declares it in the entry-point group
`byoo_surface.entries` under the name `agentic`.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from importlib.metadata import version

from byoo.assembly.tiers import TierDeclaration
from byoo.process import Attribute, ProcessOntology

from . import process


@dataclass(frozen=True)
class Bundle:
    """The parts of a process-only entry: each a base type or plain data."""

    name: str
    process: ProcessOntology
    tiers: TierDeclaration
    attributes: tuple[Attribute, ...]
    versions: Mapping[str, str]


BUNDLE = Bundle(
    name="agentic",
    process=process.ONTOLOGY,
    tiers=process.TIERS,
    attributes=process.ONTOLOGY.attributes,
    versions={
        "byoo-agentic": version("byoo-agentic"),
        "byoo": version("byoo"),
        "process": f"{process.NAME} {process.VERSION}",
    },
)
