# WP28-G1: trace

WP28-review G-1, as disposed by the ACE (`work-packages/WP28-decisions.md`, Fri 01 Jan 2027, 00:12) and issued on his call of Sat 02 Jan 2027, 01:05: each study's recommendation re-read against the contracts as they stand, with each contract's current Version, S3 first. Brief: `work-packages/briefs/wp28-g1-brief.txt`. Worktree `byoo-wt/WP28-G1`, branch `WP28-G1`, made from `dev` at `f9534773b`, which is the final head for the contracts (no contract or `spec/` file differs between it and `dev`'s tip at the time of writing). Written on Sat 02 Jan 2027, 01:14 to 01:17 (`TZ=America/New_York date`).

## Method

The studies' last notes read the contracts at `df47fcbdb` (S5, S12 and S13 also at `071d8b516`, S9 at `32c3eea7b`; the contracts are the same at all three). A scratch script read every invariant row of the four contract files at `df47fcbdb` and at `f9534773b` and listed the rows that differ: C-B1.17 and C-B1.18 (new), C-B2.3, C-B2.7, C-B4.3, C-B4.4, C-B5.2, C-B5.3, C-B5.4, C-B5.8 to C-B5.11, C-B5.14, C-B5.16, C-B5.20 to C-B5.23, C-B5.25, C-B5.31, C-B5.34, C-B5.35, C-B5.37, C-B5.38 (new), C-K2.3, C-K3.6, C-K4.5, C-K4.7, C-K7.4, C-P1.11, C-P2.6, C-P3.5, C-P3.6, C-P4.7, C-P4.8, C-P4.13. No C-B3 row changed (0.10 to 0.11 is the bundle table's actor row). Versions moved: C-P1 0.7 to 0.8, C-P2 0.8 to 0.11, C-P3 0.6 to 0.8, C-P4 0.8 to 0.11, C-K2 0.6 to 0.7, C-K3 0.3 to 0.4, C-K4 0.5 to 0.8, C-K7 0.4 to 0.6, C-B1 0.7 to 0.9, C-B2 0.7 to 0.9, C-B3 0.10 to 0.11, C-B4 0.1 to 0.2, C-B5 0.18 to 0.25; C-P5, C-P6, C-K1, C-K5, C-K6 unchanged. Each changed row was read word by word against its revision line; a second script crossed them with each study's cited ids, sorting those cited in the criteria, scores and recommendation from those cited only in earlier notes. "Reworded" is where the revision line says no meaning changed, or where the text states what another clause already required.

The one rescore (S2) ran the checks' own `draws` and `breakpoints` (`tests/scripts/trade_study_checks.py`) on a copy of the table with the moved cells, at seed 4; the script is in scratch and not kept. As in S13's U20 note, the Scores table is kept as the record and the note states the moved cells and totals.

## The clause tables

Status: U unchanged, R reworded (meaning the same), M changed in meaning. "Rests" says whether a score or the recommendation rests on the changed part.

### S3 metrics (first; its lead was 0.05)

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-P3.5 | criterion 4, Alternatives, Recommendation | M (the switches: *settle first* under either value, on the case or the rig) | no: the four forms, several rules and the zero are as read; the switches are code alike for all | no cell |
| C-P3.6 | criteria 3, 4 | M in its test form (no oracle call at assembly) | no: "never summed unless declared" as read | no cell |
| C-K4.7 | criterion 4 | R (malformed output refused under inform only, as C-B2.4 said) | no | no cell |
| C-K4.3, C-P3.1 to C-P3.4, C-P3.7, C-P3.8, C-B5.1, C-B5.5, C-B3 rows | criteria, Recommendation | U | | |
| C-K4.5, C-B5.37 | the `df47fcbdb` note | R (C-K4 0.5 to 0.7), M (the later-receipt filling) | no: cited for the listing and an execute's run-time call, as read | no cell |
| C-K3.6, C-B5.38 | not cited | M, new | bears alike on all options | noted |

Result: holds, M1 4.55 against M2 4.50; no cell, sweep or draw moved.

