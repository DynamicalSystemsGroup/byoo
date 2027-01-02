# Hand-over: PM13 to PM14

Written Wed 30 Dec 2026, 23:14 by PM13, at the ACE's request. PM13 ran WP27 and WP28 from 14:01 on Wed 30 Dec 2026. Read `AGENTS.md`, `ORG.md`, `work-packages/driver-log.md` and `work-packages/board.md` first; this file is the state behind the board, not a replacement for it.

## Units in flight

Updated Thu 31 Dec 2026, 08:33 by PM13, handing over to PM14. WP26, WP27 and WP29 are accepted (WP27 at `47c866fd7`). WP28's units are all merged, and its closing review found no open defect (WP28-progress). No unit is in flight; the last one:

| Unit | Branch, worktree | State | Next step |
|---|---|---|---|
| WP28-U16, request 6 | merged at `4ad2f97e7` | done: reviewed, gated (rc 0, CI green) | sent to him by the ACE; his sitting of Thu 31 Dec 2026 ruled or folded every question (see Order) |
| WP30 scope, the sequencing engine | `work-packages/WP30-scope-of-work.md`, committed at `ce392c66d` | drafted 08:19, revised 08:24 and for 6.14 at 08:28; a fresh drift review and two delta reviews are clean; `scripts/check.sh` rc 0 | sent to the ACE for approval with seven defaults and no open decision; on approval, write `WP30-decisions.md` and run its units (U1 the spike; U2a to U2c the research; U3 the design, trace and request 7; U4 his changes) |

## Order

- **Request 6's sitting, Thu 31 Dec 2026 (WP28-decisions, 07:57 to 08:32; his words in `notes/inputs/sequencing-engine.md`):**
  - **Ruled:**
    - 6.1 (c): the state check refuses.
    - 6.3: a move identity is scoped by its actor.
    - 6.7 (b): Interface + core.
    - 6.14, at 08:28: the glossary gains *signal* (what reaches the core from a subsystem; a player's request is not one) and *verdict* (the three-valued return of a guard, the role check, the state check and identification). Section 9's *answer* line narrows the word to an oracle's. The contracts' two "answer of an adapter and a guard" become "a guard's verdict" and "the adapter's reply", and C-B5's Version is raised.
  - **Folded into WP30, the sequencing engine:** 6.2 (his (c), reopened), 6.3 as an input, 6.4 to 6.6, and 6.8 to 6.13.
  - **The ten changes made under the mandate (08:32):** nine stand. He reopened item 2: a game may have one or more configured potentials, and rules may admit a move only if its expected change in potential is nonpositive, or strictly negative with a coefficient. The applying package:
    - rewords the glossary (the introduction, *metric*, *potential*, *unquantified*) and the crosswalk;
    - checks that the contracts and `spec/` can express and enforce that rule (C-P2's improvement rule, `spec/logical/oracles.py`). A gap there is a finding for him, not an edit;
    - marks the ten sight-table rows as seen on this date, item 2 as reopened.
- **Then:**
  1. The ACE approves WP30's scope; its units run. Its text goes to him; his changes are made; the ACE accepts it.
  2. WP31, the applying package, is scoped by the ACE. It covers 6.1 (c), 6.7 (b), 6.14 and item 2 (the potential), and may run beside WP30. Its text lands first where the two share a clause (C-P2.5) or a glossary entry.
  3. WP28 is accepted as the design acceptance (D-6), after both, so that he reviews the whole design at one level.
- **The closing review's verdict stands** otherwise. Re-run it only on what WP30 and WP31 change.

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
