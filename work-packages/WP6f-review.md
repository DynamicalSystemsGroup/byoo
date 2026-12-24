# WP6f: acceptance review

Fresh-context reviewer, independent of the units. Reviewed at `dev` a59cd89d (G38, partial G38b on the final head `bbe5bc41`; the tree outside `work-packages/` is identical to `a59cd89d`: `git diff --stat bbe5bc41 a59cd89d -- . ':!work-packages'` is empty), worktree branch `WP6f-review`, 2026-12-23. Against `work-packages/WP6f-scope-of-work.md` (approved by the ACE, `WP6f-decisions.md` 21 Dec 21:30). Decision rows are cited as "dec DD HH:MM" (Dec 2026) in `WP6f-decisions.md`, "dec6b" for `WP6b-1-decisions.md`, "dec8" for `WP8-decisions.md`. Gate logs are in the ACE's scratchpad (`g38b-*.log`, `g38b-verdict.txt`, `g38-*.log`, `g38-verdict.txt`). This review does not accept the work and writes no decision: acceptance is the supervisor's, by the record the scope names (the ACE's verbal acceptance, quoted in `WP6f-decisions.md`, and the chief engineer's merge of the M3 milestone PR).

**Recommendation: recommend acceptance with the listed gaps noted**, after the ACE records his own `scripts/check.sh --full` at the final merge (GE-9, a gate that only he can close) and decides gaps 1 and 2 below (a reading of GE-3a, and the digest line of R-22). Nothing else stands in the way: every R-item is met by a test that passed on the final head, a record, or a ruling.

## Commands run

