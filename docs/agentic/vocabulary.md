# The agentic process's words in the vocabulary check

Mission R-1: the base, `src/byoo/`, names no word of the agentic process. WP6b-2 R-3 changes where those words
come from: they are read from the agentic entry (`packages/agentic-entry`), as ANT's are from ANT's entry
(`docs/ant/vocabulary.md`), and the hand-seeded `scripts/agentic_terms.txt` is retired.

## Where the terms come from

`scripts/check_vocabulary.py` imports `agentic_entry.process` and `agentic_entry.vocabulary` and reads, by name:
the process's roles, actions, attachments, statuses, the record types its actions write and its tiers, and the
extra words the entry declares. Each name becomes words (`log-entry` and `log_entry` are `log entry`) and is
reported with its source (`agentic role`, `agentic extra`...). The plurals of the record types and roles are
terms too. The words that are ordinary English (`agentic_entry.vocabulary.ORDINARY`: `decision`, `supervisor`,
`acceptance`, `approve`, `draft`, `review`...) are scanned in code only. An optional `--agentic-terms FILE` adds
words for a one-off scan, with an `[ordinary]` heading for ordinary ones; by default there is none. The base
never imports the entry; `--imports` flags an import of `agentic_entry`.

**Coverage does not shrink.** Of the retired file's words, `ace`, `pm` and `chief engineer` are roles of the
entry, `scope of work` is a record type it writes and `acceptance` an attachment. The rest are **extras**, each
declared with its reason in `packages/agentic-entry/src/agentic_entry/vocabulary.py`. `tests/test_check_vocabulary.py`
freezes the retired list as a literal, its distinctive and its ordinary words apart, and fails if a distinctive
word is not caught in prose or an ordinary word is not caught in code or is caught in prose, in any case;
dropping one extra turns it red.

## The collisions

Names the entry declares that the base also uses, with the ruling. The list is `AGENTIC_COLLISIONS` in
`scripts/check_vocabulary.py`; `tests/test_check_vocabulary.py` pins it equal to this table and checks that each
word is a name of the entry and a word the real base uses. A `declared` word is not scanned.

| Word | Kind | Ruling |
|---|---|---|
| `justification` | declared | The waiver contract's own word (PC-29: a waiver carries a justification). The entry's attachment of that name is the same concept, so the base's use is not the practice leaking in. |
| `expiry` | declared | The waiver contract's own word (PC-29: a waiver's optional expiry), as for ANT. |
| `waive` | declared | The base's waiver desk and route name the action they judge `waive` (PC-29), as for ANT. |
| `accepted` | declared | Assembly's own word: an outcome is accepted or refused (`Outcome.accepted`). The entry's top status of that name is the practice's, and the two do not meet. |
