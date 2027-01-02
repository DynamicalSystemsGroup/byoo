# WP40-L1: trace

The guild's friction log (D-3) and the D-4 pages its findings owe (`work-packages/briefs/wp40-l1-brief.txt`, under `wp40-l-common.txt`). Worktree `../byoo-wt/WP40-L1`, branch `WP40-L1`, cut from WP40-G1.3's tip `dcfe9e1ca`, not from dev (the ACE, 23:05). Started Fri 01 Jan 2027, 23:07.

## Read

- **The rules and scope.** `AGENTS.md`; the brief, `wp40-l-common.txt` (with its frozen-list line, added while this unit ran), `wp40-common.txt` and `wp40-g-common.txt`; `WP40-scope-of-work.md` whole (D-3, D-4, R-5, R-6, R-11, good enough, defaults 7, 8 and 15).
- **The game.** The spike whole; `WP40-G1.1-trace.md` (with G1's F-4 to F-12), `WP40-G1.2-trace.md` and `WP40-G1.3-trace.md`, each with its friction notes and its list left for the level above; the README; the level 3 game's coupling, allocation and host.
- **The decisions.** `WP40-decisions.md` at `dcfe9e1ca` whole, and dev's rows from 22:40 to 23:06 (`git show dev:`).
- **The pages and contracts.**
  - The three pages in `trades/` (T1, T2, T5).
  - C-K7 (Version 0.5) and C-K2.3 in `couplings.md`; C-P1.8, C-P2's Interface and invariants, and C-P6 in `parts.md`; C-B2.5 and C-B3's open items in `bindings.md`.
  - The glossary's *coupling* and *oracle*.
  - Trade study S7 (`coupling-slot.md`) and request 6, item 6.7.
  - WP37's ladder (amendments 5 and 6).
- **`spec/`.** `logical/declarations.py::Coupling`; `logical/components.py::_facts` and `::ask`; `functional/base.py::Read`.
- **The candidate.** `candidate.md` section 4 on dev, items 1 to 34.
- **The other games' cases**, each read only, as the PM directed:
  - `WP40-G2.3-trace.md`, notes 24 and 30, at `129c5317f`;
  - WP40-L2's trace, "For L1's page", at `e90663c22`;
  - WP40-L3's friction log, section 6, at `2c88a7202`;
  - WP40-L4's trace, at `3016740a6`.
- **WP40-G1.2b's commit** `e46b6287b`: its numstat only.

No reference clone was opened, no private source was read, and nothing was run against a platform.

## Calls, each with its reason

1. **23:11, the rows.** The 32 F-notes of G1 to G1.3, with level 1's "easy" note, merge into 28 rows:
   - F-1 with F-13 and F-15: one fact, its read, and where it is kept;
   - F-2 with F-5: one limit;
   - F-4 with F-18: one need, before and after T1;
   - F-12 with F-22: two claims at once.

   Each row takes its state at the highest level that met it. F-7's history is kept in its cell, since it moved from rung 1 to rung 0.
2. **23:11, F-27's page.** C-K7.4 requires a fact schema, and no clause gives it a run-time effect. The design record meant it to have one (S7's wrapper, invariant (2)), and no record says that effect was dropped on purpose. Its page is `trades/c-k7-4-fact-schema.md`, for every game that met it (the ACE, 23:05).
3. **23:11, F-7 is *cannot be said*, at rung 0.** A reading cannot move a stage (C-P2, C-B1.12). A declared move guarded by the reading, with a play, meets the need (G1.3 round A). Its page proposes a guide line and no contract text.
4. **23:11, F-6 is a `spec/` lag not yet numbered.** `Read` has no field for a derived kind's inputs (C-P1.8). Item 33 covers the declaration's form, not the reading, so the page lists the lag for the ACE's numbering: either a new item, or part of 33.
5. **23:14, L3's case (PM15's message).** The media outlet's `TWO_RECORDS` read a value outside its schema as false. This is section 4 of the fact-schema page, and criterion 1 names it.
6. **23:15, L2's case (PM15's message).** The crate relay's empty mail and its `(6, "x")` road passed the kind's shape, then gave a code failure blamed on the coupling. This fills the marked place in section 3. Its added point, that a pipeline's length is not a shape, became criterion 6. L2 offered two readings, and the pick (a) is one of them: the one that leaves the answer to the coupling.
7. **23:16, the ACE's rule on kinds (PM15's message).** The kind judges the contract.
   - Rows 4, 5, 20, 21 and 23, where the designer worked around a `spec/` lag, become *said with effort*.
   - Rows 12 and 27, declared as the contract says with nothing worked around, become *said plainly*.
   - Each keeps its base defect in "where it went", and only F-27 stays a *defect*.
   - The F-6 page's status was reworded to match.
