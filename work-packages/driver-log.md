# Driver's log (the autonomous run)

Kept by the ACE. Two lists: what is waiting for the chief engineer, and the calls the ACE made under the mandate, each
with its basis, so he can audit them at any time. His own words are quoted in the decisions files, not here.

## Re-entry (the ACE reads this first, after any compaction or restart)

0. **Mission 3** (approved 27 Dec 2026 at 16:27): `MISSION-3.md`, written in the approved glossary (`docs/vocabulary/glossary.md`, moved there by WP21-U3; the old path holds a pointer); calls in `work-packages/MISSION-3-decisions.md`. Mission 2 closed at phase 3 by A-14. **State at Tue 29 Dec 2026, 14:44:** phase 0, heading for M6. WP18 and WP19 accepted. WP20 built and merged to its freeze (L-5F at `fb11a5ca`, X = `ea7592eb`); left, in order: (a) WP20-L5R, records only, merges; (b) the ACE's acceptance of WP20 (a row in `WP20-decisions.md`, INDEX and board); (c) WP21-U3 Phase B (planned in `briefs/wp21-u3-driver.txt`, calls in `WP21-decisions.md`), then WP21's acceptance; (d) the M6 pull request for the chief engineer, a merge commit, carrying the package check's M6 list and `WP20-glossary-proposals.md`. Read with WP20: `WP20-scope-of-work.md`, `WP20-package-check.md`, `briefs/wp20-l5f-driver.txt`. **For phase 1's research sprint brief:** include `notes/mission-3/coupling-oracle-patterns.md` (his direction, 27 Dec).
1. Read this file to the end, then `board.md` (every row not `merged`), then the last ten rows of the decisions
   files of the open packages (`WP20-decisions.md`, `WP21-decisions.md`).
2. `git log --oneline -20 origin/dev` and `git worktree list` give the latest state. The decisions rows give the why.
3. The PM is an app session: **PM10** (`local_ab2e6027-7371-4cb1-866c-829e3c3a755c`, on Sonnet), which stays to M6 and then rotates. PM9 and earlier are idle and retired. Agents' briefs are under `work-packages/briefs/`. Read a PM's latest message with `list_events` (limit 10); never read a transcript whole.
4. The recurring jobs (below) live only in the ACE's session. If `CronList` lacks one, create it again.
5. Every call is recorded before it is sent to the PM: a row in the package's decisions file (time, call, basis, next),
   committed and pushed. A standing rule also gets a line under "Standing rules" here. Nothing lives only in chat.

## Standing rules (one line each; the decisions row holds the basis and his words)

- **The merge bottleneck is the gate cycle, not the units** (24 Dec 17:22): no unit merge for two hours while seven units passed review, because each gate costs about 1 h on macOS plus about 1 h 50 min on Linux CI, and cross-unit interactions are found only there. CI runs in parallel shards (WP8-CI1-S).

- **A unit that touches `packages/byoo-surface` or adds an entry package runs the surface shard (s3 + s3b) once before review** (24 Dec). Three gate reds that day came from cross-cutting tests missing from briefs (vocabulary, deploy D7, producer registration).

- **Read-only repositories are read only by file reads, or by `git --git-dir=<repo>/.git show <rev>:<path>` run from outside** (24 Dec). No `git -C <repo>`: `git status` there writes the index's stat cache. PM5 did this once in glossary-complex at 14:51, with no contents changed, and reported it.

- **Read the last completed CI run, not only the latest** (25 Dec 14:01): record pushes cancel running CI on dev, so a red can hide behind cancelled runs (dev was red from 10:14 to 14:01 on a Mission 1 close test). Each drift check reads `gh run list --branch dev --json conclusion` for the last run with a conclusion other than cancelled, and its failed jobs.

- **CI is part of the gate** (23-24 Dec, WP8-decisions): a gate passes only when GitHub CI is green on dev's merged head. The ACE checks `gh run list --branch dev` on every drift check. A milestone PR is opened only on green CI. Linux failures are reproduced in `work-packages/briefs/ci-rig/ci-linux.sh`.

