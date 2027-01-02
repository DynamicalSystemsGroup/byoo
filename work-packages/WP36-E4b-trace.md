# WP36-E4b: trace

The ledger's remaining clauses on the extended fishery (`work-packages/briefs/wp36-e4b-brief.txt`, with PM15's added line on C-P4.5, C-P4.7 and C-P4.13, and `wp36-common.txt`). Worktree `../byoo-wt/WP36-E4b`, branch `WP36-E4b`, at `dev`'s `17dea62bd`, which holds E4's merged ledger (PM15 fast-forwarded the worktree). No private source opened.

## Read

The two briefs; `notes/mission-3/closure/README.md`; `fishery/ledger.py` and its tests; `WP36-E4-trace.md`; C-B3's Interface, item (b), C-B3.4, C-B3.5, C-B3.13, C-B3.14 and C-B3.18 (`bindings.md`); C-P4.1 to C-P4.13 (`parts.md`); `notes/mission-3/research/mitigations/time.md` (M5) whole and `worker.md` sections 5 and 6; the candidate's section 4; `spec/functional/base.py` (`Envelope`, `COVERED`, `entry`, `intact`, `check_chain`) and `tests/functional/test_functional_base.py`'s planted version 2; the harness's `carrier.py`, `game_app.py`, `c5.py`'s header and `app/fishery_app.py`.

## Calls, each with its reason

1. **Shared lines touched.** `ledger.py`: `Ledgered.pipeline` passes `**self.stamp(e)` to `spec/`'s `entry`, and `stamp`, returning none, is added (5 lines), so E4b's run sets an entry's version and its fields past version 1's without copying the pipeline; `_refusals`' own loop refuses C-P4.5's names and C-P4.2's reads (4 lines). `test_ledger.py`: five plants in `test_c_k5_c_k6_c_p4_2_refused_at_assembly`. `closure/README.md`: the C-B3 and C-P4 rows, gaps 9 and 14, gaps 23 and 24, and an E4b section. `fishery/README.md`: an E4b section, and E4's test paste rerun with the five plants.
2. **C-P4.5 closed** (the ACE's call, in the brief). An own rule naming a role, a metric or a bundle field is refused (C-P4.5, with C-P4.4), and one with `sigma` or observation variables, reading state outside a coupling, is refused (C-P4.2). A role condition has no form in `LogRule`, so there is nothing to plant.
3. **Version 2** (C-B3.18, C-B3.14). `spec/`'s `COVERED` names version 1 only, and `Envelope` has no sequence fields: gap E4b-G1, new (02:22 (1)), reported to the PM for the candidate's list. The stand-in registers item (b)'s version 2 (version 1's list, the index, batch, place, arrival and source instants, then the schema) in `COVERED` at import, as `spec/`'s own test plants one, and adds `Sequenced`, its bundle; `spec/`'s `entry`, `intact` and `check_chain` then build and check both versions unchanged. The file `spec/` is not edited; the registration is the application's, in process.
4. **The stamps.** `Stamped` sets each item's index, its batch (counted by the blocks carrying a sequenced item) and place, and, M5's clock item not being built, its block's time as both instants (G-T1, F-7); a refusal at entry's entry takes its record's two instants and no index.
5. **The pipeline** (C-B3.13). Each entry's export line goes to `Pipe`, a stub of the custodian's pipeline that keeps a line once by its id and fails as told. A failure answers cannot be determined, keeps the line as written for a retry and changes no call's result; what the action does then is C-B5's, not run.
6. **Time.** M5's clock item is not merged; WP35-C5's stand-in carries no arrivals, due instants, wake or time criteria. So C-P4.8's time criteria, C-P4.9, C-P4.11 and a declared span under C-P4.12 stand in, citing `time.md`; no item of the candidate's section 4 applies, the clock item being the engine's machinery, not a `spec/` defect. Reported to the PM.
7. **C-P4.7 and C-P4.13** by named tests of their nulls. C-P4.7's lone receipt and C-P4.13's batch state are not run here: the first is WP35's worker proof, the second the Fourth-form rules row's.
8. **A gap in the harness** (E4b-G2): `Carrier._link` builds a refusal at entry's event with $n$ None, where C-B3.18 gives it the last resolution's $n$. The harness is imported, not edited: reported to the PM.
9. **Not run:** C-B3.18's fixture of a batch holding a receipt and two requests. On the carrier each call is committed before the next, so under the null each request is its batch's only item; a batch of several needs concurrent sends, as WP35-C5's count rule does. Reported to the PM.
10. **Rows.** C-B3 and C-P4 stay working in part (C-B3.16's other operations; C-P4.1's deviation clause, E1c), so the counts line stands, recounted from the table: no row's status moved. Gaps 9 and 14 updated, 23 and 24 added.

