# TQ1: test-suite audit

Read-only audit of the gate tree at `82307f98` (dev plus the WP8-CI1 units and M). Spec: the 24 Dec 07:57 row of
`work-packages/WP8-decisions.md`, with FW-38 (ACE order 11:50) and the ACE's addition on hard-coded expected sets
(class 2b). Produced by the TQ1 audit agent, 24 Dec 2026.

The tree was read, and collected once (`uv run --frozen --all-packages pytest --collect-only -q`): **37,118 cases**
in 490 Python files under `tests/` (9,552 cases in `tests/surface/`; the spec's 9,853 / ~9,880 was counted on a
different head or with another scope). No test was run, so no mutant was run either: the mutants named below are the
guard each unit must show, killed before and after its refactor.

How counted: the scripts and their raw hit lists are kept in the audit scratch folder `tq1/`:
`count.py` (regex scan of every line of `tests/**/*.py`, comment lines skipped; one `<class>.txt` per pattern),
`sizes.py` (classes the size literals by role and by the named limit they equal), `state.py` (AST scan, so the text of
child scripts is not counted), `families.py` (groups the collected ids by function and by name rules), the greps for
class 2b (`2b_range_sets.txt`, `2b_literal_id_sets.txt`), and the collection output `collect.txt` / `ids.txt`.
Counts are lines (or cases) and files; a regex count is an upper bound on true defects unless the section says it was
judged by reading.

## Summary

| # | Class | Count (how) | Proposed shared fixture or constant (home) | Units | Changed lines (rough) |
|---|---|---|---|---|---|
| 1 | Duplicated harness code | 113 files start processes (214 lines); 93 files run their own `sys.executable` child, 49 of them parse one JSON line; 84 runner functions in 65 files; ~20 own memory-watcher loops; 5 copies of `worker_cap`; 16 files make their own temp dirs, 6 with `mkdtemp` never removed | `tests/support/child.py`: `run_child(...)`, `WATCHER`; `worker_cap` imported from `pool_support`; `tmp_path_factory` | 4 | ~2,000 in ~75 files |
| 2 | Sizes not from a named limit | 759 literals on 651 lines in 125 files (regex: ints >= 10,000, `_`-grouped, `10**n`, `1<<n`, `n*1024`); 612 of them are sizes (not dates, code points, seconds or huge-int values), in 113 files; 525 equal a named product limit or a small multiple of one | `tests/support/sizes.py`: role constants written from product limits, `over(limit, by=1)`, `text_over(limit, factor)` | 2 | ~900 in ~113 files |
| 2b | Expected sets not from a source | 12 sites in 9 files (judged by reading): 7 id sets built from `range` literals, 5 registry counts; `tests/architecture/test_future_work_record_rows.py:207` among them | `tests/support/records.py`: `declared_ids(path, prefix)` reading a ledger line in the record | 1 | ~150 in ~9 files plus the records |
| 3 | Tests of the OS or a library | 51 candidate lines in 16 files (regex); judged by reading: 12 sites in 8 files assert the platform, not byoo | `tests/support/platform.py`: `rss_bytes(pid)`, `processes_with(text)`, `was_killed(returncode)`, `PATH_MAX`, `os_error_for(path)` | 1 | ~250 in ~10 files |
| 4 | State that crosses files | 24 module-level `sys.path` edits in 21 files (AST); 7 `functools.cache` on helpers shared by files; 13 module-level registries filled at import in 6 files; 6 temp dirs made and never removed; 1 `global` set by a fixture; 1 bare `os.chdir` | `pythonpath` set once in `pyproject.toml`; explicit session fixtures in the folder's `conftest.py` | 1 | ~350 in ~30 files |
| 5 | Near-duplicate families | 8 families hold 28,470 of 37,118 cases (77%) in 712 parametrised functions; in `tests/surface/`, 6,693 of 9,552 | `tests/support/hostile.py`: `HOSTILE_TEXTS`, `IMPOSTORS`, `grid(sites, values)` | 3 | ~1,500 in ~55 files |
| 6 | Machine-dependent thresholds | 22 wall-clock assertions in 12 files; 3 RSS-number assertions plus 19 child memory ceilings written 6 ways; ~150 literal timeouts in 83 files (harness and product mixed); worker counts in 6 places | `tests/support/budgets.py`: `CHILD_CEILING`, `seconds(base)`, `TIME_SCALE` | 2 | ~500 in ~90 files |
| 7 | Missing pins (FW-38 kind) | FW-38 (2 quote twins and a trailing backslash) and 4 more found by reading, each with no pin by grep | `tests/support/pins.py`: `pin_table(fn, cases)`; one pin file per pattern | 1 | ~200 in ~5 files |
| | **Total** | | | **15** | **~5,850** |