8. **23:18, L4's case (PM15's message).** The firm's conflict check is section 5 of the fact-schema page. Its `matters` of `5` raised, and `"bolting"` matched by substring. So all four games with a coupling re-apply the schema by hand. The alternatives are now sections 6 to 9.
9. **The allocation section (R-5).** It covers taking work, crediting it and distributing, each with the rows that carry or strain it, judged against the 16:52 row and the spike's S04 and S15.
10. **The levels' change (R-11).** Each level is measured against the tree it was cut from. No edit was forced below: G1.2 and G1.3 each leave the level below unchanged by `git diff --stat`. L1b's edit to level 1 came from the guide's defect (T3), not from a level above. G1.2b's fix to level 2 (base defect 34) lands beside this tree and was not forced by level 3.
11. **Pending: G1.3b's four notes.** These are H7 and non-code recognition, the fake-account review, and H4's and H5's declines. They are left out and named as pending in the log, as the brief says.

## Pages written or cited

- **Written:**
  - `notes/mission-3/games/trades/c-k7-4-fact-schema.md` (C-K7.4; the guild's, the supply chain's, the media outlet's and the firm's cases);
  - `c-p2-stage-by-reading.md` (F-7, rung 0);
  - `c-p1-8-derived-inputs.md` (F-6, a `spec/` lag for numbering).
- **Cited:** `c-p2-6-actor.md` (T1, row 4); `c-p2-6-prior.md` (T2, row 1); `update-inputs.md` (T5, row 23).
- **Base defects cited:** 12, 16, 18, 21, 22, 29 and 30.

## For the ACE

- **C-K7.4's silence** (page, section 7). The proposed sentence and test form move C-K7 from Version 0.5 to 0.6. The call is the ACE's. It changes some decisions but no read set, so by T5's test it may be his.
- **Two `spec/` lines for numbering:**
  - a derived kind's reading carries no inputs (F-6, possibly under item 33);
  - if the C-K7.4 text is ruled, a coupling's fact schema is never applied.
- **A guide line** for the designer's page (F-7), if the ACE wants a T unit to add it. Under the frozen list it may instead stay a page note.

## Checks

Run after `git add`.

```text
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in <byoo>/spec, <byoo>/tests, <byoo>/notes/mission-2/architecture/contracts, <byoo>/notes/mission-3, <byoo>/notes/directions (13 terms, 43 allowed hits)
$ grep -n -i -w -f <(the terms file's words) <the five files>
(no hit)
$ uv run --frozen ruff format --check notes/mission-3/games/guild notes/mission-3/games/trades
16 files already formatted
$ uv run --frozen pytest -q tests/scripts/test_no_local_paths.py
2 passed in 0.80s
$ git diff --exit-code $(git merge-base origin/dev HEAD) -- spec tests MISSION-3.md pyproject.toml uv.lock ':!tests/guides'
(empty; exit 0)
$ git diff --cached --numstat
66	0	notes/mission-3/games/guild/friction.md
104	0	notes/mission-3/games/trades/c-k7-4-fact-schema.md
23	0	notes/mission-3/games/trades/c-p1-8-derived-inputs.md
32	0	notes/mission-3/games/trades/c-p2-stage-by-reading.md
70	0	work-packages/WP40-L1-trace.md
```

The count: 225 lines of documents (the log 66, the pages 104, 23 and 32), with this trace beside. Run at 23:18.

## Round A: G1.3b's notes (PM15's message, from 23:19)

