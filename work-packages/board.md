# Board
State values: `todo`, `active`, `built` (written, reviewed or awaiting review or gate), `review`, `merged`, `accepted`, `absorbed`, `blocked`. One row per unit of work. Updated by the PM. The finished rows of the first and second missions were dropped by WP18 (the board was reset at Sun 27 Dec 2026, 18:39); `git log -p work-packages/board.md` has them, and `INDEX.md` has each package's status.

## Handover from PM15 (kept current; last Sat 02 Jan 2027, 01:44; at the quiet point, the rotation waits for his click)

**State: phase 3 is closed.** WP28 was accepted by the ACE at 01:43 under his mandate, so phase 3's design is accepted (WP28-decisions). No unit is open, no gate is cut, and no worktree is left beyond the shared checkout. Dev's CI is green, and behind is 0 both ways. The PM holds: no new unit and no gate until his read.

**The packet is with him:** `notes/mission-3/design/candidate.md`, with `notes/mission-3/design/mission-amendment.md` and the two glossary entries, which stay his. His read is not a gate on the acceptance (his 15:10 and 15:11 direction). After it:
- WP28's G-3 (marking the not-yet sight rows in the design README) and G-5 (recording his read of the packet) are his acts, recorded after his read.
- **Phase 4 waits on his read.** Its inputs are candidate.md's section 4 (base defects 1 to 37, N1 to N6) and the H items.

**Merged in PM15's term (all with CI green on dev):** gates pm15-1 to pm15-49 (pm15-46: WP41-F1 and F2; pm15-47: WP41-F3 and F3b; pm15-48: WP42-W1, WP43-L1 and L1b, defect 38; pm15-49: WP42-W2, W3 and W3b to W3g).
- pm15-41: WP36-E3c, E4c, E5c, E1c.
- pm15-42: WP40's G and L units, K, WP37-N10 and WP36-K5.
- pm15-43: WP36-K2.
- pm15-44: WP37-C.
- pm15-45: WP28-G1 and G4.
- Earlier gates are in the decisions files.

