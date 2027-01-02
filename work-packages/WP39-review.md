# WP39: review report

This is a fresh acceptance review of WP39, the contract text package, against its approved scope. It was written for the ACE, who accepts under the chief engineer's mandate. The review was read-only, on Fri 01 Jan 2027, on `dev` at `df2d8a887` (gate pm15-31). HEAD moved to `67196834d` during the review, but the only change to WP39's files was the 19:09 decisions row. The reviewer built none of the work. The review is bounded to R-1 to R-9 (the ACE's call of 09:24), with the crash rule of 09:55 applied. It reviews and recommends; it neither accepts nor fixes. No private source was opened.

**Verdict: ready with fixes.** The contract and glossary text is sound, and every check passes. Three records items failed: R-8's commit trace, D-4's INDEX row and the scope's Amendments section. All are records-only, about 25 lines, and were applied by PM15 at `75b775237`.

| | |
|---|---|
| **Scope of work** | `work-packages/WP39-scope-of-work.md`, approved by the ACE at 15:35 (`WP39-decisions.md`, `6bb704557`) |
| **Work reviewed** | C1 to C4, G1, R, G2 and R2, merged in gates pm15-25 (`53bf6d4e7`), pm15-27 (`7074966bc`) and pm15-31 (`df2d8a887`) |
| **Supervisor (accepts)** | The ACE, under the chief engineer's mandate (mzargham) |
| **Acceptance record** | The ACE's acceptance in `WP39-decisions.md` |

## Checks run

| Check | Result |
|---|---|
| `uv run --frozen pytest -q -p no:cacheprovider tests/scripts` | 1537 passed, 4 skipped |
| crosswalk build (`docs/vocabulary/crosswalk/build.py --check`) | exit 0 |
| `ruff format --check .` | 505 files already formatted |
| vocabulary check (prose terms and allow list) | no listed word (13 terms, 43 allowed hits) |
| R-3: `test_trade_studies.py` and `test_design_record.py` | 188 passed |
| R-6: `test_glossary_rulings.py` and `test_documentation_scope.py` | 137 passed |
| R-8 and R-9: `test_his_sight_items`, `test_no_local_paths`, `test_vocabulary_renames`, `test_requirements_trace` | 39 passed |
| CI on dev | run 53220418452 green on `df2d8a887`; 53220829743 green on `e929fc154` |

## Requirements

- **R-1, met.** `WP39-trace.md` has a row for every item in the 15:11 row, the 12:13 ruling and the 15:24 row. That includes the rows with no text for H9, H10, H14 (a), H18 (a), H19 (a), C-B1.2, Q for the actuation's identity, no verification record, and C8h (rows 18, 31, 32, 39 and 58 to 62). There are cross-check rows for 12:13 and for 16:07 and 16:08 (rows 63 and 64). Every bullet of `candidate.md` section 2 maps to a row.
- **R-2, met.** Each unit had a fresh review: decisions 15:55, 16:06, 16:16, 16:41, 17:17 and 18:25. These spot checks came out word for word:
  - C-B4.3 and C-B4.4, against `synthesis.md` lines 74 to 75 and 106 to 107;
  - C-B5.38, against c8g lines 108 to 112 at `fc81f99e0`, its one change ("validator" to "replay") given in the trace;
  - C-K3.6, against g3 line 81;
  - C-B1.17, against bare-game line 101.
- **R-3, met.** The contract diffs add only two new ids, C-B1.17 and C-B5.38. The Versions are C-P3 0.7, C-P4 0.9 and 0.10, C-B1 0.8, C-B3 0.11, C-B4 0.2, C-B5 0.19 to 0.22, and C-K3 0.4. Each Revision line names its clauses, its source and its row, and the design README's table matches.
- **R-4, met.** Every changed clause carries a test form. C-P3.5's is C-B5.35's, as its Revision line says.
- **R-5, met in substance.** The clauses key on "a filling that settles a write by a later receipt", as the ACE restated at 16:08 on the chief engineer's direction. The scope's literal wording, "CometBFT filling only", was not amended to match (fix 3).
- **R-6, met.** The tests pass. The glossary's header cites 15:11, 15:30 and his ruling of 16:09. *base* and *guard* each have four cells and the gap word "narrower". The guide's links point to `#start-here`.
- **R-7, met for WP39's own changes.** The diff from each gate's dev parent to its merge (`2bf087ada` to `53bf6d4e7`, `b3151fbd3` to `7074966bc`, `07adaffb2` to `df2d8a887`) exits 0. The ACE's own commits changed `candidate.md` (15:24, `cfcaf6966`); no unit did.
- **R-8, not met.** `test_his_sight_items` passes, and no WP39 row carries the sight marker. But six of the eleven non-merge contract commits name no decisions row in their messages: `cfcfaba7b`, `299cc5cb7`, `717cec4c6`, `b26b3c5c6`, `5b98bdd08` and `81308ce8f`. History is not rewritten in the shared checkout, so fix 1 records the mapping in the trace.
- **R-9, met.** Unit sizes were 38, 42, about 150, 32, 384, 45, 57 and 46 lines; fix rounds were 5, 11, 22, 32, 13 and 17. No AI attribution appears, `test_no_local_paths` passes, and ruff and the vocabulary check are clean.

## Good enough and done

- **Items carried with sources, and no clause past its recommendation:** met.
- **R-1 to R-9 with no open defect:** not met until fix 1.
- **`--full` and CI green:** met. Gate pm15-27 recorded `--full` at 4277 passed (decisions 17:41), and CI, which runs the full tier, is green on `df2d8a887` and `e929fc154`.
- **Done:** G1 merged at 17:04, after his ruling of 16:09. The ACE's acceptance follows this report.

## Deliverables

- **D-1 to D-3 exist.** `WP39-trace.md` did not point to G2's and R2's separate trace files, though default 15 says one trace file (fix 4).
- **D-4 was not met.** `work-packages/INDEX.md` had no WP39 row (fix 2).

## Non-goals

- **Nothing outside the blast radius was touched:** no base code, spec or tests beyond `test_glossary_rulings.py`, no mission amendment, no private names or KOI-net material, no outward act.
- **The Amendments section was stale.** Three recorded calls widened the scope while it still said "None" (fix 3):
  - the ACE's 16:08 restatement;
  - G2 (18:17 and 18:20, on his ruling of 18:14), which changed the crosswalk and `documentation-scope.md`;
  - R2 (18:25), which changed `requirements-trace.md`.
- **Accepted as parts of their items, needing no amendment:** C-P4.8 and C-P4.7, and C-B5.37's bare-game case (16:07, 16:41).

## Deferrals and records

- **Nothing was deferred or documented instead of fixed.** Each point raised was closed:
  - the C-P4.8 point (16:06);
  - the candidate's engine bullet (the ACE, 17:11);
  - the stale requirements trace (R2);
  - the local-path failure (fixed on dev).
- **G2's files "left as records of their time"** (`slots.md`, `mission-amendment.md`, `game-variants.md`) are covered by the ACE's 18:17 row.
- **No decisions row recorded R2's fresh review** (optional fix 5).

## Fixes (records only, applied at `75b775237` and a decisions row)

1. **R-8:** `WP39-trace.md` gains a table mapping each contract commit to its decisions row.
2. **D-4:** `INDEX.md` gains WP39's row.
3. **The scope's Amendments** record the three calls: the engine keyed on a filling's kind (16:07 and 16:08); G2 (18:17 and 18:20, on his ruling of 18:14); and R2 (18:25).
4. **Default 15:** `WP39-trace.md` points to `WP39-G2-trace.md` and `WP39-R2-trace.md`.
5. **Optional:** a WP39-decisions row records R2's review, which passed with fixes at `7a0a385a5` (17 lines; R-3, R-4 and R-16 restored).

## Observations, not failures

- The scope's Status line reads DRAFT, which is the house convention; the approval is the 15:35 row.
- `INDEX.md` has no WP40 row either.
- C-P4 0.9's Revision line cites 16:07 and 16:08 but not the ACE's 16:17 wording call; the trace (row 64) does.
