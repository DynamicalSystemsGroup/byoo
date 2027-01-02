# WP36-K2: trace

The closure table closed, the one command, the records and the closing review (`work-packages/briefs/wp36-k2-brief.txt`, with `wp36-common.txt`). Worktree `../byoo-wt/WP36-K2`, branch `WP36-K2`, cut from `dev` at `3f62f348b`. The first time recorded from `date` was Fri 01 Jan 2027, 23:49:01.

**Stopped at step 1, as the brief says:** two rows hold a stand-in whose reason fits no item of `candidate.md` section 4 (call 3). Steps 3 to 6 wait on the ACE's answer.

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

## Found for step 3, not yet acted on

- **"In part" at the close.** The README's status bullets and 02:39 say a working-in-part or stand-in-in-part row counts as missing at the close, and How the table closes says K2 closes it "when no row reads missing or in part"; 18:04 (3) says K2 cannot close over C-K4's unrun clauses. Fifteen rows read working in part and seven stand-in in part. The brief asks only that no row read missing. Which reading governs is the ACE's.
- **C-B3's status says "Missing: the other four operations' lines (C-B3.16, E5)"**, and S11's "the other four operations' lines (C-B3.16), E5".
- **Rows still pointing at a finished unit:** S8 ("the rest E3"), S9 ("the store behind its interface E3"), C-B1 ("sensors and the platforms' adapters E3"), C-B5 ("C-B5.30's bound E3").
- Every test a test cell names by function or module exists (checked by a script over the cells).

## Checks

Commit and numstat are in the report. Output, at 23:49 to 23:51:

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