**Accepted (the ACE, in each package's decisions file):** WP33, WP34, WP35, WP36, WP37, WP38, WP39, WP40, WP28 and WP41.

**Standing calls to carry (in every brief):** MISSION-3-decisions 02:22 (gaps traded, never deferred; a contract-meaning re-trade or a new binary is his, R-15); the ACE's 09:24 review bound and 09:55 crash rule; the failed-read rule (cannot be determined, never a crash); the frozen list (a new finding to the ACE for a section 4 number; a new unit only for a crash or a wrong result); the kind rules of 23:14 and 23:23 (the kind judges the contract; cannot be said only at rungs 2 and 3). Anyone who edits candidate section 4 runs the closure's `test_table.py` with the records tests (the ACE, Sat 02 Jan).

**Sizing:** a unit stops at about 600 changed lines, counted on formatted code; a fix round at 60, numstat insertions plus deletions over code, tests and documents, with trace notes and re-pastes beside. A round is sized by its whole content, not its commits, and one past 60 (estimate or build) goes to the ACE before it is sent or committed. Writers with two overruns send numstat before each commit; after a further one the next round goes to a fresh writer.

**Records commits:** through a private index (`<scratchpad>/commitrow.sh`, `commitfiles.sh`), which run test_trade_studies and test_no_local_paths on the new tree and refuse on a failure. Records tests: test_trade_studies, test_design_record, test_no_local_paths, test_record_pointers and the closure's test_table (213; with test_notes_at_the_gate, 219). A sent request is kept as sent: only a Ruled row may be added (test_design_record).

**Gate method as run:**
1. A worktree under `byoo-wt/gate-trees/`, with `--no-ff` merges.
2. Gate edits: new NODE or ADAPTER modules go in the notes conftest's PINNED.
3. `scripts/check.sh --full` to a file.
4. The records tests and test_notes_at_the_gate.
5. Merge dev in, and tell the ACE, who holds his commits.
6. Push `ci/gate-pm15-N` and watch it. On success, merge `--no-ff` into dev.
7. The rows; behind 0 both ways; delete the ci branch, worktrees and branches.

Baseline: `--full` 4291 passed, 4 skipped, 20 xfailed; notes step 495 passed, 36 skipped, 1 xfailed.

**Left for PM16:** W1, L1 and L1b merged in pm15-48 (with base defect 38); W2 and W3 (with W3b to W3g) in pm15-49. WP43-L2 and WP42-W4 run side by side (L2 adds `ledger_slot.py` and leaves `game.py` and `assembly.py` to W4 and W6); then L3, L3b; W5a, W5b, and W6 after L2. Every writer sends the numstat before each commit; sizes are additions plus deletions; each test-bearing item runs 1.5 to 2 times the first guess (the ACE, 13:12); a cut to fit a unit is reported as a deferral when made (13:04). W4, W5a and W5b each add end-to-end plants for C-P1.4 and C-P2.4 (12:55, 13:04), checked at WP42's acceptance; W5b carries an action's writes and a condition's reads (13:04, item 2), and for later briefs: a forecast declaring writes (C-P1.11, WP45), a move writing a read or observation kind (C-K2, W5b), a self-derived kind (C-P1.8, WP44). WP45's scope carries the 15 clauses re-pointed to it and the heads' None/'null' JSON collision; WP46, WP47 and WP48 cite the chief engineer's allowances in MISSION-3-decisions. The report to the ACE at each gate covers the critical path, blockers, rework and deferrals.

## Handover from PM14 (Thu 31 Dec 2026, 23:43; taken over by PM15 at 23:44)

**Accepted today, all by the ACE:** WP30, the sequencing engine (`WP30-review.md`); WP32, the reuse spike and the evidentiary burden (`WP32-review.md`; the call, adopt CometBFT with ABCI++ and no Cosmos SDK, its one problem-level revision yielded by him at 19:51); WP31, request 6's rulings (`WP31-review.md`, rerun whole after U6k). WP31's freeze lapsed with its acceptance.

**Nothing is in flight.** No unit, gate or ci branch is left, and no worktree under `byoo-wt/` for WP30 to WP32.

**Open, for the next PM:**
1. **First records unit (the ACE, at WP31's acceptance):** local absolute paths in committed records, about 280 briefs and 11 other files (`WP31-review.md`, O-5; `git grep -nE '/Users|/private|/opt|/home'`).
2. **His whole-design review, the packet items:** `WP31-review.md` G-2 and G-3, with `WP31-progress.md`'s Closing check (derive after the write; U6j's F3; the two items in `WP31-U5-trace.md`; the readings; *envelope* in `spec/physical`; non-negativity and potentials, C-B2.4 and C-P3.3, the ACE 23:04; the four sight rows WP26 19:02, WP28 20:20, WP27 02:44, WP28 01:59); `WP32-review.md` G-1 (EV-5, EV-8, EV-22) and G-2 to G-4 (P-4, L-6, L-7, N-3 and the thin evidence, for the round trip); `WP30-review.md`'s gaps as the ACE disposed of them.
3. **Package candidates, for him:** the CometBFT ABCI++ round trip on the fishery, needing his allowance for a pinned release (`WP32-review.md` G-5); request 7's executable form, 7.1 (d) and the universal binding (`WP31-review.md` G-1, the ACE 22:27); the custodian's evidence-grade calls (`WP32-review.md` G-6).
4. **For phase 4's adapter build:** an adapter on `urllib.request` reads an unreachable host as a code failure (`URLError`); `spec/physical/component_map.py` plans the SysML adapter on it (`WP31-review.md` G-4).

**Method notes:** a fresh review per unit and a fresh delta review per code round; wording-only exact rounds verified from the diff; gates in `byoo-wt/gate-trees/` with `scripts/check.sh --full` and a green `ci/<unit>`; when dev moves under a gate, redo the `--no-ff` merge on dev's tip and check the diff from the gate commit is records only; no records push while a gate tree is up. Game-supplied code is called only through `ex.supplied` (WP31-U6j); the draft sweep (`tests/logical/test_logical_draft_sweep.py`) is the structural check and must cover any new game or slot.

| Unit | Agent | Branch | State | Waits on | Done |
|---|---|---|---|---|---|
| WP18 | PM10 (ACE accepts) | dev | accepted | | scope approved by the ACE 27 Dec 2026, 16:35; accepted by the ACE 27 Dec 2026, 19:07 (`WP18-decisions.md`, INDEX) |
| WP18-U0 | test engineer | WP18-U0 | merged | | P (`f2d8fcec`) recorded, kept-battery ids, pruning list skeleton and its checker; review PASS |
| WP18-U1 | Python developer | WP18-U1 | merged | | R-6: component map test reads the engine from git at `b19acf7a`; pushed back once (vacuous guard), re-review PASS |
| WP18-U2 | Python developer | WP18-U2 | merged | | R-7, R-11: count script and vocabulary check without the deleted paths; review PASS, 12 mutations caught |
| WP18-U3a | release engineer | WP18-U3a | merged | | `tests/close/` deleted ahead of U3 (red on dev); review PASS, CI green |
| WP18-U3 | release engineer | WP18-U3 | merged | | engine, surface, entries, registry, their tests, deploy, gate scripts deleted; pyproject, uv.lock, check.sh, CI; review PASS |
| WP18-U4 | release engineer | WP18-U4 | merged | | scat-tools, baselines, the SCAT tier and CI job, NOTICE; merged with U3 as one gate; review PASS, CI green |
| WP18-U5 | technical writer | WP18-U5 | merged | | docs (but images), spikes, MISSION.md, root glossary.yaml, amendments; contracts step; temporary isort setting; review PASS, CI green |
| WP18-U6 | technical writer | WP18-U6 | merged | | first-mission work-package records and briefs; pointers; list totals, marker removed; R-12 search |
| WP19 | PM10 (ACE accepts) | dev | accepted | | accepted by the ACE at dev 7c6aaec2 (`WP19-decisions.md`) |
| WP20 | PM10 (ACE accepts) | dev | accepted | | accepted by the ACE at dev 239c2ab9 (`WP20-decisions.md`); one named deferral: the slot checker's two edges (row 50) |
| WP21 | PM10 (ACE accepts) | dev | accepted | M6, his merge | accepted by the ACE 2026-12-29 17:36 at dev 925f9746; no deferral |
| WP22 | PM11 (ACE accepts) | dev | accepted 00:36 | | scope approved by the ACE 2026-12-29 19:19 (`WP22-decisions.md`); phase 1, the research sprint (D-12) |
| WP19-C0a | test engineer | WP19-C0a | merged | | list skeleton, baseline ids, checker; review PASS |
| WP19-C0b | test engineer | WP19-C0b | merged | | the inventory and the check of one binding; review PASS |
| WP19-C1 | Python developer | WP19-C1 | merged | | one `bind`, `apart()`, `emulated_bind`, four requirements reworded; review PASS, CI green |
| WP19-C2a | Python developer | WP19-C2a | merged | | the emulated world and faults to `tests/support/`; review PASS |
| WP19-C2b | Python developer | WP19-C2b | merged | | the kit's tests, one `emulated_bind`; review PASS |
| WP19-C3a | Python developer | WP19-C3a | merged | | the seat views' code and figure generator; review PASS |
| WP19-C3b | Python developer | WP19-C3b | merged | | the seat views' tests, requirements, header, prose; review PASS |
| WP19-C4a | Python developer | WP19-C4a | merged | | the verbose setting out of code and tests; review PASS |
| WP19-C4b | Python developer | WP19-C4b | merged | | requirements, labels, datum; review PASS |
| WP19-C5a | technical writer | WP19-C5a | merged | | the functional records; review PASS |
| WP19-C5b | technical writer | WP19-C5b | merged | | the logical records; review PASS |
| WP19-C5c | technical writer | WP19-C5c | merged | | crew stations, logical glossary, architecture; review PASS |
| WP19-C5d | technical writer | WP19-C5d | merged | | physical decision records, test design, deployment; review PASS |
| WP19-C5e | Python developer | WP19-C5e | merged | | hookup rows, row rename, the reckoning, the exclusions; review PASS |
| WP19-C6 | test engineer | WP19-C6 | merged | | the list closed: ids, final searches, totals, hand-off; matrix column; R-13 fix round; review PASS |
| WP19-C7 | test engineer | WP19-C7 | merged | | the seven test names that still spoke the verbose switch, re-id'd; the one-binding check reads names and labels; review PASS |
| WP20-W0 | Python developer | WP20-W0 | merged | | Q2, baseline ids, rename table, census, file rules, the rename list's skeleton and its checker |
| WP21-U0 | technical writer | WP21-U0 | merged | | the documentation scope record's audiences, tree, page table and first release; the checker; two reviews PASS; size accepted |
| WP20-W0a | Python developer | WP20-W0a | merged | | the carve list's end-state check frozen at WP19's acceptance; review PASS |
| WP21-U1 | technical writer | WP21-U1 | merged | | the concept map, what is generated, the sources that move, and their checks |
| WP21-U2 | technical writer | WP21-U2 | merged | | the build checks, the sprint's questions, the vocabulary pass of the record |
| WP20-W1 | Python developer | WP20-W1 | merged | | the vocabulary check: identifier extractor, terms file, allow table, check.sh step; review PASS after 3 rounds |
| WP20-W2 | Python developer | WP20-W2 | merged | | the renaming tools: renamer (fails closed on inflected forms), row generator, equivalence proof; 2 reviews + delta PASS |
| WP20-W3a | Python developer | WP20-W3a | merged | | the list's end-state exemption by file; the 'Kept hits' section and its check; review PASS |
| WP20-W3 | Python developer | WP20-W3 | merged | | step to resolution everywhere in spec/ and tests/; 4 rounds, 2 tool fixes |
| WP20-W4 | Python developer | WP20-W4 | merged | done | land to actuate (actuation, actuated by sense); `9e2e6026` |
| WP20-W5 | Python developer | WP20-W5 | merged | done | observe to observation (slot fillings keep the key); `225fac14` |
| WP20-W6 | Python developer | WP20-W6 | merged | done | Outcome and answer (a move's result) to MoveResult / move_result; `447b9878` |
| WP20-W7 | Python developer | WP20-W7 | merged | done | ClassDecl to GameDeclaration; `c39769cf` |
| WP20-W8 | Python developer | WP20-W8 | merged | done | processor to oracle, Finding to answer, old oracle to measure; `eefb68ea` |
| WP20-W9 | Python developer | WP20-W9 | merged | done | Plant and plant to EmulatedWorld / world; the slot checker's attribute-table coverage; `b52875c2` |
| WP20-W9b | Python developer | WP20-W9b | merged | done | the slot checker's sibling tables: every entry guards something (test-only); `1cc4579a` |
| WP20-W10 | Python developer | WP20-W10 | merged | done | the tail: `.logging`, `tolerance`, `pairing`, the measurement move; `921fc31e` |
| WP20-W10b | Python developer | WP20-W10b | merged | done | the ledger part's name and the ledger slot's two blocks; `9febe6d8` |
| WP20-W9c | Python developer | WP20-W9c | merged | done | the slot checker's last leftovers; `b75cd848` |
| WP20-W11a | Python developer | WP20-W11a | merged | done | query and surface by sense; `8a574aeb` |
| WP20-K | Python developer | WP20-K | merged | done | the kept-hits search in any case, identifier parts and inflections; exact keeps and scoped renames in the tools; `a3a93429` |
| WP20-W11b | Python developer | WP20-W11b | merged | done | `loss` by sense; `ce2c97e7` |
| WP20-W12 | Python developer | WP20-W12 | merged | done | `class` and `instance` by sense; `36949a02` |
| WP20-W13 | Python developer | WP20-W13 | merged | done | the rule-table applier and the tools' safety; `4ba69b43` |
| WP20-W13b | Python developer | WP20-W13b | merged | done | `permit` and `proposal`; `e2d8706d` |
| WP20-W14 | Python developer | WP20-W14 | merged | done | `tier` and `finding`; `25e437ff` |
| WP20-W15 | Python developer | WP20-W15 | merged | done | the avoid list, first half; `f2e68c5c` |
| WP20-W16 | Python developer | WP20-W16 | merged | done | `policy`, `model`, `port`; `3292e6ba` |
| WP20-W17 | Python developer | WP20-W17 | merged | | the picture's words; reviews PASS |
| WP20-R0 | Python developer | WP20-R0 | merged | | the kept-hits search reads the design set; finished-folders list; the `-M30%` resolution |
| WP20-RF | Python developer | WP20-RF | merged | | functional records; rows, delta reviews PASS |
| WP20-RP | Python developer | WP20-RP | merged | | physical records; rows, delta reviews PASS |
| WP20-RA | Python developer | WP20-RA | merged | | architecture records; rows, delta reviews PASS |
| WP20-RL1 | Python developer | WP20-RL | merged | | logical glossary, README and glossary test; id and kept rows; reviews PASS |
| WP20-RL3 | Python developer | WP20-RL3 | merged | | board, requirements, crew stations; the LR-17 quotation; reviews PASS |
| WP20-RL2 | Python developer | WP20-RL2 | merged | | boundaries, FA-1, placement and their quotations; the logical folder finished; reviews PASS |
| WP20-G1 | Python developer | WP20-G | merged | | the records glossaries: `binding`, `tier`, `slot` relation, `adapter`, `resolution`; the proposals file for the chief engineer; R-6; size accepted at 714 |
| WP20-G2 | Python developer | WP20-G2 | merged | | the six status lines restated from the decisions files; R-7 |
| WP20-L1 | Python developer | WP20-L1 | merged | | the chained-label check with the Units table (git replay), the terms pin, `loss` and `permit`; size accepted at 694 |
| WP20-L2 | Python developer | WP20-L2 | merged | | the move of `contracts/surface.md` to `adapter.md`; two tool fixes (rename threshold and the fixed design-set size; renames in the pruning test) |
| WP20-L3 | Python developer | WP20-L3 | merged | | `functional/glossary.py --check` |
| WP20-L4 | Python developer | WP20-L4 | merged | | `ALL_FOLDERS` on, the marker and the scaffold removed, the R-8 rewordings |
| WP20-L5 | Python developer | WP20-L5 | merged | the list's totals, the hand-over closed, the package check R-1 to R-9, the M6 list | |
| WP20-L5F | Python developer | WP20-L5F | merged | the freeze: the ids saved at the reviewed head, the checks that read it through git | |
| WP21-R7 | PM (prose) | WP21-R7 | merged | | the record's five sentences the R-7 review found stale (bdc093bc) |
| WP21-R8 | Python developer | WP21-R8 | merged | | the whole-package review's record and checker fixes (fb5dceab) |
| WP21-U3 | Python developer | WP21-U3 | merged | | the move of the glossary and crosswalk to `docs/vocabulary/` (seven commits and a fix round) |
| WP22-U0 | technical writer | WP22-U0 | merged | | the record's index and the form check (93 cases); two fix rounds and two reviews; size accepted (e9da2a24) |
| WP22-U1 | technical researcher | WP22-U1 | merged |  | slots.md part one (world model, rules, roles); review PASS WITH FIXES, one fix round, CI green; `00059b9a` |
| WP22-U2 | technical researcher | WP22-U2 | merged |  | hookups.md; review PASS, one small fix round, CI green; `f535e85a` |
| WP22-U3 | technical researcher | WP22-U3 | merged |  | gaps.md; review PASS WITH FIXES, one fix round, CI green; `c7895ddf` |
| WP22-U0b | test engineer | WP22-U0b | merged |  | the form check guards an empty field body (comments, tags and entities ignored), a candidate-less table, an empty Receipts part; review PASS, two follow-up rounds, CI green; `3095e45d` |
| WP22-U4 | technical researcher | WP22-U4 | merged |  | slots.md part two (metrics, ledger, playbooks, couplings); review PASS WITH FIXES, one fix round, CI green; `49b5abda` |
| WP22-U5 | technical writer | WP22-U5 | merged |  | the index's three discovery tables, the Quotations list, the form check's binding of them, the vocabulary review; review PASS WITH FIXES, one fix round and a delta review PASS, CI green; `8713ba20` |
| WP22-U6 | technical researcher | WP22-U6 | merged |  | every row of the Quotations list fetched and kept only if its words are on the page (53 rows; eight paraphrased); review PASS WITH FIXES, one fix round, CI green; `e3299e0e` |
| WP22-PC | technical writer | WP22-PC | merged |  | the package check, `WP22-package-check.md`, refreshed at dev `fcd375f7`; `f8198613` |
| WP22-F | technical researcher | WP22-F | merged | | the prose fixes of the whole-package reviews; delta review PASS WITH FIXES, one date fixed, CI green; `1c72b7b3` |
| WP22-G | test engineer | WP22-G | merged | | the form check closes three holes (link cell, Inventory, Receipts table); tiny review PASS WITH FIXES, one fix round, CI green; `d4cff7eb` |
| WP22-H | technical researcher | WP22-H | merged |  | no licence cell left unread (28 cells), the CDS Hooks and SMT-LIB dates, the couplings Contract field; review PASS WITH FIXES, one fix round, CI green; `fcd375f7` |
| WP23 | PM12 (ACE accepts) | dev | accepted | | scope approved by the ACE 2026-12-30 00:52 (`WP23-decisions.md`); delivered Wed 30 Dec 2026, 12:36 at `b6f9f0e7` |
| WP23-U1 | ontology editor | WP23-U1 | merged | | the glossary text and its check; his approval 09:17; review PASS; `05c567e3` |
| WP23-U1b | ontology editor | WP23-U1b | merged | | CI, CD, CA, CP entries as approved; the check's snapshot and approved rows; the open word `analysis` kept open (the ACE's 10:53 call); review FAIL then fixed; one kept-row count at the gate; `7bf6148c` |
| WP23-U2 | Python developer | WP23-U2 | merged | | the rename record, its check and the renames in spec/ and tests/ (`briefs/wp23-u2-brief.txt`); review PASS WITH FIXES, fixed; `51899b56` |
| WP23-U2b | Python developer | WP23-U2b | merged | | the yaml term ids for `fitting` and their tests; the code names `Measurement` and `fitting`; review PASS; `8f60125c` |
| WP23-U2c | careful editor | WP23-U2c | merged | | the design set's functional/ and architecture/; review FAIL, then two fix rounds (deployment re-sorted to rig by the test-against-a-stand-in rule; step map; the quoted alias); `71bed612` |
| WP23-U2d | careful editor | WP23-U2d | merged | | logical/, physical/, architecture/contracts/ and the current records; review PASS WITH FIXES, fixed; first gate failed (the batch check compared at HEAD), fixed to each batch's head; `dd979352` |
| WP23-U3 | test engineer | WP23-U3 | merged | | the files that cite the old contracts path, sorted, and their check; kept 27, reworded 2, removed 1; `913d32c6` |
| WP23-U4 | technical writer | WP23-U4 | merged | | the request: CI/CD and CA/CP, the eight words open; `4b739c3b` |
| WP23-U5 | PM | dev | merged | | the package review (PASS WITH FIXES) and the vocabulary review by sense (PASS WITH FIXES); two docstrings, the request's and the scope's amendment lines; `b6f9f0e7` |
| WP24 | PM12 (ACE accepts) | dev | accepted | | scope approved by the ACE 2026-12-30 08:51 (`WP24-decisions.md`); phase 2's first package |
| WP24-U0 | test engineer | WP24-U0 | merged | | the record's check and the index skeleton; review PASS WITH FIXES, one fix round; size accepted 781; `74833f6e` |
| WP24-U1 | Python developer | WP24-U1 | merged | | fishery: F3, F6, Q1 (Q1 not expressible); review PASS WITH FIXES, fixed; `8ede9826` |
| WP24-U2 | Python developer | WP24-U2 | merged | | review desk: F1, F2, Q8, Q9; review PASS; two test names off a retired identifier at the gate; `8ede9826` |
| WP24-U3 | Python developer | WP24-U3 | merged | | dock gate: F4, Q2; review PASS WITH FIXES, fixed; `8ede9826` |
| WP24-U4 | Python developer | WP24-U4 | merged | | route choice: Q6; review PASS WITH FIXES, fixed; `8ede9826` |
| WP24-U5 | Python developer | WP24-U5 | merged | | tender: Q7; review PASS WITH FIXES (bound through `emulated_bind`; a fairer scratch), fixed; `8ede9826` |
| WP24-U6 | technical writer | WP24-U6 | merged | | the results and discoveries tables, the deferred real tests; package review and vocabulary review PASS WITH FIXES, fixed; `0e374287` |
| WP25 | PM12 (ACE accepts) | dev | accepted | his rulings on request 1 | scope approved by the ACE 2026-12-30 10:46 (`WP25-decisions.md`); delivered Wed 30 Dec 2026, 11:55 at `d3e3f49a` |
| WP25-U0 | test engineer | WP25-U0 | merged | | the design record's check and index; review PASS WITH FIXES, one fix round; size accepted (the ACE, 10:53); `7bf6148c` |
| WP25-U1 | interface designer | WP25-U1 | merged | | requests 1 to 3 and the F6 notice; review PASS WITH FIXES twice, fixed; `bb58a4c3` |
| WP25-U2 | interface designer | WP25-U2 | merged | | requests 4 and 5, RK at 4.4; review PASS WITH FIXES twice, fixed; `bb58a4c3` |
| WP25-U3 | test engineer | WP25-U3 | merged | | the record's last binding and the contract agreement check; index reconciled; sittings; F1 correction lines (11:38, 11:46); package and vocabulary reviews PASS WITH FIXES, fixed; `d3e3f49a` |
| WP25-F | careful editor | WP25-F | accepted | | requests 2 to 5 brought into line with the rulings on request 1 (13:10, 13:33, 13:34); batch 1 ruled in the index; the check reads ruling times (the ACE's direction, after acceptance); review PASS WITH FIXES, one round; `842af82a`; for the ACE's acceptance |
| WP26 | PM13 (ACE accepts) | dev | accepted | | scope approved by the ACE 2026-12-30 14:02; accepted by the ACE 2026-12-30 (`WP26-decisions.md`, INDEX); R-9 as amended at `cc0e2de7` |
| WP26-U0 | test engineer | WP26-U0 | merged | | the batches table's sent cells; the check reads each sent request, and its index cells, at its sent commit (R-9); review and delta review PASS WITH FIXES, fixed; `1162facd` |
| WP26-U1 | interface designer | WP26-U1 | merged | | batch 1's contract text, glossary lines and trace table; his review 14:37 ('approve as written'); merged at `b0ce2f8f`'s text with U0b (`e7937442`), R-2's diff empty |
| WP26-U0b | careful editor | WP26-U0b | merged | | the second sitting's fifteen items ruled in the design record (14:17, 14:30, 14:35); review PASS; `31f6888e` |
| WP26-U1b | interface designer | WP26-U1b | merged | | batch 2's text; approved as written in the third sitting; merged `57b3d91f` |
| WP26-U2 | Python developer | WP26-U2 | merged | | 1.4 in `Roles` and `role_check`, C-K1.3's refusals at assembly; merged `c0d2288f` |
| WP26-U2b | Python developer | WP26-U2b | merged | | the five functional examples' grant lookups through one helper |
| WP26-U3 | Python developer | WP26-U3 | merged | | 1.3: `Undetermined` and the handler; merged `2e06eacc` |
| WP26-U4a | Python developer | WP26-U4a | merged | | 1.1: the three updates and each change's kind; merged `9a238bea` |
| WP26-U4c | Python developer | WP26-U4c | merged | | a row never raises on an action whose writes need parameters |
| WP26-U5 | Python developer | WP26-U5 | merged | | the estimator test |
| WP26-U6 | Python developer | WP26-U6 | merged | | the records; merged `9e60df92`; WP26 accepted |
| WP29-U2 | Python developer | WP29-U2 | merged | | the playbook executable; merged `c59840ca` |
| WP29-U3 | Python developer | WP29-U3 | merged | | the records (Q9 applied; applied stays applied); merged `30f4290c` |
| WP29-U3b | Python developer | WP29-U3b | merged | | the working copy is the head, pinned; merged `79b9755b` |
| WP27-U4r | Python developer | WP27-U4r | merged | | the move result kinds renamed; merged `0e35ddcb` |
| WP27-U4 | Python developer | WP27-U4 | merged | | the two state machines; merged `266ebd3f` |
| WP27-U4b | Python developer | WP27-U4b | merged | | σ only from the declared transition; merged |
| WP27-U5a | Python developer | WP27-U5a | merged | | the move's identity; the actor in the verdict and in spent; merged `687145ba` |
| WP27-U5c | Python developer | WP27-U5c | merged | | the base skips actuation for a repeat; the per-actuator guards go (C-B5.26); merged with U5e `67007d1e` |
| WP27-U5e | Python developer | WP27-U5e | merged | | the replay guard declared on the actuate block; merged `67007d1e` |
| WP27-U5d | Python developer | WP27-U5d | merged | | a raising guard, a failed forecast or a malformed answer cannot be determined; merged `51cc38f2` |
| WP27-U5b | Python developer | WP27-U5b | absorbed | | WIP source (296d5895), not for merge: re-cut into U5b-1, -2, -3 (ACE), all merged |
| WP27-U5b-1 | Python developer | WP27-U5b1 | merged | | the pure core: Receipt, HeldState.queue, settle(); merged `f5843753` |
| WP27-U5b-2 | Python developer | WP27-U5b2 | merged | | the receipt input block, wires W-56 to W-59, settling, the forced records; merged `e23625bc` |
| WP27-U5b-3 | Python developer | WP27-U5b3 | merged | | dock-gate receipts and status pins, no-receipt plant, unmatched receipt in the ledger, type check by real type; merged `a32aa2e2` |
| WP27-U8 | Python developer | WP27-U8 | merged | | the call's line and the emulated sink test; merged `5949dc5c` |
| WP27-U8b | Python developer | WP27-U8b | merged at 27156878c | | `KINDS` takes every refusal kind of the contracts' section 5 (S11's finding 1, a spec defect fixed before S11 merges) |
| WP27-U2b | Python developer | | merged at 420d7ba2e | | `Envelope` carries its schema version (S5's finding 1; brief `briefs/wp27-u2b-brief.txt`) |
| WP27-U2c | Python developer | | merged at 5cfe953c4 | | time supplied when the event is built; nothing re-hashes a built entry (ACE, after U2b's review; brief `briefs/wp27-u2c-brief.txt`) |
| WP27-U10 | Python developer | WP27-U10 | merged at 2e19a79cf | | *outcome* for a write's declared status becomes *status*, contract and spec; two test words (closing vocabulary review; brief `briefs/wp27-u10-brief.txt`) |
| WP27-U11 | Python developer | WP27-U11 | merged at d3740edcc (U11a; the per-word sweep is phase 4's, ACE) | | the vocabulary scanner reads spec, tests and the contracts and fails on no files (brief `briefs/wp27-u11-brief.txt`) |
| WP27-U9 | Python developer | WP27-U9 | merged at 2a245f263 | | the ten rows applied, the examples record's citations (R-11; brief `briefs/wp27-u9-brief.txt`); then the closing reviews of R-1 to R-12 and the vocabulary |
| WP27-U5f | Python developer | WP27-U5f | merged | | a guard's reason cannot raise; the guard's docstring names byoo's declaration; merged `8bc90224` |
| WP27-U7a-1 | Python developer | WP27-U7a | merged | | readers off the store; merged `3ff16518` |
| WP27-U7a-2 | Python developer | WP27-U7a2 | merged | | the rigs and tests stop binding the hookup; merged `073c0967` |
| WP27-U7a-3 | Python developer | WP27-U7a3 | merged | | the spec's component and the forced records; merged `2c515a71` |
| WP27-U7a-4 | Python developer | WP27-U7a4 | merged | | the live records' descriptions of the removed component; spec prose counts; merged `b18e84b4` |
| WP26-U4b | Python developer | WP26-U4b | merged | | a guard reads the parameters and the posterior; merged `65a78920` |
| WP26-U7 | Python developer | WP26-U7 | merged | | batch 2: F6; merged `cf0a1b11` |
| WP26-U0c | Python developer | WP26-U0c | merged | | the examples record's anchors checked; merged `983d57f2` |
| WP27-U2 | Python developer | WP27-U2 | merged | | 5.1: the chain; merged `8d2887f4` |
| WP27-U3 | Python developer | WP27-U3 | merged | | 4.1 and 4.2, the reading; merged `56b83b06` |
| WP27 | PM13 (ACE approves) | dev | accepted | | batches 4 and 5; scope approved 14:48 (`7f2774b5`); accepted by the ACE 2026-12-31 04:34 (INDEX) |
| WP28 | PM13 (ACE approves) | dev | active | | the trade studies; scope approved (`233e91e8`) |
| WP28-U1a | test engineer | WP28-U1 | merged | | the skeleton, coverage and form checks; merged `ab5c5284` |
| WP28-U1b-1 | test engineer | WP28-U1b | merged | | the parser, totals and stated tie; merged `79e2b963` |
| WP28-U1b-2 | test engineer | WP28-U1b2 | merged | | the sweeps and draws; S3's phrase; merged `cd904181` |
| WP28-U2 | study writer | WP28-S1 | merged | | S1, the world model (`69cf25f6`) |
| WP28-U3 | study writer | WP28-S3 | merged | | S3, metrics (`69cf25f6`) |
| WP28-U4 | study writer | WP28-S6 | merged | | S6, playbooks (`69cf25f6`) |
| WP28-U5 | study writer | WP28-S7 | merged | | S7, the coupling slot (`69cf25f6`) |
| WP28-U6 | study writer | WP28-S8 | merged | | S8, sensor (`69cf25f6`) |
| WP28-U7 | study writer | WP28-S10 | merged | | S10, oracle (`69cf25f6`) |
| WP28-U8 | study writer | WP28-S12 | merged | | S12, the adapter (`69cf25f6`) |
| WP28-U9 | study writer | WP28-S13 | merged | | S13, the image (`69cf25f6`) |
| WP28-U10 | study writer | WP28-S2 | merged | | S2, rules; re-read after WP27's acceptance (`47dd4d60`) |
| WP28-U11 | study writer | WP28-S4 | merged | | S4, roles and authority; re-read after WP27's acceptance (`dd468d04`) |
| WP28-U12 | study writer | WP28-S9 | merged | | S9, actuator and receipts; re-read after WP27's acceptance (`4b696fad`) |
| WP28-U13 | study writer | WP28-S5 | merged at 2489017d4 | | S5, ledger (C-P4, C-B3's Envelope and chain) |
| WP28-U14 | study writer | WP28-S11 | merged at 763c52830 | | S11, the logs' interface; merges after WP27-U8b |
| WP28-U15a | study writer | WP28-RR1, RR2, RR3 | merged at 8a83b7454 | | R-7's re-reads after WP27's acceptance (`47c866fd7`), all thirteen studies in three writers (brief `briefs/wp28-reread-brief.txt`) |
| WP28-U15 | study writer | WP28-U15 | merged at 087d5cc3f | | the index closed (studies, findings, physical choices, items for his sight) and Q4's seam (brief `briefs/wp28-u15-brief.txt`) |
| WP28-close | reviewer | origin/dev | merged | | WP28's closing review, R-1 to R-11, found no open defect at its run (brief `briefs/wp28-closing-review-brief.txt`); WP28 itself stays active (T units, G1, G4) |
| WP28-U16 | builder and writer | WP28-U16 | merged at 4ad2f97e7 | | request 6, the fourteen phase 3 findings for his sitting, and the check extended (brief `briefs/wp28-u16-brief.txt`) |
| WP27-U1 | interface designer | WP27-U1 | merged | | batches 4 and 5's text; approved as written; merged `57b3d91f` (C-B5 0.6) |
| WP27-U6 | Python developer | WP27-U6 | merged | | 4.6: the routing check, tests only; merged `2940c3d4`; Q3 applied |
| WP29 | PM13 (ACE approves) | dev | accepted | | batch 3, playbooks; accepted by the ACE 20:06 |
| WP29-U1 | interface designer | WP29-U1 | merged | | batch 3's text; approved as written; merged `57b3d91f` |
| WP30 | PM14 (ACE accepts) | dev | accepted | | the sequencing engine to design parity; scope approved by the ACE 2026-12-31 08:33 (`WP30-decisions.md`) |
| WP30-U1 | builder | WP30-U1 | merged | | the spike; reviews PASS WITH FIXES, two rounds; merged `5902161c6` |
| WP30-U2a | researcher | WP30-U2a | merged | | `sources-ledgers.md`; review PASS WITH FIXES, one round; merged `9e7f5f699` |
| WP30-U2b | researcher | WP30-U2b | merged | | `sources-blockscience.md`; review PASS WITH FIXES, one round; merged `5fafd3a8f` |
| WP30-U2c | researcher | WP30-U2c | merged | | `sources-mechanisms.md`; review PASS WITH FIXES, one round; merged `5fafd3a8f` |
| WP30-U2d | researcher | WP30-U2d | merged | | the research record's README; review PASS WITH FIXES, one round verified; merged `931a7223d` (U2e with it) |
| WP30-U2e | study writer | WP30-U2e | merged | | 6.4's study; review PASS WITH FIXES, rounds verified; the ACE's call (b), 09:19; merged `928fd3206` |
| WP30-U3a | interface designer | WP30-U3c | merged | | the functional design and trace; review rounds verified; carried in WP30-U3c's branch |
| WP30-U3b | interface designer | WP30-U3c | merged | U3a | the contract text: fresh review, round 1, the ACE's calls (11:33), delta review, wording verified; carried in WP30-U3c's branch |
| WP30-U3c | interface designer | WP30-U3c | merged | U3b | request 8 and the records; with U3a and U3b approved by him as written (12:58); gate 3946 passed, CI green; merged with batch 8 sent at `e3ef5c452` |
| WP30-U4 | expert writer | WP30-pack | merged | U3c | 8.1's option sheet; review PASS WITH FIXES, verified; in the pack, sent in his sixth sitting; merged in WP30-pack `ffe43c300` |
| WP30-U5 | interface designer | WP30-pack | merged | U3c | text for 8.2 and 8.3; joined in WP30-U56, fixed in U9; in the pack; merged in WP30-pack `ffe43c300` |
| WP30-U6 | interface designer | WP30-pack | merged | U3c | text for 8.4 and 8.6; joined in WP30-U56, fixed in U9; in the pack; merged in WP30-pack `ffe43c300` |
| WP30-U7 | glossary writer | WP30-pack | merged | U3c | 8.5's candidate words; review PASS WITH FIXES, verified; in the pack; merged in WP30-pack `ffe43c300` |
| WP30-U8 | writer | WP30-pack | merged | U6 | three follow-up questions; Q2 reframed (the ACE), two delta rounds, fixes verified; in the pack; merged in WP30-pack `ffe43c300` |
| WP30-U56 | interface designer | WP30-pack | merged | U5, U6 | U5 and U6 joined; delta review FAIL, fixed in U9; in the pack; WP30 accepted 2026-12-31 19:38 |
| WP30-U9 | interface designer | WP30-pack | merged | U56 | the delta review's fixes and the ACE's calls (15:14, 15:20, 15:27); delta review PASS WITH FIXES, rounds verified; in the pack; merged in WP30-pack `ffe43c300` |
| WP30-pack | PM | WP30-pack | merged | U4, U7, U8, U9 | approved by him as written (15:47); gate 3984 passed, CI green; merged into dev |
| WP30-U10 | interface designer | WP30-join | merged | pack | 8.1 (b), Q1; in the pack sent to him (seventh sitting) |
| WP30-U11 | interface designer | WP30-join | merged | pack | Q2 (b), Q3; in the pack sent to him (seventh sitting) |
| WP30-U12 | glossary writer | WP30-join | merged | U10 | 8.5 *bundle*; the pack `WP30-join` at `01e7cfb7c` (C-B5 0.14), consistency round verified, sent to him by the ACE (seventh sitting) |
| WP30-join | PM | — | merged | U10, U11, U12 | approved by him as written (seventh sitting, 17:16); the rename check's exception for *envelope*; gate 4027 passed, CI green; merged `9a70f0eeb` |
| WP30-U13 | interface designer | — | merged | join | his seventh-sitting answers as text; approved by him as written (eighth sitting); gate 4052 passed, CI green; merged `f94c67e92` |
| WP30-U14 | records | — | merged | U13 | the closing records: request 8's Ruled row, the batch boundary (C-P4 0.7, a low-level call), D-5, progress, and C-B5.37's read aligned with C-B5.31 and C-B5.34 (C-B5 0.17); review PASS WITH FIXES, rounds verified; gate 4058 passed, CI green; merged `0e26ce8c6` |
| WP30-U15 | records | — | merged | U14 | G-1 fixed forward: the cannot be determined at a job's bound closes its batch (C-B5 0.18, C-P4 0.8; the ACE 19:26) (brief `briefs/wp30-u15-brief.txt`); verified from the diff; gate 4084 passed, CI green; merged `38300a2a4`; WP30 accepted on this merge (the ACE, 19:26) |
| WP31 | PM14 (ACE accepts) | dev | accepted | | request 6's rulings applied (6.1 (c), 6.7 (b), 6.14) and item 2, the potentials; scope approved by the ACE (`WP31-decisions.md`) |
| WP31-U1 | interface designer | WP31-U1 | merged | | the text as he reviewed it (09:51, approved as written); merged with U2 |
| WP31-U2 | Python developer | WP31-U2 | merged | | the potentials check and request 7 (ruled (d) at 09:51); merged with U1; batch 7 sent at `8ef8de21d` |
| WP31-U2b | Python developer | WP31-U2b | merged | | a rule form outside the three refused at assembly; review PASS, delta PASS; gate CI red on 13 stale example anchors, fixed `08090cf76`; merged `f7523c1c7` |
| WP31-U3 | Python developer | WP31-U3 | merged | | 6.14 in spec/; review PASS WITH FIXES, docstring round verified; merged `ebb21f4df` |
| WP31-U3c | Python developer | WP31-U3c | merged | U3 | `Shock.disposition` "answer" to "receipt" (the ACE, WP31-decisions; brief `briefs/wp31-u3c-brief.txt`); review PASS WITH FIXES, test rename verified; merged `e856cb248` |
| WP31-U4 | Python developer | WP31-U4 | merged | U3 | 6.1 in spec/: the shape check (brief `briefs/wp31-u4-brief.txt`); review PASS WITH FIXES, delta verified; gate 3946 passed, CI green; merged `4c6ad00c2` |
| WP31-U4b | Python developer | WP31-U4b | merged | U5 | the overwrite: a posterior guard reads a fact the move writes as the move's, its read of the prior as before (`_Prior`); review FAIL, delta PASS; gate 3980 passed, CI green; merged `00cc6ee60` |
| WP31-U4c | Python developer | WP31-U4c | merged | U4b | the unknown mark at the source (`UnknownFact`); review PASS; gate 3984 passed, CI green; merged `832bfefa4` |
| WP31-U4d | Python developer | — | merged | U4c | the example sensors give the mark, and a meaningful "no record" its domain value (brief `briefs/wp31-u4d-brief.txt`); U4d `8eca52d12` and U4f `09c2cc69c` (eligibility) reviewed PASS WITH FIXES, one round with the ACE's 16:04 calls; gate 4004 passed, CI green; merged with U4f `a0bc417bf` (row restored by WP31-U6b from the board's history) |
| WP31-U4e | Python developer | — | merged | U4c | a move's update over an unknown prior reads as cannot be determined; `Belief.after` on the mark (brief `briefs/wp31-u4e-brief.txt`); gate 3994 passed, CI green; merged `b49bc9aca` (row restored by WP31-U6b from the board's history) |
| WP31-U4g | Python developer | — | merged | U4e | a metric over the mark, and a forecast over the mark, read as cannot be determined with its reason (brief `briefs/wp31-u4g-brief.txt`); gate 4007, CI green; merged `93919787d` (row restored by WP31-U6b from the board's history) |
| WP31-U4h | Python developer | — | merged | U4d | the functional half of a metric over the mark (brief `briefs/wp31-u4h-brief.txt`); gate 4011, CI green; merged `501dd3746` (row restored by WP31-U6b from the board's history) |
| WP31-U4i | Python developer | — | merged | U4h | fix-forward items from the U4d, U4g and U4h reviews (stored misshapen evidence; the shared mark helper; tests and docstrings; brief `briefs/wp31-u4i-brief.txt`); gate 4014, CI green; merged `9f905eea4` (row restored by WP31-U6b from the board's history) |
| WP31-U4j | Python developer | — | merged | U4h | under inform only an estimate that cannot be determined warns and asks the handler (C-K4.7, C-B5.24); gate 4027, CI green; merged `0476d6c43` |
| WP31-U4k | Python developer | — | merged | U4j | a measure that raises; Log's rerun over misshapen evidence (brief `briefs/wp31-u4k-brief.txt`); review PASS WITH FIXES, F1 and F2 fixed in U4m; merges with the stack; stack gate 4052 passed, CI green; merged `b0219db64` |
| WP31-U4l | Python developer | — | merged | U4k | the rest of U4k: measures that raise in eligibility and letters (brief `briefs/wp31-u4l-brief.txt`); merges with the stack; stack gate 4052 passed, CI green; merged `b0219db64` |
| WP31-U4m | Python developer | — | merged | U4l | F1, F2 and the shapes as types (brief `briefs/wp31-u4m-brief.txt`); review PASS WITH FIXES; merges with the stack; stack gate 4052 passed, CI green; merged `b0219db64` |
| WP31-U4n | Python developer | — | merged | U4m | the rerun over misshapen records, mixed-type ids (brief `briefs/wp31-u4n-brief.txt`); review PASS WITH FIXES; the stack round `284fcfbcc` (brief `briefs/wp31-stack-round-brief.txt`), delta PASS; stack gate 4052 passed, CI green; merged `b0219db64` |
| WP31-U6a | Python developer | — | merged | stack | the frozen list's named fixes (brief `briefs/wp31-u6a-brief.txt`); review PASS WITH FIXES, delta PASS; gate 4058 passed, CI green; merged `d301f3e8b` |
| WP31-U6c | Python developer | — | merged | U6a | a key, a move value or a number Log cannot hash reads cannot be determined or is a malformed draft (brief `briefs/wp31-u6c-brief.txt`); review and two delta rounds; gate 4084 passed, CI green; merged `ac3ec2b8a` |
| WP31-U6d | Python developer | — | merged | U6a | a draft's identity, case or action Log cannot hash is a malformed draft at every intake (brief `briefs/wp31-u6d-brief.txt`); review PASS, trace wording verified; gate 4072 passed, CI green; merged `fe6df8421` |
| WP31-U6e | Python developer | — | merged | U6c, U6d | a draft's params not a mapping, and the expected-metric candidate check (brief `briefs/wp31-u6e-brief.txt`); review PASS; gate 4141 passed, CI green; merged with U6g at `1ffb7e20b` |
| WP31-U6g | Python developer | — | merged | U6e | traceability's fixed nesting bound (64); review PASS WITH FIXES, delta PASS; merged `1ffb7e20b` |
| WP31-U6h | Python developer | WP31-U6h | merged | | base `loggable` and `keyed`; intake and the candidate check refuse what Log cannot hash and params not keyed; review, one delta round; merged with U6i (gate 4194 passed, CI green) |
| WP31-U6i | Python developer | WP31-U6i | merged | U6h | the draft sweep, every game and rig, both layers and the candidate path; base `holds`; review, two delta rounds; merged `067ceff59` |
| WP31-U6j | Python developer | WP31-U6j | merged | U6i | one boundary for every call into game-supplied code (`ex.supplied`); effect-free code at its check, code with effects never early, a raise a code failure (C-B2.5), derive the named exception; the sweep over every write action and slot; review, three delta rounds (the ACE 20:36 to 21:30); gate 4246 passed, CI green; merged `4cded0d87` |
| WP31-U6b | records | — | merged | U6j | WP31's records and closing check; review, one records round verified from the diff; gate 4246 passed, CI green; merged |
| WP31-U6k | Python developer | WP31-U6k | merged | U6b | three defects from WP31's first acceptance review (G-1 to G-3) and O-2 (the ACE, WP31-decisions); review, two records rounds verified from the diff; gate 4250 passed, CI green; merged `a1c21bdb1` |
| WP31-review | PM | — | merged | U6k | WP31's acceptance review, rerun whole after U6k (fresh reviewer): recommend acceptance with the listed gaps noted; gate 4250 passed, CI green; merged `1a00832c0` |
| WP31-U6f | Python developer | WP31-U6f | merged | | a repeat returns the first move's state now (C-B5.26 with C-B5.25); the proof's trace agrees, TLC matched 23 lines; review, documents round verified; gate 4145 passed, CI green; merged `02dc399e1` |
| WP31-U5 | Python developer | WP31-U5 | merged | U7 | 6.7 in spec/ (brief `briefs/wp31-u5-brief.txt`); reviews: PASS WITH FIXES, then two delta rounds, round 4 PASS; gate 3974 passed, CI green; merged with U7 `b4d0543ff` |
| WP31-U7a | interface designer | WP31-U7 | merged | | combined in WP31-U7; approved by him as written; merged with U5 `b4d0543ff` |
| WP31-U7b | interface designer | WP31-U7 | merged | | combined in WP31-U7; approved by him as written; merged with U5 `b4d0543ff` |
| WP32 | PM14 (ACE accepts) | dev | accepted | | the reuse spike and the evidentiary burden; scope approved by the ACE 2026-12-31 17:26 (`WP32-decisions.md`); brief `briefs/wp32-common.txt` |
| WP32-U1 | researcher | — | merged | | blockchain and replicated state machines, `reuse/blockchain.md`; reviewed and delta-reviewed; gate passed with U1 to U5, CI green; merged `d5ad313b3` |
| WP32-U2 | researcher | — | merged | | discrete-event simulation, `reuse/discrete-event.md`; reviewed and delta-reviewed; gate passed with U1 to U5, CI green; merged `d5ad313b3` |
| WP32-U3 | researcher | — | merged | | state machines and verification, `reuse/state-machines.md`; reviewed and delta-reviewed; gate passed with U1 to U5, CI green; merged `d5ad313b3` |
| WP32-U4 | researcher | — | merged | | event sourcing and durable workflow, `reuse/event-sourcing-workflow.md`; reviewed and delta-reviewed; gate passed with U1 to U5, CI green; merged `d5ad313b3` |
| WP32-U5 | researcher | — | merged | | the evidentiary burden, `reuse/evidence.md`; C-B3 3 met, 16 not met, 5 not addressed; C-P4 6, 1, 17; reviewed and delta-reviewed; gate passed with U1 to U5, CI green; merged `d5ad313b3` |
| WP32-U6 | researcher | — | merged | U1–U5 | the shortlist and `reuse/README.md`; recommendation: build; reviewed, two delta rounds, rechecked after WP30-U13; gate 4052 passed, CI green; merged `89d4813c9` |
| WP32-U7 | Python developer | — | merged | U6 | the proof: Hypothesis and TLA+ on the fishery (brief `briefs/wp32-u7-brief.txt`); TLC under his allowance (19:25): no error in 137,457 states, the trace stops at the repeat finding; review and three delta rounds; gate 4084 passed, CI green; merged `f11391aee` |
| WP32-U6b | researcher | — | merged | U7 | the trade of four options, section 1 (brief `briefs/wp32-u6b-brief.txt`, the ACE 19:30 to 19:35); review, two delta rounds; gate 4141 passed, CI green; merged with U6c `8a15c502d` |
| WP32-U6c | researcher | — | merged | U6b | the call: adopt CometBFT with ABCI++ (no Cosmos SDK); its one problem-level revision yielded by him (19:51); merged `8a15c502d` |
| WP32-U8 | records | WP32-U8 | merged | U6c | WP32's records and closing check; review, one wording round verified from the diff; gate 4145 passed, CI green; merged `1605f3c17` |
| WP32-review | PM | — | merged | U8 | WP32's acceptance review (fresh reviewer); O-3 fixed forward at `6ddc70241`; gate 4145 passed, CI green; merged `deb9c5241`; WP32 accepted by the ACE |
| WP31-O5 | records and test engineer | — | merged | | O-5: absolute local paths out of 291 tracked files (repo-relative, `../<name>` for siblings, `<scratchpad>`), `tests/scripts/test_no_local_paths.py` keeps them out, `check-refs.sh` reads relative rows against the shared checkout (brief `briefs/wp31-o5-brief.txt`; trace `WP31-O5-trace.md`); one fix round (worktree runs), fresh review PASS; flags accepted: the brief's grep hits only pattern text, `pytest-of-z` is a folder fragment, old briefs' `cd ../byoo` lines read from the repository root; gate pm15-1 (`--full` rc 0, 4254 passed; CI green); merged `e80675a4d` |
| WP28-U17 | PM15 (writer), fresh reviewer | — | merged | | the packet for his review of the whole design, `notes/mission-3/design/whole-design-review.md`; review PASS WITH FIXES (three sorts: A3's option order, L-6's contract branch, N-3), delta review one citation (V1), both applied; gate pm15-1 (`--full` rc 0; CI green); merged `42d6c3c5e`; with the ACE to bring to him |
| WP28-review | PM (fresh reviewer) | — | merged | | WP28's acceptance review against the gate head `42d6c3c5e`: R-1 to R-11 met; do not recommend acceptance yet: his review of the packet, and G-1 (the studies re-read against the contracts at the head), G-2 (the engine's study in the index), G-4 (stale index cells) proposed as fixes before acceptance; G-3 the four rows after his review; G-5 recorded here and in `WP28-progress.md` |
| WP28-U18 | study writers (three: U18a, U18b, U18c) | WP28-U18a, WP28-U18b, WP28-U18c | merged | | the studies re-read against the head `b02a48e03`, the stale index cells, the engine's study named; approved by the ACE 00:12 (brief `briefs/wp28-u18-brief.txt`). 00:28: U18b and U18c review-passed (fix rounds verified from the diff); U18a's S3, S5, S8 passed with three text fixes, S7 re-cut to C-K7 under the ACE's 00:23 call in progress; one shared gate with U17b | | the studies re-read against the head, the stale index cells, the engine's study named (G-1, G-2, G-4), S7 re-cut to C-K7 (the ACE, 00:23; PM15, 00:34); each unit reviewed fresh, fix rounds verified from the diff; gate pm15-2 (`check.sh --full` 4254 passed, 4 skipped, 20 xfailed; CI green), into dev at `6a33e72ae` |
| WP33-U1 | researcher | WP33-U1 | merged | | the prior-art read (D-1, R-12), with the ACE's default 6 wording fix first; scope approved by the ACE 00:28 (briefs `wp33-common.txt`, `wp33-u1-brief.txt`) | | the prior-art read, `roundtrip/prior-art.md` (D-1, R-12), and default 6's wording; reviewed fresh, four citation fixes verified; gate pm15-2, into dev at `6a33e72ae` |
| WP33-U2 | Python developer | WP33-U2 | merged | | the pinned fetch, cache, localhost and profile configuration (D-2; R-1 to R-3), tested on CometBFT's built-in example application (briefs `wp33-common.txt`, `wp33-u2-brief.txt`) | | the pinned node: v0.38.17 (the ACE, 00:36), fetch with checksum, localhost profile, F-1 opened, 12 tests against the real node; reviewed fresh, no fixes; gate pm15-2, into dev at `6a33e72ae` |
| WP33-U3 | Python developer | WP33-U3 | merged | | the bindings from v0.38.17's definitions, the socket framing, a smoke test against the node, the size record (D-3, D-6; brief `briefs/wp33-u3-brief.txt`) | | the bindings from v0.38.17's definitions (gogoproto's Go-only options stripped, tested), the length-prefixed framing and server, a smoke test committing one block, the size record (hand 346, tests 279, generated 1,150); reviewed in two halves, fix round (the ACE, as staged) delta-reviewed; gate pm15-3 (`check.sh --full` 4254 passed; CI green), into dev at `4ea41cbbf` |
| WP33-U4 | Python developer | WP33-U4 | merged | | the game's application over the bindings and the comparison on the fixed sequence (D-3, R-4), with U3's read-error fix first (brief `briefs/wp33-u4-brief.txt`) | | the game's application over the bindings and the comparison: the fixed sequence through the v0.38.17 node equals the base on all ten calls; F-2 (the mempool cache off, a fifth profile point), F-3 (W-1), F-4; reviewed fresh, one fix round verified; gate pm15-4 (`check.sh --full` 4254 passed; CI green), into dev at `055c2d767` |
| WP33-U5 | Python developer | WP33-U5 | merged | | the five profile points tested on the game, latency over 200 requests, P-4, L-6, L-7 and N-3 each a test or a finding (D-4, D-5; brief `briefs/wp33-u5-brief.txt`) |
| WP33-U5b | Python developer | WP33-U5b | merged | | the actuator worker outside FinalizeBlock: F-3's event, receipts as transactions, queued then settled against the base (the ACE's row; brief `briefs/wp33-u5b-brief.txt`) |
| WP33-U6 | Python developer | WP33-U6 | merged | | the records and findings (D-7): worker findings folded as F-9 to F-11, the one command, latency at `timeout_commit` 0 s and 10 ms (the ACE, 02:06) | | merged at `f067f70b5` in gate pm15-7 |
| WP33-U7 | Python developer | WP33-U7 | merged | | G-R1: `CheckTx` checks intake's form alone, and the restart race in `compare.started` (brief `briefs/wp33-u7-brief.txt`) | | merged at `f7081c2a0` in gate pm15-9 (`79e3b0904`) |
| WP33-U8 | technical writer | WP33-U8 | merged | | the closing review's records fixes G-1 to G-3; gate pm15-10 (`20c2cd238`); WP33 accepted 2027-01-01 04:11 |
| WP34-U1 | researcher, fresh reviewer | WP34-U1 | merged | | the method (D-1): five candidates, seven traced criteria, weights, the powers table's form; review PASS WITH FIXES (one trace line) |
| WP34-U2 | researcher | WP34-U2 | merged | | the layer trade (D-2), scored by D-1; NiFi read into D; C leads, KOI-net fifth; merged at `f067f70b5` (gate pm15-7) |
| WP34-U3 | researcher | WP34-U3 | merged | | the platforms (D-3): components and powers tables for Slack, GitHub, Google Drive; merged at `f067f70b5` (gate pm15-7) |
| WP34-U3b | researcher | WP34-U3b | merged | | the six platform gaps and PC traded, GD-1 revised to pre-generated IDs, S9 re-traded (B holds); H6 to the packet; merged at `7ddd338af` (gate pm15-8) |
| WP34-U4 | researcher | WP34-U4 | merged | | D-4 (`recommendation.md`), platforms.md's Drive call per U3b, D-5 (progress, INDEX row, board) and the closing check list; merged at `79e3b0904` (gate pm15-9) |
| WP28-U17b | PM15 (writer), delta check | WP28-U17b | merged | | the packet's A2 and PC1 gain the engine's operating profile (the ACE, 00:16), the prior-art read (00:18, 00:19) and V12 (00:23), each checked against its row; rides with U18's gate | | the packet's A2 and PC1 gain the operating profile (00:16) and the prior-art read (00:18, 00:19), V12 (00:23, 00:34), A1's binaries finding (00:36); gate pm15-2, into dev at `6a33e72ae` |
| WP38-I1 | researcher | WP38-I1 | merged | | the eight cases read against the clauses (`cases.md`); merged in gate pm15-22 |
| WP38-I2 | researcher | WP38-I2 | merged | | T1: several authorities, linking, the stable subject (Q3 flipped P to O on review); merged in gate pm15-22 |
| WP38-I2b | researcher | WP38-I2b | merged | | T1b: a change of authority mid-game (M rescored 4.60 to 4.15); merged in gate pm15-22 |
| WP38-I3 | researcher | WP38-I3 | merged | | T2: evidence, the signature over the call, revocation and rotation; merged in gate pm15-22 |
| WP38-I4 | researcher | WP38-I4 | merged | | T3 and T4 (T4 flipped B to Q on review, with I4b's option Q); merged in gate pm15-22 |
| WP38-I5 | writer | WP38-I5 | merged | | the stubs: a file authority and the picks through the base; with I5b (the GitHub adapter), I5d (README) and their fix rounds; merged in gate pm15-23 |
| WP38-I5c | researcher | WP38-I5c | merged | | T1c: claims in the record (flipped L to A on review); merged in gate pm15-23 |
| WP38-S | writer | WP38-S | merged | | the synthesis (`synthesis.md`); merged in gate pm15-23 |
| WP38-review | reviewer | WP38-review | merged | | `WP38-review.md`, recommending acceptance with G-1 to G-3; merged at `504605489` |
| WP35 (all units) | writers, reviewers | merged | accepted | | S, C1 to C8k and their fix rounds; the coverage gate pm15-24 and S3 at pm15-28 (`7ffe52ad6`); accepted by the ACE |
| WP36-K1 | writer | WP36-K1 | merged | | the closure table (D-1) |
| WP36-E1a | writer | WP36-E1a | merged | | the extended fishery's declaration |
| WP36-T1 | researcher | WP36-T1 | merged | | the three gaps traded (G-3 flipped; H17) |
| WP36-T2 | researcher | WP36-T2 | merged | | trades for E1's gaps |
| WP36-E1b | writer | WP36-E1b | merged | | the extended fishery through the node; gate pm15-26 |
| WP36-E2 | writer | WP36-E2 | merged | | couplings, the estimate from the update, playbooks (with E2b); gate pm15-30 |
| WP36-E1c | writer | WP36-E1c | merged |  | E1's gaps 3 to 5 and C-P4.1's deviation; defects 32 and 33; gate pm15-41 |
| WP36-E3a | writer | WP36-E3a | merged | fresh review | the oracle's execute job with its bound; gate pm15-35; E3a2 gate pm15-38 |
| WP36-E3a2 | writer | WP36-E3a2 | merged | | the oracle's deeper 09:55 cases, the releaser (rounds A to F); gate pm15-38 |
| WP36-E3b | writer | WP36-E3b | merged | fresh review | the Slack hookup through the worker; T2's report case |
| WP36-E3c | writer | WP36-E3c | merged |  | the GitHub and Drive hookups (holds E3b); H1 to H5, J1, J2; the ten case set at the gate; gate pm15-41 |
| WP36-E4 | writer | WP36-E4 | merged | fresh review | the ledger slot, chain, export, logs; gate pm15-36 |
| WP36-E4b | writer | WP36-E4b | merged | | C-B3.18, C-B3.14, C-B3.13's pipeline, C-P4's time rules; gate pm15-38 |
| WP36-E4c | writer | WP36-E4c | merged |  | C-B3.18's one-batch fixture; round A; C-P4.13 separated; gate pm15-41 |
| WP36-E5 | writer | WP36-E5 | merged | S12's adapter, S13's Containerfile; gate pm15-36; E5b built (rounds A to D), gate pm15-39 |
| WP36-E5b | writer | | merged | | the lost reply narrowed, the seam's settings, B1 under the ACE's (a); gate pm15-39 |
| WP36-E5c | writer | WP36-E5c | merged |  | an unreadable input reads unknown before the estimate; gate pm15-41 |
| WP36-K2 | writer, reviewer | | merged | | the table closed, the one command; every stand-in and in-part row cites a section 4 item (N1, N6); gate pm15-43; WP36 accepted by the ACE, Sat 02 Jan 2027 |
| WP36-K0 | writer | WP36-K0 | merged | | the notes tests at the gate on the lock alone; PINNED; lint and format of the tested notes folders; gate pm15-38 |
| WP36-K3 | writer | WP36-K1 | merged | | the kit's supply guarded (issued as K1); gate pm15-38 |
| WP36-K4 | writer | | merged | | the four pins as the roundtrip dev group; CI runs the pinned design tests; gate pm15-40 |
| WP36-K5 | writer | WP36-K5 | merged | | an outside change of NaN or inf stops the node (09:55); WP33's and WP35's harness; gate pm15-42 |
| WP37-A1, A2, B1, B2, S | researchers, writer | | merged | | the response-path documents |
| WP37-F1 | writer | WP37-F1 | merged | | N5, N2 rung 0, stress 7 and 8 in part; gate pm15-30 |
| WP37-F2 | writer | WP37-F2 | merged | | N7; gate pm15-30 |
| WP37-H1, H2 | writer | WP37-H1 | merged | | the harness's listing cell and `known`; gate pm15-30 |
| WP37-F1b | writer | WP37-F1b | merged | fresh review | N2's band and latch, N3's recovery, N6's playbook part (`3ca6cc4de`) |
| WP37-F2b | writer | WP37-F2b | merged | its review fixes | N8's drain guard (`772440219`); review passed with fixes |
| WP37-H3 | writer | WP37-H3 | merged | | the harness's unknown-reading crash in a harvest's outcome |
| WP37-F1c | writer | | merged | | N1, N6's chain part, N10; gate pm15-37 |
| WP37-F2c | writer | | merged | | N8's version-boundary replay; gate pm15-38 |
| WP37-F2d | writer | | merged | | N9's adjudication by a role the governance game declares; versions by start index; gate pm15-39 |
| WP37-N9 | writer | | merged | | N9 reworded to his 22:05 answer; gate pm15-39 |
| WP39-C1, C2, C3, G1 | writers | | merged | | gate pm15-25 |
| WP39-C4, R | writers | | merged | | gate pm15-27 |
| WP39-G2, R2 | writers | | merged | | the glossary's identity wording; the requirements trace refreshed; gate pm15-31 |
| WP39-review | reviewer | | merged | | the fresh acceptance review; WP39 accepted by the ACE at 19:22 (`WP39-decisions.md`) |
| WP40-S1 to S4 (with S1b, S3b, S4a) | researchers | | merged | | the four spikes; gate pm15-29 |
| WP40-G1.1 to G4.1 | writers | | merged | | the four level 1 games; gate pm15-31 |
| WP40-T1 | researcher | | merged | | C-P2.6 and the actor: 2a, his ruling option A; gate pm15-33 |
| WP40-T2 | researcher | | merged | | the observed prior: deliberate; C-P1.11 wording, the ACE's call; gate pm15-33 |
| WP40-T3 | writer | | merged | | the designer's page's play() says how a move ends (with T3b and fixes); gate pm15-32 |
| WP40-T4 | writer | | merged | | T1's and T2's text applied, with his *world model* ruling; gate pm15-33 |
| WP40-T5 | researcher | | merged | | an update whose inputs no condition reads: pick (a), his ruling 19:30; page gate pm15-33, text applied by WP28-T2 (gate pm15-35) |
| WP40-L1b | writer | | merged | | the fixed play() into the four level 1 games; deploys re-run; gate pm15-34 |
| WP40-T6 | writer | | merged | | the guide sentence on oracle_calls and Custodian; gate pm15-37 |
| WP40-G0 | writer | WP40-G0 | merged | the fishery's baseline deploy count; gate pm15-37 |
| WP40-G1.2 to G4.2 | writers | WP40-G1.2 to G4.2 | merged | levels 2; gates pm15-37 (G2.2, G3.2) and pm15-38 (G1.2, G4.2) |
| WP40-G1.3 to G4.3 | writers | | merged | | levels 3, exhaustive, with G1.3b; gate pm15-42 |
| WP40-L1 to L4 | writers | | merged | | each game's friction log; gate pm15-42 |
| WP40-K | writer | | merged | | the cross-case page; gate pm15-42; WP40 accepted by the ACE, Sat 02 Jan 2027 |
| WP37-C | writer | | merged | | N4 cited from E3c; N11 shown on F2c's build; the driver's 10**400 crash fixed; gate pm15-44; WP37 accepted by the ACE, Sat 02 Jan 2027 |
| WP28-G1 | writer | | merged | | the thirteen studies re-read at `f9534773b`; no flips; S2 rescored; gate pm15-45 |
| WP28-G4 | writer | | merged | | the README's stale cells; twelve his-sight rows; gate pm15-45; WP28 accepted by the ACE, Sat 02 Jan 2027 |
| WP41-F1 | writer | | merged | | src/byoo built and empty; the import graph's five rules; the count; gate pm15-46 |
| WP41-F2 | writer | | merged | | the registry of 208 clauses against spec/ (11 passing, 190 failing, 7 not runnable); gate pm15-46 |
| WP41-F3 | writer | | merged | | N6 into the registry (74 clauses, 80 rows), S12's sentence; gate pm15-47 |
| WP41-F3b | writer | | merged | | the inputs table (67 rows, 62 open in phase 4) and its check; gate pm15-47; WP41 accepted by the ACE, Sat 02 Jan 2027 |
| WP42-W1 | writer | | merged | | the registry frame; values, declared (AssemblyCheck), game and assembly frames; gate pm15-48 |
| WP43-L1 | writer | | merged | | ledger.py: byte forms v1 and v2, chain check, heads, two bounds; 5 clauses on base; 13 re-points; defect 38; gate pm15-48 |
| WP43-L1b | writer | | merged | | logs.py: the one line and its sink; gate pm15-48 |
| WP42-W2 | writer | | merged | | world.py: C-P1.1 to C-P1.6, C-P1.12; row S1 F2; rounds A, B; gate pm15-49 |
| WP42-W3 | writer | | merged | | rules.py: C-P2.2, .3, .4, .9; rows S2 F2 (c), 24, 33; W3b (empty parts refused) to W3g; gate pm15-49 |
| WP43-L2 | writer | WP43-L2 | active | | ledger_slot.py: C-P4.2, C-P4.5, C-K5.1 to .3, .7, C-K6.1 to .3 |
| WP42-W4 | writer | WP42-W4 | active | | metrics.py: C-P3, C-K3, C-K4 share; rows 14, C-K4.3, S3; C-P1.4 and C-P2.4 metric plants |
| WP28-T4 | writer | | merged | | C-K4.7's clause: malformed measure output refused under every form; gate pm15-37 |
| WP28-T5 | writer | | merged | | the open-circuit check as C-B1.18; H20's line; gate pm15-40 |