| Check | Result |
|---|---|
| Final gate, G38b on head `bbe5bc41` (`g38b-verdict.txt`) | `fast: rc=0`; `s2b-workercap: 163 passed`; **`s3-surface: 9853 passed, 40 warnings in 1621.81s, rc=0`** (BYOO_FULL, docker entries test included, no skip); `s4-rest: 22299 passed, 8 skipped`; `scat-tools: 5759 passed, 26 skipped, total 5785 equals the baseline`; `scat-lint: rc=0` ("All checks passed!", 271 files formatted); `coverage: the shards' test ids equal the whole tree's (37305 ids)` (`g38b-coverage.diff` is empty) |
| First G38 on head `1981d34d` (`g38-verdict.txt`) | `s1-locality: 40 passed`; `s2-domain: 3972 passed, 2 skipped`; `s3b-bounded: 1128 passed` (own shard, 13 min, no kill); `s4-rest 22299/8`; SCAT 5759/26/5785; **`s3-surface: 5 failed, 9837 passed`** (all five fixed: dec 18:25 and 19:26; the five were U25's missing content and four test-side reds) |
| Why a partial G38b is enough | `git diff --stat 1981d34d bbe5bc41 -- src packages` is empty; the 10 files changed outside `work-packages/` are `deploy/*` (5) and `tests/surface/*` (5), no file of `tests/domain`, `tests/ant`, `tests/test_bounded_everywhere.py`: so the domain, locality and bounded shards of G38 stand for the final head (the condition set at dec 19:26). The ACE approved the partial (dec 19:26) |
| Surface ids | `grep -c '^tests/surface/' g38b-collect-all.log` = **9853**, equal to the passed count of the surface shard; 37302 collected in all; `git show a59cd89d` message names the same shards |
| The thirteen `--check` scripts, the structure checker, the digests of the read-only references | **Not run by me**: run by a docs agent from `WP6b-1-docfix` on the `a59cd89d` tree, output kept in `review-inputs.md` (scratchpad), sections C, C2 and D; cited in R-20 and R-22 |
| Git reads | `git log --first-parent`, `git diff --shortstat` and `--name-only` per merge from `d123fa71` to `a59cd89d`; `git diff --numstat` of each merge into `src/byoo`; read-only |
| Not run | No pytest, no docker, no uv by me. Test ids below are read from `g38b-collect-all.log` and the test files on this tree; passing is the shard's (`rc=0`, 9853 of 9853) |

## Definition of good enough (scope lines 252 to 262)

Verdicts: **met**; **met, reading stated** (met on a reading the supervisor may change); **NOT MET**; **dropped by ruling**. Nothing is left pending.

| ID | Item | Verdict | Evidence | Open |
|---|---|---|---|---|
| GE-1 | R-1 to R-22 met, each check run and its output kept here | **met, reading stated** | the R-table below; each row names the check and its output. R-22's digest equality cannot be shown (no before digest exists; see R-22) | gap 2 |
| GE-2 | The five studies decided by the ACE | **met** | dec 21 22:15 (TS-F2 B, TS-F4 A, TS-F5 W1 with X0; TS-F1 and TS-F3 decided as categories only, as ruled at 21 21:30 row 3); `docs/surface/studies/tsf1..tsf5-*.md`, `joint-hosted-choices.md` | none |
| GE-3a | F-1 to F-4, F-11, F-12, F-14 pass on SCAT and ANT through both adapters, hosted | **met, reading stated** | `test_worked.py` `test_R19_scat_is_set_operated_and_exported_hosted_and_on_the_command_line`, `..._ant_...` (the MCP adapter over streamable HTTP, bearer tokens, git store, exporter on the after-write hook, and the CLI, step for step equal); `test_hosted_git.py` (3, `hosted(kind,...)`); `test_mcp_paths.py` R11 hosted (7) and R3/R5/R18 hosted (3); `test_cli_remote.py` (2). The hosted runs use the tests' `SCAT_BUNDLE` and `ANT_BUNDLE` (`forms_kit.py`). On the **installed** entries: hosted ANT read commands (`tests/guide/test_guide_getting_started.py::test_the_remote_form_takes_the_commands_the_pages_use`) and, new since the acceptance walk, U25's `test_D7_the_disposable_entries_form_serves_ant_and_scat_by_name_through_the_proxy` (describe and whoami for both entries through the TLS proxy, three test identities, ran in G38b, no skip). No test operates the **installed SCAT** hosted beyond describe and whoami | gap 1 |
| GE-3b | F-5 to F-10 on a real pairing each, or on the synthetic pairing, the choice recorded | **met** | choice recorded dec 23 16:27 ("F-6, F-7 and F-10 on the synthetic sets kit are recorded as the choice good-enough allows"); F-5 `test_bulk.py` (17) and installed `test_bulk_land_exit_status.py`; F-6 `test_review.py` (8); F-7 `test_promote.py` (8); F-8 `test_snapshot.py` (27, SCAT and ANT and the synthetic); F-9 `test_migrate.py` (11, on copies of ANT with two revisions); F-10 `test_staleness.py` (10). All in the surface shard, 9853 passed | none |
| GE-4 | The synthetic third pairing and the rename test pass, surface code unchanged | **met** | `test_generality.py` (11): `..._shares_no_name_with_scat_or_ant`, `..._is_accepted_by_the_base_on_this_tree`, `..._derived_only_from_its_declaration`, `test_R5_the_rename_replaces_every_declared_name`, `test_R5_a_renamed_pairing_offers_the_renamed_set_with_no_surface_change`; `test_derivation.py` rename, add and remove x crates, scat, ant (9). The copy is made in the test, so no surface file changes | none |
| GE-5 | `src/byoo` diff empty, or the base reference moved only by an outcome (ii) the ACE recorded | **met** | the base-diff record below, with the ACE's ruling (3) of dec 23 18:13 | none |
| GE-6 | Every need has an outcome; every finding seen by the ACE | **met** | all 22 SN needs: SN-3, SN-17..20 (dec 22 00:53 to 02:57), SN-2 (OP-5, dec 21 23:31), SN-6, 7, 12, 14, 15, 16, 22 (dec6b), N-1..N-10 (dec 22 06:41); the nine the walk found open (SN-1, 4, 5, 8, 9, 10, 11, 13, 21) and WP6d's finding 7 are closed by dec 23 18:13 (1): "the outcome is the class and recommendation the needs table records for each ... all accepted as written. SN-8 (marks) ... is routed to WP6b-2". Scope findings 1 to 6 and 8: dec 21 21:30 rulings (1) to (6) | none |
| GE-7 | The agentic instance as OD3 decides | **met** | OD3 (a) (dec 21 21:30): no agentic entry is on `dev`; `docs/surface/worked.md` lines 16-17 state the move to WP6e's first pass; `test_worked.py::test_R19_the_agentic_instance_is_recorded_as_moved_not_claimed` pins it. Mission R-15's agentic part stays open until WP6e (dropped by ruling, see Dropped items) | WP6e |
| GE-8 | Readiness record exists, R-21 holds | **met** | `docs/surface/readiness.md` (115 lines, 22 lines marking the chief engineer's own acts); `test_deploy.py` `test_D7_the_readiness_record_names_existing_tests_and_marks_his_acts`, `test_R21_*` (5); R-21 below | none |
| GE-9 | The ACE has recorded his own `check.sh --full` at the final merge | **NOT MET** | no row records it. The PM's gates are G38 (first run, 5 surface reds) and G38b (partial, ACE-approved dec 19:26); both are in the table above. This is the ACE's act | gap 3 |

## Requirements

| ID | Verdict | Evidence (tests are in the surface shard of G38b: 9853 passed, rc=0) | Open |
|---|---|---|---|
| R-1 Regression oracle | **met, with ruled exceptions** | SCAT `5759 passed, 26 skipped, total 5785 equals the baseline` (`g38b-verdict.txt`, `g38-verdict.txt`); `baselines/scat-tools.md` on `a59cd89d` reads 5759/26/5785 (the 5757/5783 of the scope moved by dec 23 17:13: two files added to SCAT's package, `bundle.py` and a README, widen a parametrised SCAT test). Per-merge gates: of the 37 first-parent merges from `aefb4d19` to `a59cd89d` whose subject names a WP6f, WP8 or TI unit (a few also carry a WP6b unit), 27 name a full gate in the subject (read from the subjects, not re-derived from the logs) (gates #1 to #5a, g19 to g38) and 10 a partial, sized or quick gate under an ACE ruling (U12, TI-1, U12c, U13-2, U20, U18, U12e, U20b, TI-3b, and the WP6b-A6c-2a/2b merge). **The stated check "diff of `packages/scat-tools packages/ant-entry baselines` is empty" is not empty**: 22 files, +1461/-126 (`git diff --shortstat d123fa71..a59cd89d`). Every hunk has a ruling: WP8-W-A, W-A2/A3/A4 (licence, NOTICE, bounded requirements: dec8 22 06:37 to 11:06, 23 16:12), WP6f-U12 form naming in `ant_entry/cases.py` and `scat_tools/pairing.py` (dec 22 07:19, 14:30, 20:01), WP6b-A5/A6/A8/A11 for the entries' process and rules (dec6b), U24a/U24b/U29/U31 installable bundles and `NoSuchRecord` in ANT's operations (dec 23 16:21, 16:23, 17:15). **One SCAT test is changed** (`packages/scat-tools/tests/views/test_dependencies.py`, +44/-8, WP8 W-A2): accepted by dec 23 18:13 (2). No ANT test changed (`git diff d123fa71..a59cd89d -- packages/ant-entry/tests` empty) | the last full gate by the ACE: GE-9 |
| R-2 Base unchanged | **met** | the base-diff record below: 58 files, +7285/-711 across 24 merges; WP6f-owned: 2 files (`src/byoo/step/__init__.py`, `step/step.py`), +36/-5, two backward-compatible `ValueError` subclasses; the rest is WP6b-1's units. Ruled dec 23 18:13 (3) | none |
| R-3 Every change through the step or MX-8 | **met** | `test_operate.py::test_R3_every_operation_of_the_catalogue_writes_only_through_the_step_or_admission[crates\|scat\|ant]`, `test_R3_a_surface_operation_that_writes_the_store_directly_is_caught`, `test_R3_a_write_behind_the_write_entry_is_caught` (the planted mutations the scope asks for, as tests); the same spy for bulk (3), review, promote, staleness, snapshot, MCP (`test_R3_every_write_through_the_mcp_path_...`, `..._hosted_path_...`), hosted git (`test_R3_hosted_every_write_on_the_git_store_goes_through_its_write_entries`). Reviewer mutation probes are recorded in the unit rows (not re-run here) | none |
| R-4 No pairing vocabulary | **met** | `test_vocabulary.py` (8): `test_R4_the_surface_s_package_has_no_pairing_word_and_imports_no_pairing`, planted word in a scratch copy caught for scat, ant, agentic and an ordinary word in a name, planted import of a pairing caught (2). Fast stage of G38b: `vocabulary: no SCAT, ANT or agentic word in .../src/byoo (173 terms)` (the base; the surface is scanned by the test) | none |
| R-5 Derived, not written; equal on every path; rename | **met** | `test_derivation.py` (24): offered set equals declarations plus generic operations for crates, scat, ant; each operation names its source; rename, add, remove copies; the schema describes and never gates; the dispatcher runs every operation offered. Equality with the base's step on each path: `test_mcp_paths.py::test_R5_the_mcp_outcome_equals_the_library_call_and_the_base_s_step`, `test_cli_paths.py` (74), `test_generality.py::test_R5_the_synthetic_request_set_has_one_outcome_on_every_path` | none |
| R-6 Self-description | **met** | `test_mcp_describe.py` (18) and `test_cli_describe.py` (34): `test_R6_tools_list_equals_the_catalogue[crates\|scat\|ant]`, `test_R6_every_tool_states_its_parameters_and_what_it_returns[...]`, `test_R6_describe_json_equals_the_catalogue[...]`, `..._needs_no_instance_and_no_identity[...]`, `test_R6_help_lists_every_command_and_every_option_with_its_description[...]` | none |
| R-7 Set | **met** | `test_set.py` (16): `test_R7_entries_are_found_through_the_registry_lookup`, `..._when_and_why_attributes_are_read_back_as_the_entry_states_them`, `..._assembly_refuses_with_every_reason_passed_through_unchanged[check 1\|2\|3]`, `..._starts_an_instance_whose_pairing_and_version_are_read_back[crates\|scat\|ant]`. Attributes through the CLI on the installed entries: `test_scat_installed_by_name.py`, `test_ant_installed_by_name.py`, `test_first_commands_without_identity.py`. OD2 (a): no bring-your-own on a hosted service | observation 4: through the MCP adapter `surface.attributes` is pinned by catalogue equality and hostile-argument tests, not by a read of its content |
| R-8 Operate | **met** | `test_operate.py` (26): read, trial (version unchanged), landing with attachments, refusal, waiver reported as waived, trajectory with every act, for crates, scat, ant; end to end on the installed entries `tests/guide/test_guide_getting_started.py` (heavy and light "run as written", 15 tests, rest shard 22299 passed) | none |
| R-9 Refusals whole | **met** | `test_refusals.py` (17): `test_R9_each_process_refusal_kind_reaches_the_caller_whole[...]` (eight process kinds parametrised: not-admissible, not-permitted, guard-failed, decider-not-allowed, undeclared-move, machine-decides-person, plan-without-person, declaration-unmet), `not_in_state_space`, `state_changed_..._second_writer_can_trial_again`, not-waivable, actor-missing, a sample of assembly reasons, `no_refusal_becomes_a_bare_error_or_a_pass`; MCP `test_R9_a_refusal_is_an_error_result_carrying_the_base_s_refusal_whole` | none |
| R-10 Concurrent writers | **met** | `test_concurrency.py` (49): `test_R10_two_writers_from_one_version_the_second_is_refused_then_trials_again_an...` (shared git store and local), `..._two_processes_race_the_version_ref_and_exactly_one_lands_each_round`, `..._a_reader_pinning_while_three_writers_race_never_sees_a_torn_pair_of_refs`, `..._landings_signatures_and_waivers_survive_a_return_...`; hosted, separate processes: `test_hosted_git.py::test_R18_hosted_clients_in_separate_processes_share_no_store`. The "disposable environment" is a local service process (default 11) | none |
| R-11 Identity | **met** | `test_identity.py` (14): three identities bound to their roles, no identity refused, claiming another refused, machine role at a person's act refused by the base unsoftened, `..._recorded_identically_on_every_path`, test identities marked; hosted tokens: `test_mcp_paths.py::test_R11_hosted_*` (7), `test_oidc.py` (51), `test_oidc_review.py` (34), `test_operator*.py` | none |
| R-12 Bulk, review, promote | **met** | `test_bulk.py` (17) `test_R12_a_bulk_trial_lists_every_refusal_with_its_reason_before_any_write`, `..._the_reviewed_record_is_unchanged_by_a_trial_a_refusal_and_a_landing`; `test_review.py` (8); `test_promote.py` (8). On the synthetic sets kit (choice recorded, dec 23 16:27) | marks on SCAT and ANT: SN-8, routed to WP6b-2 (dec 18:13) |
| R-13 Snapshot and return | **met** | `test_snapshot.py` (27): `test_R13_a_snapshot_is_kept_and_read_back_with_its_state_version[...]`, `..._a_return_yields_the_snapshot_s_state_and_loses_no_record[...]`, `..._signatures_and_waivers_landed_after_the_snapshot_survive_the_return[...]` for crates, scat, ant | none |
| R-14 Versioned pairings and migrate | **met** | `test_migrate.py` (11): a look at a satisfied and an unsatisfied revision, a migration that lands whole after a snapshot, one refused whole, the instance states its version, the entry unchanged by the test's copies | none |
| R-15 Staleness | **met** | `test_staleness.py` (10): `test_R15_the_three_cases_are_listed_where_the_pairing_states_its_claims`, `..._the_product_presents_no_stale_interpretation_as_current`, `..._where_the_pairing_states_no_claims_the_third_case_is_not_applicable`. The third-case finding is recorded below | WP6e's triage |
| R-16 Export | **met** | `test_export.py` (89): `test_R16_the_product_states_the_state_version[...]`, `..._equals_a_fresh_read_of_the_records_at_its_version[...]`, `..._each_landing_carries_actor_role_time_and_justification_or_signature[...]`, `..._exporting_the_same_state_twice_gives_the_same_bytes`, `..._two_processes_give_the_same_bytes`, `..._the_manifest_lists_each_output_s_digest[...]`, `..._a_fault_mid_build_leaves_the_previous_product_whole`; installed: `test_installed_export.py` (14) | none |
| R-17 Outside changes | **met** | `test_outside_change.py` (19, each on `[shared]` and `[local]` stores): reported at the next read and refuses every write, admitted through MX-8 with who admitted it, refused when not in X; installed commands `test_outside_commands.py` (16). Hosted operator tool: FW-14 dropped by ruling (dec 23 16:47) | none |
| R-18 Hosted first, local optional | **met** | `test_forms.py` (7): `test_R18_one_scenario_in_both_forms_gives_equal_results_and_refusals`, `..._no_hosted_test_reads_the_store_through_the_file_system`, `..._the_check_finds_a_hosted_test_that_reads_the_store` (the reviewer's grep, as a test); the hosted marker in `tests/surface/conftest.py`; `test_hosted_git.py`; D7 against the real image: G38b ran with BYOO_FULL, docker entries test included, image rebuilt (`g38b-image.log`: "Image byoo-surface:disposable Built") | none |
| R-19 Worked instances | **met** | `test_worked.py` (4): SCAT and ANT hosted and on the command line, `..._the_record_of_the_run_is_the_committed_doc_byte_for_byte` (`docs/surface/worked.md`, 69 lines). Agentic part: dropped by ruling (OD3 (a)) | WP6e |
| R-20 Studies hold their form | **met** | `uv run --frozen --all-packages python docs/surface/studies/<s>_scoring.py --check`, run by the docs agent on `a59cd89d`, **six scripts, six lines, rc=0**: `tsf1-hosting-platform.md: tables equal the script output`; `tsf2-shared-store.md: tables equal the script output`; `tsf3-identity-provider-and-binding.md: tables equal the script output`; `tsf4-mcp-server-framework.md: tables equal the script output`; `tsf5-export-forms.md: tables equal the script output`; `joint-hosted-choices.md: tables equal the script output; the verdict agrees with the matrix`. Also run, all rc=0: the four WP2 `ts*_scoring.py`, WP2's `joint_scoring.py`, `tsb1`, `tsb2`; `check_studies.py --root docs/trade-studies --require-joint`: "0 failure(s), 0 warning(s) in 4 study file(s)". Form read: each study has a robustness verdict (TSF1 not robust, TSF2 robust 92.7% of random weights, TSF3 not robust between Q and P, TSF4 not robust, TSF5 robust stage (a), a tie X0/X1 stage (b)), a recommendation, revisit triggers (the word occurs 1, 5, 1, 3, 2 times) and dated stability facts. The form is read here by headings and counts; I did not re-read the studies against `notes/architecture-practice.md`. The docs agent notes the WP2 checker fails by construction on the surface and registry study directories; not a gate | none |
| R-21 Nothing live | **met** | `test_deploy.py::test_R21_compose_publishes_ports_on_the_local_host_only`, `test_R21_the_proxy_terminates_tls_for_placeholder_hosts_only`, `test_R21_no_deploy_file_holds_a_secret`, `test_R21_the_disposable_scripts_stay_on_the_local_machine`, `test_R21_every_script_names_the_disposable_project_so_it_touches_no_other`, `test_R21_the_containers_hold_no_privilege_beyond_their_own`; `readiness.md` marks his act on 22 lines (the go-live steps). The units' commands: the image builds and the disposable stack ran locally, under the chief engineer's approval (dec 22 18:45 image build; dec 23 02:17 caddy pull inside it; dec 23 17:56 "test approved" for U25's denied runs). The approval (dec 22 18:45) is bounded: "The disposable environment runs on 127.0.0.1 only and is torn down by its own script. Nothing is pushed to a registry, published or exposed, no account is made and nothing is spent." | none |
| R-22 Blast radius holds | **met, with ruled exceptions; digest equality not shown** | the per-unit table and the outside-the-table list below. Read-only references (the ant-rdf clone, the glossary-complex, every private repository): no unit's file list contains them (they lie outside the repository, so `git diff` cannot show them). A digest of each, taken from outside by absolute path (`review-inputs.md` section D): glossary-complex 97 files `9484e825...f4c2`, `.git` (29 files) `c3788660...9d95`; `byoo-refs/ant-rdf` 282 files `1b544a60...8d5c`, `.git` (665) `273ed06f...02d2`. **No before digest was recorded** by WP6f or WP6b, so "equal before and after" is not shown; these digests are a baseline from today. Weaker evidence: in glossary-complex no working-tree file is newer than 2026-12-21 09:00 and the only newer files (3, in `.git`) date from 21 Dec 10:36; in `byoo-refs/ant-rdf` nothing is newer than 20 Dec 07:19 (its clone); WP6f was approved 21 Dec 21:30 and its first code unit merged 22 Dec 01:06, so nothing changed after WP6f began. `dsg-ant-private` was not opened | gap 2 |

## Goals

| ID | Verdict | Evidence |
|---|---|---|
| G1 Operations layer | **met** | R-3, R-8, R-9; `packages/byoo-surface/src/byoo_surface/layer/` |
| G2 No process content | **met** | R-4, R-5; GE-4 |
| G3 MCP server, remote and local | **met** | R-6, R-11, R-18; `mcp/`; `test_mcp_paths.py` (29) |
| G4 Command line | **met** | R-5, R-6; `cli/`; `test_cli_paths.py` (74), `test_cli_describe.py` (34) |
| G5 Data products kept current | **met** | R-16 |
| G6 Collective and hosted | **met** | R-10, R-11, R-18; `deploy/` |
| G7 Choices by trade study | **met** | GE-2, R-20 |
| G8 Ready for the chief engineer's act | **met** | GE-8, R-21 |
| G9 Base unchanged, SCAT passes | **met, with ruled exceptions** | R-1, R-2 |

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 Five studies and joint view | **met** | `docs/surface/studies/` (6 documents, 6 scripts); R-20 |
| D-2 Design note | **met** | `docs/surface/design.md` (530 lines; F-1 to F-14 table, derivation, needs); `docs/surface/needs.md` (SN-1 to SN-22) |
| D-3 Operations layer, stores, identity | **met** | `layer/`, `stores/` (memory, git), identity in `layer/identity.py`; R-3, R-8, R-10, R-11 |
| D-4 MCP adapter | **met** | `mcp/`; R-6, R-18 |
| D-5 Command line | **met** | `cli/` |
| D-6 Export | **met** | `export/`; R-16 |
| D-7 Deployable service, disposable environment, readiness record | **met** | `deploy/` (Containerfile, compose.yaml, disposable/, proxy/, hosted.env, README.md), `docs/surface/readiness.md`; GE-8 |
| D-8 Worked instances and generality proof | **met** | `docs/surface/worked.md`; R-19, GE-4; agentic instance dropped by ruling |
| D-9 Regression evidence and records | **met, reading stated** | this review (R-table, base-diff record, blast table, UC-23 finding); the glossary block (`glossary.yaml` line 304, 58 lines added, none deleted: `git diff --shortstat d123fa71..a59cd89d -- glossary.yaml`); gate records in the merge subjects and `WP6f-decisions.md`. "`--full` at each merge": see R-1 (27 full, 10 partial or sized by ruling) |

## Non-goals: was any touched?

| Non-goal | Verdict | Evidence |
|---|---|---|
| Any edit to `src/byoo/` by a WP6f unit | **touched, ruled** | `ca643009` MissingParam (U14d/U14e, dec 23 16:18, 16:21, "a recorded base change, backward compatible") and `2a6358ee` NoSuchRecord (U31, dec 23 17:15); both listed in dec 23 18:13 (3). No other WP6f unit touches `src/byoo` (blast table) |
| Process content in the surface | **not touched** | R-4, R-5 |
| A live service, accounts, public exposure, spending | **not touched** | R-21 |
| Requiring local use | **not touched** | R-18 |
| The registries' form, entry versions, agentic process, glossary domain (WP6b) | **not touched by WP6f units** | no WP6f unit file under `docs/registry/` or the registries |
| Changing WP6c's criteria or WP6d's scenarios | **not touched** | `git diff d123fa71..a59cd89d -- docs/user-testing` is empty |
| User documentation, onboarding, release readiness (WP8) | **not touched by WP6f units** | WP8's units wrote `docs/guide`, `docs/release`; WP6f units wrote `docs/surface` only (plus `docs/reference` regenerations, see outside-the-table) |
| A graphical interface, publishing, performance work | **not touched** | the hardening units (bounded texts, time limits on git processes, LRU caches of U32) serve the hosted service's safety (G6), not speed; their volume is large. Reported for the supervisor, see observation 3 |
| Changing SCAT or ANT's entry | **touched, ruled** | R-1: 22 files, each with a row; SCAT's and ANT's tests untouched but for `test_dependencies.py` (dec 18:13 (2)) |

## Dropped items (each cites its row)

| Item | Verdict | Row |
|---|---|---|
| The agentic instance in R-19 and mission R-15's agentic part | **dropped by ruling** (WP6e's first pass) | dec 21 21:30 OD3 (a); `worked.md` line 16; `test_worked.py` agentic test |
| X_P in PROV-O (TS-F5 X1) | **dropped by ruling** (D-13, unless WP6b's mapping lands) | dec 21 22:15; `test_export.py::test_R16_no_further_form_is_built_so_prov_o_is_not_used[...]` |
| A privacy gate, a run report, further export forms, a data-only pairing, role assignment as a governed act, snapshot by reference, SCAT on mcp 2.x | **dropped by ruling** (D-13 candidates) | dec 21 21:30 (6); dec 21 23:31 OP rows; dec 22 00:58, 02:14 (rows named in the acceptance walk; not re-read here) |
| FW-1 to FW-5 (wrong-kind reasons, tiers, collaborators, name rule, depth-bounded copy), FW-7 (ledger sort) | **dropped by ruling** (WP6b-1's items, listed because the scope's non-goals touch them) | `future-work.md`; dec6b 23 16:05 (the triage) |
| FW-6 (= WP6f-U14c: two mutant-killing tests, driver memory) | **dropped by ruling** | `future-work.md` FW-6; dec 23 14:26 (U14a re-cut, U14c) |
| FW-8 (a 10,000-deep request: the SDK's own parser answers 500) and U14b(i) | **dropped by ruling** | dec 23 16:10 |
| FW-9, FW-10 (SCAT page-body actions; SCAT bundle details) | **dropped by ruling**; installed SCAT offers `stub` and `set_status` | dec 23 16:23; `future-work.md` |
| FW-11 to FW-13 (bulk from a file, one instance per service, an `assemble` command) | **dropped by ruling** | dec 23 16:27 |
| FW-14 (hosted MCP tool for admit-outside and return) | **dropped by ruling** | dec 23 16:47 |
| FW-15, FW-16 (empty default instance name; kit mount in the disposable form) | **dropped by ruling** | dec 23 17:10 |
| FW-17 (eight text producers left to register with the shown-text net) | **dropped by ruling** | dec 23 18:25 |
| UC-23's third case for a pairing that states no claims | **dropped by ruling** to WP6e's finding rule | dec 21 21:30 (5); finding below |

## Base-diff record (R-2, with the ACE's ruling (3) of dec 23 18:13)

Ruling (3), verbatim: "WP6f's base d123fa71 moved by outcome (ii) only: WP6b-1's recorded units (A-series hardening, each with its row), U14e's `MissingParam` and U31's `NoSuchRecord`, both backward-compatible ValueError subclasses."

`git diff --shortstat d123fa71..a59cd89d -- src/byoo`: **58 files changed, 7285 insertions(+), 711 deletions(-)**. By merge (`git diff --shortstat <merge>^1 <merge> -- src/byoo`, first-parent):

| Owner | Merges (files, +/-) |
|---|---|
| WP6b-1 A3 | 44575cc0 (1, +7/-1) |
| WP6b-1 gate #4: A5, A6, A9 (with WP8-W-A, W-B1, WP6f-U11, which touch no `src/byoo`) | 20fb02ce (16, +1020/-73) |
| WP6b-1 A11, A7 | 6bb9ccf0 (4, +244/-20); cc662584 (9, +880/-36) |
| WP6b-1 A6c-1, A8, A6c-2a/2b, 2c | b7f59e07 (4, +41/-6); 2dceddab (9, +470/-14); 30e49f8a (3, +1085/-181); bd3c8d34 (7, +186/-103) |
| WP6b-1 A8b, A13, A6c-2e, 2f, A16, 2g | 73c23f80 (3, +72/-19); b4894490 (2, +197/-30); 1bd40380 (18, +485/-215); 0b65e05d (11, +169/-74); b096f5f5 (1, +46/-6); 0ace2067 (10, +236/-112) |
| WP6b-1 A6c-3g, 3r, A14b with A14, A18 | d1429e86 (1, +6/-3); 569426f1 (4, +121/-23); 4d5a9879 (15, +676/-89); 6d73da7b (1, +62/-1) |
| WP6b-1 A14c, A14d, A18d with A18b and A18e, A6c-4 with A6c-3 | d3ec63a1 (6, +95/-22); a574049c (4, +170/-8); 609fe270 (3, +480/-48); 297cc375 (5, +265/-39) |
| WP6b-1 A17, A17b, A18f | 7de16db2 (5, +245/-135) |
| WP6b-1 A14e, A14f-3 (inside G38 merge a59cd89d, 11 files, +676/-102) | A14e (7 files, +295/-69); A14f-3 (3 files, +345/-28) |
| **WP6f U14d with U14e** (`MissingParam`, `ca643009`) | inside a59cd89d: `step/__init__.py` +2/-0, `step/step.py` +22/-4 |
| **WP6f U31** (`NoSuchRecord`, `2a6358ee`) | inside a59cd89d: `step/__init__.py` +2/-0, `step/step.py` +10/-1 |

The A14e and A14f-3 and U14d and U31 rows sum to the +676/-102 of the G38 merge. WP6f's share is 2 distinct files, **+36/-5**; WP6b-1's is the rest, +7249/-706. No non-merge first-parent commit touches `src/byoo`. WP6b-1's own review carries the ACE's statement on the hardening volume (dec 23 18:13 (4)); it is not repeated here.

## Per-unit blast radius (R-22, D-9)

Method: for each first-parent merge into `dev` of a WP6f, WP8 or TI unit, `git diff --name-only <merge>^1 <merge>`, bucketed. Units merged inside the gate-tree merges of g35 and G38 (`a59cd89d`) and gate #4 (`20fb02ce`) are read from the merge of that unit into the gate branch (the net it added at that point), so a unit merged twice is read at its second merge. Areas: **S** `packages/byoo-surface/src`, **T** `tests/surface`, **D** `docs/surface`, **Dp** `deploy`. Anything else is named. Rows with "outside" name files outside WP6f's own table (scope "Blast radius"). Decision rows: the row that rules the unit (a unit with several rows lists the first and the last; the decisions file holds the rest).

| Unit | Merge | Files (areas) | Outside the table | Decision row |
|---|---|---|---|---|
| U0, U1, U2 studies | a7a98248, 234ae76c, 21e660aa | D 2, 6, 4 | none | dec 21 22:15 |
| U3 design note | 77691eea | D 2 | none | dec 21 23:31 |
| U4 layer core | aee03009 | S 12, T 7, D 1, surface pyproject 1, `uv.lock` | `uv.lock`: on the ACE's word | dec 21 23:41, 22 00:04 |
| U6 / U7 / U5 | 74e6fcce / 1de133fb / a457c5c6 | S 3, T 2 / S 4, T 5, D 1 / S 3, T 2 | none | dec 21 23:01; 22 00:53; 22 01:14 |
| U8 MCP / U9 CLI | ddbe94ac / 415cbae9 | S 6, T 2, pyproject, `uv.lock` / S 5, T 2 | lock and pyproject on the ACE's word | dec 22 02:25 / 22 04:16 |
| U4b wiring | 23461b21 | S 20, T 18, D 2 | none | dec 22 03:51 (SN-17..21: 00:53 to 02:57) |
| U10 export | ab3a57a1 | S 6, T 1, pyproject, `uv.lock` | lock and pyproject on the ACE's word | dec 22 02:14, 02:58, 03:17 |
| U11 deploy (in gate #4) | 20fb02ce | Dp 11, T 2, D 1 | none | dec 22 06:41 |
| U12 worked instances | e975ac48 | S 10, T 34, D 2, `glossary.yaml` | `ant_entry/cases.py`, `scat_tools/pairing.py` (form naming); new `tests/ant/test_label_terms.py`; glossary block is its own | dec 22 07:19, 14:30, 20:01; last 23 00:07 merge |
| U13-1 OIDC keys | 150e5842 | S 2, T 5, D 1, pyproject, `uv.lock` (PyJWT) | lock and pyproject | dec 22 07:52 (lock diff approved), 18:34 |
| TI-1 / TI-2 / TI-3 / TI-3b (worker cap, pools) | 25b40952 / 35daf4b4 / 2ffc2a43 / 742fecd3 | `tests/domain`, `tests/ant`, `tests/coupling`, `tests/support` (2 to 8 files each); no S, T or D | **all of it** (test infrastructure outside `tests/surface`) | dec 23 00:20; 02:26; 03:38; dec6b 23 09:34 |
| U12c / U12d / U12e / U12f | 2d60603c / 0bbe90a7 / dbe7d621 / 8e26e6fd | S 3, T 2 / S 4, T 2, D 1 / T 2 / T 3 | none | dec 22 20:40; 23 01:37; 23 06:01; 23 10:32 |
| U13-2 / U13-7 (stack U13-3..7) / U13-8 | 8292ff86 / 4c9b6714 / 8c9911d3 | S 1, T 8, D 1 / S 5, T 13, D 1 / S 5, T 7, D 1 | none | dec 23 00:45; 22 20:08 to 23 00:45; 23 02:50 |
| U16 / U17 / U19 / U20 / U20b | 664bd308 / 928cfeeb / 73f8d358 / 454d9c11 / 45040a7e | S 6, T 1 / S 3, T 2 / S 1, T 1 / S 1, T 3 / T 2 | none | dec 23 01:55; 02:14; 03:04; 03:21 and 05:12; 07:09 |
| U11b image and scripts | 843bdb98 | Dp 8, S 2, T 1, D 1 | none | dec 22 07:31 to 23 04:49 |
| U15 / U18 | d9417b33 / 2f803a76 | S 24, T 2, D 1 / S 6, T 2, D 1 | none | dec 22 18:42; 23 00:01, 02:02 / 04:49, 05:11, 05:35 |
| U14 (U14a) in G38 | via ae9f1e40, a59cd89d | S 14, T 15, D 1 | `tests/test_bounded_everywhere.py`; `docs/reference/{README,generate}` | dec 23 07:09 to 16:16 (U14a four rounds, re-cut 14:26) |
| U14d with U14e | c734c20e, a59cd89d | S 2, T 2, D 1 | **`src/byoo/step/{__init__,step}.py`** (ruled, base record); new `tests/step/test_missing_param_class.py` | dec 23 16:10, 16:18, 16:21 |
| U22 / U24a / U24b | 37411824 / 36942aa4 / baf1f06d | S 2, T 2, D 1 / S 6, T 2, D 1 + `ant_entry/bundle.py`, ANT pyproject / T 1 + `scat_tools/bundle.py`, SCAT pyproject | the SCAT and ANT bundles and pyprojects (ruled) | dec 23 16:13, 16:21 / 16:21 / 16:23, 16:38, 16:47 (U24a: no row of its own, named in 16:13 and 16:21) |
| U27 / U26 / U30 | 1b2b4fa9 / 6be40043 / 20348792 | S 1, T 1, D 1 / S 2, T 1, D 1 / S 3, T 1, D 1 | none | dec 23 16:18, 16:21 / 16:16, 16:47 / 16:27, 16:47 |
| U23 export command | 2c139238 | S 12, T 6, D 2 | `docs/reference` 2 (regenerated) | dec 23 16:38, 16:47 |
| U29 seeds and params | 788aa997 | S 6, T 4, D 1 | `scat_tools/bundle.py`, `ant_entry/bundle.py`; `docs/reference` 3; `tests/step` and `src/byoo/step` arrive from U14d | dec 23 16:27, 16:47 |
| U28 first commands | c3542baf | S 5, T 1, D 1 | `docs/reference` 2; `tests/guide` 1 | dec 23 16:27, 16:58 |
| U25 image serves ANT and SCAT | 572e8d7b, 5b61e72f, reapplied at bbe5bc41 | Dp 5, T 1 | none | dec 23 16:13, 17:10, 17:56, 19:26 (held 17:10 for a classifier denial; the chief engineer approved "test approved" 17:56) |
| U32 LRU caches / U31 NoSuchRecord | ee075ed6 / 891dac8e | S 1, T 1 / S 1, T 1 | U31: **`src/byoo/step/{__init__,step}.py`** (ruled), `ant_entry/operations.py` | dec 23 18:13 / 17:10, 17:15, 18:13 (3) |
| GF1 gate fix | 9777e156, 07041c1a | T 8 | `tests/test_bounded_everywhere.py`, `tests/shown` 2 (recorded test edits) | dec 23 18:25, 19:26 |
| WP8 W-A, W-B1 (gate #4) | 20fb02ce | `tests/release` 6, pyprojects, `LICENSE`/`NOTICE`, `scripts/check_vocabulary.py` +23, `docs/reference` 5, `tests/guide` 1 | WP8's blast radius, not WP6f's table | dec8 22 06:37, 07:19 |
| WP8 W-A2/A3 | 58e6f457 | `tests/release` 2, pyprojects, SCAT `test_dependencies.py`, `uv.lock` | the one SCAT test (accepted dec 23 18:13 (2)) | dec8 22 10:08 to 11:06 |
| WP8 W-A4, W-D, W-B2, W-C1, W-C3 (gate36 and WB2b) | fafa95bb, 7a577fc1, b1f7ca55, 1c335444, e803a405 | `docs/release` 2 each (A4, D), `docs/guide`, `tests/guide`, README, SCAT and ANT packaging | W-C3 edits **`docs/surface/readiness.md`** (WP6f-owned; named in dec 23 16:16 and 16:18 "the readiness fix") | dec8 23 16:12; dec 23 16:13, 16:16, 16:18, 16:58 |

**Never-edited paths** (scope "Blast radius"), checked over `d123fa71..a59cd89d`: `docs/user-testing` and `docs/trade-studies` and `.github`: no diff. `baselines`: one file, the ruled count (dec 17:13). `scripts`: `check_vocabulary.py` (WP8-W-A, gate #4) and a briefs file (record only). `docs/contracts`: 4 files, all WP6b units. `src/byoo`, `packages/scat-tools`, `packages/ant-entry`: above. Tests outside `tests/surface`: TI-1/2/3/3b, U12 (1 new), U14 and GF1 (`test_bounded_everywhere.py`), U14d (1 new), GF1 (`tests/shown`); each has an ACE row or a recorded test edit (dec 23 18:25); none edits an SCAT or ANT test.

## The UC-23 third-case finding (R-15; scope finding 1; ruling dec 21 21:30 (5))

The third case of UC-23, a claim no longer supported while its figures hold, is decidable only where a pairing states its claims as checkable statements. What was built: `staleness.stale` lists orphaned and drifted items and an `unsupported` list, and says whether the pairing states claims (`CLAIMS_STATED` or `NO_CLAIMS`); the product marks stale items as not current. What was found: **neither SCAT nor ANT states claims** (`needs.md` SN-13: "no worked pairing does"), and SCAT and ANT declare no marks at all (SN-8, routed to WP6b-2, dec 23 18:13 (1)). So on the real pairings only orphaning and drift are exercised, and the third case is exercised on the synthetic claim-stating kit only: `test_R15_the_three_cases_are_listed_where_the_pairing_states_its_claims` lists r1 orphaned, r2 drifted, r3 unsupported; `test_R15_where_the_pairing_states_no_claims_the_third_case_is_not_applicable` shows that with no claims the surface reports `NO_CLAIMS` and presents r3 as current, and says so rather than hiding it. The criterion UC-23 stays as it is. UC-23's own text passes a run only when all three are listed ("Fail when any is presented as current or missed"), so for SCAT and ANT the criterion passes on two of its three cases and the third is this finding; the disposition is the ruling of dec 21 21:30 (5), accepted again with SN-13's class at dec 23 18:13 (1). For WP6e to rule on under the finding rule.

## GAPS

The eleven gaps of the acceptance table written from the G37 base (`acceptance-WP6f.md`), each closed or carried:

1. **Surface shard had not passed on the final code** (GAP 1): **closed.** `g38b-verdict.txt`: `s3-surface: 9853 passed ... rc=0`, equal to the 9853 surface ids collected on the same tree; R-3 to R-19, R-21, GE-3, GE-4, GE-8 are checked above on it.
2. **`WP6f-review.md` absent** (GAP 2): **closed** by this document, except the one thing no one can now produce: a before-and-after digest of the read-only references (R-22). The digests exist from today only; the mtimes show nothing changed since before WP6f began. Accept as is, or record the digests now as the baseline for later packages.
3. **Base-diff record** (GAP 3): **closed**, section above, with the ACE's ruling (3).
4. **Needs without an ACE outcome** (GAP 4): **closed** by dec 23 18:13 (1) (GE-6).
5. **`baselines/scat-tools.md` read 5757/5783** (GAP 5): **closed**: it reads 5759/26/5785 at `a59cd89d` (merged with G38) and equals the SCAT count of both gates.
6. **SCAT test edited with no row** (GAP 6): **closed** by dec 23 18:13 (2).
7. **Study `--check` runs** (GAP 7): **closed**, R-20, rc=0 on all six and on the seven others.
8. **The ACE's own final `check.sh --full`** (GAP 8, GE-9): **open**, the ACE's act. Note that G38b was a partial gate by approval; whether the ACE records G38 plus G38b as his run or runs the whole is his.
9. **Installed SCAT hosted and the real-entry image** (GAP 9): **partly closed.** U25 is merged and passed G38b; its D7 test serves ANT and SCAT by name through the TLS proxy and answers describe and whoami for each. Operating the installed SCAT hosted (trial, land, export) has no test; the hosted operation of SCAT and ANT is shown on the kit bundles (`test_worked.py`). The ACE may accept the kit-based runs as GE-3a's reading, or ask for one hosted run of the installed SCAT.
10. **MCP `attributes` content** (GAP 10): **open, carried as observation 4.** `surface.attributes` is offered by the MCP adapter (catalogue equality, `test_R6_tools_list_equals_the_catalogue`) and reached with hostile arguments (`test_echo_bounded.py`), but no test reads its answer through MCP; the CLI reads it for SCAT and ANT installed. Accept as is, or one small test.
11. **Hardening units open on the board** (GAP 11): **closed.** U14b(i) not built (FW-8, dec 23 16:10); U14c is FW-6, future work; U31 and U25 are merged (U31: `test_ant_missing_record_named.py`, 6 tests; U25: D7 test above), U32 merged.

Observations (new; they affect no good-enough item):

1. **Outside the table without a row naming it:** the regenerations of `docs/reference/*` by U14 (2 files), U23 (2), U28 (2), U29 (3), and new test files in `tests/ant` (U12) and `tests/step` (U14d). They are outputs of WP8's generator over the surface's own description (R-6) or new files; no WP6f row names the paths. Accept as is.
2. **Partial gate for the final head:** the domain and locality shards come from G38 on `1981d34d` (no `src`, `packages` or `tests/domain` change between it and `bbe5bc41`); the SCAT counts and the surface and rest shards are from G38b, whose fast stage ran lint, format, lock, contracts, vocabulary and attribution.
3. **Hardening volume of the surface:** about 6150 of the 9853 surface tests come from seven families of bounded-text, echo, lock and hostile-value tests (`test_shared_structure` 3209, `test_operator_probes` 652, `test_faithful_forms` 586, `test_echo_bounded*` 896, `test_surface_bounded` 491, `test_request_value_channels` 163, `test_lock_hardening` 159; many are parametrised). The ACE froze this class on 23 Dec (dec 23 18:13 (4), written for WP6b-1; the same convergence rows govern WP6f). The supervisor should know it is the bulk of the suite's growth.
4. **MCP `attributes` content** (gap 10): see there.
5. **WP8 W-C3 edited a WP6f-owned file** (`docs/surface/readiness.md`): named in dec 23 16:16 and 16:18; no other package edits WP6f's block.

## What the supervisor decides

1. Whether GE-3a is read as the worked instances on the kit bundles plus the installed D7 describe and whoami (gap 9), or needs one hosted run of the installed SCAT.
2. R-22's digest line: accept the mtimes as the evidence that the read-only references did not change under WP6f, or record the digests as the baseline from now on (no before digest exists).
3. The ACE's own `scripts/check.sh --full` at the final merge (GE-9, gap 8): the one open good-enough line.
4. Observations 1 to 5 as one item: accept as is, or pick any to act on.
5. The agentic instance and the UC-23 third case go to WP6e (dropped by ruling above); the chief engineer's M3 PR merge is the acceptance act the scope names.
