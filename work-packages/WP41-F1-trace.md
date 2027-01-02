# WP41-F1: trace

The package and its checks, D-1 to D-4, so that R-1 to R-5 hold (`work-packages/briefs/wp41-f1-brief.txt`). Worktree `../byoo-wt/WP41-F1`, branch `WP41-F1`, cut from `dev` at `cb4465204`. Written Sat 02 Jan 2027, 10:02 (`TZ=America/New_York date`).

## Read

The brief; `AGENTS.md`; `WP41-scope-of-work.md` (the layout, D-1 to D-4, R-1 to R-5, defaults 1, 2, 12, 13, 17 and 18, the blast radius); `WP41-decisions.md` (09:46, with the ACE's note on `uv_build`); the files changed below; `.github/workflows/ci.yml`; at P, by `git show f2d8fcec7685:<path>`, `src/byoo/__init__.py`, `tests/test_import_alone.py`, `tests/support/child.py` and `tests/factors/test_static_imports.py`; the closure's `adapter/tests/test_adapter.py` (C-B5.19's one-file check).

## Runs, red then green

| Check | Red | Green |
|---|---|---|
| `tests/physical/test_phys_unit_import_graph.py` | 09:50: 2 failed (the real-tree scan and the fresh `import byoo`: no `src/byoo`), 89 passed | 09:53: 91 passed |
| `tests/scripts/test_count_core.py` | 09:51: the 5 new tests failed | 09:55: 58 passed, with `test_physical_component_map.py` 100 |
| `tests/test_check_vocabulary.py` | 09:52: the 3 new tests failed (no `src/` in either check's roots) | 09:58: 285 passed, with `tests/scripts/test_vocabulary_identifiers.py` |
| `tests/scripts/test_pruning_list.py` | 09:52: collection error (no `ENGINE`); on the real tree with the engine rule off, "src/ is still in the working tree" | 09:57: 28 passed |
| Targeted run: `tests/scripts`, `tests/physical`, the vocabulary, import-state and basename tests, `test_logical_one_binding.py` | | 10:01: 2,126 passed, 4 skipped, 6 xfailed |

The planted cases pass by finding their fault: every rule of the base's half returns nothing on a clean scratch base and a finding once a module is planted, for each of the seven forms the spec's scan reads (`import m`, `import m.x as g`, `from m import y`, `from m.x import y`, inside a function, `importlib.import_module('m.x')`, `__import__('m')`): 35 cases. Four more reach an outside-core part by its parent or relatively (`from byoo import stores`, `from . import engines`, `from .stores import held`, `from .. import adapters`), and three fresh imports of a scratch `byoo` load an outside-core part or a library.

## The requirements

- **R-1.** `uv lock` resolved 22 packages with no network; the one lock change is the root's own entry, `source = { virtual = "." }` to `{ editable = "." }`; `pyproject.toml` loses only `package = false` and its comment. `uv build --wheel --out-dir <scratch>` used uv's own build backend, no fetch; `python -m zipfile -l` lists `byoo/__init__.py`, `byoo/py.typed`, `byoo/stores/__init__.py` and the licence files. `uv run --frozen python -c "import byoo; print(byoo.__version__)"` prints `0.1.0`. `uv lock --check` passes; `[project].dependencies` is empty.
- **R-2.** The syntax trees of the files under `src/byoo`: `__init__.py` holds a docstring, `from importlib.metadata import version` and `__version__ = version('byoo')`; `stores/__init__.py` a docstring; `py.typed` is empty. No function, class or lambda.
- **R-3.** The rules are data at the top of the test (`OUTSIDE_CORE`, `SEAM`, `SDK`, `NOWHERE`); the runs above. The spec's half (`forbidden_imports` and its two tests) is unchanged; the docstring drops the shared `_sqlite.py` clause.
- **R-4.** The count below; `check.sh` prints it as `count (scripts/count_core.py)` in every tier, after the identifiers, and it gates nothing.
- **R-5.** `scripts/check.sh --checks` passed (23 s); `ruff check --show-files .` lists `src/byoo/__init__.py` and `src/byoo/stores/__init__.py`, and `ruff format --check` reads them; the vocabulary and identifier checks name `src` among their roots and pass. The pruning list's check reads `src/`'s row as not restored and fails on a planted restore ("old/deep/b.txt is in the tree with its content at P, and no brief restored it"), and on a restore whose named brief is missing.

## The count, at this commit

```
ref working tree
core_lines 19
thin_core_lines 18 of 14998
outside_core_lines adapters 0 of 14998
outside_core_lines stores 1 of 14998
outside_core_lines engines 0 of 14998
limit_lines 14998
dependencies 
```

`core_lines` keeps its meaning, all of `src/byoo`; `--json` carries `thin_core_lines` and `outside_core_lines` beside it.

## CI builds the package

`.github/workflows/ci.yml` runs `uv run --frozen pytest` (the tests job) and `scripts/check.sh --checks` (the checks job, whose steps are `uv run --frozen`). With `package = false` gone, each `uv run` syncs the root as an editable install, built by its declared `uv_build` backend, so both jobs build the package, and the fresh-import test and the count step run against it. CI runs no wheel build: R-1's wheel check is by hand, at the gate. `setup-uv` is unpinned, so CI's uv may be newer than `uv_build<0.10`; uv then fetches `uv_build` 0.9.x from the index to build, which a CI runner can.

## Reuse (mission R-16)

- **Taken:** the first mission's light root, `__version__` read by `importlib.metadata.version`; `test_import_alone.py`'s fresh-interpreter check, as one `subprocess` child that lists what `import byoo` adds to `sys.modules`; `test_static_imports.py`'s plants into a scratch copy, one per form; the closure's C-B5.19 check, as "the files importing the SDK equal the named seam"; today's spec scan's forms, and `count_core.py` and its tests, extended.
- **Left:** the first mission's lazy facade (`__getattr__` over its halves), which has no halves to reach here; `tests/support/child.py`, whose watcher and budgets one plain child does not need; `test_static_imports.py`'s attribute-chain, star-import and non-constant `import_module` forms and its scan mutants, since R-3 binds the forms the present scan reads. `spec/`: nothing, as the brief says.

## Checks before the commit

`ruff check` and `ruff format --check` on the touched files pass; the vocabulary and identifier checks as `check.sh` runs them pass; the records tests and `tests/scripts/test_no_local_paths.py` after `git add`, below.

## Round A (the fresh review's fixes)

- **A restore moved to another engine path.** `restores` read only the paths of `src/` at P, so a verbatim copy of a file from P at a new path under `src/` passed. It now collects the blob ids of `git ls-tree -r P -- src/` and flags any file under `src/` (tracked or untracked, not ignored) whose `git hash-object` is among them; the messages are kept. `test_a_restore_moved_to_another_engine_path_is_found` plants `old/moved.txt` with the content of `old/a.txt` at P: red at 10:23 (1 failed, 119 passed with the import-graph test), green at 10:24.
- **The seam rule's assertion.** The last assertion of the seam test held whatever `SEAM` named. It now plants a second `mcp` importer (`stores/s.py`) beside the named seam and asserts the rule's findings differ from `SEAM`. The rule was already right, so the assertion passes from its first run (10:23); `sdk_importers` returns both files.
- **Runs at 10:24:** the pruning list's, the import graph's and the count's tests, 178 passed; ruff check and format on both files pass.