Units are one class each, about 600 changed lines or fewer. The guard for every unit: the set of collected ids is the
same before and after (`--collect-only -q` diffed), the assertions are the same text or the same comparison against a
derived value equal to the old literal, and each refactored test kills its named mutant both before and after.

## 1. Duplicated harness code

**What:** each file writes its own child-process starter (build a script string, put `tests/support` on its path, run
`sys.executable -c`, parse the last JSON line, map a timeout or exit code to a message), its own memory watcher
(a daemon thread polling `own_peak_bytes()` and calling `os._exit` above a ceiling), its own worker cap, and its own
temp directories. The reading `own_peak_bytes` is already shared (24 files use it, guarded by
`tests/support/test_own_peak_everywhere.py`); the loop around it is not.

**Counts:** `1a_process.txt` 214 lines / 113 files; `1d_child.txt` 175 lines / 100 files; runner definitions
`1_child_runner_defs.txt` 84 in 65 files; 6 files use `pool_support`, 8 use `surface_child.run_case`, the rest roll
their own; watcher loops (`def watch` / `def _watch` with `os._exit`) in about 20 files; `worker_cap` copied in 5
files; `1c_tempfile.txt` 19 lines / 16 files.

**Examples:**
- own child plus watcher: `tests/surface/test_codec_presize.py:33` (path edit), `:38` (watcher, ceiling `1 << 30`), `:79` (`_child`); `tests/step/test_step_version_shared.py:49` (watcher, ceiling 1000 MB), `:63` (`in_child`).
- own child plus `ps` polling as a watcher: `tests/step/test_shared_parts.py:191` (`_rss_mb`), `:198` (`RSS_LIMIT_MB = 900`).
- copied worker cap: `tests/ant/test_locality_ant.py:76`, `tests/domain/test_locality.py:70`, `tests/domain/scat_differential.py:308` (same docstring as `tests/support/pool_support.py:59`).
- own temp dirs never removed: `tests/domain/domain_matrix_cases.py:56` (at import), `tests/domain/scat_differential.py:330`, `tests/shown/shown_sites.py:883`.

**Fixture:** `tests/support/child.py`

```python
WATCHER: str  # prelude text: starts the watcher thread on own_peak_bytes with CHILD_CEILING
@dataclass(frozen=True)
class ChildResult: outcome: str; data: dict | list | str | None; stderr: str; returncode: int; seconds: float
def run_child(code: str, *, args: Sequence[str] = (), timeout: float | None = None,
              ceiling: int | None = None, paths: Sequence[Path] = (), env: Mapping[str, str] | None = None) -> ChildResult
```

`outcome` is one of `ok`, `timed out`, `over the ceiling`, `exit <n>`, `no JSON line`, with the message each file
now writes by hand. `worker_cap` copies are replaced by `from pool_support import worker_cap`; `mkdtemp` by
`tmp_path` / `tmp_path_factory` (a session fixture where a corpus is built once).

**Refactor and guard:** the script text each test sends stays its own (only the boilerplate goes); the assertion on
the outcome stays. Mutant per refactored test: the product check the child exercises, removed. Examples:
`byoo_surface/forms.py:556` `if extra > NODES` to `if False` (test_codec_presize sees `written` where it wants
`refused`); `byoo/step/state.py` `_SHARED = 1024` to `10**9` (test_step_version_shared sees the child pass its
ceiling). For worker caps: `pool_support.worker_cap` returning 64 (test_worker_cap fails).

**Units:** U1a `child.py` and its tests plus the ~20 watcher files (~550); U1b-d the remaining child starters by
folder (surface; step and shown; domain, process, assembly and the rest), ~450 each, with the 5 `worker_cap` copies
and the 6 `mkdtemp` sites in U1d.

## 2. Sizes not derived from a named limit

