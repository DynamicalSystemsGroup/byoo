# WP6b-2 — Review report (fresh-context check; dispositions and recommendation by the ACE)

| | |
|---|---|
| **Scope of work** | `work-packages/WP6b-2-scope-of-work.md`, as amended by the rows of `work-packages/WP6b-2-decisions.md` (24 Dec 13:41, 16:24, 17:53, 18:05, 18:14, 18:46, 19:46, 21:28, 21:44) |
| **Scope approval verified** | Verbal, quoted in `WP6b-2-decisions.md`: "Wed 23 Dec 2026, 20:58 \| Approval (ACE, under the mandate) of the lean scope (573a486f ...)", defaults 1 to 9 and the `docs/guide/agentic.md` amendment. The scope's own Status line still reads DRAFT (G-11) |
| **Work reviewed** | `origin/dev` at `fb11ab2d` (fetched 24 Dec 23:14; WP6b-2's last code merge is gate52, `0539baed`); base reference `a59cd89d` (WP6b-1's accepted head). Units: B1, B2 (gate48 `5dc1b1a0`), B3a/B3b/B3c (gate49 `244e692d`), B4 (gate50 `8eadeab2`), B4b, B5a, B5b (gate51b `d8258828`), B4c (gate52 `0539baed`) |
| **Supervisor (accepts)** | mzargham (the chief engineer) |
| **Acceptance record** | Verbal, quoted with the time in `WP6b-2-decisions.md`, on this review and on the chief engineer's own run of the finish line; he accepts by merging the milestone PR that carries WP6b-2 |

