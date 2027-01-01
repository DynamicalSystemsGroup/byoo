# WP35 — Review report

A fresh acceptance review of WP35, capability coverage on the CometBFT round trip and a mitigation for each named gap, against its approved scope, for the ACE, who accepts under the chief engineer's mandate. Written on Fri 01 Jan 2027, from 16:30 to 16:58 (New York, from `date`), in the worktree `byoo-wt/WP35-R`, on branch WP35-R from `dev` at `7b42b540c` (gate pm15-24 recorded). The reviewer built none of the work. The review is bounded to R-1 to R-12 and the contracts they cite (the ACE's call of 09:24), with the crash rule of 09:55 applied. This report reviews and recommends. It does not accept, and it fixes nothing. Under WP34's conditions no private repository was opened or is named here, no confidential specification was opened, no reference clone was touched, and no credential was used.

| | |
|---|---|
| **Scope of work** | `work-packages/WP35-scope-of-work.md` |
| **Scope approval verified** | `WP35-decisions.md` row of 02:14 (committed `1fe2cd531`, 02:14:16): the ACE approves the scope drafted at `1c991aaf6` (02:13:40), its eight defaults as one item. Amended by R-12 at the ACE's request (`12fbd65b9`, 02:24:48), approved in the row of 02:25 (`1643e68d2`, 02:25:20). `git diff 12fbd65b9 HEAD -- work-packages/WP35-scope-of-work.md` is empty, so today's text is the approved, amended text |
| **Work reviewed** | Every WP35 unit on `dev` through gate pm15-24 (`e041da38b`, 16:29): C1 to C8k with their fix rounds, M1 to M7f, S and S2, and PM15's and the ACE's WP35 records commits. 146 dated decisions rows, 39 traces |
| **Supervisor (accepts)** | The ACE, under the chief engineer's mandate (mzargham) |
| **Acceptance record** | The ACE's acceptance in `WP35-decisions.md` |

## Checks run for this review

All in this worktree at `7b42b540c`:

- **Coverage suite with its pins** (`uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 pytest -q -p no:cacheprovider notes/mission-3/research/reuse/roundtrip/coverage/tests`): **143 passed in 206.29s**, exit 0. `pgrep -fl cometbft` was empty before and after: no node of this review was left running, and none of another session's was running to touch.
- **Records tests** (`uv run --frozen pytest -q -p no:cacheprovider tests/scripts`): **1526 passed, 4 skipped in 324.29s**.
- **Vocabulary** (`scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`): "no listed word ... (13 terms, 43 allowed hits)", exit 0.
- **Ruff** on the package's folders (`coverage/` and `mitigations/`): `ruff format --check` "108 files already formatted"; `ruff check --no-force-exclude` "All checks passed!".
- **`scripts/check.sh --full`**, finished 16:49: "4266 passed, 4 skipped, 20 xfailed in 528.89s"; lint, "486 files already formatted", lock, attribution, crosswalk, vocabulary and identifiers: "check passed", exit 0.
- **The proofs** (`mitigations/proofs/*_test.py` and `test_duplicates.py`, the same pins): **52 passed in 300.60s**, the gate's count; no CometBFT process left after.
- **CI on `dev`**: run 53202494664 on `7b42b540c`, the reviewed head, completed with success (`gh run list --branch dev`); the gate's own run 53202018744 on `7473342a0`, as the 16:29 row records.

## Goals

