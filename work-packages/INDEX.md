# Index of work packages

The status of every package. Scope files carry no live status line. Reading a removed document: `git show <accepted>:work-packages/<file>`.

| WP | Title | State | Scope locked | Accepted | Documents |
|---|---|---|---|---|---|
| Mission | BYOO mission-level scope of work | approved 2026-12-20 (verbal); in execution | fc39f49 | — | `MISSION.md`, `MISSION-decisions.md` |
| 0 | Setup and persisted working agreements (branching, tooling, hierarchy, approval record) | accepted; M1 merged to main 2026-12-20 (9e2f2496) | dcb6499 | 19acb02 | `WP0-scope-of-work.md`, `WP0-decisions.md`, `WP0-review.md` |
| 1 | D-1, the commonality/variability record | accepted; M1 merged to main 2026-12-20 (9e2f2496) | dcb6499 | 19acb02 | `WP1-scope-of-work.md`, `WP1-decisions.md`, `WP1-review.md`; deliverables in `docs/d1-*` |
| — | Work breakdown of the mission (from D-1) | planned by the ACE 2026-12-20; M1 merged to main (9e2f2496) | — | — | `breakdown.md` |
| 2 | Trade studies TS-1 to TS-4 | accepted by the ACE 2026-12-20; TS-1 decided; D-6 decision in WP2b; merged to main with M2 2026-12-21 (dc76a3c8, PR #2) | a718d77 | a1469a3a | `WP2-scope-of-work.md`, `WP2-decisions.md`, `WP2-review.md`; `docs/trade-studies/` |
| 3 | The contracts, logical (D-2; D-7 logical part) | accepted by the ACE 2026-12-20; merged to main with M2 2026-12-21 (dc76a3c8, PR #2) | a718d77 | a1469a3a | `WP3-scope-of-work.md`, `WP3-decisions.md`, `WP3-review.md`; `docs/contracts/`, `docs/architecture/logical.md` |
| 4 | SCAT brought in | accepted by the ACE 2026-12-20; merged to main with M2 2026-12-21 (dc76a3c8, PR #2) | a718d77 | a1469a3a | `WP4-scope-of-work.md`, `WP4-decisions.md`, `WP4-review.md`; `packages/scat-tools/`, `baselines/scat-tools.md` |
| 2b | Converter spike for D-6 | accepted by the ACE 2026-12-20; D-6 decided by the chief engineer (iv-a); merged to main with M2 2026-12-21 (dc76a3c8, PR #2) | 1a4eecc1 | 883caa8c | `WP2b-scope-of-work.md`, `WP2b-decisions.md`, `WP2b-review.md`; `docs/d6-converter-readout.md`, `spikes/wp2b/` |
| 5a | Base carved out, part (a): process | accepted by the ACE 2026-12-20; merged to main with M2 2026-12-21 (dc76a3c8, PR #2) | 1a4eecc1 | 209a288c | `WP5a-scope-of-work.md`, `WP5a-decisions.md`, `WP5a-review.md`; `src/byoo/process/`, `scripts/check_vocabulary.py` |
| 5b | Base carved out, part (b): domain | accepted by the ACE 2026-12-20; merged to main with M2 2026-12-21 (dc76a3c8, PR #2) | 1a4eecc1 | 6aa27be6 | `WP5b-scope-of-work.md`, `WP5b-decisions.md`, `WP5b-review.md`; `src/byoo/domain/`, `docs/domain-rules.md` |
| 5c | Base carved out, part (c): coupling, waivers, assembly and the test pairings | accepted by the ACE 2026-12-21 at 9508d764; merged to main with M2 2026-12-21 (dc76a3c8, PR #2) | 4a632f5b | 9508d764 | `WP5c-scope-of-work.md`, `WP5c-decisions.md`, `WP5c-review.md`; `src/byoo/coupling/`, `src/byoo/tiers/`, `src/byoo/assembly/`, `tests/` |
| 5d | Base carved out, part (d): storage per D-6 option (iv-a), pages and records | accepted by the ACE 2026-12-21 at 96caa337; merged to main with M2 2026-12-21 (dc76a3c8, PR #2) | 4a632f5b | 96caa337 | `WP5d-scope-of-work.md`, `WP5d-decisions.md`, `WP5d-review.md`; `src/byoo/records/`, `docs/records-store.md`, `packages/scat-tools/src/scat_tools/records.py` |
| 5e | Base carved out, part (e): the eight rules as plain shapes over loader facts, and the real-loader differential | accepted by the ACE 2026-12-21 at 9508d764; re-scoped 18:15 (6b36c0eb); merged to main with M2 2026-12-21 (dc76a3c8, PR #2) | 4a632f5b | 9508d764 | `WP5e-scope-of-work.md`, `WP5e-decisions.md`, `WP5e-review.md`; `docs/rule-form/`, `tests/domain/` |
