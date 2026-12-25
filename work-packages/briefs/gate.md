# The merge gate (PM)

A unit merges into `dev` only through a scratch merged tree gated there. The PM never fixes the work.

## Steps

1. `git fetch`; make the scratch tree: `git worktree add $S/gateN -b gateN origin/dev`, then `git merge --no-ff <unit branch> -m "<message>"` there. `S` is the scratchpad.
2. Re-gate rule: run `git diff --name-only <dev commit the gate tree is based on>..origin/dev`. The gate stands (with a fast check on the merged tree) only if the diff lists only `*-decisions.md`, `driver-log.md`, `board.md`, `INDEX.md`, `notes/**`, `MISSION.md`, `MISSION-amendment-*.md`, `*-scope-of-work.md`, `breakdown.md`. `docs/surface/**` needs a re-gate unless the ACE says otherwise. Anything else means a re-gate. `docs/contracts/**` and `docs/registry/**` are not on the list.
3. Combination rule: units gated on different bases need one `--full` on the combined tree.
4. Run `scripts/check.sh --full` in the scratch tree in the background, output to `$S/gateN-full.log`, then append `echo "rc=$?"`. Arm a waiter: `until grep -q '^rc=' log; do sleep 30; done`. A waiter does not catch a hang: check that the log and CPU keep progressing.
5. Judge it: `scripts/gate-ok.sh <gate log> <baselines/scat-tools.md of the gated tree>` must print `OK` (the log's last line is exactly `rc=0`, and its `scat-tools: N passed, M skipped, total T` line equals the baseline, now 5759 / 26 / 5785).
6. Merge `--no-ff` into local `dev` only on OK; run the fast `scripts/check.sh` on the merged `dev`; push `dev`; remove the scratch worktree and branch and the unit's worktree and branch; update `work-packages/board.md`. Do not merge into the main tree while a check runs in it.

## Sized gates (ACE, 18:37 on 22 Dec 2026)

- A slice that touches nothing under `src/`, `packages/scat-tools/`, `packages/*-entry/`, `baselines/` or `uv.lock` gates on the fast check plus `tests/surface` under `BYOO_FULL=1`. Keep its `git diff --stat` with the logs as proof. SCAT's suite cannot change without those paths.
- A slice that adds only new modules nothing imports yet, plus tests, gates on the fast check.
- A slice that changes `src/` call sites, or `uv.lock`, takes `--full`. Slices that pass review in the same window may share one combined `--full`. The last slice of a stack takes a `--full` as the combined check.

## Partial re-gate (the ACE approves each one)

When a fix stays inside one test file after a full gate has failed on it: keep three real logs with the exit code each command printed (the whole test file under `BYOO_FULL=1`; SCAT's suite inside `packages/scat-tools`; the fast check). Do not build a log shaped like `check.sh`'s output and do not append `rc=0` yourself. Judge SCAT's counts with `SCAT_JUDGE_ONLY=1 scripts/check.sh --full <scat log>`. The merge message and the board say "partial re-gate (ACE, <hash>)". Any source change means a full re-gate.

## Sharded full gate (ACE, 22 Dec 23:25; PM4)

A full gate runs as parallel real logs on one tree (WP8-CI1-S, on dev since gate51b): the gated tree's own `scripts/gate-shards.sh <tree> <label> [workers] [shard...]` (workers = `BYOO_TEST_WORKERS`, 2 on this machine; `work-packages/briefs/gate-shards.sh` is now only a pointer that runs the tree's copy). It runs at once: (1) fast, `scripts/check.sh --checks` (lint, format, lock, contracts, vocabulary, attribution); (2) the root suite under `BYOO_FULL=1` as the shards `scripts/shards.py` names (s1-locality, s2-domain, s3-surface, s3b-bounded, s4-rest), the one shard list CI reads too; (3) SCAT's suite alone, then SCAT's lint and format; (4) the coverage check, `python scripts/shards.py coverage`: every test file is in exactly one shard and the shards' ids equal `tests/` (`<label>-coverage.log`, and `<label>-coverage.diff`, empty when equal). Named shards run only those (a partial re-gate, ACE-approved each time). A new test folder or top-level test file must be named in `scripts/shards.py`, or coverage fails (gate51's seam). Every log ends with its own `rc=`. The verdict file lists each rc, each shard's counts, the SCAT judgement (`SCAT_JUDGE_ONLY=1 scripts/check.sh --full <scat log>`, must equal the baseline) and the coverage line. OK means: every rc 0, SCAT equals the baseline, coverage equal. Failures are judged as usual (find the owner; a pass alone does not excuse a failure; the partial re-gate rule above applies). The re-gate rule, the combination rule and the merge steps are unchanged. QUICK=1 is the quick check as the same shards: BYOO_FULL unset, no SCAT suite or lint, the same fast stage and coverage check. `GATE_DRY_RUN=1` prints the stages it would start and starts none; it exists only in the new script (the old briefs script had none, and a reviewer who ran it started a real gate, 24 Dec 18:45).

## Never

- Narrow or loosen: no existing test is edited to make it pass. Count-only, data-source and expectation edits need the ACE's recorded OK and go in the merge note. A surviving mutant gets a killing test.
- Touch `pyproject.toml`, `uv.lock` or a LICENSE or NOTICE file of a member without the ACE's OK before merge; show it the diff.
- Merge to `main`, tag, release, or change GitHub settings. Only `dev` is pushed.

