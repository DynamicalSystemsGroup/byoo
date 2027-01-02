# WP40-T4: trace

His ruling on WP40-T1, option A (`work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 18:54), applied as T1's section 6 writes it (`notes/mission-3/games/trades/c-p2-6-actor.md`). Brief: `work-packages/briefs/wp40-t4-brief.txt`. Worktree `byoo-wt/WP40-T4`, branch `WP40-T4`, made from `WP40-T1`, with `dev` merged in (`d65ac728c`). Written on Fri 01 Jan 2027, 18:55 to 19:06 (`TZ=America/New_York date`).

## What was read

- The brief; `AGENTS.md`; T1's page, whole, section 6 closely; `MISSION-3-decisions.md`, 18:52 and 18:54.
- The contracts: `parts.md`, C-P2 (0.8; C-P2.6, Version and revision lines); `couplings.md`, C-K2 (0.6; C-K2.3, Version and revision lines); `adapter.md`, C-B5 (0.22; C-B5.8 to C-B5.10, Version and revision lines).
- The glossary's *rules* entry; *permissionless* left as it is.
- `notes/mission-3/design/README.md`: the contracts table and *Items for his sight*.
- A search of `tests/`, `spec/`, `scripts/` and `docs/` for the old wording ("none about the actor", "in both stages, reads nothing", "Change the actor alone", "never on who is moving") and for the old Versions: no test pins it; the only hit was the glossary entry itself.

## The old text checked against section 6

Each clause's present text held what section 6 quotes or replaces, word for word: C-P2.6's invariant differs from the proposed text only by the actor's insertion and the dropped ", and none about the actor"; its test form holds "Change the actor alone: unchanged."; C-B5.8 holds "the state check, in both stages, reads nothing about the actor;"; C-B5.9 holds "the move's parameters (plain values, C-B5.6),"; C-K2.3 holds "A condition may also read the move's parameters and the posterior value of a kind (C-P2.6)."; the glossary's *rules* holds the quoted sentence. No difference, so no stop.

## Edits, clause by clause

- **C-P2.6** (`parts.md`): invariant replaced by section 6's text; trace appended "his ruling on WP40-T1 (`notes/mission-3/games/trades/c-p2-6-actor.md`)"; "Change the actor alone: unchanged." replaced by section 6's three sentences. Version 0.8 to 0.9; revision line as section 6 gives it.
- **C-K2.3** (`couplings.md`): the sentence replaced by section 6's; trace appended "his ruling on WP40-T1". Version 0.6 to 0.7; revision line as given.
- **C-B5.8** (`adapter.md`): the phrase replaced by section 6's; trace appended "his ruling on WP40-T1"; test form appended "Vary the actor alone, its roles fixed: the role result is unchanged."
- **C-B5.9** (`adapter.md`): section 6's phrase inserted after "the move's parameters (plain values, C-B5.6),"; trace appended as C-B5.8's. C-B5 Version 0.22 to 0.23; revision line as given, after 0.21 to 0.22.
- **Glossary, *rules***: the sentence replaced by section 6's.
- **Design README**, contracts table: C-P2 0.9, C-K2 0.7, C-B5 0.23. No his-sight row added: the 18:54 ruling row does not say `his sight`, and the 18:52 row that does is indexed already ("his word: option A").
- **T1's page**: one line under section 6's head, saying the text was applied as written by his ruling of Fri 01 Jan 2027, 18:54, in this unit.

Nothing in `spec/`, `tests/` or the game folders changed. The revision lines carry no date, as section 6 writes them.

## Checks

- `uv run --frozen pytest -q -p no:cacheprovider tests/scripts tests/contract_examples tests/functional/test_example_traceability.py tests/logical/test_logical_guard_inputs.py`: 1763 passed, 4 skipped, 14 xfailed in 447.13s (`tests/scripts/test_trade_studies.py` among them).
- `uv run --frozen python docs/vocabulary/crosswalk/build.py --check`: exit 0, no output.
- `uv run --frozen ruff format --check` on the six changed files: 6 files already formatted.
- `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: no listed word (13 terms, 43 allowed hits).
- `uv run --frozen pytest -q -p no:cacheprovider tests/scripts/test_no_local_paths.py` after `git add`: 2 passed.