| Goal | Verdict | Evidence |
|---|---|---|
| G1 capability coverage | met | Fourteen modules in `coverage/sequences/`: the six games (dock gate, fishery, review desk, route choice, stock gauging, tender; two with an entry variant) and six capability modules (coupled gate, potentials, two potentials, harbour, listings, gating); the worker on all six games (C6 on tender and fishery, C8 on the other four); replay on (g). 143 tests pass. See R-2 |
| G2 the capability matrix | partly met | `coverage/matrix.md`: 104 rows over 82 clauses, every id real (R-3). It stops at C8b: C8c to C8k's seven fragments are not joined (G-1) |
| G3 the mitigations | met, one proof reason missing | Eleven pages in `notes/mission-3/research/mitigations/`, each with prior art, options, a pick and a proof or reason; C8g and C8h for the gaps found late. F-9's proof is neither run nor excused (G-5) |
| G4 the summary for his review | partly met | `mitigations/README.md` stops at C8b: C8g's, C8h's and O-21's gaps, C-B5.38's proposed text and three phase 4 inputs are missing (G-2) |

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 the coverage harness | met | `coverage/README.md`, `drive.py`, `game_app.py` (WP33's application subclassed), `carrier.py`, `c5.py`, `c6.py`, `c8.py`, `queries.py`. WP33's node, bindings, comparison and application are imported (README lines 16 to 22); the status is 0 when every line is the same (`test_coverage_drive.py`). WP33's files were edited once, by C7 (`4071db849`: `check_tx`'s codespace and log, two WP33 tests), as the recorded shared harness edit of the 04:47 and 05:03 rows, which the scope's blast radius allows by recorded call |
| D-2 the sequences | met | 14 modules, 23 test files, 143 tests passing here. Each game's sequence is read from its contract example, not imported (default 2) |
| D-3 the matrix | partly met | `matrix.md` joins nineteen fragments (line 4) and defines four statuses; runs stay pasted in the fragments, linked from each row (default of 05:54). **Not joined:** `matrix-c8c.md`, `-c8d`, `-c8e`, `-c8f`, `-c8i`, `-c8j`, `-c8k` (23 rows), including C8j's bad-stamp row, which the ACE's 14:55 row says is "named in the matrix" and which uses a status the matrix does not define ("known difference"). Totals are S2's. G-1 |
| D-4 the findings | partly met | `roundtrip/findings.md` F-13 to F-15 in WP33's form (the 02:37 row starts WP35's numbers at F-13). C8's two differences, in finding form in `matrix-c8.md` lines 25 to 35, were never numbered or appended. G-6 |
| D-5 the mitigation pages | met | `profile.md`, `worker.md`, `refusals.md`, `readings.md`, `time.md`, `fourth-form.md`, `credentials.md`, `entries.md`, `replay.md`, `c8g-game-call-bound.md`, `c8h-coupling-answer.md`, and `proofs/`. Each page has a dated source list (R-6) and a proof or a reason (R-7, one gap: G-5). Contract changes appear only as proposed text (R-8) |
| D-6 the summary | partly met | `mitigations/README.md` (161 lines): totals, seventeen named gaps with page, pick, cost, proof and state on the engine (section 2), twenty-three page gaps (section 3), six proposed-text items (section 4), V13, phase 4 inputs, base defects. **Behind since C8b:** the header (line 3) still calls it a documents-only draft; section 1 gives S2's totals; sections 2 and 3 lack the gap C8e found and C8g traded (no bound on a call into game code), the gap C8g found and C8h traded (a coupling's answer in `FinalizeBlock`) and O-21; section 4 item (7) (line 113) reads "From C7 to C8b, none" and omits C-B5.38, drafted "for him (R-15)" (`c8g-game-call-bound.md` lines 104 to 114), and C8h's optional C-B2.6 sentence; sections 7 and 8 omit C8g's meter trade, C8h's phase 4 build and O-21's contract-example copy; section 10 (line 161) still says "The coverage gate follows this unit". G-2 |
| D-7 the records | partly met | Present: `WP35-decisions.md` (146 dated rows, 02:13 to 16:29), 39 traces covering every unit (C5a and C5b in `WP35-C5-trace.md`, C6b in C6's, M7e in M7b's, S2 in S's), briefs `briefs/wp35-*`. **Missing or stale:** `WP35-progress.md` does not exist on any branch (`git log --all -- work-packages/WP35-progress.md` is empty; WP33 and WP34 have theirs); `board.md` has no row for any WP35 unit, and its handover is as of 14:22 (C8e "in flight", the coverage gate still to come), the same on `dev`; `INDEX.md` line 62 still reads "C1 waits on WP33's U5, U5b and U6 merging"; decisions line 111 ("C8's review round in; C8b started") has an empty time cell. G-4 |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 honest comparison | met | One altered outcome makes that line alone differ in each suite that compares: `test_coverage_drive.py::test_r1_altering_one_expected_outcome_makes_that_line_and_only_it_differ`, `test_c4_sequences.py:124`, `test_c5.py:111`, `test_c6.py:116`, `test_c7b.py:90`, `test_c7c.py:123`, `test_coverage_c3a.py:53` and `:62`; all pass. The node's column comes from committed results through WP33's `compare.on_node`; the base's from `spec/` |
| R-2 every game, every capability | met | Each of the six games has a sequence and a fragment; each capability G1 names has a sequence or a cannot-run row with its reason (matrix lines 10 to 20; 15 cannot run, 4 stand-in). R-2's last hole, the worker on four games, closed by C8 (README section 1) |
| R-3 the matrix traced | met | Rerun by script: every clause id in `matrix.md`'s rows (82) and in the seven unjoined fragments (C8c 1, C8d 4, C8e 4, C8f 3, C8i 4, C8j 2, C8k 2) is found, as a whole id, in `notes/mission-2/architecture/contracts/`. Each status cites a fragment's pasted run or a test |
| R-4 findings in WP33's form | met in substance; D-4 as written, G-6 | F-13 to F-15 each give what differs, the clause and the smallest change. No WP35 commit touches a contract (R-8). C8's two differences and C8j's known difference are in finding form in their fragments, not in `findings.md` |
| R-5 one page per named gap | met | F-1 to F-15, L-4 and L-5 each map to a page section (README section 2, lines 21 to 37); F-4 with F-6 and F-3 with F-9 to F-11 share pages with headings of their own (default 5); C8g and C8h page the two late gaps |
| R-6 prior art first | met | Every page carries a dated source list with at least five public links: for example `credentials.md:21` "read on Fri 01 Jan 2027, between 03:07 and 03:10", `refusals.md:20`, `entries.md:15`, `c8g-game-call-bound.md` Sources ("Read on Fri 01 Jan 2027 before 14:33", eight sources G-1 to G-9). Every URL cited in WP35's files resolves to a public project (CometBFT, Cosmos SDK, Connect, IBC, Temporal, Stripe, IETF, Wasmtime, CosmWasm, Starlark, Python, Erlang and others) |
| R-7 proof where the gap allows | partly met: G-5 | Proofs are cited per gap in README section 2; the proof suite reruns here at 52 passed, as the gate recorded. **F-9:** README line 29 reads "none run: WK-1 is in the plan for C6 (§7), not among C6's runs". `worker.md` section 7's WK-1 (and WK-2 to WK-4, for G-W1 (ii), G-W2, G-W3) were never briefed or run: no fragment, trace or brief names them. That is not a reason it cannot run |
| R-8 contracts untouched | met for the contracts; D-6's list, G-2 | No WP35 commit since `1c991aaf6` touches `notes/mission-2`, `spec`, `tests`, `scripts`, `docs/vocabulary`, `pyproject.toml` or `uv.lock` (`git log --no-merges 1c991aaf6..HEAD` on those paths: 13 commits, none WP35's; the raw diff is not empty because of WP28's and others' gates, as WP38's review found). Each proposed text is marked for his review in its page. C-B5.38 is missing from D-6's list |
| R-9 the list closes when S begins | partly met: G-3 | No gap is left untraded, and no hand-over to WP36 is needed (README section 9). But the decisions row that R-9 names as its check does not exist: the 05:54 default says the list closes "when S formally begins, after the coverage gate", and no row records S beginning or the closed list |
| R-10 allowed machinery | met | `git grep` over the coverage and proof code finds no address but 127.0.0.1, no other CometBFT tag than v0.38.17, no `0.0.0.0` or `localhost`. The traces record each node started and stopped by its PID; none was left running by this review |
| R-11 method | met, with observations | Ruff and the vocabulary check clean (above); `test_no_local_paths` passes inside the records tests. Units were reviewed fresh, test first as the rows record (every C8c to C8k case "failed first"). Overruns are recorded: C5a at 647 lines (split into C5b), C6 at 607 (accepted, 04:27), C7c's round over its estimate (08:03), C8e's round at 82 (14:25). O-7 |
| R-12 trades until the design lock | met | New gaps traded where found (README section 3, 23 rows; C8g and C8h in the design record's form, each with scores, a robustness section and losing options). Past trades reopened on evidence with the old record kept: 02:05 amended, not flipped (M1); his 17:16 (4) flip proposed as H15 (M6); S13 and S7 rechecked, no cell moved (C8g, C8h). C8g's meter leader moved from B to F on review; the page keeps only the after table (O-4) |

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| D-1 to D-7 are written | partly met | D-3, D-4, D-6 and D-7 are behind the last units (G-1, G-2, G-4, G-6) |
| R-1 to R-12 hold | partly met | R-7 (G-5) and R-9 (G-3) partly; R-8 in D-6's list (G-2) |
| A fresh review bounded to R-1 to R-12 finds no open defect | partly met | This review finds no code defect, no crash where a rejection belongs, and no contract touched. The open items are in the summary and the records |
| `scripts/check.sh --full` and CI on `dev` green | met | Above: "check passed"; CI run 53202494664 on the reviewed head, success |

## Non-goals

| Non-goal | Touched? | Evidence |
|---|---|---|
| A change to a contract, `spec/`, `tests/`, the glossary, `scripts/`, `pyproject.toml` or `uv.lock` | no | R-8 |
| Any binary but CometBFT v0.38.17; any address but 127.0.0.1; more than one validator | no | R-10; F-1's options costed only (default 6) |
| Building CometBFT from source, or a container | no | `profile.md` section 1 researches them; nothing fetched |
| An outward act | no | No WP35 commit is an ancestor of `origin/main` (`git merge-base --is-ancestor 15bb38f7a origin/main` fails); no tag contains one |
| Mitigating a gap first found after S begins | no | No gap was found after the coverage gate |
| Writing request rows into `notes/mission-3/design/README.md` | not by a WP35 unit | One sight row there (O-21 and C-B5.38, "not yet") is the ACE's own commit `4b4a0afa1`, the index the sight check needs |
| A private source | no | `git grep` over WP35's files finds no private repository, no private URL and no confidential specification; the traces say none was opened. No name is written here |

## Outside the scope

- **Out-of-scope changes by WP35's units:** none beyond the recorded shared edit of WP33's `check_tx` and its two tests (D-1). WP35's records commits also carry other packages' rows (WP28, WP33, WP34, WP36, WP37, WP38, WP39 decisions; the packet `whole-design-review.md`; `closure/README.md`; `candidate.md` by the ACE), which are theirs.
- **Non-goals touched:** none.

## Observations O-1 to O-29: picks and units

Every observation has a pick (`WP35-findings.md`). O-1: fixed in C7e's round (`c7c77b13d`). O-2 to O-20 are traded in the section "The trade": fix 5 (O-6 in C8d, O-12 in C8c, O-18 to O-20 in C8d), phase 4 input 8 (O-4, O-5, O-8, O-9, O-10, O-11, O-13, O-17), accept 6 (O-2, O-3, O-7, O-14, O-15, O-16). O-21 to O-29 carry their picks in their rows: O-21 (b), applied in the harness in C8j with the contract example's copy a phase 4 input; O-22 to O-26 fixed in C8f; O-27 in C8f's review round (`6483ce2bb`); O-28 in C8i; O-29 in C8k. Every fix names its unit. Each crash was checked against the 09:55 rule: every one found is fixed, and the property test (seed 35, 500 cases, six applications) passes in the suite run here. The section's intro and Picks line (lines 39 and 41) still cover only O-2 to O-20 (O-3 below).

## Base defects and phase 4 inputs, across the three records

- **Base defects (README section 8, six items):** each appears once in `candidate.md` section 4 (its items 1 to 6: the invented receipt, the stale test in test support, `settle`'s missing entry, the queued assessment's crash, `key_of`, the silent stamp), and O-9 and O-17 once each in the findings' trade. Consistent.
- **Engine-side inputs:** the findings' six (O-4, O-5, O-8, O-10, O-11, O-13) are the candidate's six. Consistent.
- **Not consistent:** README section 7's four `spec/` lags (G-N2, C-K4.3, M7d's listing gap, F-4) are not in `candidate.md` section 4. O-21's contract-example copy is a phase 4 input in the findings and `matrix-c8j.md` but in neither the README nor the candidate. The candidate says five harness crashes were fixed "(C8c, C8d)"; the findings show thirteen fixed in C8c to C8k (O-6, O-12, O-18 to O-20, O-22 to O-29), with O-1 in C7e and the O-21 halt in C8j. Its "two further observations, accepted" (O-3, O-15) are two of the six it has just counted. O-1 below.
- **The count:** the 13:52 row and the board give "12 distinct phase 4 inputs". The records list 4 (README section 7) plus 6 (section 8) plus 6 engine-side, which is 16 entries; 12 is reached only under one reading (O-2).

## Observations (not counted as failures)

- **O-1. `candidate.md` section 4 is behind WP35** (the ACE's document, outside WP35's writes): the four `spec/` lags and O-21's example copy are missing, the crash count is five where it is thirteen, and "two further observations" double-counts. Fix, for the ACE: one sentence naming README section 7's four and O-21, and the count corrected, about 4 lines.
- **O-2. The phase 4 count is not reconstructible.** State it once in README section 7, with its members, after G-2.
- **O-3. The findings' trade covers O-2 to O-20 in its intro and Picks line.** O-21 to O-29's picks are all present, in their rows. Fix: one Picks line for O-21 to O-29 (fix 8, in C8f, C8f's round, C8i, C8k; O-21 (b) applied in C8j, the example a phase 4 input).
- **O-4. `c8g-game-call-bound.md` has one stale line and no before table.** Line 121 keeps "C8f's stamp bound (O-21) ... as an input check"; C8f added none, and the input check is C8j's span bound in the game. The review's move of the meter's leader from B (4.30, 53.3%) to F (4.25 against 4.05, 64.6%) is recorded only in the 14:37 and 14:46 rows. Fix: two lines.
- **O-5. `matrix-c8i.md` counts "4 pass" over three rows** (its first row holds two tests).
- **O-6. `coverage/README.md` line 14 gives the tests three pins;** default 7, the gates and this review run four (websockets 17.4).
- **O-7. Method, all recorded:** the overruns under R-11; PM-applied fixes after a review with no further look (`c55c23652`, 2 lines; `263f90618`, about 35 lines of the C8g review's own tested text; `fc81f99e0`, one line).
- **O-8. `worker.md` section 7's WK-2 to WK-4** (G-W1 (ii), G-W2, G-W3) were planned for C6 and never run. R-7 does not require proofs for page gaps. They belong with G-5's fix, as phase 4's proof plan.
- **O-9. The scope's status line still reads DRAFT**, with its decisions file "not yet written"; the approval is verified from its row.

## Open decisions (for the ACE)

- **G-1. The matrix stops at C8b.** Join C8c to C8k's fragments into `matrix.md` (C8e's xfail row superseded by C8f's), recount the totals there and in README section 1, and enter C8j's bad stamp as a row that differs, citing O-21 and its phase 4 input; add "stand-in" to `coverage/README.md`'s status list (line 38). About 40 lines. Options: accept as is / fix before acceptance / follow-up work package.
- **G-2. The summary stops at C8b, and C-B5.38 is not in D-6's list.** In `mitigations/README.md`: add C8g's and C8h's gaps, and O-21, to section 3 with their picks; add C-B5.38, quoted from `c8g-game-call-bound.md`, as section 4's item for his review, and C8h's optional C-B2.6 sentence as optional; replace item (7)'s "none"; add C8g's meter trade, C8h's phase 4 build and O-21's example copy to the phase 4 inputs; correct the header and section 10. About 50 lines. Options: accept as is / fix before acceptance / follow-up work package.
- **G-3. R-9's closed list is not recorded.** One decisions row naming the closed list (F-1 to F-15, L-4, L-5; the page gaps, with C8g's, C8h's and O-21) and no hand-over to WP36, and README section 9 citing it. About 5 lines. Options: accept as is / fix before acceptance / follow-up work package.
- **G-4. The records are behind.** Write `WP35-progress.md` (each unit, its commit, its review, its gate); add board rows for WP35's units and bring the handover past gate pm15-24; set INDEX line 62 to "delivered, for the ACE's acceptance" with a pointer to this report; append a correction row giving line 111's time from its commit (`d7caa1a40`, 11:56:41). About 80 lines of records. Options: accept as is / fix before acceptance / follow-up work package.
- **G-5. F-9's proof is neither run nor excused.** Either run WK-1 on C8's worker application (a unit of about 150 lines), or record in README line 29 and `worker.md` section 7 why it is not run: the pick is contract text (P-2, P-4) awaiting him, so the position half at the sending is not built on the harness. Mark WK-2 to WK-4 as phase 4's plan (O-8). The records route is about 6 lines. Options: accept as is / fix before acceptance / follow-up work package.
- **G-6. C8's two differences are not numbered findings.** Append them to `findings.md` as F-16 and F-17 in WP33's form, closed in C8b (about 15 lines), or record a call that a harness defect closed before its gate is not numbered. Options: accept as is / fix before acceptance / follow-up work package.
- **G-7. Observations O-1 to O-9, as one item:** accept these as is, or pick any to act on.

## Gap dispositions

These are proposals for the ACE. The ACE disposes.

| Gap | Proposed disposition | Reason or follow-up |
|---|---|---|
| G-1 the matrix | fix before acceptance | D-3's join is S's stated job; the rows exist in the fragments, so it is a copy and a count |
| G-2 the summary and C-B5.38 | fix before acceptance | R-8 puts every proposed text in D-6's list, and "Good" is his one page; C-B5.38 is the one change of meaning since C8b |
| G-3 R-9's row | fix before acceptance | R-9's stated check; one row |
| G-4 the records | fix before acceptance, by the PM | D-7 names the progress file, the board and the INDEX row |
| G-5 F-9's proof | fix before acceptance, by the records route | R-7 allows a stated reason; the reason exists (contract text awaiting him) but is not written |
| G-6 F-16 and F-17 | fix before acceptance, or a recorded call | Either closes R-4's letter; numbering is cheaper and matches the 02:37 rule |
| O-1 the candidate | proposed: the ACE's fix with G-2, or accept as is | The ACE's document; the facts are in WP35's records |
| O-2 to O-9 | proposed: fix O-2 to O-6 inside G-2's unit; accept O-7 to O-9 as is | A few lines each; O-7 to O-9 are recorded and change no result |

G-1 to G-6 and O-2 to O-6 fit one records unit, S3, of about 200 lines and no code, then a delta review of S3 alone.

## Recommendation

**Accept with fixes**: G-1 to G-6 fixed in one records unit (S3), delta-reviewed, before the acceptance row; O-1 to the ACE; O-7 to O-9 accepted as is. The deciding reasons:

1. The evidence holds. The coverage suite reruns at 143 passed with its pins, `check.sh --full` is green, CI is green on the reviewed head, and every clause id in the matrix and the later fragments exists in the contracts. Every game and every capability G1 names runs or has a stated reason, and the one altered line alone differs in each comparing suite.
2. The code is sound within the bound. Every observation O-1 to O-29 has a pick, every crash where a rejection belongs is fixed in a named unit under the 09:55 rule, and the property test over every decode path passes. No contract, `spec/`, test, script, glossary or lock file was changed by WP35, and no outward act was made.
3. The gaps are all in the summary and the records, which S was to bring to the last unit. The matrix and the summary stop at C8b. C-B5.38, the one proposed change of meaning since then, is not yet in the list he reads. R-9's closing row, the progress file, the board and the INDEX row are missing or stale. Each has its fix and its size above, and none needs a new node run.

Acceptance is the ACE's act, recorded in `WP35-decisions.md`. This report does not accept the work.
