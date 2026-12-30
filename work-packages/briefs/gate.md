# The merge gate (PM)

A unit merges into `dev` only after a fresh reviewer has run its checks and a CI run on its branch has passed. The PM never fixes the work: a finding goes back as a new unit.

## Steps

1. **The unit** is built on its own branch in its own worktree, test first, in about 600 edited lines or fewer (`AGENTS.md`).
2. **The review.** A fresh reviewer, who did not write the unit, reads the diff against the brief and runs `scripts/check.sh` (`--full` at a merge gate) in the unit's worktree. It keeps the name and traceback of every failing test (`pytest -rf --tb=short`, or the whole log), not only a count.
3. **The branch run.** Push the unit branch as `ci/<unit>` (or, when `dev` has moved, a scratch merge of the unit branch with `origin/dev` as `ci/<unit>`) and wait for the run on it to finish green. CI runs on every `ci/**` push.
4. **The merge.** `git merge --no-ff <unit branch>` into `dev` with a message that names the unit; run `scripts/check.sh` on the merged `dev`; push `dev`.
5. **The run on `dev`.** `dev`'s own CI run on the merge must pass before the next unit's gate counts it as the base. Then remove the unit's worktree, branch and `ci/<unit>` branch, and update `work-packages/board.md`.

## CI runs and pushes

`dev` runs are serialised, and a queued run is superseded by a newer push. A push of records (decisions, driver log, board, notes) while a gate run is queued cancels it, so batch records pushes while one is queued or running, and push them with the next merge.

## Never

- Narrow or loosen a test to make it pass. A count-only, data-source or expectation edit needs the ACE's recorded OK and goes in the merge note. A surviving mutant gets a killing test.
- Touch `pyproject.toml`, `uv.lock`, `LICENSE` or `NOTICE` without the ACE's OK before the merge; show it the diff.
- Merge to `main`, tag, release, or change GitHub settings. Only `dev` is pushed.
- Quote the attribution rule's own words in a tracked file without checking: `scripts/check.sh`'s attribution step scans every tracked file and the commit messages of `origin/main..HEAD`, and a brief that quotes the patterns can turn `dev` red.
- Re-merge a branch after `git revert -m 1 <merge>`: git counts its commits as merged and brings in nothing. Revert the revert instead; after any revert on `dev`, check that the unit's files are present.
