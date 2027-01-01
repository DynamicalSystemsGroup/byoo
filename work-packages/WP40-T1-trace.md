# WP40-T1: trace

One D-4 page for the finding that a guard sees no actor (C-P2.6), met in the guild and the firm (`work-packages/WP40-scope-of-work.md`, G5, D-4, R-6, defaults 7 and 8; `WP40-decisions.md`, 18:37). The page is `notes/mission-3/games/trades/c-p2-6-actor.md`. Worktree `byoo-wt/WP40-T1`, branch `WP40-T1`, at `9572978b5`. Times are from `TZ=America/New_York date`.

## What was read

Between 18:37 and 18:40 on Fri 01 Jan 2027.

- The brief, `work-packages/briefs/wp40-t1-brief.txt`; `AGENTS.md`; `WP40-scope-of-work.md`, whole (G5, D-4, R-6, defaults 7 and 8, amendment 1); `WP40-decisions.md`, 18:37; `WP37-scope-of-work.md`, defaults and amendments 5 and 6 (the ladder; guides at rung 0; a player's act declared in the game).
- The design record's form: `notes/mission-3/design/trade-studies/roles.md` (S4) and `notes/mission-3/response-paths/a-trade.md`; the section headings of `notes/mission-3/closure/trades/`.
- The contracts at `9572978b5`: `parts.md`, C-P2 (0.8, C-P2.4 to C-P2.6 and revisions) and C-P5 (0.2, whole); `adapter.md`, C-B5.1 to C-B5.3, C-B5.5, C-B5.6, C-B5.8 to C-B5.11, C-B5.14, C-B5.26, C-B5.35 to C-B5.37; `bindings.md`, C-B4 (0.2, whole) and C-B1.14; `couplings.md`, C-K1.3 and C-K7.1, C-K7.2.
- The rows they cite: `MISSION-3-decisions.md`, Wed 30 Dec 2026, 13:10 (1.2, 1.4); `notes/mission-3/design/requests/1-declaration.md`, 1.2 and 1.4; `WP26-scope-of-work.md`, R-4, R-6 and default 7; `MISSION-2.md`, R-4 and R-16; `notes/mission-2/architecture/functional.md`, F-B12 and F-B13; `notes/mission-2/architecture/coupling-analysis.md`, CA-24 to CA-28 and section 4 (the two checks, the proof that they commute, the stale window). `MISSION-3.md`, R-9, R-10, R-15. `git log -S"none about the actor"` on `parts.md`: the clause first appears at `51df99ed8` (WP14-U1).
- The glossary: *guard*, *identity*, *role*, *rules*, *move*, *player*, *custodian*, *slot*, *component*, *binding*. It has no *actor* entry; the page says so once and uses the contracts' word.
- `spec/functional/base.py`, `Belief` and `Who`, read only to size the phase 4 change.
- The games, by `git --git-dir=<the byoo checkout>/.git show`, branches not touched: `10f0b8a33:notes/mission-3/games/guild/` (`declaration.py`, the release and claim lines of `play.py` and `tests/test_guild.py`); `a7796a41f:notes/mission-3/games/firm/` (`declaration.py`, `tests/test_firm.py`). The spikes on `dev`: the guild's sections 3, 5 to 7 (S27, S29, S32; H1, H4); the firm's section 5 (the move table).

## Calls, with their reasons

Made between 18:40 and 18:42.

| Call | Reason |
|---|---|
| The need cast as four relations of the actor to a parameter or a fact | The two games' four statements share one shape; stating it shows why no role can carry it (C-P5.1, C-K1.3) |
| Rung 0 fails, 0b included | The custodian-filled parameter leaves the rule in a guide (WP37 amendment 6) and gives the state check the actor by a side door, a change of meaning without text (R-15); the core cannot know every call comes through one adapter (C-B5.1) |
| 0d moved to rung 2 as 2b | No binding as built receives both the identity and the parameters; building one widens C-B5.6 |
| Rung 1 fails | No slot's contract hands its component the actor with the state of play (C-P5.4, C-K7.1, C-B1.14, C-B5.10, C-P6.7) |
| C-K2.3 added to 2a's proposed text (fix round 1, the fresh review via PM15) | C-K2.3 states what a condition may read beside C-P2.6, so a guard reading the actor needs it widened too; C-K2 is at Version 0.6 |
| Pick 2a over 2b and 2c | 2a says plainly what a guard reads, shows the rule in the listing, keeps the role check a (role, action, stage) lookup, and keeps what the commute proof and the typed refusals rest on; 2b keeps C-P2.6's list in letter only and hides the rule from the listing; 2c puts the state of play into the role check and the stale window |
| Judged pass or fail, not weighted | Default 8 stops at the first rung that meets the need, so criterion 1 decides the rung and the rest compare rung 2's options |
| Proposed text written out, applied nowhere | A change to what a guard sees and to the glossary's *rules* is his (R-15, R-6) |
| Level 2 meanwhile: the caller's word, marked, with a test per gap | Each test then turns by one guard if he rules for 2a, with nothing below edited (R-11); nothing built on 0b |

## The checks' output

Run at 18:42 and after `git add`.

- `uv run --frozen ruff format --check notes/mission-3/games/trades/c-p2-6-actor.md`: "1 file already formatted".
- `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: "vocabulary: no listed word in [...] (13 terms, 43 allowed hits)", exit 0.
- `uv run --frozen pytest -q tests/scripts/test_no_local_paths.py`, after `git add`, at 18:43: "2 passed".
- Nothing under the contracts, `spec/`, `tests/`, the game folders, `MISSION-3.md`, `pyproject.toml` or `uv.lock` is touched.

## Size

The page is 155 lines and about 4,300 words after fix round 1 (44 changed lines, under its 60), its paragraphs one per line as the design record keeps them; this trace about 50. Under the 600 limit.
