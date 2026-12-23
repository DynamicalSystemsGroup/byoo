"""ANT's entry as an installable bundle: what an operator installs by the name `ant`.

`BUNDLE` is plain data of the base's own types and this entry's functions: the name, the pairing
(`pairing.PAIRING`), the operations of its writing actions, the judge of the worked cases, the versions of what
it reads (this distribution, the base, the light process and the domain ontology), the worked case `hotel-keys`
as the seed an instance may start from, the four when-and-why attributes as the entry states them
(`attributes.ATTRIBUTES`) and the form the entry keeps its records in (`cases.FORM`: RDF Turtle, files placed by
scope). An operating surface reads its parts structurally, so this module imports nothing from a surface; the
distribution declares it in the entry-point group `byoo_surface.entries` under the name `ant`.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from importlib.metadata import version
from typing import Any

from byoo.assembly import Pairing
from byoo.step import Judge, Operation, TrialCopy

from . import attributes, cases, domain, pairing
from .operations import OPERATIONS


@dataclass(frozen=True)
class Bundle:
    """The parts of an entry an operating surface installs; each is a base type, plain data or a function."""

    name: str
    pairing: Pairing
    operations: Mapping[str, Operation]
    judge: Judge
    versions: Mapping[str, str]
    seeds: Mapping[str, Callable[[], TrialCopy]] = field(default_factory=dict)
    attributes: Any = None
    form: Any = None


BUNDLE = Bundle(
    name="ant",
    pairing=pairing.PAIRING,
    operations=OPERATIONS,
    judge=cases.judge(),
    versions={
        "byoo-ant": version("byoo-ant"),
        "byoo": version("byoo"),
        "process": "ant light process",
        "domain": f"{domain.NAME} {domain.VERSION}",
    },
    seeds={"hotel-keys": lambda: TrialCopy("", cases.read_case("hotel-keys"))},
    attributes=attributes.ATTRIBUTES,
    form=cases.FORM,
)
