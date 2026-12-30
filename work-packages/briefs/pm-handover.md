# PM handover (WP22 delivered)

State: WP22, phase 1, the research sprint (D-12), is delivered to the ACE for acceptance (dev `f8198613`; progress in `WP22-progress.md`, the evidence in `WP22-package-check.md` and its driver record `briefs/wp22-pc-driver.txt`). No unit is in flight; no worktree or branch of WP22 remains.

What the ACE does next: accepts WP22 (a row in `WP22-decisions.md`), places every discovery row (`WP22-discoveries.md`: faults F1 to F6, questions Q1 to Q9, none changed) in a scope, and reports the form check's known limits to the chief engineer as a deferral. Then phase 2 is broken down.

Known limits and flags (all in the package check): nine guard functions of the form check have untested branches, and its Link rule is loose; 24 upkeep cells hold no date (the ACE's call for 10 documentation pages); no entry says 'None found'. The form check checks form and the review reads content (D-5).

To refresh the package check after any later change to the record: `pc_refresh.sh` then `build.sh` (driver record section 4 lists the counts and citations that move).

## WP23, the vocabulary package (scoped; nothing in flight)

State: scope approved by the ACE at `07c4012b` with its eight defaults (`WP23-scope-of-work.md`, `WP23-decisions.md`). No unit is started and no worktree or branch of WP23 exists. The glossary text (`briefs/wp23-glossary-draft.md`, the ACE's draft with his 30 Dec corrections) has gone to the chief engineer.

The gate (R-4): U1 (the glossary text, its check first and red) and the units that apply the new words (the renames by script from the rename table, the code names `Measurement` and `fitting` and the yaml term ids, test first) merge to `dev` only after his approval is quoted with its time in `WP23-decisions.md`. U3 (the 24 `contracts/surface.md` citations sorted, the check first) and U4 (the request to him: CI/CD and CA/CP, and the eight words) do not wait. Suggested units are in the scope (U1, U2 and U2b, U3, U4, U5 the package check and the two fresh reviews); the next PM may change them.

Notes for the next PM: a unit that adds section 9 rows trips `test_rename_list`'s every-word check, which U1 moves; the units' gate is the usual one (`briefs/pm10-handover.md` has the gate rule, and the keep-both conflict in test files is resolved in the gate worktree); the fresh reviews raw-read any page they cite; research-record facts are read from a registry's JSON API or a repository, never past a bot challenge.

