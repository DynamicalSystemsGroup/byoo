"""The terms the rename table retires in every code sense, as the terms file writes them, and the pin that holds the two
alike.

They sit apart from `test_vocabulary_identifiers.py` because they read `rename_list_checks`, which holds caches that
only one test file may import (`tests/test_no_state_at_import.py`): this helper holds none, and the list is read through
that module's `parse`, `table_rows` and `words`, as `test_rename_list.py` reads it.
"""

from __future__ import annotations

from collections import Counter

import rename_list_checks as rc

# The kinds of row whose old name the terms file holds: every kind but the words retired in one sense and the avoid list
# (retired in every sense, the picture's words, the retired switch).
TERM_KINDS = tuple(kind for kind in rc.KINDS if kind not in ("one sense", "avoid"))


def table_terms(list_text: str) -> set[str]:
    """The old names of the rows of those kinds, each as the lower-case words of the name joined by a space (a
    name in capitals and the same name in lower case are one term)."""
    rows = rc.table_rows(rc.parse(list_text).sections.get(rc.TABLE, []))
    return {" ".join(rc.words(rc.bare(c[0]))) for c in rows if len(c) == 6 and c[3] in TERM_KINDS}


def pin_problems(terms: list[str], table: set[str], decided: dict[str, str]) -> list[str]:
    """The terms of the file are the table's terms and the terms a decision adds, no more and no fewer."""
    named = table | set(decided)
    problems = [
        f"{t}: named by the rename table or a decision, not in the terms file"
        for t in sorted(named - set(terms))
    ]
    problems += [
        f"{t}: in the terms file, and no row and no decision names it"
        for t in sorted(set(terms) - named)
    ]
    problems += [f"{t}: in the terms file twice" for t, n in Counter(terms).items() if n > 1]
    return problems
