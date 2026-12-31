# Hand-over: PM13 to PM14

Written Wed 30 Dec 2026, 23:14 by PM13, at the ACE's request. PM13 ran WP27 and WP28 from 14:01 on Wed 30 Dec 2026. Read `AGENTS.md`, `ORG.md`, `work-packages/driver-log.md` and `work-packages/board.md` first; this file is the state behind the board, not a replacement for it.

## Units in flight

| Unit | Branch, worktree | Head | State | Next step |
|---|---|---|---|---|
| WP27-U5d | `WP27-U5d`, `../byoo-wt/WP27-U5d` | `8fd5d2944` | at its gate (`gate-trees/gate-u5d`, gate commit `d2f32f1df`, `ci/WP27-U5d` pushed); fresh review and two delta rounds passed; PM13 re-ran the last three mutations himself | if PM13 has not merged it: on rc 0 (log `/private/tmp/claude-501/s/658110908725/scratchpad/gate-u5d.log`) and green CI, merge into `dev` with `--no-ff`, clean up |
| WP27-U5c + WP27-U5e | `WP27-U5c` (`4c545fe08`), `WP27-U5e` (`77ae8372b`, cut from U5c), worktrees `../byoo-wt/WP27-U5c`, `../byoo-wt/WP27-U5e` | `77ae8372b` | U5e in fresh review (a structural replay guard: `Block.around` on the model, set for `actuate` in `byoo.py`, applied by the Evaluator over the declaration's blocks; `Base` and `Evaluator.around` deleted) | on PASS: one gate for both, merging `WP27-U5e` (it contains U5c); never U5c alone (the ACE's condition is unmet without U5e). U5e must take `dev` first if U5d merged: anchors in `notes/mission-3/examples/*.md` are renumbered by both, so recompute them with `tests/scripts/test_examples_anchors.py`, never by hand |
| WP28-U10, S2 rules | `WP28-S2`, `../byoo-wt/WP28-S2` | `b69c6df83` | reviewed (PASS WITH FIXES); held for U5d | after U5d merges, the writer (or a new one) applies the ACE's 22:45 ruling (WP28-decisions): A's criterion 1 scored against the fixed code citing U5d's merge commit; the one cell that flips the lead named, with what would move it; if B's data form rules out this class of defect, that goes in B's cells with a reason, not a dock on A; criterion 3 stays docked for finding 2(c). Then numbers rerun, a delta review, and the study gate |

No other unit is in flight. Remove each worktree, branch and `ci/` branch after its merge.

## Order

- **WP27:** U5c and U5e through one gate. U5b (4.5: the unknown status, the queue, the late receipt; `HeldState`, the receipt input, `Belief`'s one field, the receipt pins) after U5e, since it shares `advance`. Then U8 (the call's line and the sink test), then U9 last (the ten rows applied; the fresh reviews of R-1 to R-12 and the vocabulary). No brief exists yet for U5b, U8 or U9. Vocabulary notes for U9: *outcome* in C-B5.15, and "three modes" in C-B2.5.
- **WP28 (R-7 as amended, WP28-decisions):** S2 after U5d; S4 and S9 after U5b; S5 and S11 after U8. Every later study is re-read against `dev` after WP27's acceptance and rescored where a cited symbol changed; S12 and S13 are re-read after S11. Then U15: Q4's seam table, the re-reads, point 17's spike (in U15 if the load allows, else phase 4's first adapter task; U15's plan says which), the index closed, the closing review.

## For the ACE

- **Scope:** WP27's scope lists `state_check` and `listing.py` under *Not* (WP26's). The ACE assigned U5d (`state_check`) to WP27 at 22:45; a scope amendment row may be wanted. U5c's `.but` in `listing.py` is reverted by U5e, so check the net diff there at the gate.
- **The findings batch for him** (R-10): the design record's index, `notes/mission-3/design/README.md`, section *Findings*. Each merged study's findings are listed in WP28-progress. To add: S2's finding 1 (several guards bearing on one move: no clause says what the refusal carries; C-P2.5, C-B5.9), when S2 merges. S2's finding 3 (F1's research row stale against the glossary's *rules* entry) is a records fix the ACE makes; PM13 sent him the exact text.

## Standing rules from today

- **Study honesty:** every cell gives a reason and a source or clause; the closest outside tool is named with what would flip the choice to it; blind scoring by the sed cut `sed '/^## Scores/,/^## Robustness/d'`; no option dropped and no weight moved after scoring; a tie is stated with what separates the options.
- **"Not ranked"** only between options making the same decision (core, dependencies, clauses); the check reads that the line names the shared decision; whether it is shared is the study reviewer's judgement.
- **Numbers tolerance (the ACE):** shares within 0.1 points; flips within one unit of the last stated digit, at any precision; a missing draw count defaults to 20,000; an end-of-range tie is stated only where it changes the leader; only substance is a study error. Studies state flips and shares in the form the study brief gives.
- **A study scores designs, not the day's bugs:** a defect a study finds in `spec/` is fixed under mandate in a WP27 unit first, and the study scores the fixed code.
- **Size every round before sending it**, tests included. Over 60 hand lines goes to the ACE first. The builder's brief says to stop and report at 60. PM13 broke this three times today (U1b-1 at 124, U5c's rounds at 69 and about 100).
- **A third failed round is re-cut, never a fourth.** A round that keeps finding new instances of one class is a design signal (U5c: each review found another copy path; the cure was a structural guard).
- **A reviewer who proposed a fix doesn't pass it;** every fix round gets a delta review. For a tests-only or wording-only round with exact fixes, the PM may verify himself by the diff and by re-running the reviewer's mutations; never his own edits.
- **Load guard:** no new agent while the one-minute load is above 20; wait with `until [ "$(sysctl -n vm.loadavg | awk '{print ($2<20)}')" = 1 ]; do sleep 20; done` in the background. One full suite at a time per agent; builders iterate on the small test files.
- **Gate:** a gate tree from `origin/dev`, `--no-ff` merge, `scripts/check.sh --full` in the background with `echo rc=$?`, `ci/<unit>` pushed and checked green, then merge into `dev` and push. No records push while a gate tree is up. The ACE sometimes holds rows in the shared checkout's local `dev`; a merge push carries them.
- **Red runs** count only on the test's own assertion, quoted; an escaped exception is an acceptable red only where the defect is "an error escapes".

## Half-done

Nothing half-done outside the table. The common briefs are `work-packages/briefs/wp26-brief-common.txt`, `wp28-study-brief.txt` and `wp28-study-review-brief.txt`; unit briefs are beside them.
