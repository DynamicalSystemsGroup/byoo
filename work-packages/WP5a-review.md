# WP5a: review report

| | |
|---|---|
| **Scope of work** | `work-packages/WP5a-scope-of-work.md` |
| **Scope approval verified** | Recorded in `work-packages/WP5a-decisions.md`: "Scope approval (ACE, under the mandate)", Sun 20 Dec 2026, 10:41, with OD1 (PC-19 deferred to part (c)) and the defaults approved as one item. The ACE's rule on SCAT's counts is the row of 14:12. |
| **Work reviewed** | `dev` at `821b11e6` (units U1 to U6 merged, plus the fix WP5a-F1) with the U7 commits on branch `WP5a-U7`. Base for diffs: `b9a881fc`, the first parent of the WP5a-U1 merge `7fa3546b` (`git log --merges --oneline \| grep WP5a-U1`). Between the base and `dev` the tree also holds WP5b's merged units and WP2b work; the ownership of each file is in the R-14 table. |
| **Supervisor (accepts)** | mzargham, by merging the milestone PR. The ACE holds the gate on its own independent verification (scope, "Acceptance record"). |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP5a-decisions.md`. This report does not accept the work and does not edit that file. |
| **Reviewer's method** | Commands were run in the worktree `byoo-wt/WP5a-U7` (branch `WP5a-U7`). Output is trimmed. Nothing was repaired while reviewing, except the U7 cleanup listed under "U7 changes". |

## U7 changes (what this unit did)

| Change | Where | Behaviour |
|---|---|---|
| Rename `plan_move` to `resolve_move`, `MovePlan` to `ResolvedMove` | `src/byoo/process/stage.py`, `__init__.py`, `tests/process/test_stage_engine.py`; SCAT's private `_plan_move` (its one caller) to `_resolve_move` in `mcp_server/stage.py` | none (names only; ruff sorted the `__all__`) |
| `BASE_NAMES` exemption narrowed from three names to one | `scripts/check_vocabulary.py` | `MovePlan` and `plan_move` left the list. `PLAN_WITHOUT_PERSON` stays: it is the refusal kind of PC-30 (plan mode), named after the contract's own word; renaming it would depart from the contract, and nothing reads it yet (part (c) builds PC-30). Listed in the open flags |
| One glossary block appended | `glossary.yaml` (22 terms) | see "Glossary terms added" |
| This file | `work-packages/WP5a-review.md` | |

U7 found no further dead code made dead by the carve (method below).

## Verdict table

| Item | Verdict | One line |
|---|---|---|
| R-1 | MET | `--full` rc 0, 5746 passed + 26 skipped = 5772 = baseline; 2 SCAT tests changed (import path, dependency count); none deleted or skipped. The scope's 5767 is stale (ACE rule) |
| R-2 | MET | script exits 0 on the tree (77 terms), its test (22 cases) plants a SCAT and an ANT term and sees both named |
| R-3 | MET | `-k test_pairing` 9 passed: each of the five rule differences and the PC-22 enforcement pair |
| R-4 | MET | stage engine tests on the test pairing and SCAT's instance, each marked with its `PC-n`; C-5 tests |
| R-5 | PARTLY | no detect moves state (SCAT's L5 and the engine's read paths); the clause "a pairing that declares a predicate which moves state is rejected at assembly" cannot hold: RR-11 is withdrawn by C-9 and the base holds it as a test |
| R-6 | PARTLY | status set, order, initial and status-bearing types are read from the instance; but the grep of owned modules still finds status words outside the instance: `ops/status.py:167,189`, `ops/edges.py:82` (user-facing text and one comparison) |
| R-7 | MET | the four locks, exemption, stage table and `READING` are instance data; `READING` and `STAGE_TOOLS` exist only in the instance |
| R-8 | MET | the `done` refusal is a status change with a decider and a guard; the assistant's two refusals are permission rules; SCAT's tests unchanged and green |
| R-9 | MET | seven kinds raised and each tested; SCAT's golden and schema tests unchanged and green; two kinds (PC-29, PC-30) are outside this package and not raised |
| R-10 | MET | one broken-instance test per RR in scope; contracts check passes; note: duplicate names and guard names are not checked (flags) |
| R-11 | MET | independence tests 2 passed; `--imports` clean |
| R-12 | MET | AST comparison: every named reader and writer function is identical to the base commit |
| R-13 | MET | `test_r13_deciding_writes_nothing_to_the_state` and `test_pc9_every_read_path_leaves_the_state_untouched`; see note |
| R-14 | MET | package diff by owner below; every shared-file hunk by WP5a listed; the baseline edit follows the ACE's rule, not the scope's table |
| R-15 | MET | `test_trace.py` 6 passed; weaknesses of the test flagged |
| R-16 | MET | `grep byoo packages/scat-tools/pyproject.toml`; `uv lock --check` rc 0; base depends on no SCAT package |
| R-17 | MET | `check.sh --full` rc 0, `check.sh` rc 0, lint and format pass, attribution step passes |
| D-1 | MET | `src/byoo/process/` (10 modules, 1256 lines) |
| D-2 | MET | `packages/scat-tools/src/scat_tools/process/` (5 files) and the listed edits |
| D-3 | MET | `tests/process/test_pairing_permissions.py` |
| D-4 | MET | `scripts/check_vocabulary.py`, `scripts/ant_terms.txt`, `tests/test_check_vocabulary.py`, wired in `check.sh` |
| D-5 | MET | `src/byoo/process/assembly.py`, `tests/process/test_assembly_process.py` |
| D-6 | MET | 171 tests in `tests/process/` |
| D-7 | MET | this file; `WP5a-decisions.md` has the scope, defaults and the count rule |
| D-8 | MET | one glossary block appended (22 terms); the wiring of the shared files is in the R-14 table |
| Good enough | PARTLY | R-5 and R-6 are PARTLY for the reasons above; the ACE's own run at the merge commit is the ACE's step |

## Requirements

### R-1: regression oracle

Check: `./scripts/check.sh --full`, its judge line, and `git diff <base>..dev -- packages/scat-tools/tests`.

```
$ ./scripts/check.sh --full      (at 187c7732, after the U7 cleanup; 10:22 wall, run in the background)
==> tests                         347 passed in 93.98s
==> lint, format, lock, attribution, contracts (docs/contracts/check.py), vocabulary (scripts/check_vocabulary.py): ok
==> scat-tools tests (packages/scat-tools, full suite)
5746 passed, 26 skipped, 304 warnings in 522.20s (0:08:42)
scat-tools: 5746 passed, 26 skipped, total 5772 equals the baseline
==> scat-tools lint (member configuration)      All checks passed!
==> scat-tools format (member configuration)    265 files already formatted
check passed
rc=0
$ ./scripts/check.sh ; echo $?   (fast tier)
347 passed in 189.43s ... check passed
fast rc=0
$ uv lock --check ; echo $?
Resolved 76 packages in 53ms
lock rc=0
```

The judge line equals the baseline `baselines/scat-tools.md` (`Passed: 5746`, `Skipped: 26`, `Total: 5772`).

Deleted or skipped tests, from the base `b9a881fc` to `HEAD`:

```
$ git diff --diff-filter=D --name-only b9a881fc..HEAD -- packages/scat-tools/tests tests      (no output)
$ git diff b9a881fc..HEAD -- packages/scat-tools/tests tests | grep -E '^\+.*(mark\.skip|pytest\.skip|xfail|skipif)' | wc -l
0
```

**Every changed SCAT test across the package** (`git diff b9a881fc..HEAD --stat -- packages/scat-tools/tests`: 2 files, 10 insertions, 9 deletions):

| File | Unit | Change | Reason (the kind R-1 allows) |
|---|---|---|---|
| `tests/mcp_server/test_stage_enforce.py` | WP5a-U4 (`1fe63687`) | `stage.READING` becomes `READING` imported from `scat_tools.process.instance` (4 uses plus the import) | a moved constant: `READING` moved from `stage.py` to the instance (R-7). The assertions are unchanged |
| `tests/views/test_dependencies.py` | WP5a-U1 (`c3d30477`) | `CORE` gains `byoo`; the count 3 becomes 4; two test names and the docstring say "four" | a dependency count: F-2 (R-16) makes `byoo` a declared dependency of `scat-tools`. The test asserts the declared dependency set, not a behaviour or an emitted text |

No test of SCAT's was changed in U7.

**Baseline bumps (5767 to 5772)**, under the ACE's rule of Sun 20 Dec 2026, 14:12 in `WP5a-decisions.md` ("a unit that adds files under `packages/scat-tools/src/scat_tools/` raises `baselines/scat-tools.md` by exactly the guard cases those files add"):

| Unit | Commit | New files under `src/scat_tools/process/` | Passed | Total |
|---|---|---|---|---|
| (record at `ae1ba7d`) | | | 5741 | 5767 |
| WP5a-U2 | `1736aba8` | `__init__.py`, `instance.py`, `port.py`, `readers.py` (+4 cases of `test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer`) | 5745 | 5771 |
| WP5a-U3 | `57c7835a` | `status.py` (+1 case) | 5746 | 5772 |

Skips stay 26. U4, U5, U6 and U7 added no file there. The scope text says "5767" and "`baselines/scat-tools.md` not edited" (R-1 and the shared-file table); both are superseded by the ACE's row. MET.

### R-2: no SCAT or ANT word in the base

```
$ uv run --all-packages python scripts/check_vocabulary.py ; echo $?
vocabulary: no SCAT or ANT word in .../src/byoo (77 terms)
imports: none forbidden in .../src/byoo
0
$ uv run --all-packages pytest tests/test_check_vocabulary.py -q
22 passed in 14.85s
```

The script reads SCAT's terms from `scat_tools.process` (stages, statuses, record types, roles, actions, the guard name, the pairing names) and ANT's from `scripts/ant_terms.txt` (40 lines). The test plants a term of each in a copy of the base and asserts exit 1 naming both. `check.sh` runs it (step "vocabulary"). Ordinary English words (`ORDINARY`) are scanned in string values and declared names, not in prose; `BASE_WORDS` (`status`, `check`, `attribution`) are not scanned; `BASE_NAMES` is now `{PLAN_WITHOUT_PERSON}` (see U7 changes). MET.

### R-3: no policy in the base

```
$ uv run --all-packages pytest tests/process -k test_pairing -q
9 passed, 162 deselected in 1.53s
```

`tests/process/test_pairing_permissions.py` (the test pairing, whose stages, statuses, roles and rules differ from SCAT's): an action SCAT refuses is admitted (`test_pairing_an_action_scat_refuses_is_admitted_here`); one SCAT admits is refused (`..._admits_is_refused_here`); a role SCAT bars from the top status may take it and one SCAT lets take it may not (`..._bars_..._may_take_it`, `..._lets_take_it_may_not`); the status lock is absent (the first test); a rule enforced outside is recorded and not refused, the same rule inside is refused (`..._enforced_outside_is_recorded_and_the_same_rule_inside_is_refused`); `test_pairing_the_base_holds_no_status_word_of_either_pairing`. MET.

**Test pairing evidence for R-3.** The pairing `LAB` in `test_pairing_permissions.py` has roles `author`, `editor`, `bot`, `auditor`, stages `room`, `review` and the top status `sealed`; the engine pairing in `test_stage_engine.py` has stages `a`, `b`, `c` and roles `boss`, `worker`, `bot`. None is a SCAT name (the vocabulary script scans `src/byoo/` only, so this is read from the files). MET.

### R-4: the stage engine is generic

```
$ uv run --all-packages pytest tests/process/test_stage_engine.py tests/process/test_scat_stage_instance.py -q
33 passed
```

Tests by element: PC-7 (read through the port, the unrecorded stage), PC-8 (listed exits, a listed move, the start transition, any other move refused naming the move and writing nothing: `test_pc8_any_other_move_is_refused_naming_the_move_and_writes_nothing`, 3 causes), PC-9, PC-10/PC-21 (`test_pc10_pc21_a_machine_role_never_satisfies_a_person_predicate`, `test_pc10_a_person_predicate_with_only_a_machine_decider_cannot_be_satisfied`), PC-11, PC-12 (decider enforced when declared, claimed when not), C-5 (`test_c5_...no_stage_and_no_transition...`, `...one_stage_and_no_transition`), and on SCAT's instance (`test_scat_stage_instance.py`, 10 cases against the real `lifecycle.toml` adapter). MET.

### R-5: detect advises and never moves state

Check: tests over every declared detect, and an assembly test with a broken instance.

```
tests/process/test_stage_engine.py::test_pc9_a_failed_detect_advises_and_does_not_stop_the_move
tests/process/test_stage_engine.py::test_pc9_every_read_path_leaves_the_state_untouched
tests/process/test_scat_stage_instance.py::test_c9_a_detect_never_moves_state       (SCAT's one detect, L5, held and not held)
tests/process/test_scat_stage_instance.py::test_pc9_a_failed_detect_does_not_block_the_move_and_is_reported
```

Facts: SCAT's instance declares one detect (`L5`); the test compares the stage file and the vault before and after. The engine test pairing declares its detect inside the test. The second part of R-5 asks for rejection at assembly of a pairing that declares a predicate that moves state. RR-11, the reason that would do it, is withdrawn by C-9 (R-10 of the same scope says so); `test_trace.py` asserts RR-11 is not in the list. A predicate is a name resolved to a function; the base cannot see inside it. C-9 put the rule in a base test, which is `test_pc9_every_read_path_leaves_the_state_untouched`. There is no test with a deliberately broken instance for this clause. PARTLY: the scope's two sentences disagree and the one that can be built is built.

### R-6: the status set is process data

```
$ grep -nwE '"(stub|draft|done)"' <owned modules>        (mcp_server/stage.py, detects.py, ops/*.py, tbox.py, checks/ctx.py, guides/__init__.py, process/*.py)
ops/status.py:167:    draft = fixes.set_status(page.name, "draft")
ops/status.py:189:    if status != "done":
ops/edges.py:82:        ("set-status", page.name, "draft"), f'scat_tools.set_status("{page.name}", "draft")'
tbox.py:208:        required_from="done" if required_from is None else required_from
checks/ctx.py:101:        return "error" if ... self.status_of(page) == "done" else "warning"
checks/ctx.py:145:            return "done"
process/instance.py:46:TOP = "done"
process/instance.py:81:    "stub",
process/readers.py:22:    done = sum(r.status == "done" for r in narratives)
process/status.py:13:    values=("stub", "draft", "done")  /  :14 initial="stub"
```

Read against the scope: `process/*` is the instance and SCAT's reader (the expected home). `checks/ctx.py` and `tbox.py:208` are WP5b's modules (the scope's "one expected remainder", for part (c)). **`ops/status.py:167`, `:189` and `ops/edges.py:82` are WP5a-owned modules and still carry a status word outside the instance**: 167 and `edges.py:82` are the status a refusal's remedy text tells the person to set (user-facing wording, byte-for-byte output of R-9); 189 is a comparison with the top status (`status != "done"`, could read `process_instance.TOP`). U7 left them: a change there is behaviour-adjacent and the scope's R-6 text ("returns only the instance") was not met by U2 to U6 either. Also met: `STATUS_SCHEME` holds the ordered set, least, initial and types; `at_or_above` and `rank` over the order are tested on both pairings (`test_structures.py`, `test_scat_status_instance.py`, `tests/domain/test_no_status_literal.py`); `tbox.py` reads `STATUS_SCHEME.values` (the seam: 3 hunks, listed under R-14); SCAT's `test_tbox`, `test_status`, `test_tbox_view` pass unchanged in the full run. PARTLY (the grep clause).

### R-7: the admissibility table is process data

```
$ grep -rn "READING\|STAGE_TOOLS" packages/scat-tools/src
packages/scat-tools/src/scat_tools/process/instance.py:49:STAGE_TOOLS = ("which_stage", "set_stage")
packages/scat-tools/src/scat_tools/process/instance.py:52:READING = (
packages/scat-tools/src/scat_tools/process/instance.py:114:    names |= dict.fromkeys(READING)
packages/scat-tools/src/scat_tools/process/instance.py:192:        always_admissible=frozenset(READING),
```

Only the instance holds them. `tests/process/test_scat_admissibility_instance.py` (17 cases): the four locks refuse the top status and nothing else (`test_pc14_the_four_locks_...`), merge and rename are the exemptions at the top status, the reading tools are the always-open set, every tool of every stage is a declared action, the instance admits exactly the tools the lifecycle offers per stage, and every stage and lock refusal text is what it was before (golden files `tests/process/golden/scat_admissibility_refusals.json`, captured from the pre-carve code). SCAT's `test_ops_done`, `test_ops_edges`, `test_ops_statement`, `test_ops_merge`, `test_ops_rename` and the stage tests pass in the full run. The table tests on the test pairing are `tests/process/test_admissibility.py` (23). MET.

### R-8: the `done` refusal and the roles are data

`test_scat_guard_instance.py` (7): the top status is reached by a declared change with a decider and a guard (PC-6), roles have a kind and the assistant is a machine role (PC-20), the assistant's two refusals are permission rules enforced by the base (PC-22), only the assistant is refused and only at the top status, the guard is named in the instance and supplied by the pairing (PC-17), and every status refusal and result is what it was before (golden `scat_status_refusals.json`). `test_guard_permissions.py` (16) holds the engine side and the machine-role and person-role case (`test_pc6_decide_checks_permission_then_decider_then_guard`). In SCAT's suite `test_ops_status`, `test_wp8_u1_set_status_check`, `test_mcp_tools` pass unchanged (full run above). MET.

### R-9: refusals are typed, the emitted text unchanged

Kinds raised in `src/byoo/process/` and a test naming each (`grep -ln "RefusalKind.<K>" tests/process`):

| Kind (contract) | Raised in | Tested in |
|---|---|---|
| NOT_ADMISSIBLE (PC-14) | `admissibility.py` | `test_admissibility.py`, `test_pairing_permissions.py`, `test_scat_admissibility_instance.py` |
| NOT_PERMITTED (PC-22) | `permission.py` | `test_guard_permissions.py`, `test_pairing_permissions.py`, `test_scat_guard_instance.py` |
| GUARD_FAILED (PC-17) | `guard.py`, `status.py` | `test_guard_permissions.py`, `test_pairing_permissions.py` |
| DECIDER_NOT_ALLOWED (PC-12) | `stage.py`, `status.py` | `test_guard_permissions.py`, `test_stage_engine.py` |
| UNDECLARED_MOVE (PC-8) | `stage.py`, `status.py` | `test_guard_permissions.py`, `test_scat_stage_instance.py`, `test_stage_engine.py` |
| MACHINE_DECIDES_PERSON (PC-10, PC-21) | `stage.py` | `test_stage_engine.py` |
| ACTOR_MISSING (PC-23) | `permission.py` | `test_guard_permissions.py` |
| NOT_WAIVABLE (PC-29), PLAN_WITHOUT_PERSON (PC-30) | not raised | not in this package's scope |

`test_pc25_the_refusal_kinds_are_a_closed_set_of_nine` pins the set. SCAT's `test_wp42_golden`, `test_machine_schema`, `test_u8_schema_data` pass unchanged in the full run, and `machine-interface.schema.json` has no diff. MET. (A "one test per kind" is by file above, not by a single named test each.)

### R-10: the process half of assembly

```
$ uv run --all-packages pytest tests/process/test_assembly_process.py -q       32 passed
$ uv run docs/contracts/check.py        every line "ok"
```

One test per RR of the list, named `test_rr<N>_...`: RR-1 to RR-10, RR-12 to RR-22, RR-24, RR-25 (the file lists them; `test_trace.py` fails on a missing one). The assembly accepts SCAT's instance as shipped and the test pairing, accepts one stage or none (C-5), and reports every reason, not only the first. MET. Limits found by reviewers and by this review are under "Contract gaps".

### R-11: X_P on its own

```
$ uv run --all-packages pytest tests/process -k independence -q
2 passed, 169 deselected
$ uv run --all-packages python scripts/check_vocabulary.py --imports
imports: none forbidden in .../src/byoo
```

`test_independence_import_with_scat_tools_blocked` imports `byoo.process` with `scat_tools` blocked; the second test scans the source. MET.

### R-12: storage is untouched

Check: no hunk inside the named reader and writer functions. The named functions and what was compared (the AST source segment of each function at `b9a881fc` and at `HEAD`; script run in the scratchpad):

```
SAME  mcp_server/stage.py  read_state, write_state, _q, State
SAME  ops/status.py        read_status, _row, _neighborhood, _continues, _shown, StatusRow, StatusReport
SAME  ops/status.py        set_status from `lines, bom = read_lines(path)` to the end (the write path)
files.py, vault.py: no changed function; git diff --stat b9a881fc..HEAD for both: none
```

The hunks `git diff -U0 b9a881fc..HEAD -- ops/status.py` shows are at old lines 8-21 (imports), 140 to 179 (the guard function `_done_check`, `GUARDS`, `_gate`, `_done_refusal`, which are new or reworded refusal code) and 207-210 (inside `set_status`, the top of the function, where the coded `done` check was replaced by the gate call). `LifecyclePort` delegates to `read_state` and `write_state` (handed in as arguments) and reads statuses through `scat_tools.status`. `tests/process/test_port.py` runs the engine on the in-memory port. MET.

### R-13: no process-state change except by a declared action

`test_guard_permissions.py::test_r13_deciding_writes_nothing_to_the_state` and `test_stage_engine.py::test_pc9_every_read_path_leaves_the_state_untouched` (count of writes through the port). Facts: the first covers the status path; the second the stage path; neither applies "every declared action" of a pairing in one loop. MET (as a set of tests; the scope's wording is one test).

### R-14: disjoint blast radius

```
$ git diff --name-only dev...HEAD      (the U7 branch against dev)
glossary.yaml
packages/scat-tools/src/scat_tools/mcp_server/stage.py
scripts/check_vocabulary.py
src/byoo/process/__init__.py
src/byoo/process/stage.py
tests/process/test_stage_engine.py
```

All six are in the zone of the unit (`mcp_server/stage.py` is WP5a's whole file; `check_vocabulary.py` is WP5a's script; `glossary.yaml` is the shared append-only file).

The package as a whole, `git diff --name-only b9a881fc..HEAD`, by owner (WP5b's files merged in the same range and are named so the reader can match them):

| Owner | Files |
|---|---|
| WP5a | `src/byoo/process/*` (10), `tests/process/*` (15 files and 2 golden), `tests/test_check_vocabulary.py`, `tests/test_check_sh.py`, `scripts/check_vocabulary.py`, `scripts/ant_terms.txt`; in `packages/scat-tools/src/scat_tools/`: `process/*` (5, new), `mcp_server/stage.py`, `mcp_server/detects.py`, `ops/status.py`, `ops/edges.py`, `ops/statement.py`, `ops/merge.py`, `ops/rename.py`; SCAT tests `tests/mcp_server/test_stage_enforce.py`, `tests/views/test_dependencies.py` |
| Shared, edited by WP5a (hunks below) | `scripts/check.sh`, `pyproject.toml` (root), `packages/scat-tools/pyproject.toml`, `src/byoo/__init__.py`, `glossary.yaml`, `baselines/scat-tools.md`, `packages/scat-tools/src/scat_tools/tbox.py`, `packages/scat-tools/src/scat_tools/mcp_server/server.py`, `uv.lock` |
| WP5b | `src/byoo/domain/*`, `tests/domain/*`, `docs/domain-rules.*`, `packages/scat-tools/ontology/rules.shacl`, `checks/problem.py`, `checks/rules.ini`, `guides/domain/*.piece`, `mcp_server/prompts.py`, the WP5b hunks of `tbox.py`, `pyproject.toml` (pySHACL line), `src/byoo/__init__.py` (`domain`), `uv.lock` |
| Other | `docs/d6-converter-readout.md`, `spikes/wp2b/*` (WP2b), `work-packages/*`, `notes/*` (records) |

Not touched by WP5a: `checks/ctx.py`, `ontology/scat.ttl`, `guides/__init__.py`, `cli.py`, `contracts/lifecycle.md`, `gate.py`, `reader.py` (`git diff --stat b9a881fc..HEAD` on each: none). WP5b edited no file WP5a owns outright (`mcp_server/prompts.py` and the `tbox.py` loader hunks are WP5b's; `tbox.py` is shared by the scope's rule).

Every shared-file hunk by WP5a:

| File | Hunk | Rule |
|---|---|---|
| `scripts/check.sh` | the header line about the fast tier's time and `step "tests"` becomes `uv run --frozen --all-packages pytest` (both WP5a-F1); new `step "vocabulary ..."` (U6) | WP5a only: met |
| `pyproject.toml` | WP5a: none in the range (`dependencies = []` becomes the pySHACL pin: WP5b-U0) | WP5a in U1 (the file had nothing for WP5a to add); WP5b's line only: met |
| `packages/scat-tools/pyproject.toml` | `dependencies = ["byoo", ...]` and `[tool.uv.sources] byoo = { workspace = true }` (U1) | WP5a (U1) only: met |
| `src/byoo/__init__.py` | `from byoo import process` and `__all__` (U1); `domain` in `__all__` is WP5b's | met |
| `glossary.yaml` | one block appended at the end (U7); 50 lines with its comment | append-only, one block: met |
| `baselines/scat-tools.md` | `Passed: 5741` to `5746`, `Total: 5767` to `5772`, two dated sections (U2, U3) | the scope says "not edited"; the ACE's rule of 14:12 requires it: deviation by the ACE's rule |
| `tbox.py` | (U3) `from scat_tools.process.status import NO_STATUS_TYPES, STATUS_SCHEME`; the literal `NO_STATUS_TYPES = frozenset({INDEX_TYPE, LINK_TYPE})` becomes `NO_STATUS_TYPES = _status.NO_STATUS_TYPES`; the `statuses` read in `parse` becomes `STATUS_SCHEME.values` | the status seam only: met |
| `mcp_server/server.py` | (U5) the two assistant refusals in the status-setting wrapper (`if status == "done"`, the move-out-of-done check) removed; the wrapper asks the base | status wrapper only (6 hunks: two imports, a helper beside `_OWN`, and the status tool inside `build`): met |
| `uv.lock` | regenerated at the merge gate by the PM (U1 and WP5b-U0) | PM's: met |

MET.

### R-15: traceability

```
$ uv run --all-packages pytest tests/process/test_trace.py -q
6 passed in 0.16s
```

The test reads the element list and the RR list from the scope (so they cannot drift), and requires each PC id to be named by a test function name or docstring and each RR by a function name, and each module of `src/byoo/process/` to name elements in its docstring. Weaknesses (flagged by reviewers, read in `test_trace.py`): a PC id is satisfied by any docstring naming it, including one that only mentions it in passing; the test counts that an id is named, not that the named element is exercised; it excludes itself from the scan. The PC list is the table's text, so an id added to the scope table is demanded. MET, with those limits.

### R-16: F-2 settled and wired

```
$ grep byoo packages/scat-tools/pyproject.toml
dependencies = ["byoo", "pydantic", "PyYAML", "rdflib"]
byoo = { workspace = true }
$ grep -rn scat_tools src/byoo | grep -i import          (no output)
$ uv lock --check ; echo $?
Resolved 76 packages in 53ms        0
```

MET.

### R-17: the package's own gates

`./scripts/check.sh --full` rc 0 and `./scripts/check.sh` rc 0 (outputs under R-1). The lint, format and attribution steps pass; the member's lint and format pass. No AI-attribution line in the commits of the branch (the attribution step reads `origin/main..HEAD`). MET.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 | MET | `src/byoo/process/`: `admissibility.py assembly.py detect.py guard.py ontology.py permission.py port.py refusal.py stage.py status.py` and `__init__.py`; 1256 lines added in the range; each module's docstring names its PC elements (R-15) |
| D-2 | MET | `scat_tools/process/{__init__,instance,port,readers,status}.py`; the edits are in the R-14 table; the replaced constants are removed (list below) |
| D-3 | MET | `tests/process/test_pairing_permissions.py` (8 cases) and the pairing in `test_stage_engine.py` |
| D-4 | MET | R-2 |
| D-5 | MET | R-10; one test per RR in scope |
| D-6 | MET | `uv run pytest tests/process -q`: 171 passed (23 admissibility, 32 assembly, 16 guard and permission, 2 independence, 8 pairing, 7 port, 17 + 10 + 9 + 7 SCAT instance, 23 stage engine, 11 structures, 6 trace) |
| D-7 | MET | this file; `WP5a-decisions.md` is the PM's, not edited here |
| D-8 | MET | glossary block below; wiring in the shared files per R-14 |

## The removed constants and code (list, with the replacement)

Found by diffing the module-level names of the owned SCAT modules between `b9a881fc` and `HEAD`; for each, `grep -rnw` over `packages src tests scripts` proves no reader of the old home remains.

| Removed | File | Replaced by | Unit |
|---|---|---|---|
| `STAGE_TOOLS` | `mcp_server/stage.py` | `scat_tools.process.instance.STAGE_TOOLS` | U4 |
| `READING` (eight reading tools) | `mcp_server/stage.py` | `instance.READING`; the always-admissible set of the instance | U4 |
| `_stages_of`, `_pick_transition`, the coded refusals for a tool out of stage and for a stage move | `mcp_server/stage.py` | the engine (`byoo.process`: `StageEngine.resolve_move`, `Admissibility`); `_resolve_move` is the SCAT adapter's one call | U2, U4 |
| `NARRATIVES_DONE`, `narratives_done`, `READERS` (definitions) | `mcp_server/detects.py` | `scat_tools.process.readers` (`NARRATIVES_DONE`, `narratives_done`, `REGISTRY`); `detects.py` re-exports the names and `evaluate` calls `REGISTRY` | U2 |
| the literal `NO_STATUS_TYPES = frozenset({INDEX_TYPE, LINK_TYPE})` and the status-set read from the TBox graph | `tbox.py` | `scat_tools.process.status.NO_STATUS_TYPES` and `STATUS_SCHEME.values` through the seam (`tbox.NO_STATUS_TYPES` is kept as a name) | U3 |
| the coded `done` locks (`if page.status == "done"` in four places) and the `rewrite_pages` check | `ops/edges.py`, `ops/statement.py`, `ops/merge.py` | the instance's admissibility entries and exemptions, asked of the base (`ops` call `refuses_status` and `keeps_status`) | U4 |
| `_done_refusal(page, errors)` and the in-line `status == "done" and page.status != "done"` check | `ops/status.py` | `_gate().guard(...)`; the guard function `_done_check`; `_done_refusal(page, found, errors)` renders the base's refusal into the old text | U5 |
| the assistant's two status refusals | `mcp_server/server.py` | two permission rules in the instance, enforced by the base | U5 |
| `SEVERITY` table | `checks/problem.py` | WP5b's `checks/rules.ini` (listed here because it is in the same diff; not WP5a's) | WP5b |
| `plan_move`, `MovePlan` (the base's names) | `src/byoo/process/stage.py` | `resolve_move`, `ResolvedMove` | U7 |

Kept, with the reason: `UNKNOWN` in `mcp_server/stage.py` is now an alias (`UNKNOWN = process_instance.UNKNOWN`) because other code still reads `stage.UNKNOWN`.

Dead names that were already dead before the carve, so not removed here (outside the scope of a no-behaviour-change cleanup): `_NO_FORM` in `mcp_server/stage.py` (one use, its definition; also dead at `b9a881fc`), `set_stage_doc` (no caller anywhere; same), `_words` in `guides/__init__.py` (no caller; same).

Method: a script took every module-level constant, function and class of the owned modules and counted whole-word uses across `packages`, `src`, `tests`, `scripts`; the names with no use other than their definition are the three above.

## Definitions

- **Good enough, first bullet** (R-1 to R-17 met, each check run, output kept): R-5 and R-6 are PARTLY, the rest MET. See each.
- **Second bullet** (constants removed or listed with a new home): the list above. The one expected remainder, status words in WP5b's modules, is real: `checks/ctx.py:101,145` and `tbox.py:208`, for part (c). Beyond it, three in WP5a's modules (R-6).
- **Third bullet** (every changed SCAT test listed with a reason): the table under R-1.
- **Fourth bullet** (the ACE's own run at the merge commit): not done by this review; it is the ACE's step.
- **Definition of done:** needs the open flags below resolved or accepted and the supervisor's recorded acceptance. Not claimed.

## Contract gaps and amendments proposed during the package

Facts found by the units' reviewers and by this review. None changed a contract document.

1. **PC-22 and PC-25: `from_status`, `remedy`, `detail` are not in the contract text.** `PermissionRule` (`ontology.py`) has `from_status` (the status a change leaves) and `remedy` (what to do instead, for the pairing's wording); `Refusal` carries `detail` (the rule that refused, or what a guard returned). PC-22's text lists role, action, optional status, optional stage, allow or deny, reason, enforcement mode; PC-25 lists what was found, where and what is required. SCAT's second assistant refusal (never move a page out of `done`) needs `from_status`; the two others carry the pairing's wording. Candidate: amend PC-22 and PC-25 to say so.
2. **Assembly accepts repeated names.** Verified by running `assemble` on an ontology with two roles named `r`, two stages `a`, and two actions `x`: returned unchanged, no rejection. The contract's RR list has a reason for repeated transition ids (RR-2) and repeated status values (RR-14), none for roles, stages or actions. Candidate reasons, not in the contract.
3. **Guard names are not validated at assembly (RR-51, part (c)).** Verified: a transition naming the guard `no-such-guard` is accepted by `assemble`; an unknown name is a `KeyError` at the first decision (`test_pc20_a_change_unknown_guard_name_is_a_key_error`). RR-51 (a guard naming a check that does not exist) needs the domain ontology, so it belongs to part (c); the registry check of the name alone (RR-10's counterpart for guards) has no RR.
4. **PC-13 says an action declares "whether it can run in plan mode".** `Action` has no such field (`effect` and `attribution` only): part (c) with PC-30.
5. **RR-13 is stricter than the contract.** The contract: a status set with no named least element, or whose least element is not a member, is rejected. The code: `declared_least` is optional (none is accepted), and a declared one is rejected when it is not the first value of an ordered set (`assembly.py:208`), not only when it is not a member.
6. **A scope inconsistency (R-5 against R-10):** R-5 asks for rejection at assembly of a predicate that moves state; RR-11, its reason, is withdrawn (C-9).
7. **Weak or limited tests flagged by reviewers:** `test_trace.py` counts a PC id named by any docstring (R-15); `tests/domain/test_no_vocabulary.py` (WP5b) is a fixed word list; the vocabulary script scans only `src/byoo/`, so the test pairings are not checked by it; the `tests/process/golden/*.json` files were captured from the pre-carve code and then compared, so they hold the old text, as intended.

## Records stale in the scope

- R-1 and "Precondition": "5767" and "5741 passed" are the record at `ae1ba7d`. The suite now judges 5746 passed, 26 skipped, 5772 total, by the ACE's rule of 14:12 (baseline +4 in U2, +1 in U3).
- The shared-file table: `baselines/scat-tools.md` "not edited" is superseded by the same rule.
- "Process elements in scope" and R-5: RR-11 withdrawn by C-9, so the assembly clause of R-5 does not exist.
- Unit split default 2: "U6 ... the trace test"; the trace test reads the scope file, so editing the tables of the scope changes what it demands.
- `scripts/check.sh` header says the fast tier is "about 75 seconds"; the root tests took 189 s in the fast-tier run above and 94 s in the first step of `--full` (the two ran on the same machine at different load).

## CI on `dev`

```
$ gh run list --branch dev --limit 5
completed success  WP5c/d/e scopes: edits per the ACE's decisions                        CI dev push 8m43s   (770df442)
completed success  WP5c, WP5d, WP5e scopes approved by the ACE under the mandate          CI dev push 11m21s  (4a632f5b)
completed success  WP5e-scope: draft scope of work (awaiting ACE approval)                CI dev push 8m26s
completed success  WP5b accepted by the ACE                                               CI dev push 8m28s
completed success  WP5a-F1: root tests run with the workspace members installed ...       CI dev push 10m5s
```

Green. Earlier runs at `5b93c2b3` and `56a6e24b` (WP5b) failed: WP5a-F1 fixed it. No run exists for the U7 branch (not pushed).

## Open flags

1. **R-6 grep (three literals in WP5a modules):** `ops/status.py:167` and `ops/edges.py:82` (the status a remedy tells the person to set) and `ops/status.py:189` (`status != "done"`). Choose: accept as user-facing wording and a behaviour-identical comparison, or have a later unit read them from the instance.
2. **`PLAN_WITHOUT_PERSON`** stays in `BASE_NAMES`: the contract's own word (PC-30). Part (c) builds PC-30; the exemption goes then or the kind gets a name without the word.
3. **R-5's assembly clause** (above): amend the scope text or accept the C-9 base test.
4. **Three already-dead SCAT names** (`_NO_FORM`, `set_stage_doc`, `_words`) were left.
5. **The contracts check forbids adding the terms it proposes.** `docs/contracts/check.py` (R-11) fails when `glossary.yaml` already has a term listed in `traceability.md`, "Proposed glossary additions". The base's code uses `refusal`, which is on that list, so it is not in WP5a's glossary block (the first attempt failed `check.sh`: "`refusal` is already in glossary.yaml"). Terms the code uses that the contract list leaves for the ACE: `refusal` (sense in `traceability.md`).
6. **The ACE's own run of `scripts/check.sh --full` at the merge commit** is the ACE's step (scope, good enough).
7. Contract gaps 1 to 5 above are amendment candidates; none is recorded as an amendment.

## Glossary terms added

One block appended to `glossary.yaml` (comment line "WP5a: terms the base's process code uses"), 22 terms, each in the sense the code gives it, with the `PC-n` it comes from: stage, unrecorded stage, transition, predicate, detect, reader function, decider, status, status scheme, status-bearing type, status change, action, admissibility table, exemption, always-admissible set, guard, role, machine role, permission rule, enforcement mode, attribution, state port. Not added: `refusal` (item 5 above), and the terms the file already defined (`admissible action`, `policy`, `mechanism`, `pairing`, `assembly`). The file parses (`yaml.safe_load`: 38 keys) and the contracts check is green.

## Recommendation

For the ACE to weigh, not an acceptance: R-1 to R-4, R-7 to R-17 and D-1 to D-8 are met on the evidence above; R-5 and R-6 are PARTLY for stated reasons that are about the scope's wording and three literals, none a behaviour change. Flags 1, 3 and 5 need a call.