**What:** sizes written as bare numbers with no stated relation to the limit they test. The most common:
`10**6` (120), `100_000` / `100000` (96), `10**5000` (48), `1_000_000` (34), `10**9` (23), `10_000` (21),
`1 << 30` (15), `200_000` (8). Small literals (under 10,000 and not grouped) were not counted, so e.g. `"x" * 129`
for a 128 limit, `range(3990, 4001)` around a 4000 bound and `"x" * 5000` for a path are extra.

**Counts:** `2_sizes.txt`, `2_sizes_classified.tsv` (each literal: kind by its line, and the named limit it equals),
`2_sizes_only.tsv` (612 sizes), `2_limits_named.txt` (the product and platform limits found by AST). A numeric match
is not proof of intent: each unit names the limit by reading the test.

**Examples and the limit each should derive from:**
- `tests/assembly/test_declared_kinds_shapes.py:56`, `tests/coupling/test_bounded_texts.py:44` `"x" * 10**6`: a text far past every shown bound: `250 * byoo.shown.TEXT_BOUND` (equal to 10**6).
- `tests/step/test_scope_shared.py:430` `["v"] * 200_000`: past `byoo.shown.SORT_CAP` (`2 * SORT_CAP`).
- `tests/surface/test_codec_presize.py:26` `LIMIT = 100_000` and the refusal text with `100000` in it: `byoo_surface.forms.NODES`.
- `tests/shown/test_bounded_hostile.py:346` `range(3990, 4001)`: `range(TEXT_BOUND - 10, TEXT_BOUND + 1)`.
- `tests/step/test_records_port_content.py:2300` `1 << 20000`: past `byoo.step.canonical.INT_BITS` (14284); the 10**5000 sites: past `byoo.shown.INT_DIGITS` (4300).
- `tests/step/test_status_field.py:409` `"x" * 128`: `byoo.process.ontology.STATUS_FIELD_LENGTH`.
- others found: `bounded.NODES` (10_000), `bounded.REFUSAL_BYTES` (52_000), `mcp.settings.KEY_GRACE_CAP` (86400), `layer.store.CALL_VALUES_MAX` (10**9), `stores.git.ARG_TOGETHER` / `OUTPUT_CAP` (multiples).

**Fixture:** `tests/support/sizes.py`

```python
FAR_OVER_TEXT = 250 * shown.TEXT_BOUND          # 10**6: a text past every shown bound
PAST_INT_DIGITS = 10 ** (shown.INT_DIGITS + 700) # 10**5000
def over(limit: int, by: int = 1) -> int: ...     # limit + by
def text_over(limit: int, factor: int = 2, char: str = "x") -> str: ...
```

The value of each constant is the old literal, written from the limit; a test that means "this limit" imports the
product constant itself.

**Refactor and guard:** values equal the old literals (the own test of `sizes.py` pins each), so every assertion is
unchanged. Mutant: the comparison at the limit moved (`>` to `>=` at `forms.py:556`, `shown.py:222`): killed before
and after; and with the limit itself moved (`TEXT_BOUND` 4000 to 4001), a test written from the limit follows it
instead of pinning the old number.

**Units:** U2a step, shown, records (~450); U2b surface, assembly, coupling, domain, process and the rest (~450).

## 2b. Expected values not derived from their source (hard-coded expected sets)

**What (added by the ACE):** a test that checks a parser reads the whole of a record holds the expected whole set as
a literal: a `range` of ids or a count. When the record changes (ids removed, rows added), the test must be edited
with a carve-out instead of the record saying so. The case in hand:
`tests/architecture/test_future_work_record_rows.py:207`, `assert {f"FW-{n}" for n in range(1, 34)} <= ids` in
`test_the_sources_yield_the_whole_expected_set`; on branch WP6e-amend it gains a carve-out for four removed ids.

**Counts (judged by reading the greps `2b_range_sets.txt` and `2b_literal_id_sets.txt`):** 12 sites in 9 files.
- id sets from `range` literals, 7 sites in 5 files: `tests/architecture/test_future_work_record_rows.py:207` (and `R6F-obs-{n} for n in range(1, 6)` in the same test); `tests/coupling/test_trace.py:97`, `:99`, `:100` (with a carve-out `- {"RR-23"}`); `tests/coupling/test_validate.py:64`; `tests/ant/test_oracle.py:195`; `tests/ant/test_alignment.py:204`.
- registry counts, 5 sites in 5 files: `tests/coupling/test_trace.py:102` (`len(ids) == 10 + 4 + 14 + 45`), `tests/domain/test_locality_docs.py:48` (32), `tests/domain/test_locality_neighbours.py:147` (18), `tests/domain/test_locality_declaration.py:204` (32), `tests/domain/test_real_loader.py:702` (31).
- Not counted: about 25 assertions that a given input yields a given set of findings (e.g. `tests/assembly/test_check2.py:282` `== {"RR-30", "RR-31", "RR-32", "RR-47"}`): those are per-case expectations, not a whole-registry set.

