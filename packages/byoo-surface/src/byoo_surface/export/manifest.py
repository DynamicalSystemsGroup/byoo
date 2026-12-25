"""The build manifest: what a product is, and a sha256 of each output.

Fields: `instance`; `version` (the state version the product states) and `digest` (the base's value for the
state); `landings`, the length of the trajectory it states, which orders products of one instance; `pairing` (`entry`, `made under`, `current`); `builder` (this package and its version, and the
version of the product's layout); `outputs`, one per output in name order, each with its `name`, its `form`
(a media type) and its `sha256`. No time is written: the same state gives the same manifest.
"""

from __future__ import annotations

import hashlib
import json
from importlib import metadata

from byoo_surface.export.reading import Reading

NAME = "manifest.json"
LAYOUT = "1"


def builder() -> str:
    """This builder: the package, its version and the layout's version."""
    return f"byoo-surface {metadata.version('byoo-surface')} layout {LAYOUT}"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def render(reading: Reading, outputs: dict[str, tuple[str, bytes]]) -> bytes:
    """The manifest of `reading`'s product, whose outputs are `{name: (form, bytes)}`."""
    body = {
        "instance": reading.instance,
        "version": reading.version,
        "digest": reading.digest,
        "landings": len(reading.entries),
        "pairing": {
            "entry": reading.entry,
            "made under": dict(reading.made_under),
            "current": dict(reading.current),
        },
        "builder": builder(),
        "outputs": [
            {"name": name, "form": form, "sha256": sha256(blob)}
            for name, (form, blob) in sorted(outputs.items())
        ],
    }
    return (json.dumps(body, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
