# WP13: review report (the architecture, mission D-2)

| | |
|---|---|
| **Scope of work** | `work-packages/WP13-scope-of-work.md` |
| **Scope approval verified** | `work-packages/WP13-decisions.md`, Sat 26 Dec 2026, 02:44: OD1 resolved (a) by the chief engineer, and the scope approved by the ACE under his mandate "as merged into dev, with OD1's answer folded in", with the nine Agent's defaults as one item. Merged into dev as 7163dbed (`mzargham`, 02:44:03). `git log` on the scope file shows its last change is f4deaafe (02:44:03, "OD1 resolved (a)"), inside that merge; the file is unchanged from 7163dbed to HEAD (`git diff --name-only 7163dbed..3d7f3b11` lists no scope file). |
| **Work reviewed** | `notes/mission-2/architecture/` on `dev` at 3d7f3b11, from 7163dbed. Unit merges: U1 32388610, U2 74ae7d4a, U3 623e9cfc, U4 469f2ac9, U5 d633548b, WP13-TIDY 1319aaf9, U6 b82346ea; final merge 3d7f3b11 |
| **Reviewer** | A fresh acceptance reviewer, read-only, Sat 26 Dec 2026, 04:12 (New York) |
| **Supervisor (accepts)** | `mzargham`; under his mandate the ACE accepts |
| **Acceptance record** | The ACE's acceptance, quoted with its time in `work-packages/WP13-decisions.md` |

