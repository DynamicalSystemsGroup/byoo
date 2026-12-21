# WP4: decisions log

Records typed by the agent. Under the chief engineer's mandate of 2026-12-20 ("ACE holds them", `MISSION-decisions.md`) the ACE holds this package's scope and acceptance gates; each call is also listed in `driver-log.md`.

| When (New York) | Item | Decision | Effect on the scope |
|---|---|---|---|
| Sun 20 Dec 2026, 08:15 | OD1 (records the suite reads) | ACE call: option (a). Carry only the files SCAT's suite reads from the excluded paths, each listed with its reader; nothing else from those paths. The conflict arose from the ACE's own instruction, not the chief engineer's words, so it is the ACE's to settle; mission R-4 stays literally true | D-2 list, R-2, R-3 |
| Sun 20 Dec 2026, 08:15 | ACE amendment before approval (verification tiers) | The imported suite (over six minutes) does not run in the default `scripts/check.sh`. `scripts/check.sh` stays the fast tier (byoo's own checks); `scripts/check.sh --full` adds SCAT's full suite and is what the PM's merge gate and CI run. R-4, R-5 and R-11 read against `--full` | R-4, R-5, R-11 |
| Sun 20 Dec 2026, 08:15 | Scope approval (ACE, under the mandate) | Approved as amended. The 13 defaults approved as one item (workspace member at `packages/scat-tools`, root ruff exclusion, SCAT's CI workflows not carried, the member in the root lock) | approved; execute in parallel with WP2 and WP3 |
| Sun 20 Dec 2026, 10:22 | F-1 (counts across platforms) | The rule WP4-U2 introduced is accepted with a tightening done as a follow-up unit: skips must equal 26 on macOS and 33 on Linux (passed plus skipped 5767 on both), so no test can turn into a skip unnoticed. R-4 is read so | R-4 (amended reading); follow-up unit |
| Sun 20 Dec 2026, 10:22 | F-2, F-3, F-4 | F-2 (the member declares no byoo dependency): a WP5 decision, in its first scope. F-3 (SCAT's `MISSION.md` carried because a test reads it): accept; `AGENTS.md` states that files under `packages/scat-tools/` are SCAT's historical records, not instructions for byoo's agents (no `CLAUDE.md` or `.claude/` was carried; checked). F-4: the chief engineer chose Apache-2.0, DSG (`MISSION-decisions.md`) | none |
| Sun 20 Dec 2026, 10:22 | Acceptance (ACE, under the mandate) | Accepted at a1469a3a: `check.sh` rc 0 (ACE run), the reviewer's `check.sh --full` 5741 passed, 26 skipped; CI green on dev | accepted |
