# WP28 — Review report (the design's acceptance, D-6)

| | |
|---|---|
| **Scope of work** | `work-packages/WP28-scope-of-work.md` |
| **Scope approval verified** | `WP28-decisions.md`, Wed 30 Dec 2026, 20:20: the ACE approves the scope at `233e91e8` under the chief engineer's mandate (verbal approvals are quoted in the decisions file; there is no pull request for the scope) |
| **Work reviewed** | `dev` plus WP31-O5 and WP28-U17 at the shared gate head `42d6c3c5e` (this branch adds only the brief and this report). Prior closing review: `WP28-progress.md`, Thu 31 Dec 2026, 05:15, at `5a3709c0f` |
| **Supervisor (accepts)** | the ACE, for the chief engineer (mzargham accountable); the design acceptance is phase 3's gate |
| **Acceptance record** | the ACE's acceptance of the design in `WP28-decisions.md` |
| **Reviewer** | a fresh reviewer; built none of WP28, WP30, WP31, WP32 or the packet. Written Fri 1 Jan 2027, 00:08 (`TZ=America/New_York date`) |

No private source was opened. Only targeted tests were run (`tests/scripts` in full, and four other files named below). `scripts/check.sh` was not run; the shared gate runs it.

## How the prior review was used

The brief's span command, `git log --first-parent 5a3709c0f..HEAD -- notes/mission-3/design tests/scripts/trade_study_checks.py tests/scripts/test_trade_studies.py tests/scripts/test_trade_study_numbers.py tests/scripts/test_design_record.py`, returns 14 merges: WP28-U16, WP31-U1, U2, U5 with U7, U6b, WP30-U3c to U15, WP31-O5 and WP28-U17. Something WP28 owns changed, so nothing is taken on trust except where a narrower check below says so. Narrower facts, each run now:

