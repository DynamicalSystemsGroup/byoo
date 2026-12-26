"""The glossary's templates and guidance, one each for every record a reviewer adds (DC-12).

The files beside this module, one pair per record type, are opaque text to the base: the entry reads them and the
domain declaration carries them (`domain.declaration()`, `templates` and `guidance`), which check 2 accepts only
for declared types (RR-32).

- `<type>.template.ttl`: the skeleton of a new record in the complex's own written form (Turtle, as the
  complex's tool writes an element, a member of the complex with its kc:uri), with `${...}` places
  (`string.Template`) for what the reviewer supplies: ids, and the values of the fields.
- `<type>.guidance.md`: text for authors and readers. It names in backticks every field of its type and every
  rule that judges a record of it; the guidance of the canonical definition also says how to read one that is
  signed off, the interpretation that rests on its three edges (`glossary_entry.interpretation`).

Every record type is one a reviewer adds: the complex's tool adds the vertices and edges by its operations
(src/kcg/ops.py, add_audience to add_definition, at 5216ac9) and infers the faces; byoo infers nothing, so the
reviewer adds the faces too.
"""

from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent


def _read(kind: str, suffix: str) -> dict[str, str]:
    return {
        path.name.removesuffix(f".{kind}{suffix}"): path.read_text(encoding="utf-8")
        for path in sorted(HERE.glob(f"*.{kind}{suffix}"))
    }


TEMPLATES: dict[str, str] = _read("template", ".ttl")
"""Record type -> its template."""
GUIDANCE: dict[str, str] = _read("guidance", ".md")
"""Record type -> its guidance."""
