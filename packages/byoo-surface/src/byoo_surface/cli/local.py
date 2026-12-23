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

With no binding file, the local form holds a default binding (`OPERATOR`): the actor (`--actor`, `BYOO_ACTOR`,
else the operating-system user) is bound on any instance in a person role of the pairing the instance runs under,
so a first user needs no file. A binding file given replaces it entirely. The hosted form never defaults an identity.

The binding file is JSON: `{"bindings": [{"instance", "subject", "actor", "role", "capabilities", "test"}]}`,
the last two optional (`capabilities` absent means the layer's defaults).

The product folder: `--export DIR` (`BYOO_SURFACE_EXPORT`); with none and a store root, the folder next to it
(`export.attach`); with neither, no product is built and `export` says so. The exporter is attached to the
surface built here, by the function the hosted form calls too.

The store: with no root, a store held in memory for this one process. With a root (`--store`), the store is
opened by a store opener, `open_store(root) -> Store`, given to `main`; a store adapter that opens a root (the
git store) is handed in there, and with none the git store opens it (`git_store_adapter`).
"""

from __future__ import annotations

import getpass
import json
import os
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from byoo_surface import forms
from byoo_surface.export import attach
from byoo_surface.layer import store as store_module
from byoo_surface.layer.identity import (
    ANY_BOUND,
    LOCAL,
    PERSON_BOUND,
    Binding,
    Bindings,
    Claim,
    LocalDefault,
)
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.refusals import BAD_ARGUMENTS, NOT_INSTALLED, RAISED, Stop, stop
from byoo_surface.layer.registry import Registry
from byoo_surface.layer.session import Surface
from byoo_surface.layer.store import Store
from byoo_surface.stores import git as git_store
from byoo_surface.stores import outside as outside_store
from byoo_surface.stores.git import GitStore

ACTOR_VARIABLE = "BYOO_ACTOR"
INSTANCE_VARIABLE = "BYOO_SURFACE_INSTANCE"
INSTALLED_VARIABLE = "BYOO_SURFACE_INSTALLED"
BINDINGS_VARIABLE = "BYOO_SURFACE_BINDINGS"
STORE_VARIABLE = "BYOO_SURFACE_STORE"
EXPORT_VARIABLE = attach.EXPORT_VARIABLE

StoreOpener = Callable[[str], Store]

OPERATOR = LocalDefault(ANY_BOUND | PERSON_BOUND | {outside_store.ADMIT_OUTSIDE})
"""The grant of the local default binding: the defaults of every bound identity and of a person role, and the
admission of an outside change, which no default grants (`layer.identity`): the one who runs the command
line is the operator (design 8.4)."""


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
    export: str | None = None
    """The product folder (`--export`, else `BYOO_SURFACE_EXPORT`); none: next to the store root, if any."""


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
        export=getattr(given, "export", None) or environ.get(EXPORT_VARIABLE),
        limits=tuple(
            (v, environ[v]) for v in store_module.SETTING_VARIABLES.values() if v in environ
        ),
    )


def claim(config: Settings) -> Claim | None:
    """The local claim of the actor given; None when no actor is given (the layer refuses it)."""
    return Claim(LOCAL, config.actor) if config.actor else None


def os_user() -> str | None:
    """The operating-system user's name, or None when the system gives none."""
    try:
        return getpass.getuser() or None
    except (OSError, KeyError, ImportError):
        return None


def default_claim(surface: Surface) -> Claim | None:
    """The claim of a call that names no actor, when the surface holds the local default binding: the
    operating-system user's. None otherwise (the layer refuses a call with no identity)."""
    user = os_user() if getattr(surface.bindings, "local_default", None) is not None else None
    return Claim(LOCAL, user) if user else None


def git_store_adapter(root: str) -> Store:
    """The store opener when none is given: the git store at `root`, the store the hosted form opens
    (`mcp.operator.surface`), with the root and each instance's repository under it made when first written.

    What cannot be opened is a refusal here, before any command runs: no `git` program, a root that is a file
    or lies under one, one this user cannot write, or a folder holding anything but this store's own entries
    (instance repositories, `.scratch`, a leftover `.new-*`)."""
    where = f"option --store {forms.shown(root, forms.NAME_SHOWN)}"
    try:
        git_store.program()
    except git_store.GitFailure as exc:
        raise stop(
            NOT_INSTALLED,
            f"the git program cannot be run: {forms.bounded(str(exc))}",
            where,
            "the `git` program on the path, which the store at a root needs",
        ) from None
    path = Path(root)
    required = "a folder, or a path where one can be made, that this user can write"
    try:
        held = next((p for p in (path, *path.parents) if p.exists()), None)
        if held is not None and not held.is_dir():
            raise stop(
                BAD_ARGUMENTS,
                "a store root that is a file" if held == path else "a store root under a file",
                where,
                required,
            )
        if held is not None and not os.access(held, os.W_OK | os.X_OK):
            raise stop(BAD_ARGUMENTS, "a store root that this user cannot write", where, required)
        foreign = sorted(e.name for e in path.iterdir() if not _own(e)) if held == path else []
    except (OSError, ValueError) as exc:
        raise stop(
            BAD_ARGUMENTS,
            f"a store root that cannot be read ({type(exc).__name__}: {forms.bounded(str(exc))})",
            where,
            required,
        ) from None
    if foreign:
        raise stop(
            BAD_ARGUMENTS,
            f"a folder that holds what is not this store's, such as {forms.shown(foreign[0], forms.NAME_SHOWN)}",
            where,
            "an empty or absent folder, or one this command line made as a store root",
        )
    return GitStore(root)


def _own(entry: Path) -> bool:
    """Whether `entry` of a store root is the store's own: an instance repository, its scratch folder, or a
    repository left half-made."""
    if entry.name == ".scratch" or entry.name.startswith(".new-"):
        return entry.is_dir()
    return entry.name.endswith(".git") and entry.name != ".git" and (entry / "HEAD").is_file()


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
    bindings = (
        read_bindings(config.bindings)
        if config.bindings is not None
        else Bindings((), local_default=OPERATOR)
    )
    surface = Surface(registry, store, bindings)
    attach.attach(
        surface,
        store=config.store,
        export=config.export,
        claim=claim(config) or default_claim(surface),
    )
    return surface
