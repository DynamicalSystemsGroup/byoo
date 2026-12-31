# Hand-over: PM13 to PM14

Written Wed 30 Dec 2026, 23:14 by PM13, at the ACE's request. PM13 ran WP27 and WP28 from 14:01 on Wed 30 Dec 2026. Read `AGENTS.md`, `ORG.md`, `work-packages/driver-log.md` and `work-packages/board.md` first; this file is the state behind the board, not a replacement for it.

## Units in flight

Updated Thu 31 Dec 2026, 05:17 by PM13. WP26, WP27 and WP29 are accepted (WP27 at `47c866fd7`). WP28's units are all merged, and its closing review found no open defect (WP28-progress). No unit is in flight; the last one:

| Unit | Branch, worktree | State | Next step |
|---|---|---|---|
| WP28-U16, request 6 | merged at `4ad2f97e7` | done: reviewed, gated (rc 0, CI green) | sent to him by the ACE with the items for his sight (WP28-decisions); stand by for his rulings, no new units until then; then the applying package, scoped by the ACE, and WP28's acceptance |
| WP30 scope, the sequencing engine | `work-packages/WP30-scope-of-work.md` on `dev` | drafted 08:29 by PM13; drift review and two delta reviews clean | with the ACE for approval (WP28-decisions 08:18); then its units (spike, research, design); WP31 applies 6.1 (c), 6.7 (b) and 6.14, scoped by the ACE; WP28's acceptance waits for both |

## Order

- **Request 6 (R-10; the ACE, WP28-decisions 05:15):**
  - The fourteen findings awaiting his sitting are: S1 F1, S2 F1, S4 F2, S5 F1 (remainder), S5 F3, S5 F4, S7 F1, S8 F1, S9 F1, S9 F2, S10 F1, S12 F1, V1 and V2.
  - They are put to him as one request, in the form of requests 1 to 5. The ACE sends it with the items for his review as one sitting, at his next session.
  - The fresh review checks for leaning (today's behaviour first, no preference), the form (the check), and a real test behind each evidence line.
- **Then:**
  1. His rulings are recorded.
  2. An applying package is scoped and merged; it is the ACE's to scope.
  3. WP28 is accepted as the design acceptance (D-6).
- **The closing review's verdict stands** otherwise. Re-run it only on what the applying package changes.

## For the ACE

- **Phase 4 inputs recorded in the index's Findings table:** S1 F2, S2 F2 (c), S3's note, S4 F3, S6 F2, S9 F3, S9 F4, S10 F2, S10 F3 and couplings.md open point 9 (the acceptable-range gate's form, chosen beside S3's emit route). The per-word vocabulary sweep (WP27-U11b) is phase 4's, beside the docs site.
- **Observations from the closing review, no change:** S4's and S9's reviews are on the board but not narrated in WP28-progress; the WP27 02:44 batch row sits in the his-sight table although that line says "chief engineer's sitting".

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
