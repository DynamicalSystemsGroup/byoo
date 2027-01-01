# WP28 progress

Newest first. Times from `TZ=America/New_York date`.

## Thu 31 Dec 2026, 03:46: S5 merged

- **S5** (the ledger) merged at `2489017d4`, after WP27-U2b fixed its finding 1. Every study of WP28 is now merged.
- **What's left:** the re-reads of S2, S4, S5, S9 and S11 after WP27's acceptance; U15.

## Thu 31 Dec 2026, 03:09: S4, S9 and S11 merged; S5 passed

- **S4** (roles) merged at `dd468d04`; **S9** (actuator) at `4b696fad`. Their findings are ruled by the ACE or batched for the chief engineer (WP28-decisions).
- **S11** (the logs' interface) merged at `763c52830`, after WP27-U8b fixed its finding 1. The line's byte form is ASCII key=value, the bound 480, written to standard error and taken by the image's runtime. The review caught a total that didn't match its table: the numbers check was not run by writers or reviewers, and both briefs now require it.
- **S5** (the ledger) passed fresh review and a delta: own code in the core, A 4.35 against B 4.05. Its finding 1 (no schema version on `Envelope`) is a defect in existing spec, fixed by WP27-U2b, after which S5 gates. Finding 2 is ruled by the ACE; findings 1's remainder, 3 and 4 go in the batch for the chief engineer.
- **What's left:** S5's gate after WP27-U2b; the re-reads of S2, S4, S5, S9 and S11 after WP27's acceptance; U15.

## Wed 30 Dec 2026, 22:25: U1 complete; every merged study passes the number checks

- **U1b-1** (the parser, totals, stated tie and "not ranked") merged at `79e2b963`, after a fresh review and two delta rounds. Its findings, all fixed:
  - ragged tables crashed the parser instead of returning a problem;
  - tie claims in sweep prose were read as claims about the base lead;
  - the Oxford comma wasn't read;
  - two mutations survived;
  - the totals tolerance was a fixed figure, not taken from the stated places;
  - a loose "not ranked" check passed almost anything.
  - **"Not ranked"** is allowed only between options making the same decision (the ACE). The check verifies that the line names the shared decision; whether it is really shared stays the study reviewer's judgement.
- **U1b-2** (the sweeps, every crossing in closed form, and the two draw sets) merged at `cd904181`. Its fresh review reproduced every figure independently and ruled on the three disputed studies:
  - **S6:** a check error. The share parser stopped at "(n draws)".
  - **S8:** a check error. The flip regex stopped at the decimal point in "base 0.15"; S8 does state its criterion 8 flip.
  - **S3:** a wording error, with no figure changed. Criterion 5 now names who leads past the crossing (M2 below 0.158). The PM wrote the fix; U1b-2's delta reviewer confirmed it against the crossing.
  - So no merged study has a substantive error.
- **Rulings on the numbers check** (the ACE):
  - values compared within a tolerance: shares within 0.1 points, flips within one unit of the last stated digit, any precision;
  - a missing draw count defaults to 20,000;
  - an end-of-range tie is stated only where it changes the leader;
  - only substance is a study error.
  - The study brief now gives the form for stating flips and shares, so the five later studies write to what the check reads.
- **Size:**
  - **U1a:** over the bound, at 887 lines over two files, about 190 of them fixtures. The ACE took the trims and didn't split it.
  - **U1b:** split into U1b-1 (about 218 lines) and U1b-2 (about 414 lines), each within the bound.
- **What's left in WP28:**
  - S2, S4, S5, S9 and S11, after WP27's acceptance;
  - U15: Q4's seam table, the re-reads of S12 and S13 after S11, point 17's spike (in U15 if the load allows, otherwise phase 4's first adapter task), the index closed, and the closing review.

## Wed 30 Dec 2026, 21:47: U1a and eight studies merged

- **U1a** (the index skeleton, coverage and form checks; `tests/scripts/trade_study_checks.py`) merged at `ab5c5284`, after a fresh review and two delta rounds. The fixes:
  - about 14 planted cases for surviving mutations and unplanted checks;
  - the checks split into a module;
  - a cite reader that takes the colon, comma and plural forms;
  - a lower-case contract id reported as a form error.
  - Its list was frozen at the ACE's word. It overran the bound at 887 lines over two files, about 190 of them fixtures; the ACE ruled to take the trims and not split.
- **The studies:** S1, S3, S6, S7, S8, S10, S12 and S13 went through one combined gate (`check.sh --full` and CI green) and merged one by one, ending at `69cf25f6`. Each passes U1a's form check.
- **U1b** splits, on the ACE's ruling, into two units, each with a fresh review:
  - **U1b-1:** the parser, totals and stated tie.
  - **U1b-2:** the sweeps and draws.
  - **The rules U1b-2 checks against:**
    - one definition of a flip point, written into the study brief;
    - values compared within a tolerance: shares within 0.1, flips within one unit of the last stated digit;
    - only substance counts as a study error.
  - **To rule on:** U1b-2 still disagrees with S3 (criterion 5's direction), S6 (B's share unstated) and S8 (criterion 8). Its reviews will rule on each.

## Wed 30 Dec 2026, 20:45: seven studies ready behind U1a; S12 reworked; U1 cut

- **Ready behind U1a:** S1, S3, S6, S7, S8, S10 and S13. Each passed a fresh review and at least one delta review, with a blind score check and its figures reproduced under the one generator. The PM checked each one's last wording-only round against its diff. Points of note:
  - **S6:** "the core holds A; A and B are not ranked", since the core is the same under both.
  - **S8:** the reading's time form is answered as a physical choice (the ACE). Its finding is that C-B1.5's test contradicts `observation`'s one-sensor rule, and it goes to him.
  - **S10:** the per-call deadline is a finding against C-B2.6. Its other two findings are phase 4 inputs.
  - **S13:** lock-as-locked and digest naming are answered physical choices, with no finding (the ACE's test).
- **S12** (the adapter): the review found C1 over-weighted (the core is free in every option, and packages were counted twice) and upkeep under-scored. The ACE ruled that C-B5.19 already places the SDK behind one seam, so S12 recommends B as the working choice (`mcp` 2.x behind a one-file seam, with `argparse`). Point 17's spike confirms the SDK line. A returns only as a C-B5.19 change request naming a failed spike check. The spike runs in U15 if it fits under the load guard; otherwise it is phase 4's first adapter task, and U15's plan says which. The credential's carriage stays with S12; which value, who verifies it, and per-process fixing go to S4. Rework in flight.
- **U1** reached 1,050 lines, against a bound of about 600. On the ACE's direction it is cut: U1a (the skeleton, coverage and form checks) goes first, and U1b (the numbers) follows. Studies merged before U1b are rechecked when it lands.
- **Load:** new agents were held while the one-minute average was above 20 (peaking at 28, mostly from outside the project), and resumed as it fell.

## Wed 30 Dec 2026, 20:33: S3 ready behind U1; S8 written; review rounds

- **S3** (metrics, `c1ae53b2`): the delta review was PASS WITH FIXES.
  - All figures reproduced exactly under the one generator.
  - The blind scoring had no cell more than one point off.
  - The last two wording fixes (C-B5 and C-B3 cited with Versions; the ledger sentence) were checked by the PM against the diff and C-B3's Version line (0.5).
  - Ready; it merges after U1 and passes U1's check.
- **S1:** the delta review was PASS WITH FIXES (two cell reasons, flip condition (b) computed). The blind scoring found every disagreement favours B, so the lead is conservative. In its last round.
- **S6:** in its delta review.
- **S7:** the fresh review was PASS WITH FIXES (three engines, not four, on strong Kleene; the two perturbations favour different own-code forms). Fixed at `3c91fe34`. The fresh reviewer saw the Scores table before scoring and said so, so the blind check is redone in the delta review. The review brief now has the study read with its Scores cut out until the blind scores are written.
- **S8** (sensor, `12b9365d`): own code in the core, A 4.48 against SensorThings 3.40.
  - Finding 1, C-B1.5's test against the no-double-claim rule, is real and goes in his batch (the ACE).
  - Finding 2, the reading's time, is a physical choice S8 answers itself (the ACE).
  - In its fresh review.
- **S10:** in its fresh review.
- **Two records items to the ACE.** S3's C-P3.1 note needs a "his sight" line in WP28-decisions for R-9's grep. slots.md's four-engine strong-Kleene claim is one engine too many, and it is outside WP28's radius.

## Wed 30 Dec 2026, 20:30: reviews, honesty rules, one generator; S7 and S10 written

- **Reviews.** S1, S3 and S6 are PASS WITH FIXES, with their recommendations unchanged:
  - **S1:** tie rule; the validator contract made conditional on the ruling on its finding; scores rescored for tilt (A 4.45, B 3.65).
  - **S3:** tie rule; "low-regret"; Q4: metric values are not readable by pull under C-B5.5, and the ACE set emit as the default (WP28-decisions).
  - **S6:** licences read now; Finding 1 was a misreading, since "its label" is the part's own per LB1; Finding 2 restated against C-P6.2.
- **The ACE's honesty rules** are in `briefs/wp28-study-brief.txt`, with a new `briefs/wp28-study-review-brief.txt`:
  - every cell gives a sourced reason;
  - the reviewer scores the two leaders blind;
  - a study recommending own code names the closest outside tool and what would flip the choice.
- **One generator** (a defect fixed). The studies' draws used different numpy generators, which the check could not reproduce, and the project has no numpy. Both briefs now fix stdlib `random.Random(seed)` with a stated draw order, ties sharing; U1 asserts the shares within 0.1. Every study reruns.
- **S7** (the coupling slot, `b122d4dd`): own code; finding: the slot has no contract. **S10** (oracle, `5e6a3c4a`): own code; it answers the cost bound in part; its findings are spec gaps against C-B2. Both are taking up the new rules; S10 also reads its carried sources now.
- **Q8 and F1's C-K2 (Version 0.3)** is correct under WP26's ruling: their clauses C-K2.3 and C-K2.8 landed at 0.3, and 0.4 touched only C-K2.5 and Refusals.

## Wed 30 Dec 2026, 20:26: S1, S3 and S6 written; S7, S8 and S10 started

- **S1** (world model, `574b29eb`): own code in the core; A 4.45 against Pydantic 3.45; findings: C-P1 lacks a wrong-kind or forbidden-combination refusal (or it is C-K2's); the spec lags C-P1 (not a contract change). **S3** (metrics, `e588fba2`): own code in the core; M1 4.70 against M2 (a signed margin field) 4.65, a near tie between two forms of own code; what a metric exposes read-only, for Q4. **S6** (playbooks, `072de405`): own code in the core; findings: C-P6's "its label" names no owner; no bound on a play's text or plays per row. Each in a fresh review, its numbers rerun independently; each merges after U1, whose check will read decimals or per-hundred weights and Mission 2's independent cell shifts.
- **S7** (the coupling slot), **S8** (sensor), **S10** (oracle) started.

## Wed 30 Dec 2026, 20:22: S3 and S6 started

- The ACE ruled (WP28-decisions) that studies take no spec-unit slot: up to three studies at once beside the spec units, within the load guard; every study merges after U1. **S3** (metrics) and **S6** (playbooks) started beside S1.

## Wed 30 Dec 2026, 20:21: scope approved; U1 and S1 started

- **Scope** approved by the ACE at `233e91e8` (WP28-decisions): thirteen studies, the six defaults as one, Q4's seam option (a). The ACE's edit at approval: the line names only WP27-U9 as editing none of the symbols.
- **Units** (the PM's cut): U1 the checks and the index's skeleton (`briefs/wp28-u1-brief.txt`); U2 to U9 the eight earlier studies, one each, under the common study brief (`briefs/wp28-study-brief.txt`); U10 to U14 the five later studies after WP27's acceptance; U15 Q4's seam, the re-reads, the index closed and the closing review. WP27's last units keep priority; three units at once.
- **Started**: U1, and U2 (S1, the world model) beside it; U2 merges after U1, so its numbers pass U1's checks.

## Thu 31 Dec 2026, 05:04 (PM13)

- **The re-reads (R-7)** merged at `8a83b7454`: all thirteen studies have a closing note against `47c866fd7`. No cell moved and every recommendation stands. Ledger F1 and F2 and logs F1 are resolved by WP27-U2b, U2c and U8b; the image's and the adapter's log-destination items by S11. The fresh review reran every diff stat and reproduced S7's sensitivity; its three text fixes were applied and verified.
- **WP28-U15** merged at `087d5cc3f`: the design record's index closed. Thirteen studies with their recommendation, place and the ACE's call (04:49); 34 findings, each with its disposition and source row, the nine left unsorted ruled by the ACE at 04:54; the physical choices all answered or left; the items for his sight complete; Q4's seam in seven rows, no test needing a pull. The fresh review found one avoided word, fixed. `scripts/check.sh --full` rc 0 and CI green.
- **Left:** WP28's closing review of R-1 to R-11, then the ACE's acceptance.

## Thu 31 Dec 2026, 05:15 (PM13)

- **WP28's closing review** (brief `briefs/wp28-closing-review-brief.txt`), read at `5a3709c0f`: **no open defect against R-1 to R-11 or a recorded ruling.**
  - R-1: the checks pass (239). All 17 contract Versions and invariant counts equal the index. U1a's tests and index landed in one commit, so red-first was reproduced by six planted mutations, each red on its own check.
  - R-3: S1's pydantic, S12's mcp and click, and S13's BuildKit were re-read on their public pages today, all as stated.
  - R-4: `pyproject.toml` and `uv.lock` unchanged; `uv lock --check` passes.
  - R-5 and R-6: S7 recomputed from its tables at seed 4. Totals, the seven sweeps (T4 at 58.974 against 58.98, within one unit), random weights and cell shifts all match.
  - R-7: the later studies began after the merges the amendment names; all thirteen carry their re-read note.
  - R-8, R-9: seven seam rows; all 16 `his sight` hits indexed.
  - R-10: 34 findings, each with a disposition and a decisions row. The only contracts commit in the span is WP27-U10's.
  - R-11: no avoided word in an avoided sense; no verbatim quotation of the 14:17 to 14:40 rulings; no attribution; `scripts/check.sh` rc 0; CI green.
  - The ACE's call is recorded for each study (04:49) and finding.
- **A gate item for the ACE, not a defect:** fourteen findings await his sitting (S1 F1, S2 F1, S4 F2, S5 F1's remainder, S5 F3, S5 F4, S7 F1, S8 F1, S9 F1, S9 F2, S10 F1, S12 F1, V1, V2). R-10 reads them as sent as a request and ruled; no request file in `notes/mission-3/design/requests/` holds them yet.
- **Observations, no change:** U1a's 1,069 lines (ruled at 20:57); S4's and S9's reviews are on the board but not narrated here; `slots.md`'s one-line edit, covered by the 20:33 row; a scratch path in `logs.md`, as in earlier records.

## Thu 31 Dec 2026, 05:41 (PM13)

- **WP28-U16** merged at `4ad2f97e7` (the ACE, 05:15): `notes/mission-3/design/requests/6-phase-3-findings.md`, fourteen questions (6.1 to 6.14), one per finding awaiting his sitting, none grouped since no two share a question; the index's Batches row 6 (third sitting, unsent) and each Findings row's Request cell naming its question; the check extended red first (233 lines in `test_design_record.py`; batch 6's ids read from the Findings table). Evidence: a pinned test where one exists; 6.1, 6.11, 6.13 and 6.14 stand on a clause and a symbol and say no test pins them; 6.2, 6.5, 6.6 and 6.9 say what is only partly pinned.
- The fresh review passed with fixes, prose only (about 25 lines): 6.10's option (a) restated as today's specification; 6.12's options reordered with all three marked constructed, since no adapter exists; 6.13's (b) and (c) swapped by how much changes; three evaluative phrases neutralised; 6.14 reconciled with WP27's 03:53 wording. PM13 verified the round from the diff. `scripts/check.sh --full` rc 0 and CI green.
- **Next:** the ACE sends request 6 with the items for his sight as one sitting at his next session; his rulings recorded; the applying package scoped and merged; WP28 accepted as the design acceptance.

## Fri 01 Jan 2027, 00:07 (PM15)

- **WP28-U17** merged at `42d6c3c5e`: the packet for his review of the whole design at one level, `notes/mission-3/design/whole-design-review.md`, drafted for the ACE (the engine's call and its asks A1 to A3, package candidates PC1 to PC4, his items H1 to H5, defaults V1 to V11, the four rows to mark seen). Fresh review PASS WITH FIXES, delta review one citation, both applied; shared gate pm15-1 with WP31-O5, `scripts/check.sh --full` rc 0 and CI green.
- **Next:** the ACE brings the packet to him; WP28's acceptance review runs meanwhile (branch WP28-review).

## Fri 01 Jan 2027, 00:11 (PM15)

- **WP28's acceptance review** (`WP28-review.md`, brief `briefs/wp28-acceptance-review-brief.txt`) merged: R-1 to R-11 met at the gate head `42d6c3c5e` (tests/scripts 1523 passed; `uv lock --check` clean); **do not recommend acceptance yet**. Open before acceptance: his review of the packet (A1 to A3, H1 to H5); G-1, the studies re-read against the contracts as WP30 and WP31 left them (67 changed rows, twelve studies cite one; S3's lead 0.05); G-2, the engine's study named in the index; G-4, stale index cells; G-3, the four rows, after his review. G-5, the packet's review outcome, is recorded in the 00:07 lines above and on the board.
- **Ready:** WP28-U18's brief for G-1, G-2 and G-4, waiting on the ACE's disposition.

- **Fri 01 Jan 2027, 00:49, WP28-U18 and U17b merged** at `6a33e72ae` through gate pm15-2 (`check.sh --full`: 4254 passed, 4 skipped, 20 xfailed; CI green on `ci/gate-pm15-2`). U18a: S3, S5, S8 rescored with no flip, S7 re-cut to C-K7 (T3 and T5 dropped under R-2; A recommended on conformance, the drop-alone result stated, WP28-decisions 00:23 and 00:34). U18b: S9, S10, S12. U18c: S1, S2, S4, S6, S11, S13 and the index (G-1, G-2, G-4). U17b: the packet's A1, A2, PC1 and V12. Traces `WP28-U18a-trace.md`, `WP28-U18b-trace.md`, `WP28-U18c-trace.md`.
