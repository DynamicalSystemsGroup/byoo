# M2 tidiness pass

The small tidiness instance that runs before each milestone PR (`breakdown.md`, "the tradespace practice"). This is the
M2 instance, run after WP5c, WP5d and WP5e are accepted and before the M2 PR (`dev` to `main`). The ACE holds it
under the mandate of 2026-12-20; the PM runs it as one or two units.

## Goal

Close the drift that the three packages' reviews and the night's decisions left between records, docs, glossary and
code, and delete cruft, so the M2 PR reads true. Nothing changes behaviour.

## Items

| ID | Item | Done when |
|---|---|---|
| T-1 | **Review rows in line with the final `--full`.** WP5c, WP5d and WP5e reviews still say "pending" or "PM to paste" in rows and summaries the final run (9508d764) closed | each such row and summary says what the pasted result shows; no other verdict changes |
| T-2 | **"Bridge" to "declared exceptions" in names.** The code name `BRIDGE_EXCEPTIONS`, the file `docs/rule-form/bridge-mapping.md` and its test `tests/assembly/test_bridge_mapping.py`, and any remaining prose that calls the mechanism a bridge (`git grep -i bridge`; the word in SCAT's own statement code may be unrelated: check before changing it) | the mechanism has one name everywhere; every reference updated; the tests pass unchanged apart from the renamed names |
| T-3 | **Small cruft named in the reviews:** the unneeded local import in `scat_tools/draw.py` `_label`; the one vacuous control in WP5c-F4's tests (make it a real control, or remove it with the reason) | done, or left with a reason in the M2 guide |
| T-4 | **Records.** `INDEX.md` has WP5c, WP5d and WP5e with their acceptance commits; `board.md` shows M2 ready; `driver-log.md` says who waits on what | each file matches the decisions rows |
| T-5 | **Glossary against the code.** Every term the three packages added is in `glossary.yaml` once, one sentence, and used in the docs with that meaning; no term names a SCAT or ANT word inside `src/byoo` (the vocabulary check) | glossary tests and `check_vocabulary.py` pass; a list of any term found drifting, fixed |
| T-6 | **Branches and worktrees.** No unit worktree or branch is left from WP5c to WP5e; scratch gate trees removed | `git worktree list` and `git branch` show only `dev`, `main` and live work |

## Kept as candidates, not done here (listed in the M2 guide)

- A gloss per status on the process instance (so SCAT's invalid-status message could follow it): a design change.
- FM-SHAPE's declared `types`: a rule declaration carries one `fields` list for all its types, so widening `types`
  would drop fields; it needs a per-type field list, a design change.
- WP5f's process mechanics (PC-26, PC-27, PC-30, PC-31, RR-23, CC-7(c), the per-action lifecycle note m1).
- The declared-exception trigger: a second pairing (ANT, WP6) declaring a rule one proposed kind would cover.

## Rules

- No behaviour change: SCAT's outputs byte-identical; SCAT's baseline unchanged (5757/26/5783); no test weakened; a
  renamed test keeps every assertion.
- Tests first where a change is code (T-2, T-3); docs-only items need the docs tests.
- One fresh reviewer on the whole pass; the merged-tree `check.sh --full` gate before the merge, through the PM's gate
  script.
- No work-package or decision ids in SCAT source; no AI attribution.