**Why not simply derive from the parsed source:** the literal is the independent oracle that catches a parser
dropping rows; deriving the expected set from the same parser would make the test pass whatever it reads.

**Fixture:** `tests/support/records.py`

```python
def declared_ids(path: Path, prefix: str) -> frozenset[str]: ...
    # reads the record's one ledger line, e.g. "Issued: FW-1 to FW-38. Withdrawn: FW-a, FW-b, FW-c, FW-d."
    # with a regex of its own, independent of the parser under test
def table_ids(text: str, prefix: str) -> frozenset[str]: ...   # every `prefix-n` token in a table's first column
```

Each record whose ids a test enumerates (the future-work register, the coupling scope's CC/AX/RR list, the ANT
decisions AD-n, the locality rule tables) states its issued range and its withdrawn ids in one ledger line; the
test asserts `parsed == declared_ids(...)` both ways. Removing an id is then a record edit (the ledger line), never a
test carve-out. Where a record cannot carry a ledger (a scope already approved), the expected set is
`table_ids(text, prefix)`: a second, simpler reading that does not share the parser's regex.

**Refactor and guard:** the same assertions (subset and equality), against the derived set; the ledger line's own
value equals today's literal at the time of the change. Mutants: the parser's row regex narrowed
(`\| \[?(FW-\d+)\b` to `\| (FW-\d+)\b`, which drops linked rows, at `test_future_work_record_rows.py:76`) and one row
of the register deleted: both killed before and after. For the counts: a rule removed from the locality table is
killed by the ledger, as by the literal today.

