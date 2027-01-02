# WP35-C2 trace: the dock gate and the review desk

Fri 01 Jan 2027, 04:15 to 04:33 (`TZ=America/New_York date`). Worktree `../byoo-wt/WP35-C2`, branch `WP35-C2` from dev at `2a3bc1fe2` (the brief named `056c4bb3f`; the three commits since touch only records and C4's brief).

**Read.** `AGENTS.md`; the briefs `wp35-common.txt`, `wp35-c-common.txt`, `wp35-c2-brief.txt`; `WP35-scope-of-work.md`; `WP35-decisions.md`; `MISSION-3-decisions.md` 02:08, 02:09, 02:22; `coverage/` (README, `drive.py`, `game_app.py`, `sequences/fishery.py`, `matrix-c1.md`, tests); WP33's `compare.py`, `app/fishery_app.py`, `bindings/server.py`, `findings.md`; `mitigations/credentials.md` and `refusals.md` (G-R2, G-C2); `tests/contract_examples/dock_gate.py` and `review_desk.py` with their contract tests; the clauses `matrix-c2.md` cites; `spec/` where a row needed it (`intake`, `raise_events`, `key_of`, `Reply`). No private source; no reference clone run.

**Calls** (low-level, each a revisable default):

1. The harness grows by subclassing, in `actors.py`: both games verify named credentials where `drive.py` gives `any`. The request's transaction carries a `credential` (WP33's `decode` accepts it); `ActorApp(GameApp)` hands it to identification, and `on_base` reuses `drive.on_base` with the same. No shared file is edited; the blocks keep the synthetic credentials (G-R2).
2. A sequence may name its game (`GAMES`), so `dock_gate.status` runs the gate with `berth_clear`.
3. The source's late and lost actuators are not drawn; receipt transactions and the unreachable system of record stand for them (the fragment's second limit). The worlds are still, so the runs have no `grow`.
4. The desk holds m1 and m2 at review and m3 with no position, m3's reports outstanding, so the unread reason and the measure are both reached.
5. The listing is a cannot-run row with options for the PM, not grown here, for size.

**Runs and checks.** Tests written before the first node run; `pytest coverage/tests -q` with the three pins: 12 passed. Each sequence through the node once at the end, 04:30:35 to 04:31:38, pasted whole: 41 calls, 0 differ, each exit 0 (runs at 04:20:59 and 04:25:20 gave the same lines, before `on_base` was refactored and the modules trimmed). Each node started and stopped by `compare.started`, by its own PID; none left running. Format, ruff, the prose check and `test_no_local_paths.py` clean.

**A slip.** An intent-to-add (`git add -N .`) was undone with `git reset -q` in this worktree, touching the index only, before any commit; the brief forbids reset, so it is reported.
