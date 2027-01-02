# WP28-G4: trace of the design README's stale cells and the his-sight index

Brief: `work-packages/briefs/wp28-g4-brief.txt` (the ACE's row of Sat 02 Jan 2027, 01:05, and PM15's of 01:06, `WP28-decisions.md`; the review's G-4 and O-2, `WP28-review.md`). Cut from dev at `f9534773b`; written Sat 02 Jan 2027, from 01:11. Only `notes/mission-3/design/README.md` and this trace are edited.

## 1. The three known cells

WP28-U18c (`92951f729`, Fri 01 Jan 2027, 00:19) had already replaced "a per-call deadline is a proposal, not decided", "the three rules", "five requests" and "twenty items". The cells are now brought to the contracts' current text, with each clause and Version named:

| Cell | Was | Now | Source |
|---|---|---|---|
| Studies, S10 | a call's bound, as C-B2.6 states it, is held in own code | C-B2 (Version 0.9); assembly calls no oracle (C-B2.3); each call's wait and each execute's job bounded as C-B2.6 states it (the custodian's bound, or a shorter one the game declares; cannot be determined at the bound), held in own code | C-B2.3, C-B2.6 at Version 0.9; `trade-studies/oracle.md`, Recommendation (own code, the standard library) |
| Studies, S3 | the estimate and the improvement rules of C-P3.5 | C-P3.5's four forms, several to an action, the fourth with its coefficient, its scale and its two switches (C-P3, Version 0.8) | C-P3.5 at Version 0.8; `trade-studies/metrics.md`, Recommendation (four forms, several rules to an action) |
| Batches paragraph (O-2) | put to him in a third sitting (his next session, with the items for his sight) | the third sitting held Thu 31 Dec 2026: sent at 05:42 with the items for his sight; rulings 6.1 to 6.4 at 07:57, 6.7 at 08:17, 6.14 at 08:28; the ten changes seen at 08:32; the rest to the engine's work on his direction of 08:04 and 08:09 | `WP28-decisions.md`, those rows |

S10's and S3's cells rest on their studies' recommendations, which G1 is re-reading now. S3 is rescored first, because its lead is 0.05. If G1 flips or rewords either pick, the cell follows in round B.

## 2. Other stale cells

The Contracts table: all eighteen Versions equal the contracts' Version lines. `test_trade_studies.py` checks the invariant ranges, and it passes. No cell changed.

