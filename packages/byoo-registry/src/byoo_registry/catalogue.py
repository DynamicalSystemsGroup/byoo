"""The registry's reader: the catalogue of entries and pairings, read from Turtle descriptors with rdflib.

The catalogue is data (TS-B1 = C): one Turtle descriptor per entry or pairing version, a DCAT 3 dataset, in the
folder `descriptors/` beside this module (or any folder given). A descriptor states, in DCAT's and Dublin Core's
terms and the few of this registry's own (`REG`):

- which list it is on: `reg:ProcessEntry`, `reg:DomainEntry` or `reg:Pairing` (OD-A0-3: pairings are the third);
- its name (`dct:identifier`), its version (`dcat:version`, the version its declaration states), its title and
  when and why to pick it (`dct:title`, `dct:description`) and the distribution that ships it (`reg:distribution`);
- where its declaration is, as `module:attribute` (`reg:declaration`, and `reg:tiers` for a process entry's
  tiers), an attribute being a dotted path;
- a process entry's when-and-why attributes, each a key and its answer (`reg:attribute`, PC-33); a domain
  entry's record types (`reg:recordType`);
- a pairing's two entries (`reg:process`, `reg:domain`) and the name an operating surface installs it by
  (`reg:installs`).

`read(folder)` reads every descriptor of a folder and imports nothing: an entry is listed, found and its
attributes read without being operated. A new entry is a new descriptor; no code changes. `declared(ref)` is
the one place that imports, to reach the declaration a descriptor names; `tried(...)` is the pairing of a
process entry and a domain entry as the matrix tries it (mission G6): the pairing listed for the two, or else the
default construction, which declares nothing beside the two entries but one operation per action that changes
the state and the readers the process names (no name map, no coupling, no guard), so that a refusal names what
the two entries themselves do not share (WP6b-2 default 6).
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from pathlib import Path

from rdflib import Graph, Namespace
from rdflib.namespace import DCTERMS

from byoo.assembly import Pairing
from byoo.assembly.pair import PairDeclaration
from byoo.process import Effect, PredicateKind

HERE = Path(__file__).resolve().parent / "descriptors"
DCAT = Namespace("http://www.w3.org/ns/dcat#")  # DCAT 3 (rdflib's own namespace has no `version`)
REG = Namespace("https://w3id.org/byoo/registry#")
LISTS = {"process": REG.ProcessEntry, "domain": REG.DomainEntry, "pairing": REG.Pairing}


@dataclass(frozen=True)
class Entry:
    """One descriptor: an entry or a pairing at one version, as the catalogue states it."""

    kind: str
    name: str
    version: str
    title: str
    description: str
    distribution: str
    declaration: str
    tiers: str | None = None
    attributes: tuple[tuple[str, str], ...] = ()
    record_types: tuple[str, ...] = ()
    process: tuple[str, str] | None = None
    domain: tuple[str, str] | None = None
    installs: str | None = None


@dataclass(frozen=True)
class Catalogue:
    """The three lists, each in the order of its names and versions."""

    entries: tuple[Entry, ...]

    def listed(self, kind: str) -> tuple[Entry, ...]:
        return tuple(e for e in self.entries if e.kind == kind)

    def find(self, kind: str, name: str, version: str | None = None) -> Entry:
        return Entry(kind, "", "", "", "", "", "")  # red: a stub

    def pairing_of(self, process: Entry, domain: Entry) -> Entry | None:
        return None  # red: a stub


def _one(g: Graph, s, p) -> str | None:
    value = g.value(s, p)
    return None if value is None else str(value)


def _ref(g: Graph, node) -> tuple[str, str] | None:
    if node is None:
        return None
    return str(g.value(node, DCTERMS.identifier)), str(g.value(node, DCAT.version))


def read(folder: Path = HERE) -> Catalogue:
    """The catalogue of every `*.ttl` descriptor under `folder`."""
    return Catalogue(())  # red: a stub


def declared(reference: str):
    """The object a `module:attribute` reference names, the attribute a dotted path (this imports the module)."""
    module, _, path = reference.partition(":")
    found = importlib.import_module(module)
    for part in path.split("."):
        found = getattr(found, part)
    return found


def tried(catalogue: Catalogue, process: Entry, domain: Entry) -> tuple[Pairing, Entry | None]:
    """The pairing of `process` and `domain` the matrix tries, with the listed pairing it is (None for the
    default construction)."""
    listed = catalogue.pairing_of(process, domain)
    if listed is not None:
        return declared(listed.declaration), listed
    onto = declared(process.declaration)
    changing = frozenset(
        a.name for a in onto.actions if a.effect not in (Effect.READ, Effect.PROCESS_RECORD)
    )
    readers = sorted({t.predicate for t in onto.transitions if t.trigger == PredicateKind.DETECT})
    pair = PairDeclaration(operations=changing)
    return Pairing(onto, declared(domain.declaration), declared(process.tiers), pair, readers), None