- `git diff --stat 5a3709c0f HEAD -- tests/scripts/trade_study_checks.py tests/scripts/test_trade_studies.py tests/scripts/test_trade_study_numbers.py notes/mission-3/design/trade-studies` shows one file, `trade-studies/logs.md`, 1 line (WP31-O5's local-path fix). The studies, their numbers and their checks are as the closing review saw them.
- The contracts changed heavily after the closing review (all of WP30, WP31): `git log 47c866fd7..5a3709c0f -- notes/mission-2/architecture/contracts` is empty, and `47c866fd7..HEAD` changes 67 distinct invariant rows.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 thirteen studies | met | `ls notes/mission-3/design/trade-studies` lists 13 files; the form checks pass (below) |
| D-2 the index closed | met, with stale text (G-4, G-5) | `notes/mission-3/design/README.md`: 18 contracts, 13 studies, 34 findings rows, 18 sight rows, 8 physical choices, Q4's seam |
| D-3 Q4's seam | met | seven rows, each with a source; no row needs a pull (index, "Q4's seam") |
| D-4 the checks | met | `uv run --frozen pytest tests/scripts -q -rf --tb=short`: `1523 passed, 4 skipped in 327.68s` |
| D-5 the records | met for every study and finding; the acceptance row is not yet written | `WP28-decisions.md` 04:49 (a call for all thirteen), 04:54 (nine findings sorted), 07:57 to 08:32 (request 6's rulings) |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 coverage and index | met | see R-1 below |
| R-2 form and citation | met | `tests/scripts/test_trade_studies.py` green in the run above (headings, cited Versions); R-2 does not reach WP32's trade (section "R-18") |
| R-3 alternatives, upkeep, lighter choice | met (carried) | the studies' sources are unchanged since the closing review's re-reads of 05:15 (the one-line `logs.md` diff is a path). The physical-choice grep is redone below: every hit answered |
| R-4 placement, thin core | met | `git diff --stat 233e91e8 HEAD -- pyproject.toml uv.lock` is empty; `uv lock --check`: `Resolved 18 packages in 9ms`, exit 0; `uv run --frozen pytest tests/physical/test_phys_unit_import_graph.py -q`: `42 passed in 0.17s` |
| R-5 robustness | met (carried and rerun) | study files unchanged; `test_trade_study_numbers.py` is inside the 1523 passed and recomputes each study's sweeps and draws |
| R-6 method of the numbers | met (carried and rerun) | as R-5 |
| R-7 order and re-read | met as written; not met in intent for the later contract changes (G-1) | see R-7 below |
| R-8 Q4's seam | met | seven rows, counted by the check (`test_design_record.py` green) |
| R-9 items for his sight | met | see R-9 below |
| R-10 findings to him | met | see R-10 below |
| R-11 bounds and method | met | see R-11 below |

### R-1, rerun at the head

The check passed (`test_trade_studies.py`, `test_design_record.py`: `223 passed in 19.76s`, with the files of R-11). Read independently, by a script of this review (scratch, not committed) over the four contract files and the index's Contracts table:

```
C-B1 (16, '0.7')  C-B2 (8, '0.7')  C-B3 (18, '0.10')  C-B4 (8, '0.1')  C-B5 (37, '0.18')
C-K1 (8, '0.2')   C-K2 (10, '0.6') C-K3 (8, '0.3')    C-K4 (9, '0.5')   C-K5 (8, '0.3')
C-K6 (8, '0.3')   C-K7 (8, '0.4')  C-P1 (13, '0.7')   C-P2 (11, '0.8')  C-P3 (8, '0.6')
C-P4 (13, '0.8')  C-P5 (6, '0.2')  C-P6 (8, '0.1')     -> 18 index rows, 18 contracts
```

Each pair is (last invariant id, Version) from the index; the contract files give the same Version and the same last id with no gap in 1..n, for all eighteen. The scope text says "seventeen" contracts; C-K7 is the contract S7's finding called missing, so eighteen is correct and the count in R-1's text is stale (observation O-1). The fourteen research items each map to a study or to "out" with a reason (index, "The research items"). The physical-choice grep at the head, `grep -nE "phase 3's|physical choice" notes/mission-2/architecture/contracts/*.md`, returns nine lines; each is a row of the index's Physical choices table (eight rows, open point 9 `left` by the 04:54 row).

### R-7, against the contracts as they now stand

The re-read notes all read the contracts at `47c866fd7`. Invariant rows that changed after it: `git diff -U0 47c866fd7 HEAD -- notes/mission-2/architecture/contracts` changes C-B1.5, .15, .16; C-B2.5, .6; C-B3.1, .4, .8, .9, .10, .13, .14, .18; C-B5.3, .4, .5, .7, .9, .10, .14, .16, .22, .25 to .37; C-K2.3; C-K4.2 to .8; C-K5.4; C-K6.4; C-K7.1 to .8 (all new); C-P1.9, .13; C-P2.5, .11; C-P3.5, .6; C-P4.4, .7 to .13. Crossing them with each study's cited clauses (ranges expanded; script of this review) gives the table. "Rests on it" is my reading of the cited clause in the study's criteria, scores or recommendation; rescoring is not mine.

| Study | Cited clauses that changed since `47c866fd7` | Does a score or the recommendation rest on one |
|---|---|---|
| S1 world-model | C-P1.9 | The recommendation (own code, `GameDeclaration` and `Action`) stands on C-P1.9's three updates, which now add readings held apart and a declared fusion; rests on a changed clause, likely unmoved. C-P1.13 (new, S1 F1's ruling) is not cited |
| S2 rules | C-B5.7, .9, .16; C-K2.3; C-P1.9; C-P2.5 | C-P2.5 and C-K2.3 gained the several-guards refusal and the multi-kind condition rows; the three-valued answer S2's option A rests on is unchanged. C-P2.11 (new) is not cited. Likely unmoved; a read is due |
| S3 metrics | C-P3.5, .6; C-B5.5 | Yes. C-P3.5 now has a fourth rule form (weighting, coefficient, scale). S3's recommendation (M1 4.70 over M2 4.65) and its index cell ("the estimate and the three rules") were scored on three forms, and the margin is 0.05 |
| S4 roles | C-B5.9, .10, .26; C-K4.5 | C-B5.26 now scopes identity to actor and case (S4 F2's ruling, settled); C-B5.10 now says the estimate applies "each of the action's rules". The recommendation (the estimate not gated) stands on C-B5.10's first clause, unchanged |
| S5 ledger | C-B3.1, .4, .8, .9, .10, .13, .14; C-B5.5; C-K5.4; C-K6.4; C-P4.4 | Yes. C-B3.8 no longer says "the base keeps no head" (the engine writes each link from a head per chain; a chain of events with no case), C-B3.9 checks one chain, C-B3.4 covers fields "item (b) names for the version", C-B3.13 resends the entry as written. Scores A 4.35 against B 4.05 cite these as they read before |
| S6 playbooks | C-B5.3, .22 | C-B5.22 now defines a tool as an action in a case and a listing as a fetch costing a listing; the playbooks option scores cite the listing |
| S7 coupling-slot | C-B2.5, C-B5.9, C-K2.3, C-P2.5 | C-K7 now exists (S7's own finding, ruled 08:17); no study cites C-K7 (`grep -c C-K7` is 0 in all thirteen), so the recommendation is scored against a slot with no contract and C-K7.1 to .8 are unweighed. C-B2.5 now types a coupling's failures |
| S8 sensor | C-B1.5, C-K2.3, C-P1.9 | Yes. C-B1.5 now says a variable may have several sensors held apart, the reversal S8 F1 asked for; the scores and the "one sensor" test cite the old wording |
| S9 actuator | C-B5.9, .14, .16, .25, .26, .27 | Yes. Criterion 2's score reads "scoped to the case (C-B5.26)"; it is now actor and case, and the identity's span is bounded by C-P4.12. C-B5.27 makes the receipt a signal clearing at its own sequence step; C-B5.16 and C-B5.14 were reworded |
| S10 oracle | C-B2.5, .6; C-B5.10 | Yes. The index row and the study say the per-call deadline is "a proposal, not decided"; C-B2.6 now states the bound (custodian's, a game's shorter one, cannot be determined at the bound) |
| S11 logs | C-B3.8, .9, .10, .13, .14; C-B5.5 | The recommendation (one line of ASCII key=value, 480, to a sink) rests on C-B3.16, which did not change; the cited C-B3 clauses did |
| S12 mcp-cli-adapter | C-B5.3, .4, .5, .10, .22, .26 | Yes for C-B5.22 (a tool is an action in a case; each fetch a listing, with a coupled guard's answer kept by C-B5.4); the option D recommendation is an SDK behind one seam and may be unmoved |
| S13 image | C-B5.10, .16 | No; the study says none concerns the image. The adoption (CometBFT node beside the game) bears on it (G-2) |

The closing notes of all thirteen studies are present and dated `47c866fd7` (`grep -c "Re-read after WP27's acceptance"` is 13 in the re-read files). R-7's text asks for the re-read "after WP27's acceptance" and is met as written. WP30 and WP31 then changed clauses the studies cite (G-1).

### R-9

`grep -n "his sight" work-packages/*-decisions.md`: 16 hits (WP26: 6, WP27: 7, WP28: 3; none in WP29, WP30, WP31, WP32). Every one has a row in the index's "Items for his sight" (WP26 14:37, 14:38, 14:40, 17:38, 18:32, 19:02; WP27 14:59, 15:06, 20:09, 20:14, 23:37, 03:53, 04:34; WP28 20:20, 20:33, 01:59). The index adds WP27 02:44 and WP31 09:17, which say "sitting" and "explicit sight". Seen status: all marked seen or "not for him" except four marked `not yet` (lines 203, 209, 212, 214 of the index): WP26 19:02, WP27 02:44, WP28 20:20, WP28 01:59. These are the packet's section 5 four, and WP31-review G-3's four.

### R-10

The Findings table has 34 rows (S1 to S12 and V1, V2). Each has a Request cell and a Ruling cell. Nine are phase 4 inputs with a row (S1 F2, S2 F2 (c), S3 note, S4 F3, S6 F2, S9 F3, S9 F4, S10 F2, S10 F3, as the packet lists them); the rest are settled in WP30's or WP31's text with clauses, ruled with a time, fixed by a WP27 unit, a records fix, or ruled "no change" (S6 F1, 04:54). The decisions rows cited exist (`WP28-decisions.md` 04:49, 04:54, 05:42, 07:57, 08:17, 08:28, 08:32). No WP28-titled commit edited the contracts or `spec/` (`git log 233e91e8..HEAD -- notes/mission-2/architecture/contracts spec | grep WP28` returns only the merge of WP27-U10, a WP27 package). Request 6's fourteen findings were ruled or settled in WP30's text across sittings 3 to 8.

### R-11

- Blast radius since the closing review: the studies are untouched but for one path line; the writes are the packet (`notes/mission-3/design/whole-design-review.md`, WP28-U17, opened by the ACE's 23:49 row), the index, `test_design_record.py`, and other packages' work.
- Avoided words and renames: `uv run --frozen pytest tests/scripts/test_trade_studies.py tests/scripts/test_design_record.py tests/scripts/test_vocabulary_renames.py tests/scripts/test_no_local_paths.py -q`: `223 passed in 19.76s`.
- His verbatim words: the ten quoted strings of 30 Dec 14:17 to 14:40 in `MISSION-3-decisions.md`, searched as literals in every file of `notes/mission-3/design` outside `requests/`: 0 hits.
- No attribution: the suite's attribution checks are in the run above. No private source: each study's Sources were read at the closing review and are unchanged.
- `scripts/check.sh --full`: not run (the gate runs it). CI: `gh run list --branch dev --limit 3` shows success for `31eb3255e` (dev's tip, run 53090665517) and for the two before it. `origin/main` is 0 commits ahead of `origin/dev` (`git rev-list --count origin/dev..origin/main` is 0).

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-11 met | met, with G-1 on R-7's intent | sections above |
| The ACE's call recorded for each study and finding | met | 04:49 and 04:54 rows; every Findings row has its ruling |
| `check.sh --full` and CI on `dev` green | CI met; `--full` not run here, the gate's | `gh run list`: `completed success` at `31eb3255e` |

## Definition of done

Good enough is met (subject to G-1), but **no open item remains unresolved** is not met yet. Open items, each with where the packet puts it:

| Open item | Where the packet puts it |
|---|---|
| The engine's adoption, A1 (confirm CometBFT with ABCI++) | section 1, his |
| The round trip, A2 (his allowance to download and run a pinned release; a package before phase 4 or its first package, or not now) | section 1, his |
| When the contracts take W-1, A3 (proposed: (b), a small text package before the acceptance revising C-B5.37, C-B5.14, C-B5.35, C-B1.2) | section 1, his (R-15); section 6 |
| H1 EV-5 the anchor; H2 EV-8 the principal; H3 EV-22 the commitment; H4 non-negativity (C-B2.4, C-P3.3); H5 a `derive` raise after the write | section 3, his |
| The four rows to mark seen (WP26 19:02, WP28 20:20, WP27 02:44, WP28 01:59) | section 5; then the index edit |
| V1 to V11 shown for sight as revisable defaults (V11 proposed for this closing) | section 4 |
| L-1 to L-8, PC1 to PC4 (the round trip, request 7's executable form, the evidence-grade profile, the contracts' revision) | sections 1 and 2 |
| The index names the engine's study (V11); WP28's R-1 to R-11 rerun after his review; the ACE's acceptance row | section 6 |

Items the packet does not carry (G-1, G-3 to G-5 below): the re-read of the studies against WP30's and WP31's contract text; the index's stale cells; the `check.sh --full` at the final head after any A3 (b) package; a record of the packet's review (commits `8a04c67be` and `aa98aa77d` apply a review's and a delta review's fixes, but the board row still reads "in review" and no decisions row records the outcome).

## R-18 against the adoption

Mission R-18 asks that each new runtime dependency come from a recorded trade study naming the alternatives, its upkeep, and why a lighter tool or own code would not do.

- **What WP32 gives** (`notes/mission-3/research/reuse/recommendation.md`, sections 1 and 2; acceptance `WP32-decisions.md`, 20:39): four named options (CometBFT, Temporal, the eventsourcing library, build); upkeep (licence Apache-2.0, releases v0.40.1 and v0.38.27 of 5 Dec 2026, no user list read, no maintained Python binding so byoo keeps its own, "of unknown size"); and why own code would not do ("only option 1 carries" one sequence over every case with a pool and batches; "under the others that stays byoo's code"). That is R-18's three asked-for things, stated as a fit table with rows of "Met" and named gaps. So the design record meets R-18's substance for CometBFT through WP32's trade, on the condition the recommendation itself states: adoption after the round trip, and no code before the design's acceptance.
- **What it is not:** it is not in R-2's form (no weighted criteria, scores, robustness or seed), which WP28's R-2, R-5 and R-6 require of its thirteen and do not require of WP32's trade. Its "why not build" rests on one row (fit) while the running-cost and Python-reach rows favour build and are marked as gaps. The Python protobuf bindings, a library dependency of the new component, are not weighed apart from CometBFT.
- **What the index lacks** (the packet's V11): no row for the engine's trade among the thirteen studies, no recommendation, place or ACE's call for it (the place, L-8, is "proposed here; no record yet sets it"), and no mention of CometBFT (`grep -n CometBFT` over `design/README.md` and `trade-studies/` finds nothing). The index says the design is "thirteen studies of the parts" while the engine that sequences every case is adopted by another record. It also records no note that S5, S9, S12 and S13 (and the others of R-7's table) are to be re-read after the round trip.

## Outside the scope

- **Out-of-scope changes:** the packet `notes/mission-3/design/whole-design-review.md` (WP28-U17) is a new file beside the index, outside the blast radius's named paths; it is recorded by the ACE's 23:49 row, so not a defect. WP30's and WP31's merges edited the index and `tests/scripts/test_design_record.py` under their own scopes.
- **Non-goals touched:** none found. No base code, dependency, contract or `spec/` change by WP28; `pyproject.toml` and `uv.lock` unchanged since approval.

## Observations (not counted as failures)

- **O-1.** The scope's R-1 says seventeen contracts; the index, the checks and WP30's and WP31's reviews say eighteen (C-K7). The packet says eighteen.
- **O-2.** The index opens "five requests" and "twenty items" though eight batches stand; the Batches paragraph says batch 6 is "put to him in a third sitting (his next session...)", which was held on 31 Dec. Historic wording, not contradicted by a table.
- **O-3.** The packet's A3 (b) would edit C-B5.37, C-B5.14, C-B5.35 and C-B1.2 before acceptance; those are cited by S9 and S8 (C-B5.14, C-B1.2's write) so the re-read of G-1 should follow that package, not precede it.
- **O-4.** The index's Items-for-his-sight table is a grep of the phrase "his sight", so the packet's H1 to H5 and V1 to V11 (which come from WP30, WP31, WP32 rows and reviews) are in no index row. R-9 is met as worded; his review of the packet is where they are shown.
- **O-5.** The packet's review is evidenced by two fix commits only; the board row for WP28-U17 still reads "in review".

## Open decisions (for the supervisor)

- **G-1.** R-7's re-read is pinned at `47c866fd7`; WP30 and WP31 then changed the clauses S3 (C-P3.5's fourth form), S5 (C-B3.8, .9, .4, .13), S8 (C-B1.5), S9 (C-B5.26, .27), S10 (C-B2.6), S12 (C-B5.22) and others cite (table above). The recommendations are unrescored against them; S3's lead is 0.05. Options: accept as is (the packet names it) / fix before acceptance (one records unit: a closing note per study against the head, rescoring where a cell rests on a changed clause) / follow-up work package.
- **G-2.** The engine's trade is not in the index (V11), and the studies it bears on (S5, S9, S12, S13) stand unscored against it. Options: accept as is / fix before acceptance (add an index row naming WP32's trade as the engine's study, its place and the ACE's 20:39 call, and a re-read note for the four after the round trip) / follow-up.
- **G-3.** The four rows stand `not yet`. Options: accept as is (they are marked on his review of the packet) / fix before acceptance (mark them with the time, after he reads it) / follow-up. Not a defect; the order matters.
- **G-4.** Stale index cells against the current contracts: S10's row ("a per-call deadline is a proposal, not decided", against C-B2.6) and S3's ("the estimate and the three rules", against C-P3.5), and O-2's prose. Options: accept as is (the study's text governs, as the index says) / fix before acceptance (one-line edits, with G-1) / follow-up.
- **G-5.** The packet's review outcome is not recorded (O-5), and its A3 (b) package, if he takes it, changes the contracts before acceptance. Options: accept as is / fix before acceptance (record the review's outcome; after any A3 (b) text rerun this review) / follow-up.

## Gap dispositions

Proposed for the ACE. No disposition is recorded; the decision loop runs over these.

| Gap | Proposed disposition | Reason |
|---|---|---|
| G-1 | fix before acceptance, as one records unit after any A3 (b) package | The design's studies are accepted against text that is not the contracts' text; S3 is a near tie on a changed clause. Cheap, and it keeps "re-read before acceptance" true |
| G-2 | fix before acceptance (the index row only); the four re-reads wait for the round trip, named as such | R-18's substance is met through WP32; the index is the design record's single entry point and must name it |
| G-3 | accept as is now; mark after his review | Cannot be done before he has read the packet |
| G-4 | fix before acceptance, inside G-1's unit | One-line edits |
| G-5 | fix before acceptance: a decisions row for the packet's review; rerun this review after any text package | The rerun is the packet's own section 6 |

## Recommendation

**Do not recommend acceptance yet**, because the definition of done has open items that are his (A1, A2, A3, H1 to H5, and the packet's sight items), the index must then mark its four rows and name the engine's study, G-1 and G-4 leave the studies and the index behind the contracts WP30 and WP31 wrote, and this review must be rerun after any A3 (b) text package. What is met: R-1 to R-11 by their stated checks at the head (1523 tests pass, `uv lock --check` clean, 18 of 18 Versions and invariant ranges equal, 16 of 16 sight hits indexed, 34 of 34 findings ruled, CI green on `dev`), with R-7 met as written. Once his review is recorded and G-1 to G-5 are done, I expect no further defect.

Acceptance is the supervisor's act, recorded as named above. This report does not accept the work.
