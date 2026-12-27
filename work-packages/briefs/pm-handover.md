# PM handover (WP15, physical architecture)

State: D-1 to D-8 done on branch `WP15-int` (worktree `/Users/z/Documents/GitHub/byoo-wt/WP15`, base b964d757). Read `work-packages/WP15-review.md` (D-8, with the morning brief), `WP15-decisions.md`, `briefs/WP15-rulings.md`.

Remaining: merge `WP15-int` into `dev` from the main checkout once `pgrep -f "check.sh --full"` is empty; push; `scripts/check.sh --full`; Linux CI green (`gh run list --branch dev`); fill R-9 and the merge sha in WP15-review.md; remove the worktree and branch. No unit is in flight.

Generated records: `PYTHONPATH=spec uv run python -m physical.component_map` and `-m physical.trace` (`--check` compares); never hand-edit component-map.md or trace.md.
