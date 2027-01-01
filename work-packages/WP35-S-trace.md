# WP35-S trace: the summary, as a documents-only draft

Unit S (PM15's brief `work-packages/briefs/wp35-s-brief.txt`; `WP35-decisions.md`, Fri 01 Jan 2027, 05:54): the matrix (D-3) and the summary (D-6). Branch WP35-S, cut from dev at `91619124b`, in its own worktree. Started Fri 01 Jan 2027, 05:58. Documents only: no code, no node, no harness file.

## Read

- `AGENTS.md` (Rules); the briefs `wp35-common.txt`, `wp35-s-brief.txt`, and, for the places left open, `wp35-c7-brief.txt`, `wp35-c7b-brief.txt`, `wp35-c8-brief.txt`; `WP35-scope-of-work.md` whole; `WP35-decisions.md`, every row's title and the rows of 02:37, 04:23, 04:41, 04:48, 05:01, 05:18, 05:22, 05:29, 05:45, 05:52 and 05:54 in full; the glossary's section 8.
- The nine fragments, `coverage/matrix-c1.md`, `-c2`, `-c3a`, `-c3b`, `-C4a`, `-C4b`, `-c5`, `-c6`, `-m7d`: heads, tables, findings and trades (the pasted runs are linked, not re-read line by line); `coverage/README.md`.
- `roundtrip/findings.md`, F-1 to F-15 whole.
- The mitigation pages, whole but for prior-art tables: `profile.md`, `worker.md`, `refusals.md`, `readings.md`, `time.md`, `fourth-form.md`, `credentials.md`, `entries.md`, `replay.md`.
- The packet, `notes/mission-3/design/whole-design-review.md`: its "In short", section 1's L-4 and L-5, section 3 (H7 to H16), section 4 (V13 and the phase 4 inputs).
- The contracts' clause ids, by the script below; `README.md` section 5 (the refusal types) for R-2's refusals; `parts.md` C-P6.5 and C-P6.6.
- No public source was needed: every line cites the pages, which cite theirs. No private source was opened.

## Calls

1. **A row per clause, or per aspect where a fragment splits a clause** (for example C-P1.9's three updates, its fusion and the move's time). Reason: one status a row, so the totals count what the fragments recorded; a clause with one status in every fragment is one row.
2. **Where fragments differ on one aspect, one row shows both and names the evidence that decides it**: C-B3.8's chain (C3b reaches it; C2 did not), C-B5.3 (M7d, built later on C2's option (a)), C-B5.26 for another actor (C5's later run), C-B5.29 (C3b's and C6's entry paths), C-P6.6 (M7d). Reason: the brief.
3. **C-B5.3 is counted as differs, the known `spec/` gap**, though M7d records passes: its lines differ from the base in 5 of 37 rows, and the brief puts such rows under differs with their phase 4 input. The row says the node conforms.
4. **C5's two clock rows are counted as differs (F-7)**, with the pass on the clock item's stand-in in the same cell, as C5's count line has them.
5. **Stand-in** is used for the rows that pass on M6's application only (C-B5.35, C-P3.5's and C-K4.7's fourth form, C-P4.13), as the packet calls that application a stand-in in the closure table.
6. **F-13's row keeps C6's differs**; M7f's proof and the closure row of 05:52 are named as later evidence outside the fragments, since no fragment has rerun it (C8 will).
7. **R-2's one hole** is the worker on four games, C6's "not yet run, at the gate", assigned to C8's first item; refusals of each kind are read against the contracts' section 5 types across C2, C3a, C4a, C4b and C6.
8. **The summary's gap list is seventeen lines** (F-1 to F-15, L-4, L-5), as R-5 and the brief name them, followed by the twenty gaps the pages found and traded under 02:22, so R-9's list is whole.
9. **The proposed contract text is copied from the pages by a script** (line ranges of `profile.md`, `worker.md`, `readings.md`, `fourth-form.md`, `entries.md`, `replay.md`), and a second script checked each of the 14 quoted lines is a substring of its page: 0 not found. (e)'s text is marked conditional on his preferring (e) (V13).
10. **Readings for his sight with no text are listed apart** (H7, H8, H11, H12, H14, C-B1.2's reading, the nonce's expiry state, Proposition 3's repair), since they are not proposed text.

## Checks

R-3 and the totals, by a script kept in the session's scratch and not committed: it takes every clause id in the first column of the matrix's table, checks it against the ids written in the five contracts files, and counts the rows by the bold status word. Run Fri 01 Jan 2027, 06:01 and again 06:03:

```text
rows 90 {'passes': 60, 'cannot run': 15, 'differs': 11, 'stand-in': 4} clause ids 77, found 77, missing []
```

Run Fri 01 Jan 2027, 06:03, in the worktree:

- `uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip/coverage notes/mission-3/research/mitigations`: 73 files already formatted.
- `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base <folder>`: no listed word in either folder (13 terms, 0 allowed hits); with `--allow scripts/vocabulary-prose-allow.txt` over the default tree: no listed word (13 terms, 43 allowed hits). Section 8 read by eye in both documents and this trace: "world model" and "system of record" are the only near words, each a glossary term.
- `uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/scripts/test_research_record.py tests/scripts/test_record_pointers.py -q`: 206 passed.

## Size

`coverage/matrix.md` 158 lines and `mitigations/README.md` 142, with this trace; under the 600-line stop.

## The fresh review's fixes (PM15), Fri 01 Jan 2027, from 06:05

1. A cost column in the summary's seventeen gap rows, each taken from its page's options table or mitigation (the section given in the cell).
2. The "On the engine" cell points to section 4's text for L-4 (1), F-3 (2) P-1, F-9 (2) P-2 and P-4, F-11 (2) P-3, F-5 (3), F-8 (4), F-14 (5) and F-13 (6).
3. The matrix's totals moved above its rows, with the 11 differing rows listed by clause and finding.
4. Section 5 gains V13's reading of "at its own index" (`replay.md` §6); phase 4 input 3 gains the packet's rule-bound write clause; the R-9 default moved from the opening paragraph to section 8.
5. F-13's matrix row leads with its closure on the default (g) by M7f, awaiting C8's rerun; still counted as differs.

Checks, 06:08: the R-3 script (reading rows up to R-2 now the totals lead), `rows 90 {'passes': 60, 'cannot run': 15, 'differs': 11, 'stand-in': 4} clause ids 77, found 77, missing []`; `ruff format --check` on both folders and this trace, 74 files already formatted; the vocabulary check, no listed word in either folder (0 allowed hits) and over the default tree with the allow file (43 allowed hits); section 8 by eye; `test_no_local_paths`, `test_research_record`, `test_record_pointers`: 206 passed.
- Fri 01 Jan 2027 06:09: the delta review's two wording fixes applied by the PM: F-1's cost reads as falling behind the patches, ten now; F-13's pointer reads "text only if he prefers (e)".

## S2: the summary brought up to date, and the observations traded

PM15's brief `work-packages/briefs/wp35-s2-brief.txt` (`WP35-decisions.md`, 13:17, on the ACE's order of 13:15). Dev was already merged into WP35-S (`5ae15c3c4`). Started Fri 01 Jan 2027, 13:23. Documents only: `coverage/matrix.md`, `mitigations/README.md`, `work-packages/WP35-findings.md` and this trace. No code, no node, no harness file.

### Read

- `AGENTS.md`; `wp35-common.txt`; `WP35-scope-of-work.md` (D-3, D-5, D-6, R-2, R-3, R-5, R-7 to R-9); in `WP35-decisions.md`, the rows of 09:24, 09:55 and 09:56, and every row from 11:20 to 13:17; `board.md`'s WP35 line.
- The ten fragments merged since the draft, `matrix-c7.md`, `-c7b` to `-c7h`, `-c8`, `-c8b`: their heads, rows, notes and counts, and the summary lines of their pasted runs. The draft's `matrix.md` and `README.md`, and `WP35-findings.md`.
- WP28-G5b's proposal, `notes/mission-3/design/proposals/bare-game-actuator.md`, at the branch WP28-G5b (`git show`, in byoo's own checkout; unmerged): its findings 1 and 2 and its phase 4 input. `WP28-decisions.md`, 12:25 to 12:50.
- `credentials.md` §7 (G-C1's (ii)); `replay.md` §3 (the cost of (g)).
- For the crash check, read only: `coverage/carrier.py` (`attested`, `_past`, `check_tx`, `tagged_only`, `carrying`, `peeled`, `finalize_block`, `_link`), `coverage/c8.py` (ProcessProposal, FinalizeBlock), and `spec/functional/base.py`'s `supplied` with its callers in `spec/`.
- The glossary's section 8.
- No public source was needed: every line cites a record. No private source was opened.

### Calls

1. **The draft's call 3, applied throughout.** A row where the node conforms and the base differs by a known `spec/` gap counts as differs: C-B3.8, C-B5.29, C-B5.33 and C-P1.9 now, as C-B5.3 did in the draft. The totals name these five apart from the four that differ on the node's side.
2. **A row a later fragment closed takes the later status, and names what the earlier ones recorded:** C-B4.4, C-B5.6, C-B5.7's log step, C-B3.8's F-6, C-B1.15, C-B5.34's stray receipt, C-B5.16's growth, and C-B5.29's proposal side. This is the draft's call 2.
3. **C-B5.16's restart is two rows.** WP33's worker as it stands differs (F-13's layer 2, as C7 to C7d record). The worker on (g) passes (C7b's `replay_g.py` runs, C8, C8b). Both paths stand in the fragments.
4. **Three fragment rows with no clause id** (C7c's tagging rule, C7b's re-pinned proofs, C7e's clock item) are named in the matrix's new section, not made rows, so R-3 holds.
5. **"14 with a limit"** (the fresh review's fix). C-P4.6 drops its limit, since it is now both paths; the new C-B5.34, C-B1.14, C-B5.16 row adds one (the node side only), and the C-B5.2 resent-tag row adds one (an untested pruned resend).
6. **The brief's "13:05" row.** `WP35-decisions.md` holds the ACE's correction of the 12:38 row at 12:46, and the board is corrected to 12:46; the summary cites 12:46.
7. **The base defects are the summary's section 8,** so the hand-overs become 9 and "still to come" 10. A search of `notes/` and `work-packages/` found no page citing those section numbers.
8. **Section 3 gains three gaps, each closed in a coverage unit:** C7e's tag domain and C8's two. The expiry window is F-2's trigger 1, not a new gap.
9. **The trade uses the brief's three options.** The 09:55 rule was checked on each observation by reading it and the code it names; nothing was run. O-12 is picked as a fix, though no one can reach it, not even a second validator. The rule judges the crash, and the order is the one C8's round (A) fixed in ProcessProposal.

### Checks

R-3 and the totals, by the draft's script (kept in the session's scratch). Run Fri 01 Jan 2027, 13:25; on the draft's `matrix.md` it gives the draft's line:

```text
rows 104 {'passes': 76, 'cannot run': 15, 'differs': 9, 'stand-in': 4} clause ids 82 found 82 missing []
rows 90 {'passes': 60, 'cannot run': 15, 'differs': 11, 'stand-in': 4} clause ids 77 found 77 missing []
```

Run Fri 01 Jan 2027, 13:28, in the worktree:

- `uv run --frozen ruff format --check` on both folders and `WP35-findings.md`: 94 files already formatted; with this trace added, 95 (13:28:53).
- `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base <folder>`: no listed word in either folder (13 terms, 0 allowed hits). Section 8 was read by eye over the added lines; the only near words are "system of record" and "world model", both glossary terms.
- `uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/scripts/test_research_record.py tests/scripts/test_record_pointers.py -q`, after `git add`: 206 passed.

## S3: the acceptance review's records fixes

PM15's brief `work-packages/briefs/wp35-s3-brief.txt`, on `work-packages/WP35-review.md`'s G-1, G-2, G-4 to G-6 and O-2 to O-6. Branch WP35-S3, cut from WP35-R at `0ac091761`. Started Fri 01 Jan 2027, 17:02. Records only: no code, no node, no contract. `board.md`, `INDEX.md` and `WP35-decisions.md` are the PM's and are not touched (G-3, and G-4's board, INDEX and line 111 parts).

### Read

- `AGENTS.md`; the brief; `WP35-scope-of-work.md`; `WP35-decisions.md`, every row's title and in full the rows of 02:37, 05:54, and 11:20 to 16:29; `WP35-findings.md`; `WP35-review.md`; `WP32-progress.md` for the form.
- The seven fragments `coverage/matrix-c8c.md` to `-c8k`, and `matrix-c8.md`'s findings; `matrix.md`; `coverage/README.md`; `roundtrip/findings.md`; `mitigations/README.md`; `c8g-game-call-bound.md` (Scores to Findings, and the page as built, `git show e11571e4c`); `c8h-coupling-answer.md` (Recommendation to Findings); `worker.md` §3, §6, §7.
- `git log` on `dev` for each unit's commits and gate. No public source was needed; no private source was opened; no reference clone was touched.

### Calls

1. **One matrix row per fragment row**, placed by clause, but C8e's xfail row, which C8f's row on the same test supersedes (the draft's call 2). So 22 rows join: 21 pass and 1 known difference. No new clause id.
2. **Known difference** is a status of its own, defined in the matrix's head and in `coverage/README.md`, as the ACE's 14:55 row names it; it is counted apart from differs.
3. **F-16 and F-17 stay in the summary's section 3**, renamed, where they were traded and closed; section 2's seventeen named gaps say where they are.
4. **C-B5.38 and C8h's optional sentence are quoted by script** from their pages (the clause, its Refusals sentence, and C8h's clarification with its test form); the Trace and Test form are cited, not copied.
5. **The phase 4 count is nineteen**, stated once, in the summary's section 7, and used in the progress file: four `spec/` lags, six base defects, six engine inputs from the observations' trade, and three from C8g, C8h and C8j. The 13:52 row's twelve and the board's are the PM's to supersede.
6. **The c8g page keeps its table from before the review** as a compact table of scores, with the one cell that moved quoted whole, since every other reason is the same.
7. **WK-1 to WK-5 are phase 4's proof plan**, with the reason in `worker.md` §7, F-9's finding and the summary's F-9 row; two lines of `worker.md` that called WK-3 and WK-4 proved or in C6's plan are corrected.

### Checks

R-3 and the totals, by the draft's script, rewritten in the session's scratch, at 17:03 on this branch and on `0ac091761`'s `matrix.md`:

```text
rows 126 {'passes': 97, 'cannot run': 15, 'differs': 9, 'stand-in': 4, 'known difference': 1} clause ids 82 found 82 missing []
rows 104 {'passes': 76, 'cannot run': 15, 'differs': 9, 'stand-in': 4} clause ids 82 found 82 missing []
```

Run Fri 01 Jan 2027, from 17:07, in the worktree, after `git add`:

- `uv run --frozen pytest -q -p no:cacheprovider tests/scripts` (17:08:12 to 17:14:08): 1526 passed, 4 skipped, `test_no_local_paths` among them.
- `uv run --frozen ruff format --check` on `roundtrip/`, `mitigations/`, `WP35-findings.md`, `WP35-progress.md` and this trace: 151 files already formatted.
- `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: no listed word (13 terms, 43 allowed hits); on copies of `WP35-progress.md` and `WP35-findings.md` with `--base`: no listed word (0 allowed hits).

## Size (S3)

224 changed lines over ten files (193 added, 31 removed), under the 600-line stop.