Read: `git show WP40-G1.3b:work-packages/WP40-G1.3b-trace.md` (`bb5f2003d`), its friction notes and its list left for L1; `git diff --numstat dcfe9e1ca bb5f2003d` over the guild folder.

- **Rows 29 to 34** take F-33 to F-38.
  - F-33 (H7), F-37 (a sanction cannot bar a claim, contract plain, `spec/` lagging: base defects 15 and 18) and F-38 (the declines; base defect 3) are *said plainly*.
  - F-35 and F-36 are *said with effort*. F-36 is base defect 31. F-35 (a lone receipt) is sent to the PM for the ACE's numbering, with no page, under the frozen list.
- **F-34's kind is pending**, as the PM directed: the G1.3b review may change its rung. Its row gives G1.3b's reading (*cannot be said*, rung 2), and its page waits on the rung.
- **The log's header, pending line, sum and allocation section** now carry them. Row 30 (a second payout admitted while the first awaits confirmation) is the most serious strain on allocation. The stale-weights split and a second distribution in one cycle stay untaken, since G1.3b's brief left them out.
- **The levels' change** gains G1.3b's edit to level 3 itself (the game +112 −17, tests +80 −1, the README +41 −22). No line of levels 1 or 2 is edited.

The line for the ACE to number (F-35):

> **A receipt reaches the game only with a request** (WP40-G1.3b's F-35, WP40-L1): C-B5.27 and C-B5.34 make a receipt a signal that clears at its own sequence index, but `spec/`'s resolve takes receipts only beside a request, so a rig carries a lone receipt on a move that writes nothing.

Checks after `git add`: vocabulary clean (13 terms, 43 allowed hits) and the hand grep finds nothing; `ruff format --check` on the guild and trades folders reports 16 files already formatted; `test_no_local_paths` 2 passed; R-9's diff is empty, exit 0. Round A's count is `friction.md` 12 added and 6 removed, 18 in all, under the 60 stop, with this trace beside.

## Review round A (PM15's message, from 23:27)

The fresh review passed with fixes, and the ACE applied the C-K7.4 text word for word as C-K7.4 0.6 (23:20; base defect 35). Applied, each as sent:

- **The log.**
  - (a) A "not rows" line lists the game's own crashes that reviews found and fixed.
  - (b) F-7 is now said with effort (rung 0, a guide line), its history kept in the row.
  - (e) F-6 went to base defect 33 (widened, 23:20).
  - (f) F-27 went to C-K7.4 0.6 and base defect 35, with G1.3's grading kept in the row.
  - F-34 is now said plainly, through G1.3b's `none_pending` guard (C-B5.16 with C-B5.14), and the pending line, the strain sentence and the judgement follow it.
  - F-37 gives both faces.
  - F-35's number is to come.
  - The kinds paragraph carries the rung rule.
  - (c) The sum, recounted from the rows by script: 34 rows, 17 said plainly, 16 said with effort, 0 cannot be said, 1 defect.
- **The pages.**
  - (d) The F-7 page's status.
  - (e) The F-6 page says it joined defect 33.
  - (g) `SUBS` is the processor's subscription statuses.
  - (h) The firm's case is restated as a schema looser than what answers needs.
  - (i) The form test drops only where the schema carries the whole form.
  - (j) Applied as written, C-K7.4 0.6, base defect 35.
  - (k) The missing separator.

Checks after `git add`: the vocabulary check is clean (13 terms, 43 allowed hits), and the hand grep finds nothing. `ruff format --check` reports 16 files already formatted. `test_no_local_paths` gives 2 passed, and R-9's diff is empty (exit 0). The round's count is 46 lines of documents (`friction.md` 13 added and 11 removed, the fact-schema page 9 and 9, and the other two pages 1 and 1 each), under the 60 stop, with this trace beside.

## Round B (PM15's message, from 23:28)

F-35's "where it went" now reads base defect 36 (`Evaluator.resolve` refuses a receipt with no request, against C-B5.27, C-B5.31 and C-B5.34). The pending line records the ACE's confirmation of F-34 as said plainly. Base defect 16's widening (`settle`'s TypeError on a Receipt whose case is a list) needs no row change, since row 12 already cites 16.
