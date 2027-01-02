# WP40-T2: trace

This unit writes one D-4 page on the ambiguity between C-P2.6's observed prior and the phrase "a move overwrites the facts it touches" in C-P1.11 and in the glossary's *world model* (`work-packages/WP40-scope-of-work.md`, G5, D-4, R-6, defaults 7 and 8; `WP40-decisions.md`, 18:45 and 18:46). The page is `notes/mission-3/games/trades/c-p2-6-prior.md`. It was written in worktree `byoo-wt/WP40-T2`, branch `WP40-T2`, at `933cf6a6c`. Times come from `TZ=America/New_York date`.

## What was read

Read between 18:48 and 18:51 on Fri 01 Jan 2027.

- **The brief and the rules:** the brief, `work-packages/briefs/wp40-t2-brief.txt`; `AGENTS.md`; in `WP40-scope-of-work.md`, G5, D-4, R-6 and defaults 7 and 8; in `WP40-decisions.md`, the rows of 18:39 (twice), 18:45, 18:46, 18:47 (twice).
- **The contracts at `933cf6a6c`:**
  - `parts.md`: C-P1 (0.7), whole, and C-P2.6 (0.8).
  - `bindings.md`: C-B1 (0.8), the Interface, C-B1.1 to C-B1.17 and the 0.7 to 0.8 revision line.
  - `adapter.md`: C-B5.8, C-B5.9, C-B5.14 to C-B5.16 and C-B5.25.
  - `couplings.md`: C-K2.5 and C-K2.7.
- **The glossary:** the opening paragraph (the game profile), *world model*, *rules*, *move*, *result*, *state of play*, *reading*, *observation*, *hookup*, *bare game*, *memoryless*.
- **The design:** `notes/mission-3/design/candidate.md`, whole (section 2's simplest game; section 4, items 1 to 17 and the note on WP40's fourth finding); `notes/mission-3/design/proposals/bare-game-actuator.md`, whole.
- **The form:** WP40-T1's page, read by `git --git-dir=<the byoo checkout>/.git show WP40-T1:notes/mission-3/games/trades/c-p2-6-actor.md`, and that branch's trace.
- **`spec/` and test support:**
  - `spec/functional/base.py`: `Belief` (lines 129 to 175) and `HeldState` (lines 305 to 319).
  - `spec/logical/components.py`: `_posterior` (lines 270 to 316) and its call in the state check (lines 498 to 540).
  - `spec/logical/binding.py`: lines 95 to 115.
  - `spec/logical/declarations.py`: `phi_reads` (lines 577 to 586), `records` (lines 739 to 760), `writes` (lines 767 to 800) and `bearing` (lines 804 to 830).
  - `tests/support/world.py`: `_stale` and `actuate` (lines 294 to 348).
  - The imports of `tests/contract_examples/dock_gate.py` and `docs/guides/tool_library.py`.
- **The fresh review's fixes** (PM15, after `9bce2a806`): `MISSION-3-decisions.md`, 30 Dec 2026, 13:10, 13:33 and 13:34; `WP26-decisions.md`, 17:38 and 17:44; `tests/contract_examples/stock_gauging.py`; C-B5.34's quoted sentence in `adapter.md`; the `reads` parameter of `tests/support/world.py::Sensor` (lines 151 to 162).
- **The games**, read by `git --git-dir=<the byoo checkout>/.git show` without touching the branches: `WP40-G1` (`guild/level1/guild_level1.py`, its imports and binding; the guild README, line 47); `WP40-G4` (the firm README).

## Calls, with their reasons

Made between 18:51 and 18:52.

| Call | Reason |
|---|---|
| The contracts are deliberate, not open. A local store may be a kind's authority, but only behind an adapter | C-P2.6 and C-B5.9 take the prior from observation, and C-B5.34 reads the sensors at each index; C-B5.16 holds no move's write (corrected in the fix round, row below). C-P1.7's swap test and C-B1.10 make a local store one more adapter. C-P1.9's last sentences and C-B1.2 send a write to its authority. So the G2.1 reading holds, and G4.1's citation of C-P1.7 is right but places the store outside the base |
| The ambiguity is in C-P1.11's wording and the glossary line alone | C-P2.6, C-B5.9, C-B5.14 and C-B5.16 each already say their half, and `spec/` follows them |
| The proposed text is one C-P1.11 sentence group, a test form and one glossary line | This is the smallest text that says where a move's write overwrites, and that a later prior holds it only as observed |
| The contract text is the ACE's call; the glossary line goes to him beside T1's | No decision, move state or read set changes. The glossary changes only by his word, even where no meaning changes |
| A game-held write is not recommended; it would be his | It would widen C-B5.16, reverse C-B1.17's first clause, give C-B5.14 a fact with no token, and bring back a synchronisation the non-goals rule out. Rung 0 (a local store as authority, about 12 lines) already meets the need |
| Candidate section 2's change does not cover a game-held write and does not overlap the text | C-B1.17 covers the position and the index only, and it requires an actuator where a game writes a kind |
| Gap (a) of the G4.1 review is not a `spec/` gap. It is restated as a phase 4 input: a local store outside test support | `HeldState` is C-B5.16's list. The only store is `tests/support/world.py`, which a rig outside the repository cannot import (R-13) |
| PM15's item 2 (an update whose reads no condition observes) is named as its own item, not folded in | Closing it takes C-B5.9's read set widened and a rule for an update that cannot be computed: a choice of two options, which is more than a wording. The kit actuator's second run and crash are proposed for the phase 4 base defects, and the silence for its own small T unit |
| Deliberate rests on C-P2.6, C-B5.9 and C-B5.34 and on his sight of WP26 17:38, not on C-B5.16 alone (the fresh review's fix) | C-B5.16 bounds growth and keys coupling answers by fact values; C-B5.3 and C-B1.16 allow readings to stand between indices |
| The level 2 games keep a written fact through a stand-in authority and the kit's sensor and actuator, logged *said with effort* | This is rung 0 as built. A store in the game's own code would be the game-held write by a side door |

## Checks

Run at 18:52 on Fri 01 Jan 2027 and again after staging; run again at 19:00 for the fix round, after staging.

- `uv run ruff format --check` on the page and on this trace: each reported already formatted.
- `uv run python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: no listed word.
- `uv run pytest tests/scripts/test_no_local_paths.py`, run after `git add` of the two files by name: passed.

Nothing was written to the contracts, the glossary, `spec/`, `tests/` or the game folders.