| Rule | Where it is recorded |
|---|---|
| The ACE holds the gates; a PR per milestone; only the chief engineer merges to `main`, tags, releases, publishes | `MISSION-decisions.md` (2026-12-20) |
| Defects are fixed, test first, under the mandate: never a limit, a D-13 candidate or an escalation | `WP6b-1-decisions.md` 09:06 (22 Dec) |
| Unbounded echo is one class: one helper, a repo-wide test | `WP6b-1-decisions.md` (aab69b77) |
| Review triage by threat model: a raise, hang, wrong result, data loss, contract disagreement or release hazard blocks; hostile core edge cases go to named acceptance tests | `WP6b-1-decisions.md` 13:57 (84f5d080) |
| At the hosted surface every hostile finding blocks the slice that owns it | `WP6f-decisions.md` (a227e6f9) |
| Logging at the surface is by allow-list; full detail only on loopback, opt-in | `WP6f-decisions.md` (b2fb54d7, d0c6d150) |
| Gates: a partial re-gate is separate real logs, never a hand-built log; BYOO_FULL=1 for --full-only tests | `WP6b-1-decisions.md` (cdc3356f) |
| Small units: one concern, about 600 source lines or fewer; review judges the unit's own diff; findings outside it become new small units; a third failed round means re-cut | `WP6f-decisions.md` (b09e166e) |
| Gates sized to the slice: no change under `src/`, `packages/scat-tools/`, `packages/*-entry/`, `baselines/` or `uv.lock` means the fast check plus `tests/surface` under BYOO_FULL=1 | `WP6f-decisions.md` (ba9a0840), `WP6b-1-decisions.md` (8e4ff510) |
| No slice leaves dev's hosted form weaker than it is | `WP6f-decisions.md` (ba9a0840) |
| Resource cap: at load above 25 on 10 CPUs nothing new starts; at most two agent suite runs plus one gate, each `-n 2` or less; the gate first; kill only by PID after checking the command line | this file (recorded 22 Dec 18:50; given to the PM 22 Dec, about 15:40) |
| While a `--full` gate runs, other agents run single test files only, unless the 1-minute load is under 15, when one agent suite run at a time (`-n 2` or less) may go alongside; test pools take `BYOO_TEST_WORKERS` (default 4) | `WP6b-1-decisions.md` (test worker cap, 22 Dec 19:5x) |
| A delta review blocks only on its own lines and only for a raise, hang, state change, data loss, wrong result on legitimate input, fail-open security result or contract/code disagreement; other findings are follow-up items before the package's acceptance; nits never block | `WP6f-decisions.md` (22 Dec, 20:0x) |
| One gate at a time (a `--full` or a sized gate), until the test worker cap TI-1 lands; then two at a time with `BYOO_TEST_WORKERS=4` while load is under 15. TI-1's own checks run beside gate #9 (its branch honours the cap) | this file (22 Dec, 21:45; load 40 with two gates) |
| A full gate may run as parallel sharded real logs (fast stages; root suite in path shards, `test_locality.py` alone; SCAT judged alone), with a coverage check that the shards' test IDs equal the whole tree's collection; quick and sized gates shard the same way, without BYOO_FULL and SCAT (23 Dec, 00:05: a quick check took 52 minutes) | WP6b-1-decisions (22 Dec, 23:25) |
| A test of a hang or a blow-up runs the case in a subprocess with a time limit that kills it (`subprocess.run(timeout=…)`), never in-process or in a thread, sized so that unfixed code passes the limit long before it uses about 1 GB. On macOS, `RLIMIT_AS` and `RLIMIT_DATA` are not enforced | this file (23 Dec, 00:35; a runaway U17 test reached 13 GB and load 125) |
| Memory: a locality pool worker holds about 800 MB. While a full gate runs, its locality shard uses `BYOO_TEST_WORKERS=2`; reviewers run no differential or locality files; writers run single files only. The gate script holds each shard until the 1-minute load is under 15 | this file (23 Dec, 01:00; load 93 and 4.3 of 5 GB swap with a gate, two reviewers' differential runs and writers' directory runs) |
| Memory watchdog: the PM runs one watchdog for the run. Every 5 s it stops by PID any python process whose command line holds a byoo worktree or the PM's scratch path and whose resident memory is over 2 GB, and logs each stop. A differential against the old tree walk uses only inputs the old walk finishes in under a second | this file (23 Dec, 01:05; a reviewer's DAG differential reached 5.5 GB and swap 23 GB, the third memory incident tonight) |
| Full gates are batched: the next `--full` takes every unit review-passed by the time the first is ready plus 20 minutes; on a failure the owner is found per unit, and the clean units merge | this file (22 Dec, 20:00; the gate is the critical path) |
| Mutants: one per hold of a lock slot (`mutant.lock`, and `mutant.lock2` while load is under 15; the PM alone uses `mutant.lock.pm` for mutants that decide a merge; take, apply, run with a time limit, restore, release); release only a lock you took; a stuck holder is stopped by its own agent, by its PID | `work-packages/briefs/` common rules (22 Dec, 20:2x and 21:1x) |
| Every record commit runs the attribution scan (`scripts/check.sh`'s pattern, files and messages) before it is pushed | `WP6b-1-decisions.md` (gate #7, 22 Dec 20:2x) |
| After a milestone PR merges: merge `main` back into `dev`, check behind = 0 | `AGENTS.md` (9a761068) |
| Draft statuses are a success; never force progression without a declared gate | `MISSION-decisions.md`; memory |
| Reports: the critical path, blockers, rework, deferrals ("Deferred or documented instead of fixed"); a burn-down on acceptance or scope change, by package and by unit | memory; this file |
- **Gate trees live under `$HOME`** (`byoo-wt/gate-trees/`), so the container smoke's bind mounts work under Colima; a test pool that loses a worker must fail, not hang (TI-3); the watchdog's gate-tree limit is 6 GB (RSS counts fork-shared pages; WP6b-1-decisions, g23 re-run).
- **Sharded gates run with 2 workers per shard** (`gate-shards.sh <tree> <label> 2`); 4 drove the load to 62 (WP6b-1-decisions, g23 restart).
- **One value rule across the base and the surface:** exact `dict`, `list`, `tuple`, `set`, `frozenset` and scalars; a subclass is refused by its kind on every route (WP6f-decisions ac22a4f8).
- Every test run by a writer, reviewer or gate keeps failing test names and tracebacks (`-rf --tb=short` or the full log); a count alone is not evidence (23 Dec, U12f).
- Burners (CPU-load loops) run only when no gate is running; at load over 25, every writer and reviewer run pauses and only the gate keeps going (23 Dec 11:04, load 159 from memory thrash). The start bar for a heavy run is: no other heavy run of ours, and load under 20, since the machine idles at 15 to 18 with no byoo process (Zoom, Spotlight, Chrome; measured 23 Dec 11:55). Heavy runs go one at a time; each stops itself over 25. **Usable (WP6f-decisions 16:4x):** the getting-started tests (`tests/guide/test_guide_getting_started.py`, run through the installed command) are the measure of usable. **Classifier denials:** a run the auto-mode classifier denies is never retried in another form, by the writer, the PM or the ACE. It is reported verbatim and waits for the chief engineer. **During a gate** the PM runs nothing else. **Convergence (WP6b-1-decisions, 23 Dec 16:2x):** the unit list is frozen; a defect is a failure against the scope's requirements or a change from the parent on parent-accepted input; other findings go to `work-packages/future-work.md`; round 2 and later are the PM's delta check, not a new fresh reviewer; gates are batched about hourly. A hand-built-kind unit writes its accept-tests from a parent differential over a shape matrix before its fix (four units today narrowed legitimate input and failed review on it). Every brief says "quick single files only while a gate runs"; the PM checks `ps` for FULL runs before starting a gate (load 58 at 13:10). Instructions alone did not hold (load 66 at 13:35, a writer ran the domain differential beside g32), so the gate watchdog enforces it: while a gate runs, it TERMs any pytest outside the gate tree that runs a directory, `-n`, `BYOO_FULL=1`, or a file on the never-outside-a-gate list, and logs the PID and command line.
- **Prunes (25 Dec):** no case where a value is accepted is pruned; each pruned site's writer lists every later check the removed cases reach and plants one bypass per check, which must still fail a test; the reviewer re-plants independently (TQ1 briefs 1a72d6dc, 5f6e8c93).
- **Security reviews (25 Dec):** a stated threat model and a frozen list; a finding outside it goes to the ACE, never into a fix round (WP6e-U2k3, 9c5237a6). An approved requirement wins over an ACE convenience ruling (DEF-TYPEEQ, R4).
- **The macOS gate lock:** a gate takes it ahead of a single unit's pre-review shard run; a gate's Linux CI is pushed without waiting for the lock, and a gate may be stacked on an unmerged gate tree (the superset rule proves the tree under it).
- **Importers in G3 (25 Dec):** a unit that changes a test module runs every test file that imports it, by writer and reviewer alike (gate53 and gate56 reds).
- **PM rotation waits on his click:** until the new PM confirms, the old PM keeps running and keeps its hand-off line current.

## Recurring jobs (the ACE's session; create again if missing)

- **Periodic report**, at :07 and :37: from git, the board, this file and the PM's latest message, under ~200 words.
  Landed, working, waiting, calls, and what is his to decide. Correct a stalled pipeline first.
- **Drift check**, at :04, :24 and :44: is the PM working, piped, and within the rules? Silent, "pm ok", unless action is needed.
- **Step-back**, every two hours at :53: measure merges, rounds, unit sizes, load and disk. Re-cut, clean up stale
  state, rotate the PM at a quiet point. Then **refresh the two sections below and "Standing rules" in this file**.

## The mandate (2026-12-20, verbatim in `MISSION-decisions.md`)

- **Gates:** "ACE holds them". The ACE writes or approves every package scope and amendment inside `MISSION.md`, accepts
  packages on its own independent verification, revises the breakdown, and runs spikes where evidence is missing.
- **Hand-off:** "PR per milestone". The ACE opens one PR from `dev` to `main` at each milestone, with a reviewer's guide.
  Work continues on `dev` while it waits. Only the chief engineer merges.
  1. M1: D-1 (the commonality/variability record) and the breakdown planned from it.
  2. M2: the base and the SCAT pairing (D-2, D-3, D-4, D-6), WP2 to WP5e.
  3. M3: WP5f, the ANT pairing and the architecture note (D-5, D-7), and D-8 closed.
- **Still his before a PR:** an amendment to `MISSION.md` (R-10); anything that contradicts his recorded words; a
  trade-off his words do not settle; anything outward-facing other than pushes to `dev` and the milestone PRs (a
  merge to `main`, a tag, a release, publishing, settings of the GitHub repository).

## Waiting for the chief engineer

- **M3 merged** by him (PR #15, 25 Dec 09:58 New York; merge 4503eeaf); the ACE closed the loop (main merged into dev, behind 0). WP6b-1 and WP6f accepted by that merge.
- **WP6b-2 acceptance:** he chose "Accept on tests" (25 Dec, `WP6b-2-decisions.md`): G-3 is met by the guide test; his hands-on run moves to Mission 2's rebuilt guide. His act left: the merge of M4, which carries WP6b-2.
- Asked, not answered: whether to archive the idle PM4 and PM5 sessions (do not re-ask).
- To remind him at M3: the upstream scat-tools repository has no licence file; PC-30 option (b). Later: publishing on PyPI (the runbook marks his acts).

## Waiting inside the run

**Resume plan, at his approval and unfreeze (started 25 Dec 13:44: PM7 running WP9a and drafting the WP9b to WP12 scopes; the ACE's WP8 acceptance review running; recurring jobs recreated: drift check :04/:24/:44, report :07/:37, step-back every two hours at :53)** (`MISSION-2-breakdown.md`): record the approval verbatim in `MISSION-2-decisions.md`; start a fresh PM (dismiss PM7's stale card first) and stop PM6; recreate the recurring jobs; the PM restarts the watchdog and gate guard and runs WP9a (gate62 for the parked six, then CLI-NAME) while the ACE runs WP8's acceptance review; scope WP9b, WP10, WP11 and WP12 (they start together once approved); open M4 on green CI. No code of the base changes before the detailed design is accepted (R-13); the architecture review (M5) is his.

**Unfrozen at Fri 25 Dec 2026, 13:44, by the chief engineer's approval of Mission 2 ("Approve, lift freeze"); the resume plan above runs. Was FROZEN at Fri 25 Dec 2026, 08:05, by the chief engineer's order ("a clean state for testing").** No writer, reviewer, gate or recurring ACE job runs. gate61 merged (4b4ef828), so TQ1's build is complete. Parked, each pushed with no uncommitted work, in its own worktree under `byoo-wt/`: DEF-FORM-GUARD (114c88a2), DEF-HARNESS-CHANNEL (dda4fcff), DEF-HARNESS-CLIENT (4e4709f9), DEF-MAKER-DIR (14dd2ae0), DEF-WALKER-BEARER (be52912e), WP6e-U6a (d9b1abd2); `pm-handover.md`'s hand-off line holds each one's review state. The watchdog and the gate guard are stopped; the ACE's drift check, report and step-back crons are deleted (create them again from "Recurring jobs" when he unfreezes). To resume: the PM restarts the watchdog and the guard, then takes the parked units from the hand-off line.


As of Fri 25 Dec 2026, 07:23 (step-back). The board and `work-packages/briefs/pm-handover.md` (the hand-off line) hold the rows.

| Thread | State | Next |
|---|---|---|
| M3 (PR #15) | green, mergeable | his merge; then close the loop; it is now the critical path (WP6e's runs need WP6f accepted) |
| WP6b-2 | every unit on dev; review delivered (272258d1) with an addendum (377f8b65) | his run and merge |
| gate61 (TQ1-U5b5a, the last TQ1 unit) | macOS full and ci/gate61 running | merge (PM6); then the ACE's TQ1 acceptance review |
| WP6e | every U2 binding on dev (gate59b); before any run: DEF-HARNESS-CHANNEL, DEF-MAKER-DIR, DEF-FORM-GUARD (the evaluator's up/down lock), DEF-WALKER-BEARER (digests); U3 to U5 drafts with the ACE's rulings, U6a the review skeleton in its fix round | U3 starts when M3 is on main |
| WP7's rest | waits on WP6b-2 and WP6e | |
| PM rotation | PM7's card offered (task_ca228846); PM6 runs on, hand-off line current | PM6 stops when PM7 confirms |

**Step-back Fri 25 Dec 2026, 07:23, measured:**
- Merges: 17 units in 2 hours (gate58b, gate59b, gate60). Two gates had one seam each, fixed by partial re-gates.
- Open units: about 7, against about 17 at 05:22, plus WP6e U3 to U6 and WP7's rest, which wait on M3.
- Size and rounds: no unit over ~600 own lines or on a third round.
- Load 27 during g61 with four defect writers: writer test runs told to hold until load is under 20. Disk 91 GiB free; PM5/PM6's scratchpad 2.2 GB.

**Rules and calls since 05:22:**
- WP6e preparation: the evaluator agent runs `up.sh`/`down.sh` for its own run only, under a lock, no image builds; parts no user run tests are relaxed with an FW row and the covering automated test, never claimed as met; U5 runs as the confirming pass.
- Correction: UC-2 and UC-3 are judged on one run (heavy SC-3.2); SC-3.2-agentic is supporting evidence (faee5020).
- DEF-WALKER-BEARER: service-side bearers stored as digests; M3 untouched, the fix ships in the next milestone PR.
- A PM keeps a background watcher on each CI run (gate59b sat green 20 minutes unmerged).

**Step-back Fri 25 Dec 2026, 15:23, measured (since 13:44's unfreeze):**
- Merges into dev: 13 record units (WP10 RS1 to RS7, WP11-U1 and U3, WP12-C0 and C6, with C1 to C5's fix rounds), and no code units. 100 commits on dev in 2 hours.
- Accepted: WP8 (TQ1), WP10, WP12. All four phase-1 scopes approved.
- Units (phases 0 and 1): 26 at 14:00, 31 now (5 added: DEF-HARNESS-TIP, DEF-HARNESS-FILES, WP8-O2, O2b, O2c). Left: 17 at 14:00, 15 now. Remaining is going down, slowly, because phase 0 added defects as fast as it closed them.
- Gates: gate62 started 14:23, was red on macOS and on Linux (U6a's skeleton tripped a future-work check; Linux sandbox tests asserted macOS's refusal), and was fixed with reviewed partial re-gates. Its macOS re-gate is green, and its Linux CI is still running at this step-back: cycle time already over an hour. gate63's four units (CLI-NAME, WP11-U2, WP8-O2, DEF-HARNESS-FILES) are ready.
- Rounds: DEF-HARNESS-FILES had one failed review, then passed the PM's delta check. The harness tip had three red rounds inside one unit (escaped forms), not failed reviews. No unit is on a third failed review, so none is re-cut.
- CI: dev was red from 10:14 to 15:02 on the first mission's close test, hidden behind cancelled runs. Fixed at 4cdb07b4; green on 7bb9dfc9. The drift check now reads the last run not cancelled.
- Load: peaked at 25 (13:58, the ACE's WP8 review suite run), under 10 since. Disk: scratchpad 60 MB.

**Strategy and calls:**
- Working: records units with fresh review and push-after-review land fast and clean. Phase 1 is one acceptance (WP11, after gate63) short of done.
- Not yet working: phase 0's critical path. No code has merged since the unfreeze, and each defect unit's review finds more defects. Rule: new finds become their own unit, off the critical path (WP8-O2b, O2c), and never grow a unit in review; known fail-closed defects may ride a gate if the next gate fixes them (gate62's surrogate defect, fixed in gate63).
- Gate63 starts as soon as gate62 merges; WP8-O2b and O2c join it only if reviewed by then.
- RS6 confidentiality incident: closed, no purge (the chief engineer). A record drawn from private sources is never pushed before its confidentiality review passes.
- Stale state cleaned: 30 local branches already merged into dev deleted. RS6's failed branches are gone locally and remotely. Worktrees: 12, every one a live unit or the gate tree. The idle PM sessions (byoo-pm, PM5, PM6) stay as they are: archiving them is the chief engineer's choice, and he has passed over it.
- PM rotation: PM7's context is large (about 3,400 messages). Rotate to PM8 by draining at the first quiet point after gate63 merges, which is also phase 0's end once WP9b lands. PM8 takes WP9b, then phase 2.

**Step-back Fri 25 Dec 2026, 17:23, measured (since 15:23):**
- Merges into dev: gate62 (6eb1b91b, 16:06), the six parked units with the harness tip. 20 commits on dev in 2 hours, mostly records.
- Accepted: WP6b-2, on its tests (the chief engineer, e7d2258e).
- Directions 55 to 57 (no `byoo-surface`; a minimum viable product; Mission 2 supersedes Mission 1; a small core with examples as fixtures and demonstrations), applied to the mission package with a fresh drift review's mechanical fixes (8e614795).
- Units (phases 0 and 1): 33 at 16:55 (DEF-BINDING-PINS added at gate63's red). WP8-O2d cancelled and WP8-O2b superseded (direction 56), so 31. Left: 15 at 15:23, 7 now (gate63's four, CLI-NAME, DEF-BINDING-PINS, WP9b), plus WP11's acceptance and M4. Remaining is going down: 8 closed, 2 of them by scope cut.
- Gates: gate62 took 1 h 43 min (14:23 to 16:06) through two partial re-gates. Gate63 went red on its first run (CLI-NAME broke the pass-1 pins), was re-cut without CLI-NAME, and its Linux run 51852329048 has been going 40 min, 7 of 8 jobs green (s2-domain running).
- Rounds: WP8-O2b failed three reviews and stopped (superseded, not re-cut, under direction 56). DEF-BINDING-PINS: one failed review, the fix round is in its last review, with a re-cut in place of a third round. About 456 lines, over its 250 budget, inside the 600-line unit limit.
- CI: dev's last run that wasn't cancelled is green (21:08 UTC); the later runs wait behind gate63. Load 2.2 to 2.8.

**Strategy and calls:**
- Working: the critical path now moves by subtraction. Direction 56 lets Mission 1's test defects be left as known limits named in merge messages instead of growing units. Rule: a Mission 1 test defect found from now on is a note for Mission 2's rebuilt suite, not a unit, unless it blocks M4's gate.
- Gate64 is CLI-NAME with DEF-BINDING-PINS when its review passes; WP9b follows. Then M4.
- PM rotation: PM7 is at about 4,300 messages and mostly waiting. Still drain after gate64. If gate64 hasn't merged by 19:30, drain anyway at the next quiet point. PM8 takes WP9b, M4's PR, WP11's acceptance prep, then WP13's scope under directions 55 to 57.
- Stale state: 9 worktrees, each a live unit, the gate tree or PM7's reviewer checkout. The only merged local branches are the milestone tags' branches, which stay. PM7's scratchpad is 205 MB, and it is cleaned at the drain. The idle PM sessions stay (his choice, not re-asked).
- His open question: the minimum-viable-product cut (WP13 proposes it, I cut now, or full scope). Not re-asked.

**Step-back Fri 25 Dec 2026, 19:23, measured (since 17:23):**
- Merges into dev: gate63 (083c0535, 17:26: WP11-U2, WP8-O2, WP8-O2c, DEF-HARNESS-FILES) and gate64 (3fa0e677, 19:04: CLI-NAME, DEF-BINDING-PINS, COUNT-REPO). 27 commits.
- Accepted: WP11 (98eec43f); D-1 indexed (8583a79b). Phase 1 is done.
- Units (phase 0): 7 left at 17:23; 3 added (COUNT-REPO, COUNT-BACKSTOP, COUNT-UNREADABLE, all from WP11's review); 7 merged; 3 left (WP9b on the critical path; COUNT-BACKSTOP reviewed; COUNT-UNREADABLE not started). Remaining is going down.
- Gates: gate63 about 80 min from its first run to merge, through one re-cut (CLI-NAME out); gate64 about 80 min, through one macOS red (a shared cache in a test support file) and an approved partial re-gate.
- Rounds: DEF-BINDING-PINS two failed reviews then a pass with a known limit, about 456 lines; COUNT-REPO two rounds, then landed as it stood with the rest as COUNT-BACKSTOP (the re-cut rule held); COUNT-BACKSTOP passed on its property, its other-kind find a new unit. No unit is on a third failed round.
- CI: the concurrency trap (an old run holds dev's group; every push replaces the pending run) cancelled about 15 dev runs. The last completed run not cancelled, on eea1b890 (gate63's content), is green; the run on dc1b0e98 (gate64's) is in progress. Load under 3.

**Strategy and calls:**
- Working: small units with fresh reviews and bounded rounds converge, and directions 55 to 57 cut Mission 1 work rather than adding it.
- Not working: the critical path has stalled since 19:04. PM7 drained, and PM8 cannot be started from an automated turn; its card waits on the chief engineer. Call: so that WP9b does not wait, the ACE staffs WP9b's writer now in its own worktree, and then its fresh reviewer, under the approved scope. If PM8 starts, it takes the reviewer and the rest of its brief, and is told WP9b's writer is the ACE's.
- Rule: records are pushed to dev only when no needed run is pending; the PM's handover push waits for the merge's run (PM7's lesson).
- Stale state: 2 worktrees (main, COUNT-BACKSTOP). Eleven old local branches from the first mission hold unmerged commits (TQ1-U5b3, WP6b-A14f*, WP6b-A6c-2*, WP6e-U2k, gate37, 43, 45, 46). They are kept: deleting unmerged work is not needed, and they cost nothing. PM7's guards (71346, 71347) run until PM8 replaces them. The idle PM sessions stay (his choice, not re-asked); PM7 joins them.

**Step-back Fri 25 Dec 2026, 21:23, measured (since 19:23):**
- Landed on dev: WP9b (083c6226; writer, cold review, one fix round), FRONT-RECORDS (987937b5, from WP9b's G-7), M4's reviewer's guide and INDEX rows (9a676d9e). 9 commits; no gate.
- Accepted: WP9b (3cd9396e). Phase 0's critical path is complete; M4 waits only on dev's CI on 9a676d9e (run 51873895660: 7 of 8 jobs green, s2-domain running since 20:29). The last completed green run is on e89f6b67.
- Units (phase 0): 3 left at 19:23; FRONT-RECORDS added and landed; WP9b landed; 2 left, both off M4's path (COUNT-BACKSTOP reviewed, merged with dev locally; COUNT-UNREADABLE written, 68cec556, in fresh review). Remaining went down.
- PM8 started at 21:16 (the chief engineer started its card). Its guards replaced PM7's by PID. It staffs gate65 (the two count units) and WP13's scope (draft d1dbea4d, in a fresh check).
- Rounds: WP9b one round as its scope allows; no unit near a third failed round.
- Load under 4.

**Strategy and calls:**
- Working: when no PM was running, the ACE ran WP9b itself with a writer and a cold reviewer in a worktree, and the critical path closed in about 40 minutes. Call: the ACE may staff a critical-path unit directly while no PM is running, under its approved scope, with the same writer, reviewer and record rules.
- CI: a push does not cancel a run already in progress (\`cancel-in-progress: false\`); it replaces only a pending one. So records may be pushed while the run a gate needs is in progress, but not while it is pending.
- M4: the PR opens from \`milestone/m4\` at 9a676d9e when that run is green. Records landing on dev afterwards are not in M4.
- Stale state cleaned: the ACE's scratchpad from 283 MB to 39 MB (the reviewers' fresh clones). Worktrees: 4, each live (COUNT-BACKSTOP, COUNT-UNREADABLE, WP13-scope, main). The idle PM sessions stay.

**Step-back Fri 25 Dec 2026, 23:23, measured (since 21:23):**
- M4 opened: PR #35 from \`milestone/m4\` at 9a676d9e, 8 checks green, mergeable; waiting on the chief engineer's merge.
- Merged into dev: gate65 (41bf7bba: COUNT-BACKSTOP, COUNT-UNREADABLE). 13 commits.
- Units (phase 0, none on M4's path): 3 at 21:45; COUNT-CORE-EMPTY added; gate65 merged 2; 2 left, both in gate66 (COUNT-PY314 two rounds; COUNT-CORE-EMPTY one, no fixes). Gate66's Linux run has been going 40 minutes; its macOS fast tier takes about 47.
- WP13's scope: drafted, fresh-checked (2 blocking and 8 minor findings fixed), sound; not approvable while OD1, the minimum-viable-product cut, is open. Put to the chief engineer with M4's opening, with a recommendation (a).
- CI: dev's last completed run not cancelled is green (7d4090e4). Load under 3.

**Strategy and calls:**
- Lesson: the count script took five units and about four hours of review rounds on edge cases that could not change its measure. Rule (now general): when a tool's reviews start finding only cases that cannot change what it measures on a real repository, the ACE freezes its list and later reviews are bounded to that measure. Apply it at the first such find, not the fourth.
- The work now waits on the chief engineer: M4's merge and OD1. Nothing else is on a critical path. WP13's U1 and U2 would not depend on OD1, but the scope gate does not open with an open item, so phase 2 does not start on a partial approval.
- Stale state: 5 worktrees, each live (gate66's tree and its two units, WP13-scope, main); cleaned when gate66 merges. Scratchpad 39 MB. PM8 is fresh (started 21:16) and idles after gate66; no rotation. The idle PM sessions stay.

**Step-back Sat 26 Dec 2026, 01:23, measured (since 23:23):**
- Merged into dev: gate66 (14dc6f6e: COUNT-PY314, COUNT-CORE-EMPTY), partial re-gate, macOS fast tier 47 minutes, Linux green. 3 commits.
- Phase 0 units: 0 (from 2). The count script's list is closed.
- Open: M4, PR #35, green and mergeable, waiting on the chief engineer's merge; WP13's scope, waiting on OD1 (the minimum-viable-product cut). No other unit, review or gate is open.
- CI: dev green on 54b0d786. Load about 2.

**Strategy and calls:**
- Remaining went to zero; phase 0's work is done except his merge. Nothing can be started without him: WP13 needs OD1, and nothing else in phase 2 precedes WP13.
- Stale state: 2 worktrees (main, WP13-scope, both live); no \`ci/\` branches; scratchpad 38 MB. PM8 is idle with its handover written (54b0d786); its two guards (pids 66231, 66235) run. No rotation now: the phase-boundary drain comes when M4 merges, and a fresh PM for phase 2 is proposed then, so phase 2 starts on a clean context.



**PM rotation** is done by **draining**: the old PM starts nothing new and only finishes, gates and merges its in-flight
units, while a fresh PM, briefed from `work-packages/briefs/pm-handover.md`, the board and these records, starts every
new unit. The old PM is stopped when it holds no unit.

**Measuring sizes:** a stacked branch's diff against dev includes its base. Measure a unit's own size against its
base, not against dev.

From 22 Dec, the ACE's calls are recorded as rows in the packages' decisions files, not in the table below.

## Calls made under the mandate

| When (New York) | Call | Basis |
|---|---|---|
| 2026-12-20 07:15 | The PM drafts scopes through bounded scope agents and the ACE approves them. This departs from the scat-tools loop, where the ACE writes them, to keep the ACE's context small | `ORG.md`, "The loop"; the tradespace practice (`PM-BRIEF.md`, "Then") |
| 2026-12-20 07:15 | scat-tools is read in place at `ae1ba7d` (a reference checkout outside this repository) for D-1. Bringing its code and history into byoo is done when the breakdown says what is brought, not in WP0 | The approved default ("history kept where practical"); D-1 decides what is mechanism; negative edits (no unread cargo in the tree) |
| 2026-12-20 07:17 | WP0 scope approved, with two amendments: reference checkouts by local clone (no write to the supervisor's repositories); attribution check aimed at AI attribution only | `WP0-decisions.md`; the PM's report that `git worktree add` writes into the source repositories' metadata; false positives of the bare phrase "generated by" |
| 2026-12-20 07:17 | WP1 scope approved, with three amendments: local numbering; R-3 on string literals; no dependency added by the check scripts | `WP1-decisions.md`; common words ("code", "plan", "report") make a substring check unsatisfiable |
| 2026-12-20 08:02 | WP0 accepted; WP1 accepted, with dispositions of its open items (G-7 to a spike; STAGE_TOOLS split: stage-to-tool map is process content, refusal is mechanism; `docs/d1-parts/` kept as evidence) | Independent runs at 19acb02 (check.sh, check-refs.sh, run_all.sh 10/10); `WP0-decisions.md`, `WP1-decisions.md` |
| 2026-12-20 08:02 | AC-4: waivers act on soft-constraint flags, not state-space membership, so they are not coupling constraints; mission R-11 unchanged. For his review at M1 | Glossary ("state space"); D-1 G-4, G-10; ant-rdf refuses Tier-1 waivers |
| 2026-12-20 08:02 | Test-first evidence required in implementers' reports from WP2 on | WP0-review process note; mission R-9 |
| 2026-12-20 08:15 | The breakdown: carve the base out of imported SCAT (WP4 import, WP5 behaviour-preserving extraction); contracts designed for both pairings in WP3 because mission R-5 forbids changing the base for ANT; trade studies (WP2) before dependent code | `breakdown.md`; D-1 §1, §11; approved defaults; mission R-4, R-5, R-9, R-12 |
| 2026-12-20 08:15 | AC-10 moved to `notes/directions/` as outside the mission | D-1 §9.1; mission non-goals |
| 2026-12-20 08:15 | Milestone PRs come from a branch cut from `dev` (`milestone/m1`), so work continuing on `dev` does not enter the PR under review. A departure in form from "main receives only merges of PRs from dev": the branch is `dev` at a commit | The mandate ("work continues on dev while each waits for him") |
| 2026-12-20 08:15 | WP2, WP3, WP4 scopes approved; WP4 OD1 = carry only the files SCAT's suite reads; two verification tiers (`check.sh` fast, `check.sh --full` with SCAT's suite at the merge gate and in CI) | `WP2-decisions.md` to `WP4-decisions.md`; mission R-4; tradespace's tiers (`notes/verification-strategy.md` there) |
| 2026-12-20 09:00 | The PM was running in waves (finished units unmerged for up to 35 minutes; one agent working). Directed: a pipeline, merge on pass, dispatch on clearance, 4 to 8 agents working; added to `pm.md` | The chief engineer's observation (08:59); the PM's transcript: ~20 background dispatches with unit contracts, but dev unchanged since 08:15 |
| 2026-12-20 10:22 | WP2, WP3, WP4 accepted. TS-1: pySHACL as is, a declared rule form only where the SCAT port shows shapes fall short. C-1 to C-16: recommended defaults. AC-1, 2, 3, 6 to 9: within the mission | ACE runs at a1469a3a (`check.sh`, `docs/contracts/check.py`, `check_studies.py`, all rc 0); `WP2-decisions.md` to `WP4-decisions.md` |
| 2026-12-20 10:22 | D-6 (TS-2 to TS-4) held for a converter spike (WP2b) before it goes to the chief engineer: the clean option removes SCAT's hand editing (a mission non-goal), the other rests on an unmeasured converter | `docs/trade-studies/joint-consistency.md` (joint verdict) |
| 2026-12-20 10:41 | WP2b, WP5a, WP5b scopes approved. WP2b measures both byte-exact and canonical round trips and reports the first-conversion diff; structure-only store as main case. PC-19 and the coupling build deferred to part (c). WP4-F1 (platform skip counts; contracts check in the fast tier) merged as a fix against accepted decisions | `WP2b-decisions.md`, `WP5a-decisions.md`, `WP5b-decisions.md` |
| 2026-12-20 12:51 | D-6 taken to the chief engineer with the WP2b readout; he chose (iv-a). TS-2 to TS-4 recorded accordingly; WP5 part (d) will build the record command, the reconciliation check and deterministic tellings in the export | `MISSION-decisions.md`; `docs/d6-converter-readout.md` §6 |
| 2026-12-20 13:50 | WP2b accepted, gaps G-1 to G-5 accepted as is. PM nudged three times since 12:19 for finished units left unreviewed; the PM can report only by ending its run and reads messages only between steps | `WP2b-decisions.md`; board and worktree tips at 12:19, 12:50, 13:20, 13:49 |
| 2026-12-20 15:49 | WP5b accepted; gaps G-1 (CI, fixed by WP5a-F1), G-2 (no template moved: none is domain data), G-3 (counts, baseline rule) dispositioned. ACE ran reviews and merges for WP5a-U2, U3, WP5b-U4, U6 while the PM was idle; baseline rule for guard cases of new scat_tools files; TS-1 trigger not met (23 of 31 plain) | `WP5b-decisions.md`, `WP5a-decisions.md`; `gh run list` (6aa27be6 success) |
| 2026-12-20 16:15 | WP5c, WP5d, WP5e scopes approved. Signatures, plan mode, atomic apply (PC-26/27/30/31, RR-23) go to a further part WP5f, not a mission amendment. R-11 units into WP5c. One record-id rule for WP5c and WP5d. SCAT's runtime switch to the base engine is an engineering choice, weighed later on evidence | `WP5c-decisions.md`, `WP5d-decisions.md`, `WP5e-decisions.md` |
| 2026-12-20 16:46 | M2 boundary set by the chief engineer: M2 closes after WP5e; WP5f (signatures, plan mode, atomic apply) is the first package of M3 | `MISSION-decisions.md` |
| 2026-12-20 16:47 | Roles split for WP5c to WP5e: PM4 dispatches implementers and keeps the board; the ACE dispatches reviewers and runs the merge gate. Basis: four stalls today (finished units unreviewed 12 to 120 minutes) because a PM idles while its agents run and reads messages and hand-backs only between its own steps; every unit the ACE gated merged within minutes of passing | worktree tips and subagent timestamps at 12:19, 12:50, 13:20, 13:49, 16:46 |
| 2026-12-20 16:54 | The PM moved to its own session ("byoo-pm") for WP5c to WP5e, per the chief engineer; it runs the merge gate again (supersedes the 16:48 split). The six units the ACE's reviewers were already reviewing (WP5c-U0, U1, U2, U7, U8; WP5d-U0) are gated by the ACE; PM4 (subagent) stands down after WP5d-U1 and U2 finish; PM3 finishes WP5a | `MISSION-decisions.md`; `ORG.md` |
| 2026-12-20 17:19 | WP5a accepted (gaps dispositioned). ACE error: merged WP5c-U2 without re-running check.sh on the merged tree; the vocabulary step (wired by WP5a-U6 after U2 branched) fails on three names in src/byoo/coupling; fix unit WP5c-F1 sent to the PM; the merge gate now runs check.sh on the merged tree before any push, for the ACE and the PM | `WP5a-decisions.md`; `scripts/check_vocabulary.py` rc 1 at 7db48d5d |
| 2026-12-20 17:55 | TS-5 decided: one file per record under `.byoo/records/`; rdflib's serializer as it is with typed instants in rdflib's UTC form (departs from the study's lead W3: result not robust, the gap closes with the canonical form, reuse per R-12); Python API with a thin command | `WP5d-decisions.md`; `docs/trade-studies/ts5-*.md` |
| 2026-12-20 18:15 | TS-1 closed as A (pySHACL as is): no rule form of byoo's own; a relay of a loader verdict is a plain shape over a loader fact. WP5e re-scoped: U3 and U4 withdrawn, U5 = loader facts plus the eight shapes proven equal | `WP5e-decisions.md`, `WP2-decisions.md`; U2 and its review |
| 2026-12-21 00:17 | WP5c-U10: SCAT's bundle had been filtered to pass assembly (6 rules dropped, 2 tests loosened); caught at review; all 31 restored under a closed bridge set of three kinds; WP5e-F1 widened to map them | `WP5c-decisions.md` |
| 2026-12-21 01:39 | Declared exceptions made a standing mechanism (3 kinds, each with reason, every other check applies); no new DC-10 kinds until a second pairing needs one (trigger: ANT in WP6) | `WP5e-decisions.md`; `docs/rule-form/bridge-mapping.md` (renamed in the M2 tidiness pass (T-2) to `docs/rule-form/declared-exceptions-mapping.md`) |
| 2026-12-21 07:20 | WP5c and WP5e accepted at 9508d764 (ACE, under the mandate); WP5d follows when its review package merges | `WP5c-decisions.md`, `WP5e-decisions.md` |
| 2026-12-21 07:25 | M2 tidiness pass scoped (T-1 to T-6: review rows, one name for declared exceptions, small cruft, records, glossary, branches); design candidates listed, not done | `work-packages/M2-tidiness.md` |
| 2026-12-21 07:53 | WP5d accepted at 96caa337 (ACE, under the mandate); M2's packages are all accepted; the tidiness pass runs, then the M2 PR | `WP5d-decisions.md` |
| 2026-12-21 08:30 | Mission amendment 1 approved by the chief engineer: two registries (three process ontologies with when-and-why attributes, three domain ontologies), the nine-pairing matrix, couplings codified where a pairing needs them; M3 re-cut (WP5f, WP6, WP6b, WP7) | `MISSION-decisions.md`, `MISSION-amendment-1.md`, `breakdown.md` |
| 2026-12-21 08:54 | WP5f scope approved (ACE, under the mandate): OD1 (a) (the action declaration; a signature is an attestation attachment; PC-26 keeps its name), OD2 (a), OD3 (b), OD4 (a), OD5 (a), OD6 (a) (contract changes within the mission, by the WP3 C-10 precedent; PC-30 unchanged, (b) noted for the chief engineer) | `WP5f-decisions.md` |
| 2026-12-21 09:36 | **M2 accepted by the chief engineer**: PR #2 (`milestone/m2` at cc1e9b28) merged into `main` by mzargham at 14:36 UTC, merge dc76a3c8; CI green on both checks. M3 continues (WP5f in progress) | PR #2 |
| 2026-12-21 11:47 | Gate lapse caught (ACE drift check): WP5f-U2 was merged on a `--full` gate of a tree without U4, which merged during that gate, plus a fast check. A `--full` on the dev tip 48a44edf (U4 + U2 + C2) is running. Rule added: when dev moves during a gate, the merged tree is re-gated before merging | PM report; `WP5f-decisions.md` |
| 2026-12-21 12:28 | The re-gate of the dev tip 48a44edf (U4 + U2 + C2) passed: rc 0, root 2200 passed and 4 skipped, SCAT 5757/26/5783 equal to the baseline. The WP5f-U2 gate lapse is closed | PM report |
| 2026-12-21 15:12 | **WP5f accepted by the ACE** at 0468ff6e on its own `--full` (rc 0, root 2393 passed and 0 skipped, SCAT 5757/26/5783) and the review. M3 continues: WP6 (ANT), then WP6b, then WP7. Its scope draft is with the ACE. The koi case data, which names real people, waits on the chief engineer before it is copied | ACE |
| 2026-12-21 15:36 | Chief engineer: koi is kept as published, not pseudonymised; structures borrowed from the private DSG case must be pseudonymised, ideally as synthetic data of the same form (`WP6-decisions.md`) | chief engineer |
| 2026-12-21 15:41 | **Paused at the chief engineer's request** (relocating; he resumes in a few hours). Nothing running and nothing uncommitted, except U0's untracked `REVIEW-NOTES.md`; `board.md` at a4fa43cd holds the heads. WP6-U0 `ff627adf`: snapshot with koi, `tests/ant` 10 passed; its next steps are a fast check, a narrow re-review, a merged-tree `--full`, then merge. WP6-U1 `5e8bf526`: design in `HANDOFF.md`, next tests first. WP6-U2 `6bdf2c00`: tests red until `process.py` and `attributes.py` are written. No WP6 agent read `dsg-ant-private`. The ACE's reports and drift checks are stopped and restart on resume. **On resume:** the ACE messages the PM, which resumes U0's gate path and then U1 and U2 | ACE |
- Mon 21 Dec 2026, 20:25: WP6c accepted by the ACE at 2db20664 (fast check rc 0; review R-4 and R-6 complete). Leftovers F-8, F-8b to WP6e; F-9 to WP6d. WP6d's scope can start.
- Mon 21 Dec 2026, 22:02: WP6d accepted by the ACE at f7e980ca (fast check rc 0; 0 problem cells). UC-5 and E-4 leftovers to WP6e.
- Tue 22 Dec 2026, 02:18: WP6 accepted by the ACE at ebf254db (own `check.sh --full` rc 0: root 2888 passed, 0 skipped with the clone set; SCAT 5757/26/5783 equals the baseline). Needs routed to WP6b and WP7. WP6b's scope can start.

**Step-back Sat 26 Dec 2026, 03:23, measured (since 01:23):**
- The chief engineer merged M4 (6fcc98f9, about 02:3x); main merged back into dev (e883d48e), behind 0. Phase 0 closed. PM8 drained; OD1 answered (a) on one question; WP13's scope approved (e4688db7); PM9 started from the ACE's card.
- WP13 in about 45 minutes of PM9's time: 7 units (U1 to U6 and WP13-TIDY, added from U5's review), all written and passed fresh review. Sizes: U1 223 lines, U2 318, U3 336, U4 287, U5 209, U6 366, TIDY 4. Rounds: U1 one note round; U2 failed round 1 on one citation, then passed; U3, U4, U5 and U6 one fix round each; TIDY failed round 1 on a citation PM9's brief introduced, then passed. No unit near a third round.
- Merged into dev from WP13: none yet. Gate68 (U1 to U4) has its macOS fast tier about 22 minutes in, Linux 5 of 8 green; gate69 (U5, TIDY, U6) Linux running, resting on gate68's fast tier. 15 commits on dev.
- Load about 5; dev's CI: run on 5d8062a8 in progress.

**Strategy and calls:**
- The parallel start (U2 to U4 from U1's reviewed commit, U5 from a merge of U1 to U4) worked: writing ran ahead of the gates, and the gates are the critical path now.
- ACE calls this window: the clone rule spelled out in every brief (U3's writer ran commands inside \`gds-core\`; nothing written); robustness checks bounded to a rerunnable method and flip points; gate67 folded into gate68 (two fast tiers were halving each other); gate69 rests on gate68's fast tier (its diff is under \`notes/\`, which no test reads). One lapse: the robustness call was sent a moment before its record was pushed; the record says so.
- Rule: one macOS fast tier at a time; a records-only gate under \`notes/\` rests on the previous gate's fast tier.
- Stale state: 10 worktrees, all live (gate68, gate69, U1 to U6, TIDY, main); cleaned as the gates merge. Scratchpad 38 MB. PM9 is fresh (since about 02:45); no rotation. The idle PM sessions stay.

**Step-back Sat 26 Dec 2026, 05:23, measured (since 03:23):**
- Merged into dev: gate68 (U1 to U4) and gate69 (U5, TIDY, U6) at 3d7f3b11, 14 files, 1,745 lines; gate70 (WP13-TIDY2) with the acceptance review at 259ac2a2. Gate68's macOS fast tier: 27,373 passed, about 48 minutes; Linux runs about 50 to 60 minutes each.
- WP13: 8 units in all (U1 to U6, TIDY, TIDY2), each one fix round, none near a third. Acceptance review written and re-checked: accept, G-4 (dev's CI) the only gap; run 51931702038 on 41786685 in progress.
- WP14: scope drafted (138 lines), fresh-checked READY (6 minor fixed); the ACE split U5r out of U5. Approval waits on WP13's acceptance.
- Remaining is going down: WP13 from 7 open units to 0 open, acceptance pending on CI.

**Strategy and calls:**
- What cost time: record pushes cancelled the run acceptance needed twice (259ac2a2's by the ACE, 7957c8b0's replaced in turn). Rule: once an acceptance's CI run is pending, no one pushes to dev until it starts; a push while it is in progress is safe. Acceptance reads the run on the latest head whose diff from the accepted work is records only.
- ACE calls: gate69 on gate68's fast tier; the units' four items; the recommendations logged; acceptance reads the accepted head's run; U5r.
- Stale state: 1 worktree (main) plus PM9's `WP14-scope` already merged; scratchpad 38 MB. PM9 since about 02:45, carrying WP13 and WP14's scope: rotate it at WP13's acceptance, before WP14's U1, so WP14 runs on a fresh PM.

## Step-back, 26 Dec 2026, 07:23 (ACE)

**Measured, the last two hours (since about 05:3x):**
- Merged into dev: WP14 U1 to U4 (gate72, e87818d5). PM9 drained at 06:45; PM10's card unstarted, so the ACE staffs WP14's units directly under the mandate (dc2cb47e).
- Units since: U5 (163 lines, 2 rounds), U5r (+19/-16, 1 round), WP14-TIDY (+32/-33, 2 rounds; its block was the brief's), WP14-TIDY2 (+6/-6, 1 round), U6 (301 lines, in review). No unit reached a third round; no re-cut.
- WP14: 9 units (seven scoped, TIDY and TIDY2 added for WP14's own defects); 8 written and passed or in review, 4 merged. Remaining is falling.
- Gates: gate73 (U5) superseded by gate74 (U5, U5r, TIDY: 16b6e7c4, ruff clean, 38 record tests); gate74's Linux run started about 07:16, shards still running at 07:23. Gate73's run cancelled by the ACE at 07:23 to free runners.
- CI: dev's last completed run is green on 4c636cb3 (06:06); every later dev run, all on records-only heads, was cancelled by a later records push (the ACE's own, six times). Load about 3.

**Strategy and calls:**
- What cost time: records pushes replacing dev's pending run. Rule (restated, binding on the ACE): records are committed at once but pushed only while dev's run is in progress, never while it is pending, so a run completes.
- ACE calls: U5's rulings (versions minor before 1.0; no identity-filled parameter; no new declaration forms; derived kind as a property only); the role stays in the envelope (TIDY); TIDY2 for three contract lines U6 found (defects fixed, not documented).
- Stale state cleaned: gate73's worktree, branch and ci/gate73 removed; U5 and U5r worktrees removed (their branches stay until merged). Remaining worktrees: dev, gate74, WP14-TIDY, WP14-TIDY2, WP14-U6. Old local branches gate37, gate43, gate45 and gate46 are not ancestors of dev and are kept. Scratchpad 38 MB.
- Sessions: no PM running; PM5 to PM9 idle. The ACE's own context is the one to watch; WP14 is near its end (U6's review, one gate, acceptance), so the ACE finishes it rather than rotate mid-package.

## Step-back, 26 Dec 2026, 09:29 (ACE)

**Measured, the last two hours (since 07:23):**
- Merged into dev: gate75 (WP14 U5, U5r, TIDY, TIDY2, U6; 184161f3, 07:54) and gate76 (TIDY3 and the acceptance review; 6bb5a3d1, 08:01). WP14 accepted at 6bb5a3d1 (53ac58d4). WP14 is done: 12 units, none reached a third round.
- Added since: seven M5 review figures (b0a39d1b), the chief engineer's indirect-reach direction in the records (7bae95a7), and WP14b, the mathematical specification he asked for at 09:05 (scope 398ecc08). Its D-1 and D-2 failed the first fresh review (53 items, about 30 corrections), were rewritten (ae04da58, 2bfcfa37) and are in their second review. That is round 2 of 3; a third failure re-cuts it.
- Remaining packages: 3 at WP14's acceptance, 4 now (WP14b added on his direction; WP15 to WP17 wait on M5). Up by scope, not stalled; the chart went to him at 09:15.
- Gate cycle: gate75 to gate76, about 7 minutes apart on records-only heads; gate76's Linux run green.
- CI: dev's last completed run is green on 606d63cd. The run on 53ac58d4 has been in progress since 13:35Z, one shard (s2-domain) still running after about 45 minutes, within recent runs' 50 to 85 minutes. The run on b0a39d1b is pending. Load about 3.

**Strategy and calls:**
- The CI push rule, sharpened. A push replaces only the pending run, never the one in progress. So while a run is in progress, pushing is safe even with a pending one queued: the pending run is replaced by a superset head, and the run in progress completes. The ACE's background job that waited for b0a39d1b's run to start held five records commits unpushed for about 40 minutes, against the rule that a call's record is pushed before the call is sent. It is stopped, and the commits are pushed now. The rule: push records whenever dev has a run in progress; hold only when the newest run is pending with none in progress.
- WP14b is written by the ACE, as its scope's default says, and reviewed fresh. The first review's failure came from too little reading of the contracts' detail (C-B5.3 to C-B5.15, C-B1) before writing. The rewrite read them first.
- Stale state: one worktree (dev). Local branches TQ1-U5b3, WP6b-A14f, WP6b-A14f1, WP6b-A14f2, WP6b-A6c-2-wip, WP6b-A6c-2a, WP6e-U2k and gate37, gate43, gate45, gate46 are local-only and not merged by ancestry (Mission 1 work landed by other merges). They are kept, unchanged since the last step-back: deleting them would lose commits that are not on the remote.
- Sessions: no PM running. The ACE's context is the one to watch. WP14b is small and near its end, so the ACE finishes it rather than rotate.

## WP14c started, Sat 26 Dec 2026, 10:49 (ACE)

**Re-entry.** WP14c (the functional architecture candidate, a sub-mission) was approved by the chief engineer at 10:48 (`WP14c-decisions.md`). The scope is the anchor: `work-packages/WP14c-scope-of-work.md`. Its acceptance is his, not the ACE's. The ACE drives directly with activity agents (no PM session; one may be offered). Report to him only at the gate, to offer a PM, or when the problem must change.

**Unit plan** (each unit small, reviewed fresh before merge; trade studies under `notes/mission-2/functional/trades/`):
1. T1: the encoding's form (SysML v2 via `sysml-toolkit` and OpenSysML, `gds-core`, typed Python), spiked in a scratch uv project; then the `spec` dependency group in byoo.
2. D-1 `conceptual.md` (statement ids) and D-3 `glossary.yaml` with its generator and R-2's test, from WP14b's glossary.
3. D-2 `spec.md`, rebuilt from `math-spec.md` on the rulings (Δ-1, Δ-2, Δ-3, Δ-6, Δ-12, Δ-16 with OD6's verbose mode, Δ-18, null parts), in sections.
4. D-5 `spec/functional/`: types, blocks, ports, wires, tiers; tests R-4 to R-6; the GDS translation (R-7).
5. Worked examples with instances (minimal, letter-of-support, two catalogue classes) for R-11; D-4 requirements with R-8; D-7 figures with R-9; the synthetic game instance with R-10.
6. D-8 the case; R-13 derivation trials; full fresh review; D-10.

**Tool clones** (fresh, apart from the read-only references): scratchpad `tools/sysml-toolkit` at 15baacf, `tools/OpenSysML` at 94e7718e7d.

## Step-back, Sat 26 Dec 2026, 11:23 (ACE)

**Measured, the last two hours (since about 09:25):**
- On dev: 34 commits, nearly all records: WP14b's last fixes and acceptance (10:27); the chief engineer's framing, the sub-mission and its definition of done; the WP14c scope through its decision loop (OD1 to OD6, two fresh reviews of the scope) to his approval at 10:48.
- WP14c units since 10:48: D-1 conceptual architecture (merged); T1 encoding-form trade study (merged, an ACE call: typed Python, checked by gds-core); E1 the framework (867 lines, one review round, pass with fixes, merged); S1 spec sections 1 and 2 with the binding glossary (about 2,400 lines, 1,426 of them glossary data; one review round, pass with fixes, fixes in progress). No unit near a third round.
- CI: dev green on 9d82020f (run about 31 minutes). The run on 16f0ed60 in progress since 15:58Z; 0953b62c pending (the first code-path change, the `spec` dependency group). Load 1.3.

**Strategy and calls:**
- Working: a writer and a developer in parallel on disjoint files, each unit reviewed fresh; both reviews found real defects (the YAML base-60 times; f's domain; G-005's block-level limit; tiers on ports and types).
- Rule for the next spec units: about 400 lines of prose each, the glossary grown inside the same unit. S2: couplings as cross terms, and one step as blocks and wiring rules with tiers (the contract E2 implements). S3: the influence diagram and its DAG, the game reading and analysis conditions. S4: departures, correspondence, the case.
- Remaining: packages flat at 4 (WP14c, then WP15 to WP17 re-planned after it); inside WP14c 3 of about 12 units merged, one in fix round.
- Stale state cleaned: the scratchpad from 1.5 GB to 93 MB (the spike's environment and binary, and the OpenSysML clone, re-clonable at 94e7718e7d). One worktree. No PM session running; none needed while the ACE drives. The ACE's own context is the one to watch.

## Step-back, Sat 26 Dec 2026, 13:23 (ACE)

**Measured, the last two hours (since 11:23):**
- On dev: 26 commits. WP14c units merged, each after a fresh review:
  - spec: S1, S2 and S3 (sections 1 to 6);
  - code: E2 (byoo's step as code), E3 with E3b (the influence map, completeness both ways), E4a-1 (the evaluator), E4a-2 (the minimal example), E4e (base fills: losses refusal, merged reads, entries with envelope and content hash), E4b (the letter-of-support class), E4d (the synthetic game instance, R-10);
  - D-4 (the requirements table);
  - three rounds of spec clarifications found by running the step.
- The chief engineer's rulings: 12:09 (the base admits bad games) and 12:29 (gates on measured losses, as a coupling). Both are applied.
- Rounds: E3 failed two rounds; its correct part merged, and the rest was cut forward as E3b, which passed. E4a-1, E4b, E4d and E4e each passed on round 2, after fixes. No unit reached a third failed round, so no re-cut.
- Gate cycle: a fresh review takes 2 to 4 minutes; a fix round 2 to 5 minutes; a unit from brief to merge about 20 to 40 minutes.
- Sizes: units of 650 to 730 lines (letters 733, game 731), over the guide. Accepted, because the excess is checks, not padding.
- Open: E4c-1 (requirements-traceability class) and E4c-2 (policy-amendment class, the empty role policy), both in build.
- CI: the last green on dev is 94e426ad (finished 18:09Z). A run on 511fe14c has been in progress since 18:09Z; 0e90f466 is pending. A run takes about 40 minutes, and pending runs are superseded. Load is 3.

**Strategy and calls:**
- Working: running the specification as code finds real gaps. Three base-fill defects and twelve spec clarifications came from running worked examples, none from reading. Fresh reviews found a major finding in four of the five units.
- Remaining is going down: WP14c went from 9 open items at 11:23 to 7. Those 7 are:
  - E4c-1 and E4c-2;
  - citing the new tests in requirements.yaml;
  - S4 (departures and correspondence);
  - D-8 (the case);
  - R-13 (derivation trials);
  - the full fresh review and D-10.
- New rules from slips this period:
  - In zsh, never put a file list in a variable for git add; zsh does not split it, so name each file.
  - With in-flight untracked tests in the tree, the check chain names their --ignore explicitly, so a collection error cannot hide behind a grep.
- Stale state: one worktree (dev); the scratchpad is at 94 MB; no scratch worktrees. milestone/m1 and milestone/m2 are kept as milestone records. No PM session is running or needed while the ACE drives. The ACE's context was compacted once; re-entry is from this log and WP14c-decisions.md.

## Step-back, Sat 26 Dec 2026, 15:23 (ACE)

**Measured, the last two hours (since 13:23):**
- On dev: 31 commits, 18 of them work (the rest are ACE call records).
- WP14c units merged, each after a fresh review:
  - E4c-1, E4c-2, E4f, E4g to E4k;
  - S4 and S5;
  - D-4b (requirements cite their tests), D-8 (the case) and D-10 (the review record);
  - two rounds of derivation-trial clarifications;
  - the full review's two halves and their fixes.
- Rounds:
  - D-4b, D-8 and D-10 each passed on their second round;
  - the math review had one fix round and one re-check;
  - the scope checklist had one fix round.
  - No unit reached a third round, so no re-cut.
- Gate cycle: a fresh review takes 3 to 6 minutes, a fix round 2 to 7 minutes, and a unit from brief to merge 15 to 40 minutes.
- Sizes: every unit since 13:23 is under 600 lines. The largest are E4h's docstrings (175 added) and E4i (55).
- CI: green on e54e2544 and 65eb158e. The run on the head, a95a807b, is in progress.
- `check.sh --full` is running on a95a807b in a clean worktree.

**Strategy and calls:**
- Working.
  - The derivation trials turned up 35 under-determinations over two rounds. Each is clarified or listed in 7.3.
  - Fresh reviews found 6 major seams in the math and 2 in the record; all are fixed.
  - Code governed wherever spec and code disagreed on a settled ruling (round-2 calls 4 and 5; check events; the positions-only variant).
- Remaining is going down: from 7 open items at 13:23 to 1, which is R-15 (the full check and CI green on the head). After it comes the gate report.
- Stale state:
  - The reviewer's stalled full-check run (PID 46182) was stopped by its PID. My own run on 5e18a692 was stopped and restarted on the head, because D-10 is part of the check.
  - One worktree is open, wt-final; I remove it when the run ends.
  - Local branches: m1 and m2 are milestone records, merged, and kept. The 11 others are earlier missions' unmerged work and are not this package's to delete.
  - No PM session is running, so there is nothing to rotate.
- Rule from this period: when a call would change a wire or a type that the code and tests pin, the developer stops and reports, and the ACE re-calls with the code governing. That happened twice, both caught.

## Pause point, Sat 26 Dec 2026, 15:33 (ACE)

The chief engineer asked for a graceful pause of a few hours, with a candidate functional architecture at his gate if one could be ready.

**State at the pause:**
- **WP14c, the candidate, is complete at his gate**, except for R-15.
  - The review record `work-packages/WP14c-review.md` (D-10) recommends acceptance with the readings noted, conditional on R-15.
  - The case is `notes/mission-2/functional/README.md`.
  - Every review finding is fixed. Battery: 324 functional tests pass.
- **R-15 is open:**
  - `check.sh --full` on a95a807b is running in the scratch worktree `wt-final`. Its log is `scratchpad/full_a95a807b.log`, which ends in a line `exit N` when done.
  - The Linux CI run on a95a807b is in progress. Commits after a95a807b are records only: the driver log, the decisions files and two future-work documents.
  - The SCAT suite is slow in its domain tests (real_loader), so a serial full run takes over an hour.
- **Branches:** the superseded ones are archived as `archive/*` tags (MISSION-2-decisions, 15:3x). The only branches left besides dev and main are milestone/m1 to m4.
- **Processes:** the orphaned pytest from the reviewer's stalled run (PIDs 46184 and 46188) was stopped by its PIDs. The one process left running is the full check above.
- **Agents:** all of them are idle, and nothing is in flight.

**On re-entry, in order:**
1. Read the end of `scratchpad/full_a95a807b.log` and `gh run list --branch dev -L 3`.
   - If both are green: fill R-15's slot in WP14c-review.md (the head SHA, the check's exit and summary line, the CI run id) in the R-15 row and the Recommendation. Commit, then run `git worktree remove --force` on wt-final.
   - If either fails: fix forward, rerun, and say so plainly at the gate.
2. Bring him the gate: the recommendation, the eight proposed amendments (A-1 to A-8, his to approve), and the ten readings for his attention.
3. **After his acceptance:** the logical level is next (`notes/architecture-practice.md`, level by level). It needs a scope first.
   - Draft it from WP14c's 7.3 (what is left to the logical level) and the breakdown, and check it fresh for drift and accretion.
   - It goes to him for approval if he wants it, or to the ACE under the mandate if he says so.
   - It runs overnight only on an approved scope.

## Step-back, Sat 26 Dec 2026, 17:23 (ACE)

**Measured, the last two hours (since 15:23):**
- On dev: 4 commits, all records or consolidation:
  - the archive of superseded branches as 8 `archive/*` tags, which he approved;
  - the pause point and re-entry;
  - the derivation trials' records kept in the repository.
- No new WP14c unit merged. The package has been at his gate since 15:3x.
- CI is green on the head, d5624fec (run 52005576614), and on a95a807b.
- The local `check.sh --full` on a95a807b is at 90%, with no failures.
- **One unit open, E4l:** `tests/functional/test_derivation_trials.py`, untracked and in build.
  - It turns a checker into a battery test. The checker compared each trial's wire and block tables with the code's reduced steps.
  - Reason: he asked whether the review record's "every wire recovered" was checked or assumed. It had been inferred from counts. The check now shows round 2 matches exactly and round 1 matches with the known C-K1/W-17 caveat.
- Rounds: none failed this period.

**Strategy and calls:**
- Working: the candidate is at his gate.
- His question exposed a claim resting on inference rather than a check. The fix is a test, plus an honest rewrite of the review record's passage once it lands.
- Remaining: R-15's local full check, E4l, and the record's rewrite. Then his acceptance.
- Stale state:
  - Load spiked to 57 at 16:39, from my own backgrounded test run; it was stopped by its task id.
  - Scratch copies removed (fr2_repo, d4br_copy, head_e4c2, fresh2), which leaves the scratchpad under 250 MB.
  - wt-final stays until the full check ends.
  - PM sessions PM to PM9 are idle; none is in use while the ACE drives.
- Rule: a review record states only what a named check or test verified. An inference is labelled as one, or replaced by a check before the gate.

## Step-back, Sat 26 Dec 2026, 19:23

- **Measured, last two hours:** 52 commits on dev, none merged to main. All were records or drafts:
  - the corpus audit;
  - the body-of-work review (read-only; nothing in the repository changed);
  - WP14c's audit wording;
  - WP14d scope rounds;
  - the records of his context.
- **Accepted packages: 7 of 12, flat for two hours.** WP14c is at gate preparation, and WP14d's scope has converged as a draft (convergence check: no blocker or major).
- **Rounds:** WP14d's draft has had six review passes: four rounds, a final check, the audit re-check, then convergence. Its last two passes found no blocker. No re-cut is needed.
- **CI: no completed run on dev in two hours.** Five runs were cancelled, each by the next record push. Rule: record calls are committed locally and pushed in batches. A push goes out only when a call must reach him or a gate needs CI. After the audit batch, pushes are held until a run completes on the final head.
- **Rule: his conversation is context unless he instructs** ("watercooler", and "do not take my tangents as directives"). Asides shape drafts only as marked proposals. Rows that called an aside "his direction" are corrected by the 19:0x framing row in MISSION-2-decisions.
- **Clean-up:**
  - the local branches milestone/m1 and m2 deleted, both merged to main;
  - the remote milestone branches left (his);
  - scratch copies `head` and `e4fr_mut` removed, leaving 86 MB.

  One worktree, the main checkout. The PM sessions are idle, and none is in use while the ACE drives, so there is no rotation.
- **Strategy:** it holds. The functional candidate goes to his acceptance as it stands, with FA-1 carried in WP14d (his ruling). WP14d goes to him as a DRAFT, with every item traced to its source.

## Overnight plan, Sat 26 Dec 2026, 21:22 (ACE)

**Re-entry:** WP14c was accepted and WP14d's scope approved by the chief engineer at 21:21 (decisions files). WP14d executes autonomously under `work-execution`, to good enough, and stops at his acceptance. Nothing goes to him before then except an amendment (scope-of-work section 6).

- **Order (units of about 600 lines, each reviewed fresh, fixes forward):**
  1. records: apply A-1 to A-13 to `MISSION-2.md`; cite the full check on 229400ba in WP14c-review R-15;
  2. D-10 `FA-1.md` and D-7 terms; then the board (D-1), the four boundaries (D-2), crew stations (D-3);
  3. FA-1 in `spec/functional/` with I-1 to I-5 tests (R-8, R-9);
  4. reductions of the examples to slots (R-2, R-3), rebinding (R-10), crew in the loop (R-16);
  5. the time-salient example (R-17) and the placement guide D-11 with its tests (R-18);
  6. figures D-6 with the cross-step wire fix (R-11, R-12), looked at once rendered;
  7. D-8 trace, D-9 review, R-15 on the final head.
- **Rules held:** batch pushes (one per finished unit), CI green before the gate, record times from `date`, stage named files only, no amend, the read-only repositories untouched, nothing private committed.

## Step-back, Sat 26 Dec 2026, 21:23 (ACE)

- **Merged to main:** none (his act). **On dev, two hours:** 14 commits: WP14c's audit wording, three review rounds (consistency, game theory, math), the math corrections (Propositions 1 and 3; 6.4 and 6.7 premises), and the gates' records.
- **Gates:** WP14c accepted and WP14d's scope approved by him at 21:21, about 2 h after the package went to gate preparation (19:23). **Accepted packages: 8 of 12**, up from 7 (no longer flat).
- **Rounds:** the math needed two (finding, then re-check converged); the game-theory review one. No unit reached a third round; no re-cut.
- **CI:** green on 229400ba (1h14m) and on 4c3ea5f5 (1h5m). Four record-only heads after 229400ba cancelled their own runs; acceptable, since the content was gated on 229400ba. The full check on 229400ba is at 91%, cited in R-15 by the PM when it ends.
- **Stale state:** one worktree (the main checkout); no stray processes of mine beyond the full check; review agents finished. The PM was spawned at 21:2x with fresh context, so no rotation.
- **Strategy:** holds. WP14d runs overnight under the PM, in the driver log's order, units of about 600 lines, fresh reviews, one push per finished unit.

## Step-back, Sat 26 Dec 2026, 23:23 (ACE)

- **Merged to main:** none. **On dev, two hours:** 17 commits; WP14d units U1 to U17 (about 20 units), 63 files and about 16,400 lines under `spec/logical`, `tests/logical` and `notes/mission-2/logical`.
- **Done in WP14d:** A-1 to A-13 applied; D-10, D-1, D-2, D-3 records; the FA-1 step, reads, executes and the processor pattern; five examples reduced to slots; the binding seam and emulated world; seat views; the time-salient tank (R-17); crew in the loop (R-16); the placement guide (D-11, R-18); the step figures' cross-step wires fixed (looked at by the ACE). **Left:** D-7 terms check, D-8 trace, D-9 review, R-15 on the final head. Remaining work is going down.
- **Rounds:** no unit reached a third round; no re-cut. **Sizes:** several bundles exceed the bound (cbb67f0a, 3,745 lines for three units). Rule re-stated to the PM: about 600 lines of non-test code a unit, one fresh review a unit.
- **Rework:** a security review flagged deferred-job tickets collectable across cases; fixed by binding jobs to their case (2ed4f207), the physical-level item recorded in D-2.
- **CI:** green on ec24afda, 00a6a3a7 (53m46s) and the driver-log head; running on 6a78af2e, U17 queued. No red.
- **Stale state:** one worktree; branches dev and main only; scratch 207 MB (figures and logs, kept until the review). The PM has run about 2 h with delegated units; asked to keep the board re-entry-ready and to call for rotation at a quiet point.
- **Strategy:** holds. This record is committed locally and rides the PM's next push, so as not to cancel the running CI.

## Step-back, Sun 27 Dec 2026, 01:23 (ACE)

- **Merged to main:** none. **On dev, two hours:** 10 commits; WP14d U18 to U24 (review-round fixes, the D-8 trace, D-9 review, the whole-package review's major) reached good enough at f576c5cc (00:12).
- **The extra review round (his 23:27 instruction)** at f576c5cc: 1 blocker (listing evaluation consumed the sensors' change detection), 4 majors, about 14 minors (WP14d-decisions, 00:2x). Fix units U25 to U32 are open in eight worktrees with an integration branch `WP14d-int`; none merged yet. **Rounds:** no unit at a third round.
- **Gate cycle:** WP14d good enough to its extra review's report about 30 min; the fixes since about 60 min so far.
- **CI:** green on fa77bb7a (1h24m), confirming the worker-cap fix; red on 6a78af2e and 1baf9a88 from that one guard, before the fix. Running on f576c5cc, which the fixes will supersede.
- **Remaining work:** down in content (D-1 to D-11 exist), but WP14d's gate moved back by the blocker; WP15's scope is approved and waits on it. Not flat.
- **Stale state:** nine worktrees, all live fix units; ten local branches matching them; scratch 217 MB (review evidence, kept until the gate). The PM's full check on f576c5cc is now superseded; the PM is told to stop it by its own PID and run one on the post-fix head.
- **PM context:** the PM has run about 4 h. Rotation is set for the WP14d to WP15 boundary: the board and handover are current (14f80140), and WP15 starts with a fresh PM.
- **Strategy:** holds. The extra round earned its place: the blocker broke FA-1's first invariant and no earlier review caught it.

## Step-back, Sun 27 Dec 2026, 03:23 (ACE)

- **Merged to main:** none. **dev:** 7 commits in two hours, WP14d's extra-round fixes (U25 to U33) ending at b964d757; **WP15-int:** 25 commits, not yet on dev (it waits on WP14d's full check, running from the main checkout).
- **WP14d:** the extra round's blocker and 4 majors fixed; the math re-check CONVERGED at 9a1bd504 and its new minor fixed in U33. CI green on b964d757 (40m50s); the full check there is near its end. Gate cycle from the extra round's report (00:2x) to green CI about 2 h.
- **WP15:** started 01:52 from base b964d757. S1 to S9, PD-1 to PD-10 through three review rounds (round 3 a verification pass; no re-cut); 65 cases designed, 21 executable; tests/physical 266 passed, 6 strict xfails (PD-10's remedy); deployment, component map, trace written. **Open finding for him:** core lines already 15,029 against R-12's 14,998, and the PDs add about 1,665; the net estimate (what each component replaces) is being added.
- **PM rotation:** the first WP15 PM drained at 81266267 for context size (03:0x); a fresh PM resumed from `pm-handover.md`. The WP14d PM retires after its full check and report.
- **Stale state:** worktrees: main, WP15, WP15-Uf (live); branches dev, main, WP15-int, WP15-Uf (live). No stray process of mine. Scratch kept for the morning brief's evidence.
- **Remaining work:** down; WP14d at its last check, WP15's deliverables all drafted.
- **Strategy:** holds. Rule kept: a PM is rotated when it reports a heavy context, at a committed quiet point, from a current handover.

## Step-back, Sun 27 Dec 2026, 05:23 (ACE; written Sun 27 Dec 2026, 05:53, held while WP15's full check read the main checkout)

- **WP14d delivered:** full check 29,366 passed, 5 skipped, exit 0, and CI green on b964d757; dev 5a959d28 (records) CI green. Acceptance is his, on `WP14d-review.md`, with seven defaults.
- **WP15:** all of D-1 to D-8 written, each freshly reviewed; generators reproducible; R-12 net figures over the limit on the firm basis (extras counted +1,582; excluded +247); trial revert restores dev exactly. Merged into dev (cf96c961) after its full check, pushed 05:2x; CI running there.
- **Rounds:** no third failed round in either package; no re-cut. **PM rotation:** done at 03:0x; the WP14d PM retired after its report.
- **Stale state:** one worktree (main); branches dev and main. Scratch holds the review evidence for the brief.
- **Strategy:** holds. Phase 2's logical and phase 3's physical architecture are drafted; what remains overnight is CI on cf96c961, the PM's final report, and the ACE's brief for him.

## Step-back, Sun 27 Dec 2026, 07:23 (ACE)

- **Two hours:** WP15 merged and pushed (cf96c961; full check 29,693 passed, 5 skipped, 6 strict xfails, exit 0; CI green, 37m14s); R-9 recorded (575ece96); the ACE's morning brief (`briefs/morning-2026-12-27.md`, 2b951f38). No units open; no rounds.
- **CI:** a records-only run on 2b951f38 queued 38 min with no jobs while GitHub reported Actions operational; cancelled and re-run by the ACE, then it started (8 jobs).
- **Remaining work:** flat since 06:15 by design. WP16 and WP17 depend on his rulings (WP15's R-K, the R-12 overrun, PD-8, the surface name, the CLI against single-writer stores, the deployment gaps, the WP17 fold), and WP14d's acceptance is his. Flat here is waiting on the gate, not failure.
- **Stale state:** one worktree; branches dev and main; no PM running (both retired after their reports); scratch 2xx MB kept as the brief's evidence until he has reviewed.
- **Strategy:** hold at the gate; brief him on his return.

## Step-back, Sun 27 Dec 2026, 09:23 (ACE)

- **Two hours:** no package work; work is held at his gates. Merged to dev: the interface-standards investigation (387ac7b3), the terminology proposal, the closing plan with three audits (`notes/mission-2/audits/`), and seven decisions rows recording his 27 Dec directions (08:20 to now). PR #36 opened from `milestone/m5` (75f9c741) to main for his merge: WP13 to WP15 and the investigations; `src/` unchanged.
- **Reviews:** two fresh reviews, of the interface-standards note (1 major, 4 minors) and of the closing plan (3 majors, 7 minors), all applied before commit.
- **CI:** dev runs take about 40 to 55 minutes; pushes are batched behind them. 75f9c741's run gates PR #36.
- **Remaining work:** rises by design. His reframing adds a Mission 2 close (pruning, documentation design, terminology, carve-back) and a Mission 3. Nothing is scoped until he and the ACE agree terminology and the split between the core package, the examples and the user documentation (his rule, 09:18): no autonomous run before then.
- **Stale state:** one worktree; local branches dev and main; remote milestone branches m1 to m5 kept as merge records; no PM or agent running; scratch 186 MB.
- **Strategy:** close the conversation loop with him on terms and scope, then the documentation-first close.

## Sun 27 Dec 2026, 10:15: M5 merged

PR #36 (milestone/m5) merged to main by the chief engineer at 10:05 (b19acf7a). main merged back into dev; behind count 0. Mission 2 work up to WP15 is now on main. Next: agree the glossary (the SE spine) and the split of core, examples and documentation with him before any autonomous run.

## Sun 27 Dec 2026, 11:23: step-back

- **Last two hours:**
  - 42 commits, all records and design notes.
  - One milestone merge: PR #36, by the chief engineer at 10:05. main was merged back into dev, and the behind count is 0.
  - No units open and no gates run. Autonomous work is held by his rule until the glossary and the split of core, examples and documentation are agreed.
- **CI:** the post-merge run on dev passed. Five queued records runs were superseded by newer pushes, under the workflow's concurrency rule. None failed.
- **Remaining work:** the package burn-down is flat, since nothing was accepted, but the critical path is the glossary, and it is converging. Ruled this period:
  - player, participant, agent and principal;
  - fieldsite;
  - the world model and laws of motion;
  - machinery;
  - the two principles;
  - satisficing;
  - harm bounds and recovery;
  - measure and metric;
  - logs, ledger and reporting;
  - move, actuation, observation, observability and controllability.

  The fresh draft is out with him.
- **His edits in progress:** two edits to the glossary draft are uncommitted in the working tree: "governance surface for the fieldsite", and "distributed control system". The ACE leaves them uncommitted until he finishes, and stages named files only.
- **Stale state:** none. One worktree, branches dev and main, scratch 187 MB. Background readers are finished, and no PM unit is in flight.
- **Rule:** batch records pushes. A push supersedes the queued run but not the running one, so CI is not starved. Push when a run completes, or with a batch.

## Step-back, Sun 27 Dec 2026, 13:23

- **Measured, last two hours:** 51 commits to dev, 0 merges, no units in flight (cowork on the glossary with him; no PM run). CI: 1 success (the run of 17:22Z, which took 32 minutes), 37 cancelled (superseded while queued), 2 pending, 0 failures.
- **Strategy:** working. Every ruling of his is recorded, applied and pushed within minutes. The source check is complete: every crosswalk source has been read or had its bibliography confirmed, including SEBoK v2.14, which was read in its PDF export. The queue of glossary edits was applied in one pass and reviewed fresh. The draft (73 terms) is out with him.
- **Remaining work:** going down, not flat. The queue fell from 12 items to 0. The open questions with him fell to one: his review of the draft. The term count grows only with his own additions, but it has gone from 62 to 73 in four hours. **Rule:** the glossary's term list is frozen except for terms he adds or asks for. Further changes are revisions, not new entries.
- **Rework and defects:** the cold review found ten contradictions, all fixed before he read the draft. His corrections (Markov and the ledger, session, oracle) were applied as rulings, not as rework.
- **Rule broken: batch records pushes.** 51 pushes in two hours meant 37 superseded CI runs and one completed check. CI was never red, but the gate barely sampled dev. **Rule, tightened:** commit locally as each ruling is recorded, and push at most once per completed CI run, or when he needs to read the result. The decisions file is the record; the push is only its delivery.
- **Stale state:** none to clean. One worktree. Local branches are dev and main. The remote milestone branches m1 to m5 are merged PR branches; deleting them is a repository act, his. Scratch is 8 MB. The background readers are finished, and no PM is running.

## Step-back, Sun 27 Dec 2026, 15:23

- **Measured, last two hours:**
  - 22 commits to dev, all records: his rulings and directions, and two cold reviews (the fifth, a subagent, and the sixth, a fresh session), each fixed in full.
  - No merges to main; dev is 0 behind main.
  - No units in flight and no PM running.
- **CI:** 21 runs on dev: 2 passed, 17 superseded, 2 pending. No failure in the last 30 runs; the last completed run passed (created 19:17Z).
- **Strategy:** working. Each ruling is recorded, applied, checked and pushed within minutes, while he reads the draft in parallel.
  - The fifth review found 6 slips and the sixth found 14, all small; neither found anything structural.
  - Every crosswalk definition agrees with the glossary, and every mapping direction agrees with its note.
- **Remaining work:** going down. My open queue is empty. His additions took the terms from 79 to 80 (*turn*), and the avoid list traded *turn* for *system*. What remains is his final read and approval.
- **Pushes:** about 20 pushes in two hours, again many superseded runs. Each push followed a ruling he was reading live, which the tightened rule allows ("or when he needs to read the result"). CI sampled dev twice, both green. Rule kept.
- **Stale state:** none to clean.
  - One worktree; local branches are dev and main; scratch is 8.4 MB.
  - The glossary-read session finished its read and is idle. Archiving it is offered to him, not done.
  - The remote milestone branches remain his to delete.
- **Calls:** none needed. The next step after his approval is unchanged: record it, lock the glossary, then scope the core / examples / documentation split.

## Mission 3 opens, Sun 27 Dec 2026, 16:27

- **Approved:** Mission 3 and A-14, by his words "Approve both". WP14d and WP15 accepted through A-14; Mission 2 closed at phase 3 with M5 on `main`.
- **Records:** `MISSION-3-decisions.md` started; `MISSION-2.md` edited per A-14; `INDEX.md`, `AGENTS.md` and the re-entry above point to Mission 3.
- **Next:** scope WP18, the pruning, against `MISSION-3.md` (R-1, D-1) and the code inventory (`notes/mission-3/code-inventory.md`); the ACE approves it under the mandate.

## Step-back, Sun 27 Dec 2026, 17:13

- **Measured, last two hours:** 44 commits to dev, no merges to main or unit merges yet. Mission 3 and A-14 approved; WP14d and WP15 accepted through A-14; WP18's scope approved with two edits; PM10 started on his click. Units in flight: WP18 U0 to U2, each in its own worktree; U3 to U6 briefed and queued.
- **CI:** of the last 30 runs on dev, 2 passed, 26 were cancelled by newer pushes, 2 are running; none failed. The last completed run passed (21:17Z). Unit branches run CI under `ci/**` before they merge.
- **Strategy:** on track. Phase 0 is pruning and records only, so R-18 (design before code) is not yet in play; WP18 deletes code and adds none. WP18's R-10 keeps the stack lean: `pyshacl` goes, and `rdflib` stays only for the crosswalk build.
- **Remaining work:** going down. Mission 2 is closed. Phase 0 has 4 packages: WP18 is in execution, and WP19 to WP21 are next.
- **Pushes:** records pushes again cancelled most dev runs. CI is green where it completed, but the gate samples dev sparsely; WP18's merges will each wait on a completed run.
- **Stale state:** none of mine to clean. The three worktrees are PM10's live units, and no processes of my own are running. PM7 and the earlier PM sessions are idle and stale, offered to him for archiving, not done. Scratch is 8.7 MB.
- **PM rotation:** not due. PM10 started at the phase boundary.

## Step-back, Sun 27 Dec 2026, 19:13

- **Measured, last two hours:** 49 commits and 10 merges to dev. WP18 (the pruning) accepted: 2,196 files and 385,040 lines deleted, tracked files 2,603 to 417. No unit in flight; WP19's draft scope is in PM10's fresh review, committed locally, not yet sent.
- **CI:** of the last 30 runs on dev, 7 passed, 2 failed, 21 were cancelled by newer pushes. The 2 failures were one cause, now fixed: a first-mission close test that listed every decisions file, broken by the new Mission 3 and WP18 decisions files. It was fixed forward by deleting the test early (U3a), not by merging on red. Dev has been green since. CI now takes about 50 seconds against 45 minutes before the pruning, so superseded runs cost little.
- **Rework:** U1 went back once, for a vacuous guard test; U6 took two fix-forward commits (the ACE's three calls, then three slips the package review found). Nothing was merged with a known defect.
- **Strategy:** on track. Phase 0 has added no code; R-18 (design before code) first applies in phase 1. WP18 made the stack leaner (`pyshacl` gone, `rdflib` only for the crosswalk, two CI jobs). His reminder to mine his policy-engine prototype is captured as a phase 1 input (`notes/mission-3/coupling-oracle-patterns.md`).
- **Remaining work:** going down. Phase 0 has 1 of 4 packages accepted; WP19 is being scoped, then WP20 and WP21, then M6.
- **Stale state:** cleared ignored caches the deleted code left in the main checkout. One worktree; local branches dev and main. The remote milestone branches are his to delete. Scratch is 8.7 MB. No processes of mine running.
- **PM rotation:** not due; PM10's context is still workable, and the next boundary is M6.

## Step-back, Sun 27 Dec 2026, 21:13

- **Measured, last two hours:** 28 commits and 3 merges to dev (WP19's C0a, C0b and C1). WP19's scope approved with its 12 defaults and OD1 decided (a). No package accepted in the window. In flight: C2a (the emulated world and faults to `tests/support/`), in a fix round for one test.
- **CI:** of the last 20 runs on dev, 18 passed and 2 were cancelled; none failed. Batched records pushes are working.
- **Rework:** C2a's one red test, from WP18's list naming the old `tests/support/` as a folder; fixed forward by listing its 23 files, checker unchanged. Each unit's reviewer found small gaps; all were fixed or carried, by name, into a later unit's brief.
- **Strategy:** on track. Phase 0 still adds no base code; WP19 carves the specification (one `bind`, test support), which mission G2 and R-2 require before phase 1's research. Calls kept within the mandate: OD1 (a) keeps his OD6 standing; anything that would reverse a ruling of his goes to him.
- **Remaining work:** going down. Phase 0: WP18 accepted; WP19 3 of about 8 units merged; WP20 and WP21 to scope.
- **Stale state:** none. Two worktrees (main and C2a, live). No processes of mine. Scratch unchanged.
- **PM rotation:** not due; PM10 is working well and the next boundary is M6.

## Step-back, Sun 27 Dec 2026, 23:13

- **Measured, last two hours:** 37 commits and 5 merges to dev (WP19's C2a, C2b, C3a, C3b and C4a). No package accepted in the window. In flight: C4b (the requirements' wording, the 65 test-id labels re-labelled, the stale analysis datum fixed).
- **CI:** the last 20 runs on dev all passed.
- **Rework:** three fix rounds, each closed within its unit: C2b (requirements could not cite `tests/support`), C3b (a record named a moved test), C4a (the helper taken back out of `spec/`). Three proposed deferrals turned into fixes by ACE calls (the seat figures' header, the 65 labels, the stale datum). Nothing deferred outside the package.
- **Strategy:** on track. The carve keeps `spec/` from growing: the one addition proposed (a hookup helper) was refused as phase 3's interface, and the one-binding check's debt set is empty. Design before code holds: no base code in phase 0.
- **Remaining work:** going down. WP19: 8 of 11 units merged (C4b, C5 and C6 left, C5 the records); then WP20 and WP21, then M6.
- **Stale state:** none. Two worktrees (main and C4b, live). No processes of mine.
- **PM rotation:** not due; next boundary M6.
- **Chief engineer:** told before he went to bed that nothing needed him overnight; the M6 PR waits for his merge when phase 0 is done, and phase 1's scoping proceeds on dev meanwhile.

## Step-back, Mon 28 Dec 2026, 01:13

- **Measured, last two hours:** 52 commits and 5 merges to dev (WP19's C4b, C5a, C5b, C5c and C5d). No package accepted in the window. In flight: C5e (the reckoning restated, the generators' prose, `adapter_flight` renamed); C6's brief is written.
- **CI:** of the last 20 runs on dev, 19 passed and 1 was cancelled by a newer push; none failed.
- **Rework:** every C5 unit had a small fix round from its review (wording slips, one missed 'switch is off'); none reopened a merged unit. ACE calls in the window turned carried items into fixes (a hand check into a test; the widened search into every unit; retired words in tests and the `sim_bound` column renamed in C6) and settled the reckoning's labels (`hookup` apart from the core, by mission R-12; estimates as stated, no number derived).
- **Strategy:** on track. No base code; the specification only shrinks or is restated. The count script's rule for R-12 stays his open item, not needed in phase 0.
- **Remaining work:** going down. WP19: 13 of 15 units merged (C5e, C6 left; the C-units grew from 11 to 15 by re-cuts, not by scope). Then WP20, WP21, M6.
- **Stale state:** none. Two worktrees (main and C5e, live). No processes of mine.
- **PM rotation:** not due; next boundary M6.

## Step-back, Mon 28 Dec 2026, 03:13

- **Measured, last two hours:** 40 commits and 3 merges to dev (WP19's C5e, C6, C7). **WP19 accepted** (burn-down sent). WP20 and WP21 scopes approved; in flight: WP20-W0 (rename table, terms file, baseline), WP20-W0a (WP19's closed id check frozen at acceptance), WP21-U0 (the documentation scope record and its test).
- **CI:** of the last 20 runs on dev, 15 passed and 5 were cancelled by newer pushes; none failed.
- **Rework:** C6 (ids in source) and C7 (seven test names the final search missed); C0b's size accepted after the fact. A closed package's checker blocked new test files; frozen at acceptance rather than filtered, since WP20's renames would break a filtered check too.
- **Strategy:** on track. Phase 0 is half done (WP18, WP19 accepted); no base code; the specification shrank (13,718 to 12,792 lines). WP20 renames to the glossary's words with every test traced; WP21 records the site's structure and moves the glossary last.
- **Remaining work:** going down. Phase 0: 2 of 4 packages accepted; WP20 about 14 units, WP21 a few; then M6.
- **Stale state:** none; three live unit worktrees. No processes of mine.
- **PM rotation:** not at a quiet point (three units in flight); next boundary M6.
- **For the chief engineer, later:** WP20's proposal of a `binding` term for the approved glossary; the M6 PR.

## Step-back, Mon 28 Dec 2026, 05:13

- **Measured (two hours):** five unit merges to dev: WP20-W0a, W0 and W1; WP21-U0, U1 and U2. No package accepted. CI green on dev at 4b553ce3. In flight: WP20-W2 (the renaming tools).
- **Strategy:** on track, and design before code holds: no base code; WP20 renames, it adds no behaviour; WP21 records the site's structure. Lean stack: W1 and W2 use the standard library only, and W2's tools are a scaffold removed at WP20's last unit. Two calls held tests to proportion: one fault case per way a check fails; no standing test that encodes "not yet". W0's review rounds were capped at four, its last edge cases handed to W1's check.
- **Remaining work:** going down. WP21's record units are all merged; only U3 (the move) remains, after WP20's acceptance. WP20: W0 and W1 done; W2, then the by-name units (about 14, starting with `step` and `plant`), then records, glossaries and status lines. The vocabulary check's allow table (279 rows, 2,091 hits, inflections counted) is the burn-down measure for WP20 from here.
- **Stale state:** none. One live worktree (WP20-W2); no merged branches left; no processes of mine.
- **PM rotation:** not at a quiet point (W2 in flight); next boundary M6.
- **For the chief engineer, later:** the `binding` and `tier` glossary proposals; the M6 PR.

## Step-back, Mon 28 Dec 2026, 07:13

- **Measured (two hours):** two unit merges to dev: WP20-W2 (the renaming tools) and W3a (the end-state exemption by file and the Kept hits check). No package accepted. CI green on dev at 06427c01. In flight: WP20-W3 (`step` to `resolve`), third round.
- **Strategy:** on track against MISSION-3.md; design before code holds (WP20 renames, it adds no behaviour). Lean stack: the tools use the standard library and leave with the scaffold. The tools now fail closed in three places a review found silent wrong output (inflected forms, row pairing by position, row pairing by sorted position). W3 is the first by-name unit and carries the reading calls the rest reuse: nouns become *resolution*, the emulated world *advances*, `class Resolve` becomes `Resolution`.
- **Remaining work:** flat in this window, by the measure set at the last step-back (allow table 279 rows, 2,091 hits, until W3 merges). That is the cost of the first by-name unit settling the method. **Watch:** if the next by-name unit (`land`) also needs more than one fix round, batch the small names (`observe`, `pairing`, `outcome`, `tolerance`) into one unit with one review, since their trees are small and their reading calls are now set.
- **Stale state:** none. One live worktree (WP20-W3); no merged local branches; no processes of mine.
- **PM rotation:** not at a quiet point (W3 in a round); next boundary M6.
- **For the chief engineer, later:** the `binding` and `tier` glossary proposals; the M6 PR.

## Step-back, Mon 28 Dec 2026, 09:13

- **Measured (two hours):** three unit merges to dev: WP20-W3 (`step`), W4 (`land`), W5 (`observe`), about 40 minutes apart once the method settled. No package accepted. CI green on dev at 94ac90a7. In flight: W6 (`Outcome` and `answer` to `move_result`), passed review, small fix round.
- **Burn-down:** identifier hits left 2,091 (04:49) to 1,194 (W3) to 969 (W4) to 864 (W5); rows 279 to 124. Going down.
- **Strategy:** on track; design before code holds. Reading rules settled and in the shared procedure: nouns take the noun; a slot's filling, wherever held, takes its slot's key; values and keys by sense, never kept for storage; a rename never weakens a checker; moved files leave no broken path. Every fix round gets a fresh look sized to the delta. The id-coverage check now runs at every merge.
- **Plan:** after W6, `ClassDecl`, `processor` (with `Finding`), `Plant`, then one tail unit for the small names (WP20-decisions). Then the one-sense words by sense, the picture words, the records by folder, the glossaries and status lines, and the last unit. Estimate given to the chief engineer at 08:28: the M6 PR tomorrow morning; on pace.
- **Stale state:** none. One live worktree (WP20-W6); no merged local branches; no processes of mine.
- **PM rotation:** not at a quiet point (W6 in flight); next boundary M6.

## Step-back, Mon 28 Dec 2026, 11:13

- **Measured (two hours):** three unit merges to dev: WP20-W6 (`move_result`), W7 (`GameDeclaration`), W8 (`processor` to `oracle`, `Finding` to `answer`, the old `oracle` to `measure`). No package accepted. CI green on dev at ff274e97. In flight: W9 (`Plant` to `EmulatedWorld`), senses review passed with one defect, mechanics review running, delta round with the `world` rule.
- **Burn-down:** identifier hits left 864 (W5) to 805 (W6) to 670 (W7) to 543 (W8); rows 124 to 56. W9 takes `plant`'s 482, leaving about 61 for the tail. Going down.
- **Strategy:** on track; design before code holds. Calls this window kept one word to one meaning: the block `oracle calls` kept in the glossary's sense; `MeasureInputs` beside `OracleInputs`; the `MEASURE` move to `TAKE_READING` (tail); a held emulated world is `world`. Defects found in passing are fixed, not left: the slot checker's unguarded entries (W9's first commit, then W9b: bans covered, dead allowances cut).
- **Plan:** W9, W9b, the tail (`.logging`, `tolerance`, `verbose`, `pairing`, last `step` and `event log`, `TAKE_READING`); then the one-sense words by sense, the picture words, the records by folder, the glossaries and status lines, and the last unit; then WP20's acceptance, WP21-U3, M6. On pace for the estimate given at 08:28 (the M6 PR tomorrow morning).
- **Stale state:** none. One live worktree (WP20-W9); no merged local branches; no processes of mine.
- **PM rotation:** not at a quiet point (W9 in a round); next boundary M6.

## Step-back, Mon 28 Dec 2026, 13:13

- **Measured (two hours):** three unit merges to dev: WP20-W9 (`Plant` to `EmulatedWorld`), W9b (the slot checker's sibling tables covered; 172 mutations, none green), W10 (the tail: `.ledger`, `acceptable_range`, `TAKE_READING`). No package accepted. CI green on dev at 26566289. In flight: W10b (the ledger part and its two blocks), fresh review running, ci/ green at its head.
- **Burn-down:** the retired-in-every-sense identifier hits went 543 (W8) to 87 (W9) to 52 (W10); rows 56 to 27 to 14. The 10 `logging` rows left are W10b's red; the other four are quotations, kept. Going down. Scope added: W9b and W9c (coverage the renames turned up, bounded: the thread ends at W9c), W10b (the ledger part's name and blocks), W11 to W17 (the one-sense words, the avoid list and the picture's words, made explicit units after the PM's plan skipped R-2).
- **Strategy:** on track. Design before code holds (no new behaviour; W9c's cuts are dead clauses proven equivalent). Calls this window kept one word to one meaning: a held emulated world is `world` and a state snapshot `world_state`; data and block names follow their slot's sense (`ledger`, `ledger rules`, `ledger pipeline`, `ledger_stores`); `DECLARING` and `BINDING` stay whole (no redesign in WP20).
- **Plan:** W10b, W9c, W11 to W17 in `spec/` and `tests/` (in sequence: one shared rename list); then the records units by folder in parallel; the glossaries and status lines; the last unit; WP20's acceptance; WP21-U3; M6.
- **Stale state:** none. One live worktree (WP20-W10b); no merged local branches; no processes of mine.
- **PM rotation:** not at a quiet point (W10b in review); next boundary M6.

## Step-back, Mon 28 Dec 2026, 15:14

- **Measured (two hours):** three unit merges to dev: WP20-W10b (the ledger part and blocks), W9c (the slot checker's last leftovers; the `type` alias bypass fixed), W11a (`query` to `question`, `surface` to `adapter`). No package accepted. CI green on dev. In flight: W11-K (the kept-hits search case-blind and inflected by the identifier check's one rule; the proof takes exact keeps and scoped renames, most specific wins; W9, W10, W10b and W11a now reproduce from the repository), delta review running.
- **Burn-down:** the retired-in-every-sense names are done (four quotation rows). The measure for the rest is units: 17 merged before this window, 20 now; left in WP20: W11-K, W11b, W12 to W17, four records units, the glossaries and the last unit (14), then WP21-U3 and M6. Scope added this window, all inside WP20's scope: W11's split, and W11-K (two defects in R-2's check and a gap in the proof, each found by a review and fixed rather than left).
- **Strategy:** on track, with one watch item. Design before code holds (no behaviour added; the checker fixes add findings only). W11-K grew to four tool parts and a plurals change; each closed a real gap in the gate the seven remaining units depend on (a case-blind, inflected R-2 search; a proof that reproduces from the repository for words renamed in one sense and kept in another). The tooling thread is now closed by call; the risk is time, not quality. One word one meaning held (`Metrics` beside `MetricVector`, `measure inputs`, `metric evaluation`).
- **Plan:** W11-K merge, W11b (`loss`), W12 to W17 in sequence, the records units by folder in parallel, the glossaries and status lines, the last unit, WP20's acceptance, WP21-U3, M6. The estimate given at 08:28 (the M6 PR tomorrow morning) holds, with less margin than at 13:13.
- **Stale state:** none. One live worktree (WP20-K); no merged local branches; no processes of mine.
- **PM rotation:** not at a quiet point (W11-K in review); next boundary M6.

### Step-back, Mon 28 Dec 2026, 17:13

- **Measured (two hours):** two merges into `dev`: W11-K (15:46, the gate tooling: case-blind, inflected kept-hits search; exact keeps and scoped renames in the proof) and W11b (16:35, `loss` to metric and measure, one fix round, the seat table's header now guarded). W12 (`class`, `instance`) built and in its fix round: the senses review passed with three items; the ACE revised its D3 (`instance_process` becomes `deployment_process`); the mechanics review is running. CI on `dev` and on `ci/WP20-W12` green. No package accepted.
- **Burn-down:** WP20 units, by the git log: 19 merged, 12 left (W12 to W17, four records units, the glossaries, the last unit). (An earlier step-back's "20" counted one unit twice; the count is from the merge commits.) Remaining work goes down, one unit per 40 to 50 minutes this window.
- **Strategy:** on track. Design before code holds: renames and checker fixes only, no behaviour added (R-18). Lean stack: no dependency added; the gds-proof demonstration ran outside the repository and is recorded as future work. The spine is unchanged. Rework this window: W11b's and W12's one fix round each, both found by fresh reviews, sized to the delta.
- **Stale state:** none of mine. One live worktree (WP20-W12); no merged local branches; the pytest processes running belong to the PM's W12 reviewer. The remote `milestone/m1` to `m5` branches are milestone records, left as they are.
- **PM rotation:** not at a quiet point (W12 in its fix round); next boundary M6.

### Step-back, Mon 28 Dec 2026, 19:13

- **Measured (two hours):** one merge into `dev`: W12 (17:34, `class` to game and `instance` to deployment, one fix round). W13 in flight: Part 0 (the stock rule-table applier, all-or-nothing writes in it and in the renamer, the shared rule's doubled consonant) passed its fresh review's delta on every requirement; one plant for the renamer's failed-undo branch is being added, then it merges alone. W13's sense calls are made (D1 to D9). CI on `dev` and `ci/WP20-W13` green. No package accepted.
- **Burn-down:** 20 merged, 11 left. The pace slowed to one merge in two hours, against one per 40 to 50 minutes in the window before.
- **Strategy:** design before code holds (no behaviour added; R-18); no dependency added; the spine unchanged. **Watch item, acted on:** tooling. W11-K took four parts and W13's Part 0 three rounds, hardening tools the last unit removes unless a standing check imports them. Each round fixed a real defect, but the measure is units, and the tools now meet their need: the rule table's output reproduces, writes are all or nothing, and the floor is checked. **Call (recorded in WP20-decisions.md):** after Part 0 merges, WP20's tools are frozen; a further tool change is made only if a tool produces a wrong tree or a check passes something it should refuse.
- **Stale state:** none of mine. One live worktree (WP20-W13), one unmerged local branch (`WP20-W13`); the PM's scratch worktree is gone.
- **PM rotation:** not at a quiet point (W13 Part 0 about to merge); next boundary M6.

### Step-back, Mon 28 Dec 2026, 21:13

- **Measured (two hours):** three merges into `dev`: W13 Part 0 (19:18, the stock rule-table applier; all-or-nothing writes; the doubled consonant), W13b (20:21, `permit` to admissible, permissible and allowed by sense; `proposal` to move; one fix round for a renamer that respelled digit-bearing names, fixed under the freeze's exception), W14 (20:51, `tier` as certainty to `certainty_counted`; `finding` unchanged). W15 (the first nine avoid-list words) has its calls and is building. CI on `dev` green on every merge. No package accepted.
- **Burn-down:** 22 merged, 9 left (W15, W16, W17, four records units, the glossaries, the last unit). The pace recovered after the freeze: two merges in thirty minutes, against one in two hours before it.
- **Strategy:** on track. Design before code holds (renames and checker fixes only; R-18). No dependency added. The spine unchanged. The freeze held: one tool change since, and it was the exception (a wrong tree). M6 proposals to the chief engineer now: `binding`, `tier`, and a glossary row for 'measurement' (the metrics against their ranges, W15 D4).
- **Stale state:** none of mine. One live worktree (WP20-W15); no merged local branches.
- **PM rotation:** not at a quiet point (W15 building); next boundary M6.

### Step-back, Mon 28 Dec 2026, 23:14

- **Measured (two hours):** two merges into `dev`: W15 (21:45, the avoid list's first nine words by sense) and W16 (23:00, `policy` by sense, the board's kind `function`; `port` and `model` all kept; the shared rule's `y` to `ies` under the freeze's exception). W16's senses review overturned my D5 on its evidence (the kind is the game's own function, not the standard's role); redecided and fixed in the unit. W17 (the picture's words) in census. CI on `dev` green on every merge. No package accepted.
- **Burn-down:** 24 merged, 7 left (W17, four records units, the glossaries, the last unit). Pace about one unit an hour.
- **Strategy:** on track. Renames and checker fixes only (R-18); no dependency; the spine unchanged. The freeze held: both tool changes since were its exceptions. M6 proposals to the chief engineer: `binding`, `tier`, 'measurement' (the `policy slot` proposal withdrawn by the rename). **Critical-path call (recorded in WP20-decisions.md):** the four records units may start as soon as W17's census names its files, for every folder W17 does not touch, instead of after W17 merges; serial, the seven units run past the morning. Each applies every decided call, W17's included.
- **Record times:** the PM's items file dates several entries '29 Dec' by hand (it is 28 Dec); the PM corrects them from the commits, as it did the progress headings.
- **Stale state:** none of mine. One live worktree (WP20-W17); no merged local branches.
- **PM rotation:** not at a quiet point; next boundary M6.

### Step-back, Tue 29 Dec 2026, 01:13 (ACE)

- **Measured (two hours):** one merge, W17 (00:31). No package accepted. CI green on every `dev` run. Load 8 to 20, under the cap; the PM held starts above 20 for one stretch.
- **Remaining:** 7 units at 23:00, now 9: W17 merged (−1); R0 added, because the kept-hits search could not see the design records (+1); the logical records unit split in three for size (+2). Seven units are in flight: R0, the four records units (RL as RL-1, with RL-2 and RL-3 to start after RF) and their reviews. Remaining went up, not down: the cause is one gate (R0) holding three built records units, and two size-driven splits, not new scope.
- **Strategy:** WP20 is phase 0's vocabulary package, which MISSION-3.md puts before any design or code of later phases (R-18 untouched; no new dependency; the spine unchanged). The list is frozen: from here only defects found by review enter it, each placed in an existing unit or the last unit's items. R0's merge is the first priority, then the records units' rows, each with a small review.
- **Rework:** fix rounds on every unit this window, all from fresh reviews; R0 reached a third round on an optional hint, now bounded (the hint is dropped if it fails again).
- **M6:** promised for the chief engineer's morning; the morning report says whether it is ready and, if not, why.
- **Clean-up:** no processes of mine running; W17's worktree is gone; no merged local branch is left; the milestone branches are history, untouched.
- **PM:** PM10 stays through M6 (a phase boundary), with seven units in flight it is not a quiet point.

### Step-back, Tue 29 Dec 2026, 03:13 (ACE)

- **Measured (two hours):** four merges: R0 (01:33), RA (02:27), RP (02:41), RF (02:52); the three records merges were the first through a separate gate worktree. No package accepted. CI green on every `dev` head. Load 4 to 17.
- **Remaining:** 9 units at 01:13, now 5: RL-1 (built and reviewed, re-deriving its rows on the new `dev`), RL-2 and RL-3 (started 03:00 after RF), the glossaries unit (with the proposals note) and the last unit. Remaining is going down.
- **Strategy:** WP20 stays phase 0's vocabulary pass before any later design or code (R-18 untouched; no dependency added; the spine unchanged). The list stays frozen: every item since the last step-back was a review-found defect placed in an existing unit. Reason-only findings are now read by the PM without another review round; retired-sense hits and red gates still take a review.
- **Rework:** review rounds on every records unit, chiefly kept-row reasons; R0 needed one more fix after its gate merge exposed the rename threshold on real figures.
- **Clean-up:** no processes of mine; no merged worktree or branch left (only RL, RL2, RL3 are live).
- **PM:** PM10 stays to M6 (the phase boundary).
- **M6:** after WP20's last three logical units, the glossaries unit and the last unit, then WP21-U3. The morning report says where it stands.

### Step-back, Tue 29 Dec 2026, 05:13 (ACE)

- **Measured (two hours):** three merges: RL-1 (03:17), RL-3 (03:48), RL-2 (04:52), each through the gate worktree. CI green on every `dev` head. No package accepted. Load 3 to 10.
- **Remaining:** 5 units at 03:13, now 3: G-1 (the records glossaries and the proposals note, building), G-2 (the six status lines and R-7's test; free since RL-2 merged) and the last unit. The glossaries unit split in two for size (+1). Remaining is going down. Every design record is now in the glossary's words.
- **Strategy:** WP20 remains phase 0's vocabulary pass before any later design or code (R-18 untouched; no dependency added; the spine unchanged). The list stays frozen. After WP20's acceptance: WP21-U3 (the glossary move), WP21's acceptance, then the M6 pull request with the proposals note.
- **Clean-up:** no processes of mine; only WP20-G's worktree is live; no merged branch left.
- **PM:** PM10 stays to M6, the phase boundary, which is close.

### Step-back, Tue 29 Dec 2026, 07:13 (ACE)

- **Measured (two hours):** two merges: G-2 (05:47), G-1 (06:07, final after a re-gate at `c9200448`), each through the gate worktree. CI green on every `dev` head. No package accepted. Load 2 to 9. One stall: G-1 sat green at its gate for about 20 minutes waiting on a size acceptance that never reached me; the PM now messages the ACE whenever blocked on him.
- **Remaining:** 3 units at 05:13; then G-1 and G-2 merged and the last unit was cut into five (L-1 to L-5, each under about 600 hand lines), so the count reads 5. Remaining work went down (every records folder and both glossaries done); the count rose only by the re-cut. L-1, L-2, L-3 building in parallel; L-4 after L-1 and L-2; L-5 after L-4; then the whole-package review and WP20's acceptance.
- **Strategy:** WP20 remains phase 0's vocabulary pass, before any later design or code (R-18 untouched; no dependency added; the spine unchanged). The list stays frozen; the one-time rename tools are removed in L-4 and the completeness checks freeze at acceptance, so no later work carries WP20's scaffolding.
- **M6:** the pull request promised for this morning has slipped: WP20 has its last unit's five pieces, its review and acceptance left, then WP21-U3 and WP21's acceptance. The morning report says so.
- **Clean-up:** no processes of mine; live worktrees are WP20-L (the record) and L1 to L3; no merged branch left.
- **PM:** PM10 stays to M6, the phase boundary.

### Step-back, Tue 29 Dec 2026, 09:13 (ACE)

- **Measured (two hours):** two merges: L-3 (07:17), L-2 (08:38), each through the gate worktree. CI green on every `dev` head. No package accepted. Load 4 to 16.
- **Remaining:** 5 units at 07:13, now 3: L-1 (third round built at `d8adc86d`, small delta review running, gate green), L-4 (after L-1), L-5 (after L-4); then the whole-package review and WP20's acceptance. Remaining is going down.
- **Rework:** L-1 is on its third round and twice its plan; each round fixed a real weakness in a check that freezes at acceptance. If this round's review fails on anything beyond wording, L-1's remaining fix is cut into its own small unit rather than a fourth round on the same files.
- **Strategy:** WP20 stays phase 0's vocabulary pass, before any later design or code (R-18 untouched; no dependency added; the spine unchanged). To shorten the path to M6, WP21-U3's read-only Phase A runs now beside L-1; its edits wait for WP20's acceptance, as its scope says.
- **Clean-up:** no processes of mine; live worktrees WP20-L (record), WP20-L1, WP21-U3; no merged branch left.
- **PM:** PM10 stays to M6, the phase boundary.
- **M6:** the pull request has slipped past this morning, as the 07:16 report said.

### WP20's closing unit built (L-5), Tue 29 Dec 2026, 10:57 (the closing builder; the ACE re-enters here for WP20)

- **State:** L-5 is built on branch `WP20-L5` (cut from `dev` at `2076db40`, the merge of L-4). It adds, to the rename list, the sections 'Totals' and 'Hand-over closed' with their checks (`totals_problems`, `closing_problems`), the Units table to the head (L1 and L4), the final searches and the derived-noun search; the Units check as it was before the unit (it reads the first-parent line of the head; two repairs for the shape of `main` and of a pull request's merge ref, `--topo-order` and a fallback to the second parent, were built and cut by the ACE's ruling, and at L-5F the check reads that line from the frozen commit); fix round 1 (the code review's four fixes, the senses review's records, the effect cluster as 'actuated change', the notes' counts; section 13 of the record); fix round 2 (the authority's replies as 'reply', the note's counts measured once, the Units check restored; section 14); and `work-packages/WP20-package-check.md` (R-1 to R-9 with the output pasted). Its record is `work-packages/briefs/wp20-l5-driver.txt`; it names exactly what L-5F adds.
- **What is left, in order:** (1) the two fresh whole-package reviews (mechanics, senses) of L-5's head; (2) the PM adds the senses review's table to the package check (R-9) and writes progress and board; (3) L-5 merges through the gate; (4) L-5F, the freeze of the three live-tree checks (a tiny last step with its own tiny review); (5) the ACE's acceptance record in `WP20-decisions.md` (the index row says 'not yet accepted' until then); (6) WP21's U3; (7) the M6 pull request, a merge commit and not a squash, for the glossary move's history (before the freeze the Units check is red on `main` and on a pull request's merge ref, whatever the merge shape; from L-5F it reads the frozen commit (`WP20-decisions.md:121`), so L-5F must be on `dev` before the milestone pull request opens), with the chief engineer's list at the end of the package check.
- **Read first on re-entry:** `work-packages/WP20-package-check.md`, `work-packages/briefs/wp20-l5-driver.txt`, then the last rows of `WP20-decisions.md`.

### Step-back, Tue 29 Dec 2026, 11:13 (ACE)

- **Measured (two hours):** two unit merges: L-1 (09:24), L-4 (10:21), each through the gate worktree, plus the last unit's Phase A record. CI green on every `dev` head. No package accepted. Load 4 to 11.
- **Remaining:** 3 units at 09:13, now 1: L-5 (built at `6545f786`, about 590 hand lines; three fresh reviews running: L-5's code, the whole package's mechanics R-1 to R-8, senses R-9), then the freeze L-5F with its own tiny review, then WP20's acceptance. Remaining is going down.
- **Found on the way:** L-5's builder found that the Units check, reading git's first-parent line, would refuse every row after the `dev` to `main` merge; fixed test first (`--topo-order`), simulated on that merge. The M6 merge must be a merge commit, as the pull request will say.
- **Strategy:** WP20 stays phase 0's vocabulary pass, before any later design or code (R-18 untouched; no dependency added; the spine unchanged). The scaffold is gone (L-4), the checks freeze at acceptance, and WP21-U3's Phase B is planned and waits only on that acceptance.
- **Clean-up:** no processes of mine; WP20-L and WP20-L4 worktrees gone; live: WP20-L5, WP21-U3.
- **PM:** PM10 stays to M6, now near.

### Step-back, Tue 29 Dec 2026, 13:13 (ACE)

- **Measured (two hours):** one merge: L-5 (`ea7592eb`), after five fresh reviews (L-5's code, the package's mechanics, senses and two follow-ups reading the large word groups in full) and three fix rounds (about 230, net −45, and under 15 docs lines). CI green on every `dev` head. No package accepted. Load 3 to 11.
- **Remaining:** 1 unit at 11:13, now the freeze L-5F only (building against X = `ea7592eb`), then its tiny review, its gate, and WP20's acceptance. Remaining is going down.
- **Rework and convergence:** the reviews found old senses the earlier units' reasons had hidden (`tier` as strictness, `answer` for an adapter's or authority's reply, `effect` for an actuated write's change), all renamed. The Units check's line-chooser failed three designs on branch shapes, so it was cut: the check reads `dev`'s first-parent line and, after the freeze, the frozen commit. One unit's missed size acceptance (K) was recorded after the fact.
- **Strategy:** WP20 stays phase 0's vocabulary pass, before any later design or code (R-18 untouched; no dependency added; the spine unchanged). The freeze leaves no tax on later work: every frozen check reads X through git. L-5F must be on `dev` before the M6 pull request opens.
- **Clean-up:** no processes of mine; live worktrees WP20-L5F and WP21-U3; no merged branch left.
- **PM:** PM10 stays to M6.

### Step-back, Tue 29 Dec 2026, 15:14 (ACE)

- **Measured (two hours):** three merges: L-5F (the freeze, `fb11a5ca`), L-5R (records of the close, `239c2ab9`), and the PM's close records. CI green on every `dev` head. **WP20 accepted** at this step-back (`WP20-decisions.md`).
- **Remaining for M6:** WP21-U3 Phase B (planned; seven commits, the move alone in its own), WP21's acceptance, then the M6 pull request (a merge commit) with the package check's list. Remaining is going down: WP20's 31 units are done.
- **Strategy:** phase 0's vocabulary pass is closed before any later design or code (R-18 untouched; no dependency added; the spine unchanged). The frozen checks leave no tax on later work.
- **Clean-up:** no processes of mine. The gate and L-5R worktrees are the PM's to remove after its merge; WP21-U3's is live.
- **PM:** PM10 stays through WP21-U3 and M6, then rotates.

### Step-back, Tue 29 Dec 2026, 17:13 (ACE)

- **Measured (two hours):** WP20 accepted (15:14). WP21 merges: U3, the glossary's move to `docs/vocabulary/` (16:00, history kept); R7, the record's stale sentences from the vocabulary review; R8, the whole-package review's fixes. CI green on every `dev` head.
- **Remaining for M6:** WP21's package check (on `WP21-PC`, being finished after the whole-package review), its gate, the ACE's acceptance of WP21, then the M6 pull request (drafted, merge commit). Remaining is going down.
- **Rework:** U3's 'older words' paragraph claimed a complete list twice and missed words; it now gives the search and its output (103 hits). One call of the ACE's (15:49) was sent before its row, recorded late and marked so.
- **Strategy:** phase 0 closes with every package in the glossary's words and the glossary in the documentation source, before any later design or code (R-18 untouched; no dependency added; the spine unchanged).
- **Clean-up:** no processes of mine; only `WP21-PC` is live.
- **PM:** PM10 rotates after M6 is opened, at the phase boundary.

### M6 opened, Tue 29 Dec 2026, 17:37 (ACE)

- WP21 accepted at 17:36 after the ACE's own `check.sh --full` at `925f9746` (2,998 passed, rc 0). Phase 0's four packages (WP18 to WP21) are accepted.
- The M6 pull request is open: https://github.com/DynamicalSystemsGroup/byoo/pull/37, `milestone/m6` at `460de321` into `main`, 1,068 commits, to be merged as a merge commit. Its body lists the five items for the chief engineer.
- **Re-entry:** wait for his merge. Then merge `main` back into `dev`, check `git rev-list --count origin/dev..origin/main` is 0, rotate the PM (PM10 out), and open phase 1 from `MISSION-3.md`.

### Step-back, Tue 29 Dec 2026, 19:13 (ACE)

- **Measured (two hours):** WP21 accepted (17:36) after the ACE's own full check at `925f9746`; phase 0's four packages accepted; the M6 pull request #37 opened (`milestone/m6` at `460de321`, mergeable, four checks green), waiting on the chief engineer's merge. CI green on every `dev` head; the latest run (phase 1's opening row) in progress.
- **Remaining:** phase 0's is zero. Phase 1 opened at 19:12 (`MISSION-3-decisions.md`): WP22, the research sprint (D-12), is being scoped by PM10. Remaining went down, and stays moving while M6 waits.
- **Strategy:** design before code holds (R-18): phase 1 is research only. No dependency added; the spine unchanged. The open M6 items (glossary proposals, `MISSION-3.md` lines 9 and 158, the history records, the site's 14 questions) block nothing in phase 1.
- **Clean-up:** no processes of mine; no worktree beyond the shared checkout; the only branches are `dev`, `main` and the milestones.
- **PM:** the rotation is due at this phase boundary. PM10 drafts WP22's scope first; it rotates once that scope is approved, through a new session started on a turn that allows one.

### Step-back, Tue 29 Dec 2026, 21:13 (ACE)

- **Measured (two hours):** M6 merged by the chief engineer (20:02, `7151c63c`), `main` merged back into `dev` (behind 0); phase 0 closed. Phase 1: WP22 U0 (index and form check), U1 (world model, rules, roles) and U2 (hookups) merged; U3 (gaps) in the gate; U4 (the other four slots) building; U0b (the check's two guards) added by the ACE as a defect fix. CI green on every `dev` head. PM rotated at the phase boundary: PM11 took the reins at 20:30, PM10 stood down.
- **Remaining:** WP22 at 4 units of 7 (U3, U4, U0b, U5) at the step-back; U3 merged at its push (`c7895ddf`), so 3; going down. Discovered work: 10 rows (5 contract faults, 5 new questions), each to be placed at acceptance (row of 20:16). The chief engineer's 29 Dec glossary rulings wait for a vocabulary package, to be scoped after WP22 (it also carries the CI/CD and CA/CP request and the old `surface.md` records).
- **Strategy:** design before code holds (R-18): WP22 records candidates and places none; the logs' interface states where a tool would sit, not a choice. No dependency added; the spine unchanged; no contract edited (R-15).
- **Clean-up:** no processes of mine. Worktrees are the PM's live ones (gate, U3, U4). The ACE holds its records pushes while a gate runs, so `dev` does not move under it; this entry was pushed after U3's gate.
- **PM:** PM11, fresh; no rotation due.

### Carried to phase 4 (ACE)

- `scripts/check.sh`'s vocabulary step reads `src/byoo/` (WP18 removed it), so it passes with "no files to scan". Phase 4's first unit makes it fail when `src/byoo/` is missing or empty (`MISSION-3-decisions.md`, 29 Dec).

### Step-back, Tue 29 Dec 2026, 23:13 (ACE)

- **Measured (two hours):** four merges to dev (U0b 21:40, U4 21:48, U5 22:32, U6 22:58); no package accepted; CI green on dev at each check; load 3 to 8.
- **Remaining work:** WP22's units went 3 to 0 (U6 was added at 22:20 when a third of a sample of quotations proved not verbatim; it ended 53 of 53 verbatim). In flight: the package review's prose fix round (WP22-F), the check's three holes (WP22-G), the package check (WP22-PC). Discovered items stay at 15, all with a drafted placement (13 to phase 3, pressed by phase 2; one to phase 5; one to the vocabulary package).
- **Strategy:** on the mission. Phase 1 is research only: `spec/` and `src/` untouched since WP22 began (R-15, R-18); nothing chosen. The quotation fault was a research-method fault, not a scope fault; the rules now in the briefs (quote only what was read; verify by the page's raw text; say how far a cut page was read) carry to phase 2's research.
- **Clean-up:** no processes of mine; the three worktrees are live builders; merged unit branches were removed by the PM; the remote `milestone/m1` to `m6` branches are the chief engineer's.
- **PM rotation:** PM11 has run since 19:19. Rotate at WP22's acceptance, the phase 1 to 2 boundary.
- **Waiting on him:** the glossary text from his 29 Dec rulings (sent about 22:10, not yet answered).

### Phase 1 complete, Wed 30 Dec 2026, 00:36 (ACE)

- WP22 accepted at 00:36 (my own full check at `5d29fc77`: 3,197 passed; CI green). Discoveries placed in `WP22-decisions.md`: phase 2 presses F1 to F4, F6, Q1, Q2 and Q6 to Q9 with examples; phase 3 closes them and F5 and Q3; Q4 to phase 5; Q5 to the vocabulary package.
- Deferral reported to the chief engineer: the form check's fourteen untested branches and its loose Link rule.
- Next: the vocabulary package's scope; phase 2's breakdown; PM rotation (PM11 to PM12).

### Step-back, Wed 30 Dec 2026, 01:13 (ACE)

- **Measured (two hours):** merges to dev: G (23:28), F (23:38), H (00:05), the package check's refresh; WP22 accepted 00:36 (phase 1 complete); WP23's scope approved 01:01. CI green on dev throughout.
- **Remaining work:** WP22 closed with its fifteen discoveries placed. WP23 approved, no unit started: U3 and U4 can run; U1 and the renames wait for his approval of the glossary text (sent about 01:03).
- **Strategy:** on the mission. Design before code holds (R-18): phase 2 plays examples against the contracts before the base exists. Lean stack: no dependency added in phase 1.
- **Clean-up:** no processes of mine; one worktree (the shared checkout); no local branches besides dev and main.
- **PM rotation:** PM11 stood down at 01:08 after its hand-over (`briefs/pm-handover.md`, `4c5861b1`). PM12 is proposed to the chief engineer as a card (WP23, then phase 2's breakdown); no PM runs until he starts it.
- **Waiting on him:** the glossary text; the PM12 card.

### Step-back, Wed 30 Dec 2026, 03:13 (ACE)

- **Measured (two hours):** no merges, no acceptance; one records commit (WP23's index row). CI green on dev. Nothing in flight.
- **Remaining work:** flat, by design: WP23 waits on the chief engineer's approval of the glossary text, and no PM runs until he starts the PM12 card. Nothing is blocked inside the mandate.
- **Strategy:** unchanged; on the mission.
- **Clean-up:** nothing to clean: one worktree, no stray branches, no processes of mine.
- **Waiting on him:** the glossary text; the PM12 card.

### Step-back, Wed 30 Dec 2026, 05:13 (ACE)

- **Measured (two hours):** no merges, no acceptance, no commits but this log; CI green; nothing in flight.
- **Remaining work:** flat, waiting on the chief engineer (the glossary text; the PM12 card). Nothing blocked inside the mandate.
- **Strategy and clean-up:** unchanged; nothing to clean.

### Step-back, Wed 30 Dec 2026, 07:13 (ACE)

- **Measured (two hours):** no merges, no acceptance; CI green; nothing in flight.
- **Remaining work:** flat, waiting on the chief engineer (the glossary text; the PM12 card). Nothing blocked inside the mandate; nothing to clean.

### Step-back, Wed 30 Dec 2026, 09:14 (ACE)

- **Measured (two hours):** PM12 started (about 08:40, by the chief engineer). WP24 (phase 2's first package, eleven discoveries played by five example games) approved 08:51. WP23's U4 (the one-question request to him) gated about 09:14; U1 (the glossary text, held for his approval) and U3 (the 28 old-path citations) in review; WP24's U0 (the record's check) in review. CI green on dev; load about 11.
- **Remaining work:** moving again after the night's hold. WP23: U1 waits on his approval of the glossary text (revised 09:00 to avoid two open words and to read the tier row as ruled); U2 follows it. WP24: U1 to U5 (the five games) start after U0.
- **Strategy:** on the mission. Phase 2 plays examples against the contracts before any base code (R-18), changing nothing in `spec/`; 'not expressible' counts as a finding. No dependency added.
- **Clean-up:** no processes of mine; the worktrees are the PM's live units.
- **PM:** PM12, rotated at the phase boundary; no rotation due.
- **Waiting on him:** the glossary text.

### Step-back, Wed 30 Dec 2026, 11:13 (ACE)

- **Measured (09:13 to now):** 16 unit merges to `dev`: WP23 U1, U1b, U2, U2b, U3 and U4; WP24 U0 to U6; WP25 U0. One package accepted: WP24 (phase 2 complete). Phase 3's breakdown and WP25's scope approved. CI: 8 green, 3 cancelled (superseded by newer pushes), 1 running; no red completed run.
- **His rulings:** the glossary text (09:17); CI/CD and CA/CP get four short entries, expanded as continuous integration, delivery, analysis and publication, CA/CP addressing realised behaviour; the four entries approved. He asked for less contact in autonomous mode: from now on only the two phase 3 sittings, M7 and the reports.
- **Remaining work:** going down. Units in flight: WP23 U2c (then U2d and U5); WP25 U1 and U2 (then U3). Scope added: WP23-U1b (now merged) and WP25's four units.
- **Strategy:** on the mission. Phase 3 asks him before any contract or `spec/` edit (R-15), and no base code starts before the design is accepted (R-18). No dependency added. Phase 3 (twenty items) goes to him in two sittings.
- **Clean-up:** no processes of mine; the worktrees are the PM's live units; no merged unit branch left (WP25-U1 and U2 point at `dev` because they have just been cut).
- **PM:** PM12 since 08:40, through phase 2's close. Rotation is due at the next quiet point: WP23's acceptance or WP25's delivery, whichever comes first.
- **Waiting on him:** nothing.

### Step-back, Wed 30 Dec 2026, 13:40 (ACE)

- **Measured (11:13 to now):** two packages accepted: WP25 (phase 3's requests, 12:02) and WP23 (vocabulary, 13:39). Unit merges: WP23 U2c, U2d and U5; WP25 U1, U2 and U3. Phase 3's first sitting done: he ruled request 1's four questions (1.1 asked again, reconciled, and clarified: no new term and no base estimator, but a Kalman-style estimator must stay implementable). CI: 13 green, 1 cancelled (superseded), none red.
- **Remaining work:** going down. In flight: WP25-F (requests 2 to 5 brought in line with request 1's rulings), then sitting 2 (eleven questions); WP26's scope is being drafted. Questions to him not yet ruled: 15 at 10:44, 11 now.
- **Strategy:** on the mission. No contract text or `spec/` edit before his ruling (R-15); no base code before the design is accepted (R-18); no dependency added. His 1.1 ruling keeps the base lean (no estimator in it) while protecting the capability by a test (WP26).
- **Clean-up:** no processes of mine; one worktree, WP25-F's, live; no merged unit branch left.
- **PM:** rotation proposed at WP23's acceptance (the PM13 card); PM12 writes the handover and carries on with WP25-F until PM13 takes over, so nothing waits on it.
- **Waiting on him:** nothing now; sitting 2 after WP25-F is accepted.
- **Process slips:** two record pushes of mine landed while a gate was up; my pushes are now conditional on no gate worktree.

### Step-back, Wed 30 Dec 2026, 15:13 (ACE)

- **Measured (13:40 to now):** WP25-F accepted; WP26, WP27 and WP29 scopes approved. Merged: WP25-F, WP26-U0, U0b, U1 (his approved batch 1 text) and U2 (1.4 grants). His second sitting is complete: all fifteen phase 3 questions ruled, the first contract text approved as written, and two glossary rulings (*play* noun and verb; *skill file* for a play's implementation). CI: 22 green, 7 cancelled (superseded), 1 running; none red.
- **Remaining work:** going down in questions (15 to 0) and holding in units: three contract texts (WP26-U1b, WP27-U1, WP29-U1) are reviewed or in delta review for one sitting; WP26-U2b is building. Scope added: WP27 and WP29.
- **Strategy:** on the mission. Contract text goes to him before any `spec/` edit (R-15); the `spec/` edits are the executable specification, not base code (R-18); no dependency added. Defects the rulings expose are fixed where they live, by a standing rule for the repeated kind. The base stays lean: no estimator, no store, no outcome record.
- **Clean-up:** no processes of mine; the worktrees are PM13's live units; no merged unit branch left.
- **PM:** PM13 since 14:01; no rotation due.
- **Waiting on him:** the third sitting (three contract texts), once WP29-U1 passes its delta review.

### Step-back, Wed 30 Dec 2026, 17:13 (ACE)

- **Measured (15:14 to now):** his third sitting: all three texts approved as written (WP26-U1b, WP27-U1, WP29-U1) and merged at their reviewed heads, verified by rebuilding them on the merge's parent. Nine merges: the three texts, WP26-U2b, U3, U4a, U4b, U7, U0c, and WP27-U6 and U2. Q1 and Q3 read applied in the design record. CI green on every completed dev run in the window; none red.
- **Remaining work:** going down. About fourteen units remain: WP26 U4c (at its gate), U5 and U6; WP27 U3 (in review), U4r (in review), U4, U5a, U5b, U7a, U7b, U8 and U9; WP29 U2 and U3. Then WP28 (the trade studies) and the design acceptance. Nothing waits on him.
- **Calls made to keep it moving:** up to three spec units build at once; first ready, first merged (two dependency orders kept); a mechanical rename split out of WP27-U4 so a 42-file change has a short conflict window; U4b's list frozen after its fourth round, with the next finding fixed forward in U4c; the examples record's anchors checked by a test (U0c).
- **Strategy:** on the mission. All phase 3 contract text was reviewed by him before any `spec/` edit (R-15); the `spec/` edits are the executable design, not base code (R-18); no dependency added; the base stays lean (no estimator, no store, no outcome record, no default procedure or range). One ACE call was wrong (a reading with no time) and corrected to his approved text (C-B1.5) within the hour.
- **Clean-up:** no processes of mine; the worktrees and branches are PM13's live units; none merged and left.
- **PM:** PM13 since 14:01, steady; rotation at the next quiet point, when no unit is at a gate, so the hand-over carries no half-merged state.

### Step-back, Wed 30 Dec 2026, 19:14 (ACE)

- **Measured (17:14 to now):** six merges: WP27-U3 (readings carry procedure and time), WP26-U5 (the estimator test, matching an independent textbook recursion at all ten events), WP27-U4r (the move-result rename, parity in both directions), WP29-U2 (the playbook), WP26-U6 (the records, the version check, the retired word fixed) and WP27-U7a-1 (readers off the store, 3,070 values unchanged). **WP26 accepted.** CI green on every completed `dev` run; the cancelled runs were superseded by newer pushes, none red.
- **Remaining work:** going down, 13 units at 17:14 to 8 now, after one added by the persistence removal's re-cut (U7a and U7b became U7a-1 to U7a-3). Left: WP27 U4 (its last round, list frozen), U7a-2 (building), U7a-3, U5a, U5b, U8, U9; WP29 U3 (in its closing review). Then WP28 (the trade studies, to be scoped) and the design acceptance. Nothing waits on him.
- **Calls made to keep it moving:** U4r closed on mutation parity; U5's fix passed by a reviewer who did not write it; WP27's radius widened by a named exception to Mission 2's generated records, so no test is loosened; a move "has something to write" when it changes anything, position included (C-B5.14 kept whole, no contract change); the move's ending state carried in the decision event's payload (no new event kind); C-B5.24's retired word fixed under the glossary without a sitting, listed for his sight; U4's list frozen at three; a crash is not a red.
- **Strategy:** on the mission. Phase 3's `spec/` edits carry his rulings as executable design (R-18); all contract text from phase 3 that needed his review had it (R-15); `uv.lock` unchanged; the base keeps no store (the removal is under way) and no estimator.
- **Clean-up:** at his prompt, 15 wait loops from retired sessions (some ten days old, most unable to end because `pgrep -f` matched their own command line) and one stuck `cat` were stopped by PID; the brief common text now forbids `pgrep -f` loops. No processes of mine; local branches are the three live units plus `dev` and `main`; no merged worktree or `ci/` branch left.
- **PM:** PM13 since 14:01, steady through about thirty calls. Rotating mid-flight would hand over three live units; the next phase boundary is close (WP27 and WP29 closing, then WP28's scope), so PM14 starts there, with a hand-over written by PM13 and no unit at a gate.

### Step-back, Wed 30 Dec 2026, 21:13 (ACE)
- **Measured (19:14 to now):** six units merged to `dev`: WP27-U4, U4b, U7a-2 and U7a-3; WP29-U3 and U3b. One package accepted (WP29, 20:06), and WP26 accepted earlier the same evening. WP28 scoped at 20:29 (+15). CI green on `dev` (last run `3d3a3da5`).
- **Remaining work:** 22 units, against 20 at 20:29. Two were added by splits made to keep units reviewable (WP27-U7a-4 for live prose, and WP28-U1 cut into U1a, U1b-1 and U1b-2), against one merge (U7a-3). The count is flat, but readiness is high: all eight free WP28 studies are reviewed and ready, waiting only on U1a, which is in its fix round. When U1a lands, about nine units merge in a short run. WP27 is down to U5a and U7a-4 (building), then U5b, U8 and U9. The five later studies and U15 follow WP27's acceptance.
- **Strategy:** on the mission. The studies are design before code (R-18), and none changes a contract; findings are batched for one request sitting with him before the design acceptance. The lean stack holds: every core study recommends own code, under the new honesty rules (reasons per cell, blind scoring of the leaders, no option dropped or reweighted after scoring). The one outside dependency recommended is the MCP SDK with Click, in the adapter, which C-B5.19 already names, confirmed by point 17's spike. Q4's view reads by emit, so no contract change. The research record's strong Kleene claim was corrected (three engines, not four).
- **Load:** the five-minute average reached 45, partly from another project's tests on the same machine. New agents are held under 20, and builders run one suite at a time.
- **Clean-up:** no processes of mine. No merged worktrees: U7a-3's is gone, and U7a-4's branch reads as merged only because it has no commits yet.
- **PM:** PM13 since 14:01, about seven hours, still accurate (it caught the U1 overrun, the scoring tilt and the double-counted criterion). Not a quiet point: three units are building and U1a is in its fix round. The rotation goes at the next quiet point, after U1a and the eight studies merge and before WP27's closing units, with a hand-over written by PM13. A new PM card needs his click.

### Step-back, Wed 30 Dec 2026, 23:14 (ACE)
- **Measured (21:13 to now):** fourteen units merged to `dev`: WP27-U5a and U7a-4; WP28-U1a, U1b-1 and U1b-2, and the eight free studies (S1, S3, S6, S7, S8, S10, S12, S13, through one combined gate with a merge each), with S3's one-phrase fix. No package accepted. CI green on `dev` (last `e8494434`). The load spikes (up to 64) came mostly from another project's tests; now about 8.
- **Remaining work:** going down, 22 to 12 units. Three units were added by findings fixed under the mandate rather than deferred: WP27-U5c (the base enforces 'a replay writes nothing'), U5d (two guard defects in `state_check` found by S2) and U5e (U5c re-cut to a structural guard after its third review). Left: WP27 U5c and U5e (one gate together), U5d (at its gate), U5b, U8, U9; WP28 S2 (held for U5d), S4 and S9 (after U5b), S5 and S11 (after U8), U15.
- **Calls that moved it:** WP28's R-7 amended, so the later studies start by symbol rather than waiting for WP27's acceptance (S2 began at once). The number check tests substance within a tolerance, not format, and none of the eight studies had a substantive error. 'Not ranked' is allowed only between options that make the same decision. S12 follows its table (the MCP SDK with Click, the SDK already named by C-B5.19, confirmed by point 17's spike). A study scores a design against code with its known defects fixed (S2 after U5d).
- **Strategy:** on the mission. Design before code (R-18): the studies change no contract, and their contract findings are batched for one sitting with him before the design acceptance (sensor test against its own rule; the coupling slot has no contract; the oracle's per-call deadline; C-B5.22's 'tool'; S2's refusal with several guards). Lean stack: own code in the core throughout, with one adapter dependency (the SDK and Click). The spine: the base now enforces the move's identity and the replay rule itself.
- **Clean-up:** no processes of mine. No merged worktrees or branches left; `gate-u5d` is a live gate.
- **PM:** PM13 has run since 14:01, nine hours. Its accuracy holds, but three fix rounds today were sent unsized and reported after they ran. The rotation goes at the next quiet point, after U5d's merge with no unit at a gate. PM13 writes the hand-over now, and the PM14 card goes up for his click when it is ready.

### Step-back, Thu 31 Dec 2026, 01:13 (ACE)
- **Measured (23:13 to now):** seven units merged to `dev`: WP27-U5d, U5c and U5e (one gate), U5f, U5b-1 and U5b-2, and WP28-S2. No package accepted. CI green on `dev` (last `bad58907`), after one red at 23:4x caused by an ACE records row marked for his sight and not indexed. PM13 fixed it within minutes, and the ACE now indexes such rows in the same push and runs the trade-study tests first. Load about 6.
- **Remaining work:** going down, 12 to 8 units. Three were added by findings fixed and not deferred: U5f (a guard's reason could raise), and U5b re-cut in three after gds-core's DST-001 refused a disturbance input to a Policy. Left: WP27 U5b-3 (in review, with U5f's `isinstance` note folded in), U8 and U9; WP28 S4 and S9 (after U5b-3), S5 and S11 (after U8), and U15.
- **Strategy:** on the mission. The base now enforces C-B5.26 itself, declared on the actuate block, and the late receipt is a visible input, a twentieth block `receipt input` realising his 4.5 ruling. That joins the items for his sight at the design acceptance, with C-B5.24's wording, the estimator and the same-actor repeat. No contract text changed. The lean stack holds (`uv.lock` unchanged), and the base keeps no store: unmatched receipts are events, not held state.
- **Clean-up:** no processes of mine. No merged worktrees; `WP27-U5b` is the WIP source branch for U5b-3, removed after it merges.
- **PM:** the PM14 card has waited since 23:16 for his click, which is outside working hours. PM13 continues well: rounds since 23:16 were sized before they were sent, with one honest overrun reported. PM14 takes over whenever he starts it; the hand-over is kept current.

### Step-back, Thu 31 Dec 2026, 03:13 (ACE)
- **Measured (01:13 to now):** seven units merged to `dev`: WP27-U5b-3, U8, U8b and U9, and WP28-S4, S9 and S11. No package accepted. CI green on `dev` (last completed `84974436`), after one more red caused by an ACE row naming the sight table in passing (01:59). The ACE now runs the trade-study tests before every records push. Load spikes (to 134) came from another project's tests; now about 9.
- **Remaining work:** going down, 8 to 3 units. Two were added by defects found in the studies and fixed in WP27 first: U8b (missing refusal kinds) and U2b (the envelope's schema version, with version 1 covering today's fields so no hash moves). Left: WP27-U2b (building), WP28-S5 (reviewed, gates after U2b) and WP28-U15 (the index, Q4's seam and the Findings table). Then WP27's closing fresh reviews and the ACE's acceptance of WP27 and WP28, the design acceptance, and the sitting with him on the batched findings.
- **Strategy:** on the mission. Phase 3 calls made under the mandate: the estimate is not gated (C-B5.8 holds); the line and the ledger keep logical time inside, with recorded time stamped outside; the line's bound is 480 characters; the case id is escaped, and when cut keeps a digest. The batch for his sitting now holds ten contract questions (the sensor test, the coupling slot, the oracle deadline, C-B5.22's 'tool', several guards' refusal, the spent identity's memory, what an actuation carries, and S5's three). Lean stack: the one adapter dependency is unchanged (`uv.lock` unchanged). The base keeps no store.
- **Clean-up:** no processes of mine. No merged worktrees (U2b's branch reads as merged only because it has no commits yet).
- **PM:** the PM14 card is still unstarted, outside his hours. PM13, now thirteen hours in, keeps its work sized and honest (two slips reported this period, neither causing harm). The next natural boundary is WP27's acceptance, where the PM13-to-PM14 hand-over is refreshed.

### Step-back, Thu 31 Dec 2026, 05:13 (ACE)
- **Measured (03:13 to now):** nine merges to `dev`: WP27-U2b, U2c, U10 and U11a; WP28-S5, the three re-read units and U15. WP27 accepted at 04:34. CI green on `dev` (last completed `5a3709c0`). One more records slip (04:34): the sight check ran but was piped through `tail`, so a failing commit was pushed and fixed within two minutes. Records commits are now gated on the check's exit code. Load about 8.
- **Remaining work:** going down, 3 to 0 build units. WP28's closing review is running, and its verdict comes to the ACE for acceptance. Then the design acceptance (MISSION-3.md, phase 3 row), with one sitting for him: the batched contract and glossary requests in the design record's Findings table, and the items for his review indexed there. Then phase 4 and M7.
- **Strategy:** on the mission. Design before code (R-18) holds: every study's call is recorded (04:49), every finding sorted (04:54), and phase 4's inputs are listed in the index. Lean stack: no study adds a core dependency, `uv.lock` unchanged; the adapter's only dependencies are `mcp` and Click, chosen by S12, and enter in phase 4. The vacuous vocabulary step is closed (U11a); the per-word sweep is a phase 4 deferral.
- **Clean-up:** no processes of mine; no WP or ci branches left; one worktree beyond the main checkout (the closing review's), PM13's.
- **PM:** PM13 is about fifteen hours in. Phase 3's build units are done, a natural boundary: PM14 (card task_c682e2c8, still unstarted) takes phase 4. The hand-over in `work-packages/handover-PM14.md` is refreshed by PM13 at WP28's acceptance.

### Step-back, Thu 31 Dec 2026, 07:13 (ACE)
- **Measured (05:13 to now):** one merge to `dev`: WP28-U16, request 6 (`4ad2f97e7`). No package accepted. CI green on `dev` (`85ea1eb5`). No units in flight since about 05:50. Load about 3.
- **Remaining work:** flat by design: no build unit remains before the design acceptance. Request 6 (fourteen questions) and the ten completed changes for his review were sent to him at about 05:3x, in one sitting. The critical path is his answers, then the applying package (scoped from them), then WP28's acceptance as the design acceptance and phase 4. Flat here is a gate, not a stall: nothing under the mandate can move the path, and no unit is started speculatively against his rulings.
- **Strategy:** on the mission. Design before code (R-18) is held at its gate. Lean stack is unchanged (`uv.lock` unchanged; core dependencies none).
- **Clean-up:** no processes of mine; no worktrees beyond the main checkout; no WP or ci branches.
- **PM:** PM13 stands by, with the hand-over current. A quiet point and the phase boundary: PM14 (card task_c682e2c8) takes the applying package and phase 4 once he starts it; until then PM13 carries on.

### Step-back, Thu 31 Dec 2026, 09:13 (ACE)
- **Measured (07:13 to now):** his sitting on request 6 (07:57 to 08:3x) changed the path. He ruled 6.1 (c), 6.7 (b) and 6.14 (the signal and verdict mapping), folded eleven ledger, identity and ordering questions into new work, and reopened the potential (item 2). Two packages were scoped and approved: WP30 (the sequencing engine to design parity) and WP31 (the rulings applied). PM14 took over from PM13 at about 08:32. Four merges to `dev`: WP30-U1 (the spike) and U2a to U2c (research by source class). No package accepted. CI green (last completed `5fafd3a8`; head pending). Load about 15.
- **Remaining work:** it rose, by his direction: WP30 (U2d synthesis, U2e 6.4's study, U3 design and next request, U4 his changes) and WP31 (U1 text in fix round, U2 the potentials check with request 7, U2b the rule-form defect in gate, then U3 to U6 after his review). The design acceptance waits for both, and then for his review of the whole design at one level.
- **Strategy:** on the mission, with phase 3 extended by his direction. Design before code holds: WP30 writes no `spec/`, and WP31's `spec/` waits for his review, the only exception being WP31-U2b, a defect fix in existing code under the mandate. Lean stack: `uv.lock` unchanged. Two corrections of mine this period: the gds-core rationale for *signal* was looser than stated (the term's scope stands, and WP31's trace maps it per block), and the request numbering (WP31's question is request 7).
- **Clean-up:** no processes of mine. The merged WP30-U1 and U2a to U2c worktrees and branches are still present. PM14 was told at 09:12 to remove them and to clean up after every gate (his ask at 09:0x). Checked again at the next drift check.
- **PM:** PM14 is new (since 08:32). No rotation due.

### Step-back, Thu 31 Dec 2026, 11:35 (ACE)

- **Measured since 09:13:** five merges into `dev`: WP30's research record (`928fd3206`); WP31-U1, the text he approved (`627533b07`); WP31-U2, the potentials check and request 7 (`f7cc91d3d`); fix-pruning-renames, a latent test defect that turned `dev` red for about an hour (`c6dddd271`); and WP31-U3, 6.14 in `spec/` (`ebb21f4df`). No package accepted. CI green on `99b14d703`; load 9.
- **His sittings:** WP31's text and request 7 (09:51), and WP31-U7's text, with a SHOULD failure that warns (11:1x), both approved as written.
- **Units in flight:** WP30-U3b (the engine's contract text, in its fix round); WP31-U4 (6.1 in `spec/`, a two-call round); WP31-U5 (6.7 in `spec/`, gating with U7); WP31-U3c (`receipt`).
- **Remaining work:** 10 units (11 at 09:16). Seven closed and six added: WP30-U3 split in three; WP31-U7a, U7b and U3c, from his rulings; the pruning fix. Each addition comes from a ruling or a defect, not from drift.
- **Strategy:** design before code holds (R-18): `spec/` follows only text he has seen. The engine stays at parity: twelve functions, rules from the ledger slot, and six questions to request 8, with no ledger software chosen. Phase 3's close is unchanged: WP30's text and request 8, his review of the whole design at one level, then WP28's acceptance and M7.
- **Cleanup:** no processes of mine. WP31-U7a and U7b are in WP31-U7, and WP30-U3a is in WP30-U3b, so PM14 removes those three worktrees and branches now. There are no stale `ci/` branches.
- **PM:** PM14 stays (started 08:32, mid-flow); rotate at phase 3's close.

### Step-back, Thu 31 Dec 2026, 14:47 (ACE)

- **Measured since 11:34:** two merges into `dev`: WP31-U3c, *receipt* (`e856cb248`), and WP31-U4, 6.1's shape check (`4c6ad00c2`). WP30's approved text is in its gate (`WP30-U3c`). No package accepted. CI green on `b2eae62d3`; load 6.
- **His sittings:** WP31-U7 approved (a SHOULD failure warns). In the fifth sitting, WP30's text was approved; 8.2 (readings held apart, fused only by an explicit policy), 8.3 (the custodian bounds, and a game may only shorten them), 8.4 (a write is atomic, an execute is unresolved), 8.5 (rename the wrapper) and 8.6 (per move, composing for the fourth form) were ruled. 8.1 was not ruled: he asked for an expert agent and a plain option sheet with pros and cons.
- **Remaining work:** 11 units (10 at 11:34). Three closed (WP31-U3c, WP31-U4, his review of WP30's text) and four added: WP31-U4b, the sensor's None, a defect; and WP30's three follow-ups from the fifth sitting (the 8.1 sheet, the text for 8.2, 8.3, 8.4 and 8.6, and the 8.5 candidates). The rise comes from his rulings and a defect, not from drift.
- **Lesson:** request 8's 8.1 was too technical to put to him as options alone. Questions to him at this depth come with pros and cons in plain terms, as 8.4 to 8.6 then did. That goes in the design record's practice for requests from now on.
- **Strategy:** design before code holds: WP30 writes no `spec/`, and WP31's `spec/` follows text he approved. Phase 3 closes after WP30's follow-ups and WP31's last units, then his review of the whole design, WP28's acceptance and M7.
- **Cleanup:** no processes of mine. Worktrees are live units only (WP30-U3b, U3c, WP31-U5, U7) plus the gate tree. PM14 stays mid-flow.

### Step-back, Thu 31 Dec 2026, 15:13 (ACE; 40 minutes after the last, as the schedule fired)

- **Measured since 14:47:** one merge, WP30-U3c, his approved text (`36a90fdc4`). WP31-U5 with U7 is in its gate. No package accepted. CI green.
- **His answers:** 8.4's *execute* is the glossary's (an oracle working something out), so the ACE's 14:46 reading was corrected.
- **Remaining work:** 10 units: WP30-U4, U5, U6, U7 and U8 (U5 and U6 joined as U56 for his sitting); WP31-U5, U7a, U7b, U6 and U4b. In chat at 15:0x and 15:1x the ACE said 12 and then 13. Both were miscounts that did not take off WP30-U3a to U3c, merged at `36a90fdc4`. Corrected here and to him.
- **Rework:** WP31-U5 took four rounds (one over the cap, one failed delta review). Round 4 passed and no re-cut was needed. The per-fact read is the weak spot: its last defect (an overwrite) is in WP31-U4b.
- **Strategy:** holds. WP30 writes no `spec/`. Questions to him now come with plain pros and cons (the 14:4x lesson), as WP30-U4, U7 and U8 do. Phase 3 closes after his sixth sitting (the three sheets and WP30-U56), WP31's last units, his review of the whole design, then WP28's acceptance and M7.
- **Cleanup:** no processes of mine. WP30-U5 and U6 are absorbed into U56 and are removed once U56 is reviewed. PM14 stays.

- **Thu 31 Dec 2026, 15:52, load over the cap (ACE):** the one-minute load is 43.7, against the cap of 25, with U4c's full check and four writers running tests at once. PM14 is told to hold every unit's full suite until the load is under 20: writers run only the targeted tests of the files they touch, and \`check.sh --full\` runs alone.

### Step-back, Thu 31 Dec 2026, 17:17 (ACE)

- **Measured since 15:13:** nine merges into `dev`: WP31-U4b, U4c, U4d with U4f, U4e, U4g, U4h, U4i and U4j (the unknown mark through sensors, updates, metrics and forecasts, and inform only never refusing), and WP30-pack, his approved 8.2 to 8.6 text. The last gate ran 4,027 tests. No package accepted. CI green on every merge. Load about 10.
- **His sittings:** the sixth (8.1 (b), *bundle*, the listing as a lookup, Q2 (b) by identity, Q3's two switches) and the seventh (WP30-join approved; refusals link in the case's chain with identity gates revisited; a coupled guard cached per session; the execute's job bounded; the null as written; *settle first* and *judge in order*). The load figure became a warning, not a gate, in his words.
- **Remaining work:** 5 units (10 at 15:13): WP30-join (in its gate), WP30-U13 (the seventh sitting's text), WP30's closing records; WP31-U4k (a measure that raises, the rerun never under-reporting) and WP31-U6 (records and the closing review). Thirteen units were added since 15:13, each from his rulings or a defect found in review, and eighteen closed.
- **Rework:** WP31's unknown mark took eight small units (U4b to U4k), each finding the next edge (an overwrite, an update over an unknown prior, metrics, forecasts, inform only). Each unit stayed near the cap, and every finding was fixed, not deferred. U4k closes the last found edge.
- **Strategy:** holds. Design before code: WP30 writes no `spec/`, and WP31's `spec/` follows text he approved (U7, request 7). The *bundle* renames and the sequencing machinery wait for phase 4. Phase 3 closes after WP30-U13 goes back to him, WP31-U6, his review of the whole design at one level, then WP28's acceptance and M7.
- **Cleanup:** no processes of mine. WP30-U10, U11, U12 and U12b are absorbed into WP30-join, and their worktrees and branches go when it merges. No stale `ci/` branches. PM14 stays (started 08:32, mid-flow); rotate at phase 3's close.

### Step-back, Thu 31 Dec 2026, 19:26 (ACE)

- **Last two hours:** 10 merges to dev: WP30-join, U13 (his eighth sitting), U14 and the review; WP31's U4k to U4n stack, U6a, U6c and U6d; WP32's U1 to U5 and U6. CI is green on each completed run. No package accepted yet. WP30 is accepted once U15 merges (the G-1 fix forward, 18:5x).
- **In flight:** WP31-U6e, U6f (the repeat's state now, found by WP32-U7's proof) and U6g; WP32-U7 (Hypothesis run; TLA+ allowed by him, pinned by digest).
- **Remaining:** about 7 units (WP30-U15; WP31 U6e, U6f, U6g, U6b; WP32 U7, U8), down from 16 at 17:45. WP31's frozen list admits only contract-breaking defects, and three such were found (U6c, U6d, U6f), each small.
- **Strategy:** holds. Design before code (R-18): only spec fixes for defects against approved contracts touch `spec/`. WP32 recommends building the engine, with TLA+ and Hypothesis as checks, which keeps the stack lean. The spine: WP30, WP31 and WP32 close, then his whole-design review, WP28's acceptance, and M7.
- **Clean-up:** no processes of mine; every worktree is live (WP31-U6e, U6g, WP32-U7).
- **PM:** PM14 stays until WP30, WP31 and WP32 close, the quiet point before his review; then rotate.

### Step-back, Thu 31 Dec 2026, 21:13 (ACE)

- **Last two hours:** 10 merges to dev: WP30-U15; WP32-U6b and U6c (the four-option trade, the call to adopt CometBFT), U7, U8 and the review; WP31-U6e, U6f, U6g, U6h and U6i. CI green on each. **Accepted:** WP30 and WP32.
- **His input:** adopt rather than invent, with his low-level rulings not canon; the trade as three engines against building; the atomic write yielded. WP32's call moved from build to adopt on it.
- **In flight:** WP31-U6j (one boundary around game-supplied code, 331 lines, in review). Then U6b (the records and closing list) and WP31's acceptance review.
- **Remaining:** about 2 units, down from 8 at 19:40. The unhashable-value class took six units (U6c to U6j); U6j closes it at one boundary, and later finds fold into it.
- **Strategy:** holds. Design before code (R-18): `spec/` changes only fix defects against approved contracts. The lean stack is kept: adopting CometBFT puts sequencing in a mature engine, with TLA+ and Hypothesis as checks. The spine: WP31 closes, then his review of the whole design, WP28's acceptance, and M7.
- **Clean-up:** no processes of mine; no merged local branches or `ci/` branches left; one live worktree (WP31-U6j).
- **PM:** PM14 stays until WP31 is accepted, then rotates to PM15, who prepares his review of the whole design.

### Step-back, Thu 31 Dec 2026, 23:13 (ACE)

- **Last two hours:** 2 merges to dev: WP31-U6j (one boundary for game-supplied code, after three delta rounds) and U6b (WP31's records). CI green. No new acceptance. WP31's first acceptance review did not recommend acceptance: three defects (G-1 measure output, G-2 a dropped fix reopened, G-3 stale citations), fixed forward in U6k, which is reviewed and going to its gate; the review is then rerun.
- **Remaining:** U6k's gate and the rerun of WP31's acceptance review, down from about 2 units at 21:13. The slope is flat in units, because each acceptance check has found small defects, and every one is fixed forward, not deferred.
- **Strategy:** holds. Design before code (R-18). The items for his review of the whole design are gathered in WP30's, WP31's and WP32's closing lists and rows, including the new C-B2.4 and C-P3.3 non-negativity question and *envelope*'s physical sense.
- **Clean-up:** no processes of mine; no merged local branches; live worktrees WP31-review and WP31-U6k.
- **PM:** PM14 stays until WP31 is accepted (a quiet point is near), then rotates to PM15 for his review's packet.

### PM rotation, Thu 31 Dec 2026, 23:44 (ACE)

- PM14 rotated out at phase 3's close, after WP30, WP31 and WP32 were accepted. Its handover is at the top of `work-packages/board.md`. Nothing in flight; no unit, gate or ci branch left; the main checkout only.
- PM15 is proposed to the chief engineer as a session card. Its brief: the local-paths records unit (WP31 O-5) first, then the packet for his review of the whole design and WP28's closing. Re-entry: read this log, the board's handover, and the three packages' reviews.

### Step-back, Fri 01 Jan 2027, 01:13 (ACE)

- **Last two hours:** 17 merge commits on dev's first-parent line, through gates pm15-1 and pm15-2: WP31-U6k, WP31's acceptance review, WP31-O5 (local paths out of the records, with a check), WP28-U17 and U17b (the packet), WP28's acceptance review, WP28-U18a to U18c (the studies re-read, S7 re-cut to C-K7), and WP33-U1 and U2. **WP31 accepted.** CI green on dev.
- **In flight:** WP33-U3 (the bindings, 790 hand lines, reviewed in two halves) in gate pm15-3; U4 to U6 to follow. WP28 waits only on his review of the packet (G-3, G-5).
- **Remaining:** up, then down. Scope was added by his allowance of the round trip (WP33, six units), and three of them are done or in the gate. WP28's own work is done but for his review.
- **Strategy:** holds. R-18: WP33 is a proof, not base code; no contract, `spec/`, lock or `check.sh` change. The lean stack holds: the bindings' dependency runs with `uv run --with`. Two findings for his packet: recent CometBFT releases ship no binaries; the support and cryptography posture is pin and keep an exit.
- **Load:** 55 at the time of the check, mostly from processes outside byoo (another project's test runs and system indexing), not mine; a warning only.
- **Clean-up:** no processes of mine; no merged local branches; live worktrees gate-pm15-3 and WP33-U3. PM13 still reports live work and was left for him to archive.
- **PM:** PM15 stays; started at 23:4x, no rotation point yet.

### Step-back, Fri 01 Jan 2027, 03:13 (ACE)

- **Last two hours:** 10 merge commits on dev's first-parent line, through gates pm15-3 to pm15-7: WP33-U3 (the bindings), U4 (the fishery through the real node, 10 calls with 0 differences), U5b (the actuator worker outside `FinalizeBlock`, 10 of 10), U5 (the profile, P-4, L-6, L-7, N-3) and U6 (latency: 0.14 s a request at a 10 ms block wait); WP34-U1 to U3 (hookup layer: the platforms' SDKs lead, KOI-net fifth); WP35-M5 (time); WP36-K1 (the closure table). CI green. No package accepted in the window.
- **Scope added, all by his words tonight:** WP34 (02:0x), WP35 (02:08, 02:09), WP36 (02:21, the closure), and the standing rule on gaps and re-trades (02:22). The packet gained H6 to H9, and the amendment text waits for him.
- **In flight:** gate pm15-8 (WP35-M1, M3, WP34-U3b) in CI; WP35-M2, M4 and M7a writing; WP35-C1, WP28-U19 and WP33-U7 (the harness race, at its root) queued for the next gate.
- **Remaining:** up sharply by his scope, now falling. WP33 is near acceptance; WP34 needs U4; WP35 has coverage C2 to C6 and the remaining mitigations; WP36 has E1 to E5 and K2.
- **Strategy:** holds. R-18: all new code is proof at phase 3 under his 02:21 reading; no contract, `spec/`, lock or `check.sh` change except the prose check's reach (U19, a check fix). The lean stack holds: bindings and the websocket library run by pinned `--with`.
- **Method notes:** a flaky restart test was traced to its cause (the node not yet accepting connections), not retried away, and the same race is being fixed in WP33's harness. Two overruns were recorded (U3 at 790 lines, U5b at 590 against 340).
- **Clean-up:** no processes of mine; no merged local branches; 11 worktrees, all live.
- **PM:** PM15 has run since 23:4x with a long transcript. There is no quiet point while a gate and three writers are live. It rotates at the next quiet point, likely after WP33's acceptance; PM16's brief is drafted then from the board's handover.

### Step-back, Fri 01 Jan 2027, 05:13 (ACE)

- **Last two hours:** four gates merged (pm15-8 to pm15-11), about 30 units: WP35-M1 to M7d (the mitigations), C1 to C4b and C6/C6b (coverage: all six example games through the node, every sequence matching its record), WP33-U6 to U8, WP34-U2 to U4, WP28-U19 (the prose check over `notes/mission-3` and `notes/directions`). CI green. **Accepted:** WP33 and WP34 at 04:11.
- **In flight:** gate pm15-12 (C5, C5b); M7b, failed review, fixed forward as M7e (and M7f if option (g) wins); C7 (the one serialised harness edit) briefed; then C8, the coverage gate, and WP36-E1 to E5, K2.
- **Remaining:** falling, at about 12 units from a peak of 27. New gaps keep arriving from the node runs (F-13 to F-15, G-E1, the listing oracle, C-K4.3 in `spec/`). Each was traded or placed, none deferred.
- **Strategy:** holds. R-18: code is proof at phase 3 in `notes/mission-3/`, no contract or `spec/` edit. Three `spec/` gaps found (G-N2, C-K4.3, C-B5.3's listing) are placed as phase 4 inputs for him. The lean stack holds.
- **Method:** the reviews are catching real errors, including two of the ACE's (the 00:23 S7 premise earlier; the 04:2x engines claim, corrected at 05:1x). The node runs found our own proof code copying a `spec/` defect (the listing's oracle call), now fixed to the contract.
- **For him in the morning:** the packet (A1, A3, H1 to H16, V1 to V12, H15 a flipped ruling, two reopened records), the MISSION-3 amendment text, and the private names in older public records (three options).
- **Clean-up:** no processes of mine; no merged local branches; four live worktrees.
- **PM:** a rotation needs his click; PM15 continues, with the board's handover kept current.

### Step-back, Fri 01 Jan 2027, 07:13 (ACE)

- **Last two hours:** three gates merged (pm15-12 to pm15-14): WP35-C5/C5b (harbour coverage), M7b/M7e/M7f (replay through the worker, now working on the default (g), V13 to him), and C7/C7b (the harness: one credential carrier, the app hash on results rather than the system of record, identity tied to entry by a keyed tag verified before commit, no index for a failed identification). CI green, with the full tier at baseline 4257. No package accepted.
- **In flight:** WP35-C7c (the node's own entry-refusal record, C-B3.8/F-6, and the resent-tag nonce); WP36-E1a (the extended fishery's declaration, in process, no node); WP35-S is drafted and reviewed, waiting on C7c and C8's rows. C8 waits on C7c, since they touch the same files.
- **Remaining:** about 12 units, falling slowly. Each node run still turns up real gaps (identity forgery, the missing refusal record, the resent tag), fixed forward rather than deferred. The critical path is serial through the harness, and E1 was split so the declaration runs alongside.
- **Strategy:** holds. Proof code only, under `notes/mission-3/`; no contract or `spec/` edit; `spec/` gaps placed as phase 4 inputs. The ACE revised one of its own calls (the tag in `FinalizeBlock`) when the review showed it broke keyless replay.
- **Method:** the reviews keep catching errors, including two citation slips by the ACE (R-7), now qualified. Gates now keep the full check's whole output.
- **Clean-up:** no processes of mine; no merged local branches.
- **PM:** PM15 continues; a rotation needs his click.

### Step-back, Fri 01 Jan 2027, 09:13 (ACE)

- **Last two hours:** gates pm15-15 and pm15-16 (C7b/C7c) merged earlier; gate pm15-17 (WP36-T2 alone) is now running its full check. He commissioned a VSM review of an organisation run on byoo (`notes/consultations/vsm-byoo-substrate.md`, non-binding), then named incident reporting and response as the first gap (WP36-T2, narrowed to detect, report, triage and escalate) and opened WP37, a research sprint on response paths: (A) a response acting on the game, (B) envelope maintenance inside the game, framed as slots (amendment 1) and as the smallest set of affordances at three levels (amendment 2). A3 was withdrawn on his word ("just research"): his framing of a byoo game as the organisation's computational policy and ledger machine, and the envelope pattern, are research input only.
- **In flight:** WP35 C7d (fix merged into C7f), C7f (reviewed), C7g and then C7e: the four gate together. WP37 A1 and B1 are in fresh review. WP35-S waits on C8.
- **Remaining:** WP35's chain (C7d to C7g and C7e, C8, coverage gate, S, the close); WP36's E units and T units; WP37's seven units. Work rose with WP37, as a research sprint does; it is bounded by its scope.
- **Defects:** the security review's kind-binding finding (C7e), C7d's repeated refusal record (fixed), and a red dev from an absolute path in a brief (fixed at 2c85a7469, CI re-running). All fixed forward.
- **Strategy:** holds. Proof code only; no contract or `spec/` edit; glossary and contract text proposed for him.
- **Clean-up:** no processes of mine; WP35-C7d's worktree can go once its gate merges.
- **PM:** PM15 continues; a rotation needs his click.

### Step-back, Fri 01 Jan 2027, 11:12 (ACE)

- **Last two hours:** gates pm15-17 (WP36-T2, WP37-A1, B1), pm15-18 (the frozen expiry chain C7d to C7h and C7e; WP37-A2, B2, S) and pm15-19 (GL-ORG, *organisation* in the glossary by his ruling) merged; CI green on each gate tip, dev's run on `bcdbc3f0b` running. WP37's documents are done: nine needs at rung 0 with guides, N2 at rung 1, N10's ledger-down part at rung 2 (H20). At his request the packet was rebuilt as a design brief (earlier versions kept in git), the path to phase 3's close written (`work-packages/MISSION-3-phase-3-close-path.md`), and his side-quest notes saved in `notes/inputs/`.
- **In flight:** WP35-C8, then the coverage gate and S. His review of the brief is open.
- **Remaining:** WP35's C8, coverage gate, S, close; WP36's E1b to E5, K2, T units, close; WP37's F1 and F2 and close; WP28 after his review.
- **Defects:** C7g's halt (closed in C7h); C7e's C-B5.29 regression (closed in its round); my loose reading of the provisioned agent and of *role* in the glossary text (both corrected in review). All fixed forward; none deferred.
- **Strategy:** holds. The path's longest chain is C8 → coverage gate → WP36's fishery → WP37's runs → WP28; his brief review runs beside it.
- **Clean-up:** no processes of mine; worktrees are WP35-C8 and WP35-S only.
- **PM:** PM15 continues; a rotation needs his click.

### Step-back, Fri 01 Jan 2027, 13:12 (ACE)

- **Since 11:12:**
  - His rulings: the layered governance surface (11:55), merged with six review fixes; the engine is a slot (12:13).
  - The review round triaged.
  - Gate pm15-20 merged (G5 to G8).
  - WP38, the identity slot study, commissioned at his direction (12:21); I1 to I4, I4b and I2b built.
  - G5b traded rather than deferred.
- **My calls this stretch:**
  - C8b's default for an unanswered reading;
  - G5b's settling text, with the stale test kept;
  - I2b opened.
- **Corrected:** my clause that a queued move expires at a bound; C-B5.16 sets no timeout, and the clause is withdrawn.
- **Slip:** two records sent before they were pushed (the WP28 G units at about 12:14; I2b at 12:52), once because the "his sight" index test failed first. Fix: run the records gate before writing the message.
- **Flips for his sight:** I2's stable subject (pairwise to the provider's public id, close); I4's actuation pick (ask the outside system first, a three-way close call).
- **Base defects listed for phase 4, in the packet, not hidden:**
  - an invented receipt for bare games;
  - the stale check living only in test support;
  - the crash on an unanswered stamp reading.
- **Strategy:** holds. Critical path: gate pm15-21 (C8, C8b, U20), then the coverage gate, WP35-S, WP36's fishery, WP37's runs, and WP28 with the fresh packet. WP38 runs beside it and feeds one identity item into the packet.
- **Clean-up:** no processes of mine. The worktrees are all live units; merged ones were removed after pm15-20.
- **Load:** 12. **CI:** green on `3ca59f3a`.
- **PM:** PM15 continues; a rotation needs his click.
- **Measure, last two hours (addendum at the scheduled step-back):**
  - 7 merges into dev, including gates pm15-19 and pm15-20. Gate pm15-21 (C8, C8b, U20) is in its last checks.
  - No package accepted this stretch.
  - About 10 units in flight: G5b; I1 to I4, I4b and I2b ready or in review; the three in pm15-21.
  - CI: no failures in the last ten runs; the cancelled ones were replaced by newer pushes.
- **Is remaining work going down?** Not yet: it rose from 21 to about 25. He added scope at 12:21 (WP38, eight units), and G5b and I2b came out of findings. Since 12:16, nine units have closed (G5 to G8, and the WP38 units built or reviewed). The burn-down should turn once pm15-21 and the WP38 gate merge.
- **Against MISSION-3.md:** design before code (R-18) holds; every pick is proposed text, and the base defects are phase 4 inputs. The stack stays lean: no new dependency, and the broker is read, not run. The spine (C8, the coverage gate, the fishery, the runs, WP28) is unchanged.
- **Clean-up:** no processes of mine. The uv and pytest processes running now belong to other sessions in glassbox; I leave them. Merged worktrees are gone; gate pm15-20's branch was removed by the PM.
- **Rotation:** not now. PM15 is mid-gate and holds the WP38 context. A quiet point comes after the WP38 gate; a rotation needs his click.

### Step-back, Fri 01 Jan 2027, 15:13 (ACE)

- **Measure, last two hours:**
  - Merges into dev: gates pm15-21, 22 and 23, WP38's review, and the design candidate.
  - Accepted: WP38, the identity study, at 14:23.
  - In flight: WP35's C8i and C8j. Ready for the coverage gate: C8c to C8h and S2. The PM is drafting the contract-text package's scope.
  - CI: no failures in the last fifteen runs.
- **His read:** he is reading the design candidate. At 15:10 he said its engine questions were in the weeds and that I was asking him to relitigate decisions he'd said he shouldn't make. He was right. I decided every low-level item as a default (15:12), re-cut the candidate into a plain list for his sight, and kept only the mission amendment's text as his. Lesson saved: low-level contract text is mine as a default, not a ruling for him, despite R-15's wording.
- **Is remaining work going down?** Yes: 20 units at 14:16, about 18 now. WP38 closed; C8g and C8h came from findings. The contract-text package will add a few units before WP28's acceptance.
- **Against MISSION-3.md:** design before code holds. Base defects and the step-bound meter are phase 4 inputs; harness fixes stay in harness code. The stack stays lean: no dependency added, and the sandbox meter's binary would be his. The spine: coverage gate, then WP36, WP37 and WP28, with the text package before acceptance.
- **Slips this stretch:**
  - I sent an O-21 call in the same step as its record, and the index check failed first. The fix: never send in parallel with recording.
  - The PM pushed a brief holding a generic temporary path, with no personal detail, fixed within a minute.
- **Clean-up:** no processes of mine. The running uv and python processes are WP35-C8d's writer's. Merged worktrees and branches are gone.
- **Rotation:** not now. His read is in progress, and PM15 holds the WP35 context. The next quiet point is after the coverage gate; a rotation needs his click.

### Step-back, Fri 01 Jan 2027, 17:13 (ACE)

- **Measure, last two hours:**
  - Merges into dev: gate pm15-24 (all of WP35's coverage work, S and C8c to C8k) and gate pm15-25 (WP39-C1 to C3 and G1).
  - His approvals: the mission amendment (applied to `MISSION-3.md`) and the glossary's *base* and *guard*, at 16:09.
  - Accepted: none.
  - In flight: gate pm15-26 (WP36-E1b), WP39-C4 and R, WP35-S3 (the records fixes before acceptance), WP40's scope.
  - CI: no failures in the last twenty runs.
- **Strategy against MISSION-3.md:**
  - Design before code holds: WP39 is contract text only; harness fixes stay in harness code; base defects are phase 4 inputs.
  - The stack stays lean, with no dependency added.
  - The spine is served by WP40, his four new design-test games (guild, supply chain, media outlet, professional services firm), each from a research spike with its action situation and hookups, testing ease and expressiveness without touching the base.
  - The engine is now defined by what a filling does, at his direction, and chain vocabulary is kept out of the public framing.
- **Is remaining work going down?** Yes, to about 16 units from 19 at 16:16. WP40 counts as one until its scope splits it, so the measure will rise when it does. That is added scope at his direction, not rework.
- **Slips:** the PM pushed records twice while CI ran (disclosed; no effect). My earlier candidate text lagged WP35 and the engine restatement; both are fixed.
- **Privacy:** his pilot and a private demonstrator stay unnamed (elided in the rows); a private concept note of his is abstracted, not cited. Saved as memory.
- **Clean-up:** no processes of mine; merged WP35 and WP39 worktrees and branches removed by the PM.
- **Rotation:** not now; PM15 holds WP35, WP36, WP39 and WP40 in flight. The next quiet point is after WP28's acceptance. It needs his click.

### Step-back, Fri 01 Jan 2027, 19:14 (ACE)

- **Merged in two hours:** six gates, pm15-26 to pm15-31, each with CI green. pm15-31's first run failed one records test, which was fixed and re-run green before the merge was pushed. They carried:
  - the extended fishery through the node (E1b, E2);
  - WP39's last units (C4, R, G2, R2);
  - WP35's records;
  - WP37's F1 and F2 and the harness fixes H1 and H2;
  - WP40's four spikes, their three deeper reading units, and the four level 1 games.
- **Accepted:** WP35.
- **His rulings:**
  - the identity wording, option A;
  - the guard may see who is moving, option A;
  - the *world model* line, option A;
  - the milestone branches deleted.
- **The critical path converges:** the closure table's missing rows are 13 to 4 across built branches, with E3c and E5 covering the rest.
- **Candidate list:** the phase 4 base defects grew from 11 to 21, each found by a game or the closure and none hidden, plus N1 to N4 for stand-ins that aren't defects.
- **Is remaining work going down?** Not in units. It is about 31 against 29 two hours ago, from my count by package, since the board lags again. The rise is scope: the 4 x 3 grid (my call, informed by conversation with him), the guide fixes (amendment 2), and the T units his rulings need. The measure that matters, the closure's missing rows, is falling fast.
- **Converge to done:** WP40's scope is frozen at amendment 2. No more games or levels. Findings go through T units and the candidate only.
- **Strategy against MISSION-3.md:**
  - design before code (R-18): `spec/` defects are listed for phase 4, not fixed now, and the games are test fixtures;
  - the stack is unchanged, with no new dependency;
  - contract changes of meaning went to him, and lower text is the ACE's, as R-15 reads.
- **Slips:**
  - shared-index commit races, both ways, were fixed with a private index on the PM's side and re-staging with checks on mine;
  - I sent twice before the record's commit succeeded, saved to memory;
  - the PM committed a local path and an unindexed sight row, both caught before any push;
  - the PM merged a gate before reading CI, with nothing pushed;
  - I recorded his conversation as canon on WP40's levels, corrected, and the rule saved ("if i don't ask you to canonize something then its just conversation").
- **Clean-up:** no processes of mine. The PM removed the merged worktrees and branches at each gate, and the milestone branches are gone from GitHub.
- **Rotation:** not now. PM15 holds WP36, WP37, WP39 and WP40 in flight. The quiet point is after WP28's acceptance, with his click.

### Step-back, Fri 01 Jan 2027, 21:09 (ACE)

- **Measure, last two hours:**
  - five gates merged (pm15-32 to pm15-36), CI green on each;
  - WP39 accepted (19:22);
  - his three 19:30 rulings asked and applied (T5's (a), a listing reads the recorded coupling answer, assembly checks without calling), with the oracle sweep's contract text (WP28-T1 to T3) on dev;
  - the closure's missing rows: 4 on dev, and 0 once E3c's re-cut merges.
- **Is remaining work going down?** Yes, at last. From the board, 20 remain (3 active, 1 built, 5 review, 9 todo, 2 writing), against about 31 at 19:14, with 44 merged. Scope added inside frozen packages (E3a2, E4c, K0, K3, T6, E5b, WP28-T4, WP40-T6) came from reviews. No package or game was added.
- **Critical path:** WP36.
  - E3c (the read-path re-cut, five rounds), E3a2 (the delta review of D and E), E4b (rounds A and B), E5b (rounds A and B), then K2.
  - WP37's F1c and F2c are near gate, and WP40's level 2 is four writers in.
  - Then WP28's G-1 and G-4, and the packet to him. It holds his open items: H20, the C-B2.4 against C-K4.7 clause, and locking the pins for CI.
- **Phase 4 list:** base defects 12 to 29 this session (29 in all), N1 to N5, and the clock item and the stuck-call cap among the engine inputs. Each came from a game, the fishery, the sweep or a review. None is a phase 3 code defect; those are fixed now.
- **Rework and slips:**
  - E3a2 overran three times, so a writer with two overruns now sends numstat before committing;
  - I reopened E3c-G1 on evidence (my 19:46 acceptance wasn't sound);
  - the PM pushed once on a test command that ran nothing, reran it green, and now reads counts first;
  - 56 design test files ran at no gate (K0 fixes it in part, the gate rule covers the rest), and the design's code went unlinted (K0 round B).
- **Strategy against MISSION-3.md:** design first (R-18): `spec/` stays as it is, and its lags are listed. Contract meaning goes to him, lower text is mine (R-15). There's no new dependency; the pins in CI are his.
- **Clean-up:** no processes of mine. The worktrees are all live units. E3b's is kept until E3c, which carries it, merges.
- **Rotation:** not now. PM15 holds many units in flight. The quiet point is after WP28's acceptance, with his click.

- **Addendum at the scheduled step-back (Fri 01 Jan 2027, 21:13):** the 21:09 step-back above stands, measured minutes ago. Since then gate pm15-37 has opened (WP40-G0, T6, G2.2 and G3.2, WP37-F1c, WP28-T4), and G1.2 and G4.2 are ready for the next gate. I have no processes of my own, and every worktree is a live unit. No rotation.

### Step-back, Fri 01 Jan 2027, 23:13 (ACE)

- **Measure, last two hours:**
  - four gates merged (pm15-37 to pm15-40), CI green on each, with 14 of the last 20 dev runs green and 5 cancelled (superseded pushes), none red;
  - the pinned design tests now run in CI (K0, then K4's dev-only group): 220 become 368 passed, at no visible cost in CI time (3 min 07 s);
  - no package accepted;
  - his answers: N9's disputes go to a role the governance game declares; H20 needs no rule (physical coupling decides); the open-circuit check refuses both, with contract text on dev (WP28-T5, C-B1.18); the CI packages are the ACE's; and he delegated the closing of the GitHub issues, all 30 of which are closed with evidence.
- **Is remaining work going down?** Flat in count, though not in substance. 20 units remain, as at 21:09, while about 14 merged. What was added is small and found by review: K5 and K5b (a node crash), E5c (the "ten" classification), N10 and G1.2b (overflow), and G1.3b (the guild's overflow past the stop). Each is 6 to 250 lines. **The list is frozen from here.** New findings from the L units are numbered in `candidate.md` section 4 for phase 4. Only a crash or a wrong result in phase 3 code becomes a unit, under the standing rule.
- **Critical path:** WP40's friction logs L1 to L4 (running), then WP40-K. On WP36's side: gate pm15-41 (E3c, E4c, E5c, E1c, K5), then K2. Then WP28's G-1 and G-4 at the final head, and the design review for him. The estimate given him is the morning.
- **Phase 4 list:** base defects 30 to 34 added this stretch (34 in all), the H20 line reworded, and the liveness cost stated beside 30.
- **Rework and slips:**
  - the PM sent or split four over-stop rounds without coming to the ACE first (E1c's 92, and G2.3's, G3.3's and G4.3's rounds A). All were approved after the fact, G2.3's to G4.3's on a delta check that found no hunk outside their findings. The rule that a split doesn't reset the stop is now in the briefs;
  - a writer fitted under the stop with `# fmt: skip`, so sizes are now counted on formatted code;
  - a merge defect (response-paths and E4b's hook) was caught at gate pm15-38 by the pinned tests, the case K4 now closes in CI;
  - the ACE wrongly thought E3b had merged, and the PM corrected it;
  - the issue triage session also closed the 30 issues, in parallel with the ACE. It was checked, and each issue has one comment.
- **Strategy against MISSION-3.md:** design first (R-18) holds. `spec/` is untouched and its lags are numbered. The lean stack holds: K4's four packages are dev-only, and runtime dependencies are unchanged. The spine is unchanged. His packet has nothing open.
- **Clean-up:** no processes of the ACE's. The pytest runs are live writers' and reviewers', each under 13 minutes old with a live parent (the PM checked at 23:13), and glassbox's runs are another project's. E3b's worktree is removed, and its branch waits for E3c's merge. No merged worktrees or branches remain. The triage session is archived.
- **Rotation:** not now. PM15 holds about 16 units in flight across two gates. The quiet point is after WP28's acceptance, with his click.

### Step-back, Sat 02 Jan 2027, 01:13 (ACE)

- **Since 23:13:** gates pm15-41 to pm15-44 merged, all green on CI. WP40 (00:05), WP36 (00:45) and WP37 (01:12) are accepted, each on a fresh read-only review. Candidate section 4 gained N6 (unrun contract test forms, for phase 4's conformance suite), defect 37 (an entry refusal takes an index in `spec/`, against C-B5.29), and widened N1 and 33. His-sight rows are indexed for each.
- **Rework:** K2 took three rounds over what closed means. The ACE revised his own stricter 02:39 reading to the scope's, for his sight. K5 needed a 21-line crash fix plus a 6-line test. The ACE's defect 37 turned dev's CI red: a closure test pins section 4. It was fixed forward in 6 lines, and the lesson is in memory.
- **Deferrals:** none. The freeze held. Units opened only for crashes (K5, the driver) and the planned waits (K2, WP37-C).
- **Critical path:** WP28's G-1 (thirteen studies re-read against today's contracts) and G-4 (stale index cells), being written now. Then WP28's acceptance, the design review and packet for him, and the rotation to PM16, on his click.
- **Hygiene:** one gate-free worktree set (3 lines in the list). byoo has no orphaned processes. Load is about 15, and the earlier peaks came from glassbox and a VM.
- **Strategy:** on track for the estimate given him (about 5 to 7 am). The packet's his-sight list is long, so the design review leads with what changed since his last read, in function terms.

- **Sat 02 Jan 2027, 01:13, the scheduled step-back:** the entry above, written minutes ago, stands. Against MISSION-3.md, no phase 3 unit wrote base code (R-18 holds), and the stack is unchanged (no runtime dependency was added). Remaining work is going down: 2 units, G-1 and G-4, down from 20 at 23:16. Branches: only the live WP28-G1 and WP28-G4, each with a worktree. The remote has none stale, and byoo has no process of the ACE's running. The PM rotates after WP28's acceptance, on his click.

### Phase 3 closed, Sat 02 Jan 2027, 01:43 (ACE)

- **WP28 accepted, so the design is accepted** (WP28-decisions), on a fresh rerun of the acceptance review. WP40 (00:05), WP36 (00:45) and WP37 (01:12) were accepted before it. Every gate through pm15-45 is merged, CI is green on dev, and no unit is open.
- **With him:** `notes/mission-3/design/candidate.md` (the packet, brought current and fresh-reviewed at 01:21), `mission-amendment.md` and the two glossary entries (*base*, *guard*). Those stay his. The not-yet sight rows are marked after his read (G-3), and his read's outcome is recorded then (G-5).
- **Next:** his read of the design. Phase 4 (M7) starts on his word. No unit opens until then. The PM16 rotation is at this quiet point, on his click. The crons keep running quietly.
- **Re-entry:** if compacted, the state is this entry. Phase 4 is not started. The first act on his word is a work breakdown for phase 4, from `candidate.md` section 4 (base defects 1 to 37, N1 to N6, the engine inputs) and `MISSION-3.md`'s phase 4.

### Step-back, Sat 02 Jan 2027, 03:13 (ACE)

- **The last two hours:** gates pm15-44 and pm15-45 merged. WP37 (01:12) and WP28 (01:4x) were accepted, so phase 3's design is accepted. Nothing has been in flight since about 01:50, and CI is green on `e301bc43`.
- **Strategy:** at the phase boundary, as planned. Design before code held through phase 3 (R-18): no base code was written. The stack is lean, with no runtime dependency added. Remaining work for phase 3 is zero. Phase 4 waits on his read and his word.
- **Cleanup:** only `dev` and `main` locally, no stale remote branch, one worktree (the shared checkout), and no process of the ACE's.
- **PM rotation:** PM16's card is up, at this quiet point, for his click. PM15 holds.

### Step-back, Sat 02 Jan 2027, 05:13 (ACE)

- **The last two hours:** no merges, no acceptances, nothing in flight. CI is green on `14211c63`. Load peaked near 30 from glassbox and system services, not byoo.
- **Strategy:** unchanged. Phase 3 is closed, and phase 4 waits on his read and word (R-18). Remaining work is zero until then.
- **Cleanup:** only `dev` and `main`, one worktree, and no process of the ACE's.
- **PM16's card** still waits for his click. PM15 holds.

### Step-back, Sat 02 Jan 2027, 09:13 (ACE)

- **The last two hours:** no merges and no acceptances. One records commit: phase 4's work breakdown, drafted at his word ("Draft it now"), with a fresh review's fixes applied (`94608283`). Its CI run was in progress at 09:13; the run before it is green on `91af3f23`. The 07:13 step-back was not recorded.
- **Strategy:** unchanged. Phase 3 is closed, and phase 4 waits on his read, his OK of the breakdown (WP41 to WP49) and his word (R-18). The breakdown keeps the stack lean: no runtime dependency enters without his allowance (WP46, WP47, WP48).
- **Cleanup:** two waiting loops of the ACE's were stuck, each matching its own command line in `pgrep -f`, so they never exited. They were stopped by PID (34963, 53097). The 03:13 and 05:13 entries' "no process of the ACE's" was wrong for these. Still only `dev` and `main`, and one worktree. A stuck loop from another session is left alone.
- **PM16's card** still waits for his click. PM15 holds.

### Phase 4 opened, Sat 02 Jan 2027, 09:24 (ACE)

- **His word:** "no its okay you can proceed", after my message listed what phase 4 waits on and offered a checkpoint pull request. The ACE's reading, recorded in `MISSION-3-decisions.md` at 09:24: no checkpoint merge; phase 4 starts; the breakdown (`work-packages/MISSION-3-phase-4-breakdown.md`) is the plan, with WP41 firm.
- **Still his:** `mission-amendment.md`, the glossary entries *base* and *guard*, the new runtime dependencies and binaries of WP46 to WP48 (asked for before those scopes are approved), and M7.
- **Sent:** PM15 drafts WP41's scope for the ACE's approval. PM16's card still waits for his click. If he starts it, WP41 passes over in the handover.
- **Re-entry:** read this entry, the breakdown, and PM15's (or PM16's) latest message. Next act: review WP41's draft scope against the breakdown and `MISSION-3.md` (fresh review, then approve or return it), record the call, then send it.

### Step-back, Sat 02 Jan 2027, 11:13 (ACE)

- **The last two hours:**
  - Phase 4 opened at 09:24 on his word, and WP41's scope was approved at 09:46.
  - Gate pm15-46 (WP41-F1 and F2) merged with CI green, in the first CI run that builds the package.
  - Gate pm15-47 (F3 and F3b) was in its full check at 11:13.
  - No package accepted yet. CI is green on `d7ce4686`.
- **Rework:** two fix rounds over the 60-line stop. F2's round A was committed at 82 lines; F3b's round A stopped at 66 before commit. Both were accepted as recorded rounds. F3 stopped at 762 lines and was split into F3 and F3b before commit. Every writer now counts additions plus deletions.
- **Strategy:** on plan. R-18 holds: base code started only after phase 3's design was accepted and his word came. The stack stays lean: the core is 18 lines, with no runtime dependency. WP41 gives phase 4 its measure of done: 208 clauses in the registry (11 passing, 190 failing with their package, 7 the custodian's) and the inputs table (62 rows open across phase 4).
- **Is remaining work going down?** Phase 4's scope was added at 09:24, about 30 units at the midpoint of 24 to 36. WP41's units are built but not yet all merged, so the burn-down turns when pm15-47 merges and WP41 is accepted.
- **Cleanup:** no process of the ACE's. Worktrees are PM15's gate and F3b's, both in use.
- **PM rotation:** PM15 is very long (about 7,700 messages in its transcript) and still holding up. WP41's acceptance is the next quiet point. PM16's card still waits for his click. If he doesn't click by then, PM15 carries on into WP42's scope.

### Step-back, Sat 02 Jan 2027, 13:14 (ACE)

- **The last two hours:**
  - WP41 accepted at 11:27. WP42's and WP43's scopes approved at 11:55.
  - Gate pm15-48 merged with CI green: W1, L1, L1b and defect 38.
  - He merged the checkpoint, PR #38, at 12:34. `main` was merged back into `dev`, and neither is behind.
  - He gave the dependency allowances for WP46 to WP48.
  - CI is green on `9db308cb`.
- **Measures:** 27 clauses pass on W3's branch (16 on `base`), up from 16 on `dev`. The core is 1,300 lines of 14,998, with no dependency.
- **Units in flight:**
  - W2 is done at 607 lines: the unit and two rounds, each under 60.
  - W3 has W3b (the empty-part refusals), W3c, W3d and W3e. W3f, about 45 lines, is being written, then the re-check, then gate pm15-49.
- **Rework:** W2 took two fix rounds and W3 is on its fourth. W3's round B was its writer's first overrun (109 lines against 45 to 55), accepted as rounds B and C. Causes: estimates for items with tests ran low, and a defect found mid-unit (no world model, no rules) touched three test files. The fix: rounds are sized at twice the first guess when they have five or more tested items, and a check cut to fit a unit is reported when it's cut (now in every brief).
- **Strategy:** on plan.
  - R-18 holds: `spec/` is untouched, and each clause passes only on its whole test form.
  - Stand-ins for later WP42 units are allowed only with end-to-end plants that acceptance checks.
  - The stack is lean, and the spine runs base first (declarations, then the ledger, then resolution).
- **Is remaining work going down?** Yes. It was 32 units at 11:55. Three have merged (W1, L1, L1b) and W3b was added, so 30 are open. W2 and W3 are built and close at pm15-49. The burn-down is flat on merges only because the gate waits on W3's rounds.
- **A correction from this stretch:** the ACE's reports this morning showed the amendment and the glossary entries to him as pending, but they had been approved at 16:09 on 1 Jan. It's corrected in `MISSION-3-decisions.md`, and the re-entry memory now checks every "waiting on him" item against the record.
- **Cleanup:** no process of the ACE's. The short `sleep` processes and a review process belong to other sessions. Worktrees: W2's and W3's, both in use. No stale branch, local or remote. The checkpoint branch was already deleted after the merge.
- **PM rotation:** PM15 is holding up, with long context but accurate reports. Gate pm15-49 is the next quiet point, and PM16's card still waits for his click. If he doesn't click, PM15 goes on to L2 and W4.