Nothing was repaired during the review. The test suite was not re-run by the reviewer (the gate logs below are cited). Reference clones were read by absolute path only (`gds-core`: five files named in the gds-core study confirmed present). `dsg-ant-private`: none opened.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 `functional.md` | met | 223 lines at the path. F-B1 to F-B40, F-C1 to F-C17, F-I1 to F-I10, each with a trace; trace tables to mission R-1 to R-17, G1 to G9 and directions 55 to 57 (section 6) |
| D-2 `logical.md` | met | 319 lines at the path. LB1 to LB13, OB1 to OB6, LR-1 to LR-7; the 20-row core-boundary table (3.1); the re-decisions of G-4 to G-7 (section 4); the core boundary (5) |
| D-3 `trade-studies/` | met | Seven records, one per named study: `blocks-and-metrics`, `domain-interface`, `oracles`, `gds-core`, `logging-form`, `mcp-image`, `role-policy-authority` (75 to 106 lines each; the scope's "about 60 to 120") |
| D-4 `coupling-analysis.md` and the pointer | met | 211 lines at the path; line 2 of `coupling-hypothesis.md` is the one-line pointer (`git diff --stat`: +1 line, no other change to the hypothesis) |
| D-5 `mvp-cut.md` | met | 125 lines at the path; three parts, each with options, costs, what each leaves out; the proposed cut set apart under its own heading |
| D-6 `README.md` and `terms.md` | met | README (81 lines): the index with 13 clause rows, the recommendations, 21 open points handed to WP14. `terms.md` (160 lines): Mission 2's terms as Markdown tables; `glossary.yaml` untouched |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 | met | My own table, one row per clause of `MISSION-2.md`'s D-2 row (line 128): 1 functional (base, class, instance; must do and refuse); 2 logical (parts, blocks, relations, three levels); 3 blocks and metric vector; 4 domain interface across four representations; 5 oracles; 6 logging policy's form; 7 `gds-core`; 8 MCP and image packaging; 9 role policy against RBAC standards; 10 identity and role authority interface; 11 coupling, class level (which parts meet, the policy joining each pair); 12 coupling, instance level (what each binds outside); 13 order of the checks at action time. That is 13 clauses; README's table has 13 rows with the same clauses. Each README pointer resolves to a heading that exists (functional 1 to 3 and 6; logical 1.1 to 1.4, 3, 5; coupling-analysis 1, 2, 3, 4; each study's headings; role-policy-authority's "The NIST core model and byoo's terms") |
| R-2 | met | A search of `functional.md` and `logical.md` for library, format and engine names finds only the mission's own (MCP, MCP SDK, the four OD-2 representations, the container image), `rdflib`, `pyshacl`, PyMongo and `dnspython` named as the M3 baseline and RS2's findings (logical 5.1), and "standard library" quoting the mission's default store. No library or format is required except by a study that says why |
| R-3 | met | Trace tables: `functional.md` 6.1 (R-1 to R-17, each served or stated not to bear: R-13 and R-15), 6.2 (G1 to G9), 6.3 (directions); `logical.md` 6.1 (R-1 to R-17; R-10, R-13, R-15 stated not to bear or bearing only in part), 6.2, 6.3 |
| R-4 | met | Recount of the audit's block rows: `grep` of `concept-audit.md` for verdict `**block**` gives 20 rows (CN-04, 11, 13, 14, 15, 18, 19, 22, 23, 30, 34, 42, 43, 46a, 57, 58, 62, 65, 67, 68); `logical.md` 3.1 has exactly those 20 rows, each with place and need or reason outside; its count line (13 core, of which 7 folded and 1 minimal; 7 outside: CN-18, 19, 23, 34, 58, 62, 65) matches my tally of the table. The audit's own summary (18 kept, 20 block, 35 moved out, 10 removed, 83 rows) matches section 3.3. Carried rows: G-4 (CN-21, 28, 41, 51, 60) in 4.1; G-5 (CN-75, 40, 74, with 41 and 60) in 4.2; G-6 (CN-65, 67, 68, 66, 34, 58) in 4.3 and 3.4; G-7's table in 4.4. Each has a verdict and reason. The row-by-row line split (3,066 outside, 3,324 core) sums to the audit's 6,390; the per-row figures were not recomputed |
| R-5 | met | L1: F-B16, F-C8 and `coupling-analysis.md` section 5. L2: LR-1 to LR-3 and F-B5. L3: F-B23, LR-4. L4: F-B25, F-B18 and `functional.md` section 4. L5: F-B11, LR-5 and the blocks study (A1). Each is cited to `catalogue/summary.md`, "Lessons for WP13" (the heading exists at line 115) |
| R-6 | met, with observation G-3 | Heading check over `trade-studies/`: all seven have Question, Sources, Alternatives, Criteria and weights, Scores, Robustness, Recommendation, and Losing options and what would reopen them. Each has at least two real alternatives including reuse as is (scikit-learn, tradespace, CloudEvents, OpenTelemetry, the MCP SDK lines, pycasbin, `gds-core` adopted as is, the first mission's seam) and a build option. I recomputed every weighted total by hand: all agree (blocks A 4.60/4.05/3.00/2.45, B 4.85/3.10/2.05; domain 4.50/2.40/2.60/1.85 and grain 2.90/4.30/3.50; oracles 4.50/3.55/2.15/2.50/3.30; gds-core 2.15/4.15/3.75; logging 3.85/3.45/3.40/3.95; MCP 4.10/4.25/2.35/3.45 and P1 4.55, P2 2.55, P3 4.15; role 4.80/4.20/3.70/2.50); weights sum to 1 in each. Citations followed (at least three per study): blocks: catalogue summary (19 outlines, one nests: `ai-evaluation`; six of the ten outlines with a vector have one loss, four have two: confirmed), RS3 findings 2, 3, 9, 10, RS6 finding 10. Domain: RS2 findings 4, 6, 9, 10, 11, 12 and RS1 findings 4, 5, 14, 15, 17, all say what is cited. Oracles: RS3 findings 5, 7, 8, RS6 finding 4. gds-core: the five clone files named exist; RS3 finding 10. Logging: RS4 findings 2, 3, 4, 9, 10, 11, 12 (and external RFC 6962 and CloudEvents as RS4 lists them). MCP and image: RS5 findings 2, 3, 5 to 10. Role: RS7 findings 1, 2, 7, 8, 10, RS5 finding 6. Each study names the D-1 records the scope ties to it |
| R-7 | met | `coupling-analysis.md`: section 1 tests every claim of the hypothesis (CA-1 to CA-30: 25 kept, 5 changed: CA-4, 5, 9, 17, 28; none dropped; I counted five). The matrix (2.1): the header row is exactly the one its test-reading rule names; 10 rows in the stated order (pairs 1-2, 1-3, 1-4, 1-5, 2-3, 2-4, 2-5, 3-4, 3-5, 4-5); six meet, four do not; four test checks are given against the code. Instance bindings: section 3. Order: section 4 (identify; the two checks independent, in any order or parallel; the estimate as the state check's second stage; decide; land; log), with a table of what each check reads and never reads and a stub-based test for mission R-16. The hypothesis's four open questions are answered in section 6 with WP14 named as home for the residue |
| R-8 | met | `mcp-image.md`, Question: "the core does not need the MCP SDK", with the reason and the mission R-12 allowance quoted. `role-policy-authority.md`: a table traces users, roles, operations, objects, permissions, user and permission assignment and sessions to byoo's terms, citing NIST's core model via RS7 findings 1 and 2 |
| R-9 | met | `grep` of the architecture folder for `byoo_surface`, `byoo-surface`, `byoo surface`: no hits. "The first mission's surface" is the form used. Direction 56 and 57 are applied as tests (F-B40; logical 3 and 5.1; each audit verdict re-judged, section 4) |
| R-10 | met | `mvp-cut.md`: three parts (fit check A/B/C; representations A to D; log store A/B/C); for each: options, units (estimates, with the basis and the rate assumed), core lines and dependencies, requirements and goals affected, what each leaves out; "The cut WP13 proposes" is a separate heading with reasons and "what the proposal gives up". The misfit counts check: 24 on the 16 systems and 18 on the 3 pairings, 42 in all, from `catalogue/summary.md`'s misfit column |
| R-11 | met | `git diff --name-only 7163dbed..3d7f3b11` outside `notes/mission-2/architecture/`: only `work-packages/` files (INDEX, WP13-decisions, board, driver-log, 14 briefs), the PM's and the ACE's record commits (e4688db7, 292292e9, 3679f20e, f1f38088, 99908758, 46aa16cc, 5d8062a8, 81b637cb, 2ffd591c). For each of the seven unit merges, `git diff --name-only <merge>^1 <merge>` outside the architecture folder is empty. U3's writer ran read-only commands inside the `gds-core` clone; recorded by the ACE (02:57), nothing written, briefs tightened. `dsg-ant-private`: no reference in the architecture folder; "none opened" is not checkable beyond the unit reports on the PM's board, which I did not find individually in the repository |

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-11 met | met | The table above; R-6 with observation G-3 |
| D-1 to D-6 complete (D-5 a proposal) | met | The deliverables table |
| Each unit reviewed fresh and its findings fixed forward | met | `board.md` (WP13 section): U1 PASS after one fix round; U2 FAIL then PASS; U3, U4, U5, U6 one fix round each; TIDY FAIL then PASS; no unit in a third round. Fix commits are in the history (67f15664, 00e0bda5, 8b4f3eb8 and a8e1bc78, 94245041, 6150cbb0, 6ade4a85, b12d97af) |
| `scripts/check.sh` green on the merged records | met, with the ACE's call noted | gate68 (head 469f2ac9): macOS `check.sh` fast tier, log `/private/tmp/claude-501/s/089623000414/scratchpad/gate68-check.log`: "27373 passed, 174 skipped", ruff "All checks passed!", "check passed", rc=0; Linux CI run 51918935811 on `ci/gate68` at 469f2ac9: completed, success. gate69 (head b82346ea): by the ACE's recorded call (WP13-decisions.md, 03:22) it rests on gate68's fast tier, plus `ruff format --check .` and `tests/architecture` with `tests/close` (38 passed, as recorded, not re-run by me); Linux CI run 51921123477 on `ci/gate69` at b82346ea: completed, success. The ACE's recorded check that nothing under `tests/` or `scripts/` reads `notes/` was not repeated. The U5, TIDY and U6 content therefore had no macOS fast tier of its own |
| Linux CI green on `dev` | **not yet checkable** | `gh run view 51926172059` (dev, push, head 3d7f3b11) at 04:12 (New York): status "pending", conclusion empty. The previous dev run, 51921318989 on 2ffd591c, was "in_progress", and 51921199633 on 81b637cb was cancelled; the last completed dev run is 51920100372 on 5d8062a8 (success). No conclusion on the head under review exists yet |

## Outside the scope

- **Out-of-scope changes:** none in the units. The non-architecture changes are record commits listed under R-11 (board, briefs, decisions, INDEX, driver-log), which the scope assigns to the PM and the ACE.
- **Non-goals touched:** none. `git diff --stat 7163dbed..3d7f3b11` over `src`, `packages`, `tests`, `docs`, `scripts`, `pyproject.toml`, `uv.lock`, `glossary.yaml`, `MISSION-2.md` and `notes/mission-2/research/` is empty. The coupling hypothesis changed by the one pointer line only. No new research (gaps are reported as gaps). The cut is a proposal (OD1 (a)). `dsg-ant-private` was not opened (see R-11 on its evidence).
- **Carried rows and Lessons:** G-4 to G-7 and L1 to L5 each held (R-4, R-5).

## Observations (not counted as failures)

- The scope's defaults 1 to 9 were followed (paths, six units plus TIDY, `terms.md` as tables, hypothesis kept with a pointer, units in parallel after U1).
- Unit sizes were within the scope's guide: the longest (`logical.md`, 319 lines) is under 600.
- `mvp-cut.md`'s unit figures are estimates with their basis given; no record counts a unit, as it says.
- Findings 1 to 4 of `coupling-analysis.md` section 7 were closed by WP13-TIDY (the hypothesis's F-B6 point, LB6, LB8).
- The scope file's status line still reads DRAFT and its approval record "to be recorded by the ACE"; `INDEX.md` carries the status and the record is in `WP13-decisions.md`. Nothing for the reader of D-2 turns on it.

## Open decisions (for the supervisor)

- **G-1.** The studies' recommendations are not yet logged as ACE calls. Agent's default 3 says each study ends in a recommendation logged as an ACE call in `WP13-decisions.md`, held to M5; `README.md` "Status" says they "are logged as ACE calls and held to M5". `WP13-decisions.md` has five rows (OD1 and scope approval, the clone-rule break, robustness, gate67, gate69) and none for the seven studies or the three problem-level items README names (MCP SDK allowance unused; a verified identity mapping to no role read as "not permitted to the role"; no canonical byte form for hashing). Options: log the calls with the acceptance (ACE) / fix README's wording to "to be logged" / follow-up.
- **G-2.** Stale status and pointer text, the kind a reader of D-2 alone would trip on. (a) `functional.md`, `logical.md`, `coupling-analysis.md`, `mvp-cut.md` and `terms.md` each carry "Awaits its fresh review" (or "awaits its fresh review") in their Status rows, though each unit passed review. (b) `logical.md` 3.2 (MCP server row) and LR-5 refer to the U3 and U4 studies as "forthcoming". (c) `logical.md` section 7 lists as open five questions that the studies and the coupling analysis have since answered (nesting, MCP SDK, logging form, domain interface, order of checks); README's index of open points does not repeat them, so the two disagree. (d) `trade-studies/gds-core.md` says its lead is "the narrowest in the four studies"; there are seven. Options: accept as is / fix before acceptance (a one-commit tidy of those lines) / follow-up.
- **G-3.** The robustness sections do not all meet the ACE's 02:59 bound in the same form. The bound asks for the method stated so a reader can rerun it and, for each criterion, the flip point or that none exists. `mcp-image.md` and `logging-form.md` state seeds and draw counts but not the single-weight sweep method, and name flip points for some criteria only (mcp-image: M2, M6, M7 and the packaging weights; logging-form: L1, L3, L4, L5, L6; not M1, M3, M4, M5, or L2, L7, by name). The other five studies state the method and cover each criterion or say none flips. No recommendation changes under any check stated, and the two close calls (logging A against D; MCP SDK 1.x against 2.x) are labelled close. Options: accept as is / fix before acceptance / follow-up.
- **G-4.** Gate evidence on the final head. The macOS fast tier ran at 469f2ac9 only; U5, TIDY and U6 rest on it by the ACE's recorded call, and the dev run on 3d7f3b11 (51926172059) has no conclusion yet. Options: accept as is once 51926172059 completes with success (the ACE reads it before recording acceptance) / fix before acceptance if it fails or is cancelled / follow-up.

## Gaps re-checked (Sat 26 Dec 2026, after WP13-TIDY2)

Re-read in the gate70 tree (`/Users/z/Documents/GitHub/byoo-wt/gate-trees/gate70`, WP13-TIDY2 head 33e46117, merge 166f4e80 on dev 3d7f3b11); G-1 read with `git show 597ebc86`. Records only; nothing repaired by me.

| Gap | State | Evidence |
|---|---|---|
| G-1 | resolved | 597ebc86 adds three rows to `WP13-decisions.md` (Sat 26 Dec 2026, 04:10): the units merged into dev at 3d7f3b11 with the gates; the seven trade-study recommendations logged as ACE calls held to M5; the units' problem-level items (identity mapping to no role; canonical byte form for hashing; the MCP SDK allowance). Not yet pushed, read locally |
| G-2 | resolved | `grep -i "awaits\|forthcoming"` over the architecture folder in gate70: no hits. `logical.md` section 7 now marks nesting, the MCP SDK, the logging form, the order of checks as answered, with the study or section named, and leaves open only the shared runner (stated honestly as untreated), case position, the judge, deviation expiry and the cut. `gds-core.md` now reads "narrowest lead among U3's four studies", naming them. Diff 3d7f3b11..HEAD touches 8 files, all under `notes/mission-2/architecture/` |
| G-3 | resolved | `mcp-image.md` and `logging-form.md` Robustness now state the method (single-weight sweep, other weights rescaled, totals recomputed) and give a flip-point table covering every criterion (M1 to M7, P-a to P-d; L1 to L7), with "none in 0 to 100" where none exists. I recomputed logging-form's L4 flip point by an exact bisection of D against A: 10.526, matching "below 10.53". The other flip points were not recomputed by me (the fresh reviewer's recomputation is the coordinator's report) |
| G-4 | still open | Dev run 51926172059 (3d7f3b11): status pending, no conclusion. Gate70 Linux run 51927305822: in_progress. The tidy's macOS tier was not run; the 38 record tests and ruff are reported by the coordinator, not re-run by me |

## Gap dispositions

Proposed by the reviewer only; the dispositions are the ACE's, recorded in `WP13-decisions.md`.

| Gap | Proposed disposition | Reason or follow-up |
|---|---|---|
| G-1 | fix before acceptance (the ACE's own act) | The ACE logs the seven recommendations and three problem-level items as calls held to M5, in the acceptance entry or beside it; or README's sentence is reworded. It touches no requirement; no rerun of the review needed |
| G-2 | fix before acceptance (one small tidy commit), with a delta check of the touched lines only | The text is wrong in a way a reader will see, and the fix is a few lines in records the package owns. The rest of the review does not depend on these lines |
| G-3 | accept as is | R-6 asks for a robustness check, and the ACE's bound is met in method and flip points for the cases that decide; no ranking changes; the close calls are declared as close |
| G-4 | accept as is, on a green dev run | The ACE's 03:22 call covers the macOS tier; the diff after gate68 is records under `notes/`. If 51926172059 does not end in success, treat as fix before acceptance |

## Recommendation

Recommend acceptance with the listed gaps noted, once the ACE has read the conclusion of dev run 51926172059 (G-4) and merged WP13-TIDY2 (gate70, run 51927305822 still running) so that the fixes for G-2 and G-3 are on dev. G-1, G-2 and G-3 are resolved on re-check; all eleven requirements pass their stated checks, the six deliverables exist, the units touched only `notes/mission-2/architecture/`, and gate68 and Linux CI on gate68 and gate69 are green. What is open is CI conclusions only.

Acceptance is the ACE's act, recorded in `work-packages/WP13-decisions.md`. This report does not accept the work.
