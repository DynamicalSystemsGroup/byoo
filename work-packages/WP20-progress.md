# WP20 progress (PM10)

Newest at the top. Written by the PM at each event: a unit reported, merged or pushed back; a gate result; a blocker. Times are New York.

## Mon 28 Dec 2026, 12:20: W8 merged; W9 (Plant) building

- **Merged:** W8 `eefb68ea`: `processor` is `oracle` (module `oracles.py`), the old `oracle` (a loss function) is `measure`, `Finding` is `Answer`; the block stays `oracle calls` (ACE call: the glossary's sense), its filling and keyword are `oracle_calls` at the 20 sites (module alias in `components.board` so the parameter shadows nothing); `MeasureInputs` (functional, loss-function inputs) and `OracleInputs` (logical, the process hook's input) each say what they are. Reviews: mechanics PASS (four proofs reproduced, 40 id rows exact, 485 then 507 kept hits), senses FAIL on five small fixes, fixed in a delta round that had its own fresh delta review PASS; size accepted by the ACE; `ci/` and dev green.
- **In flight:** W9 `Plant` to `EmulatedWorld` / `plant` to `world` or `emulated` by file; its first commit covers the slot checker's attribute table (the `logical.oracles` entry guarded nothing; every entry gets a planted-source check shown red).
- **Then:** W10 the tail (`.logging`, `tolerance`, `verbose`, `pairing`, the last `step` and `event log`, and the measurement move `MEASURE`/`measure()` to `TAKE_READING`/`take_reading()`); the records by folder, glossaries and status lines; the last unit.
- **Rework:** W8 (2 rounds). **Blockers:** none. **Deferrals:** none.

## Mon 28 Dec 2026, 11:45: W8 under its delta round; items booked for later units

