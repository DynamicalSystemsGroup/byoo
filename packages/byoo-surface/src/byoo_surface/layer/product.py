"""The product of an instance, asked for (F-11): `export` and `product`.

The product is built by the exporter (`export/`), which an operator's service attaches to its surface
(`Exporter.attach`, once, by `export.attach.attach`, the same call in the local and the hosted form). The
layer knows it only as `surface.products`, an object with `export(session)` and `product(session)`, so the
layer imports nothing of the export package. With none attached (no product folder is set) both operations
answer `surface:not-installed`, naming the settings that give one.

- `export` builds the product of the instance now, as the session's identity reads it, and answers the
  product (`export.product.Product`); a build that did not finish is a surface error and the previous
  product stands.
- `product` answers the current product: the folder it is kept in, its files and its manifest; or, when none
  was built yet, that none was, with the folder.

Neither changes the instance's state; `export` rewrites the product folder. A landing that moves the version
is followed by a build before it returns (the exporter's after-write observer), so `product` after a landing
states the version landed.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from byoo_surface import forms
from byoo_surface.layer.catalogue import GENERIC, Spec
from byoo_surface.layer.refusals import NOT_INSTALLED, answers, stop
from byoo_surface.layer.session import Session

SETTINGS = (
    "a product folder: option --export DIR (BYOO_SURFACE_EXPORT), or a store root (option --store DIR, "
    "BYOO_SURFACE_STORE), which gives the folder next to it"
)


def _products(session: Session) -> Any:
    got = getattr(session.surface, "products", None)
    if got is None:
        raise stop(
            NOT_INSTALLED,
            "no product folder is set, so no product is built",
            f"instance {forms.shown(session.instance, forms.NAME_SHOWN)}",
            SETTINGS,
        )
    return got


@answers
def export(session: Session) -> Any:
    """Build the product of the instance now and answer it (see the module note)."""
    return _products(session).export(session)


@answers
def product(session: Session) -> Any:
    """The instance's current product (see the module note)."""
    return _products(session).product(session)


SPECS = (
    Spec(
        GENERIC + "export",
        "Build the product of this instance now, from its state at this moment, into the product folder: "
        "the records and provenance as Turtle (product.ttl), the same for a reader (product.md) and the "
        "manifest (manifest.json). Every landing already does this before it returns; this one is for after "
        "a change made outside the surface, or to make sure. The state is unchanged.",
        (),
        "the product: its folder, its files and its manifest",
        False,
        ("generic", "export"),
    ),
    Spec(
        GENERIC + "product",
        "The current product of this instance: the folder it is kept in, each file with its path, form, "
        "sha256 and size, the version it states and its manifest. States where the product is, and that none "
        "is built yet when that is so.",
        (),
        "the product: its folder, its files and its manifest",
        False,
        ("generic", "product"),
    ),
)
"""The generic operations of the data product, the same for every pairing."""

CALLS: dict[str, Callable[[Session, Mapping[str, Any]], Any]] = {
    "export": lambda s, a: export(s),
    "product": lambda s, a: product(s),
}
"""Each operation of `SPECS`, by its generic name, and the layer call it is."""

__all__ = ["CALLS", "SPECS", "export", "product"]
