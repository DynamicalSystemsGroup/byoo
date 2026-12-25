"""Fixtures shared by the surface's tests; not a test module.

Three installed pairings, `crates`, `scat` and `ant`, each written in `entries_kit` as an entry exports it (a
bundle of the base's own types) and installed here through the surface's adapter
(`byoo_surface.layer.bundle.installed_of`); `entries_kit` describes them, and its names are re-exported here.

Identities: two persons (`ana`, `bo`) and one agent (`bot`) per instance, each with a client of its own; `bot`
is also bound as a test identity on the `-test` instances.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path

from byoo_surface.layer.bundle import installed_of
from byoo_surface.layer.identity import Binding, Bindings, Claim
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.registry import Installed, Registry
from byoo_surface.layer.session import Surface
from entries_kit import *
from entries_kit import ant_bundle, crates_bundle, scat_bundle

from byoo.step import InMemoryTrialPort, ProcessRecord, Step, TrialCopy

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "packages" / "byoo-surface"

T0 = datetime(2026, 12, 21, 12, 0, 0, tzinfo=UTC)


def clock() -> datetime:
    return T0


# ---- the entries, installed through the adapter ------------------------------------------------------


def _installed(bundle) -> Installed:
    got = installed_of(bundle)
    assert isinstance(got, Installed), got
    return got


def crates_installed(**changes) -> Installed:
    return dataclasses.replace(_installed(crates_bundle()), **changes)


CRATES = crates_installed()
"""The synthetic pairing as an operator reference names it (`surface_kit:CRATES`)."""


def scat_installed() -> Installed:
    return _installed(scat_bundle())


def ant_installed() -> Installed:
    return _installed(ant_bundle())


# ---- identities and surfaces ------------------------------------------------------------------------

ISSUER = "https://issuer.example.test"
ANA = Claim(ISSUER, "ana", "ana-client")
BO = Claim(ISSUER, "bo", "bo-client")
BOT = Claim(ISSUER, "bot", "bot-client")
BOT_MARKED = Claim(ISSUER, "bot", "bot-client", marked=True)

ROLES = {
    "crates": ("keeper", "keeper", "robot"),
    "scat": ("coder", "organiser", "assistant"),
    "ant": ("ethnographer", "ethnographer", "scribe"),
}


def bindings_for(kind: str, instance: str, *, test: bool = False, **capabilities) -> list[Binding]:
    """Two persons and one agent bound on `instance`, in the roles of pairing `kind`."""
    ana, bo, bot = ROLES[kind]
    out = []
    for claim, role in ((ANA, ana), (BO, bo), (BOT, bot)):
        out.append(
            Binding(
                instance,
                claim.issuer,
                claim.subject,
                actor=claim.subject.capitalize(),
                role=role,
                clients=frozenset({claim.client}),
                capabilities=capabilities.get(claim.subject),
                test=test and claim.subject == "bot",
            )
        )
    return out


def surface(*installed: Installed, bindings: Iterable[Binding] = (), store=None) -> Surface:
    return Surface(
        Registry(installed),
        store if store is not None else MemoryStore(),
        Bindings(bindings),
        clock=clock,
    )


def kind_installed(kind: str) -> Installed:
    return {"crates": crates_installed, "scat": scat_installed, "ant": ant_installed}[kind]()


SEED = {"crates": "two", "scat": "small", "ant": "hotel-keys"}


def started(kind: str, instance: str | None = None, **kw):
    """A surface with pairing `kind` installed and one instance started from its seed by `ana`."""
    from byoo_surface.layer import operations

    instance = instance or f"{kind}-1"
    s = surface(kind_installed(kind), bindings=bindings_for(kind, instance, **kw))
    got = operations.start(s.session(ANA, instance), kind, "the first state", SEED[kind])
    assert type(got).__name__ == "Admitted", got
    return s, instance


def direct_step(installed: Installed, copy: TrialCopy, version: str | None = None) -> Step:
    """The base's step called directly on a port holding `copy` (whose version is `version` when given)."""
    from byoo.assembly import ConcreteTool

    class Pinned(InMemoryTrialPort):
        def version(self) -> str:
            return version if version is not None else super().version()

    port = Pinned(copy.stage, json.loads(json.dumps(copy.records)))
    return ConcreteTool(installed.pairing).step(
        port,
        installed.operations,
        guards=installed.guards,
        enforce_deciders=installed.enforce_deciders,
        judge=installed.judge,
        clock=clock,
    )


def as_held(records: Iterable[ProcessRecord]) -> tuple[ProcessRecord, ...]:
    """Process records as the store holds them: the trajectory answer's, without the `entry` each names."""
    names = [f.name for f in dataclasses.fields(ProcessRecord)]
    return tuple(ProcessRecord(**{n: getattr(r, n) for n in names}) for r in records)


def package_digest() -> str:
    """A digest of every file of the surface's package."""
    h = hashlib.sha256()
    for p in sorted(PACKAGE.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            h.update(str(p.relative_to(PACKAGE)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()
