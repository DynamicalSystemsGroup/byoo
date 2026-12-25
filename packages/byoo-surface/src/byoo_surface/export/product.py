"""What a user is told of a product: where it is and what it holds (F-11's `product`, and `export`'s answer).

`Product` states the product folder (the one setting names, or the one next to the store root), the folder of
the instance's current product under it (`current`: a stable path, the pointer a build moves), the state
version the product states, the manifest as it is, and each file with its path, form, sha256 and size. When no
product was built yet, `built` is False and the folder is still stated, so the user knows where to look.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from byoo_surface.export import manifest

CURRENT = "current"
MANIFEST_FORM = "application/json"


@dataclass(frozen=True)
class ProductFile:
    """One file of the current product: its name, its path (through `current`), its form (media type), the
    sha256 the manifest states for it (None for the manifest itself) and its size in bytes."""

    name: str
    path: str
    form: str
    sha256: str | None
    size: int


@dataclass(frozen=True)
class Product:
    """The current product of one instance: the folder, the files and the manifest, or that none is built."""

    instance: str
    folder: str
    built: bool
    rebuilt: bool = False
    current: str | None = None
    version: str | None = None
    files: tuple[ProductFile, ...] = ()
    manifest: Any = None


def read(instance: str, root: Path, home: Path, *, rebuilt: bool = False) -> Product:
    """The product of `instance` as `home/current` holds it; the files are read from the folder, as they are."""
    folder = os.path.abspath(root)
    pointer = home / CURRENT
    if not pointer.exists():
        return Product(instance, folder, False, rebuilt)
    stated = json.loads((pointer / manifest.NAME).read_text())
    files = [
        ProductFile(
            o["name"],
            str(pointer / o["name"]),
            o["form"],
            o["sha256"],
            (pointer / o["name"]).stat().st_size,
        )
        for o in stated["outputs"]
    ]
    files.append(
        ProductFile(
            manifest.NAME,
            str(pointer / manifest.NAME),
            MANIFEST_FORM,
            None,
            (pointer / manifest.NAME).stat().st_size,
        )
    )
    return Product(
        instance, folder, True, rebuilt, str(pointer), str(stated["version"]), tuple(files), stated
    )
