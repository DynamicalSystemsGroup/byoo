"""Attaching the exporter to a surface: the one function both forms call, and where the product goes.

The product folder is the setting `--export DIR` (`BYOO_SURFACE_EXPORT`). With none given and a store root
given (`--store DIR`), it is the folder next to the store root, named after it with `-products` added
(`/data/store` gives `/data/store-products`): beside the store and never inside it, because the store's opener
refuses a root that holds anything that is not its own, and a product folder that moves and is copied with the
store keeps the two together. With neither (a store held in memory), no product is built, and `export` and
`product` say so.

`attach(surface, store=..., export=...)` checks the folder before anything runs and attaches an exporter
whose after-write observer builds the product after every landing; it answers None when no folder is set. The
folder is made at the first build, not here. A folder that cannot be used is a refusal naming it: a file, a
path under a file, one this user cannot write, the store root itself or a path inside it.

The exporter's claim: a build the observer makes, and one `export` asks for, reads the instance through the
session of the call that asked, so no identity is held for it; `claim` is only for `Exporter.build(instance)`
called on the exporter itself (the local form passes the operator's own actor).
"""

from __future__ import annotations

import os
from pathlib import Path

from byoo_surface import forms
from byoo_surface.export.build import Exporter
from byoo_surface.layer.identity import Claim
from byoo_surface.layer.refusals import BAD_ARGUMENTS, stop
from byoo_surface.layer.session import Surface

EXPORT_VARIABLE = "BYOO_SURFACE_EXPORT"
SUFFIX = "-products"


def folder(store: str | None, export: str | None) -> Path | None:
    """The product folder: `export` when given, else next to `store`, else None (no product is built)."""
    if export:
        return Path(os.path.abspath(export))
    if store:
        root = Path(os.path.abspath(store))
        return root.with_name(root.name + SUFFIX) if root.name else None
    return None


def check(path: Path, store: str | None, given: bool) -> None:
    """Refuse a product folder that cannot be used; nothing is made."""
    where = f"the product folder {forms.shown(str(path), forms.NAME_SHOWN)} " + (
        "(option --export)" if given else "(next to the store root: set option --export to move it)"
    )
    required = "a folder, or a path where one can be made, that this user can write, outside the store root"
    try:
        held = next((p for p in (path, *path.parents) if p.exists()), None)
        if held is not None and not held.is_dir():
            what = (
                "a product folder that is a file"
                if held == path
                else "a product folder under a file"
            )
            raise stop(BAD_ARGUMENTS, what, where, required)
        if held is not None and not os.access(held, os.W_OK | os.X_OK):
            raise stop(
                BAD_ARGUMENTS, "a product folder that this user cannot write", where, required
            )
        if store:
            root = Path(store).resolve()
            if root in (path.resolve(), *path.resolve().parents):
                what = "a product folder that is the store root or inside it"
                raise stop(BAD_ARGUMENTS, what, where, required)
    except (OSError, ValueError) as exc:
        raise stop(
            BAD_ARGUMENTS,
            f"a product folder that cannot be read ({type(exc).__name__}: {forms.bounded(str(exc))})",
            where,
            required,
        ) from None


def attach(
    surface: Surface, *, store: str | None, export: str | None, claim: Claim | None = None
) -> Exporter | None:
    """Attach an exporter to `surface` for the product folder the settings give; None when they give none."""
    path = folder(store, export)
    if path is None:
        return None
    check(path, store, bool(export))
    exporter = Exporter(surface, claim, path)
    exporter.attach(surface)
    return exporter
