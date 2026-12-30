# WP23 progress (PM12)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Wed 30 Dec 2026, 12:36: delivered to the ACE for acceptance

- **Merged:** U5 (`b6f9f0e7`; check.sh --full rc=0; ci/WP23-U5 green): two docstrings in the example games say *move* where they said *step*; the request page and the scope carry a line stating how the decisions rows amended them (the four entries; the post-P removals).
- **Package review** (against D-1 to D-8, R-1 to R-9 and good enough): PASS WITH FIXES. Every D and R met except D-8 partly (the request page's stale text, fixed). Good enough's fourth line holds read against the 09:20 ruling and the 10:41 approval: four entries exist, none for the eight words. R-4's times hold at the merges. No code defect.
- **Vocabulary review by sense** (*step*, *realisation*): PASS WITH FIXES. No old sense in spec/, the contracts, the logical records or the glossary. About twenty old-sense *step* hits and four *trajectory* hits remain in files the scope leaves as they are: Mission 2's top-level notes, audits and research (records of history, the 19:57 ruling), and the research record and code inventory of Mission 3 (non-goals). Listed for the ACE.
- **Kept rows:** 92 rows for 65 files, 504 lines. Each batch's swap proof is fixed at its head commit; the kept-row tests read the live tree and guard the vocabulary from here on.

## Wed 30 Dec 2026, 12:25: U2d merged; U5 started

- **Merged:** U2d, the last batch: logical/, physical/, architecture/contracts/, documentation-scope.md and architecture-practice.md (work-packages/README.md and INDEX.md needed no swap) (`dd979352`; check.sh --full rc=0 on the second gate; ci/WP23-U2d green). Review PASS WITH FIXES: the 18:08 row's *step* is one state update (swapped in both READMEs); C-B5.23's "two deployments side by side" is two rigs; the instance gloss in documentation-scope.md restored to deployment. Contracts by swaps only: invariant ids, Version and Status lines unchanged.
- **First gate failed:** the batch comparison read each batch at HEAD, so the PM's later edit of INDEX.md read as a non-swap change; phase 3's contract edits would have done the same. Fixed test first: each batch names its head commit (9aff1640 for batches 3 and 4) and is compared at it. The kept-row tests still read the live tree by design: they guard the vocabulary from here on, as the identifier check does, and a later package that adds a ruled-sense use adds its kept row.
- **Record:** 92 kept rows for 65 files, 504 kept lines.
- **Started:** U5, the package check and two fresh reviews.

## Wed 30 Dec 2026, 11:40: U2c merged; U2d started

- **Merged:** U2c, the design set's functional/ and architecture/ renamed (`71bed612`; check.sh --full rc=0; ci/WP23-U2c green). Its first review failed: *deployment* was kept for the design-level bound game. A first round re-sorted most lines; a delta review found the "held by the deployment" lines still wrong, by the rule that what holds for a rig played against a stand-in is rig. The second round left 8 *deployment* lines in functional/ (124 at the branch point): the term's own entry, the custodian's log and a running deployment's concurrent requests. Also: *step map* dropped as a synonym of resolution map; the source-quoted alias *measurement* restored beside *assessment*; the record's batch check gained two exact one-string exceptions with planted tests. Record: 77 kept rows for 52 files, 396 kept lines.
- **Started:** U2d, the last batch (logical/, physical/, architecture/contracts/, the four current records), briefed with U2c's lessons.

## Wed 30 Dec 2026, 11:10: U2b and U1b merged; U2c in a fix round

- **Merged:** U2b, the code names `Measurement` and `fitting` and the yaml term id for `fitting` (`8f60125c`; check.sh --full rc=0; ci green; review PASS). U1b, the four approved entries CI, CD, CA and CP with the check's snapshot and approved rows, shared one gate with WP25-U0 (`7bf6148c`; check.sh --full rc=0 on the second run; ci/WP25-U0-U1b green). Its review found the open word `analysis` counted as homed by the CA entry; fixed by one named exception (the ACE's 10:53 call). The first gate run found the CD entry's *deployment* over its kept-row count in the rename record; the row now counts 5.
- **Pushed back:** U2c, review FAIL. *Deployment* was kept in the functional records for the design-level bound game, which the glossary calls a rig, so the kept rows' reason was false for many lines. Re-sort under the mandate, with two small fixes (the *step map* synonym; the source-quoted *measurement* alias restored).

