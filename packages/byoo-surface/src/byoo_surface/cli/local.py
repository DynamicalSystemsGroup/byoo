"""Local mode: the settings of one invocation, the operator's binding file, and the store opener.

Each setting comes from its option, then from the environment: the instance, the actor (`BYOO_ACTOR`, as the
records command reads it), the installed pairings (each the name of an installed entry or a `module:attribute` reference, comma-separated in the
environment), the binding file and the store root, and the store's read limits (`BYOO_SURFACE_FILE_BYTES`, `BYOO_SURFACE_EXPANDED_VALUES`, given
to a store opened at a root; see `layer.store.limits_from`).

The actor is a claim of the issuer `local` whose subject is the name given; the binding file binds that
subject on an instance to the actor recorded and the role. In local mode the caller is the operator: whoever
runs the command line writes or chooses the binding file (design 8.4). The command
line never names a role and never binds a claim itself: the layer does, and refuses a call with no identity
or one with no binding. Locally nothing stops one user typing another's name, so this form is a single
user's (design 8.4).

The binding file is JSON: `{"bindings": [{"instance", "subject", "actor", "role", "capabilities", "test"}]}`,
the last two optional (`capabilities` absent means the layer's defaults).

The store: with no root, a store held in memory for this one process. With a root (`--store`), the store is
opened by a store opener, `open_store(root) -> Store`, given to `main`; a store adapter that opens a root (the
git store) is handed in there, and with none a root is a surface error.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from byoo_surface import forms
from byoo_surface.layer import store as store_module
from byoo_surface.layer.identity import LOCAL, Binding, Bindings, Claim
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.refusals import BAD_ARGUMENTS, NOT_INSTALLED, RAISED, Stop, stop
from byoo_surface.layer.registry import Registry
from byoo_surface.layer.session import Surface
from byoo_surface.layer.store import Store

ACTOR_VARIABLE = "BYOO_ACTOR"
INSTANCE_VARIABLE = "BYOO_SURFACE_INSTANCE"
INSTALLED_VARIABLE = "BYOO_SURFACE_INSTALLED"
BINDINGS_VARIABLE = "BYOO_SURFACE_BINDINGS"
STORE_VARIABLE = "BYOO_SURFACE_STORE"

StoreOpener = Callable[[str], Store]


@dataclass(frozen=True)
class Settings:
    """One invocation's settings, each from its option or else the environment."""

    instance: str | None
    actor: str | None
    pairing: str | None
    installed: tuple[str, ...]
    bindings: str | None
    store: str | None
    service: str | None
    limits: tuple[tuple[str, str], ...] = ()
    """The store-setting variables set (`layer.store.SETTING_VARIABLES`), as given: checked when the store opens."""


def settings(given: Any, environ: Mapping[str, str]) -> Settings:
    """The settings from the parsed options `given`, then from `environ`."""
    installed = given.installed or [
        r.strip() for r in environ.get(INSTALLED_VARIABLE, "").split(",") if r.strip()
    ]
    return Settings(
        instance=given.instance or environ.get(INSTANCE_VARIABLE),
        actor=given.actor or environ.get(ACTOR_VARIABLE) or None,
        pairing=given.pairing,
        installed=tuple(installed),
        bindings=given.bindings or environ.get(BINDINGS_VARIABLE),
        store=given.store or environ.get(STORE_VARIABLE),
        service=given.service,
        limits=tuple(
            (v, environ[v]) for v in store_module.SETTING_VARIABLES.values() if v in environ
        ),
    )


def claim(config: Settings) -> Claim | None:
    """The local claim of the actor given; None when no actor is given (the layer refuses it)."""
    return Claim(LOCAL, config.actor) if config.actor else None


def no_store_adapter(root: str) -> Store:
    """The store opener when none is given: a root cannot be opened."""
    raise stop(
        BAD_ARGUMENTS,
        f"a store root {forms.shown(root, forms.NAME_SHOWN)}, and no store adapter that opens a root in this command line",
        "option --store",
        "a store opener given to the command line, or no store root (a store in memory, one process)",
    )


def read_bindings(path: str | None) -> Bindings:
    """The operator's binding file at `path` (no bindings when none is given)."""
    if path is None:
        return Bindings(())
    where = f"binding file {forms.shown(path, forms.NAME_SHOWN)}"
    try:
        rows = json.loads(Path(path).read_text())["bindings"]
        return Bindings(
            Binding(
                row["instance"],
                LOCAL,
                row["subject"],
                actor=row["actor"],
                role=row["role"],
                capabilities=(
                    None if row.get("capabilities") is None else frozenset(row["capabilities"])
                ),
                test=bool(row.get("test", False)),
            )
            for row in rows
        )
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise stop(
            BAD_ARGUMENTS,
            f"{type(exc).__name__}: {forms.bounded(str(exc))}",
            where,
            'a JSON file `{"bindings": [{"instance", "subject", "actor", "role"}, ...]}`',
        ) from None


def read_registry(references: tuple[str, ...]) -> Registry:
    """The registry of the installed pairings the references name (an installed entry's name, or `module:attribute`)."""
    try:
        return Registry.load(references)
    except Exception as exc:  # noqa: BLE001 (an installed module may raise anything on import)
        raise stop(
            NOT_INSTALLED,
            f"{type(exc).__name__}: {forms.bounded(str(exc))}",
            "the installed-pairing references",
            "the names of installed entries or `module:attribute` references, each naming an installed pairing",
        ) from None


def build(config: Settings, open_store: StoreOpener) -> Surface:
    """The surface of a local invocation: its registry, its store and the operator's binding."""
    registry = read_registry(config.installed)
    limits = store_module.limits_from(dict(config.limits))
    if config.store is None:
        store: Store = MemoryStore()
    else:
        root = config.store
        try:
            store = open_store(root)
        except Stop:
            raise
        except Exception as exc:  # noqa: BLE001 (reported whole as a surface error, never a traceback)
            raise stop(
                RAISED,
                f"{type(exc).__name__}: {forms.bounded(str(exc))}",
                f"the store opener, root {forms.shown(root, forms.NAME_SHOWN)}",
                "a store root the store opener can open",
                detail=type(exc).__name__,
            ) from None
        store_module.apply_limits(
            store, limits, f"the store opened at root {forms.shown(root, forms.NAME_SHOWN)}"
        )
    return Surface(registry, store, read_bindings(config.bindings))
