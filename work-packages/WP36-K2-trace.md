# WP36-K2: trace

The closure table closed, the one command, the records and the closing review (`work-packages/briefs/wp36-k2-brief.txt`, with `wp36-common.txt`). Worktree `../byoo-wt/WP36-K2`, branch `WP36-K2`, cut from `dev` at `3f62f348b`. The first time recorded from `date` was Fri 01 Jan 2027, 23:49:01.

**Stopped at step 1, as the brief says:** two rows hold a stand-in whose reason fits no item of `candidate.md` section 4 (call 3). **Round 2** (the PM's message after the ACE's calls of 23:51) is stopped again, at the in-part citations (call 12). Steps 4 to 6 wait.

## Read

`AGENTS.md`; the two briefs; `WP36-scope-of-work.md` (D-1, D-3, D-6, R-1 to R-10, Good enough); `WP36-decisions.md` (in full 02:39, 17:01, 18:04, 19:07, 19:11, 20:38, 23:45, 23:46; the rest by title); `notes/mission-3/design/candidate.md` section 4; the closure README (every row, the counts, the gaps, the base defects, How the table closes); `notes/mission-3/conftest.py`; the fishery README's head. No private source was opened; no reference clone was run; no node was started.

## Calls, each with its reason

1. **The test reads the table as data.** `fishery/tests/test_table.py` parses the table's 41 rows and section 4's items (base defects by their list numbers, the N items by their bullets, and the named inputs the brief lists, each found in section 4's text, with every O item there). A row's status cell is checked, since that is where a stand-in's reason stands. It lives in the closure's own tests (R-7) and needs no pin, so it is not in the notes conftest's `PINNED`.
2. **"Holds a stand-in" is read broadly:** a status cell containing "stand-in" or "stands in", not only one that starts with it, so a working-in-part row with a stand-in part (S3, C-K3) must cite too. Every number a row cites must be in the list, whatever its status, and a citation such as WP37-N1 or G-N2 is not read as an N item.
3. **Red first, on the table as it stood:** 8 rows caught, each "a stand-in citing no section 4 item": S3, S4, C-P1, C-P2, C-K3, C-B1, C-B4, C-B5. The synthetic cases pass: a row citing nothing, base defect 37, N9, or 40 beside 19, each fails.
4. **Six of the eight get the item their reason names:** S3 and C-K3, G1, base defect 12 (C-K3's E1a-G2 also 13); C-P1, as S1, 33 with 13; C-P2, as S2, 33 and 32 with 13; C-B1, default 3's emulated world, N1; C-B5, its stand-in on E1c's fills, 32. C-K4 cites 12 beside its G1 (it passed only on the clause id C-K4.3, call 7).
5. **Two left, stopped:** C-B4's reason is that no credential may be used (02:39), and S4's stand-in part is C-B4's authority. N1 names the chat, repository and document-store hookups only; base defect 11 is the base lacking the file authority C-B4 allows for tests and local use, and fixing it would leave the closure's authority a stand-in for an identity provider. Neither is the reason the row names, so no number is coined. Options for the ACE: (a) N1 widened to name the identity authority (an emulated authority; connecting a live identity provider is the custodian's, at deployment); (b) a new N item for it; (c) base defect 11 taken as the row's item.
6. **The counts line is pinned too**, from the rows: 6 / 15 / 7 / 13 / 0, as the line reads. Unchanged by the six citations.
7. **A looseness, for the reviewer:** the named input C-K4.3 is also a clause id, so any row naming that clause counts as citing it. The brief lists it as a named input; the test keeps it.

## Round 2: the ACE's calls of 23:51

8. **Merged dev** (`git merge --no-ff dev`, `8610e2602`) for the widened N1. C-B4 and S4 cite N1.
9. **The close rule reworded** in the status bullets and How the table closes: no row reads missing, and an in-part row names exactly what is not run and cites its item, citing 23:51 as revising 02:39 and 18:04 (3).
10. **The test extended:** a row whose status reads in part cites an item too. Red first on 10 rows: S5, S7, S8, S9, S11, C-P3, C-P5, C-K1, C-K2, C-K7.
11. **Cited from each row's own reason:** C-P3, as S3, 12; C-K2, E1a-G2, 13; S5, version 2 standing in (the C-B3 row), 27; S7 and C-K7, C-B5.4's kept answer, 23, and the timeout, C8h's build (a named input of section 4's other phase 4 inputs, added to the test's list). The stale pointers made true: S8 and S9 name the hookup rows' tests and what is not run; S11 and C-B3 name the four operations' lines as not run; C-B1 names the hookup rows; C-B5.30's bound is C-P4.11's wait, standing in until the clock item.
12. **Stopped: five in-part rows fit no item.** S8: a declared fusion (C-P1.9; gap 13, WP35's M4; section 4 does not list M4). S9: `HeldState` behind a store's interface, not built. S11 (and C-B3's same clause): the adapter hands no line to a sink for its four other operations (C-B3.16), though `spec/` gives those lines. C-P5: C-P5.1's list of roles (S4 F3, no list on `Roles`) and C-P5.6's refusal, not run. C-K1: C-K1.1's and C-K1.2's refusals at assembly (`spec/`'s `check_grants` makes C-K1.1's) and the confirm steps' grants, not run.
13. **Rows that pass on one citation but list unrun clauses no item covers** (the test is row-level): S1 (C-P1.1, C-P1.4, C-P1.5, C-P1.7, C-P1.13), S2 (C-P2.1's three stages, C-P2.2, C-P2.3's refusal, C-P2.4, C-P2.9, C-P2.11), S4 (the list of roles), S7 and C-K7 (C-K7.2's cannot be determined, C-K7.3, C-K7.5's two cases, C-K7.8), C-P4 (C-P4.10's precedence and refusals), C-K4 (C-K4.1, C-K4.2, C-K4.4 to C-K4.6, C-K4.8, C-K4.9, C-K4.7's cases), C-B1 (the hookup rows' not-built items), C-B2 (C-B2.5's unreachable engine, C-B2.7 varied), C-B3 (the four lines), C-B5 (C-B5.2's no identity kept, C-B5.20 for a conformance finding). Most are clauses the rig could run, not base defects.

## Found for step 3 (round 1), acted on in round 2

- **"In part" at the close.** The README's status bullets and 02:39 say a working-in-part or stand-in-in-part row counts as missing at the close, and How the table closes says K2 closes it "when no row reads missing or in part"; 18:04 (3) says K2 cannot close over C-K4's unrun clauses. Fifteen rows read working in part and seven stand-in in part. The brief asks only that no row read missing. Which reading governs is the ACE's.
- **C-B3's status says "Missing: the other four operations' lines (C-B3.16, E5)"**, and S11's "the other four operations' lines (C-B3.16), E5".
- **Rows still pointing at a finished unit:** S8 ("the rest E3"), S9 ("the store behind its interface E3"), C-B1 ("sensors and the platforms' adapters E3"), C-B5 ("C-B5.30's bound E3").
- Every test a test cell names by function or module exists (checked by a script over the cells).

## Checks

Commit and numstat are in the report. Round 2's table test, at 23:54:58: 1 failed, 13 passed, the five rows of call 12. Round 1's output, at 23:49 to 23:51:

```text
$ uv run --frozen pytest notes/mission-3/closure/fishery/tests/test_table.py -q   (before call 4)
FAILED ...::test_every_stand_in_row_cites_its_phase_4_item
  S3 metrics, S4 roles, C-P1 world model, C-P2 rules, C-K3 domain and metric,
  C-B1 domain adapter, C-B4 identity and role authority, C-B5 adapter and action contract:
  a stand-in citing no section 4 item
$ uv run --frozen pytest notes/mission-3/closure/fishery/tests/test_table.py -q   (after call 4)
E         +     'S4 roles: a stand-in citing no section 4 item',
E         +     'C-B4 identity and role authority: a stand-in citing no section 4 item',
FAILED notes/mission-3/closure/fishery/tests/test_table.py::test_every_stand_in_row_cites_its_phase_4_item
1 failed, 11 passed in 0.04s
$ uv run --frozen ruff format --check notes/mission-3/closure
37 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure/fishery/tests/test_table.py
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
```