## Tests first

The new tests before the module (20:31:49): `ModuleNotFoundError: No module named 'sequenced'`, at collection. The five plants at assembly before the refusals (20:31:55): `5 failed, 9 passed`, each `DID NOT RAISE ValueError`. After the module, one expectation of mine was wrong (20:32:37): the index test assumed entries for items 4 to 7, but the stale harvest and the survey log nothing; the test now asserts the indices in order within 4 to 7, each batch its index and place 0. Then (20:33:05) `8 passed`.

Three mutants of `sequenced.py`, the module put back after each, show the tests tell them apart:

```text
== mutant 1: no dedupe by id
FAILED test_c_b3_13_a_retry_resends_the_entry_as_written_and_forks_nothing
1 failed, 7 passed in 12.04s
== mutant 2: a failing append not caught
FAILED test_c_b3_13_c_b3_14_a_pipeline_down_throughout_changes_no_result
ERROR test_c_b3_13_an_unreachable_pipeline_answers_cannot_be_determined_through_the_node
(and the six other tests on the node's fixture)
1 failed, 7 errors in 3.81s
== mutant 3: the version never raised
FAILED test_c_b3_14_entries_of_two_versions_stay_intact_each_by_its_own_list_through_the_node
FAILED test_c_b3_18_each_sequenced_event_carries_its_index_batch_place_and_instants_through_the_node
FAILED test_c_b3_18_under_version_2_the_index_alone_moves_the_hash
3 failed, 5 passed in 11.87s
```

## Checks

`sequenced.py`'s run, 20:33:26 to 20:33:38, exit status 0, and `test_sequenced.py -v`, 20:36:47 to 20:36:59, `8 passed in 11.91s`, are pasted in `fishery/README.md`, with `test_ledger.py -v`, 20:38:06 to 20:38:48, `44 passed in 40.95s`. E4's, E1b's, E2's and E1a's tests (20:34:01 to 20:35:48): `98 passed in 106.91s`.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
26 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/scripts/test_record_pointers.py -q
7 passed in 1.10s
```

Lines (`git diff --numstat`, the trace beside): `sequenced.py` 176, `test_sequenced.py` 123, `ledger.py` 9, `test_ledger.py` 5, `closure/README.md` 10 added or rewritten and 4 removed, `fishery/README.md` 105 added and 38 removed, of which about 85 are pasted output (E4b's run and tests, and E4's tests rerun): 428 in all, about 343 without the pastes, against about 340 and the 600 stop.

## Round A

From the fresh review's G1 and F1, with the citations:

1. **The covered list leaks** (G1). The import-time registration is gone; `covering()` puts version 2 in `spec/`'s `COVERED` for a block and takes it out after, unless it was there before. `main()`, the module fixture (now a yield fixture) and the in-process test run inside it. A new test asserts `COVERED` is `[1]` after import, `[1, 2]` inside the block, `[1]` after it, and that `spec/` then refuses an entry of version 2.
2. **A source instant sent as no integer stops FinalizeBlock** (F1). A refusal at entry keeps each instant only when it is an `int`, else none. A new test sends NaN, inf, 1.5 and `"noon"` as the stranger's source instant.
3. **Citations.** The C-B3 row, the C-P4 row, gap 9 and gap 23 now cite the candidate's section 4 (the clock item among the engine's inputs) and its base defect 27, both on dev, in place of "reported to the PM".

Failing first (21:01:43): `6 failed, 7 errors`, each `module 'sequenced' has no attribute 'covering'`. With `covering()` (21:02:02 to 21:02:16): `4 failed, 9 passed`, the NaN and inf cases with `ValueError: Out of range float values are not JSON compliant`, 1.5 and `"noon"` kept as the source. With the int check (21:02:22 to 21:02:35): `13 passed`. `sequenced.py`'s run, 21:03:12 to 21:03:24, exit status 0, its output as pasted in `fishery/README.md`.

Lines (`git diff --numstat`, insertions, the trace beside): `sequenced.py` 22 (4 removed), `test_sequenced.py` 32 (3 removed), `closure/README.md` 4 rewritten: 58, against about 52 and the 60 stop.
