# WP22 progress (PM10)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Wed 30 Dec 2026, 00:32: WP22 delivered to the ACE for acceptance

- **On dev at `f8198613`:** U0 to U6, the fix units F (`1c72b7b3`), G (`d4cff7eb`) and H (`fcd375f7`), and the package check (`WP22-package-check.md`, `briefs/wp22-pc-driver.txt`, refreshed at the final head with its `check.sh --full` output). Each unit had a fresh review and a gate; `ci/` branches and dev CI green (the run of the last records commit was queued at writing).
- **The two whole-package reviews:** quotations raw-read, 53 of 53 verbatim; R-1 to R-12 and vocabulary PASS WITH FIXES, all 13 items and the ACE's extra rulings fixed by F, G and H (licences, upkeep dates, one date for each release, couplings contract, vocabulary, the check's three holes). Reviews of F, G and H each found one or two further items, fixed in their rounds.
- **Discoveries (for the ACE to place):** 15 in the index: contract faults F1 to F6, changed reuse decisions none, new questions Q1 to Q9 (`WP22-discoveries.md`).
- **Known limits (the ACE's deferral to the chief engineer):** nine guard functions of the form check have untested branches (`table_in`, `ml_problems`, `exists`, `placement_problems`, `searched_lists`, `faults_problems`, `cited_paths`, `blank`, `fault_ids`) and the Link rule's path alternative is loose; the form check checks form and the review reads content (D-5).
- **For the ACE's eye, flagged in the package check:** 24 upkeep cells hold no date (14 standards or papers, 10 documentation pages whose page shows none): whether that meets R-4 for the 10 pages is the ACE's call; no entry says 'None found', so that path of D-5 is shown by planted cases only; the units' own red-before-green runs cannot be reproduced from the final state, so R-11 reproduces red by disabling 28 guards.
- **Rework / blockers / deferrals:** no blocker. Rework: every unit had at least one fix round; the quotation problem (a sampled third not on its pages) led to U6 and the raw-read review.

## Tue 29 Dec 2026, 23:55: F and G merged; H started; the package check waits for the final head

- **Merged to dev:** G (`d4cff7eb`): the form check closes three holes (a Link cell must hold a URL or a path; an Inventory must hold a backticked path or a quoted disposition; a Receipts table needs a data row); 199 tests; tiny review PASS WITH FIXES (a gap alternative that was itself a hole, removed), planted cases red then green. F (`1c72b7b3`): the prose fixes of the whole-package reviews (the five PyPI facts from the JSON API, the CDS Hooks licence, the SPDX ids and upkeep dates, one date for each scikit-learn release, the R-5, R-6, R-7, R-8 and R-10 items); delta review PASS WITH FIXES (one date), fixed. Gates and `ci/` branches green.
- **Started:** WP22-H (`briefs/wp22-h-brief.txt`), the ACE's small unit: no licence 'not read' (33 cells: LICENSE file or registry, else NOASSERTION with where it looked), the CDS Hooks upkeep date, and the couplings Contract field opening with 'the specification has no contract for the couplings slot'. Then a tiny review that spot-reads raw, and its gate.
- **Package check:** written at `e3299e0e` (`WP22-PC`, not merged); to be refreshed to the final head after H merges (`wp22-pc-driver.txt` holds the refresh script), with the known limits (the nine guard functions and the loose Link rule), then the hand-over.
- **Discoveries:** 15 (unchanged).
- **Rework / blockers / deferrals:** the form check's untested guard branches are a known limit (the ACE reports it to the chief engineer as a deferral).

## Tue 29 Dec 2026, 23:15: the whole-package reviews are in; fix round WP22-F started

- **Quotations review (raw read, dev `8384330d`):** 53 of 53 rows verbatim; none unverified. One non-quotation defect: the CDS Hooks licence cell omits the page's CC BY 4.0.
- **R-1 to R-12 and vocabulary review:** PASS WITH FIXES, no blocking defect. `spec/` untouched over the package, no attribution, 182 tests, ruff clean. Thirteen low items: R-4 (immudb and FMI licences not SPDX; eight software rows without an upkeep date; two unreconciled dates), R-6 (sensor Inventory omits `faults.py`), R-7 (a missing section citation), R-8 (Q2, Q4, Q5 named in no entry), R-5 (the logs' `core` entry names candidates in a parenthetical), R-10 (assessment, outcome and agent misused at about eight places). It also ran 100 mutations of the check: 75 killed; survivors are guards with no planted case, and three holes a real entry could use (a Candidates row of dashes, an Inventory of 'reuse. confirmed.', a header-only Receipts table). Sent to the ACE for a call (options a, b, c; I recommend b: close the three holes, list the other survivors as a known limit).
- **Started:** WP22-F (`briefs/wp22-f-brief.txt`), one prose fix round in `../byoo-wt/WP22-F`: the 13 items, the ACE's PyPI ruling (JSON API or the repository; 'not confirmed (read <date>)'), the CDS Hooks licence and the two wording notes. After it merges the package check is refreshed to the final head, then the hand-over.
- **Discoveries:** 15 (unchanged).
- **Rework / blockers / deferrals:** the guard holes await the ACE's call.

## Tue 29 Dec 2026, 23:06: U6 merged; the package check started

- **Merged to dev:** U6 (`e3299e0e`): every row of the Quotations list fetched and kept only where its words are on the page: 53 rows now (51 verbatim, 2 repointed), eight paraphrased and removed, the Python `ast` licence corrected from the page's footer (PSF-2.0; examples 0BSD), the negatives about the five cut pages limited to 'in the part read (the first 100,000 characters)'. Tiny fresh review PASS WITH FIXES (it raw-read all 54 rows: 53 verbatim, the py_trees tagline unreadable raw, so now a paraphrase); one fix round read by the PM; `check.sh --full` green in the gate, `ci/WP22-U6` green.
- **Started:** WP22-PC, the package check (R-1 to R-12 with evidence), in `../byoo-wt/WP22-PC`; brief `briefs/wp22-pc-brief.txt`. Then the whole-package review, bounded to R-1 to R-12, which reads every quotation raw against its page.
- **Discoveries:** 15 in the index (F1 to F6, Q1 to Q9, no changed dispositions); none new in U6.
- **Rework / blockers / deferrals:** none.

## Tue 29 Dec 2026, 22:36: U5 merged; U6 started

- **Merged to dev:** U5 (`8713ba20`): the index's contract-faults table (F1 to F6), 'None changed.' for the dispositions, the new-questions table (Q1 to Q9) and the Quotations list, the check's binding of them (181 then 182 tests), the area files' Contract faults fields and the vocabulary review. Fresh review PASS WITH FIXES (six of 17 sampled quotations not on their pages, one check guard unplanted, four 'outcomes', one sentence); one fix round and a delta review PASS; `check.sh --full` and CI green. The test diff was about 457 lines, within the guide (the ACE, 22:0x).
- **Started:** U6, a researcher who fetches the page of every Quotations row and keeps a quotation only if its words are on it (the ACE's call: six of 17 sampled failed, so the check is systemic to U1 to U4). Then its tiny review and gate, the package check, and the whole-package review, which still checks every quotation.
- **Discoveries:** 15 in the index (F1 to F6, Q1 to Q9, no changed dispositions).
- **Rework / blockers / deferrals:** none.

## Tue 29 Dec 2026, 21:53: U0b and U4 merged; U5 started

- **Merged to dev:** U0b (`3095e45d`: the form check's guards for an empty field body, a candidate-less table and an empty Receipts part; comments, tags and entities count as empty; its list frozen by the ACE) and U4 (`49b5abda`: metrics, ledger, playbooks, couplings; one fix round). Gates green, `ci/` branches green. All fourteen entries are on dev.
- **Started:** U5 (the index's three discovery tables and the quotations list, the form check's binding of them, the vocabulary review) in `../byoo-wt/WP22-U5`.
- **Discoveries:** 15 (faults 6, changed reuse 0, questions 9), checked by the units' reviews; `WP22-discoveries.md`.
- **Next:** U5's fresh review and gate; the package check (R-1 to R-12 with evidence); the whole-package review, bounded to R-1 to R-12, which checks every quotation against its page (the ACE's call); the hand-over to the ACE.
- **Rework / blockers / deferrals:** none.

## Tue 29 Dec 2026, 21:18: U1, U2 and U3 merged; U4 and U0b started

- **Merged to dev:** U1 (`00059b9a`), U2 (`f535e85a`; its gate re-run once after dev moved), U3 (`c7895ddf`). Each had a fresh review (U1 and U3 PASS WITH FIXES, U2 PASS), one small fix round read by the PM (14, 11 and 16 lines), `check.sh --full` green in the gate and CI green on the unit branch. The keep-both conflict in the test file at the second and third gates was resolved in the gate.
- **Started:** U4 (metrics, ledger, playbooks, couplings, appended to `slots.md`) and U0b (the two form-check guards the ACE asked for), each in its own worktree from dev.
- **Discoveries so far:** 10 (faults 5, changed reuse 0, questions 5), in `WP22-discoveries.md`.
- **Rework / blockers / deferrals:** none. The review's optional note that the check does not guard an empty Takes or Departs body, or a candidate-less table, is U0b.

## Tue 29 Dec 2026, 20:31: PM11 has the reins; U1, U2 and U3 started

- **Started:** U1 (slots: world model, rules, roles), U2 (hookups) and U3 (gaps), three Sonnet researchers in `../byoo-wt/WP22-U1` to `U3`, cut from dev `27d18de1`; load 4.8 at dispatch. Briefs as pushed, with the ACE's 20:16 discoveries rule added to `briefs/wp22-area-common.txt` (`27d18de1`): each unit reports its discoveries as rows (kind, name, date, item, evidence, proposed home) with counts; the PM keeps them in `WP22-discoveries.md` and U5 writes the index's three tables from it.
- **Discoveries so far:** 0 (faults 0, changed reuse 0, new questions 0).
- **Rework / blockers / deferrals:** none.

## Tue 29 Dec 2026, 20:29: U0 merged; PM10 hands over to PM11

- **Merged to dev:** U0 (the record's index and its form check) as `e9da2a24`, with dev merged into the gate after the ACE's 20:16 row (`444648db`); `check.sh --full` green in the gate twice (3,091 passed, 4 skipped, 6 xfailed), `ci/WP22-U0` green on `33d95323`. Fresh review of the first build: PASS WITH FIXES (three required, four mutation survivors); delta review of the first fix round: PASS WITH FIXES (two points); the second round (6 lines) read by the PM. The ACE accepted the size (about 680 non-blank lines) and the 80-line fix round.
- **Index state:** the Items, Overlaps, section-6 account, machine-learning section and Sources sections are written and checked; the Contract faults and Inventory dispositions sections hold a line for the last unit, which now also writes the third table the ACE's 20:16 row asks for (new questions no item answers), each row dated and named, with a proposed home.
- **Cleaned:** gate and U0 worktrees, `gate-WP22-U0`, `WP22-U0` and `ci/WP22-U0` removed.
- **Next (PM11):** U1 (world model, rules, roles), U2 (hookups) and U3 (gaps), briefs pushed (`briefs/wp22-u1-brief.txt` to `wp22-u3-brief.txt`, with `wp22-area-common.txt`); then U4 (metrics, ledger, playbooks, couplings), U5.
- **Rework / blockers / deferrals:** none.

## Tue 29 Dec 2026, 19:21: scope approved; U0 started

- **Approved** by the ACE at 19:19 as pushed at `db90e192`, with its five defaults and D-5 (`WP22-decisions.md`). Three conditions: public sources only and no private source named, even as not opened; no download without the ACE; a contract fault is listed and never fixed in `spec/`; the WP20 and WP21 method.
- **Started:** U0 (the index and the form check), a Sonnet builder in `../byoo-wt/WP22-U0`. Common brief `briefs/wp22-brief-common.txt` holds the form of an entry and the conditions; U1 (slots), U2 (hookups) and U3 (gaps) own disjoint files and follow U0's merge; U4 and U5 as in the scope.
- **Correction:** the scope-agent brief, pushed with the draft at `db90e192`, named a private repository in one sentence; the next commit takes it out. The name stays in that one commit of history (no amend in the shared checkout); the ACE is told.
- **Rework / blockers / deferrals:** none.