| Cell | Stale against | Change | Source |
|---|---|---|---|
| Engine paragraph (Studies) | C-P4 (Version 0.11), the sequencing item: the engine is chosen in the rig's binding, nothing inferred from the rules, and any filling gives one fixed order | "CometBFT fills it for a game that needs its moves in one fixed order (C-P4, Version 0.9)" now reads: a slot chosen in the rig's binding, with CometBFT one known filling beside the base (C-P4, Version 0.11) | `parts.md`, C-P4 Interface; Revisions 0.9 to 0.11 |
| Engine paragraph (Studies) | C-B5 (Version 0.25) | C-B5.23's citation says it is unchanged at 0.25 | `adapter.md`, Revisions 0.19 to 0.25 (none names C-B5.23) |
| Slot paragraph (Studies) | C-P4 (Version 0.11) | "carried in C-P4 (Version 0.9)" now adds that the sequencing item was reworded at 0.11, with no meaning moved | `parts.md`, Revision 0.10 to 0.11 |
| Findings, S10 F2 (Ruling) | C-B2 (Version 0.9): assembly calls no oracle, in place of the probe | a clause saying the probe gap reads as the assembly check's (C-B2.3; his ruling of 19:30, the sweep's #4) | `bindings.md`, C-B2.3, Revision 0.8 to 0.9 |
| Findings, S12 F1 (Ruling) | C-B5 (Version 0.25), C-K7 (Version 0.5): a row calls no coupling and reads the answer last kept for the case | a clause naming the 19:30 ruling (the sweep's #3) and C-B5.4 | `adapter.md` Revision 0.24 to 0.25; `couplings.md` C-K7 Revision 0.4 to 0.5 |

Read and left as they are, because they still hold at the current Versions: S1, S2, S4 to S9, S11 to S13 (Studies); the G5b and identity paragraphs (C-B1.17 and C-B5.21 are unchanged since the Versions cited; C-B3 0.11 and C-B4 0.2 are current); and every other Findings row. Their cited clauses were checked at dev: C-P1.13, C-P2.11, C-B5.8's commute, C-B5.26, .27, .29, .30, .33, .34, .36, C-B3.4, .8, .13, .14, .18, C-P1.9, C-B1.5, .15, C-P4.11, .12, C-P6.2 and C-B3.16.

A page note, not changed because it is not a Version staleness: the candidate's base defect 33 now also covers S1 F2, S2 F2 (c), the S3 note and S4 F3 (`WP36-decisions.md`, Fri 01 Jan 2027, 22:52 and Sat 02 Jan 2027, 00:18). Each row's "a phase 4 input" stays true.

## 3. The his-sight index

The rows checked are every row of `work-packages/*-decisions.md` dated Thu 31 Dec 2026 or later that matches "sight" or "H" followed by a number (script in scratch, not committed), plus the rows that say "shown to him", "explicit", "named to him" or "for him". A row is added where its text marks an item for his sight: shown to him, asking nothing. Questions put to him, requests for his approval of text, his answers, and rows about the index itself are not added.

**Already indexed (the literal "his sight" rows, which the check pins):** WP27 03:53 and 04:34; WP28 Thu 01:59; WP28 Fri 12:14, 12:24 and 12:45; WP31 09:17; WP35 14:55; WP36 21:05, 23:51 and 23:56; WP37 22:02; WP38 12:52 and 13:28; WP40 18:59, 19:01, 19:27, 23:20 and Sat 00:00; MISSION-3 12:13, 12:21, 15:10, 15:11, 15:30, 15:53, 16:07, 17:46, 18:52, 19:02, 19:27, 22:06 and 22:19. Tonight's calls (Fri 01 Jan, 21:05 to Sat 00:00) are all among them.

**Added (six, then six more in round B):**

| File | Time | Why |
|---|---|---|
| WP30-decisions.md | Thu 31 Dec 2026, 09:41 | "a clause for his explicit view"; glossary candidates come to him, reported; in request 8's points for his explicit sight |
| WP30-decisions.md | Thu 31 Dec 2026, 11:33 | "listed among the points shown to him"; the span's measure "shown to him"; in request 8's points |
| WP31-decisions.md | Thu 31 Dec 2026, 11:33 | *Unreachable*'s rewording goes to him in WP30-U3b's C-B5 revision; in request 8's points |
| WP28-decisions.md | Thu 31 Dec 2026, 23:49 | "the revisable defaults shown for sight (V1 to V11)" |
| WP28-decisions.md | Fri 01 Jan 2027, 00:23 | S7's re-cut "shown to him for sight as a default" |
| WP35-decisions.md | Fri 01 Jan 2027, 02:52 | "One reading goes to him for sight" (C-B3.8, later the packet's H8) |
| WP31-decisions.md | Thu 31 Dec 2026, 08:43 | round B: defaults 1, 2, 4 and 8 "shown to him" in D-1's trace table; seen 09:51 |
| WP31-decisions.md | Thu 31 Dec 2026, 10:07 | round B: *malformed answer* "shown to him with the text"; seen 11:32 |
| WP31-decisions.md | Thu 31 Dec 2026, 10:15 | round B: *handling* listed "for him to see" with U7's text; seen 11:32; also V6 |
| WP31-decisions.md | Thu 31 Dec 2026, 15:22 | round B: absence read on purpose, for phase 3's design review; replaced at 15:48; not yet, V6 |
| WP31-decisions.md | Thu 31 Dec 2026, 15:48 | round B: absence with a meaning is the sensor's to state; not yet, V6 |
| WP35-decisions.md | Fri 01 Jan 2027, 05:22 | round B: M7e's thin pick, both options shown to him (F-13, (g) over (e)); not yet, V13 |

The first three are marked seen, at 12:58 on Thu 31 Dec 2026. Request 8's section "Points shown with WP30's text, asking nothing" cites each, and he approved WP30's text as written then (`MISSION-3-decisions.md`, 12:58). The other three are marked not yet, with where each now sits (the packet's section 4 or H8, and the candidate's lists). The review's G-3 still holds the packet's rows unmarked.

**Checked, not added:**

- **Questions, approvals or answers, not sight:** WP30 16:08 (three marks, ruled at 17:16); MISSION-3 16:34 (text put for approval); MISSION-3 18:13 (options put to him; the 17:46 row covers the item); MISSION-3 22:26 (his answers; the 22:06 and 22:19 rows cite them).
- **Rows about the index, or that mark seen:** WP28 08:32; WP28 21:07 and 21:10 (T4; the WP36 21:05 row covers it); WP28 Sat 01:05 and 01:06; WP38 14:22 and 14:23; WP39 16:35 to 17:41; WP40 19:05 and 19:24.
- **Standing rules, or a deferred sweep:** MISSION-3 02:22; WP27 03:56.
- **No new item:** the packet rebuilt (MISSION-3 10:38) changed no item.
- **Words that only contain "sight":** MISSION-3 16:47 and WP40 18:33 ("oversight", "insight").
- **WP36 09:05:** G-2's option C is named as his, but the pick flips to A with no contract change, so nothing goes to him.
- **H20 in WP28, WP35 and WP37:** the packet's H20, covered by MISSION-3 22:19.
- **The H-number hits:** the packet's H1 to H20, as built and re-sorted, are decisions put to him. The 15:10 and 15:11 rows cover them as a group, as the ACE's defaults listed for his sight, and the 22:19 row covers H20. The other hits are unit or round names (WP36-E3c's rounds H1 to H5, WP37's harness units H1 to H3, and the guild game's own H items in WP40), not items for him.

`tests/scripts/test_trade_studies.py` passes.

## 4. Round B (PM15, after the fresh review's pass with fixes; local dev merged first)

- The sight section's lead now also covers rows that mark an item shown to him asking nothing. The six round B rows are in the table above, and the 23:49 row reads V1 to V13.
- O-2 names 6.12 going into its research at 08:17. S12 F1 gains the condition "where no fact it reads has changed" (C-B5.4; C-K7's Interface, Version 0.5, unchanged at 0.6).
- G1's cell, the paragraph under the Studies table: every study is re-read at `f9534773b` (WP28-G1) and no pick flips. G5b's clauses, with H16 (b) and A3, are contract text (MISSION-3 15:11). S2 is rescored, A 4.25 against B 4.10, both docked alike for base defect 18 (the ACE, WP28-decisions, Sat 01:19). The S2 table row's "trail by 0.15" stays.
- Not done: `requests/6-phase-3-findings.md` line 7. It was tried and reverted. `test_design_record.py::test_the_real_request_6_places_each_finding_the_index_names` fails on it with "a sent line changed or went", because a sent request is a record of what he was asked, and only one added Ruled row may follow it. That row must cite MISSION-3-decisions.md, but request 6's rulings are in WP28-decisions.md. So the line stays, and the README's O-2 sentence carries the sitting as held.

## 5. Checks

The records tests (`test_trade_studies.py`, `test_design_record.py`, `test_no_local_paths.py`, `test_record_pointers.py`, the fishery's `test_table.py`): 213 passed. `ruff format --check` on the README: already formatted. The vocabulary check finds 43 problems, the same 43 as on dev at `f9534773b`, none of them in the README. Run as check.sh runs it (`--allow scripts/vocabulary-prose-allow.txt`), it passes with 43 allowed hits.

No contract, `spec/`, `tests/` or glossary change (R-7). No private source opened.
