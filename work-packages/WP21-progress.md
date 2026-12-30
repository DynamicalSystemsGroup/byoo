# WP21 progress (PM10)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Tue 29 Dec 2026, 17:24: the package's reviews and their fixes merged; the package check refreshed; WP21 goes to the ACE

- **Merged to dev (each through the gate worktree, `check.sh --full` green there, `ci/<unit>` and dev CI green):** `bdc093bc` (R7, prose only: five sentences of the record the R-7 vocabulary review found stale; that review found no retired sense in the record's own voice) and `fb5dceab` (R8: the whole-package review's record fixes: four labels that cited the package's own ids put in words; the first release's 32 pages split into 17 minimum and 15 additions, each addition's reason stated or marked as the record's call; a reading-order table of each audience's first-release pages, with a checker of eight fault cases; the generated flag's meaning made true for two figure pages; a fresh delta review found two checks with no fault case, fixed).
- **Reviews:** the R-7 vocabulary review (PASS WITH FIXES, table in the package check's R-7 section) and the whole-package review (PASS WITH FIXES: R-1 to R-7 and D-1 to D-3 true; R-8 and wording fixed as above). The ACE ruled that these two are U1's second verdict (`WP21-decisions.md:16`).
- **State:** the package check (`WP21-package-check.md`, R-1 to R-8 with the run output at `fb5dceab`, `check.sh --full` 2,998 passed) merges next; then the ACE accepts WP21 and prepares the milestone pull request (a merge commit, not a squash).
- **Rework / blockers / deferrals:** none open.

## Tue 29 Dec 2026, 16:08: U3 merged; WP21's package check and whole-package review next

- **Merged to dev (gate worktree, `check.sh --full` green there, `ci/WP21-U3` and dev CI green on `0159eb8d`):** U3 (the move): the approved glossary and its crosswalk are at `docs/vocabulary/`, the move alone in its own commit (five 100% renames), so `git log --follow` and `git blame` keep the history; the pointers, the 12 live readers (16 citations) by a counted script, the record's 27 citations, section 9 as a short record of the move, the pruning-list row (4 files, 864 lines); WP20's frozen checks read the old paths at the frozen commit and needed no edit; the two live tools that read the glossary's path (`tests/scripts/test_rename_list.py`, `tests/scripts/glossary_gaps.py`) each took a one-line path edit. One fresh review (R-6 and D-3): the move, the links, the readers and the plants passed; one paragraph (the older words of the front door and figures) was wrong or incomplete and is now a command that finds them, with what it prints at this head, as the ACE ruled (`WP21-decisions.md:15`, recorded late).
- **State:** all four units are merged. The package check (R-1 to R-8 with evidence) and a fresh whole-package review go to the ACE for acceptance; then the milestone pull request (a merge commit, not a squash).
- **Rework / blockers / deferrals:** none open.

## Tue 29 Dec 2026, 15:15: WP20 accepted; U3's Phase B (the move) builds

- **State:** the ACE accepted WP20 at `dev` `239c2ab9` (one named deferral: the slot checker's two edges, row 50). WP20's checks now read the frozen commit through git, so they keep passing after the move. U3's Phase A branch has `dev` merged in (a merge, no rebase). The Phase B builder runs the census again, then the seven commits as the ACE approved them (the move alone in its own commit, so `git blame` and `--follow` keep the history), then one fresh review bounded to R-6 and D-3, the gate, and a merge commit into `dev`.
- **Then:** WP21's package check and a fresh whole-package review go to the ACE for acceptance; after that the milestone pull request (the chief engineer merges it as a merge commit, not a squash).
- **Rework / blockers / deferrals:** none open.

## Mon 28 Dec 2026, 04:24: U1 and U2 merged; U3 (the move) waits for WP20's acceptance

- **Merged:** U1 `d6a3dff8` (the concept map: the closing plan's 18 concepts and the carve list's 4 hand-off rows each to pages; section 7's generated pages; section 9's moves; their checks, cut to one fault case per way a check fails) and U2 `ee8a3d44` (section 8's eight build checks; section 10's 14 questions for phase 6's opening sprint; the whole record's vocabulary pass by sense: one retired-sense use, 'seat views', fixed). Reviews: U1 FAIL on small record defects then fixed; U2 PASS with five small defects, fixed. The test file is about 1,080 lines (1,083 at U2's merge) for one planning record; the ACE's rule held it to one case per way a check fails.
- **R-5 by command, now:** no `mkdocs.yml`; `pyproject.toml` has no docs group; `git ls-files docs` is the three figures. To be run once more at acceptance.
- **Remaining:** U3 (the move of the glossary and crosswalk), after WP20's acceptance; then the package check and review, and acceptance by the ACE.
- **Rework:** U0 (2 rounds), U1 (1), U2 (1). **Blockers:** none. **Deferrals:** none.

## Mon 28 Dec 2026, 03:37: U0 merged; U1 building

- **Merged:** U0 `c37e5b38`: the scope record's audiences, tree, page table (59 pages, 32 in the first release) and first release, with its checker (65 tests; every check killed by a mutation; each mission requirement tied to its pages by a required-pages map). Two reviews: PASS with defects (wrong sources for ten pages, requirement coverage not tied to pages, six surviving mutations; all fixed), then PASS. CA/CP and CI/CD follow the ACE's direction (CI/CD the custodian's; CA/CP the other stakeholders' common operating picture, for validation). The ACE accepted the test file's size (703 lines at the acceptance; 664 lines at the merge).
- **U1** (the concept map, what is generated, the sources that move, and their checks) is building. U2 (the build checks, the sprint's questions, the vocabulary review) follows. U3 (the move) waits for WP20's acceptance.
- **Rework:** U0 (2 rounds). **Blockers:** none. **Deferrals:** none.