Method: `~/.claude/skills/work-acceptance/SKILL.md` sections 2 to 4 and 6. The checklist, evidence and gap list are a fresh-context checker's (24 Dec, 23:14 to 23:35); the gap dispositions and the recommendation are the ACE's, under the chief engineer's mandate. Every check below was run by the checker, reading the repository with `git show/log/diff/grep` against `origin/dev`, and running tests in a detached worktree of `origin/dev` (`fb11ab2d`) under `/private/tmp/.../scratchpad/rv-wp6b2` (removed afterwards), `BYOO_TEST_WORKERS=2`, 1-minute load 17.9 to 19.9 at start. No gate script and no `scripts/check.sh --full` was run. The two clones were read only by file reads and `git --git-dir=...` from outside.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 | met | `packages/agentic-entry/**` (process.py, bundle.py, vocabulary.py), `docs/agentic/{process,vocabulary,m1}.md` on `origin/dev`; `tests/agentic/` green (below) |
| D-2 | met | `packages/glossary-entry/**`: `published/{ontology,shapes}.ttl` with `SOURCE.md` (commit `5216ac9b7cad...`), `domain/` (declaration, `glossary.ttl`, `rules.ini`), `guides/` (a template and guidance per record type), `worked/lanterns.ttl` + `planted.tsv` (invented); `docs/glossary/alignment.md`; `tests/glossary/` green |
| D-3 | met | `docs/glossary/locality.md`: every rule's locality (17 rules: 5 neighbourhood 1, 3 neighbourhood 2, 9 record), region equals whole 54 of 54, neighbour seeds, the hub, times (synthetic 1,000 records: whole 2.72 s), outcome "no locality lever and no coupling locality is built ... (FW-22)" |
| D-4 | met | `packages/byoo-registry/**` (catalogue.py, pairing.py, descriptors for 3 process, 3 domain, pairings), entry point `agentic-glossary`; `docs/registry/{registry,matrix}.md`; `tests/registry/` green |
| D-5 | met | `tests/use_path/test_use_path.py`, `docs/agentic/use-path.md` (generated), `docs/guide/agentic.md`, `tests/guide/test_guide_agentic.py`, link in `docs/guide/README.md`; tests green (below) |
| D-6 | met (glossary block) / this document | The glossary block: `glossary.yaml` gains five terms (pairing matrix, evidence mapping, name map, sign-off coupling, finish line), additions only (`git diff 38fd7df4^1 38fd7df4 -- glossary.yaml`: `+` lines only). `WP6b-2-review.md` is this document (ACE's 18:46 row: written after B5 by a fresh-context checker) |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 | met | `git diff a59cd89d..origin/dev --stat -- packages/scat-tools/tests baselines`: empty. SCAT at each gate carrying a WP6b-2 unit, against `baselines/scat-tools.md` (Passed 5759, Skipped 26, Total 5785): gate48 "SCAT 5759/26"; gate49/49b "SCAT 5759/26 equal to the baseline"; gate50/50b "SCAT 5759/26 equal to the baseline"; gate51/51b "SCAT 5759 passed, 26 skipped, 5785 equal to the baseline"; gate52 "SCAT 5759 passed, 26 skipped, total 5785 equals the baseline". Linux runs, checked now with `gh run view`: 51673900330 (ci/gate48, a13f6ae3) success; 51689539431 (ci/gate49b, a0287cd5) success; 51704441987 (ci/gate51b, aff74033; also gate50's Linux proof) success, all 8 jobs incl. scat; 51717558976 (ci/gate52, 6f6e007c) success, all 8 jobs. See the gate evidence and G-12 |
| R-2 | met (WP6b-2's own changes) | `git diff a59cd89d..origin/dev --stat -- src/byoo`: 2 files, 10+/3-, not empty. Attributed: `src/byoo/bounded.py` by TQ1-U7 (`79ab778e`, `0ab37e5f`); `src/byoo/step/state.py` by WP8-CI1-M (`12bcd5c8`). No WP6b-2 unit touched `src/byoo` (per-unit `--name-only` lists below). G-15 |
| R-3 | met | `uv run python scripts/check_vocabulary.py`: "vocabulary: no SCAT, ANT or agentic word and no glossary word in .../src/byoo (201 terms)", rc 0; `--imports`: "imports: none forbidden in .../src/byoo", rc 0. The words come from the entries (`scripts/agentic_terms.txt` retired; `tests/test_check_vocabulary.py::test_the_agentic_terms_come_from_the_entry_each_kind_with_its_source`, collisions `test_every_name_the_agentic_entry_declares_is_a_term_or_a_ruled_collision`, planted words `test_a_planted_distinctive_agentic_word_is_caught_anywhere`); that test file was not in the reviewer's allowed run list, so its pass is cited from the gates (fast rc 0, s4-rest green) |
| R-4 | met | `tests/agentic/` in the run below (454 passed, 3 skipped, 0 failed across the five directories). B1's list maps to test names: check 1 (`test_check_1_accepts_the_process`), attributes and citations (`test_every_required_key_is_answered...`, `test_each_citation_names_a_declared_item`, `test_a_copy_missing_a_key_is_refused`), justification (`test_a_change_without_its_justification_is_refused_and_with_it_lands_both`), attestation (`test_the_acceptance_needs_a_person_and_its_attestation`), UC-8 (`test_an_action_lands_from_the_initial_status_with_no_stage_or_status_moved`), vocabulary oracle (R-3), m1 (`tests/agentic/test_agentic_m1.py`) |
| R-5 | met | `docs/agentic/m1.md` read: "Locks differ per action: no" (`revise_entry`, `retire_entry` both refused at `accepted` only); "A set-back status is declared: no"; outcome recorded. `git diff a59cd89d..origin/dev --stat -- packages/scat-tools/src/scat_tools/coupling.py`: empty |
| R-6 | met | `tests/glossary/` in the run below. B2's list (check 2, every published element listed, oracle equality apart from AD-1 to AD-3, code rules cited and refused, localities, collisions) and B3's (templates and guidance, interpretation, worked data with only planted findings, region equals whole, timings) are the files `test_glossary_{domain,alignment,oracle,code_rules,bundle,guides,worked,locality,faceshape}.py`. One skip here is `test_glossary_faceshape.py:191` (the 1,000-record oracle, "BYOO_FULL=1"); it ran in the gates under `BYOO_FULL=1` (G-13) |
| R-7 | met (as amended 24 Dec 16:24) | Every rule states a locality (`rules.ini`; table in `locality.md`); region equals whole 54/54 and on each neighbour seed; times recorded; `locality.md` is compared byte for byte by `test_glossary_locality.py` (green below). Amendment: B3c makes FaceShape a code rule, whole judgement on 1,000 records 2.26 to 2.72 s, under the 10 s clause; no lever and no coupling locality built (FW-22); the hub and reach findings to FW-45 (issue #27, OPEN) and FW-46 (issue #28, OPEN) |
| R-8 | met (with the ACE's named limit) | `tests/registry/` in the run below: six entries at their declared versions, found by name and version, attributes read without operating, a fourth entry as data, resolved by name with no WP6f file naming it, the sign-off coupling (B4 rounds 2 and 3), enforced deciders (B4b: `test_registry_deciders.py`, 5 tests), the list-value bypass closed (B4c: `SINGLE-VALUED`, 5 tests). Named limit per the 18:14 row: `registry.md` "the sign-off names are the accepting person's word, not checked against the attestation" (FW-47, issue #29) (G-14) |
| R-9 | met | `test_the_pairing_assembles_with_its_name_map_and_one_coupling_on_the_pairing` green; `matrix.md`: agentic on glossary "assembled with 1 coupling" (a coupling codified on a pairing other than SCAT's) |
| R-10 | met | `tests/registry/test_matrix.py::test_all_nine_pairings_are_tried_and_the_record_equals_the_output` green; `matrix.md` holds all nine cells (heavy: scat 22 couplings, ant refused 77, glossary 1 coupling; light: scat refused 98, ant assembled, glossary refused 74; agentic: scat refused 56, ant refused 38, glossary 1 coupling); the test reads protocol section 9's list (`test_matrix.py:30`). heavy-glossary's cell is WP6e U1's, as its scope permits |
| R-11 (a) script | met | `uv run pytest -q -rs tests/use_path tests/guide/test_guide_agentic.py`: "8 passed in 57.26s" (use_path 2, guide agentic 6). The test runs `byoo-surface` as a subprocess in `tmp_path` (`test_use_path.py:219`) and decides UC-1a (i, ii, iii), UC-1b (i to vii; the waiver step 10-11, the refusal step 12, kind `decider-not-allowed`), UC-1c (i, iii), UC-1d (i to iv) (`use-path.md`, "What the run decides"); each command under `budgets.seconds(worked.TIME_BOUND_SECONDS)` (default 9). The guide page is played line by line by `test_guide_getting_started.play`; `test_the_page_and_the_record_of_the_finish_line_give_the_same_walk` asserts the page's commands equal the record's |
| R-11 (b) his run | not checkable | Left to the chief engineer, as the test itself names: UC-1c (ii) (a reader names the landing and words for three entries), UC-1d (i) in part (a fresh agent or person reaches the instance from the surface and documents alone), UC-1d (iv) in part (the evaluator's chosen change explained). His acceptance; no record of his run exists in `WP6b-2-decisions.md` yet (G-3) |
| R-12 | not met | **Blast radius:** per-unit `--name-only` (table below): B1, B2 and B4 edited `deploy/Containerfile`, `deploy/Containerfile.dockerignore`, `deploy/README.md`, and B1 rewrote WP6f's `tests/surface/test_deploy.py::test_D7_*`, against default 7 ("No file of `deploy/` or `tests/surface/` is edited") and the non-goals (G-1). B3's gate fix edited `tests/domain/test_worker_cap.py` (G-5). **Clones:** glossary-complex HEAD `5216ac9b7cad...` = the cited commit; 97 tracked blobs, 0 differing from HEAD (`git --git-dir hash-object` per file), 0 untracked; `find ... | xargs shasum \| shasum` = `27432b9b88f9b8e86729901874d3bff425bf241b`. ant-rdf at `/Users/z/Documents/GitHub/ant-rdf`: HEAD `d71b34ea...`, 282 blobs, 0 differing, 3600 untracked cache files none newer than 23 Dec 20:58, `.git` untouched since 15 Sep, digest `ead86dce53666b204a1d32eb19ceff3fc1f6af85`; the project's reference row is `byoo-refs/ant-rdf` (`references.md`), HEAD `d71b34ea...`, 282 blobs, 0 differing, digest `a2e5078c766e2fb39c95002d670eefa0651a86b7`. Contents unchanged, but glossary-complex's `.git/index` was rewritten on 24 Dec at 14:51:49, during B2 (G-2). **Confidentiality:** `git grep -i -E "dsg-ant-private\|vault\|literature review\|zargham\|michael"` over the 97 files WP6b-2 changed: no private content (hits are older `glossary.yaml` senses of "vault", the guide README's audience row, the scat descriptor's "a vault of page...", and `SOURCE.md` quoting the chief engineer's permission to copy the schema); worked data names are invented ("Lantern makers", "(invented)" sources); actors in docs are role names (Chief, Agent) |

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| GE-1 R-1 to R-12 met, outputs kept in `WP6b-2-review.md` | met once G-1 and G-2 are accepted as below; R-11 (b) is the chief engineer's run (G-3) | R-12's two gaps (G-1, G-2) are accepted as is with reasons; the outputs are kept in this document (G-4) |
| GE-2 (a) finish line passes as a test; `docs/guide/agentic.md` on `dev` with its test passing | met | R-11 (a) above |
| GE-2 (b) the chief engineer has run it by hand and says it works for him | not checkable | His act; no record yet (G-3) |
| GE-3 m1, levers and coupling locality have a recorded outcome | met | `docs/agentic/m1.md`; `docs/glossary/locality.md` "no locality lever and no coupling locality is built ... (FW-22)"; FW-45, FW-46 |
| GE-4 every non-goal has its pointer; FW-18 to FW-23 in `future-work.md` | met | `git show origin/dev:work-packages/future-work.md`: rows FW-18 (glossary v2), FW-19 (evidence mapping), FW-20 (other eight pairings), FW-21 (outside-source data), FW-22 (levers), FW-23 (agentic fixture), each citing its WP6b-2 default; the remaining non-goals point to WP7, WP6e U1/U2 and WP8 in the scope itself |

## Base-diff record (base `a59cd89d`, head `origin/dev`)

| Path | Diff | Attributed to | WP6b-2 unit? |
|---|---|---|---|
| `src/byoo/` | `bounded.py` 7 lines; `step/state.py` 6 lines | TQ1-U7 (`79ab778e`, `0ab37e5f`); WP8-CI1-M (`12bcd5c8`) | none |
| `packages/scat-tools/tests`, `baselines` | empty | | |
| `packages/scat-tools/src/scat_tools/coupling.py` | empty | | |
| `packages/scat-tools/` (all) | empty | | |

## Blast radius per unit (`git diff --name-only <merge>^1 <merge>`)

| Unit (merge) | Files | Outside its scope row |
|---|---|---|
| B1 (`0acef80c..d178b1ee`, merged within B2 at `0ab8cc17`) | `packages/agentic-entry/**`, `docs/agentic/{m1,process,vocabulary}.md`, `scripts/check_vocabulary.py`, `tests/test_check_vocabulary.py`, `scripts/agentic_terms.txt` (retired), `tests/agentic/*` (4), `uv.lock` | `deploy/Containerfile`, `deploy/Containerfile.dockerignore`, `deploy/README.md`, `tests/surface/test_deploy.py` (`0cf46ea8`, `d178b1ee`) |
| B2 (`0ab8cc17`, with B1) | `packages/glossary-entry/**`, `docs/glossary/alignment.md`, `tests/glossary/*` (6), the glossary section of `check_vocabulary.py` and its test, `uv.lock` | `deploy/Containerfile`, `deploy/Containerfile.dockerignore` (`b6105bab`) |
| B3a/B3b/B3c (`6e46d3f9`) | `docs/glossary/{alignment,locality}.md`, `packages/glossary-entry/**` (guides, worked, interpretation.py, locality.py, domain/__init__.py 72 lines, rules.ini), `tests/glossary/test_glossary_{faceshape,guides,locality,worked}.py` | none (the domain edit within the 16:24 row and B3c) |
| B3 gate fix (`a0287cd5`, `af8955b6`) | `tests/domain/test_worker_cap.py` | yes (G-5) |
| B4 (`580a472e`) | `packages/byoo-registry/**`, `docs/registry/{matrix,registry}.md`, `tests/registry/{test_matrix,test_registry_catalogue,test_registry_pairing}.py`, `scripts/check_vocabulary.py` + test (5 + 8 lines), `uv.lock` | `deploy/Containerfile`, `deploy/Containerfile.dockerignore` (in red commit `94dffd83`) |
| B4b (`194fcd4d`) | `docs/registry/registry.md`, `packages/byoo-registry/src/byoo_registry/pairing.py`, `tests/registry/test_registry_deciders.py` | none |
| B5a + B5b (`38fd7df4`) | `docs/agentic/use-path.md`, `docs/guide/{README,agentic}.md`, `glossary.yaml`, `tests/guide/test_guide_agentic.py`, `tests/use_path/test_use_path.py` | `tests/glossary/test_glossary_faceshape.py` (16 lines, `4010185d`: bounds through budgets) (G-6) |
| B4c (`d8258828..6dece592`) | `docs/registry/registry.md`, `packages/byoo-registry/.../pairing.py`, `packages/glossary-entry/.../domain/__init__.py`, `tests/glossary/test_glossary_code_rules.py`, `tests/registry/test_registry_pairing.py` | none (the 21:28 row's sweep of the glossary operations) |
| G51-fix (`aff74033`; not a WP6b-2 unit) | `docs/contracts/traceability.md` (1 line, caused by B5a's `name map`), `scripts/shards.py`, `tests/test_ci_shards.py` | touches the `docs/contracts/` non-goal (G-7) |

Union of WP6b-2's files: 97. Outside every unit's file set: `deploy/Containerfile`, `deploy/Containerfile.dockerignore`, `deploy/README.md`, `tests/surface/test_deploy.py`, `tests/domain/test_worker_cap.py`.

## Gate evidence

| Gate (merge) | WP6b-2 units | macOS verdict (from the merge body) | SCAT | Linux run (checked now) |
|---|---|---|---|---|
| gate48 (`5dc1b1a0`) | B1, B2 | fast rc 0; s4 22,681 passed, 9 skipped; other shards from gate47 | 5759/26 | 51673900330 ci/gate48 `a13f6ae3`: success |
| gate49/49b (`244e692d`) | B3a, B3b, B3c | s2 1 red (worker cap), fixed by `af8955b6`; partial re-gate (ACE 19:00) | 5759/26 | 51689539431 ci/gate49b `a0287cd5`: success ("37,824 passed, 12 skipped") |
| gate50/50b (`8eadeab2`) | B4 | s3 7 red (TQ1-U6a's), fixed forward; re-gate s3, s3b (ACE 19:45) | 5759/26 | proof by 51704441987 (superset tree, ACE 20:25) |
| gate51/51b (`d8258828`) | B4b, B5a, B5b | fast, s4, coverage red from two merge seams, fixed by G51-fix; partial re-gate (ACE) | 5759/26/5785 | 51704441987 ci/gate51b `aff74033`: success, 8 jobs |
| gate52 (`0539baed`) | B4c | every rc 0 on `6f6e007c`; coverage 38,045 ids | 5759/26/5785 | 51717558976 ci/gate52 `6f6e007c`: success, 8 jobs |

Dev's own CI: run 51722116890 on `0539baed` was in progress at review time; the last completed dev run is 51714866789 on `6c97d02d` (contains gate51b): success. `git diff 6f6e007c 0539baed` holds five `work-packages/briefs/*` files only.

## Tests run by the reviewer (worktree at `fb11ab2d`)

- `uv run pytest -q tests/agentic tests/glossary tests/registry tests/use_path tests/guide`: "454 passed, 3 skipped in 197.68s (0:03:17)", rc 0. Skips: `test_glossary_faceshape.py:191` (BYOO_FULL), two guide skips by environment (`test_guide_getting_started.py:389`, `test_guide_operator.py:411/484`).
- `uv run pytest -q -rs tests/use_path tests/guide/test_guide_agentic.py`: "8 passed in 57.26s".
- `uv run python scripts/check_vocabulary.py` and `--imports`: rc 0 (quoted under R-3).

## Outside the scope

- **Out-of-scope changes:** `deploy/Containerfile`, `deploy/Containerfile.dockerignore`, `deploy/README.md` (B1, B2, B4); `tests/surface/test_deploy.py` (B1); `tests/domain/test_worker_cap.py` (B3's gate fix); `tests/glossary/test_glossary_faceshape.py` by B5a (WP6b-2's own file, outside B5's row).
- **Non-goals touched:** "the hosted form of this pairing (the images and `deploy/` listing the two new entries; WP6f's files, default 7)" and "any change to ... WP6f's files": the image now syncs `byoo-agentic`, `byoo-glossary` and `byoo-registry` by name, and WP6f's D7 test now derives the entry set from the workspace instead of pinning `{byoo-ant, scat-tools}` (G-1). "Any change to `docs/contracts/`": one line, by G51-fix, a gate fix that is not a WP6b-2 unit (G-7). "Any command inside the clones": not checkable; index write evidence (G-2). Not touched: glossary v2, the evidence mapping (a glossary term only), the other eight pairings' maps (heavy-glossary is WP6e U1's; B4c's reusable `Checkpoint` was ordered by the 21:28 row), outside-source data, levers, the agentic fixture in `tests/mechanics/shapes/test_shapes.py`, Capture/Undertext, the author's guide, `src/byoo/`, SCAT's tests, `docs/user-testing/`, `dsg-ant-private`.

## Observations (not counted as failures)

- (a) B5b's agreement test compares commands only. Lines 125 and 201 of `docs/guide/agentic.md` are prose ("Every record starts as a `draft`, except the one canonical definition ... `accepted`"; "The gap on mantle is gone from the findings the landing reports"). `play` checks only `sh` and `text` blocks (`test_guide_getting_started.py` `parse` and `matches`), so no guide test asserts them. Their substance is pinned elsewhere: the finish line asserts the trial's findings are the planted ones minus the filled gap and that only wick's gap stays, waived (`test_use_path.py` lines 433-451), and `test_registry_pairing.py` reads the seed's draft faces. No requirement is broken.
- (b) B5a's subprocess timeout of 120 s (`test_use_path.py:219`) is a guard against hangs. Each command is also held to `budgets.seconds(10)`, which the calibration factor raises to 40 s at most, so the 10 s bound still decides. No requirement is broken.
- (c) The hub and reach findings went to FW-45 (issue #27) and FW-46 (issue #28), both OPEN, per the 16:24 row. They are correct but not local, and with the fast whole judgement they do not block R-7.
- (d) The scope's Status line still reads "DRAFT for the ACE's approval" although its Approval record row and the decisions file record the approval. A stale record, not a requirement.
- R-1's method is "the PM's gate at each merge". Three of the five gates were partial re-gates that the ACE accepted. Dev's own Linux CI on `0539baed` had not finished during the review (G-12).

## Gap list

1. **G-1 (R-12 not met; non-goal and default 7 touched).** B1 (`0cf46ea8`, `d178b1ee`), B2 (`b6105bab`) and B4 (`94dffd83`) edited `deploy/Containerfile`, `deploy/Containerfile.dockerignore` and `deploy/README.md`. B1 also rewrote WP6f's `tests/surface/test_deploy.py::test_D7_...`, turning the pinned pair into a set derived from the workspace's entry declarations. The cause: WP6f's D7 test pinned the entry packages, so any new entry package turned it red. `WP6b-2-decisions.md` holds no ruling on this; the gate48 merge body notes it.
2. **G-2 (R-12, clones: "no command was run inside them" not checkable).** The contents are unchanged: HEADs match the cited commits, and 0 tracked files differ. But glossary-complex's `.git/index` and `.git` were rewritten on 24 Dec at 14:51:49, between B2's commits `03926078` (14:50:12) and `1855d3ba` (14:52:38, which writes `SOURCE.md` citing the commit). That pattern matches an index-refreshing git command (status or diff) run against the clone. `byoo-refs/ant-rdf/.git` (the directory only, not the index) also changed, at 24 Dec 18:19:40, during WP8-CI1-W's check-refs work, which is not a WP6b-2 unit. The brief names `/Users/z/Documents/GitHub/ant-rdf`, while `references.md` names `byoo-refs/ant-rdf`. Both were checked.
3. **G-3 (R-11 (b), GE-2 (b) not checkable).** The chief engineer's own run is still to come: UC-1c (ii), UC-1d (i) in part and UC-1d (iv) in part. It is his acceptance.
4. **G-4 (GE-1 not met).** GE-1 follows from G-1 to G-3. This review is not yet on `dev` as `WP6b-2-review.md`. Per the 18:46 row it lands with the FW rows that rank its observations, or with the pending line removed from `test_future_work_record_rows.py`.
5. **G-5 (out of scope).** B3's gate49 fix `af8955b6` edited `tests/domain/test_worker_cap.py`, which is outside B3's file set. The gate49 merge body records it.
6. **G-6 (out of scope, minor).** B5a's `4010185d` edited B3's `tests/glossary/test_glossary_faceshape.py` (BOUND and LIMIT through the shared budgets), which is outside B5's row. It is a WP6b-2 file.
7. **G-7 (non-goal `docs/contracts/` touched, not by a WP6b-2 unit).** G51-fix `3c9b8c0a` removed "name map" from the proposed additions in `docs/contracts/traceability.md`, because B5a had adopted the term into `glossary.yaml`.
8. **G-8 (observation a).** The guide's prose lines 125 and 201 are not asserted by any guide test. Their substance is pinned by the finish line and the registry tests.
9. **G-9 (observation b).** The 120 s subprocess timeout is only a hang guard. The calibrated 10 s budget still decides.
10. **G-10 (observation c).** The hub (FW-45, #27) and the reach (FW-46, #28) are sent to future work.
11. **G-11 (observation d).** The scope's Status line still reads DRAFT.
12. **G-12 (observation).** R-1 rests on partial macOS re-gates (gate49b, gate50b, gate51b) that the ACE accepted. Dev's CI on `0539baed` was in progress, and the last completed dev run (`6c97d02d`) is green.
13. **G-13 (observation).** The 1,000-record FaceShape oracle (`test_glossary_faceshape.py:191`) skips without `BYOO_FULL=1` and was not run here. It ran in the gates.
14. **G-14 (observation).** R-8 holds a named limit, per the 18:14 row: sign-off names are the person's word, not checked against the attestation (FW-47, #29).
15. **G-15 (observation).** R-2's literal command is not empty, because of TQ1-U7 and WP8-CI1-M. WP6b-2's own changes to `src/byoo` are empty.

## Gap dispositions (the ACE, under the mandate, Thu 24 Dec 2026; recorded in `WP6b-2-decisions.md`)

| Gap | Disposition | Reason or follow-up |
|---|---|---|
| G-1 `deploy/` and WP6f's D7 test edited by B1, B2, B4 | **accept as is** | Forced, not chosen. The image builds the workspace with `uv sync --frozen`, so a new workspace package missing from the build context or the sync line breaks every image build and turned WP6f's D7 test red at gate46. The ACE ruled the remedy at 24 Dec 16:05 (`briefs/ace-orders.md`: "D7's pin is derived, not literal", the expected set read from the declared `byoo_surface.entries`, so a later entry needs only its Containerfile line). The ruling was never copied into `WP6b-2-decisions.md`; it is entered there now. Default 7's intent (WP6b-2 does not build the hosted form) holds: listing the entries for the hosted runs is WP6e U2k2's |
| G-2 glossary-complex's `.git/index` rewritten during B2 | **accept as is**, recorded as a breach of the read-only rule | The clone's HEAD and all 97 tracked files equal the cited commit; nothing in the clone changed but git's own index cache, which an index-refreshing command (status or diff) writes. It breaks the standing rule that the clones are read only by file reads or `git --git-dir ... show`, and it can't be undone; no content was affected. The chief engineer is told. The rule stands, and reviewer and writer briefs keep it |
| G-3 the chief engineer's own run of the finish line | **his act, before acceptance** | `docs/agentic/use-path.md` (or `docs/guide/agentic.md`) in an empty folder; it decides UC-1c (ii) and the rest of UC-1d (i) and (iv) |
| G-4 this review on `dev` | **done by this change** | The pending line for this file leaves `docs/recommended-future-work.md` in the same commit; no observation stays open, so no ranked row is added |
| G-5 B3's gate fix edited `tests/domain/test_worker_cap.py` | **accept as is** | A gate fix: B3's new fan-out sites had to be registered with the worker cap (gate49's one red), with the ACE's partial re-gate (24 Dec 19:00) |
| G-6 B5a edited B3's `test_glossary_faceshape.py` | **accept as is** | A WP6b-2 file; the edit routes its time bounds through the shared budgets (TQ1-U6a's rule) |
| G-7 G51-fix removed one line of `docs/contracts/traceability.md` | **accept as is** | Not a WP6b-2 unit; the contracts check (R-11) refused a term listed as proposed after B5a adopted it into `glossary.yaml`, so the one row left the proposed list |
| G-8 to G-15 (observations) | **accept as is**, as one item; **G-11 fixed** in this change | G-8: the prose's substance is pinned by the finish line and the registry tests. G-9: a hang guard only. G-10: FW-45 and FW-46 are open issues #27 and #28. G-11: the scope's Status line now reads approved. G-12: resolved, since gate52 was a full macOS gate (every shard rc 0) on the tree holding every WP6b-2 unit, and ci/gate52 (51717558976) is green on all 8 jobs. G-13: it runs in every gate. G-14: the named limit stays, FW-47 (#29). G-15: WP6b-2's own diff of `src/byoo` is empty |

## Recommendation

**Recommend acceptance, with the listed gaps noted**, once the chief engineer's own run of the finish line works for him (G-3). Every requirement is met by its own check or accepted with a stated reason: the finish line passes as a test through the real command line, the guide page plays line by line, SCAT holds its baseline at every gate, and `src/byoo` is untouched by WP6b-2. The two R-12 gaps change no content: one is a ruled consequence of adding entry packages to an image built from the workspace, the other an index cache written in a read-only clone. One defect (the list-value bypass of the sign-off coupling) was found after B4 merged and was fixed in B4c with tests that fail without it.

**The acceptance act:** he runs `docs/guide/agentic.md` in an empty folder, says it works for him (quoted in `WP6b-2-decisions.md`), and merges the milestone PR that carries WP6b-2. That PR follows M3 (PR #15), which does not carry WP6b-2's later units.

Acceptance is the supervisor's act, recorded as named above. This report does not accept the work.

## Addendum (Fri 25 Dec 2026, 03:44, ACE)

After this review, two defect units changed WP6b-2's delivered state; both are on `dev` in gate55b (2de87bcf):

- **DEF-FINISH:** the finish line (`tests/use_path/test_use_path.py::test_the_finish_line`) failed once on Linux CI. Times are recorded to the second, and two same-kind changes within one second each picked up both sets of records. The test now pairs records by the product's own positional rule; the expected words are unchanged.
- **DEF-WHY:** the cause above showed that a reader of the "why" answer had no key to pair process records with entries. Each process record now carries `entry`, its position in the entries, and the tool description and `docs/reference/generic.md` name it. The change is additive: no stored, ledger or export file changes (`WP6b-2-decisions.md`, 03:43).

Neither changes the checklist's verdicts or the recommendation. G-3, his run of the finish line, still decides it.
