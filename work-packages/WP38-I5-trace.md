# WP38-I5: trace

The identity stubs, D-3 of WP38 (`work-packages/WP38-scope-of-work.md`, G3; R-5, R-6, R-8). The folder is `notes/mission-3/identity/proofs/`. Worktree `byoo-wt/WP38-I5`, branch `WP38-I5`, cut from `WP38-I1` with `dev` merged in. Times are from `TZ=America/New_York date`.

## What was read

- `AGENTS.md`; the brief, `work-packages/briefs/wp38-i5-brief.txt`, and PM15's addition from R-6; `WP38-scope-of-work.md`, whole; `notes/mission-3/identity/cases.md`, whole.
- The picks, from unmerged branches by `git show`: `WP38-I2` (T1's recommendation and proposed C-B4.3 test form), `WP38-I2b` (T1b's recommendation), `WP38-I3` (T2's recommendation, R1 and K2), `WP38-I4` (T3's and T4's recommendations).
- `spec/`: `physical/component_map.py` (`s-authority-state`), `functional/base.py` (`Who`, `decide`, `settle`, the queue), `logical/components.py` (`role_assignment`, `Custodian`, `board`), `logical/declarations.py` (`Action`, `Roles`, `GameDeclaration`), the minimal and work-queue examples. PD-7 and the physical test design's UT-15. `tests/support` (`harness.py`, `world.py`) and `tests/physical/phys_kit.py`. The precedent `notes/mission-3/research/mitigations/proofs/credentials_app.py`.

## Calls, with their reasons

| Time | Call | Reason |
|---|---|---|
| 13:10 | The file authority written in `proofs/` to PD-7's description | `spec/` describes it but builds no code (UT-15 is planned); the brief's "find where spec/ builds it" found nothing to import |
| 13:12 | The base driven through `spec/`'s components and evaluator, with `tests/support`'s emulated world and `emulated_bind` | Imports only, as R-6 asks; `emulated_bind` guarantees no real world is bound |
| 13:14 | A desk game of its own (three actions, three roles) rather than the work queue | The work queue's metrics and fixed mapping add nothing to identity; the desk varies `mu` per case |
| 13:20 | Network refused by an audit hook, not by patching the module | The prose vocabulary check lists the module's name as a section 8 word, and its allow table is in `scripts/`, outside the blast radius; the hook refuses lookups and connections without naming it, and catches them below the Python layer too |
| 13:22 | Split at the GitHub adapter; it follows in I5b | With the adapter and its tests the unit came to 682 lines against the brief's 600 |

## Size

Code and tests 427 lines, the README 68, this trace 23: 518. The GitHub adapter draft (164 lines, its six tests passing when it sat in `proofs/`) is left untracked in the worktree at `notes/mission-3/identity/i5b-draft/` for I5b.
