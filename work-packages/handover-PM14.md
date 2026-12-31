# Hand-over: PM13 to PM14

Written Wed 30 Dec 2026, 23:14 by PM13, at the ACE's request. PM13 ran WP27 and WP28 from 14:01 on Wed 30 Dec 2026. Read `AGENTS.md`, `ORG.md`, `work-packages/driver-log.md` and `work-packages/board.md` first; this file is the state behind the board, not a replacement for it.

## Units in flight

| Unit | Branch, worktree | Head | State | Next step |
|---|---|---|---|---|
| WP27-U5d | merged | `51cc38f2` | merged after its gate (rc 0, CI green) | none; S2 cites `51cc38f2` |
| WP27-U5c + WP27-U5e | merged | `67007d1e` | merged after one gate (rc 0, CI green) | none |
| WP28-U10, S2 rules | merged | `47dd4d60` | merged after a delta review and the gate | add S2's finding 1 to the findings batch; re-read after WP27's acceptance |

U5b (blocked by gds-core's DST-001, then re-cut by the ACE into U5b-1, U5b-2 and U5b-3, brief `work-packages/briefs/wp27-u5b-recut-brief.txt`; the WIP branch `WP27-U5b` at `296d58958` is the source of their hunks and never merges; U5b-1 merged at `f5843753`; U5b-2 merged at `e23625bc`; U5b-3 merged at `a32aa2e2`: U5b is done; U8 merged at `5949dc5c`; U9 launched by PM13, brief `work-packages/briefs/wp27-u9-brief.txt`, branch `WP27-U9`, phase 0 first; after it merges, the closing fresh reviews of R-1 to R-12 and of the vocabulary over WP27's whole diff, findings fixed forward in small units, then WP27's acceptance; WP28's S4 merged at `dd468d04` and S9 at `4b696fad`; S5 and S11 written and reviewed; S11's finding 1 (`KINDS`) fixed by WP27-U8b with the bound 480, merged at 27156878c; S5's finding 1 (no schema version on `Envelope`, C-B3.14) fixed by WP27-U2b, merged at 420d7ba2e (version 1 covers today's fields, later versions cover `schema`); S5 merged at 2489017d4; WP27-U2c (the stamper: time supplied at build, nothing re-hashes a built entry), U10 (*outcome* to *status*, contract and spec) and U11a (the vocabulary scanner reads spec, tests and the contracts and fails on no files) building; the per-word vocabulary sweep (U11b) is phase 4's, beside the docs site (ACE); then WP27's closing review of R-1 to R-12 (brief `briefs/wp27-closing-review-brief.txt`; the vocabulary review is done) and the ACE's acceptance; the WIP branch `WP27-U5b` is deleted) was launched by PM13 at the ACE's call; PM14 takes them over in flight. No other unit is in flight. Remove each worktree, branch and `ci/` branch after its merge.

## Order

- **WP27:** U5c and U5e through one gate. U5b (4.5: the unknown status, the queue, the late receipt; `HeldState`, the receipt input, `Belief`'s one field, the receipt pins) after U5e, since it shares `advance`. Then U8 (the call's line and the sink test), then U9 last (the ten rows applied; the fresh reviews of R-1 to R-12 and the vocabulary). U5b's brief is written (`work-packages/briefs/wp27-u5b-brief.txt`, phase 0 first, with a split if over 600); none yet for U8 or U9. Vocabulary notes for U9: *outcome* in C-B5.15, and "three modes" in C-B2.5.
- **WP28 (R-7 as amended, WP28-decisions):** S2 after U5d; S4 and S9 after U5b; S5 and S11 after U8. Every later study is re-read against `dev` after WP27's acceptance and rescored where a cited symbol changed; S12 and S13 are re-read after S11. Then U15: Q4's seam table, the re-reads, point 17's spike (in U15 if the load allows, else phase 4's first adapter task; U15's plan says which), the index closed, the closing review.

## For the ACE

- **Scope:** the ACE amended WP27's scope (WP27-decisions): `state_check` and `listing.py` are in, for U5d and U5e only. PM13 keeps running U5e's review and S2's rework until PM14 messages; if PM14 has not started when U5e merges, PM13 writes U5b's brief.
- **The findings batch for him** (R-10): the design record's index, `notes/mission-3/design/README.md`, section *Findings*. Each merged study's findings are listed in WP28-progress. To add in U15's Findings table (the ACE, WP28-decisions): S2's finding 1 (several guards bearing on one move: no clause says what the refusal carries; C-P2.5, C-B5.9); S4's finding 2 (a different actor's repeat, refused at the role check, ruled 20:09 and 20:14, for his sight); S9's finding 1 (C-B5.26 silent on how long a spent identity is remembered and what a repeat after that answers); S9's finding 2 (no clause says the actuation carries its player or time; C-B5.27 silent on how a late receipt names a move with no identity). S5's findings 1 (the remainder: whether item (b) names the covered fields per version), 3 (a retry after the head moved; two appends on one head) and 4 (events with no case), each a contract text change (ACE, WP27-decisions). Ruled by the ACE, not for him: S5's finding 2 (logical time inside H, the recorded time stamped outside, `Read.taken_at` for the observed); S11's finding 3 (the line shows `instant(held.n)`, the sink adapter stamps the recorded time); S4's finding 1 (the estimate is not gated, so C-B5.8 holds). Phase 4 inputs, not for him: S4's finding 3 (`Roles` has no role list), S9's finding 3 (the restart clause unexercised in spec), S9's finding 4 (PD-5's rows predate `queue` and `spent`). S2's finding 3 (F1's research row stale against the glossary's *rules* entry) is a records fix the ACE makes; PM13 sent him the exact text.

