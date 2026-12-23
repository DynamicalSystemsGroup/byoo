"""The by-name resolver of an installed entry: one function, used by the command line and the hosted settings.

A reference an operator gives is either `module:attribute` (the attribute of an imported module, as ever) or a
bare name, which is looked up among the entry points of the group `byoo_surface.entries` that entry
distributions declare in their own `pyproject.toml`. The surface names no entry: what a name stands for is
what an installed distribution says. A name no distribution declares is refused by name, with the names found.
"""

from __future__ import annotations

import importlib
from importlib.metadata import entry_points
from typing import Any

from byoo_surface import forms

GROUP = "byoo_surface.entries"
"""The entry-point group in which an entry distribution names its bundle (`name = "module:attribute"`)."""


class EntryNotFound(ValueError):
    """A bare name that no installed distribution declares in the group `byoo_surface.entries`."""


def resolve(reference: str) -> Any:
    """The object `reference` names: `module:attribute`, or a name declared in the group `byoo_surface.entries`."""
    module, sep, attribute = reference.partition(":")
    if sep:
        if not module or not attribute:
            raise ValueError(
                "an installed-pairing reference is `module:attribute` or the name of an installed entry, "
                f"not {forms.shown(reference, forms.NAME_SHOWN)}"
            )
        return getattr(importlib.import_module(module), attribute)
    found: dict[str, set[str]] = {}
    for point in entry_points(group=GROUP):
        found.setdefault(point.name, set()).add(point.value)
    values = found.get(reference)
    if values is None:
        names = ", ".join(sorted(found)) or "none installed"
        raise EntryNotFound(
            f"no installed entry is named {forms.shown(reference, forms.NAME_SHOWN)}: "
            f"found {forms.bounded(names)} (or give `module:attribute`)"
        )
    if len(values) > 1:
        raise ValueError(
            f"more than one installed distribution declares the entry {forms.shown(reference, forms.NAME_SHOWN)}"
        )
    module, _, attribute = next(iter(values)).partition(":")
    return getattr(importlib.import_module(module), attribute)
