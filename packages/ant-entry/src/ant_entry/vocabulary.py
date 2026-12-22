"""ANT's words that a base must never use, beyond the names the entry already declares.

The entry's record types, fields, edge types, value-set members, roles, actions, attachments and tiers are ANT's
words by declaration; anything that checks a base for ANT's vocabulary reads them from the entry. This module
adds the words that no declared name carries but that belong to ANT's practice, so that the check is as wide as
ANT's own language and not only as wide as its schema:

- `EXTRAS`: each word with the reason it is ANT's (a role of the practice that the process does not declare, a
  spelling variant, a state of an ingest batch, the names of ant-rdf itself).
- `ORDINARY`: the words, among the declared names and the extras, that are also ordinary English. A check scans
  them in code only (string values and declared names) and leaves prose free, as it does for any ordinary word.

The words are lower case; a name written with hyphens, underscores or capitals is matched as the same words.
"""

from __future__ import annotations

EXTRAS: dict[str, str] = {
    "ant-rdf": "the name of ANT's source repository",
    "ant_rdf": "the name of ANT's source repository, as a Python name",
    "facilitator": "the person who guides a session in ANT's practice; the process declares only the ethnographer",
    "characterisation": "the British spelling of a record type the entry declares",
    "invariance": "the quality a perspective tracks, and a method word of the practice (the field names carry it only inside longer names)",
    "proposed": "a state of an ingest batch: the scribe has proposed records",
    "reviewed": "a state of an ingest batch: the ethnographer has reviewed the proposals",
    "confirmed": "a state of an ingest batch: the ethnographer has confirmed the landing",
    "committed": "a state of an ingest batch: the records are written",
    "surfaced": "a moment of a translation: a candidate has come to the surface",
    "lapsed": "a state of a waiver whose expiry has passed, in ANT's wording",
    "forming": "a state of a translation still taking shape",
}
"""ANT words with the reason each is listed."""

ORDINARY: frozenset[str] = frozenset(
    {
        "practice",
        "perspective",
        "translation",
        "ingest",
        "proposed",
        "reviewed",
        "confirmed",
        "committed",
        "surfaced",
        "lapsed",
        "forming",
    }
)
"""The words of ANT's vocabulary that are ordinary English: scanned in code only."""
