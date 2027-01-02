# WP36-K0 trace: the notes tests in the gate

Unit K0 of WP36 (`work-packages/briefs/wp36-k0-brief.txt`; approved in `work-packages/WP36-decisions.md`, the ACE's row of 20:21), on branch `WP36-K0` cut from dev at `6cba1f315`, in its own worktree. Written from Fri 01 Jan 2027, 20:27 (`TZ=America/New_York date`).

## What changed

- `notes/mission-3/conftest.py` (new): with `BYOO_LOCK_ONLY=1`, a test module listed in `PINNED` is reported skipped at collection, not imported, with the reason naming its pins (`pytest_make_collect_report`). Without the variable nothing changes, so a run with the pins runs every module as before. Each folder's own conftest still puts its paths on `sys.path`; every folder runs from the repository root.
- `scripts/check.sh`: a step after the tests, `env BYOO_LOCK_ONLY=1 uv run --frozen pytest -rs notes/mission-3`, in the tests phase (both tiers; skipped by `--checks`).
- `.github/workflows/ci.yml`: the same run as a second step of the `tests` job. CI does not run `check.sh --full`: its `tests` job runs pytest directly and its `checks` job runs `check.sh --checks`, so without this line CI would not run the notes tests. No pin enters CI.
- `tests/test_notes_at_the_gate.py` (new, written first and seen failing, 4 of 4): check.sh and CI carry the run; every `PINNED` entry exists; a pinned module skips with its pins named and is not imported, beside a locked folder that runs.
- `README.md`: the check line names the notes tests.

## Calls, each with its reason

1. **A second pytest invocation plus one conftest**, not `testpaths`: the notes conftests put their folders first on `sys.path`, which must not reach the specification's session. The conftest gives a skip with a reason; `-m` deselection would give none.
2. **Both tiers, not `--full` only.** The whole step runs in about half a second (139 passed, 54 skipped, 1 xfailed in 0.53 s alone, 5.56 s inside the loaded `--full` run), so the brief's "runs in seconds" exception applies and no tier logic is added to check.sh.
3. **An explicit list, not a catch of the import error.** An unlisted module that starts to need a pin fails the gate instead of skipping unseen.
4. **The binary counts as a pin.** `test_node.py` imports cleanly on the lock but starts the cached CometBFT binary, which is on this machine; listed, it skips in the gate here as it does in CI.

## How each folder was sorted (by import)

Each folder was collected on the lock alone (`uv run --frozen pytest <folder> --collect-only`), then the failures traced with `--tb=long`. Every failure is `ModuleNotFoundError: No module named 'google'` (protobuf). With `--with protobuf==7.37.1` added, every folder collects. The reason string names the round trip's full pin set (grpcio-tools, grpcio, protobuf, websockets), which the folders' READMEs and docstrings give as their run command.

| Folder | Sorted | Why |
|---|---|---|
| `games/{firm,guild,media_outlet,supply_chain}/level1/tests` | locked | collect and pass on the lock |
| `identity/proofs/tests` | locked | collect and pass on the lock |
| `closure/fishery/tests` | `test_declaration.py` locked; `test_applied`, `test_oracle`, `test_slots` pinned | `slots` → `applied` → `coverage/actors` → `compare` → `app/fishery_app` → `bindings/server` → `types_pb2` → `google.protobuf` |
| `response-paths/fishery/tests`, `.../f2/tests` | pinned, all four | F2's `quota` → `actors` → the same chain; path B's `path_b` imports the closure's `applied` and `compare` |
| `research/mitigations/proofs` | pinned, all nine | each test imports `tendermint.abci`, or an `*_app.py` that imports WP33's round trip |
| `research/reuse/roundtrip/tests` | `test_definitions`, `test_fetch`, `test_generate` locked; `test_node` pinned (binary); the other nine pinned | the nine import `bindings`, `compare` or `tendermint`; `test_generate`'s one grpcio-tools test already skips by `importorskip` |
| `research/reuse/roundtrip/coverage/tests` | pinned, all 27 | each imports the round trip's own modules (`tendermint.abci`, `carrier`, `drive`, `compare`, `app`), which reach `google.protobuf` |

**Differs from the brief:** the brief counted the response paths among the tests that need only the lock. By import they need protobuf, through F2's `quota.py` and path B's `path_b.py`, which import WP33's round trip, so they are pinned and skip in the gate. Only `test_declaration.py` of the closure runs on the base alone. `research/reuse/proofs/hypothesis/fishery_machine.py` is not a test module by pytest's naming and is not collected.

## The new step, run once fully (Fri 01 Jan 2027, 20:25)

```
$ BYOO_LOCK_ONLY=1 uv run --frozen pytest -rs -p no:cacheprovider notes/mission-3
139 passed, 54 skipped, 1 xfailed in 0.53s
```

By folder: firm 19 passed; guild 16; media outlet 8; supply chain 18; identity proofs 23 passed, 1 xfailed; closure 38 passed, 3 skipped; response paths 2 skipped and F2 2 skipped; mitigations 9 skipped; round trip 17 passed, 11 skipped; coverage 27 skipped. The skips, by reason:

- 52 modules: needs the round trip's uv run --with pins (grpcio-tools, grpcio, protobuf, websockets; a test that starts a node also needs the cached CometBFT binary).
- 1 module (`test_node.py`): needs the cached CometBFT binary (node/fetch.py): it starts a node.
- 1 test (`test_generate.py:70`, its own skip): run with the pinned grpcio-tools (run.sh does).

No notes test fails on the lock alone.

## Checks

Fri 01 Jan 2027, 20:27 to 20:34, in the worktree:

```
$ uv run --frozen ruff format --check .            521 files already formatted
$ uv run --frozen ruff check .                     All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in ... (13 terms, 43 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py tests/test_notes_at_the_gate.py tests/test_check_sh.py tests/test_check_sh_full_env.py
17 passed in 0.98s   (after git add)
$ scripts/check.sh --full                          check passed (5 min 51 s)
  tests        4285 passed, 4 skipped, 20 xfailed in 330.50s
  notes tests  139 passed, 54 skipped, 1 xfailed in 5.56s
  lint, format, lock, attribution, crosswalk, vocabulary, identifiers: passed
```

## Round A (Fri 01 Jan 2027, from 20:54): two new modules listed (PM15)

The fresh review passed K0 with one fix: dev had moved, and two new modules that need pins were unlisted. Dev merged into the branch first (`e65e4ba29`, no conflict). Before the fix, the step on the merged tree failed at collection (20:54:41): `53 skipped, 2 errors in 0.41s`, with `test_adapter.py` raising `ModuleNotFoundError: No module named 'anyio'` and `test_ledger.py` `No module named 'google'`. `notes/mission-3/conftest.py` then gains `ADAPTER` and the two `PINNED` entries.

| Folder | Sorted | Why |
|---|---|---|
| `closure/adapter/tests` | pinned (`ADAPTER`) | `test_adapter.py` imports the adapter's MCP side (`anyio`, with `mcp` and `click` under its `--with` pins) and starts nodes on the cached binary |
| `closure/image/tests` | locked | `test_containerfile.py` collects and passes on the lock: 3 passed, 1 skipped by its own skip |
| `closure/fishery/tests` | `test_ledger.py` pinned, beside `test_applied.py` | it imports `ledger` → `applied` → the round trip → `google.protobuf` |

The step after the fix (20:54:54), as check.sh runs it, exit status 0:

```
$ BYOO_LOCK_ONLY=1 uv run --frozen pytest -rs -p no:cacheprovider notes/mission-3
142 passed, 56 skipped, 1 xfailed in 1.28s
$ uv run --frozen pytest -q -p no:cacheprovider tests/test_notes_at_the_gate.py
4 passed in 0.53s
```

`ruff format --check` on the conftest, named explicitly (the project's `extend-exclude = ["notes"]` keeps `ruff format --check .` off it), found `ROUND_TRIP_TESTS` unformatted as committed at `f392b9523`, not only in the new lines; the file is formatted, which puts the tuple's nine names one to a line.

Lines (`git diff --numstat` against the merge, the trace beside): `conftest.py` 15 added, 1 removed: 6 for the fix, 9 for the format.

Checks, 20:55:32 to 20:55:38, after `git add`: the step again, `142 passed, 56 skipped, 1 xfailed in 0.69s`; `ruff format --check` on the conftest and the trace, 2 files already formatted; `ruff check --no-force-exclude` on the conftest, all checks passed; the vocabulary check with `--allow`, no listed word (43 allowed hits); `test_no_local_paths.py` and `test_notes_at_the_gate.py`, 6 passed.

## Round B (Fri 01 Jan 2027, from 20:57): lint and format reach the tested notes folders (PM15, the ACE's approval)

check.sh's `lint` (`ruff check .`) and `format` (`ruff format --check .`) skip `notes/` through `extend-exclude`, which is how round A's unformatted tuple passed the gate. check.sh now names, in `NOTES_TESTED`, every `notes/mission-3` folder that holds a test module the notes step collects, with the notes conftest, and runs `ruff check` and `ruff format --check` on them with `--no-force-exclude`, one step each. `notes/inputs/` and the rest stay excluded.

| Named | Test modules | Python files | Lint and format today |
|---|---|---|---|
| `notes/mission-3/conftest.py` | the notes conftest | 1 | pass |
| `closure` | adapter, fishery, image | 16 | pass |
| `games` | the four level 1 games | 11 | pass |
| `identity` | `identity/proofs/tests` | 8 | pass |
| `response-paths` | `fishery/tests`, `fishery/f2` | 10 | pass |
| `research/mitigations/proofs` | the nine `*_test.py` | 19 | pass |
| `research/reuse/roundtrip` | `tests`, `coverage/tests` | 87 | pass |

The folders were found by the test modules under `notes/mission-3` (`test_*.py`, `*_test.py`). `ruff format --check` counts the Markdown files' Python blocks too: 226 files in all, 85 of them the four folders the ACE named. No folder fails today, so none comes back before it is named.

**Red first:** `tests/test_notes_at_the_gate.py` gains a test that check.sh's two steps run on `NOTES_TESTED` and that every notes test module and the conftest lie under a named path. Before check.sh's change (20:58:07): `1 failed, 4 passed`; after: `5 passed`. A planted unformatted file in `games` (20:58:31) made the format step's command fail, `1 file would be reformatted, 226 files already formatted`, exit 1; it was removed. Without it: `All checks passed!` and `226 files already formatted`.

**check.sh's quick tier.** The first run (20:58:35 to 21:04:41) stopped at `format`: the new test's pattern line was over the line length (`tests/test_notes_at_the_gate.py`, 1 file would be reformatted). Before that it gave tests `4286 passed, 4 skipped, 20 xfailed`, the notes step `142 passed, 56 skipped, 1 xfailed` and lint `All checks passed!`. The test was formatted and the tier run again:

```
$ scripts/check.sh                                  check passed (21:05:02 to 21:11:03)
  tests                                  4286 passed, 4 skipped, 20 xfailed in 341.98s
  notes tests                            142 passed, 56 skipped, 1 xfailed in 4.29s
  lint; format                           All checks passed!; 525 files already formatted
  lint (notes/mission-3's tested folders)    All checks passed!
  format (notes/mission-3's tested folders)  226 files already formatted
  lock, attribution, crosswalk, vocabulary (43 allowed hits), identifiers: passed
```
