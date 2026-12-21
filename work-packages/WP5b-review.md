# WP5b: review report

| | |
|---|---|
| **Scope of work** | `work-packages/WP5b-scope-of-work.md` |
| **Scope approval verified** | Recorded in `work-packages/WP5b-decisions.md`: "Scope approval (ACE, under the mandate)", Sun 20 Dec 2026, 10:41, with OD1 (declared in WP5b, built in part (c)) and OD2 (the draft's bar stands: every rule classified as a plain shape or not, with evidence). Scopes approved on `dev` in commit `1a4eecc1`. No PR exists for the approval; the mandate is `work-packages/driver-log.md` and `MISSION-decisions.md`. |
| **Work reviewed** | `dev` at `5b93c2b3` (units U0 to U6 merged), against the pre-package base `6b334922` (the parent of the WP5b-U0 merge `34518ce8`). The base already holds WP5a-U1. Everything between the two also holds merged WP5a-U2 to U4 and WP2b work; the ownership of each file is shown in the R-15 table. |
| **Supervisor (accepts)** | mzargham, by merging the milestone PR. The ACE holds the gate on its own independent verification (scope, "Acceptance record"). |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP5b-decisions.md`. This report does not accept the work. |
| **Reviewer's method** | Every command below was run in the worktree `byoo-wt/WP5b-U7` (branch `WP5b-U7`, whose tree equals `dev` at `5b93c2b3` apart from this file). Output is trimmed. Nothing was repaired while reviewing. |

## Verdict table

| Item | Verdict | One line |
|---|---|---|
| R-1 | MET | no pairing word in `src/byoo/domain/`; the test's check is a fixed word list (see R-1) |
| R-2 | MET | loader answers SCAT's TBox and a fixture that shares no name |
| R-3 | MET | `test_tbox.py`, `test_r7_tbox_equality.py` unchanged and green; snapshot test green |
| R-4 | MET | 31 ids both sides; derived `SEVERITY` equals the old table |
| R-5 | MET | the eleven by-status rules declared; no status literal in the base |
| R-6 | MET | `ctx.py` has no diff; the done tests pass unchanged |
| R-7 | MET | 23 of 31 shapes proven equal to the functions; 8 not plain, each with its reason |
| R-8 | MET | one module names the engine; pinned `0.40.2` in the lock; `uv lock --check` rc 0 |
| R-9 | MET | a second rule set with different tiers reports differently; no base file edited |
| R-10 | MET | 19 malformed cases refused with the reason |
| R-11 | PARTLY | the store and 4 guidance pieces (517 bytes) are in; no template is held; stage guides stay in SCAT |
| R-12 | MET | every prompt rebuilt byte for byte from the two artifacts |
| R-13 | MET | 66 reader places listed, 20 regression tests, script agrees |
| R-14 | MET | no storage import in the base; no change to `vault.py`, `rdf.py`, `export.py` |
| R-15 | MET | no WP5a-owned file edited by WP5b; shared-file hunks listed below |
| R-16 | PARTLY | `check.sh --full` rc 0 at 5746 passed, 26 skipped (not 5741); CI on `dev` is red since WP5a-U2 |
| R-17 | MET | `test_domain_rules_docs.py` 9 passed; a seeded mismatch fails the script |
| R-18 | MET | the list is in the "R-18" section below; nothing built silently |
| D-1 | MET | `docs/domain-rules.md`, `docs/domain-rules.py` |
| D-2 | MET | `src/byoo/domain/loader.py`; `scat_tools.tbox` is a facade |
| D-3 | MET | `src/byoo/domain/registry.py`; declarations in `checks/rules.ini` (not under `ontology/`, see deviations) |
| D-4 | MET | `src/byoo/domain/conform.py`, `ontology/rules.shacl`, differential test, TS-1 trigger stated |
| D-5 | PARTLY | guidance: four pieces; templates: none moved; role voice separated in `prompts.py` |
| D-6 | MET | "Status readers" section of `docs/domain-rules.md` and `tests/domain/test_status_readers.py` |
| D-7 | MET | this file: both `check.sh` runs, the changed-test list, the differential evidence |
| D-8 | MET | `WP5b-decisions.md` (4 rows) and this file |
| Good enough | PARTLY | the same two gaps (D-5 templates; R-16 baseline counts and CI), see below |

## Requirements

### R-1: no vocabulary of a pairing in the base

Check: `uv run pytest tests/domain/test_no_vocabulary.py`, and a seeded SCAT term in a scratch copy.

```
tests/domain/test_no_vocabulary.py   3 passed in 0.01s
scratch copy of the tree, `# narrative` appended to src/byoo/domain/loader.py:
FAILED tests/domain/test_no_vocabulary.py::test_no_pairing_vocabulary   1 failed, 2 passed
```

The test greps a fixed list of ten lower-case words (`scat`, `narrative`, `ethnograph`, `claim`, `vault`, `codebook`, `coder`, `interview`, `ant-rdf`, `ant_rdf`). The scope names a test that "extracts SCAT's terms from the instance data". It does not. I ran that extraction myself (page types, field keys, edge types, statuses and rule ids from `scat_tools.tbox.TBOX` and `SEVERITY`: 90 terms) over `src/byoo/domain/*.py`, whole words only:

```
'holds' conform.py:11, guidance.py:3, loader.py:7,32, registry.py:14,291    (the English verb)
'status' registry.py, conform.py:76, loader.py:10                           (an attribute of a rule: status form)
'type' 'kind' 'description' 'node'                                          (generic words; 'node' is the loader's RDF node variable)
```

No record type, edge type, rule id, status value (`stub`, `draft`, `done`) or stage name of SCAT appears. Words that are also SCAT field keys appear in their generic sense. The R-5 test below covers status literals.

MET. Observation: the check is weaker than the scope's wording; the mission R-1 script of WP5a replaces it when it lands (WP5a is not part of this review).

### R-2: the loader, over SCAT and a second ontology

Check: `uv run pytest tests/domain/test_loader.py`.

```
tests/domain/test_loader.py   9 passed in 0.17s
```

The tests include `test_record_types_and_their_text`, `test_fields_required_or_optional_and_kind`, `test_value_sets_keep_their_order`, `test_references`, `test_edge_types` over `tests/domain/data/shelf.ttl` (a fixture sharing no name with SCAT), and `test_same_questions_of_the_larger_ontology` over SCAT's TBox. MET.

### R-3: SCAT sees the same TBox

Check: SCAT's `test_tbox.py` and `test_r7_tbox_equality.py` unchanged; the new snapshot test.

```
git diff --stat 6b334922..HEAD -- packages/scat-tools/tests/test_tbox.py packages/scat-tools/tests/test_r7_tbox_equality.py   (no output: unchanged)
packages/scat-tools: pytest tests/test_tbox.py tests/test_r7_tbox_equality.py   22 passed in 1.38s
tests/domain/test_tbox_unchanged.py   2 passed   (every public name and value against tests/domain/data/tbox_ae1ba7d.json, taken at the pinned ae1ba7d TTL)
```

MET. The status members (`statuses`, `NO_STATUS_TYPES`, `carries_status`) now come through WP5a's seam, inside the snapshot comparison.

### R-4: the registry declares the 31 rules

Check: `uv run pytest tests/domain/test_registry.py`; SCAT's `tests/checks/`.

```
tests/domain/test_registry.py   10 passed in 0.45s
   test_the_present_table_is_31_rules, test_derived_severity_equals_the_present_table,
   test_the_registry_ids_equal_the_ids_of_the_registered_rule_functions, test_severity_is_not_a_literal_in_the_code
packages/scat-tools: pytest tests/checks   553 passed in 6.37s
```

`checks/problem.py` now builds `SEVERITY` with `REGISTRY.tier_table(BY_STATUS)`; the 31-entry literal is gone. MET.

### R-5: which rules follow status, as data

```
tests/domain/test_registry.py::test_by_status_list, ::test_status_is_declared_as_an_opaque_string   (in the 10 passed above)
tests/domain/test_no_status_literal.py   3 passed
scratch copy, `X = "draft"` appended to src/byoo/domain/registry.py:   1 failed, 2 passed
docs/domain-rules.py:   severity: error 16, warning 4, by status 11;  status behaviour: none 19, threshold 10, ladder 1, done-only 1
```

Eleven by-status rules plus the done-only rule (SCAT-NOEDGES). MET.

### R-6: status methods unchanged, no hypothetical-status evaluation built

```
git diff --stat 6b334922..HEAD -- packages/scat-tools/src/scat_tools/checks/ctx.py     (no output: byte-identical)
packages/scat-tools: pytest tests/checks/test_done_check.py tests/ops/test_ops_done.py   20 passed in 0.29s
```

MET.

### R-7: a route to the engine for each rule; the TS-1 trigger with the real count

Check: `uv run pytest tests/domain/test_differential.py`; `uv run python docs/domain-rules.py`; the reasons in `docs/domain-rules.md`.

```
tests/domain/test_differential.py   26 passed in 66.03s   (23 per-rule tests, plus the corpus, shapes-only-registry and seeded-defect tests)
uv run --frozen docs/domain-rules.py   rc 0
  rule ids: 31 (registered functions: 27)
  plain shape: 23 (SHACL Core 18, SHACL-SPARQL 5)
  not plain: 8 (written form 5, configuration or environment 2, registered function 1)
  not on the engine: SCAT-CAP-CONFIG, SCAT-FM-PARSE, SCAT-FM-SHAPE, SCAT-NARRATIVE-PARTS, SCAT-OLD-SHAPE, SCAT-STATEMENT, SCAT-TABLE-HEADER, SCAT-TABLE-ROW
  TS-1 trigger (all but at most two plain): not met (8 not plain)
```

The differential evidence is set out under "D-7: the differential test" below. MET.

### R-8: the engine as a declared dependency, called in one module

```
grep -rln "pyshacl" src/byoo                  src/byoo/domain/conform.py          (one module; the import is inside the function at conform.py:95)
pyproject.toml                                "pyshacl==0.40.2"
uv.lock                                       name = "pyshacl" / version = "0.40.2"
uv lock --check                               Resolved 76 packages in 6ms, rc 0
tests/domain/test_adapter_isolated.py         5 passed in 0.34s
```

MET.

### R-9: a pairing's rule is data

```
tests/domain/test_second_rules.py   6 passed in 0.20s
   test_a_different_rule_set_with_different_tiers_changes_the_report, test_running_other_rules_edits_no_file_of_the_base
```

MET.

### R-10: malformed declarations refused

```
tests/domain/test_malformed.py   19 passed in 0.18s
```

One case each for an undeclared type, an undeclared field, a kind outside DC-10 with no recorded exception, no tier, no sense, an unknown key, an unknown status form, and others; `test_all_reasons_are_reported_together` checks the message carries each reason. MET.

### R-11: templates and guidance held as opaque content

```
tests/domain/test_guidance.py   6 passed in 0.14s   (content back byte for byte; not interpreted; missing content refused with the place)
packages/scat-tools: pytest tests/guides/test_guides.py tests/test_read_templates.py tests/guides/test_stage_schema.py
  tests/guides/test_wp55_starts_from.py tests/mcp_server/test_mcp_actants.py   122 passed, 40 warnings in 9.73s
git diff --stat 6b334922..HEAD -- packages/scat-tools/tests/guides packages/scat-tools/tests/test_read_templates.py   (no output: unchanged)
```

PARTLY. The store (`byoo.domain.guidance.Guidance`, kinds `template` and `guidance`) delivers what it is handed byte for byte, and SCAT's guide and template tests pass unchanged. What is held is four guidance pieces of 517 bytes in all (`packages/scat-tools/src/scat_tools/guides/domain/*.piece`). No template is held by the base. The stage guides `guides/*.md` and the stub skeleton stay in SCAT (R-18).

### R-12: the role voice is separate; emitted text unchanged

```
tests/domain/test_prompt_split.py   12 passed in 0.14s
   every prompt (RULES, CODE_A_NARRATIVE, DRAFT_A_NODE_PAGE, FILL_IN_NODE_PAGES and the rest) rebuilt from the two artifacts equals tests/domain/baseline/prompts.json
   test_the_guidance_artifact_holds_no_role_voice, test_the_voice_artifact_holds_no_record_type_guidance
the SCAT tests named in R-12 (test_stage_schema, test_wp55_starts_from, test_mcp_actants)   in the 122 passed above, unchanged
```

The baseline was captured from `dev` before the split (the commit is recorded in the file). The "no role voice" check is a word list (`you`, `never`, `must`, `stage`, `done`, `stub`, `draft`, `status`, `rules`, and others) over the four pieces. MET.

### R-13: every status reader listed against a coupling element, with a regression test

```
tests/domain/test_status_readers.py   20 passed in 0.88s
docs/domain-rules.py (status readers part):
  domain files scanned: 36, with a hit: 25
  token hits: 206 (at listed reader places 90, other 116)
  reader places listed: 66
  by form: F1 19, F2 3, F3 1, F4 4, F5 12, F6 2, F7 1, F8 2, F9 7, F10 6, F11 5, F12 4
```

The five fields required from `stub` and the one from `done` (`description`), the by-status grading, the done-only rule and the as-done substitution each have a test (`test_five_fields_required_from_the_least_status_are_degenerate`, `test_one_field_is_required_from_above_the_least_status`, `test_by_status_grading`, `test_noedges_applies_only_from_done`, `test_as_done_substitution`). MET. Residual coupling: see "Open flags".

### R-14: no storage in the base

```
tests/domain/test_no_storage.py   3 passed in 0.02s
scratch copy, `import scat_tools.vault` appended to src/byoo/domain/loader.py:   1 failed, 2 passed
git diff --stat 6b334922..HEAD -- packages/scat-tools/src/scat_tools/{vault,rdf,export}.py spikes/wp2b/convert.py   (no output)
```

MET.

### R-15: the blast radius

Check: `git diff --name-only 6b334922..HEAD` (81 paths), each assigned by the units that touched it (`git log --name-only` by commit prefix). `dev...HEAD` is empty for the code, so the base is the pre-package commit.

**WP5b files (all within the scope's "WP5b owns" table):**
`src/byoo/domain/{__init__,conform,guidance,loader,registry}.py`; `tests/domain/**` (24 files incl. data); `docs/domain-rules.{md,py}`; `packages/scat-tools/ontology/rules.shacl`; `packages/scat-tools/src/scat_tools/checks/{problem.py,rules.ini}`; `packages/scat-tools/src/scat_tools/mcp_server/prompts.py`; `packages/scat-tools/src/scat_tools/guides/domain/*.piece` (4); `work-packages/WP5b-decisions.md`; and this file.

**WP5a files (not edited by any WP5b unit):**
`src/byoo/process/**`, `tests/process/**`, `packages/scat-tools/src/scat_tools/process/**`, `mcp_server/{stage,detects}.py`, `ops/{edges,merge,rename,statement}.py`, `baselines/scat-tools.md`, `tests/test_check_sh.py`, `packages/scat-tools/tests/mcp_server/test_stage_enforce.py`, `work-packages/WP5a-decisions.md`.

**Other packages and the PM's:** `docs/d6-converter-readout.md`, `spikes/wp2b/**`, `work-packages/{WP2-decisions,WP2b-decisions,WP2b-review,MISSION-decisions,INDEX,board,driver-log}.md` (WP2b, D-6 and PM records).

**Shared files, every hunk by WP5b:**

| File | WP5b hunk | In the scope's region? |
|---|---|---|
| `pyproject.toml` | `dependencies = []` becomes `dependencies = ["pyshacl==0.40.2"]` (U0, `9e7338bc`), one hunk | yes |
| `src/byoo/__init__.py` | `__all__` gains `"domain"` (U0), one line | yes |
| `uv.lock` | U0 adds `html5rdf`, `owlrl`, `prettytable`, `pyshacl`, `wcwidth` (93 lines). The scope says WP5b makes no lock change and the PM regenerates it at the merge gate | the lock is consistent (`uv lock --check` rc 0); who regenerated it is not shown by the commit (all commits carry the same author) |
| `packages/scat-tools/src/scat_tools/tbox.py` | U2 `bba34dd3`: imports `byoo.domain`; `_field`, `_text` and the reading code replaced by calls to `load_domain`; docstring paragraph | yes (the "rest"). The `required_from` default is unchanged: `test_default_required_from_is_done` passes |
| `glossary.yaml` | none: the scope allows one appended block and none was appended | see "Glossary" |
| `scripts/check.sh`, `packages/scat-tools/pyproject.toml`, `ontology/scat.ttl`, `checks/ctx.py`, `guides/__init__.py`, `mcp_server/{gate,reader}.py` | none | yes |

WP5a hunks in files the scope gives to WP5b: `tbox.py` (the status seam: `statuses`, `NO_STATUS_TYPES`; commits `102f91c2`, `7f06c6a2`, `57c7835a`, `4fc6c4f3`, `6a280064`: the scope's region for WP5a) and `docs/domain-rules.md` (WP5a-U3 `6a280064` updated the counts for the seam reader, at the ACE's direction in its commit message). WP5b files that WP5a edited are noted so the supervisor sees them; neither is a WP5b breach.

MET.

### R-16: SCAT's behaviour preserved; both check commands

```
$ ./scripts/check.sh --full        (run at the last unit; a warmed venv: see the note below)
==> tests                         255 passed in 75.54s (0:01:15)
==> lint                          All checks passed!
==> format                        150 files already formatted
==> lock                          Resolved 76 packages
==> attribution
==> contracts (docs/contracts/check.py)
==> scat-tools tests (packages/scat-tools, full suite)
5746 passed, 26 skipped, 304 warnings in 478.25s (0:07:58)
scat-tools: 5746 passed, 26 skipped, total 5772 equals the baseline        <- the judge line
==> scat-tools lint (member configuration)    All checks passed!
==> scat-tools format (member configuration)  265 files already formatted
check passed
rc=0

$ ./scripts/check.sh               rc=0   (255 passed in 71.78s; wall 1:15)
$ uv lock --check                  Resolved 76 packages in 6ms; rc 0
```

Three facts the scope's wording does not cover:

1. **The counts differ from the scope's.** The scope says 5741 passed, 26 skipped (5767). `baselines/scat-tools.md` on `dev` says `Passed: 5746`, `Skipped: 26`, `Total: 5772`: WP5a added five guard cases under the ACE's rule (`WP5a-U2` +4, `WP5a-U3` +1, files under `scat_tools/process/`). WP5b added none (its new SCAT files are `rules.ini`, `rules.shacl` and `*.piece`, which the guard does not scan; see "Open flags").
2. **A fresh checkout fails the fast tier.** The first run in this clean worktree (new `.venv`) stopped at the first step with exit 1:
   ```
   ERROR tests/process/test_scat_admissibility_instance.py   ModuleNotFoundError: No module named 'scat_tools'
   ERROR tests/process/test_scat_stage_instance.py           ModuleNotFoundError: No module named 'scat_tools'
   ERROR tests/process/test_scat_status_instance.py          ModuleNotFoundError: No module named 'scat_tools'
   3 errors in 0.37s    FAILED: tests    rc=1
   ```
   These are WP5a's tests (`tests/process/`, from WP5a-U2 and U3); a root `uv run --frozen pytest` installs only the root package. The runs above passed after `uv sync --frozen --all-packages` (an environment step, no file changed). The main checkout's `.venv` already carries `scat_tools`, which hides it locally.
3. **CI on `dev` is red.** `gh run list --branch dev`: success for `WP5b-U6: merged` (run 50667214585, 7m29s) and the WP5a rule commit before it; failure for every push since (WP5a-U2 `5212585f`, the Board commit, WP5a-U3, the WP5b TS-1 record, and WP5b-U4 `5b93c2b3`, run 50673940359), each in 17 to 21 s with the three errors above, read from the log of the last.

PARTLY. SCAT's behaviour is preserved (suite green at the baseline, locally, rc 0, platform macOS). The scope's counts are stale and CI on `dev` is not green; the cause is in WP5a's files, not WP5b's, and it is a gap for the supervisor.

### R-17: the package's checks run from the one command

```
uv run pytest tests/domain/test_domain_rules_docs.py   9 passed in 0.92s
   (seeded: a wrong severity, a missing row, a moved line, a changed hit count, a dropped reader, a file with hits and no row, an unknown test, an unknown coupling element)
scratch copy, `plain shape: 23` changed to `24` in docs/domain-rules.md:
   FAIL the counts block differs from the counts computed here; run --update      rc 1
unmodified:   uv run --frozen docs/domain-rules.py   rc 0
```

`scripts/check.sh` runs these as part of `tests/` (step "tests", 255 passed). `check.sh` was not edited by WP5b. MET.

### R-18: needs found outside the goals

The list is in "R-18: what was left in SCAT, and why" below. None was built. MET.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 | MET | `docs/domain-rules.md` (275 lines) classifies 31 ids with kind, class, severity, status behaviour, code line and test; `docs/domain-rules.py` rc 0, counts printed under R-7 |
| D-2 | MET | `src/byoo/domain/loader.py` (203 lines); `scat_tools.tbox` reads through `byoo.domain.load_domain`; R-2 and R-3 runs |
| D-3 | MET | `src/byoo/domain/registry.py` (444 lines); `packages/scat-tools/src/scat_tools/checks/rules.ini` (31 sections); `SEVERITY` derived in `checks/problem.py` |
| D-4 | MET | `src/byoo/domain/conform.py` (120 lines); `packages/scat-tools/ontology/rules.shacl`; 23 rules run through pySHACL; a note for each of the 8 that do not (docs table, last column and "The rules that are not plain shapes"); TS-1 trigger in `docs/domain-rules.md` and `WP5b-decisions.md` (14:55) |
| D-5 | PARTLY | role voice separated: `mcp_server/prompts.py` is the voice, `guides/domain/*.piece` the guidance; the base's `Guidance` holds `template` and `guidance` kinds. Four guidance pieces moved; no template moved |
| D-6 | MET | "Status readers" in `docs/domain-rules.md` (66 rows, SR-01 to SR-66) and `tests/domain/test_status_readers.py` |
| D-7 | MET | the sections below |
| D-8 | MET | `work-packages/WP5b-decisions.md` (approval, OD1, OD2, the TS-1 result, each with the time) and this file |

## D-7: regression evidence

### The `check.sh` runs

Under R-16. `./scripts/check.sh --full` ran at `5b93c2b3` (the last unit merged, WP5b-U4): rc 0; judge line `scat-tools: 5746 passed, 26 skipped, total 5772 equals the baseline`. `./scripts/check.sh` rc 0. `uv lock --check` rc 0.

### Every changed SCAT test across the package

Command: `git diff 6b334922..HEAD --stat -- packages/scat-tools/tests`

```
 packages/scat-tools/tests/mcp_server/test_stage_enforce.py | 9 +++++----
 1 file changed, 5 insertions(+), 4 deletions(-)
```

| Test file | Reason (mission R-4) | By |
|---|---|---|
| `packages/scat-tools/tests/mcp_server/test_stage_enforce.py` | `stage.READING` moved to `scat_tools.process.instance.READING`; the test imports it from there. Five lines change; no assertion changes | WP5a-U4 (`1fe63687`) |

No SCAT test was changed, added, removed or skipped by a WP5b unit. A file `packages/scat-tools/tests/process/test_status_instance.py` was added and then moved to `tests/process/test_scat_status_instance.py` by WP5a-U3; it is not in the net diff. Outside SCAT, `tests/test_check_sh.py` was changed by WP5a-U2 (the dependency test expects `byoo`).

### The differential test (D-4)

`tests/domain/test_differential.py` replays `tests/domain/data/scat_corpus.json.gz`: the 2677 distinct calls over 1667 distinct vaults that the checks receive in SCAT's suite (the tests that run on macOS), through SCAT's check functions and through the shapes in `packages/scat-tools/ontology/rules.shacl` run by `byoo.domain.conform` (pySHACL, `advanced=True`). A finding is (rule id, file, location, severity). One test per rule requires equal findings in every call and requires the rule to fire somewhere. `test_a_defect_in_a_shape_is_caught` seeds a status left out of a value set and fails the comparison. Result: 26 passed; 23 of 31 rules proven equal, zero mismatches.

**The eight that are not plain** (reasons from `docs/domain-rules.md`):

| Rule | Class | Reason |
|---|---|---|
| SCAT-FM-PARSE | written form | the finding is that no record could be read; there is no node to validate |
| SCAT-FM-SHAPE | written form | how the YAML was written (a list of one against one value); one value in a graph |
| SCAT-TABLE-HEADER | written form | the layout of Markdown text; no record exists until a table is read |
| SCAT-TABLE-ROW | written form | the layout of Markdown text (unclosed row, wrong cell count) |
| SCAT-STATEMENT | written form | a grammar over text; a record exists only when the item parses |
| SCAT-CAP-CONFIG | configuration | two variants are shapes; a missing or invalid `scat.toml` is file state; one id |
| SCAT-OLD-SHAPE | configuration | a `timeframe` key and `type: group` are shapes; a folder and an index file on disk are not; one id |
| SCAT-NARRATIVE-PARTS | registered function | connected components of the subgraph one narrative tells; no shape states a count of components |

**The TS-1 trigger.** TS-1 revisits alternative A (pySHACL alone) "if the port of SCAT's 31 rule ids shows that all but at most two are shapes". The port shows 23 of 31 (18 SHACL Core, 5 SHACL-SPARQL). The trigger is not met; C (pySHACL plus the declared rule form) stands, built for the eight in a later WP5 part (ACE record, `WP5b-decisions.md`, Sun 20 Dec 2026, 14:55). The declared rule form is not built in this package: the scope allowed it only where D-1 showed it needed, and the registry's declaration of tier, sense and status for all 31 stands in for it today.

**The limits, as `docs/domain-rules.md` states them:**

- The comparison is by set of distinct findings, not counts: a probe found SCAT-ATTR-LINK giving three findings where the shape gives one at the same key. Message text and fix text are not compared.
- The corpus is what SCAT's suite checks, not every vault.
- The records graph is built by the test's stand-in loader (`tests/domain/scat_records.py`), not by D-2's loader; the loader facts L1 to L6 it provides are a build requirement on the real loader.
- Two of the 23 (SCAT-NAME, SCAT-LINK-NOTINTABLE) use SHACL-AF `sh:SPARQLTarget`; without AF they take `sh:sparql` at about 3 ms per page or link.
- In SCAT-NOEDGES the `rec:statementName` branch looked dead (an equivalent mutant) in the fresh reviewer's mutation run; not investigated.
- SCAT's runtime was not switched to the engine: the shapes run only in the test. The functions stay the source of SCAT's findings.

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-18 met, with the command output kept | PARTLY | 16 MET; R-11 and R-16 PARTLY (above) |
| D-1 classifies all 31 ids; each plain-shape rule runs through the engine and passes the differential test, or D-1 records why not; the TS-1 trigger stated either way | MET | R-7 and D-7 |
| The registry holds all 31 ids with tier, sense and status behaviour; `SEVERITY` is derived from it | MET | R-4, R-5; `checks/problem.py` diff |
| Templates and guidance are domain data; the role voice is a separate artifact, still in SCAT and named for the process side | PARTLY | guidance: four pieces; templates: none; voice: `prompts.py` docstring names it the process side's artifact |
| Every status-reading place is listed with its coupling home, and no status comparison was moved or reworded | MET | R-13; `ctx.py` no diff; the done tests unchanged |
| `scripts/check.sh --full` is green at each unit and at the end, with the baseline counts | PARTLY | green locally at the end with the baseline as it stands on `dev` (5746 / 5772); CI red on `dev` since WP5a-U2; I did not rerun every unit's merge |

**Definition of good** (the base takes SCAT's domain as a file; each rule a line of data; the engine does what it does well with no code of ours beside it; ANT loads through the same interface; the remaining status behaviour is a short named list). Facts: the domain is a parameter of the loader and the registry and the second-ontology tests load a different domain; all 31 rules are lines of data; 23 rules have shapes but SCAT still runs its functions, and 8 need a function or a later rule form; no ANT domain was written, so the ANT claim is untested (a non-goal); the status behaviour is the named list of 66 readers. The reviewer does not judge "good" beyond these facts.

## Outside the scope

- **Out-of-scope changes by WP5b:** none found. Every WP5b file is in the scope's owner table (R-15). `checks/rules.ini` sits in `checks/**` (owned) and not under `ontology/` (see deviations).
- **Non-goals touched:** none by WP5b. No process module, no `vault.py`, `rdf.py` or `export.py`, no ANT content, no DC-5, DC-7 or DC-8 build (the loader has none), no change to guide wording (the four pieces are the sentences cut out of the prompts, pinned by `tests/domain/baseline/prompts.json`), no change to `check.sh`.
- **WP5a edits to WP5b-owned files** are listed under R-15 and are for the supervisor to see.

## R-18: what was left in SCAT, and why

None of these was built or moved.

- **Stage guides** `packages/scat-tools/src/scat_tools/guides/{analyse,capture,code,plan,report,synthesise,validate}.md` (7 files, 52 lines) and `guides/__init__.py`: guidance for stages of the lifecycle (process content: how to recognise a stage, the coder's acts, placeholders resolved from the lifecycle instance). Not per record type. The scope says guide frontmatter that names a stage stays on the voice side.
- **Templates:** the stub skeleton of `ops/stub.py`, with its born-with `status: stub` line, is process content (the scope says it stays). No other template text was identified as per-record-type domain data in this package, so the base holds none. The template kind of the store is built and tested (`test_guidance.py`) with no SCAT content in it.
- **Mixed sentences in `mcp_server/prompts.py`:** the role voice stays whole in the prompts `EXPLAIN_A_PROBLEM`, `REVIEW_BEFORE_DONE`, `LOOK_FOR_DUPLICATES` and the rest of `RULES`, `CODE_A_NARRATIVE`, `DRAFT_A_NODE_PAGE`, `FILL_IN_NODE_PAGES`. Only four clauses were cut out as record-type guidance (notes, the shape of a statement, the four parts of a node page twice). A sentence that joins a permission or a stage move to a record-type fact was not split, because the split would change the emitted text.
- **Fix text and wording in the checks that follows status** (form F10 in the readers table: `completeness.py:20`, `attribution.py:100`, `noedges.py:25,70`, `ends.py:229`, `linkpage.py:98`) and the status vocabulary written into fix options (`frontmatter.py:63-67,160-162`, `dangling.py:56`): left as they are; part (c) and WP5a find them through the table.
- **The 8 rules on functions** (D-7): left on their functions with their reasons.
- **An "unemitted section":** the review brief names one among the things left. I found no record of it in the repository (searched `work-packages/`, `docs/`, `prompts.py` and the guides), so I list nothing under that name. The supervisor or the PM should say what it is.

## Open flags carried

1. **SHACL-AF portability.** The count of 23 rests on `sh:SPARQLTarget` for SCAT-NAME and SCAT-LINK-NOTINTABLE under pySHACL `advanced=True`. An engine limited to the W3C Recommendation takes those two as `sh:sparql` at a cost.
2. **The new data keeps outside the stakeholder guard's scans.** SCAT's `tests/test_stakeholder_guard.py` is parametrized over every file under `src`, `contracts`, `ontology`, `docs`, `tests` (and others) whose suffix is in `SUFFIXES = {.py .md .yml .ttl .json .toml .base .svg .txt .ipynb}`, and each file gains a test case. Three WP5b choices fall outside that set on purpose: the guidance pieces use `.piece` (U5 tried `.md`, then `.txt`, then `.piece`: commits `054a8027`, `7e64ddd7`; the stated reason is that no SCAT test is parametrised over it), the shape file is `ontology/rules.shacl`, and the declarations are `checks/rules.ini`. The consequence is that the stakeholder guard does not scan these new files for the old "group" spellings, and the passed count stays at the baseline plus WP5a's five. The choice keeps the count; it also means these files are not under that scan.
3. **The status-readers table is keyed by line number.** Each row names `file:line`; `docs/domain-rules.py` fails when a listed line holds no token (`test_d6_a_moved_line_fails`). Any edit that shifts those lines in a domain file (including WP5a's, as `6a280064` already needed) means updating the table. The residual coupling is the cost of locating by line.
4. **The `required_from` default is code** (`tbox.py`, `done` when `requiredFrom` is absent), left byte-identical as the scope says; it is coupling for part (c).
5. **`scat:requiredFrom` is still read by SCAT's code** and the loader hands it on as opaque text (OD1: declared, located, not built).
6. **The fast tier fails on a fresh checkout** and CI on `dev` is red (R-16, point 2 and 3). WP5a's files; named here because the milestone PR to `main` runs the same step.

## Deviations from the scope

| Deviation | Fact |
|---|---|
| Declarations not under `ontology/` | The scope's table puts new rule-declaration files in `packages/scat-tools/ontology/`. The shapes are there (`ontology/rules.shacl`); the declarations are `packages/scat-tools/src/scat_tools/checks/rules.ini`, inside `checks/**` (WP5b-owned), so that the file ships with the package and `checks/problem.py` reads it beside the code (`test_the_declaration_file_ships_with_the_package`). |
| Suffixes `.ini`, `.shacl`, `.piece` | Open flag 2. |
| Baseline counts | R-16 point 1: 5746 / 5772, not 5741 / 5767 (WP5a's guard cases). |
| Fast tier runtime | The fast tier takes about 75 s wall (71.78 s and 75.54 s in pytest), of which the differential test is 66 s. `scripts/check.sh` still says the fast tier takes "seconds" in its header; `check.sh` is WP5a's file. The differential is the largest part, and a rerun of the corpus is not cached. |
| R-1 check method | A fixed word list rather than extraction from the instance data (R-1). |
| Declared rule form | Not built, as intended (the TS-1 record, 14:55). |
| `uv.lock` | Changed in WP5b-U0; the scope assigned regeneration to the PM at the merge gate. |
| Glossary | See below. |
| D-5 templates | None moved (R-11, R-18). |

## Glossary additions proposed

The scope allowed one appended block in `glossary.yaml`; none was appended, and the file has no change since the pre-package base. Terms WP5b uses in its records and code that `glossary.yaml` does not define: **plain shape** (a SHACL shape pySHACL runs as it is over the records graph), **rule registry** (the declared rules of a domain: id, kind, tier, sense, status behaviour), **declared rule form** (the base's own form for a rule no plain shape states, TS-1 option C), **written form** (the exception class of a rule about how source text is written, DC open point 1), **status reader** (a place in a domain file that reads a status), **role voice** (the assistant's permissions and stage-move text, separate from record-type guidance), **conformance adapter** (the one module that calls the engine), **differential test** (old check against shape over the corpus). The ACE or PM decides whether to append them.

## Observations (not counted as failures)

- The scope's R-16 counts (5741) predate WP5a's baseline rule; the scope text could be amended or left as history.
- The test for R-1 and the "no role voice" test are word lists; they catch a seeded term and they miss a synonym.
- Because the comparison is by set, a shape that returned fewer duplicates than the function would still pass.
- `src/byoo/__init__.py` lists `"domain"` in `__all__` without importing it; `import byoo.domain` works.

## Open decisions (for the supervisor)

None are resolved here: the decision loop is the ACE's and the supervisor's, and this report stops at the gate. The gaps, each with the three dispositions as options (accept as is / fix before acceptance / follow-up work package):

- **G-1.** CI on `dev` is red since WP5a-U2 and a fresh checkout fails the fast tier (R-16, flags 6). Cause: WP5a's `tests/process/` imports `scat_tools` in the root environment.
- **G-2.** D-5 and R-11: four guidance pieces moved, no template moved; stage guides and the stub skeleton stay in SCAT.
- **G-3.** R-16 counts in the scope (5741 / 5767) differ from the baseline on `dev` (5746 / 5772).
- **G-4.** The new SCAT data files sit outside the stakeholder guard's suffix list (flag 2).
- **G-5.** Glossary block not appended.
- **G-6.** `rules.ini` is not under `ontology/`; `uv.lock` was changed by WP5b-U0; the R-1 check is a word list.
- **G-7.** The "unemitted section" in the review brief has no record I could find.

## Gap dispositions

| Gap | Disposition | Reason or follow-up |
|---|---|---|
| G-1 to G-7 | not yet decided | to be recorded by the ACE in `WP5b-decisions.md` |

## Recommendation

The reviewer's reading: R-1 to R-10, R-12 to R-15, R-17 and R-18 are met with run evidence. R-11 and D-5 are met in part, and R-16 is met locally but not on CI for `dev`. The recommendation is **do not recommend acceptance yet**: acceptance waits on a disposition for G-1 (CI red on `dev`) and G-2 (templates), which are for the ACE to give. If the ACE accepts G-1 as WP5a's to fix and G-2 as left in SCAT under R-18, the reviewer's reading changes to recommend acceptance with the listed gaps noted.

Acceptance is the supervisor's act, recorded as named above (merging the milestone PR). This report does not accept the work.
