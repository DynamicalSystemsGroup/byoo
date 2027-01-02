# WP40-T5: trace

This unit writes one D-4 page on a contract silence: what an admitted move writes when its update's inputs are read by no condition, and whether the value written is the one the check saw (`work-packages/WP40-scope-of-work.md`, G5, D-4, R-6, default 7; `WP40-decisions.md`, 19:01). The page is `notes/mission-3/games/trades/update-inputs.md`. It was written in worktree `byoo-wt/WP40-T5`, on branch `WP40-T5` (made from `WP40-T2`), after `git merge --no-edit dev` brought in `dev` at `c6ce379ca` (merge `5090b97d6`). Times come from `TZ=America/New_York date`.

## What was read

Read between 19:02 and 19:06 on Fri 01 Jan 2027.

- **The brief and the rules:** `work-packages/briefs/wp40-t5-brief.txt`; `AGENTS.md`; in `WP40-scope-of-work.md`, G5, D-4, R-6 and defaults 7 and 8; in `WP40-decisions.md`, the rows of 18:45 to 18:49 and 19:01; in `WP35-decisions.md`, 09:55 and 09:56 (the crash rule); in `WP26-decisions.md`, 15:54, 16:23 and 16:30 (the update's reads under a posterior guard, and the pins); `MISSION-3.md`, R-15.
- **The form:** WP40-T2's page (`c-p2-6-prior.md`, on this branch) and trace; WP40-T1's page, read by `git show WP40-T1:notes/mission-3/games/trades/c-p2-6-actor.md`.
- **The contracts at `c6ce379ca`:** `parts.md`, C-P1.2, C-P1.3, C-P1.9 to C-P1.11, C-P1.13 and C-P2.6; `adapter.md`, C-B5.3, C-B5.4, C-B5.8 to C-B5.11, C-B5.14, C-B5.25 and C-B5.37; `bindings.md`, the C-B1 Interface, C-B1.2, C-B1.12, C-B1.14, C-B1.15 and C-B1.17; `couplings.md`, C-K2.3, C-K2.5, C-K3.6 and C-K3's 0.3 to 0.4 revision line.
- **The design:** `notes/mission-3/design/candidate.md`, section 4 (items 1 to 18 and the note on WP40's fourth finding).
- **`spec/` and test support:** `spec/logical/declarations.py`, `phi_reads` (lines 577 to 586), `scope_reads`, `rel_reads`, `records` (lines 739 to 760) and `writes` (lines 767 to 800); `spec/logical/components.py`, `_posterior` (lines 270 to 316); `spec/functional/base.py`, `supplied` (line 1188); `tests/support/world.py`, `_stale` and `actuate` (lines 294 to 348); the two pins in `tests/logical/test_logical_guard_inputs.py` and the commits that wrote them (`4717dc14a`, `44837751a`); the fishery's updates; the guide's `tool_library.py` (no update).
- **The game:** `WP40-G2:notes/mission-3/games/supply_chain/level1/crate_relay.py`, read by `git show`, and a copy of it placed in the scratch folder for the probes.

## Probes

Run between 19:03 and 19:05, in the session's scratch folder (a folder named `WP40-T5`), with this worktree's `spec` and `tests` on the path. Nothing was written to the repository.

| Probe | What it showed |
|---|---|
| The crate relay's close, with and without its posterior MUST, counting the update's calls | With the MUST: K_phi and the records hold 21 facts, and the decision carries 21 tokens. Without it: 0 and 0. Two calls of the update per admitted close either way |
| A demand of `None` and of `"x"` | With the MUST: refused, code failure, with one call. Without it: `TypeError` raised in `tests/support/world.py` line 331, through `declarations.py` line 796, into the game's `week_passes` |
| A week of `1.5` (shape `int`) | With the MUST: refused not admissible, naming `week` and the shape `float`. Without it: admitted, applied, and the week written as `2.5` |
| A demand changed from 6 to 40 by the disturbance at actuation | With the MUST: admitted, then stale; nothing written. Without it: admitted and applied over the new demand (the shop's backlog 16) |
| Option (a), roughly: a pytest plugin joining each update's declared reads to `phi_reads` for every move with an update, over `tests/logical`, `tests/contract_examples` and `tests/guides` | 1724 passed and 2 failed (the two WP26 pins), where the unpatched run gives 1726 passed; 14 expected failures in each |

## Calls, with their reasons

Made between 19:05 and 19:07.

| Call | Reason |
|---|---|
| The finding is a silence, not a misreading | C-P2.6 covers only an empty update. C-B5.9 builds the prior from the named conditions alone. No clause says where an admitted move's written value comes from (C-B1's Interface says only "a value"; C-B1.15 says "what was asked") |
| The pick is (a) | It alone passes every criterion. It generalises the ACE's call of WP26 16:23 and honours 15:54 ("a rig must not have to supply a refusal the contract states") |
| (a) is his, not the ACE's | It widens C-B5.9's read set and changes decisions: the probes' three admitted cases are refused or found stale under it. The brief and R-15 put a change to a read set or a decision with him. WP26's 16:23 added reads under a guard that already rested on them, so it is not a precedent for this |
| (b) is not picked | A move that writes none of its declared facts and still reads applied is the false settlement of his ruling of 30 Dec 2026, 14:30 (4.4; C-B5.25) |
| (c) is not picked | It breaks C-P1.13's placement of the shape check and computes the update twice wherever a posterior guard or the estimate (C-K3.6) needs it |
| (d) is not picked | It words a crash, which the 09:55 rule counts as a defect |
| The text is three insertions: C-P2.6, C-B5.9 and C-B5.14 | These are the smallest places. The prior is C-B5.9's, the refusal C-P2.6's, and "nothing is written until" is C-B5.14's. C-P1.9, C-P1.13, C-B1 and C-K3.6 each already say their half |
| Versions are C-P2 0.9 to 0.10 and C-B5 0.23 to 0.24 | WP40-T4 applies C-P2 0.9 and C-B5 0.23 and gates before this ruling |
| The base-defect line is item 22, for the ACE to add | Candidate section 4 stops at 21 (19 to 21 added by the ACE). The line describes the kit actuator's second run and the crash as they stand, and holds whatever he rules |
| The level 2 games keep a sensor and one posterior MUST, logged *said with effort* | This is the G2.1 fix (18:49). A sensor alone does not bring the reads to the decision. A game that coerced the malformed value in its own update would hide the defect |

## Checks

Run at 19:08 on Fri 01 Jan 2027, after staging.

- `uv run ruff format --check` on the page and on this trace.
- `uv run python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`.
- `uv run pytest tests/scripts/test_no_local_paths.py`, after `git add` of the two files by name.

**Fix round** (PM15's fresh review, with the base-defect number corrected to 22), applied at 19:20: the read-at commit corrected to `c6ce379ca`, the merge's second parent; the node's side of the omission (WP35-C8b's option (a), WP36-E3b's gap E3b-G1) added to section 1 and to the trade; the probe's reach widened to six test folders; the Versions set after WP40-T4; the base-defect line renumbered 22. The checks below were run again after staging.

Nothing was written to the contracts, the glossary, the candidate, `spec/`, `tests/` or the game folders.
