# WP36-K2: trace

The closure table closed, the one command, the records and the closing review (`work-packages/briefs/wp36-k2-brief.txt`, with `wp36-common.txt`). Worktree `../byoo-wt/WP36-K2`, branch `WP36-K2`, cut from `dev` at `3f62f348b`. The first time recorded from `date` was Fri 01 Jan 2027, 23:49:01.

**Stopped at step 1, as the brief says:** two rows hold a stand-in whose reason fits no item of `candidate.md` section 4 (call 3). **Round 2** (the PM's message after the ACE's calls of 23:51) is stopped again, at the in-part citations (call 12). **Round 3** (the ACE's option (A), N6) cites every Not run list and does steps 4 to 6 (calls 14 to 19).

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

## Round 3: N6, the one command, the records

14. **Merged dev with N6.** I first ran `git fetch` in the worktree and merged `origin/dev` (`20e6d968a`), before the PM's correction arrived; the fetch updated the shared remote-tracking refs. Local `dev` was the same commit (`eb5c7a6d7`), so `git merge --no-ff dev` was already up to date, and `grep -n "N6" notes/mission-3/design/candidate.md` finds it at line 114.
15. **The test checks every Not run list** (a status's "not run" to the sentence's end, "cannot run" included) for a cited item, beside the row-level check. Red first, on the table after round 2: 18 faults, 13 of them the new check's, on S1, S2, S8, S9, S11, C-P1, C-P2, Fourth-form rules, C-P4, C-P5, C-K1, C-B2 and C-B3.
16. **Each list cites N6 with its exact clauses, and a base defect where `spec/` is the reason:** S1 (33 for C-P1.8), C-P1 (33), C-P2 (32), Fourth-form rules (14, the fourth form `spec/` lacks); N6 alone on S2, S8, S9, S11, C-P4, C-P5 (C-P5.6, and C-P5.1's list beside the declaration), C-K1 (C-K1.1, made by `check_grants` and not run, C-K1.2, the confirm steps' grants), C-B2, C-B3; and on the lists that passed only loosely or on another item: S4's list of roles, S7 and C-K7 (C-K7.2, C-K7.3, C-K7.5, C-K7.8), C-K4 (it passed only on the clause id C-K4.3), C-B1 (the hookup rows' not-built items), C-B5 (C-B5.2, C-B5.20). Green at 23:59:21: 16 passed (the section's N items now 1 to 6). Commit `74693ebb8`.
17. **The one command (D-3):** `uv run --frozen --group roundtrip --with mcp==2.4.1 --with click==8.5.1 pytest -p no:cacheprovider notes/mission-3/closure -v`, with `PYTHONDONTWRITEBYTECODE=1`, run once in the background to a file in the session's scratch folder, no other node running (checked by `pgrep`). 307 collected; **307 passed in 448.99s, exit status 0**, 23:59:47 to 00:07:18. Pasted whole in `fishery/README.md`, section K2, with the header's two machine paths replaced by named placeholders (the repository is public; `test_no_local_paths`); no earlier run replaced.
18. **The records (D-6):** `WP36-progress.md` written from `git log --first-parent dev` and the decisions file, one row per gate carrying a WP36 unit, and K2's; WP36's INDEX row keeps its state and lists the units. No decisions row written.
19. **Size, before committing (the PM's 60 rule):** the round's content beyond the pasted run and this trace is about 86 lines: the citations and test, 50 (committed in `74693ebb8`, under 60 when made), and steps 4 to 6, 36 (the README's K2 section 14, the progress record 20, INDEX 2). So it passes 60, and the 36 were left uncommitted for the PM's word; on it, they were committed in `eaebd23a2` (the unit's own steps, not a fix round, the PM ruled).

## Round A: the fresh review's exactness fixes

20. **Merged dev** (`dfaba9cc2`, no fetch) for the ACE's rulings: base defect 33 widened to name S3's vector version and the list of roles, and N6 naming C-B1's test forms against the reference hookups, N1 keeping what needs a live platform. INDEX's conflict resolved by row: WP36's row ours, WP37's dev's.
21. **The test (item 10):** named inputs matched as whole tokens, and clause-shaped names (C-K4.3, C-B5.38) left out of a Not run list's citation. Red first at 00:18:21, the two new cases failing (a planted "WF-4" passing as F-4; a Not run list citing only C-K4.3); green at 00:18:30, 18 passed.
22. **Each list made exact, each addition checked unrun by grepping the closure's tests:** S1 (C-P1.9's fusion and planted names, C-P1.10 to C-P1.12), S2 (C-P2.5's definition refusal and guards that cannot be determined, C-P2.6's each input varied: no test names them), S3 and C-P3 (C-P3.2, C-P3.5's elementwise form, its switches declared off in turn, and a game with metrics and no rule (round B's wording), C-P3.6 to C-P3.8; the version, base defect 33), S4 and C-P5 (C-P5.5, C-P5.6; the list, base defect 33), S5 (as the C-B3 and C-P4 rows), S7 and C-K7 (C-K7.4's state-check half, base defect 35; C-K7.5's unreachable stub), C-K1 (C-K1.3's undeclared stage and planted denial, C-K1.4's planted refusals, C-K1.8; `test_c_k1_3_every_action_has_a_declared_grant` named in the test cell), C-K2 (C-K2.2, C-K2.4, C-K2.6 to C-K2.10; C-K2.5's scope refusal is E1a's test), C-K3 (C-K3.4, C-K3.5, C-K3.7, C-K3.8). C-B5's Not run moved to its status cell, with C-B5.14 and C-B5.31 added (no closure code or test names them; gaps 11 and 12), the key base defect 5. C-B1 sorted: N6 for its test forms, N1 for the live-platform items. Gaps 10 to 13 point to their rows, not E3. No marker for 33 is left: the ACE numbered both.
23. **RT-P and RT-G's named tests, `-v`** (item 8), run once, no other node running, by `PYTHONDONTWRITEBYTECODE=1 uv run --frozen --group roundtrip pytest -p no:cacheprovider notes/mission-3/research/reuse/roundtrip/tests/test_profile.py notes/mission-3/research/reuse/roundtrip/tests/test_gaps.py -v`; the session header's machine lines left out:

```text
start Sat Jan  2 00:19:33 EST 2027
============================= test session starts ==============================
collecting ... collected 8 items

notes/mission-3/research/reuse/roundtrip/tests/test_profile.py::test_r5_no_gas_a_large_and_a_small_transaction_neither_refused_nor_reordered PASSED [ 12%]
notes/mission-3/research/reuse/roundtrip/tests/test_profile.py::test_r6_each_request_its_own_block_and_no_block_while_idle_but_the_proof_block PASSED [ 25%]
notes/mission-3/research/reuse/roundtrip/tests/test_profile.py::test_r7_one_validator PASSED [ 37%]
notes/mission-3/research/reuse/roundtrip/tests/test_profile.py::test_r8_under_a_count_rule_block_order_is_submission_order PASSED [ 50%]
notes/mission-3/research/reuse/roundtrip/tests/test_profile.py::test_f2_a_byte_identical_repeat_reaches_the_application PASSED [ 62%]
notes/mission-3/research/reuse/roundtrip/tests/test_gaps.py::test_p4_readings_enter_apart_and_combine_only_by_a_declared_fusion PASSED [ 75%]
notes/mission-3/research/reuse/roundtrip/tests/test_gaps.py::test_l6_a_refusal_at_entry_is_in_no_block_and_its_link_is_lost_on_a_replay PASSED [ 87%]
notes/mission-3/research/reuse/roundtrip/tests/test_gaps.py::test_l7_after_an_idle_spell_the_block_time_predates_the_request_it_carries PASSED [100%]

============================== 8 passed in 36.73s ==============================
exit status 0
end Sat Jan  2 00:20:10 EST 2027
```

## R-1 to R-10, for the closing review

- **R-1:** 41 rows: S1 to S13; the engine slot's two fillings; PC3; C-P1 to C-P6, C-K1 to C-K7, C-B1 to C-B5; the three hookups; and four rows the units added (Fourth-form rules, Several rules per action, Replay through the actuator worker, T2). The cross-check against the design README and WP32's and WP34's calls is the reviewer's.
- **R-2:** counts from the rows, 6 working, 15 working in part, 7 stand-in in part, 13 stand-in, 0 missing, pinned by `test_the_counts_line_is_the_rows_recounted`; every stand-in, in-part row and Not run list cites its section 4 item (`test_table.py`, 16 passed); every test a test cell names exists (round 1's script).
- **R-3, R-4:** the one command, 307 passed (call 17); the comparisons are the units' pasted runs above it in `fishery/README.md`.
- **R-5:** `git diff --exit-code eb5c7a6d7 -- uv.lock pyproject.toml` (the merge base, `git merge-base origin/dev HEAD`): no output, exit 0.
- **R-6:** the five pages under `trades/`; the reopened trades and flips are the units' records.
- **R-7:** `git diff --exit-code eb5c7a6d7 -- notes/mission-2 notes/mission-3/design spec tests scripts docs/vocabulary MISSION-3.md`: no output, exit 0 (N6 and the widened N1 came from dev, the ACE's commits).
- **R-8:** `grep -rnE '([0-9]{1,3}\.){3}[0-9]{1,3}' notes/mission-3/closure | grep -v '127\.0\.0\.1'`: empty (exit 1); `grep -rnoE 'v0\.[0-9]+\.[0-9]+' notes/mission-3/closure | grep -v 'v0\.38\.17'`: empty (exit 1). Both after the paste.
- **R-9:** `closure/README.md` and `fishery/README.md` each say the code is phase 3 proof, not the base (02:21); the harness is imported.
- **R-10:** at 00:07:41, `uv run --frozen ruff format --check notes/mission-3/closure`: 37 files already formatted; `uv run --frozen ruff check --no-force-exclude notes/mission-3/closure`: All checks passed!; `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure`: no listed word (13 terms, 0 allowed hits); `tests/scripts/test_no_local_paths.py` after staging: in the report.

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
