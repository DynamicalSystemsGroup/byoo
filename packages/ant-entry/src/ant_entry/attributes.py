"""The when-and-why attributes of ANT's light process, as plain data read from the process ontology.

Since WP6b-1 the answers are part of the process ontology itself (`process.ATTRIBUTES`, PC-33), checked at
assembly (RR-80, RR-81). This module keeps WP6's flat view of them, keyed by amendment 1's questions: four questions, each with its answer and
the declarations it cites, a citation being a tuple of its kind and the names that pick the declaration out.
The kinds keep WP6's short names for two of the ten (`permission` for a permission rule, `admissibility`
for an admissibility entry).
"""

from __future__ import annotations

from ant_entry.process import ATTRIBUTES as _DECLARED
from byoo.process import REQUIRED_KEYS

PROVISIONAL = True
"""WP6's flag, kept for its test: the answers were stated before the schema; the schema now holds them."""

_SHORT = {"permission rule": "permission", "admissibility entry": "admissibility"}

QUESTIONS = dict(
    zip(
        REQUIRED_KEYS,
        (
            "who acts, agents or people",
            "what a decision must carry to be admitted",
            "how deep review goes",
            "what is signed and by whom",
        ),
        strict=True,
    )
)
"""Each required key (PC-33) and the question of mission amendment 1 it stands for, in WP6's words."""

ATTRIBUTES = {
    QUESTIONS.get(a.key, a.key): {
        "answer": a.answer,
        "cites": tuple((_SHORT.get(c.kind, c.kind), *c.names) for c in a.cites),
    }
    for a in _DECLARED
}
"""The four questions, each with its answer and the declarations it cites."""
