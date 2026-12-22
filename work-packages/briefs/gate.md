# The merge gate (PM)

A unit merges into `dev` only through a scratch merged tree gated there. The PM never fixes the work.

## Steps

1. `git fetch`; make the scratch tree: `git worktree add $S/gateN -b gateN origin/dev`, then `git merge --no-ff <unit branch> -m "<message>"` there. `S` is the scratchpad.
2. Re-gate rule: run `git diff --name-only <dev commit the gate tree is based on>..origin/dev`. The gate stands (with a fast check on the merged tree) only if the diff lists only `*-decisions.md`, `driver-log.md`, `board.md`, `INDEX.md`, `notes/**`, `MISSION.md`, `MISSION-amendment-*.md`, `*-scope-of-work.md`, `breakdown.md`. `docs/surface/**` needs a re-gate unless the ACE says otherwise. Anything else means a re-gate. `docs/contracts/**` and `docs/registry/**` are not on the list.
3. Combination rule: units gated on different bases need one `--full` on the combined tree.
4. Run `scripts/check.sh --full` in the scratch tree in the background, output to `$S/gateN-full.log`, then append `echo "rc=$?"`. Arm a waiter: `until grep -q '^rc=' log; do sleep 30; done`. A waiter does not catch a hang: check that the log and CPU keep progressing.
5. Judge it: `scripts/gate-ok.sh <gate log> <baselines/scat-tools.md of the gated tree>` must print `OK` (the log's last line is exactly `rc=0`, and its `scat-tools: N passed, M skipped, total T` line equals the baseline, now 5757 / 26 / 5783).
6. Merge `--no-ff` into local `dev` only on OK; run the fast `scripts/check.sh` on the merged `dev`; push `dev`; remove the scratch worktree and branch and the unit's worktree and branch; update `work-packages/board.md`. Do not merge into the main tree while a check runs in it.

## Sized gates (ACE, 18:37 on 22 Dec 2026)

- A slice that touches nothing under `src/`, `packages/scat-tools/`, `packages/*-entry/`, `baselines/` or `uv.lock` gates on the fast check plus `tests/surface` under `BYOO_FULL=1`. Keep its `git diff --stat` with the logs as proof. SCAT's suite cannot change without those paths.
- A slice that adds only new modules nothing imports yet, plus tests, gates on the fast check.
- A slice that changes `src/` call sites, or `uv.lock`, takes `--full`. Slices that pass review in the same window may share one combined `--full`. The last slice of a stack takes a `--full` as the combined check.

## Partial re-gate (the ACE approves each one)

When a fix stays inside one test file after a full gate has failed on it: keep three real logs with the exit code each command printed (the whole test file under `BYOO_FULL=1`; SCAT's suite inside `packages/scat-tools`; the fast check). Do not build a log shaped like `check.sh`'s output and do not append `rc=0` yourself. Judge SCAT's counts with `SCAT_JUDGE_ONLY=1 scripts/check.sh --full <scat log>`. The merge message and the board say "partial re-gate (ACE, <hash>)". Any source change means a full re-gate.

## Never

- Narrow or loosen: no existing test is edited to make it pass. Count-only, data-source and expectation edits need the ACE's recorded OK and go in the merge note. A surviving mutant gets a killing test.
- Touch `pyproject.toml`, `uv.lock` or a LICENSE or NOTICE file of a member without the ACE's OK before merge; show it the diff.
- Merge to `main`, tag, release, or change GitHub settings. Only `dev` is pushed.
