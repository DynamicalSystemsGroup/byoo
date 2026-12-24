"""The glossary's words that a base must never use, beyond the names the entry already declares.

The entry's record types, fields, value-set members and tiers are the glossary's words by declaration; anything
that checks a base for them reads them from the entry. This module adds the words no declared name carries but
that belong to the glossary knowledge complex, and names the declared words that are ordinary English:

- `EXTRAS`: each word with the reason it is the glossary's.
- `ORDINARY`: the words, among the declared names and the extras, that are also ordinary English. A check scans
  them in code only (string values and declared names) and leaves prose free.

The words are lower case; a name written with hyphens, underscores or capitals is matched as the same words.
"""

from __future__ import annotations

EXTRAS: dict[str, str] = {
    "glossary complex": "the knowledge complex the entry carries",
    "knowledge complex": "the model the glossary is written in (knowledgecomplex)",
    "kcg": "the complex's own tool",
    "signed off": "the state of an explicit canonical definition",
    "closed triangle": "the published rule on a face's boundary",
    "coboundary": "the elements an element bounds, which the complex's tool reads",
}
"""The glossary's words with the reason each is listed."""

ORDINARY: frozenset[str] = frozenset(
    {"trusts", "uri", "retrieved", "license", "locator", "inferred"}
)
"""The words of the glossary's vocabulary that are ordinary English: scanned in code only. (The ordinary words
that are also the base's own, `name`, `term`, `source` and the rest, are collisions and are not scanned.)"""
