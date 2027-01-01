# WP39 trace

One row per item: its clause, the Version that carries it, its source (file and line at a named commit), and every word that differs from the draft, with why. Each unit fills its own section.

## The contract units (C1 to C4)

| Item | Clause | Version | Source | Departures from the draft |
|---|---|---|---|---|

## The glossary (G1)

| Item | Entry or section | Source | Departures from the draft |
|---|---|---|---|
| The records check, changed first | `tests/scripts/test_glossary_rulings.py`: *Start here* read as section 0; the snapshot with the sixteen moved entries and *base* and *guard*; the header's tiers and its line for the two entries; the page's links | R-6; defaults 10 to 12; `briefs/wp39-g1-brief.txt` | No draft exists. Beyond R-6's inspection, the check also tests that each word of the page's list links to the section holding its entry, so the moved links are tested, not only inspected. A repeated section heading now adds to the first, so an entry it repeats is found doubled. Problems name *Start here* by name |
| The tiers | `docs/vocabulary/glossary.md`: *Start here*, before section 1; sections 1 to 7 keep their numbers and titles; sections 8 and 9 unchanged | `notes/mission-3/design/candidate.md` at `9ad7eb564^`, lines 105 to 110 (the three tiers); default 10; `MISSION-3-decisions.md`, 1 Jan 2027, 15:11 and 15:30 | No text drafted. The heading is default 10's name. One new sentence opens the section (the page it follows; each word an entry there only). Its entries follow the page's order, with *base* and *guard* where the page lists them. The sixteen moved rows are unchanged word for word: *governance*, *custodian* and *player* from section 1; *game* and *world model* from 2; *action*, *move*, *result*, *case*, *stage*, *rules* and *verdict* from 3; *bare game*, *rules of change*, *revision* and *rig* from 6 |
| *base* | *Start here* | `docs/guides/simple-game.md` line 144 at `d5870f0dc`; the contracts' use: `notes/mission-2/architecture/contracts/README.md` lines 18 to 30 and 45 (each contract is the base with one part), `parts.md` line 9 (assembly is the base's check); `MISSION-3.md` line 43 (every profile on the same base, nothing added) | No text drafted (default 11). The first sentence is the page's working sense, word for word, without its note that the glossary has no entry. The second and third restate the contracts' and the mission's use. The everyday cell and the gap word *narrower* are new |
| *guard* | *Start here* | `docs/guides/simple-game.md` line 146 at `d5870f0dc`; `parts.md` C-P2.5 (line 69); `adapter.md` C-B5.24 (line 65) | No text drafted (default 11). The first sentence is the page's working sense, with "(`MUST`)" written as "such as MUST", since MUST NOT is a guard too (C-P2.5). The next two sentences restate C-P2.5 (the condition the process does not define, the three values with a reason for the third, nothing reading cannot be determined as true or false) and C-B5.24 (a handler may hold the move for a person and never lets it past, said as "never lets it through"). The everyday cell and the gap word *narrower* are new |
| The header | `docs/vocabulary/glossary.md` line 3 | Default 11; `MISSION-3-decisions.md`, 1 Jan 2027, 15:11 and 15:30 | Two sentences on the tiers (the three tiers; they order the entries and change no definition, the ACE's call under the mandate, with the rows). The line for the two entries is the brief's, "The entries *base* and *guard*: his ruling of <date, filled at merge>, recorded there". The PM fills the date at merge. Until then the check accepts the placeholder or a date written "2 Jan 2027" or "2 Jan 2027 at 09:14" |
| The designer's page | `docs/guides/simple-game.md` lines 129 to 146 | Default 12 | Line 144 drops "(the glossary has no entry for it)" and line 146 drops "; the glossary defines it under [**rules**]" with its link; each now links to its entry. The sixteen links to moved entries point to `#start-here`. The page's words are otherwise unchanged, and `docs/vocabulary/crosswalk/` is untouched |

## The records (R)

