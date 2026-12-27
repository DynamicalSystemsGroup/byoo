# PM handover (WP15, physical architecture)

A fresh PM reads this, `work-packages/WP15-scope-of-work.md`, `WP15-decisions.md`, `briefs/WP15-common.md` and
`briefs/WP15-rulings.md` (R-A to R-O), then continues.

State (branch `WP15-int`, worktree `/Users/z/Documents/GitHub/byoo-wt/WP15`, base b964d757 on `dev`):
- D-2/D-3 done, reviewed three rounds: sprints S1-S9, decisions PD-1..PD-10 (all `proposed`) in `notes/mission-2/physical/`.
- D-5 `test-design.md` (65 cases, 21 executable) and D-6 `tests/physical/` (EX-1..7, contract and unit cases, staleness limits): built.
- D-4 `deployment.md`, D-1 `component-map.md`, D-7 `trace.md`: written with tests. trace.md is regenerated from a scratchpad generator after serves-list fixes.
- Open: fresh review of D-1/D-4/D-7 and D-6b; D-8 `work-packages/WP15-review.md` with the morning brief; board.md and INDEX rows;
  merge to `dev` (check `pgrep -f "check.sh --full"` first), `scripts/check.sh --full` on the final head, CI green, R-10/R-11 checks,
  final report to the ACE via SubagentHandback.

The morning brief must say plainly (ACE instruction): moving rdflib and pyshacl out of the core (PD-8) reverses the first mission's
install surface (cost: one pyproject line plus undoing the split; about 15 workspace files and about 98 test files); the three close
calls S3 (outside_recompute 4 decides; at 3 the pin-current candidate wins), S6, S7b, each with its reversal cost; `src/byoo` is
already over the R-12 limit (15,029 against 14,998) and the PDs add about 1,665 core lines (extras counted 16,984; excluded 15,649).
S4 keeps the mission default (files by date and case) by 0.21; S5 two-file wins by 0.15. Proposed D-8 revisions are in trace.md
table A2; folding WP17 into WP15 is one of them.

Guard tests before any push: tests/domain/test_worker_cap.py (flags `processes=`, `Pool(`, `cpu_count` in any test file),
tests/close, tests/records.

Drained at the ACE's rotation. All sub-agents have reported; none is running. Final local checks before the last commit: ruff clean;
`pytest tests/physical tests/domain/test_worker_cap.py tests/close tests/records tests/test_unique_test_basenames.py`: 1159 passed, 1 skipped, 6 xfailed.
Scratch generators for trace.md and component-map.md are in the old session scratchpad (`gen_trace.py`, `gen_map.py`); if lost, edit the files and keep their yaml and tests green.
Open rulings for the chief engineer/ACE: R-K (do extras count under R-12; the count-script exclusion rule), S3/S6/S7b close calls, S4 departure risk (none: mission default kept), PD-9 Python 3.13 untested in CI, package name `byoo-surface` against MISSION-2's wording, the CLI against single-writer stores, and the 15 gaps listed in deployment.md section 9.
Not yet done: fresh review of D-6b/D-1/D-4/D-7 by a reviewer given the scope and the files; D-8; INDEX row; merge.