**Unit:** U2c (~150 test lines, plus one ledger line in each of about 5 records; records-only edits need the owning
package's approval where the record is approved).

## 3. Tests of the OS or a library rather than byoo

**What, judged by reading the 51 regex hits (`3_os.txt`):** 12 sites in 8 files hold the platform's behaviour as the
expected value: an `errno` the OS chooses, a path length the OS refuses, `ps` output, or the signal a child died by.
Not counted as defects: `tests/surface/test_spawned_argv_bounded.py` and `test_git_argv_bounded.py` (they hold byoo's
own arguments to a named limit), `test_start_review.py` and `test_parent_replay_platform_errors.py` (they build the
`OSError` and test byoo's mapping of it).

**Examples:**
- `tests/domain/test_domain_errors_kept.py:44` and `:50` (`errno.ENOENT`, `errno.EISDIR`), `:55` (`"/" + "x" * 5000` expects the OS to refuse a path of that length).
- `ps`: `tests/step/test_shared_parts.py:193` (rss), `tests/surface/test_git_timeout.py:414`, `tests/surface/test_git_timeout_hardening.py:177`, `tests/domain/test_worker_cap.py:474`.
- signals: `tests/surface/test_git_timeout.py:89` (`-SIGTERM` or `-SIGKILL`), `tests/surface/test_git_timeout_hardening.py:142`.

**Fixture:** `tests/support/platform.py` (beside `platform_limits.py`)

```python
PATH_MAX: int                      # os.pathconf("/", "PC_PATH_MAX")
def os_error_for(path: Path) -> OSError: ...       # what open() raises here for the same path
def rss_bytes(pid: int) -> int: ...                # /proc/<pid>/status VmRSS on Linux, ps elsewhere, in one place
def processes_with(text: str) -> list[int]: ...    # pids whose command line holds text (not this process)
def was_killed(returncode: int) -> bool: ...       # ended by a signal, whichever
```

**Refactor and guard:** the assertion becomes "byoo's error is the error the platform gives for the same call"
(`(type, errno, filename)` equal to those of `os_error_for(path)`), so the check that byoo passes the error through
stays and the platform's choice is not hard-coded; `"x" * 5000` becomes `"x" * (PATH_MAX + 1)`. Mutants:
`load_domain` wrapping the `OSError` in a `ValueError` (killed before and after); the store's kill of a hung git
removed (the stray-process test still sees the process).

**Unit:** U3 (~250).

## 4. State that crosses files

**What:** the suite runs whole in one process (the root `conftest.py` already gives back logging and warnings state,
after WP7-T1). What still crosses files:
- `sys.path` edited at import: 24 sites in 21 files (`4_syspath_module_level.txt`), 11 more inside functions (`4_syspath_in_function.txt`); the first file imported decides which copy of a kit a later file gets, which is why `tests/test_unique_test_basenames.py` exists. Examples: `tests/test_bounded_everywhere.py:41` and `:46`, `tests/ant/test_locality_ant.py:59`, `tests/domain/scat_probe_corpus.py:27`.
- caches on helpers imported by more than one file (`4_lru_cache_on_test_helper.txt`, 7): `tests/assembly/declared_flags_support.py:622` `@functools.cache outcomes` (imported by two test files; a cached timeout message is replayed to every later test), `tests/factors/factors_static.py:75`.
- registries filled at import (`4_module_mutable.txt`, 13 in 6 files): `tests/domain/test_bounded_texts.py:140` `REGISTRY = {}`, `tests/process/engine_matrix_a14e.py:140` `CASES = {}`.
- temp dirs made and left (also class 1): `tests/domain/domain_matrix_cases.py:56` (module level, shared by its importer).
- `global` set by a fixture for forked workers: `tests/domain/test_locality.py:202`; bare `os.chdir`: `tests/scat_records/test_check_findings.py:308`.
- No environment writes outside `monkeypatch` were found (`4b_env.txt`, 0).

**Fixture:** `pythonpath = ["tests/support", "tests/surface", "tests/shown", ...]` in `[tool.pytest.ini_options]`
(one place; children get the same list from `child.py`), and explicit fixtures: `outcomes` as a session fixture in
`tests/assembly/conftest.py`; registries as functions returning a `MappingProxyType`; `BASE_STATE` passed through
`pool_support`'s initialiser; `monkeypatch.chdir`.

**Refactor and guard:** same assertions; add one guard test (AST) that no test module edits `sys.path`,
`sys.modules` or `os.environ` at import. Mutant: a second copy of a kit module put on the path with one behaviour
changed: the guard and `test_unique_test_basenames.py` both fail. For the cache: `outcomes` returning the first
group's result for every group (killed by the per-group assertions before and after).

**Unit:** U4 (~350).

## 5. Families of near-duplicate cases

**Counts:** `families.py` over `ids.txt`; `5_families.txt` lists each family's largest functions. Rules are name
regexes applied in order, so the split is approximate (a function is in the first family it matches).

| Family | Cases | Functions | Files | In surface | What varies |
|---|---|---|---|---|---|
| F1 exact kinds: a value not exactly of the declared kind is one reason at its place, no method of it run | 9,061 | 228 | 69 | 628 | impostor (subclass of str/int/..., hash or eq that raises, None, wrong type) x field or site |
| F2 bounded echo: a reason or message that shows a caller's text is one bounded printable line | 6,371 | 161 | 28 | 1,041 | hostile text (long, newline, escape, NUL, bidi, surrogate) x rule or site |
| F5 shared parts: a value with shared parts gets the answer of the walk of every place | 4,811 | 63 | 11 | 3,184 | random seed x size of a small shared-structure value |
| F6 unambiguous version or digest | 2,493 | 86 | 29 | 148 | random state pairs (seed) x where the differing part sits |
| F3 hostile through a driver or probe | 2,468 | 89 | 23 | 1,103 | producer or setting x hostile value |
| F4 replay or differential over a matrix | 1,285 | 13 | 6 | 0 | matrix cell (engine x call x value) |
| F8 port content predicate | 1,257 | 51 | 1 | 0 | text x predicate (store and port agree) |
| F7 faithful forms: a text reads back equal through each reader | 724 | 21 | 7 | 589 | alphabet and length x reader (SCAT, ANT) x key or value |

Largest single functions: `tests/assembly/test_declared_name_kinds.py:127` (1,914 cases),
`tests/surface/test_shared_structure.py:699` (1,800), `tests/test_bounded_everywhere.py:311` (1,087),
`tests/assembly/test_echo_sites.py:742` (1,056), `tests/process/test_process_bounded_texts.py:755` (630).

The duplication is in the catalogues more than in the cases: 101 hostile or kind catalogues are defined at module
level (e.g. `tests/records/test_command_boundary.py:67`, `tests/step/test_scopes.py:585`,
`tests/surface/test_echo_bounded.py:45`, `tests/shown/shown_hostile.py:274`) and 138 subclasses of a builtin kind are
defined in 54 files.

**Fixture:** `tests/support/hostile.py`

```python
HOSTILE_TEXTS: Mapping[str, Callable[[], str]]       # one catalogue, ids kept as today
IMPOSTORS: Mapping[str, Callable[[type], object]]    # subclass of the kind, hash raises, eq raises, ...
def grid(sites: Mapping[str, Any], values: Mapping[str, Any]) -> list[pytest.param]  # ids "site-value"
```

**Refactor and guard:** files import the catalogue instead of defining it; where a file's catalogue differs, the
shared one gains the entry (union), and the file selects its subset by id so its collected ids do not change.
Mutant per family: F1 `type(x) is str` to `isinstance(x, str)` at the checked site; F2 the control-character
replacement in `byoo/shown.py` skipped; F3 a driver's bound removed in one producer.

**Units:** U5a the catalogue and the F1 files (~550); U5b the F2 files (~500); U5c the F3 and F7 files (~450). F4,
F5, F6 and F8 vary seeds or matrix cells and share little code; they are not refactored, only offered for pruning.

## 6. Timing or memory thresholds that depend on the machine

**Counts:** wall-clock assertions `6_time_asserts.txt` 22 in 12 files; memory assertions `6_mem_asserts.txt` 3;
child ceilings written six ways (`1 << 30`, `> 1000` MB, `RSS_LIMIT_MB = 900`, `RSS_LIMIT_MB = 250`,
`CEILING = 512 * 1024 * 1024`, `20 * 10**6`) in 19 sites; `6b_timeout.txt` 292 lines / 83 files (about 150 literal
`timeout=` values; some are the product's own git or handshake timeouts, not harness limits; not separated);
worker counts `6d_workers.txt` (5 copies of the cap, each also capped by `os.cpu_count()`).

**Examples:**
- `tests/surface/test_oidc.py:400` `assert took < 0.2`; `tests/surface/test_git_timeout_hardening.py:143` `took < 2.3`; `tests/assembly/test_check2_target_list.py:190` `took < 10` for 100,000 members; `tests/surface/test_readiness_isolation.py:173` `< 0.3`.
- `tests/step/test_step_version_shared.py:31` `RSS_LIMIT_MB = 250` and `:133`; `tests/surface/test_surface_call_cap.py:107` `peak <= 20 * 10**6`; `tests/surface/test_exact_kinds.py:39`.
- `tests/domain/scat_differential.py:372` `min(worker_cap(), os.cpu_count())`.

**Fixture:** `tests/support/budgets.py`

```python
TIME_SCALE: float          # BYOO_TEST_TIME_SCALE, default 1.0 (CI may set 2 or 3)
def seconds(base: float) -> float: ...   # base * TIME_SCALE
CHILD_CEILING: int = 1 << 30            # the one ceiling a watcher stops at
def held_under(base_bytes: int) -> int: ...  # a memory budget above the measured start (own_peak)
```

**Refactor and guard:** with the scale at 1 every bound is the old number, so the assertions are the same; slower
machines set the scale, not the test. Ceilings become `CHILD_CEILING` or a named fraction of it. Mutant: a linear
product step made quadratic (e.g. the possessive `*+` in `_REPR`, `byoo/step/state.py:207`, made backtracking): the
time and peak tests still fail at scale 1 and at scale 3.

**Units:** U6a `budgets.py` and the wall-clock and memory sites (~300); U6b harness timeouts (~200).

## 7. Missing pins (the FW-38 kind)

A pattern alternative or an escape whose mutants survive because no test pins the output on the edge case. Found by
reading the 26 `re.compile` patterns in `src/` and `packages/` and grepping the tests for the edge input. No mutant
was run; each unit runs its mutant first.

- **FW-38 (issue #20):** `_REPR` in `src/byoo/step/state.py:207`. No test pins a quoted member holding an escaped quote: `version_text({"k": '{"a\\"}'})`, its single-quote twin `{'a\\'}`, and one with a trailing lone backslash. Mutants: `[^\"\\]` to `[^\"]`, `[^'\\]` to `[^']`, `\\.` dropped.
- `_REPR`'s `b?` prefix of a member (`{b'a'}`, `{b"a"}`): no test with a bytes member in a set-shaped text was found. Mutant: `b?` dropped.
- `_HEX` in `src/byoo/step/records_port.py:256` (`-?[1-9a-f][0-9a-f]*`): the refusal tests (`tests/step/test_records_port_content.py:1619`) cover `0x10`, `1_0`, `zz`, the empty text and a number, not a leading zero (`"01"`, `"0"`, `"-0"`) or upper case. Mutant: `[1-9a-f]` to `[0-9a-f]` (two texts for one integer would be read).
- `_MARKER` in `src/byoo/bounded.py:63` (`and [1-9][0-9]{0,17} more`): no test with `and 0 more`, `and 01 more` or a 19-digit count. Mutants: `[1-9]` to `[0-9]`; `{0,17}` to `{0,18}`.
- `LABEL` in `packages/byoo-surface/src/byoo_surface/mcp/oidc.py:221` (`{0,61}`): no test with a 63- or 64-character label. Mutant: `{0,61}` to `{0,62}`.

**Fixture:** `tests/support/pins.py`: `def pin_table(fn: Callable[[Any], str], cases: Mapping[str, tuple[Any, str]]) -> list[pytest.param]`;
one pin file per pattern, e.g. `tests/step/test_step_version_escape_pins.py`, each row the input and the exact text.

**Unit:** U7 (~200): the FW-38 pins first, then the four others, each row added with its mutant shown surviving
before and killed after.

## Pruning options for the chief engineer

Not proposed as units: each removes checks. Sizes are cases removed, of 37,118.

1. **F1 exact kinds (9,061):** the full impostor set at the one shared validator each site calls, one impostor (a subclass whose hash raises) at every other site. Removes about 7,000. Loses: a site that bypasses the shared validator and mishandles an impostor other than the one kept.
2. **F5 shared parts (4,811):** random seeds from 300 to 50 per function, the fixed edge shapes kept. Removes about 4,000. Loses: rarer random shapes; a defect that needs one of them is found later or not at all.
3. **F2 bounded echo (6,371):** at each site one combined hostile text (long, newline, escape, bidi, surrogate in one), the full grid only at the formatter in `byoo/shown.py`. Removes about 5,000. Loses: a site that handles one hazard right alone and wrong in combination (or the reverse: masking).
4. **F6 version and digest (2,493):** random pairs from 300 to 100. Removes about 1,600. Loses: rare collisions in the random space.
5. **F4 replay matrices (1,285):** once the parent engine is retired, freeze the matrix to stored expected texts. Removes the parent runs, not the cases. Loses: the live comparison if the parent changes.
6. **F3 and F2 overlap:** cases where the same producer and the same value are checked both by `tests/test_bounded_everywhere.py` and by a folder's bounded-texts file. Size not counted (needs a map of producer to site). Loses: nothing for exact duplicates.

## Rule for new tests

For the test guide; none exists yet: proposed as a new `tests/README.md` (the test guide).

1. Start a process only through `tests/support/child.py` or `pool_support`; no own watcher, worker cap or JSON reader.
2. Make files only under `tmp_path` or `tmp_path_factory`; never `tempfile` at import.
3. Write every size from a named limit (a product constant, `tests/support/sizes.py` or `platform_limits.py`), and every expected whole set from the record's ledger (`tests/support/records.py`); no bare literal of 1,000 or more, no `range` of ids.
4. Assert byoo's contract, not the platform's: no errno value, `ps` output, signal number or exec limit as an expected value.
5. Change no `sys.path`, `sys.modules`, environment, working directory or module global at import; use fixtures.
6. Take hostile values and impostor kinds from `tests/support/hostile.py`; add a new one there.
7. Use no wall-clock or memory number as a pass condition except through `tests/support/budgets.py`.
8. Pin every alternative and escape of a product pattern at its edge (escaped quote, trailing backslash, leading zero, length at the bound and one past).
9. A parametrised function of more than 100 cases says in its docstring what varies and why each case is needed.
