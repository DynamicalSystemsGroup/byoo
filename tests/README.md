# The test guide

How a new test is written here. The rules come from the TQ1 audit of the test suite
(`work-packages/WP8-TQ1-audit.md`, "Rule for new tests"); each names the shared helper that keeps it. A helper
marked *later* is not on this branch yet: it arrives with the later TQ1 unit for its class, and until then a new
test follows the rule with the nearest helper that exists.

## Rules

1. **Processes.** Start a child Python process only through `run_child` (`tests/support/child.py`) or
   `pool_support`. A test writes no watcher loop, worker cap or reader of a child's JSON line of its own: a time
   limit is `run_child(timeout=base)`, a memory stop `ceiling=` (or `WATCHER` in a script a test writes out). A
   start stays outside it only when it needs what script text cannot give: a program's own command line, an
   interpreter flag, pytest itself, a long-lived or concurrent process, or binary stdin. A test starts no thread
   of its own before a pool map or a fork; any fork with live threads shows in pytest's warnings summary
   (`filterwarnings` in `pyproject.toml`), and the gate verdicts record the count. The starts that stay outside
   it, by folder, each with its reason:
   - `tests/surface`: a program's own command line, whose exit status and output are the contract
     (`-m byoo_surface.cli` or `.mcp` in `test_cli_describe.py`, `test_cli_paths.py`, `test_forms.py`,
     `test_first_commands_without_identity.py` and `test_scat_installed_by_name.py`; the installed scripts in
     `test_ant_installed_by_name.py`, `test_ant_missing_record_named.py`, `test_installed_export.py`,
     `test_installed_store_default.py`, `test_outside_commands.py`, `test_remote_client_errors.py` and
     `test_seeds_and_params_shown.py`; `scripts/check_vocabulary.py` in `test_cli_describe.py`,
     `test_mcp_describe.py`, `test_vocabulary.py` and `test_export.py`; the deployment's commands in
     `test_deploy.py`); an interpreter flag (`-I` in `test_ant_installed_by_name.py`); pytest itself
     (`test_no_state_left_between_directories.py`, `test_surface_ids_equal.py`); a long-lived or concurrent
     process (`test_concurrency.py`, the race in `test_export.py`, the stdio server of `test_mcp_paths.py`, the
     servers of `test_operator_probes.py`, `test_readiness_records.py`, `test_readiness_busy.py` and
     `test_readiness_lock.py`); binary stdin (`test_shared_structure.py`).
   - `records/test_command.py`: `-m byoo.records`; `records/test_independence.py` (`vocabulary`):
     `scripts/check_vocabulary.py` by path (a program's command line).
   - `scat_records/test_entry.py`: `-m scat_tools.records` (a program's command line), once under
     `-W error::RuntimeWarning` (an interpreter flag).
   - `test_check_vocabulary.py`: `scripts/check_vocabulary.py` by path; `test_ci_shards.py`: `scripts/shards.py` by
     path; `test_parent_differential_recorder.py`: the recorder's own start of a side (a program's command line);
     `test_module_state_given_back.py`: pytest itself.
   - `coupling/test_coupling_build_docs.py`: the docs script by path, and SCAT's environment through `uv run` (a
     program's command line).
   - `domain/test_domain_rules_docs.py`, `domain/test_locality_docs.py`: the `docs/*.py` scripts by path (a
     program's command line).
   - `domain/test_differential.py`, `domain/test_completeness_differential.py`, `domain/test_status_readers.py`:
     the SCAT-side scripts in SCAT's environment through `uv run` (a program's command line).
   - `factors/factors_scratch.py`, `factors/test_exact_coupling.py` (`run_probe_on`): the probe script file with
     its arguments, whose `__file__` it reads (a program's command line).
   - `guide/test_reference.py`: the reference script by path; `guide/test_guide_getting_started.py` (`play`,
     `attribute_keys`): the guide's commands as a reader types them (a program's command line).
   - `guide/test_author_coverage.py` (the installed command, `--installed`) and
     `guide/test_reference_commands_run.py` (the reference's commands): the installed program run as the pages
     show it (a program's command line).
2. **Files.** Make files only under pytest's `tmp_path` or `tmp_path_factory`. Never call `tempfile` at import.
3. **Sizes and whole sets.** Write every size from a named limit: a product constant, a size of the tests'
   sizes module, or a platform limit. Read every expected whole set (all the ids of a record, a registry's count)
   from the record's own ledger. No bare literal of 1,000 or more, and no `range` of ids.
4. **byoo's contract, not the platform's.** No `errno` value, `ps` output, signal number or exec limit is an
   expected value. Compare the error byoo passes through with the error the platform gives for the same call;
   say a process was killed, not by which signal number, unless the contract names the signal (then by its name,
   `signal.SIGKILL`, never read from the code under test).
5. **No state at import.** Change no `sys.path`, `sys.modules`, environment variable, working directory or
   module global when a test file is imported, under any name (`tests/test_no_state_at_import.py`); use a
   fixture, which gives it back. Four registrations at import are designed exemptions, each an append-only
   registry filled once: `register_hostile` into `shown_hostile` (hostile values added beside the drivers that
   use them), `@driver` into `shown_drivers.DRIVERS` (a driver registered where it is defined), rows into
   `byoo.shown_registry.REGISTRY` (the producers' table the repo-wide net reads) and `budgets._measured` (the
   session's time factor, measured once by design).
6. **Hostile values.** Take hostile values and impostor kinds from the shared hostile module; a new one is added
   there, not in the test that needs it.
7. **Time and memory.** No wall-clock or memory number is a pass condition except through the shared budgets
   module: a bound in seconds is its base times the calibration of the same run (`seconds(base)`), never a raised
   number, and a memory bound sits under the one ceiling a watcher stops at (`held_under`, `CHILD_CEILING`).
   The factor measures machine speed; load is held down by the gate rules. A test that must hold under load compares
   against a reference timed in the same run, like the ratio case, rather than against a fixed number.
8. **Pins.** Pin every alternative and escape of a product pattern at its edge: an escaped quote, a trailing
   backslash, a leading zero, the length at the bound and one past it.
9. **Large parametrisations.** A parametrised function of more than 100 cases says in its docstring what varies
   and why each case is needed.

## Where the shared helpers live

`tests/` is not a package. The folders the tests share (`tests/support`, `tests/surface`, `tests/shown`,
`tests/step`, `tests/tiers` and `tests` itself) are on the path for the whole run, set once by pytest's
`pythonpath` in `pyproject.toml`: a test imports these helpers directly and edits no `sys.path`
(`tests/test_no_state_at_import.py` fails on an edit at import). A child process inherits the setting: the root
`conftest.py` puts the same folders first on `PYTHONPATH` when the session starts, so a module a child loads
imports the helpers as a test does, without a path line of its own
(`tests/support/test_child_inherits_import_roots.py`). A child given an environment of its own (`env=` without
`os.environ`) puts on its path what it needs, and a path line in a child's own text is only a backstop, kept where
the child is also run outside pytest. A new shared folder is added to the setting, not to a test.

- `tests/support/pool_support.py`: workers for a map (`map_in_workers`, `WorkerMap`), the worker cap
  (`worker_cap`) and the failures of a lost or late worker (rule 1).
- `tests/support/own_peak.py`: a process's own peak memory, `own_peak_bytes()` (rules 1 and 7).
- `tests/support/platform_limits.py`: the platform's limits by name, `MAX_ARG_STRLEN` (rules 3 and 4).
- `tests/support/platform_probes.py`: what the platform answers, asked at run time: `PATH_MAX`,
  `os_error_for(path)`, `rss_bytes(pid)`, `processes_with(text)`, `was_killed(returncode, *by)` (rule 4).
- `tests/support/budgets.py`: `seconds(base)`, a wall-clock bound scaled by a calibration measured once in the run
  (never below the base; a factor over `FACTOR_LIMIT` fails the test), `CHILD_CEILING` and `held_under(base_bytes)`
  (rule 7).
- `tests/support/child.py`: the child runner, `run_child(code)` and its `ChildResult` (`ok`, `no JSON line`,
  `exit <n>`, `timed out`, `over the ceiling`), and the one memory watcher, `WATCHER` (rules 1 and 7).
- `tests/support/sizes.py`: the sizes several tests share, each derived from a product limit the tested code reads
  (rule 3).
- `tests/support/ledgers.py`: the readers of the records' ledgers, `declared_ids` and `table_ids` (rule 3).
- `tests/support/hostile.py`: the shared impostor catalogue, `IMPOSTORS` and `grid`; the hostile texts,
  `HOSTILE_TEXTS`, and `combined()`, one text holding them all for a site's one case; `formatter_spy` (with
  `shown_through_formatter`), which tells whether a site showed a text through `byoo.shown`. Imported only as
  `support.hostile` (rule 6).
- *Later:* the pin tables
  (`tests/support/pins.py`, rule 8).

A result that more than one test file reads (a child's run, a built registry) is held by a session fixture in
the folder's `conftest.py` (`tests/assembly/conftest.py`: `outcomes`), not by a cache on a helper module: the
fixture gives it back when the session ends (rule 5). A registry a module fills is frozen once filled
(`types.MappingProxyType`).
