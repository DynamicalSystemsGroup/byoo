# PM handover (WP6b-1 and WP6f, as of 22 Dec 2026, about 19:00)

Written by the PM session so that a fresh PM can take over. The ACE's re-entry file is `work-packages/driver-log.md`. Refresh this file whenever a thread changes.

## What the PM does

- Keeps 4 to 8 agents working on disjoint blast zones. Per unit: create the worktree (`git worktree add ../byoo-wt/<unit> -b <unit> <base>`), write a brief (the common brief for the package plus the unit's), dispatch an implementer (Agent tool, in the background), dispatch a fresh reviewer who runs the checks and the mutants, then gate and merge (see `gate.md`). The PM never fixes the work, and never contacts the chief engineer (the ACE does).
- Writes no contract text. Contract sentences, design sentences and decisions go to the ACE verbatim, and the ACE records them. The PM keeps `work-packages/board.md`. The ACE writes `*-decisions.md`, `driver-log.md` and `INDEX.md`.
- Sends the ACE an updated burn-down chart when scope is added or a package is accepted.

## Standing rules (briefs carry them; `wp6b-brief-common.txt`, `wp6f-brief-common.txt`, `wp8-brief-common.txt`)

- Commit order: failing tests first, as a separate earlier commit that collects and fails on assertions. A defect is fixed test first, never documented, never escalated. Reviewers flag "document instead of fix".
- Triage: a finding blocks if it is a raise, hang, state change, data loss or wrong result on legitimate input, a contract or code disagreement, or a release hazard. At the hosted surface (U13, U11b, U12's MCP, CLI and git store) every hostile-input finding blocks. Hostile-input edge cases in the core go to A6c.
- Small units (chief engineer's mandate, recorded at b09e166e): one concern, about 600 changed source lines or fewer, a review judges the unit's own diff, fix forward (a new-class finding becomes a new small unit), dependent slices merge in order.
- Probes become tests: a reviewer's reproducing probes are committed by the writer. A test with a `--full`-only part must be run whole under `BYOO_FULL=1` by its writer and its reviewer.
- Resource cap: 10 CPUs, load cap 25 (1-minute); check `uptime` before heavy steps; pytest `-n 2` at most (xdist may be missing: serial); at most two agent suite runs while a gate runs; mutants one at a time under the lock (`until mkdir $S/mutant.lock 2>/dev/null; do sleep 10; done` ... `rmdir $S/mutant.lock`, always released). The gate has priority and is never restarted.
- Kill rule: list PIDs, check each command line holds your own scratch path, kill only those by PID. Never `pkill`, never by name or process group. Confidentiality: nothing from `dsg-ant-private` is read, copied or cited by anyone ("none opened"). Nothing live (no account, deploy, spend, upload, tag, release). Docker runs (Colima). The chief engineer approved one local build of `deploy/compose.yaml` (decision row 18:45 in `WP6f-decisions.md`): when U11b is ready to gate, the PM's gate runs `docker compose --file deploy/compose.yaml build` once (rebuilds are fine for later gates; run it when load is low, it is heavy), then the D7 smoke test under `BYOO_FULL=1`. Loopback only, torn down by its script, no push, no registry, nothing exposed. Every other brief keeps "no containers" (agents never build or run images).
- No AI attribution anywhere. No work-package, unit or decision ids in source (element ids like PC-, RR-, DC- are allowed).

## Where things are

- Scratchpad `S` = `/private/tmp/claude-501/s/028331487638/scratchpad` (a reboot wipes it; the briefs are copied here under `work-packages/briefs/`, so recreate the scratch directories and adjust the paths in them). Gate logs `S/gateN-*.log`, reviewers' probes `S/rv-*/`, mutant lock `S/mutant.lock`.
- The PM's running notes: `/Users/z/Library/Application Support/Claude/side-session-notes/local_ff140cce-2227-447c-a2cd-3fb1cdcfac2f/pm4-contract-notes.md`; the gate judge is `scripts/gate-ok.sh`.
- Worktrees: `/Users/z/Documents/GitHub/byoo-wt/<unit>`; `git worktree list` before ending any turn.
- Briefs: `work-packages/briefs/*.txt`; reviewer briefs (templates) in `work-packages/briefs/reviewers/`.

## Open threads

| Thread | State | Next |
|---|---|---|
| WP6b-A6c-1 (name map, RR-89) | branch `WP6b-A6c` at `00ebb4b5`, reviewer running | review verdict, then gate (fast check, since a call-site change in `src/step` and `src/assembly` takes `--full`: share one combined `--full` with the next slice that passes) |
| WP6b-A6c-2 (bounded-text helper) | the writer is cutting 2a (formatter), 2b-i (`bound` in its own file), 2b-ii (refusal.py), 2c to 2g (call sites by package); branch `WP6b-A6c-2` holds the uncommitted work | gate each slice as it passes review; A6c-3 (property test and registry) after |
| WP6b-A8 (scope values, status field name) | part 1 built at `16bcb3d3` and under review; part 2 (PC-3 names the status field, default `status`, RR-90) being built on top; one merge | review part 1, small delta review of part 2, then a `--full` gate; the ACE marks N-2 and SN-12 met after |
| WP6b-A10 | not started | after A6c and A8 (last unit of WP6b-1, with the final `--full`) |
| WP6f-U13 (hosted identity) | re-cut into six slices by a fresh writer: U13-1 identity (oidc, dependency commit last), U13-2 logging (`lines.py`, F4), U13-3 settings and start refusals (F1, F2, F3, ENTRY name), U13-4 operator and entry, U13-5 transport, U13-6 the request-value channel table (TBL1, TBL7 real). Reference branch `WP6f-U13` at `7c77e471` (read only). Worktree `WP6f-U13s` | review each slice on its own diff; no slice may remove a refusal; U13-1 (uv.lock) and the last slice take `--full`, the others fast check plus `tests/surface` under `BYOO_FULL=1` with `git diff --stat` as proof |
| WP6f-U11b (deploy follow-up) | head `75cfaaf2` on the old U13 head; sentences approved | after the last U13 slice: rebase, update the `full` log-detail sentence (resource and bind host both loopback), delta re-check, then gate |
| WP6f-U12 (worked instances) | head `4297c0fa` (A7 merged in); fresh review running | rounds 5 and 6 own-diff findings block; anything else is a small follow-up unit; no round 7 for it |
| WP6f-U12b (`/healthz` on a held lock) | todo, after U12 and U13 | 503 not-ready on `surface:busy` naming the lock file; live test and mutant |
| WP6f-U14 (surface bounded-text property test) | todo, after U12, U13 and A6c | registers surface producers in A6c's registry |
| Container smoke test (D7) | build approved by the chief engineer (18:45 row) | at U11b's gate: one `docker compose --file deploy/compose.yaml build` when load is low, then D7 under `BYOO_FULL=1`; keep the logs |

Untouched: A9, A10, WP6b-2, WP6e, WP7, W-B2, W-C1 to W-C3, W-D, W-E (see `board.md`).

## Update 22 Dec 19:50 (PM4)
- Briefs on file here: TI-1 (`ti1-brief.txt`, test worker cap, ACE cap 4), U12c, U15, A6c (covers the 2a..2g slices and A6c-3), A8, U13 stack. Not yet written: U16 (surface passes status fields at its four TrialCopy sites; after U12) and A8b (shared scope values; after A8): write them from the board rows when the unit starts and copy them here.
- Standing: while a `--full` gate runs, writers run single test files only (ACE, driver log). A gate may set `BYOO_TEST_WORKERS=8` once TI-1 lands and nothing else runs. The fan-out cause: fork pools of up to 8 workers in tests/domain/test_locality.py, tests/ant/test_locality_ant.py, tests/domain/scat_differential.py, tests/coupling/capture_findings.py.
- State: A6c-1 gate7 running (dev 05dcf16b + 0ad8d0bb); A6c-2a-v2 `e1e542e4` in review; A8 `0ee56632` delta review running (merge dev after A6c-1; PC-3 note cites WP6b-1-decisions.md 18:32 (977de44d)); U13-1 `af54f926` review FAILED (F1 IPv6 fetch port, F2-F4 untested clauses, F5 RuntimeError, F6 docstring), fix round running, then delta review and a full --full; U12 round 7, U12c, U15 writers running.

## Mutant slots (ACE, 22 Dec evening)
Two shared slots, `S/mutant.lock` and `S/mutant.lock2` (take whichever `mkdir` succeeds, release only what you took; the second only while the 1-minute load is under 15), one mutant per hold with a 300 s limit (macOS has no `timeout`: use `perl -e 'alarm 300; exec @ARGV' ...`). The PM has a third slot of its own, `S/mutant.lock.pm`, used only by the PM for the mutants that decide a merge (the delta checks of fix rounds), under the same discipline: one per hold, time-limited, load under 15, released after each. A lock that has existed for a long time is not stale by that fact: find the owner (`ps`, cwd of the process) and ask it; nobody but the holder removes it.

