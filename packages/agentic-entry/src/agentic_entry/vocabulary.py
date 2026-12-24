"""The agentic process's words that a base must never use, beyond the names the entry already declares.

The entry's roles, actions, attachments, statuses, record types and tiers are the practice's words by
declaration; anything that checks a base for them reads them from the entry. This module adds the words that
no declared name carries but that belong to the practice, so that the check is as wide as the practice's own
language and not only as wide as its declarations:

- `EXTRAS`: each word with the reason it is the practice's (a record it keeps, a title of one of its roles, a
  word of its gates, a plural or a spelling a declared name does not give).
- `ORDINARY`: the words, among the declared names and the extras, that are also ordinary English. A check scans
  them in code only (string values and declared names) and leaves prose free.

The words are lower case; a name written with hyphens, underscores or capitals is matched as the same words.
"""

from __future__ import annotations

EXTRAS: dict[str, str] = {
    "adr": "an architecture decision record, a record the practice keeps",
    "adrs": "the plural of adr",
    "work package": "the unit of supervised work the practice is cut into",
    "work packages": "the plural of work package",
    "scopes of work": "the plural of the record type scope-of-work",
    "driver log": "the log in which the ACE records each call",
    "blast radius": "the files a scope owns and nothing else",
    "work breakdown": "the ordered list of packages a goal is cut into",
    "work-execution": "the name of the practice's inner loop",
    "work-acceptance": "the name of the practice's review against a scope",
    "product owner": "the chief engineer's other title",
    "product manager": "the ACE's other title",
    "scrum master": "the PM's other title",
    "mandate": "the chief engineer's mandate, under which the ACE approves",
    "milestone": "a merge to the main line, which the chief engineer accepts",
    "decision": "what an approval or a waiver lands, with its justification and log entry",
    "decisions": "the plural of decision",
    "supervisor": "the person who holds a gate, the chief engineer",
    "supervisors": "the plural of supervisor",
}
"""The practice's words with the reason each is listed."""

ORDINARY: frozenset[str] = frozenset(
    {
        "decision",
        "decisions",
        "supervisor",
        "supervisors",
        "acceptance",
        "accept",
        "approve",
        "draft",
        "inspect",
        "brief",
        "review",
        "gap",
        "observation",
        "block",
    }
)
"""The words of the practice's vocabulary that are ordinary English: scanned in code only."""
