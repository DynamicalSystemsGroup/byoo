# WP27 progress (PM13)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Thu 31 Dec 2026, 04:32: the closing review of R-1 to R-12: no open defect; red first, reproduced

- **Reviewer A** (brief `work-packages/briefs/wp27-closing-review-brief.txt`, at `205e8bab8`): every requirement met, R-9 against U8's rulings; `scripts/check.sh --full` rc 0 (3,899 passed, 4 skipped, 6 xfailed). The vocabulary step's vacuity it noted is closed by U11a, merged at `d3740edcc`, whose gate printed the three roots scanned.
- **Red first, reproduced against each unit's parent** (each merge's tests run on the parent's `spec/`):
  - U2b: 7 tests fail at the old code; U2c: 3; U8b: 3 (Reviewer A).
  - U5c with U5e (`67007d1e`): 11 fail, each on an assertion (a repeat actuated where the base must skip it).
  - U5d (`51cc38f2`): 22 fail, on assertions (`'allowed' != 'refused'`) and two on the defect itself (the guard's `ZeroDivisionError` escaping where the base must say it cannot be determined).
  - U5f (`8bc90224`): 5 fail, on the defect itself (a guard's reason raising `RuntimeError` where it must not raise).
  - U10 is a wording change with nothing to fail first; U9 and U11a were red first in their own reports, verified by the PM.
- **R-9's "entries equal those at P27"** held at U7a-3 (3,070 values unchanged); it no longer holds literally at the head because U2 put the predecessor under H (R-8, default 10). U2b and U2c moved no hash relative to their parents (Reviewer A recomputed both pins at four commits).
- **WP27 is ready for the ACE's acceptance.**

## Thu 31 Dec 2026, 04:31: every unit merged; the closing review of R-1 to R-12 running

- **U2c** (time supplied at build, hashed once; nothing re-hashes a built entry; the stamper's after-the-fact wrappers removed) merged at `5cfe953c4`, after a fresh review with no fixes.
- **The closing vocabulary review** (brief `work-packages/briefs/wp27-closing-review-brief.txt`): R-10 met; *outcome* for a write's declared status, *land* and *mode* in tests were defects; *envelope* and *answer* go in his batch; C-B2.5's "three modes" stays; the vocabulary check scanned nothing (ACE: closes his deferral).
- **U10** (*outcome* to *status* in C-B5 0.8, C-B1 0.5, C-P1 0.5, the spec and the WP28 study records; two test words) merged at `2e19a79cf`, after a fresh review and a wording round the PM verified.
- **U11a** (the vocabulary check reads spec, tests and the contracts and fails on no files; every allow row reasoned; `--imports` removed) merged at `d3740edcc`, after a fresh review and a test the PM verified. The per-word sweep is phase 4's (ACE).
- **What's left:** the closing review of R-1 to R-12 (running), then the ACE's acceptance.

## Thu 31 Dec 2026, 03:46: U2b merged; U2c building

- **U2b** (C-B3.14: `Envelope` carries `schema`; H covers `COVERED[schema]` and a subclass's declared `covered_extra`, with no introspection; version 1 is today's fields, so no hash moves) merged at `420d7ba2e`, after a fresh review (one fix: coverage declared, not inferred) and a delta review.
- **U2c** (the ACE, after U2b's review: `time` is an envelope field under H, supplied when the event is built; nothing re-hashes a built entry) building, brief `work-packages/briefs/wp27-u2c-brief.txt`.
- **What's left:** U2c; WP27's closing fresh reviews; the ACE's acceptance.

## Thu 31 Dec 2026, 03:09: U5b, U8, U8b and U9 merged; U2b building

- **U5b**, re-cut by the ACE into three units, all merged: U5b-1 (the pure core: `Receipt`, the held queue, `settle`) at `f5843753`; U5b-2 (the receipt input block, its wires, the forced records) at `e23625bc`; U5b-3 (the dock gate's pins, the unmatched receipt raised for a game's log rule, the answer checked by its real type) at `a32aa2e2`. The WIP branch is deleted.
- **U8** (the call's line, C-B3.16: `call_line`, the sink on the listing reads, never raising after actuation, the case id escaped and digested) merged at `5949dc5c`.
- **U8b** (S11's finding 1: `KINDS` takes every refusal kind the contracts name and the spec raises; the bound is 480; `listed()` says why it is unguarded; the examples' credential refusals named as section 5 names them) merged at `27156878c`.
- **U9** (phase 0: the ten items of batches 4 and 5 read applied at their landing Versions, checked by the design record; the examples record cites its three uncited tests) merged at `2a245f263`.
- **U2b** (S5's finding 1, C-B3.14: `Envelope` carries its schema version; version 1 covers today's fields, later versions cover `schema`) approved by the ACE and building. WP28's S5 merges after it.
- **What's left:** U2b; then WP27's closing fresh reviews (R-1 to R-12, and the vocabulary over the whole diff, with the two words noted for U9 in WP28-progress); then the ACE's acceptance.

## Wed 30 Dec 2026, 20:14: U5a held for U7a-3

- **U5a** round 2 at `0043b79e`: identity first (the ACE's option (a)): a spent identity short-circuits at intake through one helper per site and is not decided again; a repeat raises only a decision event, marked repeat with the first move's state; a refused decision spends none; reds and mutations on assertions; battery 2,178 passed. An automated security review found the short-circuit ran before identification (C-B5.2); the ACE ruled identification first and the same actor only. `decide` cannot see the actor, so the actor's subject rides in identify's verdict (the ACE's way (1), no new wire). The kit's `Custodian.identify` is in the class U7a-3 is editing, so U5a holds unmerged until U7a-3 merges, then merges dev and adds the actor, two planted cases (an unverified credential refused at identification; another actor refused, seeing nothing of the first move) and two mutations, then the full fresh read. The head is not mergeable until then.

## Wed 30 Dec 2026, 20:01: U7a-2 merged; U7a-3 building

- **U7a-2** merged into `dev` at `073c0967` after three rounds (round 2: seven false names renamed with their citations, the declining-store tests rewritten against a bound pipeline, the read-event check restored, a versions assertion for sensing; round 3: five live citations in `notes/mission-2/functional/README.md`, one assertion). Gate: `scripts/check.sh --full` rc 0, 3,623 passed, 4 skipped, 6 xfailed (the drop is the deleted and collapsed tests); Linux CI green at gate merge `72e6b638`. Intended effects: the clock-stamp shift in the clock test. Forced: `work-packages/WP23-rename-list.md`. Files born after P need no pruning row (the ACE).
- **U7a-3** (the spec's component, the forced records, R-9's grep empty) building, beside U5a; it touches no `advance` or `actuate`.

## Wed 30 Dec 2026, 19:54: U4b merged; U5a building; U7a-2 in its last check

- **U4b** merged into `dev` after two rounds (round 1's red was a crash; one transition table per example, read by `tau` and `TRANSITIONS`) and a fresh review PASS (`tau` identical over the whole action × position grid; TRANSITIONS equals PARAMS, so nothing changes today; every mutation red on the assertion). Minimal unchanged: its `tau` is total over PARAMS. Gate: `scripts/check.sh --full` rc 0, 3,848 passed, 4 skipped, 6 xfailed; Linux CI green at gate merge `bc80e464`.
- **U5a** (the move's identity, 4.3, R-4) building from the merge.
- **U7a-2**: round 2 (seven false names renamed with their citations, the declining-store tests rewritten against a bound pipeline, the read-event check restored) passed its delta review; round 3 (five live citations in `notes/mission-2/functional/README.md`, one assertion) in a delta check. Intended effects: the clock-stamp shift in the clock test; the WP23 rename-list edit.

## Wed 30 Dec 2026, 19:29: U4 merged; U4b building

- **U4** merged into `dev` at `266ebd3f` after its last round (delta review PASS on the three frozen items and the two-dot integrity check). Gate: `scripts/check.sh --full` rc 0, 3,836 passed, 4 skipped, 6 xfailed; Linux CI green at gate merge `2c2a54b3`. The decision and move state machines are in `spec/functional/base.py`; a move is applied, queued or stale; a refusal event only for a refused decision, the move's state in the decision event.
- **U4b** (the ACE's approval: σ only from the declared transition in letters, traceability, eligibility and minimal, a planted case red first) building, from `266ebd3f`.

## Wed 30 Dec 2026, 19:22: U7a-2 built; U4's last round in review

- **U7a-2** at `991f9ab8` (50 files, +299/−785): no rig binds the persisting hookup; the four hookup test files deleted, the bound/unbound variants collapsed, the four stamped readers retargeted to the ledger pipeline; zero per-test differences over the 276 shared tests; R-9's grep 120 to 41, all named against U7a-3. Forced: `work-packages/WP23-rename-list.md` (three rows of deleted files, one count 4 to 2). Two questions with the ACE: no WP18 pruning-list rows for files born after P, and the eight Mission 2-cited test names now false (proposed for U7a-3). Full fresh review running.
- **U4** round 4 at `562d0e75`: `declared_change` from the declaration, the sensing c2 assertion stale again, a planted late-move case red first; the assessment set tied to each example's metric slot. The four traceability cases were lost when an earlier round restored whole files from an older commit; the dev merge brought them back. Delta review running on the frozen three items, plus a two-dot diff against today's dev. The brief common text now forbids whole-file restores.

## Wed 30 Dec 2026, 19:09: U4's full read; round 3

- **U4** round 2 at `b8194948` (`declared_change`, `actuation_state`; 13 of the 14 tests restored; B6 stale again). The full fresh read PASS WITH FIXES: the table, the refusal event (412 refusal entries gone, all from admitted moves ending stale or queued; decision entries gain `move_result`; nothing else changed), the rename, the anchors and five mutations good. Required: `declared_change` compared the declared target with the position at actuation, so a late position change could slip past C-B5.14's stale test (the sensing c2 flag); it now counts a declared transition as a change whatever the position. The assessment set is tied to each example's metric slot, per the ACE's condition (the kit already reads the declaration). Four traceability parametrisations missing at the head are to be explained or restored. Round 3 sent; a delta review follows. The unit is about 634 touched lines in all, at the bound.

## Wed 30 Dec 2026, 19:05: U7a-1 merged; U7a-2 building

- **U7a-1** (the readers move off the hookup's store onto the run's own record; mechanical): review PASS WITH FIXES (one statement of each rig's versions); the fix round's delta review PASS WITH FIXES (a literal pin for each rig's versions, surviving U7a-2); the pin's check PASS (five mutations red). 3,070 pinned values equal before and after. Gate rc 0 (3,803 passed, 4 skipped, 6 xfailed); `ci/WP27-U7a1` green at `d23ad790`; merged `3ff16518`.
- **U7a-2** (the rigs and tests stop binding the hookup) building on its own branch, cut from U7a-1; it merges dev before it reports.

## Wed 30 Dec 2026, 18:44: U4's second fix round

- **U4** fix round 1 at `ccb83614`: the refusal event only for a refused decision, the move's state in the decision event's payload (no new kind, the ACE's ruling); `next_state` refuses an unknown event; the test renamed and `requirements.md` regenerated under the Mission 2 records exception. Its reading of "nothing to write" (a system-of-record write only) turned 14 tests' stale and queued to applied, losing C-B5.14's reach to the case's position for stage-only moves; I held the review and put it to the ACE.
- The ACE ruled (WP27-decisions): a move has a write when it changes anything, a system-of-record write, the assessment's y or the case's position; only a pure read or execute is applied without the stale test; no contract change. `declared_change(d, action)` approved, its y term keyed on the action's declared property of being an assessment, never its name. Round 2 sent: the 14 tests restored where this brings them back, B6 shows staleness again, then the full fresh read.

## Wed 30 Dec 2026, 18:31: two words for U9

- From WP26's vocabulary review, in WP27-U1's contract text, for WP27's closing vocabulary review (U9): *outcome* for a write's declared status in C-B5.15 (the glossary keeps *outcome* for the world) and "three modes" in C-B2.5 (*mode* is a section 8 word).

## Wed 30 Dec 2026, 18:25: U4 built, in review; two rulings

- **U4** built at `f12c2fc0` (about 300 hand lines; the table as data in `base.py`, `next_state`, `settled`; `MoveResult` takes applied, queued, stale only; `Reply` refuses a move on a refused decision; every move kind of cannot be determined now queued; 26 new tests, red before green). Fresh review running.
- The ACE ruled (WP27-decisions): an assessment that sets y has a write, so it is queued and settled, and the rigs' order stands; where an example's assessment sets y without declaring it among its writes, the declaration is corrected. The Mission 2 records exception now covers U4: the test still named for cannot be determined is renamed, and the record citing it edited only as forced. A refusal event recorded for an admitted move that ends queued or stale, if the review finds it, is fixed in U4. These go to the builder with the review's fixes, as one round.
- **U7a-1** built at `cc150fe4` (the readers moved off the store; 3,070 pinned values equal before and after); in review.

## Wed 30 Dec 2026, 18:17: U4r merged; U4 started

- **U4r** (4.4, the move kinds renamed *applied*, mechanical): round 3, the last (the ACE's ruling), closed on mutation parity, which a fresh review confirmed in both directions (a move faking no write: dev 18 failed, head 51; a no-write move faking a write: dev 1, head 41; dev's failures minus head's empty both ways); no PARITY or FORWARD finding. Gate rc 0 (3,769 passed, 4 skipped, 6 xfailed); `ci/WP27-U4r` green at `0d37b0b2`; merged `0e35ddcb`.
- **U4** (4.4, R-5: the decision and the move as two state machines) started from `0e35ddcb`; brief `briefs/wp27-u4-brief.txt`. The queue across resolutions, the unknown status and the late receipt stay U5b's.

## Wed 30 Dec 2026, 18:06: U7a cut approved

- **U7a phase 0** found 129 hits of the R-9 grep in 49 files, and tests that pin Mission 2's functional, logical and physical records to the spec. The ACE ruled (WP27-decisions): those records, and the dead lines of `scripts/vocabulary-terms.txt` and `vocabulary-allow.txt`, are a named exception to the radius, edited or regenerated only as the removal forces, each listed in the unit's report. The cut is approved: **U7a-1** (the readers move off the store onto the run's own record; mechanical, about 250 lines), **U7a-2** (the rigs and tests stop binding the hookup; the subject test files and `tests/support/hookup.py` deleted with WP18 rows; the per-test deletions listed, under default 12), **U7a-3** (the specification's component and the forced records; the R-9 grep then empty). They replace U7a and U7b; U8 follows. U7a-1 is building.

## Wed 30 Dec 2026, 18:01: U7a started (phase 0)

- **U7a** (5.2, R-9): the persistence component removed from the specification. Started on the ACE's word while both builder slots were idle; it shares no function or class with U4 proper (`MoveResult`, `Reply`, `HeldState`, `advance`) or WP29-U2 (`Row`). Phase 0 is a read-only inventory with a proposed cut, looking for a mechanical part to land first (as U4r was split from U4); the build follows my answer. Brief `briefs/wp27-u7a-brief.txt`.
- **U4r**: round 3 (the last, the ACE's ruling) in a fresh parity review; U4 proper starts when U4r merges.

## Wed 30 Dec 2026, 17:35: U3 merged; U4r merging dev

- **U3** (4.1 and 4.2): the full fresh review of the whole unit gave PASS WITH FIXES (the records-reading adapter's readings untested; F4's anchor drifted; empty treated as missing at the read; `instant` invalid past a day, one helper; the fake sensor's procedure); its delta review PASS. The ACE's rulings met: no default procedure; a reading without its time or procedure a code failure of the adapter (C-B1.5, his corrected call); the fillings carry both; the dock gate's field list whole. Gate rc 0 (3,764 passed, 4 skipped, 6 xfailed); `ci/WP27-U3` green at `6aed9461`; merged at `56b83b06`.
- **U4r:** the mechanical review gave PASS WITH FIXES (tests that lost the no-write distinction without a writes assertion); the fix round restores each, shown to hold at dev under the old kinds. Its worktree had been left on a detached HEAD; the branch moved forward to it. Now merging dev (U3), then a delta review.
- **U5 and WP29-U2** started from dev on the ACE's call, not held for the rename; new code names a move's kind *applied*.

## Wed 30 Dec 2026, 16:30: U2 merged; U3 started

- **U2** (5.1): fresh review PASS WITH FIXES; the ACE's calls (WP27-decisions): an anchor not met on links that hold fails the check (position the last, anchored False, never content); no path stamps entries a pipeline links, so `Stamper`'s docstring says the chain links the stamped hash, with a planted case. Fix round also linked the review desk's pipeline per case and fixed six stale anchors. Delta review PASS (the two tests the builder restored are whole). Gated first-ready under the ACE's new merge order: rc 0 (3,672 passed, 4 skipped, 6 xfailed); `ci/WP27-U2` green at `6bfa3b5d`; merged at `8d2887f4`.
- **U3** started (4.1, 4.2: the reading's source, procedure and time; a sensor with no procedure refused; `briefs/wp27-u3-brief.txt`).

## Wed 30 Dec 2026, 16:01: U6 merged; Q3 applied

- **U6** (4.6): one test file. Fresh review PASS WITH FIXES (the path check now reads the cross wires; an oracle's output reaches a decision only through the metric's estimate, with a planted direct edge caught; the docstring states the reading). The ACE confirmed the reading (WP27-decisions, 15:52): C-B2.8 fences the answer as a value and does not block an estimate informing a decision. Delta review PASS. Gate rc 0 (3,637 passed, 4 skipped, 6 xfailed); `ci/WP27-U6` green at `2940c3d4`; merged (fast-forward) at `2940c3d4`.
- **Q3** marked applied in the design record (`test_design_record.py` green).

## Wed 30 Dec 2026, 15:45: U1 merged; U6 started

- **The texts' gate:** `scripts/check.sh --full` rc 0 (3,620 passed, 4 skipped, 6 xfailed); `ci/texts-3` green at `fced8721`. Merged into `dev` at `57b3d91f`. R-2 holds: no gated path landed before his review row, and the merged text is the reviewed text but for C-B5's Version and revision line.
- **U6** started (4.6: no path from an oracle's answer to an observation or an actuator; tests only; `briefs/wp27-u6-brief.txt`). U2, U3, U4, U5a, U5b and U7a to U8 wait on WP26's last unit on the files they share (default 14).

## Wed 30 Dec 2026, 15:39: U1 approved; at the texts' gate

- **His review of the third sitting** approved the text as written. WP27-U1 at 293ee8e4 merged in one gate with WP26-U1b's and the other text (U1b, WP29-U1, WP27-U1 in that order); WP27-U1 takes C-B5 0.6 and its revision line, no other change. Full check running.

## Wed 30 Dec 2026, 15:21: U1 sent to the ACE for the sitting

- Head `293ee8e4` sent with WP26-U1b's and WP29-U1's text; the proposed merge order U1b, WP29-U1, WP27-U1, which takes C-B5 0.6.

## Wed 30 Dec 2026, 15:11: U1's fix rounds done; ready for the sitting

- **Review** PASS WITH FIXES, then the fix round with the ACE's widenings (14:59 and after): stale out of the Refusals of C-K2, C-K3, C-P1, C-P2; C-B3 retitled *Ledger, with the event schema*; *admitted* for the decision throughout (C-B5.9's test form included, marked as touching WP26's approved text); C-K5 and C-K6 no longer give the base a store; K-S3's swap test. **Delta review** PASS WITH FIXES, applied (`74518353`, `293ee8e4`); a sweep of the contracts, glossary and crosswalk under the ACE's standing rule finds none left.
- **Head** `293ee8e4`: ten contracts raised one minor each (C-B1 0.4, C-B2 0.2, C-B3 0.5, C-B5 0.5, C-P4 0.3, C-P1 0.4, C-P2 0.5, C-K2 0.4, C-K3 0.3, C-K5 0.2, C-K6 0.2); 153 record checks passed, crosswalk rc 0.

## Wed 30 Dec 2026, 14:59: U1 built, in fresh review; a widening asked

- **U1** built at `95b67f62` (8 files, 165 added, 73 removed): C-B1 0.4 (C-B1.13, .14 new), C-B2 0.2 (C-B2.8 new), C-B3 0.5 (the chain, .16 and .17 new, the store clauses listed as moved), C-B5 0.5 (the transition table; C-B5.25 to .27 new), C-P4 0.3, README section 5's Stale row, lines in six glossary entries, the trace table. Its checks green.
- **Beyond the defaults, marked for his sight:** the write receipt *actuated* renamed *done*; several writes (applied when all are done, stale when any is found stale, else queued); the caller gives the move's identity.
- **Consistency outside the radius:** C-K2, C-K3, C-P1 and C-P2 still list stale among refusals; C-B3's title and the README's Extension line still name a log store. Widening proposed to the ACE. Fresh review started (`briefs/wp27-u1-review-brief.txt`).

## Wed 30 Dec 2026, 14:50: U1 started

- **Scope:** approved by the ACE at 14:48 (`7f2774b5`).
- **U1** started: C-B1 0.4, C-B2 0.2, C-B3 0.5, C-B5 0.5, C-P4 0.3, the two state machines as one transition table, glossary lines in six existing entries, and the trace table (`briefs/wp27-u1-brief.txt`). WP29-U1 also raises C-B5; whichever merges second takes the next minor, said in the trace table.