- **W8** (processor to oracle, old oracle to measure, Finding to answer): mechanics review PASS (four proofs reproduced, 40 id rows exact, 485 kept hits, generators and gates green, `ci/` green at `b82f0463`); senses review FAIL on five small fixes (a docstring, two slot-key locals, the old `f` shorthand on an Answer at 14 sites, two records), with the builder as one delta round that gets its own fresh look. ACE calls on W8: the block stays `oracle calls` (the glossary's sense; the keyword and the filling are `oracle_calls`); the loss-function type is `MeasureInputs` and the logical hook input `OracleInputs` keeps its name; size accepted.
- **Booked for W9 (first commit):** the slot checker's ban list: a planted source such as `from logical import oracles; x = oracles.Jobs` must be a finding, shown red with the entry removed, and every other entry of that ban list gets the same check in the same commit (ACE: cover, do not cut; found because the `logical.oracles` entry guarded nothing).
- **Booked for the tail unit (W10):** the measurement MOVE `MEASURE`/`measure()` (9 test files; `Run.measure()`) becomes `TAKE_READING`/`take_reading()`, with variables holding its kind (ACE: one word for two meanings is what the pass removes; a read is a query, not a move, so not `READ`); plus `.logging`, `tolerance`, `verbose`, `pairing`, the last `step` and `event log` hits. The `query`/`queries` wire (`queries_for`) stays for the later `query` row.
- **Rework:** W8 (1 round in progress). **Blockers:** none. **Deferrals:** none.

## Mon 28 Dec 2026, 10:25: W7 (ClassDecl) merged; W8 (processor to oracle) building

- **Merged:** W7 `c39769cf`: `ClassDecl` is `GameDeclaration` (135 tokens in 25 files, no collision, test ids unchanged so no rows; the slot checker's allow-lists and docstrings follow, with a red-then-green fault test). Fresh review PASS (independent node pairing 0 differing of 4,989 definitions; mutations in the slot checker fail); `ci/` green.
- **In flight:** W8: `processor` to `oracle` in one pass with the OLD sense of `oracle` (a metric's loss functions: the block `oracle calls`, `OracleInputs`, `ORACLES`) to `measure`, and `Finding` to `answer`, as the rename table's rows say; the module `processors.py` moves to `oracles.py`. The identifier check has `processor` as a term but not `oracle`, so the old-sense pass is proved by the unit's sense table and a before/after census that the fresh reviewer rechecks by reading. The builder may propose a split (A measure, B oracle, C answer) if hand-edited lines pass about 600.
- **Then:** W9 `Plant` to `EmulatedWorld`; W10 the tail (`.logging`, `tolerance`, `verbose`, `pairing`, the last `step` and `event log` hits); then the records, glossaries and status lines, and the last unit.
- **Rework:** none this unit. **Blockers:** none. **Deferrals:** none.

## Mon 28 Dec 2026, 09:40: W6 (Outcome, answer) merged; W7 (ClassDecl) building

- **Merged:** W6 `447b9878`: a move's result is `MoveResult` / `move_result` (the class `Outcome`, the datum type `Answer`, `Reply.answer`, the port and wires, 108 event-payload and dict keys, by sense). On the ACE's calls the disposition value `"answer"` (the ordinary verb) and the world's and the custodian's `outcome` are kept with kept rows, payload keys are judged by sense (storage is no reason to keep a retired word), and an entry in any mapping whose value is a slot's filling takes the slot's key (`plant["actuate"]`). Fresh review PASS; the delta round (two kind-string names, one prose line) had a fresh delta review PASS; `ci/` green; dev CI green at `94ac90a7`.
- **Remaining by-name units (ACE call, in order):** W7 `ClassDecl` to `game_declaration`; W8 `processor` to `oracle` with `Finding` to `answer`; W9 `Plant` to `EmulatedWorld` (split by folder only if hand-edited lines pass about 600); W10 the tail, reviewed once: `.logging`, `tolerance`, `verbose`, `pairing`, the last `step` and `event log` hits. Then the records by folder, glossaries and status lines, and the last unit.
- **Rework:** W6 (1 round). **Blockers:** none. **Deferrals:** none.

## Mon 28 Dec 2026, 08:48: W4 (land) and W5 (observe) merged; the id-coverage check runs live; W6 (Outcome) next

- **Merged:** W4 `9e2e6026`: `land` is `actuate` (65 rows, 5 merged with W3's as `W3, W4`; variables holding an actuator are `actuator`). On the ACE's call the rename list's id-coverage test now runs live, with planted-removal tests for a re-id'd row and an `added` row, so a dropped row is found at the first merge that drops it (it found W3's missing row). A retired-name test guards the frozen trials' table. W5 `225fac14`: `observe` is `observation` (105 tokens in two runs, 20 id rows of which 4 chained `W4, W5`, 259 kept hits). On the ACE's calls a function that is a slot's filling takes its slot's key wherever held (function, parameter, local, `binds` entry), so the ten fillings keep `observation`; `LogRule.observed` is `observation_variables`; the provenance value `"observed"` is kept as ledger data. Both units had a fresh review, a fresh delta review of the fix round (the ACE's rule for every fix round), and a green `ci/`.
- **In flight:** W6 (`Outcome`, `outcome`, `answer` to `move_result`). Then ClassDecl, Plant and the emulated world, `.logging`, the other every-sense names, the one-sense words, the picture words, the records by folder, glossaries and status lines, and the last unit.
- **Rework:** W4 (1 round), W5 (1 round, prose). **Blockers:** none. **Deferrals:** none.

## Mon 28 Dec 2026, 07:38: W3a and W3 merged (the first by-name rename: step is resolution); W4 (land) building

- **Merged:** W3a `954e2c08` (the rename list's end-state exemption by file and its 'Kept hits' check). W3 `11cb348c`: `step` renamed everywhere in `spec/` and `tests/` (895 tokens in 74 files, 3 file moves, 584 test-id rows, 224 kept-hit lines), after three review rounds and the ACE's calls: nouns read as 'resolution' (class `Resolve` became `Resolution`; the verb `resolve` is kept for the function that does the resolving), the world 'advances' by its own dynamics (prose only), the slot checker keeps its incidental ban on a `.resolve` call, and every live pointer to a moved file was fixed repo-wide. Two tool defects the reviews found were fixed in the unit: the row generator's pairing (wrong rows silently) and the proof's import-order false positive.
- **In flight:** W4: `land` to `actuate` (with `actuation`, `actuated` by sense). Then observe, Outcome, ClassDecl, Plant and the emulated world, `.logging`, the other every-sense names, the one-sense words by sense, the picture words; then the records by folder, the glossaries and status lines, and the last unit.
- **Rework:** W3 (4 rounds, including two tool fixes). **Blockers:** none. **Deferrals:** none. Lessons from W3 are written into the by-name procedure (`briefs/wp20-byname-common.txt`).

## Mon 28 Dec 2026, 05:52: W1 and W2 merged (the check and the renaming tools); W3a building

- **Merged:** W1 `9944139c` (the vocabulary check; a third round closed the inflection gap: a term's last word also matches its `s`, `es`, `ed`, `ing` forms, so `steps`, `processors`, `landed` and the file `processors.py` are caught; allow table now 279 rows, 2,091 hits). W2 `13d97245` (the renamer, the row generator and the body-equivalence proof; two fresh reviews, a delta review, a last tiny round; size accepted at about 1,430 lines: scaffold). The renamer **fails closed** on an inflected form that has no entry of its own (ACE call), and `--rows` refuses without its maps.
- **In flight:** W3a (the rename list's end-state exemption for test files other packages created after Q2, and a 'Kept hits' section with its check). The by-name units follow, sequentially: step, land, observe, Outcome, ClassDecl, Plant, `.logging`, then the other every-sense names, the one-sense words by sense, the picture words.
- **Rework:** W1 (3 rounds), W2 (3 rounds). **Blockers:** none. **Deferrals:** none; items for the first by-name unit's brief: `--rows` trusts the renamer's earlier refusal; `observing=keep` on a multi-letter suffix gives odd names (give those forms their own entry).

## Mon 28 Dec 2026, 04:24: W0 merged; W1 (the vocabulary check) building

- **Merged:** W0 `6caad23b`: Q2 `5637f533`, the baseline (2,191 ids), the rename table (47 rows, every New decided by the ACE's 14 calls, with `certainty` for the component map's certainty tier), the census (106 terms), the 121 file rules over 460 files, the collisions the applying units will meet, and the rename list's checker (67 tests; stubbing each of its 11 checks fails a test). The one-binding check names the checker's two files as files whose subject is the retired words and still reads every identifier in them (a planted `verbose=True` fails it). Reviews: FAIL narrowly, PASS, PASS; each doubt settled by the ACE. Size accepted (about 1,430 lines).
- **W1** (the check: identifier extractor, terms file, allow table seeded with every unrenamed place by file, term and count, the `check.sh` step) is building. The by-name rename units follow.
- **Rework:** W0 (3 rounds). **Blockers:** none. **Deferrals:** none.

## Mon 28 Dec 2026, 03:37: W0 in its fix round; W0a merged

- **Merged:** W0a `a3423ddf`: the carve list's end-state id check is frozen at WP19's acceptance (`WP19-final-ids.txt`, 2,051 ids reproduced byte for byte at `7c6aaec2` by the reviewer), so the new and renamed tests of WP20 and WP21 no longer fail it. A fault test for each of an unnamed id, a wrong row and a removed row's id; review PASS; `ci/` green.
- **W0** (Q2 = `5637f533`; baseline 2,191 ids; 47-row rename table; 14 calls; census of 79 terms; 121 file rules over 460 files): first review FAIL narrowly (three records errors, the id table lacking `added` rows, small items); all recomputed by the reviewer (553 census cells, baseline, file rules, mutations). The ACE accepted the size (1,326 lines of code and tests) and decided all fourteen calls as the list's defaults, with `certainty` for the component map's certainty tier and the plain spelling of the retired word in the checker. The fix round is building: the decided New column, those calls, the reviewer's defects.
- **Rework:** W0 (1 round, in progress). **Blockers:** none. **Deferrals:** none. W1 (the check) starts after W0 merges.
