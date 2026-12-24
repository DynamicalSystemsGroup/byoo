# WP6b-1: acceptance review

Fresh-context reviewer, independent of the units. Reviewed at `dev` a59cd89d (the G38 merge, with the partial G38b on its final head), worktree branch `WP6b-1-review`, 2026-12-23. Against `work-packages/WP6b-scope-of-work.md`, the WP6b-1 part: goals G2, G6, G7, G8 and G9 (package-1 parts), deliverables D-1 to D-4, D-9, D-10 and D-12, requirements R-1 to R-15, R-22 and R-23, the units A0 to A10, and the Definition of good enough. Approval is recorded in `WP6b-1-decisions.md` (ACE, Tue 22 Dec 02:29, under the mandate). The ACE's rulings that move the scope are in the same file and in `WP6f-decisions.md` (23 Dec 17:13 and 18:13). **WP6b-2 (units B0 to B5; R-16 to R-21; D-5 to D-8 and D-11) is out of scope of this review** and is named only where a WP6b-1 item hands on to it. The base reference of R-2 is `d123fa71`, moved there by the ACE's ruling (3) of `WP6f-decisions.md` 23 Dec 18:13. The tidy edits this review calls for are on branch `WP6b-1-docfix`: the code and document commit 4680f5b2 and an evidence commit on the same branch (work-packages/evidence/), branch head 18a43496 (from dev a59cd89d, not pushed, **not merged yet**; it merges with the final merge). This review does not accept the work and writes no decision: acceptance is the supervisor's.

## Statement for the chief engineer: the hardening volume

The ACE's statement (4), from the 23 Dec 18:13 row of `work-packages/WP6f-decisions.md`, verbatim:

> "WP6b-1's diff to `src/byoo` is about +7,300/-700 lines in 58 files. Most of it is input hardening (A6c, A13, A14, A17, A18): texts bounded, versions made unambiguous, inputs the earlier code accepted kept accepted, and large ontologies kept fast. It came from review findings under rulings on legitimate input and bounded text, and it serves no R-item of WP6b's scope. On 23 Dec the ACE froze it, bounded reviews to each unit's requirements, and moved six units to future work (FW-1 to FW-6, with their branches parked). What remains is tested and kept, because removing it would be a change of its own."

This review measures it (section "R-2 and R-23: the trace"): at a59cd89d, `git diff --stat d123fa71..a59cd89d -- src/byoo` reads 58 files changed, 7,285 insertions, 711 deletions. Every one of the 58 files arrived through a unit's merge or a gate merge; no commit went to `dev` directly. Read at the merges, about 31% of the added lines belong to units with a row in the scope's table of base work, 3% to A11 (N-5, a non-goal pulled in by ruling), and about two thirds to the hardening families the statement names (A6c, A13, A14, A17, A18, with A16) and to A14e and A14f-3. Row 16:05 of `WP6b-1-decisions.md` confirms the PM's finding that the A14, A17 and A18 rows serve no R-item.

## Recommendation

