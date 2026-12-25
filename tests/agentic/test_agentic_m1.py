"""WP6b-2 R-5 (B1): the m1 note, `docs/agentic/m1.md`, states whether any lock of the agentic entry differs
per action, and what it states is read from the entry's own admissibility table, not from the note.

A lock is a refusing admissibility entry at a status (SCAT's word, `coupling.reopened()`). The locks differ per
action when two locked actions are refused at different sets of statuses. The note also says whether the entry
declares a change back from the top status (a set-back status), read from its status changes.
"""

from __future__ import annotations

import re
from pathlib import Path

from agentic_entry import process as ag

NOTE = Path(__file__).resolve().parents[2] / "docs" / "agentic" / "m1.md"


def _locks() -> dict[str, frozenset[str]]:
    """Each locked action and the statuses it is refused at."""
    out: dict[str, set[str]] = {}
    for e in ag.ONTOLOGY.admissibility:
        if not e.admit and e.status is not None:
            out.setdefault(e.action, set()).add(e.status)
    return {a: frozenset(s) for a, s in out.items()}


def _stated(question: str) -> str:
    text = NOTE.read_text() if NOTE.is_file() else ""
    m = re.search(rf"^\*\*{re.escape(question)}:\*\* (yes|no)\b", text, flags=re.MULTILINE)
    assert m, f"{NOTE.name} states no answer to {question!r}"
    return m.group(1)


def test_the_note_states_whether_any_lock_differs_per_action():
    locks = _locks()
    assert locks, "the entry declares a lock"
    differs = len(set(locks.values())) > 1
    assert _stated("Locks differ per action") == ("yes" if differs else "no")


def test_the_note_states_whether_a_set_back_status_is_declared():
    top = ag.ONTOLOGY.status_schemes[0].values[-1]
    back = [c for c in ag.ONTOLOGY.status_changes if c.from_ == top]
    assert _stated("A set-back status is declared") == ("yes" if back else "no")


def test_the_note_names_each_locked_action_and_its_status():
    text = NOTE.read_text() if NOTE.is_file() else ""
    for action, statuses in _locks().items():
        assert f"`{action}`" in text, action
        for s in statuses:
            assert f"`{s}`" in text, s
    assert "reopened()" in text