## Before every record push (PM4, 22 Dec)
The fast check's attribution step scans every tracked file (and the commit messages of origin/main..HEAD) for the AI-attribution patterns. A brief or handover that quotes the rule's own words can trip it: dev went red that way from 43647a32 to 0f7a48ae. Before pushing any record commit (briefs, handover, board, notes), scan with the check's own pattern: `git ls-files | while read f; do [ -f "$f" ] && grep -IniE "generated (by|with).*(claude|anthropic|chatgpt|openai|copilot|gemini|an? ai\b)" -- "$f"; done` (the three WP0 files are excluded by the check) and write briefs without the phrases "generated by" or "generated with" (say "produced by").

CLEAN-TREE CHECK (ACE, 23 Dec): `gate-shards.sh` refuses to start (exit 2, one line) when `git -C <tree> status --porcelain` shows anything (an unmerged path, a conflict marker, an uncommitted change): build the scratch tree, merge, and see it clean before the script is started.

LOAD HOLD (ACE, 23 Dec): `gate-shards.sh` starts only while the 1-minute load is under 15 (`HOLD=15`, 25 is the hard cap): it waits up to 30 minutes, then exits 3. Monitors on a running gate report a load of 15 or more.

MEMORY WATCHDOG (ACE, 23 Dec): `python3 work-packages/briefs/watchdog.py [limit_mb=2048] [interval_s=1]` (SIGKILL at once above 4 GB, SIGTERM then SIGKILL between 2 and 4 GB) (one copy per run, started with nohup by the PM) stops by PID any python process whose command line holds the worktrees folder or the scratchpad and whose RSS is over the limit, and logs it with its command line to <scratchpad>/watchdog.log. Differentials against an old exponential walk use only inputs the old walk finishes in under a second.
- STANDING VERIFY ITEM (ACE 23 Dec): any SCAT-touching or status-touching unit: run a SCAT malformed-frontmatter probe (status 3, [a,b], true, 1.5, {a:b}) through set_status draft and done, record_statement, record_edge: compare with the base.

## Standing rule: keep the evidence of every failure (ACE, 23 Dec 2026)

Every test run by a writer, a reviewer or a gate keeps the NAME and the TRACEBACK of each failing test: run pytest with `-rf --tb=short` (or keep the whole log) and keep the log file. A run that keeps only a count loses the evidence (the one-off `test_git_timeout_hardening` failure under load 22 left only `1 failed, 13 passed`). A failure that passes on re-run is still recorded with its name and traceback, and it is a defect to be hunted, not noise.

## Image rebuild (ACE, 23 Dec)
`gate-shards.sh` rebuilds `byoo-surface:disposable` only when `src/`, `packages/`, `deploy/`, `uv.lock`, `pyproject.toml`, `LICENSE` or `NOTICE` changed since the last tree the image was built for (`$S/image-built-commit`), and writes the choice and its reason to `$S/<label>-image.log`. The build cache is not pruned by us (the chief engineer's call). Until `.dockerignore` lands (WP6f-U21) every rebuild caches the whole tree: rebuild as seldom as the rule allows.

## Never edit a script a gate is running (23 Dec, g34)
bash reads a script as it runs: editing `gate-shards.sh` in place while g34 ran shifted its bytes and the script died with a syntax error AFTER every shard had finished (the shards' logs were complete; the collect checks and the verdict were then run by hand from the script's own tail, `S/g34-tail.sh`). Start a gate from a COPY of the gated tree's own script (`cp <tree>/scripts/gate-shards.sh $S/gate-shards-<label>.sh; bash $S/gate-shards-<label>.sh <tree> ...`), and edit the repository's copy freely.

## Revert of a merge (PM4, 23 Dec)
After `git revert -m 1 <merge>`, merging the same branch again brings in nothing: git counts its commits as already merged, so a unit can look merged and be absent. Bring it back by reverting the revert, never by re-merging the branch; after any revert on `dev`, check that the unit's files are present before the next gate.

LOCK AND GUARD (WP8-CI1-S, WP8-GUARD-SCOPE, 24 Dec): the gate writes a lock at the path named in `scripts/gate-lock-path` (`$S/gate.lock`; GATE_LOCK overrides it, for tests only): its PID on line 1 and that process's start time (`ps -o lstart=`) on line 2, removed on exit. A second gate refuses to start (exit 2) while the lock names a live process with that start time; a stale lock (a dead PID, or a reused one whose start time differs) is overwritten. `work-packages/briefs/gate-guard.py` (one copy, `nohup python3 work-packages/briefs/gate-guard.py 2`, started from the main checkout; it has no `--help` or dry mode that stops: any call runs its loop) acts only while that lock names a live gate, and then only on runs located in our trees: a run whose working directory or targets lie under the worktrees folder or the scratchpad. A run on a temporary tree (a test's own pytest under tmp_path) is never touched, whatever interpreter it uses (ACE, 24 Dec 20:00, after auto mode denied a test-side BYOO_GUARD_ALLOW; not retried). Each stop is logged in `$S/gate-guard.log`. The guard runs under the machine's `python3` (3.9): no 3.10 or later features in it (the tests run 3.12 and do not show one).