**Recommend acceptance on these conditions.** Counted as follows. Of the 17 WP6b-1 requirements (R-1 to R-15, R-22, R-23), 16 are met and one is partly met (R-22: the digests are a baseline only, there is no earlier digest to compare). R-2, R-23 and D-4 are **met by ruling for the hardening**: the changes outside the scope's R-items are ACE-ruled (rows cited in the trace), not R-items. R-3, R-6 and R-11 are met for their WP6b-1 part; the rest is WP6b-2's by the scope's own split. No requirement is not met. Items that are **met on `WP6b-1-docfix` (18a43496), merged with the final merge**, and counted that way: the glossary block's first part, the stale pointers, ANT's `PROVISIONAL` removal, the `needs.md` outcome rows (D-9, D-12), and the evidence files under `work-packages/evidence/`. The gate is green on a tree whose `src` and `packages` equal a59cd89d: G38's first-run head is inferred as 1981d34d, and the final partial G38b ran on bbe5bc41 (`git diff 1981d34d bbe5bc41 -- src packages/*/src` is empty; dev a59cd89d equals bbe5bc41 plus the merge). Conditions: the supervisor dispositions the three routed needs that WP6b-2 owns (m1, the locality levers, coupling locality: row 18:13 of `WP6f-decisions.md` does not rule on them, so they stay the supervisor's decision, G-1) and R-22's digest comparison (G-2; the ACE accepted the same absence of a before-digest at `WP6f-decisions.md` 23 Dec 20:09, recorded against WP6f's review), and the PM runs the fast check on `WP6b-1-docfix` before it merges (G-3: met by G39, the final sharded `--full` on the merged tree, `work-packages/evidence/g39-verdict.txt`: every shard rc 0, surface 9853 passed, SCAT 5759/26 = baseline 5785). **Dispositions:** the ACE's row of Wed 23 Dec 2026, 20:14 in `WP6b-1-decisions.md`: G-1 accepted as is (WP6b-2 owns m1, the locality levers and coupling locality, by the scope's split: default 9, OD5 (a)); G-2 accepted as is, as for WP6f (20:09); G-3 met by G39. With that row and G39, nothing in WP6b-1's Definition of done is open. The Definition of done ("no open item remains unresolved") is closable once those dispositions are recorded, together with the ACE rows already on dev (18:13 and 20:09 of `WP6f-decisions.md`). Until the acceptance record exists no dependent package starts.

## Commands run

| Check | Result |
|---|---|
| G38 first run (`work-packages/evidence/g38-verdict.txt`, on `WP6b-1-docfix`; gate38's tested head taken as 1981d34d, the last commit before its first log at 18:54, since the gate tree is gone) | fast rc 0; s1-locality 40 passed; s2-domain 3972 passed, 2 skipped; s3b-bounded 1128 passed; s4-rest 22299 passed, 8 skipped; SCAT 5759 passed, 26 skipped, total 5785 equals the baseline; scat-lint rc 0; collect-all and collect-union rc 0, 37294 ids equal. s3-surface: 5 failed, 9837 passed (rows 17:13 to 18:13 and 19:26 of `WP6f-decisions.md`: U25 content lost to a revert-of-merge, four test-side reds) |
| G38b partial re-gate on the final head bbe5bc41 (`work-packages/evidence/g38b-verdict.txt`, on `WP6b-1-docfix`) | fast rc 0; s2b-workercap 163 passed; **s3-surface 9853 passed**; s4-rest 22299 passed, 8 skipped; SCAT 5759 passed, 26 skipped, total 5785 equals the baseline; scat-lint rc 0; coverage: the shards' ids equal the whole tree's (37305 ids). The merge a59cd89d records it |
| Basis of G38b (ACE 19:26): no source change between the two runs | `git diff --stat 1981d34d bbe5bc41 -- src packages/*/src`: empty. 1981d34d to 07041c1a: 4 test files under `tests/surface`; 07041c1a to bbe5bc41: `deploy/` (5 files) and `tests/surface/test_deploy.py`. So the domain, locality and bounded shards of the first run stand for the final head |
| `git diff --stat d123fa71..a59cd89d -- src/byoo` | 58 files, +7,285 -711 |
| `git diff --numstat <m>^1 <m> -- src/byoo` over every first-parent commit of `d123fa71..a59cd89d` (583 commits; a shell loop over `git log --first-parent --reverse d123fa71..a59cd89d`) | 24 commits touch `src/byoo`, all unit merges or gate merges; the union of their files is the 58 files of the net diff (`comm`: no difference) |
| `git diff --stat d123fa71 a59cd89d -- packages/scat-tools/tests baselines` | `baselines/scat-tools.md` (ruling 17:13) and `packages/scat-tools/tests/views/test_dependencies.py` (WP8 W-A2, ruling 18:13 (2)); nothing else |
| `git merge-base --is-ancestor f620afa4 db985879` | yes: the N-11 red test (f620afa4, "red on ba46cbcd") precedes the fix (db985879) |
| `git diff --stat a59cd89d 4680f5b2 -- src` | empty: the docfix commit changes no file of `src/byoo` |
| `uv run --frozen --all-packages python docs/registry/studies/tsb1_scoring.py --check` and `tsb2_scoring.py --check` (run by the docs input, `work-packages/evidence/review-inputs.md` section C, on `WP6b-1-docfix`, tree a59cd89d) | each rc 0: "tsb1-registry-physical-form.md: tables equal the script output"; "tsb2-xp-vocabularies.md: tables equal the script output". The surface and WP2 scorers also ran rc 0 (11 more) |
| On `WP6b-1-docfix` (`review-inputs.md` sections A, B): `check_vocabulary.py`; `docs/contracts/check.py`; ruff on two files; `tests/ant/test_attributes.py` | rc 0 ("173 terms", none forbidden); rc 0, 0 FAIL; clean; 4 passed |
| This reviewer ran no pytest, no docker, no uv; `dsg-ant-private` was not opened | |

## Requirements

| Requirement | Verdict | Evidence | Open items |
|---|---|---|---|
| R-1 Regression oracle | met, with two ACE-ruled exceptions to the empty-diff check (`baselines/scat-tools.md`, 17:13; `views/test_dependencies.py`, 18:13 (2)) | G38 and G38b above: SCAT 5759 passed, 26 skipped, total 5785, equal to `baselines/scat-tools.md` (Passed 5759, Skipped 26, Total 5785), which the ACE moved from 5757/5783 at `WP6f-decisions.md` 17:13 (two files added to SCAT's package, `bundle.py` and `README.md`; commit c59edae0). The check "no SCAT test changed" is not an empty diff: one SCAT test file changed since the base, `views/test_dependencies.py` (WP8 W-A2), accepted at 18:13 (2); its count is unchanged. The other exception is the baseline file itself (17:13) | none; closes AG-2 and AG-4 |
| R-2 Base changes traced | met by ruling for the hardening | the trace table below: every one of 58 files traces to a unit merge and a ruling row. Hardening outside the scope's R-items is named and cited (rows 16:05; 18:13 (4)) | the supervisor decides on the hardening (G-1) |
| R-3 Base abstract (WP6b-1 part) | met | the G38b fast-stage log (kept by the PM, not in the repository): "vocabulary: no SCAT, ANT or agentic word in .../src/byoo (173 terms)"; "imports: none forbidden"; rc 0 | the glossary and agentic word lists and the planted-word probe are WP6b-2 (B1, B2) |
| R-4 N-11 test first | met | `tests/domain/test_conform_copy.py` (8 tests; red f620afa4 precedes fix db985879, survivors killed 73f95c74); fix at `src/byoo/domain/conform.py` (engine handed a copy of the shapes graph); runs in s2-domain (rc 0). The test-first claim rests on the commit message ("red on ba46cbcd") and the ancestry check; **this review ran no two-commit run** | none |
| R-5 Names and versions | met | `tests/assembly/test_versions.py` (14 ids); `src/byoo/assembly/__init__.py:101,186` (`PairingVersion`, `pairing_version`); SCAT `process/instance.py:238`, ANT `domain/__init__.py:154-155`; PC-34, DC-14; `tests/ant` in s2-domain | none |
| R-6 Attribute schema | met (agentic entry accepted is R-17, WP6b-2) | `tests/assembly/test_attributes_check.py` (46 ids; renamed from the scope's `test_attributes.py` by ruling 22 Dec 04:42); `src/byoo/assembly/attributes.py`; RR-80, RR-81, AX-22; SCAT and ANT entries state attributes | none |
| R-7 Written types | met | `tests/assembly/test_written_types.py` (42 ids; RR-82, RR-83, RR-84); `ant_entry/process.py:129` reads `LEDGER_ONLY` from `Effect.PROCESS_RECORD`; SCAT declares `index` (ruling 04:42 (1); `tests/assembly/test_scat_pairing.py:48` tightened) | none |
| R-8 Waiver route | met | `tests/tiers/test_waiver_step.py` (71 ids): `:267` one case per tier and pairing, desk equals step; `:311` the tables equal; `:299` `NOT_WAIVABLE`; `src/byoo/tiers/route.py`; ANT `process.py:250` (`WaiverRule("tier-2", ...)`); `tests/ant/test_waiver_rule.py` (28 ids) | none |
| R-9 SN-19 | met | `tests/step/test_records_port_content.py` (1643 ids, part under `BYOO_FULL=1`, which the gate sets: rows 13:27, 17:21); `docs/records-store.md:424`; WP5d's `tests/records` unchanged in s4-rest (rc 0) | none |
| R-10 Scope values, under OD4 (b) | met | `tests/step/test_scopes.py` (152 ids), `test_scope_shared.py` (197), `test_scope_names.py` (17), `test_scope_probes.py` (91); `src/byoo/step/scopes.py`; SCAT and ANT unchanged; `docs/ant/needs.md` marks N-2 met. Per-scope judging stays OD4 (b)'s recorded gap | none |
| R-11 Locality (base part) | met (glossary part is WP6b-2) | `tests/domain/test_region_checkers.py` (41 ids); `tests/ant/test_locality_ant.py:32,857-858` ("retired by WP6b-A9"); `src/byoo/domain/region.py`; s2-domain rc 0 | levers: only if the glossary measurement shows need (OD5 (a); WP6b-2) |
| R-12 N-1 | met | `docs/contracts/domain-contract.md:56` (DC-10, "How each kind is met"), approved 03:28; `docs/contracts/check.py` in the fast stage of G38b: "ok R-4 ... ok R-17", rc 0 | none |
| R-13 Contract amendments | met | PC-33, AX-22, RR-80, RR-81; PC-34, DC-14; PC-13's fifth effect; RR-82, RR-83, PC-35; RR-84; PC-28, DC-9; PC-29, RR-85, MX-6, MX-9; `docs/records-store.md:424`; later: RR-86 to RR-90 (rows 12:09, 12:17, 18:32, 19:23). Every amendment has its row in the decisions; `check.py` ok. The registry element lapsed (02:57, TS-B1 chose C) | none |
| R-14 TS-B1 form | met | `tsb1-registry-physical-form.md`: alternatives A to F with reuse as is (A), weights and sources, scores with reasons, robustness verdict (line 173), outcomes with triggers, stability with access dates 2026-12-22; `tsb1_scoring.py --check`: rc 0, "tables equal the script output". Decided 22 Dec 02:57 (C) | the file header still reads `Decision: pending` (line 5), the same convention as WP2 |
| R-15 TS-B2 form, licence-clean | met | `tsb2-xp-vocabularies.md`: licences cited, P-Plan excluded (CC BY-NC-SA, lines 40, 62), GSN excluded (line 41), robustness, triggers, access dates; `tsb2_scoring.py --check`: rc 0. Decided 22 Dec 02:58 (X2) | header `Decision: pending` (line 5) |
| R-16 to R-21 | out of scope (WP6b-2) | registries, agentic entry, glossary entry, matrix, evidence mapping, registry versions | |
| R-22 Confidentiality and read-only references | **partly met** | the read: no primer definition and no `dsg-ant-private` content in the tree. `git grep dsg-ant-private` at a59cd89d: in `docs/registry` only `readings.md:9` (the statement that it was not opened); in `packages/*/src` and `src` nothing; in `tests` only the repository's NAME in the deny-lists of `tests/guide/test_guide_links.py` and `test_guide_user.py`; in `work-packages` only the NAME in records; no content. **"Private vaults" and "the literature review": a read-only assertion, not checked** (absence of their content cannot be proven by a search; none was found by name). **"No command run inside the references": a read-only assertion, not checked** (the docs input states it ran none; file times corroborate, below); the one named person of the koi case appears only in the files WP6 copied under `packages/ant-entry/src/ant_entry/cases/`, in no file changed since the base (`work-packages/evidence/review-inputs.md` section D; `git diff --stat d123fa71 a59cd89d -- packages/ant-entry/src/ant_entry/cases/`: empty). Digests taken now from outside, working tree and `.git`: glossary-complex 97 files `9484e825...f4c2`, 29 git files `c3788660...9d95`; `byoo-refs/ant-rdf` 282 files `1b544a60...8d5c`, 665 git files `273ed06f...02d2` (full values and per-file lists were kept by the docs input; section D has the digests) | **no earlier digest exists** (none was recorded at A0 or at approval), so "equal before and after" cannot be shown. Corroboration: the glossary-complex head is the commit A0 read (5216ac9b), no working-tree file is newer than 2026-12-21 09:00, and no file of the ant-rdf clone is newer than its clone time (2026-12-20 07:19). G-2 |
| R-23 Blast radius holds | met by ruling for the hardening | the trace table and the paragraph after it: every path outside the scope's table is under a ruling; 24 modified files outside `tests/surface`: 21 by WP6b units, 3 not WP6b (`tests/ant/test_cases.py`, `tests/ant/test_provenance.py`, `tests/test_check_vocabulary.py`); each of the 21 is under a listed unit (below) | per-edit old and new text is in the units' reports; this review did not re-derive them |

## R-2 and R-23: the trace

One row per unit family. "At merge" is `git diff --numstat <merge>^1 <merge> -- src/byoo`, so later units re-editing the same lines make the rows add up to more (7,934 added) than the net diff (7,285). Rows are `WP6b-1-decisions.md` times (22 or 23 Dec) unless a file is named. **Class** is: *table* (a row of "How this scope sorts the base work"), *defect* (a ruled defect, 09:06 rule), *hardening* (ruled input hardening that serves no R-item: row 16:05, and `WP6f-decisions.md` 18:13 (4)), *recorded* (a base change outcome (ii) recorded by the ACE).

| Unit family | Merge | Files under `src/byoo`, lines at merge | Ruling rows | Class |
|---|---|---|---|---|
| A3 | 44575cc0 | `domain/conform.py` (1; +7 -1) | 02:29 approval; R-4 | table: defect, test first |
| A5, A6, A6b, A9 (gate #4) | 20fb02ce | `assembly/{__init__,attributes (new),domain,pair,tiers}`, `domain/region.py`, `process/{__init__,assembly,ontology}`, `step/{judge,records_port,state,step}`, `tiers/{__init__,route (new),waiver}` (16; +1020 -73) | 02:29, 02:57, 03:28, 04:16, 04:42, 07:40, 08:00 | table: attribute element, name and version, P-1, R2, N-12, name map, waiver amendment, N-15 (R-5 to R-8, R-11) |
| A7 | cc662584 | `process/{attachments,refusal (new)}`, `records/{__init__,kinds}`, `step/{canonical (new),records_port,step}`, `tiers/{route,waiver}` (9; +880 -36) | 05:31, 07:39, 07:48, 08:20, 08:43, 09:06, 10:58, 13:38, 14:41, 15:20, 17:21 | table: SN-19 (R-9); the bounded refusals and the boundary copy are inside it by rulings 07:48, 08:43, 10:58 |
| A6c-1 | b7f59e07 | `assembly/{__init__,pair}`, `process/attachments`, `step/step` (4; +41 -6) | 08:00 (N-b), 18:43, 19:10 | table: N-12 and PC-35 follow-on (R-7) |
| A8 | 2dceddab | `assembly/__init__`, `process/{__init__,assembly,ontology}`, `step/{__init__,records_port,scopes (new),state,step}` (9; +470 -14) | 18:32, 18:43, 19:23 | table: N-2 (R-10); PC-3's status field and RR-90 recorded at 18:32 |
| A8b | 73c23f80 | `step/{scopes,state,step}` (3; +72 -19) | 18:43, 01:03, 01:33, 01:34 | table: N-2, shared values (R-10) |
| A11 | 6bb9ccf0 | `assembly/domain`, `domain/{completeness,loader,registry}` (4; +244 -20) | 09:06 (2), 10:05, 11:10, 12:09, 12:17, 14:29, 15:19 | defect: N-5 was a non-goal; pulled in as a DC-4 contract and code disagreement, not hardening |
| A6c-2a, 2b | 30e49f8a | `bounded.py` (new), `shown.py` (new), `process/refusal.py` (3; +1085 -181) | 13:27, 18:37, 19:51, 20:46, 21:52, 21:53 | hardening |
| A6c-2c | bd3c8d34 | `assembly/{__init__,attributes,domain,names,pair,reason,tiers}` (7; +186 -103) | 18:37, 21:30, 00:52, 01:05, 01:08 | hardening |
| A6c-2d, 2e | 1bd40380 | `coupling/*` (5), `domain/{completeness,conform,guidance,loader,registry}`, `records/*` (8) (18; +485 -215) | 02:56, 03:22, 03:24, 03:40, 04:00, 04:12 | hardening |
| A6c-2f, A16 | 0b65e05d, b096f5f5 | `records/kinds`, `shown`, `step/{canonical,judge,records_port,scopes,state,step}`, `tiers/{route,tierset,waiver}` (11; +169 -74); `step/step` (+46 -6) | 05:02, 05:14, 05:26 (`WP6b-1-decisions.md`); 05:11 (`WP6f-decisions.md`) | hardening; A16 fixes a quadratic scan on legitimate input |
| A6c-2g | 0ace2067 | `process/{admissibility,assembly,attachments,detect,guard,ontology,permission,port,stage,status}` (10; +236 -112) | 06:31 | hardening |
| A6c-3, A6c-4 | 297cc375 | `shown`, `shown_registry (new)`, `assembly/pair`, `records/kinds`, `step/scopes` (5; +265 -39) | 07:09, 12:20, 13:13, 13:24, 14:15 | hardening |
| A6c-3g, A6c-3r | d1429e86, 569426f1 | `__init__` (+6 -3); `records/{kinds,reconcile,serialize}`, `tiers/waiver` (4; +121 -23) | 07:09, 07:37, 08:09 | hardening |
| A13 | b4894490 | `step/{canonical,step}` (2; +197 -30) | 00:52, 01:24, 02:18, 02:47, 03:14, 03:34 | hardening (a shared value copied as a tree hung `act`); a defect fixed in the base |
| A14, A14b | 4d5a9879 | `assembly/{__init__,attributes,domain,kinds (new),names,pair,tiers}`, `coupling/validate`, `process/{admissibility,assembly,kinds (new),permission,refusal,status}`, `step/step` (15; +676 -89) | 01:05, 01:08, 07:04, 07:32, 07:57, 07:59, 08:44, 09:04, 09:23, 09:51 | hardening |
| A14c, A14d | d3ec63a1, a574049c | `assembly/{domain,kinds,pair}`, `coupling/validate`, `process/{assembly,kinds}` (6; +95 -22); `coupling/{facts (new),validate}`, `process/admissibility`, `tiers/tierset` (4; +170 -8) | 07:32, 09:54, 11:38, 12:22 | hardening |
| A14e, A14f-3, U14e, U31 (G38) | a59cd89d | A14e: `assembly/__init__`, `process/{admissibility,attachments,permission,stage,status}`, `step/step`; A14f-3: `domain/{loader,registry}`, `kinds_of (new)`; U14e and U31: `step/{__init__,step}` (11; +676 -102) | A14e 13:58, 15:35, 16:08; A14f-3 15:28, 15:58; `WP6f-decisions.md` 16:18, 16:21 (U14e), 17:15 (U31), 18:13 (3) | hardening; A14e lands for a closed fail-open in the permission checks (16:08). U14e `MissingParam` and U31 `NoSuchRecord` are *recorded*: backward-compatible `ValueError` subclasses, outcome (ii) |
| A17, A17b, A18f | 7de16db2 | `assembly/{attributes,pair,tiers}`, `process/assembly`, `step/state` (5; +245 -135) | 06:31, 14:27, 11:25, 14:08, 14:46 | hardening |
| A18 | 6d73da7b | `step/state` (+62 -1) | 07:22 | hardening |
| A18b, A18d, A18e | 609fe270 | `step/{judge,state,step}` (3; +480 -48), and `packages/byoo-surface/.../layer/memory.py` (WP6f's) | 07:22, 08:09, 08:57, 09:21, 09:58, 10:55, 11:24, 12:40 | hardening |

**Totals at merge.** Table rows (A3, gate #4, A7, A6c-1, A8, A8b): 2,490 added, 31%. A11: 244, 3%. U14e and U31: about 36. Hardening families: 5,164, 65%. A7's 880 lines include boundary and bounded-refusal work that rulings 07:48 to 10:58 put inside SN-19; the split is not made here. The ACE's statement above names A6c, A13, A14, A17, A18; A16, A14e and A14f-3 follow the same rulings.

**R-23, outside `src/byoo`.** (a) Changed existing tests, 24 modified files outside `tests/surface` (21 by WP6b units, 3 not WP6b): `tests/ant/{test_alignment,test_assembly,test_attributes,test_domain_entry,test_locality_ant,test_oracle,test_process_entry}` (A5 04:42 (2); A6b 07:40, 08:00; A9; A11 12:09); `tests/assembly/{test_check3,test_scat_pairing}`, `tests/pairings/{lab_pairing,test_worked_examples}`, `tests/process/{test_assembly_process,test_attachment_reasons,test_pairing_permissions,test_rr23}` (A5 fixtures, A6b, 04:42 (1) and (3), 08:00); `tests/records/test_raw_marker_status.py` (A6c-2e, 03:22); `tests/factors/factors_scratch.py` (A6c-2d, 03:40); `tests/domain/{scat_differential,test_locality,test_real_loader}`, `tests/coupling/capture_findings.py` (TI-1 19:46, TI-2 02:17, TI-3 03:27). The 3 that are not WP6b: `tests/ant/{test_cases,test_provenance}` (WP6-U6b) and `tests/test_check_vocabulary.py` (WP8 W-A delta, WP8-decisions 06:37). (b) Files of WP6f edited by WP6b units, each under a row: `packages/byoo-surface/.../layer/memory.py` (A18b, 07:22 and 08:09) and about 20 files under `tests/surface/` (A6b kits under default 11 and 04:42 (3); A8b 01:03; A18, A18b, A18d, A18e). (c) Outside the scope's region: `packages/ant-entry` `domain/{ant.ttl,rules.ini}`, `cases.py` (A11, 11:10 and 12:09); `packages/scat-tools/src/scat_tools/{pairing,process/instance}.py` (A5, 04:42 (1); no SCAT test or baseline by WP6b). (d) Dependencies: `pyproject.toml` and `uv.lock` changed by WP8 and WP6f rows (WP8-decisions 07:19, 10:41, 11:06; commits 124dd399, 4f9e241b, 3d7c05a8), none by a WP6b unit; `knowledgecomplex` is in no manifest.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 TS-B1 | met | `docs/registry/studies/tsb1-*`, `tsb1_scoring.py --check` rc 0 |
| D-2 TS-B2 and draft mapping | met | `tsb2-xp-vocabularies.md`, `tsb2-mapping.md`, `tsb2_scoring.py --check` rc 0, spike `studies/spikes/tsb2` |
| D-3 Contract amendments and the attribute schema | met | R-12, R-13 |
| D-4 Base changes, each test first | met by ruling for the hardening | R-4 to R-11; red-first commits cited in the rows (A3 f620afa4; A7 5a9411b1 after a0f0dd90 did not collect, row 08:20; A8 and A14 rows). Red-first order was checked by this review for A3 only |
| D-9 SCAT and ANT to the schema | met on dev; the `PROVISIONAL` removal is met on `WP6b-1-docfix` (18a43496), merged with the final merge | commits e9d91c01, 669b7a8b, c8dfa98f, 8bd536d5; R-5 to R-8. ANT's `PROVISIONAL` removed in docfix commit 4680f5b2 (ruling 07:40) |
| D-10 Readings | met | `docs/registry/readings.md` (203 lines, 28 needs R-N1 to R-N28) |
| D-12 Regression evidence and records | met on `WP6b-1-docfix` (18a43496), merged with the final merge; one part is WP6b-2's | `--full` per merge is in each merge message (g19 to g35, G38); the base-diff record and the changed-test list are in this review; needs with outcomes: `docs/ant/needs.md` rows on the docfix commit 4680f5b2, and the surface needs by the ACE's ruling (1) at `WP6f-decisions.md` 18:13; glossary block, first part (registry, entry version, when-and-why attributes, attribute schema) on the docfix commit 4680f5b2; the evidence files (`work-packages/evidence/g38-verdict.txt`, `g38b-verdict.txt`, `review-inputs.md`) on the evidence commit up to 18a43496; **the second part (pairing matrix, evidence mapping) is B5's**. The cut into parts is the docs input's reading (`review-inputs.md` sections A, B) (the scope does not say which terms are which part) |

## Goals, non-goals, dropped items

| Item | Verdict | Evidence |
|---|---|---|
| G2, G6 (package-1 parts), G7 (built items), G8 (study) | met | R-5 to R-15 |
| G1, G3, G4, G5 and the registry side of G6 and G7 | out of scope (WP6b-2) | |
| G9 Behaviour preserved; base changes traced | met (the base-still-across-the-entries half is measured at WP6b-2) | R-1, R-2 |
| NG: base change not traced | met by ruling | trace table; 58 of 58 files under a row |
| NG: pairing vocabulary in `src/byoo` | met | R-3 |
| NG: AC-10 as a base mechanism | met | no governed domain change in the diff; the DC-10 and AC-10 rows are unchanged apart from N-1 |
| NG: P-Plan, GSN; Capture adapter; fourth process entry | met | `tsb2-xp-vocabularies.md:40-41`; none in the diff |
| NG: WP6f's files except default 11 | met by ruling, listed | R-23 (b) |
| NG: writing to the references; private repositories | met on this read, digests partly (R-22) | R-22 |
| NG: new third-party dependencies | met | R-23 (d) |
| NG: N-3, N-5, N-7, N-8; performance work | N-5 pulled in by ruling 09:06 (2) (A11); N-3, N-7, N-8 not built; performance fixes A16, A17, A17b ruled as defects (05:02, 06:31, 14:27) | |
| Dropped by ruling | dropped | FW-1 (A14f-1), FW-2 (A14f-2), FW-3 (A14g), FW-4 (A14h), FW-5 (A18c), FW-6 (U14c, WP6f's): `work-packages/future-work.md`, rows 16:04 and 16:05; A14f's branches are parked and none is in dev (`git merge-base --is-ancestor` fails for WP6b-A14f, A14f1, A14f2). TI-4 was folded into U14a (15:37 and 15:48) |

## Units

| Unit | Verdict | Evidence |
|---|---|---|
| A0, A1, A2 | met | rows 02:57, 02:58; merges 0c66a76d, 3b6ce725, b8f66bf2 |
| A3, A4 | met | R-4; row 03:28, merge c46996de |
| A5, A6, A6b, A7, A8, A8b, A9, A11 | met | the trace table; R-5 to R-11 |
| Added defect and hardening units (A6c-1 to A6c-4, A6c-3g, A6c-3r, A13 to A18f, TI-1 to TI-3b, A14e, A14f-3) | merged, in G38's tree | the trace table; every branch of the family is an ancestor of dev except the dropped A14f, A14f1, A14f2 and the parked `WP6b-A6c-2-wip` and `WP6b-A6c-2a` (the latter merged through `A6c-2b-ii`) |
| A10 review and base reference | this document, with `WP6b-1-docfix` | on acceptance the base reference for WP6b-2 is the head the supervisor accepts: dev a59cd89d, or dev with `WP6b-1-docfix` (18a43496) merged (it changes no file of `src/byoo`). WP6b-2 then holds `git diff <that head>..HEAD -- src/byoo` empty |

## Definition of good enough

| Item | Verdict | Note |
|---|---|---|
| R-1 to R-23 met, checks run, outputs kept | met for the 17 of WP6b-1 except R-22 (partly) | R-16 to R-21 are WP6b-2's |
| TS-B1 and TS-B2 decided by the ACE | met | 22 Dec 02:57 (C), 02:58 (X2) |
| Every OD2 amendment in the contracts and built; none built without a record | met | R-13; every later amendment has its row |
| `git diff <WP6b-1 accepted head>..<WP6b-2 head> -- src/byoo` empty | out of scope (WP6b-2) | the accepted head is set above |
| The nine outcomes recorded | out of scope (WP6b-2) | |
| Each routed need has an outcome | 10 of 13 built or recorded; **3 owned by WP6b-2** | N-11, N-2, N-6, P-1, N-12, N-15, WP5f's R2, the waiver amendment, N-1, SN-19: built, tests above. m1 (default 9, B1), the locality levers (OD5 (a), B2's measurement) and coupling locality (OD5 (a), judged whole, no work) have no outcome yet and cannot before WP6b-2. G-1 |
| The ACE has recorded its own `--full` at each package's final merge | met on G38 and G38b | the merge a59cd89d records the shards; the docfix merge is documents plus three lines of ANT's source and one test, for the PM's fast check |

## How the ten gaps (AG-1 to AG-10) of the earlier acceptance table close

The table `acceptance-WP6b-1.md` was written from the G37 base. Status now, at a59cd89d:

| Gap | Closed by | Status |
|---|---|---|
| AG-1 A10 review missing | this document and `WP6b-1-docfix` | closes on acceptance |
| AG-2 Final gate not passed | G38 (first run) and G38b (final head): every shard rc 0, surface 9853 passed, SCAT 5759/26 | closed |
| AG-3 R-2, R-23 trace | the trace table above | closed; the supervisor weighs the hardening (G-1 below) |
| AG-4 Baseline 5783 against 5785 | `baselines/scat-tools.md` now Passed 5759, Skipped 26, Total 5785 (c59edae0, ruling 17:13); G38 verdict "equals the baseline" | closed |
| AG-5 R-22 digests | taken now; no earlier digest | **partly closed** (G-2 below) |
| AG-6 Stale pointers | docfix 4680f5b2 (branch head 18a43496): `test_attributes.py` pointers and "planned" in `assembly-checks.md`, `traceability.md`, `process-contract.md`, `domain-contract.md`; ANT's `PROVISIONAL` and its test line; `docs/ant/needs.md` rows N-1, N-6, P-1, P-2, N-11, N-12, N-14, N-15 carry their outcomes | met on `WP6b-1-docfix` (18a43496); open until merged (G-3) |
| AG-7 `--check` runs of R-14, R-15 | rc 0, both | closed |
| AG-8 D-12 glossary block | first part on docfix 4680f5b2 (four terms); second part B5's | met on `WP6b-1-docfix` (18a43496) for WP6b-1; open until merged (G-3) |
| AG-9 Three routed needs without outcome | WP6b-2 (B1, B2) by the scope's split | open by design (G-1 below) |
| AG-10 Dependency diff | R-23 (d): WP8 and WP6f rows, none by WP6b | closed |

## GAPS

The review's own gaps are G-n; the earlier acceptance table's are AG-n.

G-1. **The three routed needs with no outcome yet** (m1, the locality levers, coupling locality): the scope puts them in WP6b-2 (default 9; OD5 (a)), so this is not a WP6b-1 defect. The Definition of good enough says each routed need has an outcome; read strictly, WP6b-1 is not complete without a disposition. Smallest close: the supervisor accepts that WP6b-2 owns them, in the acceptance record. **Related, for the supervisor's eye:** the hardening is 65% of the base diff and serves no R-item (above).
G-2. **R-22: no earlier digest.** The digests are taken and are a baseline from now on; the comparison "equal before and after" cannot be done. Smallest close: the supervisor accepts the corroboration (commit hashes and file times above) for WP6b, and WP6b-2's B5 compares against this baseline.
G-3. **The docfix branch (head 18a43496: code commit 4680f5b2 and the evidence commit) was not on dev when this review was written, and no gate had run on it; G39 (final sharded `--full`) ran on it merged, all shards rc 0 (`work-packages/evidence/g39-verdict.txt`).** The evidence commit adds `work-packages/evidence/` (the two verdict files and `review-inputs.md`, trimmed to verdict lines, digests and the UC-23 finding; sections C, C2, A/B, D, E). The code commit changes `packages/ant-entry/src/ant_entry/attributes.py` (3 lines), `tests/ant/test_attributes.py` (the one test file run, 4 passed) and documents. The docs input ran the vocabulary scan, the contracts check and ruff; no shard ran. Smallest close: the PM's fast check on the branch and the ANT test directory, then merge with the acceptance record.
G-4. Observations, none blocking. (a) `work-packages/board.md` rows for A14e, A14f-3, A17, A17b, A18f and A18c still read as before G38 (the PM's file; not edited here). (b) `work-packages/INDEX.md` has no row for WP6b-1 yet (the PM's, at acceptance). (c) The studies' headers say `Decision: pending` though the ACE decided (R-14, R-15). (d) The domain, locality and bounded shards ran on 1981d34d, not on bbe5bc41; no source differs (the table of commands). (e) This review did not re-run the units' mutation probes, nor re-derive the per-edit reasons of the 24 changed tests; both stand on the units' reviews and the decision rows. (f) PC-30 option (b) (a planned action landed by a declared role) is noted for the chief engineer's M3 review and not built (OD3 (a)).

## What the supervisor decides

1. **Accept WP6b-1**, or name what is missing. If accepted, quote it verbatim with the time in `WP6b-1-decisions.md`, and name the head that is the base reference for WP6b-2.
2. **The hardening volume** (the statement at the top): accept it as ruled and kept, or ask for any part removed as a change of its own. The ACE's position is that what remains is tested and kept.
3. **The three needs** (G-1): accept that WP6b-2 owns m1, the levers and coupling locality.
4. **R-22** (G-2): accept the digests as a baseline with the corroboration, or ask for another check.
5. **The docfix branch** (G-3): merge after the PM's fast check. The glossary block's cut (four terms to A10, two to B5) is the docs input's reading and the supervisor may move it.