### S1 world-model

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-P1.11 | Question, criterion 3 | M (where each update's overwrite lands) | no: the callables and "only what they touch" stand | no cell |
| C-P1.1 to C-P1.10, C-P1.12, C-P1.13 | criteria 1 to 3, 5, 6 | U | | |
| C-P2.6, C-K2.3, C-B5.9 | the C-P1.13 note (Finding 1) | M | no: the shape check and the posterior guard as read | no cell |
| C-B5.38 | not cited | new | bears alike | noted |

Result: holds, A 4.45.

### S2 rules

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-P2.6 | criterion 2 | M (the actor's issuer and subject readable by a guard; the update's declared reads and its failures) | yes: criterion 2 read "never the actor" | re-cut; A 4 to 3, B 5 to 4 |
| C-K2.3, C-B5.8 | criterion 2 | M (the same ruling) | yes, with C-P2.6 | as above |
| C-B5.9 | criterion 1, Finding 1 | M (the prior holds the update's reads; the actor) | no for criterion 1 | no cell |
| C-B5.16 | notes | M (a move that writes no kind moves the position) | no: criterion 3 reads C-P2.3 | no cell |
| C-P1.11 | Serves | M | no | no cell |
| C-P2.1 to C-P2.5, C-P2.7 to C-P2.11, C-K1, C-K2.4, C-K2.7, C-K2.8, C-K5.4, C-B5.7, C-B5.15, C-B5.24 | criteria | U | | |

Result: holds. Totals A 4.25 (was 4.40), B 4.10 (4.25), C 2.65, E 2.60, F 2.45, G 2.25, D 2.10; sweeps unchanged (criterion 1 below 0.059, 2 above 0.261, 4 above 0.209, 6 below 0.135, B past each; at weight 1 on criterion 2, B and E now tie at 4); random weights A 51.1%, B 48.9%; cell shifts A 56.8% (11,365 draws), B 43.2%. The lead stays 0.15, since the lag (`spec/functional/base.py::Belief` holds no actor) is shared by A and B, as the study's criterion 3 docks both for a spec lag.

### S4 roles

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-B5.8 | criteria 1, 7, Finding 1 | M in the state-check half (the actor's issuer and subject; the commute with answers held fixed) | no: the role-check half is as read; A2 still breaks the commute | no cell |
| C-B5.10, C-B5.11 | criteria 6, 7, Question | R (test forms, C-B5 0.23 to 0.24) | | "phase 3's" stands |
| C-K4.5 | criterion 6 | R (C-K4 0.5 to 0.7) | | |
| C-B4.4 | criterion 3 | M (the queued move's record excepted; claims held only while mapped) | no: the roles slot still keeps nothing | no cell |
| C-B4.3 | Serves | M (a subject never reassigned) | no | no cell |
| C-B5.21 | Not decided here | M (signed request) | no | |
| C-B5.2, C-B5.9 | notes | M | no | |
| C-P5, C-K1, C-B4.1, C-B4.2, C-B4.5 to C-B4.8, C-B5.15 | criteria | U | | |

Result: holds, A1 4.70 against A2 4.55.

### S5 ledger

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-B3.1 to C-B3.18 | criteria 1 to 4, 6 | U (the actor row of the bundle table: no meaning moved) | | |
| C-B5.16 | criterion 4 | M (positions-only moves; kept coupling answers an act's) | no: the heads as working state as read | no cell |
| C-P4.4, C-P4.6 | criteria 1, 4 | U | | |
| C-P4.7, C-P4.8, C-P4.13, C-P4 Interface | notes | M (lone receipt, *settle first*, the engine slot) | no: batch closing and order, not the entry | no cell |

Result: holds, A 4.40 against B 4.10.

### S6 playbooks

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-B5.3 | P2, P7, Finding 2 | M in the lookup half (no coupling called) | no: the plays' sentences as read | no cell |
| C-B5.22 | note to S12 | M (a fetch calls no coupling) | no | |
| C-B5.23 | Physical choices | M for the CometBFT filling | no: the cited sentence as read | |
| C-B5.4 | notes | M | no | |
| C-P6, C-B5.15 | criteria | U | | |

Result: holds, A 4.60, B 4.45, as the study leaves them.

### S7 coupling-slot

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-K7.4 | Question, T2 | M (a fact failing its schema is cannot be determined) | no: A's 4 counts the wrapper to write; B to D score the assembly check | no cell |
| C-K7 Interface | T6 | M (a listing row calls no coupling) | no | no cell |
| C-K7.1 to C-K7.3, C-K7.5 to C-K7.8, C-P2.5, C-K2.8, C-B2.5 | T1, T2, T6 | U | | |
| C-K2.3, C-B2.7, C-B5.9 | notes | M, R, M | no | |

Result: holds, A 4.53 against C 4.27, on conformance to C-K7.

### S8 sensor

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-P1.11 | Serves, Question, criterion | M (a write reaches a later prior only as observed) | no: it restates the criterion's ground | no cell |
| C-B1.1 to C-B1.16, C-B2.8, C-P1.9, C-P1.10, C-P1.12, C-K2.8 | criteria | U | | |
| C-K2.3 | notes | M | no | |
| C-B1.17, C-B1.18 | not cited | new | bear alike | noted |

Result: holds, A 4.36 against C 3.33.

### S9 actuator

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-B5.14 | criterion 1 | M (actuation writes the decision's values; the test split on a later-receipt filling) | no: code A, B, C write alike, as the last note read | no cell |
| C-B5.16, C-B5.25 | criteria 3, 4 | M (G5b: a move that writes no kind applied with no receipt) | no: alike in A, B, C | no cell |
| C-B5.2 | notes (H16) | M (actor and roles kept with a queued move) | no: a record per unsettled move in A, B, C | no cell |
| C-B5.9 | criterion 4 | M | no | no cell |
| C-B1.17 | notes | new | no | |
| C-B1.2, C-B1.6, C-B1.7, C-B1.11, C-B1.14, C-B1.15, C-B5.15, C-B5.26, C-B5.27 | criteria | U | | |
| C-B5.34 | notes | R (C-B5 0.23 to 0.24) | no | |

Result: holds, B 4.15 against A 3.75 (WP34's standing totals).

### S10 oracle

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-B2.3 | criterion 2, Alternatives, Finding 2 | M (assembly checks without calling; no probe) | yes, the cells' reasons; values hold (A 4, B 4, C 5, D 4, E 3, F 4) | no cell moves |
| C-B2.7 | criterion 4 | R (test form, C-B2 0.7 to 0.8) | | |
| C-B5.10, C-B5.11 | Physical choices, Recommendation | R | | |
| C-B2.1, C-B2.2, C-B2.4 to C-B2.6, C-B2.8 | criteria | U | | |
| C-K4.7, C-K3.6, C-K7.4, C-B5.34 | notes | R, M, M, R | no | |

Result: holds, A 4.52 against C 3.98. Finding 2's "no probe" item falls.

### S11 logs

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-B3.8 to C-B3.10, C-B3.13, C-B3.14, C-B3.16, C-B3.17, C-P4.1, C-P4.6, C-B5.1, C-B5.5, C-B5.18 | criteria | U | | |
| C-B5.16 | notes | M | no | |
| C-B4.4 | not cited | M (no claims in any line) | the line holds none | noted |

Result: holds, A 4.30 against B and G 4.20.

### S12 mcp-cli-adapter

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-B5.3, C-B5.4, C-B5.22 | C3, Physical choices, F1 | M (no coupling called by a fetch) | no: cheaper, alike | no cell |
| C-B5.2 | C2, C3 | M (queued move's record, the core's) | no | no cell |
| C-B5.21 | C2 | M (signed request checked by the wire) | no: adapter code under every option | no cell |
| C-B5.23 | C6 | M for the CometBFT filling | no: the supervisor is the image's | no cell |
| C-B5.10, C-B5.11, C-B5.20 | criteria | R | | |
| C-B5.1, C-B5.19 | criteria | U | | |
| C-B5.16, .25, .31, .35, .37 | notes | M | no: set aside as the core's | |
| C-B5.34 | notes | R (C-B5 0.23 to 0.24) | no | |

Result: holds, D 3.70 against B 3.65.

### S13 image

| Clause | Where cited | Status | Rests | Result |
|---|---|---|---|---|
| C-B5.23 | Question, I1, I5, I8 | M (the CometBFT filling's node under one process supervisor) | I5 as U20 moved it now rests on the clause; I1, I8 read the unchanged part | no further cell |
| C-B5.10, C-B5.16 | Physical choices | R, M | no: both still "phase 3's" | |
| C-B5.19 | I6 | U | | |

Result: holds, A 3.95 against D 3.60 (U20's rescore).

## For G4: index cells of the design README whose text no longer matches

- **Findings, S10 F2.** "no probe, no signature check, +inf passes, a wrong count raises `ValueError`": under C-B2 (Version 0.9) assembly calls no oracle, so "no probe" is no longer a lag (base defect 20 dropped it, MISSION-3-decisions, 19:30); the rest stands.
- **Findings, S12 F1, Ruling cell.** "with a coupled guard's kept answer approved in his eighth": since his ruling of 19:30 (the sweep's #3) a fetch calls no coupling and a row reads the answer last kept for the case by an act (C-B5.3, C-B5.4, C-B5.22 at Version 0.25).
- **The paragraph under the Studies table.** It names only the round trip's notes for S5, S9, S12 and S13, and says S9 read G5b's and WP38-I4's work "as proposals"; each study now ends in a G1 note against `f9534773b`, G5b's clauses are contract text, and S2 is rescored (A 4.25 against B 4.10, lead 0.15 unchanged).
- **Studies table, S2 row.** "declared conditions as data (B) trail by 0.15": still true after the rescore, so no change is needed; noted because the totals moved.

No other Studies, Contracts or Physical choices cell is stale against the notes.

## Round A

The fresh review (PM15, a pass with fixes; the ACE confirmed docking A and B alike), applied on Sat 02 Jan 2027 after merging local `dev`: S1's and S3's missed clauses in the notes (the rows above), C-B5.34 read as reworded, base defect 18 cited for S2's dock, S10's left probe-batch item settled, S2's tie of B and E at criterion 2's end, and S7's run-time schema check alike for every option.

## Checks

Run in the worktree after `git add` of the fourteen files:

- `tests/scripts/test_trade_studies.py`, `test_design_record.py`, `test_no_local_paths.py`, `test_record_pointers.py` and `notes/mission-3/closure/fishery/tests/test_table.py`.
- `ruff format --check` on the thirteen studies and this trace.
- `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`, as `scripts/check.sh` runs it: passes, no hits.