## Wed 30 Dec 2026, 10:18: U2 merged; U2b started; U2c and U2d planned

- **Merged:** U2, the rename record, its check and the renames in spec/ and tests/ prose (`51899b56`; check.sh --full rc=0; ci/WP23-U2 green). 68 files changed; deployment went to rig, the game's measurement to assessment and fitting to adapter in prose; identifiers were left alone; trajectory was kept everywhere, because each use is a sequence of states. 59 kept rows. Review PASS WITH FIXES: a false kept-row reason was renamed instead. The R-6 helper still ignores whitespace (narrowing it was over the size), and its docstring now says what it does not compare; a strict line-by-line run found one difference only, a ruff reflow.
- **Started:** U2b, the code names `Measurement` and `fitting`, the names built on them, and the yaml term id for `fitting` (`briefs/wp23-u2b-brief.txt`).
- **Planned:** U2c, the design set's functional/ and architecture/; then U2d, logical/, physical/, architecture/contracts/ and the four current records (`briefs/wp23-u2c-brief.txt`). They run one after another because they share the rename record.

## Wed 30 Dec 2026, 09:56: U3 merged

- **Merged:** U3, the files that named the old contracts path, sorted, and the old-path check (`913d32c6`). Kept 27, reworded 2, removed 1 (`wp20-r-architecture-brief.txt`, a post-P file, recorded in the citations table as the ACE's 08:44 row asks). Gate: check.sh --full rc=0; ci/WP23-U3 green; dev CI green.
- **Building:** U2, the rename record, its check and the renames in spec/ and tests/ prose.

## Wed 30 Dec 2026, 09:35: U4 and U1 merged; U3 in a fix round; U1b planned

- **Merged:** U4, the request (`4b739c3b`; review FAIL on the ACE's one-question call, fixed; my read of the delta). U1, the glossary text and its check (`05c567e3`), after the chief engineer's approval at 09:17; the ACE's two calls applied (adapter and rig avoid the two open words; the tier row's first cell narrows); review PASS; one guard that guarded nothing dropped. The branch's glossary commits (08:55, 09:04) precede the approval; the merge onto dev follows it (R-4, for the package check).
- **U3:** review PASS WITH FIXES: removed files still cited by kept records come back (a file is removed only if no tracked file names it); a duplicate-row guard.
- **U1b** (planned): the four entries CI, CD, CA, CP after the chief engineer's ruling on the request; waits for the ACE's approved text. **U2** next (`briefs/wp23-u2-brief.txt`), when the load allows.
- **For the package check:** quote the ACE's 08:44 row (post-P removals).

## Wed 30 Dec 2026, 08:43: PM12 takes WP23; U1, U3 and U4 started

- **Units:** U1, the glossary text and its check (built now; merges after the chief engineer's approval is quoted, R-4); U2 and U2b, the rename record, its check and the renames (after U1 is built; merge after the approval); U3, the files that cite the old contracts path, sorted (merges when it passes); U4, the request to him (merges when it passes); U5, the package check and the two fresh reviews. Briefs: `briefs/wp23-brief-common.txt`, `wp23-u1-brief.txt`, `wp23-u3-brief.txt`, `wp23-u4-brief.txt`.
- **Found at the start:** the pruning list's row check reads each row's path at P (`f2d8fcec`), so a file written after P (most WP20 briefs that cite the old path) cannot carry a row as R-7 asks. Put to the ACE, who ruled at 08:44 (`WP23-decisions.md`): such a removal is recorded in the citations table with its commit, not in the pruning list. Relayed to U3.
- **Waiting on:** the chief engineer's approval of the glossary text (U1, U2, U2b).
