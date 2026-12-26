"""An interpretation tied to the records it reads (DC-12; protocol section 9, UC-23).

In the glossary, the interpretation a person makes is a canonical definition signed off (`explicit`): the
person's statement that, for an audience, a term means what a source says. It rests on the three edges of its
boundary (trusts, uses, definition), and on nothing else: the text it stands on is the definition edge's. A
face that is only `inferred` is no one's reading, and no other record rests on others.

`grounds(name, record)` is what a pairing's marks part answers for a record (`Marks.grounds` of the surface):
the names of the records it rests on, or None. The record is the state's: its `type` and the values of its
fields, as `domain.records` reads them. It reads only the type, `provenance` and `boundedBy`. The surface reads
the rest from the store's history: an interpretation whose ground is gone is orphaned, one whose ground changed
after it has drifted. The guidance of the canonical definition says how to read one (`guides`).
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

INTERPRETED = "canonical-definition"
"""The record type whose signed-off records are interpretations."""
SIGNED = "explicit"
"""The provenance of a canonical definition a person signed off."""


def grounds(name: str, record: Mapping[str, Any]) -> tuple[str, ...] | None:
    """The records a signed-off canonical definition rests on (its boundary, sorted); None for any other record."""
    if record.get("type") != INTERPRETED or record.get("provenance") != SIGNED:
        return None
    held = record.get("boundedBy")
    values = [held] if isinstance(held, str) else list(held or ())
    return tuple(sorted(str(v) for v in values))
