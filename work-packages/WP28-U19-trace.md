# WP28-U19: trace of the prose check's roots

Brief: `work-packages/briefs/wp28-u19-brief.txt` (the ACE's call; the U19 row of `WP28-decisions.md`, Fri 01 Jan 2027, 02:51). Head read: `9a1b151f0`.

## Test first

Fri 01 Jan 2027, 02:53 (EST). Three tests added beside the default-root tests in `tests/test_check_vocabulary.py`, with a helper that builds a tree with a clean file in every default root and a term planted in one; the spec-root test now uses it. Run before the code change:

```
FAILED tests/test_check_vocabulary.py::test_the_current_missions_notes_and_the_directions_are_default_roots
FAILED tests/test_check_vocabulary.py::test_a_planted_term_in_a_notes_root_fails_with_no_base[notes/mission-3]
FAILED tests/test_check_vocabulary.py::test_a_planted_term_in_a_notes_root_fails_with_no_base[notes/directions]
3 failed, 2 passed, 53 deselected
```

The first fails on the set (`Extra items in the left set: 'notes/directions', 'notes/mission-3'`); the other two exit 0, scanning only the three old roots.

## The change

`scripts/check_vocabulary.py`: `DEFAULT_BASES` gains `notes/mission-3` and `notes/directions`. The module docstring names the five roots in its usage line and its prose-check paragraph, and lists the folders left unscanned, each with its reason: `notes/inputs/` (the chief engineer's words, verbatim); `work-packages/` (records that quote approvals verbatim); `notes/mission-2/` outside its contracts (a closed mission's records); `docs/vocabulary/` (the glossary's section 8 table would hit itself). No README or other live comment names the roots.

## The hits

With the two roots added, the check listed 14 hits in 8 files. One is byoo's own prose and is reworded; the rest take allow rows with reasons (`scripts/vocabulary-prose-allow.txt`).

| File, line | Term | Handling |
|---|---|---|
| `notes/directions/glossary-complex-example.md:41` | socket | Reworded, the glossary's word: "It would exercise every socket without domain expertise" became "It would exercise every slot and hookup without domain expertise" |
| `notes/directions/glossary-complex-example.md:7, 10` | institution | Allow (2): the note names the word among those the fields read differently, and quotes it as a word; it is the problem the note describes |
| `notes/mission-3/code-inventory.md:107` | socket | Allow (1): the Retired names column lists section 8's words found in the old code, in brackets, as data |
| `notes/mission-3/design/requests/6-phase-3-findings.md:302` | guard's answer | Allow (1): quotes a docstring's retired wording, the defect the finding reports |
| `notes/mission-3/design/trade-studies/actuator.md:37` | adapter's answer; answer of an adapter | Allow (1 each): quotes C-B5.14's and C-B5.25's retired phrases, as history of the change |
| `notes/mission-3/documentation-scope.md:33, 223, 228` | socket | Allow (3): a regex holding the word as data; the closing plan's concept name C2, quoted so the checker can compare it (the paragraph says the pages use slot); the same name in the concept table |
| `notes/mission-3/research/reuse/evidence.md:5, 9, 28` | autonomous | Allow (3): the mission record's question quoted and glossed once as an avoided word; a statute's name, a cited work's title and the Law Commission's URL kept as cited |
| `notes/mission-3/research/sequencing/sources-mechanisms.md:19` | cooperative | Allow (1): the title of a cited paper |

## Checks

Fri 01 Jan 2027, 02:54 (EST). The vocabulary step as `scripts/check.sh` runs it (`uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`): exit 0, "no listed word in ... spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)". `uv run --frozen pytest tests/test_check_vocabulary.py tests/scripts -q` (from 02:54): 1581 passed, 4 skipped. `ruff format --check` and `ruff check` on the touched Python files: clean. No design record changed, so `test_trade_studies` and `test_record_pointers` were not run.

No private source opened.

The PM's commit `0fee4bafc` added "and hookup" beside the slot, since the game the note describes also actuates and observes, which the glossary calls hookups.
