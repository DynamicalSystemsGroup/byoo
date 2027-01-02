# WP26 progress (PM13)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Wed 30 Dec 2026, 19:03: U6 merged; WP26 accepted

- **U6** merged at `9e60df92` (gate rc 0, 3,794 passed, 4 skipped, 6 xfailed; `ci/WP26-U6` green at `b7d5876f`). The fresh read of its fix round PASS: the 12 cells confirmed independently from the revision lines (WP26's 11 and Q3's C-B2 0.2), the check red under three mutations and ready for WP27's and WP29's rows, the bindings.md revision line restored verbatim and no other line dropped across the contracts' history, the *land* fix with C-B5 0.7.
- **WP26 accepted** by the ACE (WP26-decisions).

## Wed 30 Dec 2026, 18:36: the closing review: one defect; U6's fix round

- **Closing review (R-1 to R-10)**: OPEN on one defect. R-1 to R-8 and R-10 MET (each contract raised exactly one minor; R-2's gate held, U1's and U1b's merges equal his reviewed text in WP26's clauses; one mutation per area red; the glossary within WP26's approved lines). R-9 NOT MET only for 13 stale Version cells in the Items table's Q1, X7, F1, Q8 and F2 rows, which still cite the base Versions where the ACE's ruling asks the landing Versions; the record's check enforced the opposite, so it changes too.
- **U6 fix round** sent: the 13 cells; the check (an applied item cites a later Version its contract's revision lines record; a ruled one still equals its request's; three planted cases); the *land* wording fix in C-B5.24 (C-B5 raised one minor, a revision line naming it a wording fix under the glossary, the ACE's ruling) and in `undetermined_guard`'s docstring. Notes, not defects: no test fails if an applied status reverts to ruled; the brief's R-2 grep misses U1's own merge subject.

## Wed 30 Dec 2026, 18:31: the vocabulary review

- **Vocabulary review**: one defect, WP26's: the retired code word *land* (glossary section 9: *actuation*) in `adapter.md` C-B5.24 (U1, contract text under his review) and in `components.py`'s `undetermined_guard` docstring (U3). Fix in U6: "lets a move be applied". Whether the contract's one-word fix needs his review goes to the ACE with the closing review's findings. Otherwise clean: no section 8 word, no new renamed word, the glossary diff WP26's three entries plus the intro, *metric* and *potential* lines his 15:36 review approved; R-7's greps clean (the one "estimator" is a pre-existing external crosswalk row, outside R-7's glossary path). Two WP27-U1 words (*outcome* in C-B5.15, "three modes" in C-B2.5) noted for WP27's closing review.
- The ACE ruled on the design rows' Version cells: a sent request is frozen as sent (R-9, `cc0e2de7`); the record's Items table and index cite the Version the ruling landed in; stale cells there are fixed in U6. The closing reviewer is listing them.

## Wed 30 Dec 2026, 18:28: U6's records built; the closing reviews running

- **U6** records at `e90f5be9`: X7, F1, Q8 and F2 marked applied in the design record (Q1 already applied), after a table showing each ruling carried on dev (the merged units, the clauses, the ten pins: five turned, five kept as checks, as D-3 says); the examples record already cites all ten; R-9's planted readings already exist and are green. One file, four lines.
- The two closing reviews run on U6's head, so they also serve as the records change's fresh review: one bounded to R-1 to R-10 (`briefs/wp26-closing-review-brief.txt`), one of the vocabulary (`briefs/wp26-vocab-review-brief.txt`). It is asked whether the design rows' older Version cells are what R-9 requires (frozen at the sent commit) or stale. U6 gates when both find no open defect.

## Wed 30 Dec 2026, 17:59: U5 merged

- **U5** (D-4, R-7): the estimator test, `tests/contract_examples/stock_gauging.py` and its test, no spec/ change. Built under the ACE's three rulings (WP26-decisions): the estimate persists only through a declared `record` move (the harness writes no game fact; setting the gauge is the outside world changing); the observation update carries the recorded estimate to the reading's time by the game's own law, then corrects; a harvest runs in time order (carry to its own time, subtract, stamp). The fresh review (not the reviewer who proposed the harvest fix) PASS: the test's recursion independent of the module, matching the reviewer's own textbook recursion at all ten events; six mutations red. The R-7 greps empty. Gate rc 0 (3,769 passed, 4 skipped, 6 xfailed); `ci/WP26-U5` green at `b24f897c`; merged. The ACE takes to him at the design acceptance: an estimator's belief carries forward only through a move that writes it.

## Wed 30 Dec 2026, 17:15: U4c merged

- **U4c:** review PASS WITH FIXES (one missing pin, `_written_for`'s KeyError); the pin's delta review PASS. Also fixed in U4c, the PM's call with the ACE's agreement: `wr_of` no longer swallows KeyError, so a typo in `values` raises in a row as in the act. Rows over every example game: only the tender bidders' rows at `open` changed (from raising to permissible). Gate rc 0 (3,744 passed, 4 skipped, 6 xfailed); `ci/WP26-U4c` green at `dd913460`; merged.

## Wed 30 Dec 2026, 17:01: U4b merged; Q1 applied; U4c and WP27-U4r building

- **U4b:** round 4's delta review PASS (one row changed, the intended one; every other row over the five example games byte-identical; both mutations red). Gate rc 0 (3,739 passed, 4 skipped, 6 xfailed); `ci/WP26-U4b` green at `adb4fbeb`; merged at `65a78920`.
- **Q1** marked applied in the design record (record tests 204 passed).
- **U4c** opened at once under the ACE's frozen list, for the one forward finding (it predates U4b): the tender's listing for a bidder at `open` raises KeyError('amount') in `_observation_variables`. Building.
- **WP27-U4r** (the move result kinds renamed) building alongside; it gates first, then U5 and WP29-U2 cut their branches. Briefs for U5 and WP29-U2 written.

## Wed 30 Dec 2026, 16:52: U4b round 4, the last; the list frozen

- **U4b:** the delta review of round 3 and both dev merges (head `eb38e680`, the PM's notes commit re-pinning anchors by line text on top of the merge `e505233a`) gave PASS WITH FIXES: a row skipped a `values`-only write's scope check, so it read as allowed where the act is refused (C-B5.4); and no pin for a KeyError that is not an omitted parameter. Round 4 sent.
- **The ACE's call (WP26-decisions):** round 4 is U4b's last. After its delta review U4b gates; a finding round 4 itself introduced is fixed in it, any other fixes forward into a new unit, U4c, opened at once, so U4b's merge holds neither U5, WP29-U2 nor WP27-U4r.

## Wed 30 Dec 2026, 16:41: U0c merged

- **U0c:** gate rc 0 (3,701 passed, 4 skipped, 6 xfailed); `ci/WP26-U0c` green at `886ba288`; merged at `983d57f2`. Every anchor in the examples record now names its symbol and is checked.
- **U4b:** third round done (66 hand lines; the `values`-only KeyError fixed in move and row; `rel` and `posterior` pinned). Its dev merge resolved one import conflict in components.py (code), so it takes a delta review, after it merges dev again for U0c's anchor form.

## Wed 30 Dec 2026, 16:36: U7 merged; U0c at its gate; U4b's third round

- **U7:** gate rc 0 (3,677 passed, 4 skipped, 6 xfailed); `ci/WP26-U7` green at `fece5660`; merged at `cf0a1b11`.
- **U0c:** fresh review PASS; the ACE's addition (a bare anchor outside backticks fails the check) in `c3a3e8ca`, its own delta review PASS. Gate tree on dev after U2 and U7 (`886ba288`): the anchor cells conflicted; resolved in notes only by taking dev's rows and giving each anchor its enclosing symbol (Q6's drifted `Roles.allows` anchor to `Rule`, the malformed `Belief` range to `:105`), U0c's own check green over the result. Full check running.
- **U4b:** the full review of its fix round PASS WITH FIXES (a `values`-only action with an omitted parameter still raised KeyError; pins for `rel` including the update's reads, judged right by the reviewer under C-B5.4, and for `Condition.posterior`). The ACE accepted `Condition.posterior` and the round's size (WP26-decisions). Third round running.

## Wed 30 Dec 2026, 16:30: U7 at its gate; U4b in its fix round; U0c in review

- **U7** (batch 2, F6): fresh review PASS WITH FIXES; the ACE's call: ranges true to each metric (exact metrics 0.0 with a comment; the tank's `time short`, an estimate, a range of a tenth of the required margin, the example's choice). Delta review PASS WITH FIXES (the tank's within check must tell the margin apart); a second delta review PASS. Gate tree on dev after U2 (`fece5660`): the record cells conflicted with U2's; resolved by taking dev's rows and U7's F6 row and re-deriving `declarations.py` anchors (LogRule 270, GameDeclaration 300); notes only, so no delta review. Full check running.
- **U4b:** fresh review PASS WITH FIXES (an omitted parameter refused, not a raw KeyError; the belief against the world in `Belief`'s docstring; two C-P2.6 test forms). The ACE's call (a): `Updates.reads`, refused undeclared, joined into a posterior guard's reads and staleness tokens. Fix round running.
- **U0c** (the examples record's anchors checked against the symbols they name; the ACE's call): built; two stale anchors fixed (Q6 to `Rule`, a malformed `Belief` range). Fresh review running.

## Wed 30 Dec 2026, 16:06: U4a merged; U4b started

- **U4a:** PM13's `c6bfce19` had a fresh delta review of its own (the ACE's call): PASS (red then green; ValueError is the right kind, a caller's error with no move made; nothing else changed). Gate rc 0 (3,650 passed, 4 skipped, 6 xfailed); `ci/WP26-U4a` green at `af1b54f1`. Merged at `9a238bea`; spec/ and tests/ identical to the gated tree.
- **U4b** started (1.2: the posterior, the listing row, the quota pin, Q1's result cell; the run-time refusal moved into spec/; `briefs/wp26-u4b-brief.txt`).

## Wed 30 Dec 2026, 16:01: U4a at its gate

- **U4a** (1.1): fresh review PASS WITH FIXES (a role or stage name as an update's name refused; each update declares its kinds, checked at assembly against the action's writes and the step's scope; the field named `updates`, the records test reading the contracts; the C-P1.12 sweep over every form; `writes` with no state). Delta review PASS WITH FIXES: the run-time refusal still lives in the test kit's actuator, and a stateless `writes` dropped a declared update. By the ACE's calls (WP26-decisions): size 605 with anchors is about 600; the run-time refusal moves into spec/ in U4b, named in its brief; the stateless call now refuses where the action names a move update (PM13's commit `c6bfce19`, 13 lines, test first). Gate running at `af1b54f1`.

## Wed 30 Dec 2026, 15:45: U1b merged

- **The texts' gate:** `scripts/check.sh --full` rc 0 (3,620 passed, 4 skipped, 6 xfailed); `ci/texts-3` green at `fced8721`. Merged into `dev` at `57b3d91f`. R-2 holds: no gated path landed before his review row, and the merged text is the reviewed text but for C-B5's Version and revision line.

## Wed 30 Dec 2026, 15:39: U3 merged; U4a started; U1b at the texts' gate

- **U3:** fix round (a hold refuses as cannot be determined, not a new kind; every examples-record anchor re-derived after merging dev, two pointed at their class lines). Gate rc 0 (3,607 passed, 4 skipped, 6 xfailed); `ci/WP26-U3` green at `72e2f9cc`. Merged at `2e06eacc`.
- **His review of the third sitting** approved all three texts as written (the ACE's record `984f8d30`). U1b merged at its reviewed head `1628b15f` in one gate with WP29-U1 and WP27-U1; each merge's own change to `notes/` and `docs/` is the branch's own, byte for byte, save WP27-U1's C-B5 Version and revision line (0.5 to 0.6). Full check running.
- **U4a** started (1.1: the three updates and each change's kind; the Q1 pins; `briefs/wp26-u4a-brief.txt`).

## Wed 30 Dec 2026, 15:25: U2b merged; U3 started

- **U2b gate:** `scripts/check.sh --full` rc 0 (3,593 passed, 4 skipped, 6 xfailed); `ci/WP26-U2b` green at `23bd4e4d`. Merged into `dev` at `5c772870`; spec and tests identical to the gated tree.
- **U3** started (1.3: a guard's three values with an optional reason, the handler a binding names; Q8 turns, the F1 pins kept; `briefs/wp26-u3-brief.txt`).

## Wed 30 Dec 2026, 15:21: U2b reviewed, at its gate; U1b sent for the sitting

- **U2b** (`4e129af8`, 76 lines): one `granted` helper in the functional form, used by the five examples' lookups and the game's menu; a `"*"`-role case in each comparing test, direct planted tests for eligibility and sensing. Fresh review PASS (`granted` and `Roles.allows` agree on 1,104 cases; three mutations each caught). Gate started.
- **U1b** (`1628b15f`) sent with WP27-U1's and WP29-U1's text for the one sitting.

## Wed 30 Dec 2026, 15:11: U2 merged; U2b started

- **U2 delta review:** PASS WITH FIXES; the one defect (a stage written as a stage and status pair was read as a whole tuple, so a grant at its plain stage was refused) fixed test first at `76088f29`. Paths that call `role_check` or `holds` on a declaration directly skip the assembly check; only test helpers do, and nothing in `spec/` plays a game without `filling`.
- **Gate:** `scripts/check.sh --full` rc 0 (3,530 passed, 4 skipped, 6 xfailed); `ci/WP26-U2` green at `b50a0262`. Merged into `dev` at `c0d2288f` (a merge commit, since dev held the ACE's unpushed `a375ef78`); spec and tests identical to the gated tree.
- **U2b** started: the five functional examples' grant lookups through one helper reading as `Roles.allows` does, with a `"*"`-role case in each comparing test (`briefs/wp26-u2b-brief.txt`).

## Wed 30 Dec 2026, 15:01: U2's fix round done, in delta review

- **Fix round** (`a373b20b`, `2b276547`; 25 spec and 34 test lines): the refused direction in the state-of-play test; C-K1.3's refusals at assembly, through `GameDeclaration.check_grants()` called from `components.filling` (at construction it broke 78 tests that add actions by `replace`); `"*"` refused as a declared role or stage; C-K1.1's plants refused as undeclared stages under a C-K1 message. One existing variant (letters, "bad game") now grants to the declared role `drafter` instead of the undeclared `auditor`. 2,120 passed, 6 xfailed. Nothing of the examples' lookups written: U2b. Delta review started (`briefs/wp26-u2-delta-review-brief.txt`).

## Wed 30 Dec 2026, 14:55: U2 reviewed; fix round started

- **U2 review:** PASS WITH FIXES. All suites green; four of five mutations of `Roles.allows` caught by the new tests (a status that wrongly allows caught only by the wider suites); `holds` and the role check agree on every grant form.
- **Fix round (same builder):** the refused direction in the state-of-play test; the five functional examples' grant lookups made to read a `"*"` role as `Roles.allows` does, with a `"*"`-role variant in each comparing test (the ACE's direction: a defect the ruling exposes); and C-K1.3's assembly refusals, which the review found not met though they are on U2's map row (undeclared role, action or stage; `"*"` reserved as a role or stage name), C-K1.1 if it fits.

## Wed 30 Dec 2026, 14:50: U2 built, in fresh review

- **U2** built at `76978bd3` (88 lines: `Roles.allows`, used by `role_check` and by `GameDeclaration.holds`, which had its own lookup). A grant's "no role" and "no stage" are spelled `"*"`; `None` as a stage still means no case yet (spelling no stage `None` broke 25 tests whose grants use it for no case). Red run 3 failed, 5 passed (the five already held); green 8 passed; the contract, logical, functional, physical and support suites 2,115 passed, 6 xfailed; the F2 pins unchanged.
- **Flagged by the builder, put to the review:** the functional examples keep their own grant lookup that does not read a `"*"` role; the review says whether that is a defect of this change (`briefs/wp26-u2-review-brief.txt`).

## Wed 30 Dec 2026, 14:44: U1 merged at his approved text; U0b merged; U1b to the ACE; U2 started

- **U1 and U0b merged in one gate** (`e7937442`, into `dev` as `90bb2c4e` beside the ACE's records): `check.sh --full` rc=0 (3,516 passed, 4 skipped, 6 xfailed); `ci/WP26-gate-u1` green; `git diff b0ce2f8f <merge> -- notes/mission-2 docs` empty (R-2). U0b's review PASS.
- **U1b** (batch 2, `6477c76e`): C-P3 0.2 (C-P3.5 a change of zero admitted, a rule optional and enforceable; new C-P3.8 no potential required, one provided maps the metrics to the nonnegative reals), C-K4 0.3, *potential* and three potential-consistency lines (the ACE's widening). Delta review PASS WITH FIXES (the zero-change sentence fitted to both rule forms), fixed and checked by the PM. Sent to the ACE for the one sitting with WP27's and WP29's text; dev merged into it.
- **U2 started** (1.4: `Roles`, `role_check`, the F2 pins as checks).

## Wed 30 Dec 2026, 14:22: U0 merged; U1 sent to the ACE for his review

- **U0 merged** (`1162facd`, merged into `dev` beside the ACE's 14:17 rulings row as `b599228f`): `scripts/check.sh --full` rc=0 (3,516 passed, 4 skipped, 6 xfailed); `ci/WP26-U0` green. Review PASS WITH FIXES (the decisions-row match took "Consent" for "sent"; one line no test killed; the Ruled row's form), fixed; delta review PASS WITH FIXES (renumbered parametrize ids only: accepted, no case lost). 351 added lines against about 250, under the cap: accepted.
- **U1 built** (`b0ce2f8f`): review PASS WITH FIXES (two stale Interface sentences, C-P1.10 against C-P1.11, text beyond his options: C-K2.5's scope refusal and C-B5.24's refusal type kept and marked for his sight, "the three kinds are the only ones" cut, C-P1.9 reworded as a citation), then two delta reviews (C-B5.24 back in the action table and to MUST only; C-K2's Refusals field). Sent to the ACE to put to him (R-15). It merges only after his recorded review, with any change he asks reviewed fresh.

## Wed 30 Dec 2026, 14:13: U0 and U1 built, both in fresh review

- **U0** (`b176d4ab`): the batches table's sent cells (`af18d1ab`, `e2bc5b4d`); the check reads each sent request, and its items' index cells, at the sent commit, and a sent request may gain only one Ruled row. 91 passed; red run shown; a raised Version in a scratch copy stays green. 290 added lines against about 250, under the cap.
- **U1** (`37cf7421`): seven contracts raised one minor each (C-P1 0.3, C-P2 0.4, C-P5 0.2, C-K1 0.2, C-K2 0.3, C-B1 0.3, C-B5 0.4); new C-P1.9 to .12, C-B1.12, C-B5.24; lines in world model, rules and role, with the crosswalk; the trace table `WP26-U1-trace.md`. The move's update sits in the world model (C-P1.9), keeping C-P1.4.
- **PM's call:** R-7's greps are empty on U1. The brief's wider grep also hit "estimator" in the crosswalk's ML pipeline note, which predates WP26 and lies outside R-7's set; R-7 governs and the note stays.

## Wed 30 Dec 2026, 14:07: U0 and U1 started

- **Scope:** approved by the ACE at 14:02 (`WP26-decisions.md`); R-9 amended at `cc0e2de7` (a sent request changes only by its Ruled header row), reported to the ACE. All five requests are now sent: request 1 at `af18d1ab`, requests 2 to 5 at `e2bc5b4d` (14:03), so no request has Version cells to raise.
- **Started, in parallel (disjoint files):** U0, the batches table's sent cells and the check that reads each sent request, and its items' index cells, at its sent commit (`briefs/wp26-u0-brief.txt`); U1, batch 1's contract text and glossary lines, with the trace table for his review (`briefs/wp26-u1-brief.txt`). U1 merges only after his recorded review and after U0.