- **WP27-U5f merged** at `8bc90224`: a guard's reason is built so it cannot raise (`_shown`, `_named`), and `never_replayed`'s docstring says the guarantee is byoo's declaration's. The `isinstance` case (an exotic `__class__` or `__instancecheck__`) is a defect the ACE gave to U5b-3.
- **U5e's residual is accepted (the ACE):** the replay guarantee belongs to byoo's declaration, which every game and rig uses; U5f puts that in the docstring.

## Standing rules from today

- **Study honesty:** every cell gives a reason and a source or clause; the closest outside tool is named with what would flip the choice to it; blind scoring by the sed cut `sed '/^## Scores/,/^## Robustness/d'`; no option dropped and no weight moved after scoring; a tie is stated with what separates the options.
- **"Not ranked"** only between options making the same decision (core, dependencies, clauses); the check reads that the line names the shared decision; whether it is shared is the study reviewer's judgement.
- **Numbers tolerance (the ACE):** shares within 0.1 points; flips within one unit of the last stated digit, at any precision; a missing draw count defaults to 20,000; an end-of-range tie is stated only where it changes the leader; only substance is a study error. Studies state flips and shares in the form the study brief gives.
- **A study scores designs, not the day's bugs:** a defect a study finds in `spec/` is fixed under mandate in a WP27 unit first, and the study scores the fixed code.
- **Size every round before sending it**, tests included. Over 60 hand lines goes to the ACE first. The builder's brief says to stop and report at 60. PM13 broke this three times today (U1b-1 at 124, U5c's rounds at 69 and about 100).
- **A third failed round is re-cut, never a fourth.** A round that keeps finding new instances of one class is a design signal (U5c: each review found another copy path; the cure was a structural guard).
- **A reviewer who proposed a fix doesn't pass it;** every fix round gets a delta review. For a tests-only or wording-only round with exact fixes, the PM may verify it from the diff and by re-running the reviewer's mutations; never the PM's own edits.
- **Load guard:** no new agent while the one-minute load is above 20; wait with `until [ "$(sysctl -n vm.loadavg | awk '{print ($2<20)}')" = 1 ]; do sleep 20; done` in the background. One full suite at a time per agent; builders iterate on the small test files.
- **Gate:** a gate tree from `origin/dev`, `--no-ff` merge, `scripts/check.sh --full` in the background with `echo rc=$?`, `ci/<unit>` pushed and checked green, then merge into `dev` and push. No records push while a gate tree is up. The ACE sometimes holds rows in the shared checkout's local `dev`; a merge push carries them.
- **Red runs** count only on the test's own assertion, quoted; an escaped exception is an acceptable red only where the defect is "an error escapes".

## Half-done

Nothing half-done outside the table. The common briefs are `work-packages/briefs/wp26-brief-common.txt`, `wp28-study-brief.txt` and `wp28-study-review-brief.txt`; unit briefs are beside them.
