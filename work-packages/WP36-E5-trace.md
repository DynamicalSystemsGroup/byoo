# WP36-E5: trace

The operations interface: S12's MCP and command-line adapter over the node, and S13's Containerfile written and checked, not built (`work-packages/briefs/wp36-e5-brief.txt` and `wp36-common.txt`). Worktree `../byoo-wt/WP36-E5`, branch `WP36-E5`, cut from `dev` at `67b2e7c4e`. The first time recorded from `date` was Fri 01 Jan 2027, 19:20:35.

## Read

`AGENTS.md`; the two briefs; `WP36-scope-of-work.md` (defaults 5 and 6); `WP36-decisions.md` (all rows, with the two of 19:12 and 19:13 on local `dev`); `notes/mission-3/closure/README.md` whole; `fishery/applied.py`, `README.md` (head) and `tests/test_applied.py`, `test_slots.py` (head); the E2 trace; `studies/mcp-cli-adapter.md` (Recommendation to the end) and `studies/image.md` (Recommendation to the end); the design README's S12 and S13 rows and findings (S12 F1, F2); C-B5's interface and C-B5.1 to C-B5.5, C-B5.19 to C-B5.23 (`notes/mission-2/architecture/contracts/adapter.md`, Version 0.22); `candidate.md` section 4 (with base defect 21 and N4 as on local `dev`); the harness, imported and not edited: `coverage/queries.py`, `actors.py`, `carrier.py` (`Entry`, `on_node`, `Carrier.__init__`), `drive.py` (`calls`), `c8.py` and `c6.py` (imports), `compare.py` (`rpc`, `started`, `serving`), `node/fetch.py` (`PIN`, `PREFIX`, `cache_root`), `node/configure.py` (head), `bindings/__init__.py`; `spec/functional/base.py` (`HeldState`, `Pos`, `status_of`, `OPERATIONS`), `spec/logical/declarations.py` (`GameDeclaration`); the `mcp` 2.4.1 package's low-level server and client (docstrings and signatures, from uv's cache); the glossary's section 8 and the prose check's terms. No private source was opened.

## Calls, each with its reason

1. **Files.** New: `closure/adapter/operations.py`, `seam.py`, `command.py`, `tests/test_adapter.py`; `closure/image/Containerfile`, `tests/test_containerfile.py`. Shared lines touched in `closure/README.md`: the rows S12, S13 and C-B5 (the C-B5 cell's tail only, from "the operations E5"), the counts line, gaps 17 and 18, and an "E5" section appended at the end. Nothing else changes; `uv.lock` and `pyproject.toml` are unchanged.
2. **The libraries (R-18, R-5).** S12's D and default 6: `mcp==2.4.1` (the 2.x line S12 chose) and `click==8.5.1`, pinned through `uv run --with` beside the fishery's four pins. A spike in the scratchpad first (`e5_spike_server.py`, `e5_spike_client.py`): the SDK's low-level server with a tool list built per call, over stdio, and its `Client`; it served and replied with `structuredContent` and `isError` as S12 reads.
3. **The five operations (C-B5.1).** `Operations` has exactly `spec/`'s `OPERATIONS` as its public set. Every call identifies its credential first with the game's authority (C-B4's stand-in); an act's identification is entry's own, which records a refusal through the node as the fishery's runs do (C-B5.29). The four reads are `abci_query` calls: the listing at WP35-M7d's `/listing`, and `/declarations`, `/case`, `/state` answered by `OperationsApp`, a subclass of `queries.ListingApp`, from the last commit's state. The declarations read carries the list of roles and the vector's version held beside the declaration (S4 F3, S3's note); `spec/` has no version of the declaration to give as "versions in force".
4. **The tool list (C-B5.22, S12 F1 as settled).** One tool per action in one case, named `<action>.<case>` (the action alone for a row of no case), for each listing row the first stage does not refuse as not afforded or not admissible; a row that cannot be determined stays, its reason the tool's description. A physical default: `.` is in the MCP tool-name alphabet, and no read's name holds one. The four reads are fixed tools. S12 put the action's guidance in the description; `spec/`'s listing rows carry none (finding E5-G1 below), so the row's reasons stand there.
5. **The credential.** An environment value over stdio and on the command line (S12), passed unchanged on every call; entry's key reaches the seam's child process as `BYOO_ENTRY_KEY`, a test key made for each test's node.
6. **C-B5.23's one process.** `operations.from_env`, with no node named, starts the node beside the application under `compare.serving` and stops it with them by its own PID; the seam run this way is the image's entry point. The supervision itself is not run here: it is the image's, not built.
7. **The Containerfile (S13's A, default 5).** uv's published two-stage pattern: bases by digest, uv by version and digest, `uv sync --frozen --no-dev --no-editable`, then the closure's `--with` pins by `uv pip install` (the lock lacks them; phase 4 puts a game's needs in its lock), the engine's release fetched by `ADD --checksum` against WP33's recorded SHA-256 for `linux_amd64` into the place `fetch.cache_root()` reads, a numeric user, one volume (`TMPDIR`, the node's home and the rig's files), a health check and entry point in exec form. The copy takes all of `notes/mission-3/research`, since `c8.py` and `c6.py` import WP35's proofs. The digests were read from the two public registries' manifests (Docker Hub `library/python:3.12-slim-bookworm`, `sha256:632b142d…`; GHCR `astral-sh/uv:0.9.18`, `sha256:5713fa82…`) just before 19:20:35; a build-time fact, refreshed on release (S13). Not in the file: the deny-all build-context list and the CI job, the template game's (S13).
8. **Stand-in citations (the ACE's standing update, relayed by PM15).** S13's cause, a build needs a builder binary and a new binary is his (R-15, default 5), is not a `spec/` defect and is none of N1 to N4; the row says so, and it is reported to the PM for a short-list item (the nearest is N4's shape: a new binary comes with its phase). No other stand-in row is written by this unit.
9. **Test first.** The spike came first, then the code and its tests in this unit; red was shown after by two planted faults, restored from copies: the engine's checksum altered and the user made root failed two of the image's tests, and `isError` forced false failed the MCP and C-B5.20 tests (4 failed, 3 passed).
10. **Statuses (R-2).** S12 reads working: its component, the SDK behind one file and Click over the five operations, is exercised through the node by two named tests, the run pasted below. The Streamable HTTP wire and its Origin, Host and token checks, which S12's spike point 17 names, are C-B5.21's clauses and stay in the C-B5 row, not run. S13 reads stand-in (default 5). C-B5 stays working in part, with the clauses this unit ran and those it did not named. Counts on E2's table: 5/18/2/3/13 to 6/18/2/4/11 of 41; other units' rows are theirs, K2 reconciles.

## Missing rows turned

- **S12 MCP and command-line adapter:** missing to working (`test_s12_an_mcp_client_plays_a_move_and_reads_the_listing_through_the_node`, `test_s12_the_command_line_plays_a_move_and_reads_the_listing_through_the_node`).
- **S13 image:** missing to stand-in (default 5): written and checked, not built; a real component needs a local build and its run, the two rigs' test, the CI job recording the digest, and the game's pins in its lock; it passes R-3's static check (`test_containerfile.py`, three tests).
- **C-B5** (working in part, not a missing row): C-B5.1, C-B5.2 (in part), C-B5.5 (in part), C-B5.19, C-B5.20, C-B5.22 (in part) now run.

## Findings and reports to the PM

- **E5-G1 (new gap, standing rule 1):** C-B5.3 gives each listing row "its guidance", and S12 puts the action's guidance in the tool's description; `spec/`'s `Action` has no guidance and its listing rows carry none (the research record's Q9 noted the listing holds none). No item of the candidate's section 4 names it. Reported for a T page or a phase 4 item; the adapter shows the row's reasons meanwhile.
- **S13's stand-in cause** has no section 4 item (call 8).
- **C-B5's clauses not run**, for a further unit: C-B5.21's wire checks (the Streamable HTTP wire on 127.0.0.1, Origin, Host, the token's audience, a signed request's digest); C-B5.2's unreachable authority on each of the five; C-B5.5's declared fact read and an execute's answer by identity; C-B5.22's oracle and coupling counts; C-B5.20 across every refusal type.
- **No past trade reopened.** The evidence bears on S12's point 17 in one part only: the 2.x SDK serves stdio behind one file, as D needs; the HTTP checks are not yet run.
- **At the 600 stop:** 599 changed lines (code, tests, the Containerfile and the README), this trace beside.

## Checks

The nodes of this unit were started and stopped by `compare.serving`, by their own PIDs. After the runs two CometBFT processes were up, both another unit's (parents `pytest notes/mission-3/closure/fishery/tests/test_oracle.py` and `pytest notes/mission-3/research/reuse/roundtrip/tests …`), and were not touched.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
19 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.48s
$ grep -rnE '([0-9]{1,3}\.){3}[0-9]{1,3}' notes/mission-3/closure | grep -v '127\.0\.0\.1'   # R-8: empty
$ grep -rnoE 'v0\.[0-9]+\.[0-9]+' notes/mission-3/closure | grep -v 'v0\.38\.17'           # R-8: empty
$ git diff --exit-code $(git merge-base dev HEAD) -- uv.lock pyproject.toml                  # R-5: unchanged
```

The run, Fri 01 Jan 2027, 19:23:21 to 19:23:35, exit status 0, pasted whole:

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    --with websockets==17.4 --with mcp==2.4.1 --with click==8.5.1 pytest \
    notes/mission-3/closure/adapter/tests/test_adapter.py notes/mission-3/closure/image/tests/test_containerfile.py -v -s
```

```text
============================= test session starts ==============================
platform darwin -- Python 3.12.12, pytest-9.2.0, pluggy-1.7.0 -- ~/.cache/uv/builds-v0/.tmp7pfsIc/bin/python
cachedir: .pytest_cache
rootdir: ~/Documents/GitHub/byoo-wt/WP36-E5
configfile: pyproject.toml
plugins: anyio-4.17.0
collecting ... collected 7 items

notes/mission-3/closure/adapter/tests/test_adapter.py::test_c_b5_1_and_c_b5_19_five_operations_and_one_file_touches_the_sdk PASSED
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_an_mcp_client_plays_a_move_and_reads_the_listing_through_the_node mcp tok-warden: tools ['open_season.bay', 'open_season.cove', 'open_season.shoal', 'a_y', 'declarations', 'listing', 'case', 'state']
  open_season.bay {} -> isError False {"block": 2, "decision": "admitted", "index": 0, "move": "applied", "n": 0, "operation": "act", "refused": []}
mcp tok-skipper-1: tools ['harvest.bay', 'restock.bay', 'declarations', 'listing', 'case', 'state']
  harvest.bay {"haul": 4.0} -> isError False {"block": 3, "decision": "admitted", "index": 1, "move": "applied", "n": 1, "operation": "act", "refused": []}
  listing {} -> isError False {"operation": "listing", "refused": [], "result": {"actor": "https://authority.test#skipper-1", "n": 2, "rows": [["harvest", "bay", [[["cannot be determined"], ["under_quota"]]], [], {"under_quota": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"catch": 4.0, "quota": 10.0, "stock": 36.0, "stock_sonar": 36.0, "stock_trawl": 36.0, "\u03c3": "open"}, null, []], ["restock", "bay", [[["cannot be determined"], ["room_to_grow"]]], [], {"room_to_grow": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"stock": 36.0, "stock_sonar": 36.0, "stock_trawl": 36.0, "\u03c3": "open"}, null, []]]}}
  case {"case": "bay"} -> isError False {"operation": "case", "refused": [], "result": {"case": "bay", "position": {"stage": "open", "status": "open", "step": null}, "status": null}}
  state {} -> isError False {"operation": "state", "refused": [], "result": {"cases": {"bay": {"stage": "open", "status": "open", "step": null}, "cove": null, "shoal": null}, "n": 2, "vector_version": "1"}}
mcp tok-stranger: tools ['declarations', 'listing', 'case', 'state']
  listing {} -> isError True {"operation": "listing", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
PASSED
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_the_command_line_plays_a_move_and_reads_the_listing_through_the_node cli tok-warden: act open_season --case cove -> exit 0 {"block": 2, "decision": "admitted", "index": 0, "move": "applied", "n": 0, "operation": "act", "refused": []}
cli tok-skipper-2: act harvest --case cove --param haul=6 -> exit 0 {"block": 3, "decision": "admitted", "index": 1, "move": "applied", "n": 1, "operation": "act", "refused": []}
cli tok-skipper-2: listing -> exit 0 {"operation": "listing", "refused": [], "result": {"actor": "https://authority.test#skipper-2", "n": 2, "rows": [["harvest", "cove", [[["cannot be determined"], ["under_quota"]]], [], {"under_quota": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"catch": 6.0, "quota": 20.0, "stock": 64.0, "stock_sonar": 64.0, "stock_trawl": 64.0, "\u03c3": "open"}, null, []], ["restock", "cove", [[["cannot be determined"], ["room_to_grow"]]], [], {"room_to_grow": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"stock": 64.0, "stock_sonar": 64.0, "stock_trawl": 64.0, "\u03c3": "open"}, null, []]]}}
cli tok-skipper-2: case cove -> exit 0 {"operation": "case", "refused": [], "result": {"case": "cove", "position": {"stage": "open", "status": "open", "step": null}, "status": null}}
cli tok-visitor: case cove -> exit 0 {"operation": "case", "refused": [], "result": {"case": "cove", "position": {"stage": "open", "status": "open", "step": null}, "status": null}}
cli tok-stranger: listing -> exit 1 {"operation": "listing", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
  stderr: refused: credential not verified
PASSED
notes/mission-3/closure/adapter/tests/test_adapter.py::test_c_b5_20_both_adapters_give_the_same_body_for_the_same_call mcp tok-skipper-1: tools ['harvest.bay', 'restock.bay', 'declarations', 'listing', 'case', 'state']
  declarations {} -> isError False {"operation": "declarations", "refused": [], "result": {"actions": [{"action": "open_season", "kind": "write", "params": []}, {"action": "harvest", "kind": "write", "params": ["haul"]}, {"action": "restock", "kind": "write", "params": ["amount"]}, {"action": "close_season", "kind": "write", "params": []}, {"action": "survey", "kind": "read", "params": []}], "cases": ["bay", "cove", "shoal"], "game": "extended fishery", "metrics": ["overcatch", "depletion"], "plays": [], "roles": ["warden", "skipper", "assessor"], "vector_version": "1"}}
  listing {} -> isError False {"operation": "listing", "refused": [], "result": {"actor": "https://authority.test#skipper-1", "n": 1, "rows": [["harvest", "bay", [[["cannot be determined"], ["under_quota"]]], [], {"under_quota": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"catch": 0.0, "quota": 10.0, "stock": 40.0, "stock_sonar": 40.0, "stock_trawl": 40.0, "\u03c3": "open"}, null, []], ["restock", "bay", [[["cannot be determined"], ["room_to_grow"]]], [], {"room_to_grow": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"stock": 40.0, "stock_sonar": 40.0, "stock_trawl": 40.0, "\u03c3": "open"}, null, []]]}}
  case {"case": "bay"} -> isError False {"operation": "case", "refused": [], "result": {"case": "bay", "position": {"stage": "open", "status": "open", "step": null}, "status": null}}
  state {} -> isError False {"operation": "state", "refused": [], "result": {"cases": {"bay": {"stage": "open", "status": "open", "step": null}, "cove": null, "shoal": null}, "n": 1, "vector_version": "1"}}
  case {"case": "reef"} -> isError True {"operation": "case", "refused": [{"kinds": ["case not held"], "names": ["reef"]}], "result": {}}
cli tok-skipper-1: declarations -> exit 0 {"operation": "declarations", "refused": [], "result": {"actions": [{"action": "open_season", "kind": "write", "params": []}, {"action": "harvest", "kind": "write", "params": ["haul"]}, {"action": "restock", "kind": "write", "params": ["amount"]}, {"action": "close_season", "kind": "write", "params": []}, {"action": "survey", "kind": "read", "params": []}], "cases": ["bay", "cove", "shoal"], "game": "extended fishery", "metrics": ["overcatch", "depletion"], "plays": [], "roles": ["warden", "skipper", "assessor"], "vector_version": "1"}}
cli tok-skipper-1: listing -> exit 0 {"operation": "listing", "refused": [], "result": {"actor": "https://authority.test#skipper-1", "n": 1, "rows": [["harvest", "bay", [[["cannot be determined"], ["under_quota"]]], [], {"under_quota": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"catch": 0.0, "quota": 10.0, "stock": 40.0, "stock_sonar": 40.0, "stock_trawl": 40.0, "\u03c3": "open"}, null, []], ["restock", "bay", [[["cannot be determined"], ["room_to_grow"]]], [], {"room_to_grow": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"stock": 40.0, "stock_sonar": 40.0, "stock_trawl": 40.0, "\u03c3": "open"}, null, []]]}}
cli tok-skipper-1: case bay -> exit 0 {"operation": "case", "refused": [], "result": {"case": "bay", "position": {"stage": "open", "status": "open", "step": null}, "status": null}}
cli tok-skipper-1: state -> exit 0 {"operation": "state", "refused": [], "result": {"cases": {"bay": {"stage": "open", "status": "open", "step": null}, "cove": null, "shoal": null}, "n": 1, "vector_version": "1"}}
cli tok-skipper-1: case reef -> exit 1 {"operation": "case", "refused": [{"kinds": ["case not held"], "names": ["reef"]}], "result": {}}
  stderr: refused: case not held
mcp tok-stranger: tools ['declarations', 'listing', 'case', 'state']
  harvest.bay {"haul": 1.0} -> isError True {"block": "entry", "decision": "refused", "index": "-", "move": null, "n": "-", "operation": "act", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
cli tok-stranger: act harvest --case bay --param haul=1 -> exit 1 {"block": "entry", "decision": "refused", "index": "-", "move": null, "n": "-", "operation": "act", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
  stderr: refused: credential not verified
PASSED
notes/mission-3/closure/image/tests/test_containerfile.py::test_r_3_the_containerfile_parses_and_names_the_pinned_engine_release PASSED
notes/mission-3/closure/image/tests/test_containerfile.py::test_s13_two_stages_pinned_by_digest_and_the_lock_installed_as_locked PASSED
notes/mission-3/closure/image/tests/test_containerfile.py::test_s13_a_numeric_user_one_volume_and_exec_forms PASSED

============================== 7 passed in 13.71s ==============================
```

## Fix round 1: the crashes (S12's C1), Fri 01 Jan 2027, 19:42

PM15's round after the fresh review: the seam catches every raise and replies `isError`, and the adapter checks its own input. The reviewer's probes (`rev-e5/e5-rev-probe*.py` in the session scratchpad) were read; the tests are this unit's own.

- **Test first:** `test_s12_c1_malformed_calls_and_a_node_out_of_reach_are_refused_not_raised`. Over MCP, `listing {"x": 1}`, `case {}`, `case {"case": 5}` and `harvest.bay {"haul": "x"}` each reply `isError` with a malformed draft; the command line's `haul=x` exits 1 with MCP's body, and `--param haul` exits 2 (Click's usage error). With no node at the address (a free number from `configure.free_numbers`), the operations, the command line and MCP give the same code failure, and the tool list still comes back, with the four reads only.
- **Red**, with the code at `00790edbe`: at 19:3x, two first-draft tests, `2 failed` (`TypeError: Operations.listing() got an unexpected keyword argument 'x'`, raised through the SDK as `MCPError: Internal server error`; `AttributeError: module 'operations' has no attribute 'UNREACHED'`). At 19:42:07, the test merged into one to fit the stop, `1 failed, 4 deselected`, the same `TypeError`.
- **Fix:** `operations.py`: `UNREACHED` and `drafted`; `_query` refuses data that is not text as a malformed draft, and replies `UNREACHED` when the RPC or the reply's decoding raises `OSError`, `RuntimeError`, `ValueError` or `KeyError`; `act` does the same around `carrier.on_node`, as a refused decision with no move and `-` for n, block and index (this also covers the reviewer's 2 MB parameter, a broken pipe, an `OSError`). `seam.py`: a read whose arguments are not exactly its declared ones, or are not text, is a malformed draft; `on_call_tool` catches any raise and replies a code failure naming the exception's type. `command.py`: `_value` refuses a parameter with no `=` (exit 2) and passes a value that is not JSON on as text, for intake to refuse as it does over MCP.
- **Green**, 19:42:20 to 19:42:39: the adapter's and the image's tests, `8 passed in 18.34s`.
- **Count:** 55 changed lines (code 37, tests 18); this trace beside.

Corrections to round 1's notes: the first red run's time was not read from `date` (it came before 19:42:07), so no time is given for it; the count splits as code 38 and tests 17 (55 in all).

## Fix round 2: untested claims, the image and the records, Fri 01 Jan 2027, 19:43

The ACE's calls, relayed by PM15: S13's reason is **N5** in the candidate's section 4, and E5-G1 is **base defect 24**.

- **Tests first.** In the C-B5.20 test, the stranger over the four reads gets `credential not verified` with the same body on both adapters, beside the act refused at entry: each of the five (C-B5.2). A new test needs no node: `test_c_b5_22_the_tool_list_is_the_listing_less_the_first_stage_s_refusals` runs `seam.tools` over a stub with three rows. The not-admissible row is left off, the cannot-be-determined row is kept with its reason in the description, and `a_y` of no case is named by its action: `["harvest.bay", "a_y", *READS]`. The MCP test asserts that the rig's state holds `cases`, `n` and `vector_version` only (C-B5.5, no fact). The image's test asserts `--platform=linux/amd64` on both stages, and a user that is not 0 by its number.
- **Red**, 19:43:27, before the Containerfile's change: `1 failed, 8 passed`, the platform assertion (`assert False`, `all(...)` over the stages). The tests of the untested claims passed on arrival, since no code is behind them. Their power was shown by a planted fault: with `HIDDEN = set()` the C-B5.22 stub test failed (`1 failed, 5 deselected`), and `seam.py` was restored from a copy.
- **Fix.** The Containerfile names its platform on both stages, the one WP33's SHA-256 is recorded for. It drops the unpinned `syntax` line and states the minimum builder instead, BuildKit's Dockerfile frontend 1.6 or later, which reads `ADD --checksum`. README: S13 cites N5 ("names this reason"). The C-B5 row's not-run list gains C-B5.2's no identity kept between calls and C-B5.3's guidance (E5-G1, base defect 24); C-B5.22's filter is now run by the stub test, so it is not added. E5-G1 joins "Base defects for phase 4", citing 24.
- **Green**, 19:44:03 to 19:44:22: `9 passed in 17.62s`, pasted whole below.
- **Count:** 46 changed lines (tests 35, Containerfile 6, README 5); this trace beside.

**C-B5's clauses not run, in full, after both rounds:**
- C-B5.1's whole example run through the five;
- C-B5.2's unreachable authority on each of the five, and no identity or session kept between calls (two identities, then the rig holds neither);
- C-B5.3's guidance per row, which `spec/` lacks (E5-G1, base defect 24);
- C-B5.5's declared fact read, and an execute's answer by identity;
- C-B5.20 across every refusal type;
- C-B5.21's wire checks: the Streamable HTTP wire on 127.0.0.1, Origin, Host, the token's audience, and a signed request's digest;
- C-B5.22's oracle and coupling counts;
- C-B5.23's two rigs, the supervisor's stop and start, and the build, which S13 stands in for.

The run of round 2, Fri 01 Jan 2027, 19:44:03 to 19:44:22, exit status 0, pasted whole; it supersedes the run above:

```text
============================= test session starts ==============================
platform darwin -- Python 3.12.12, pytest-9.2.0, pluggy-1.7.0 -- ~/.cache/uv/builds-v0/.tmpQELRap/bin/python
cachedir: .pytest_cache
rootdir: ~/Documents/GitHub/byoo-wt/WP36-E5
configfile: pyproject.toml
plugins: anyio-4.17.0
collecting ... collected 9 items

notes/mission-3/closure/adapter/tests/test_adapter.py::test_c_b5_1_and_c_b5_19_five_operations_and_one_file_touches_the_sdk PASSED
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_an_mcp_client_plays_a_move_and_reads_the_listing_through_the_node mcp tok-warden: tools ['open_season.bay', 'open_season.cove', 'open_season.shoal', 'a_y', 'declarations', 'listing', 'case', 'state']
  open_season.bay {} -> isError False {"block": 2, "decision": "admitted", "index": 0, "move": "applied", "n": 0, "operation": "act", "refused": []}
mcp tok-skipper-1: tools ['harvest.bay', 'restock.bay', 'declarations', 'listing', 'case', 'state']
  harvest.bay {"haul": 4.0} -> isError False {"block": 3, "decision": "admitted", "index": 1, "move": "applied", "n": 1, "operation": "act", "refused": []}
  listing {} -> isError False {"operation": "listing", "refused": [], "result": {"actor": "https://authority.test#skipper-1", "n": 2, "rows": [["harvest", "bay", [[["cannot be determined"], ["under_quota"]]], [], {"under_quota": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"catch": 4.0, "quota": 10.0, "stock": 36.0, "stock_sonar": 36.0, "stock_trawl": 36.0, "\u03c3": "open"}, null, []], ["restock", "bay", [[["cannot be determined"], ["room_to_grow"]]], [], {"room_to_grow": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"stock": 36.0, "stock_sonar": 36.0, "stock_trawl": 36.0, "\u03c3": "open"}, null, []]]}}
  case {"case": "bay"} -> isError False {"operation": "case", "refused": [], "result": {"case": "bay", "position": {"stage": "open", "status": "open", "step": null}, "status": null}}
  state {} -> isError False {"operation": "state", "refused": [], "result": {"cases": {"bay": {"stage": "open", "status": "open", "step": null}, "cove": null, "shoal": null}, "n": 2, "vector_version": "1"}}
mcp tok-stranger: tools ['declarations', 'listing', 'case', 'state']
  listing {} -> isError True {"operation": "listing", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
PASSED
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_the_command_line_plays_a_move_and_reads_the_listing_through_the_node cli tok-warden: act open_season --case cove -> exit 0 {"block": 2, "decision": "admitted", "index": 0, "move": "applied", "n": 0, "operation": "act", "refused": []}
cli tok-skipper-2: act harvest --case cove --param haul=6 -> exit 0 {"block": 3, "decision": "admitted", "index": 1, "move": "applied", "n": 1, "operation": "act", "refused": []}
cli tok-skipper-2: listing -> exit 0 {"operation": "listing", "refused": [], "result": {"actor": "https://authority.test#skipper-2", "n": 2, "rows": [["harvest", "cove", [[["cannot be determined"], ["under_quota"]]], [], {"under_quota": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"catch": 6.0, "quota": 20.0, "stock": 64.0, "stock_sonar": 64.0, "stock_trawl": 64.0, "\u03c3": "open"}, null, []], ["restock", "cove", [[["cannot be determined"], ["room_to_grow"]]], [], {"room_to_grow": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"stock": 64.0, "stock_sonar": 64.0, "stock_trawl": 64.0, "\u03c3": "open"}, null, []]]}}
cli tok-skipper-2: case cove -> exit 0 {"operation": "case", "refused": [], "result": {"case": "cove", "position": {"stage": "open", "status": "open", "step": null}, "status": null}}
cli tok-visitor: case cove -> exit 0 {"operation": "case", "refused": [], "result": {"case": "cove", "position": {"stage": "open", "status": "open", "step": null}, "status": null}}
cli tok-stranger: listing -> exit 1 {"operation": "listing", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
  stderr: refused: credential not verified
PASSED
notes/mission-3/closure/adapter/tests/test_adapter.py::test_c_b5_20_both_adapters_give_the_same_body_for_the_same_call mcp tok-skipper-1: tools ['harvest.bay', 'restock.bay', 'declarations', 'listing', 'case', 'state']
  declarations {} -> isError False {"operation": "declarations", "refused": [], "result": {"actions": [{"action": "open_season", "kind": "write", "params": []}, {"action": "harvest", "kind": "write", "params": ["haul"]}, {"action": "restock", "kind": "write", "params": ["amount"]}, {"action": "close_season", "kind": "write", "params": []}, {"action": "survey", "kind": "read", "params": []}], "cases": ["bay", "cove", "shoal"], "game": "extended fishery", "metrics": ["overcatch", "depletion"], "plays": [], "roles": ["warden", "skipper", "assessor"], "vector_version": "1"}}
  listing {} -> isError False {"operation": "listing", "refused": [], "result": {"actor": "https://authority.test#skipper-1", "n": 1, "rows": [["harvest", "bay", [[["cannot be determined"], ["under_quota"]]], [], {"under_quota": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"catch": 0.0, "quota": 10.0, "stock": 40.0, "stock_sonar": 40.0, "stock_trawl": 40.0, "\u03c3": "open"}, null, []], ["restock", "bay", [[["cannot be determined"], ["room_to_grow"]]], [], {"room_to_grow": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"stock": 40.0, "stock_sonar": 40.0, "stock_trawl": 40.0, "\u03c3": "open"}, null, []]]}}
  case {"case": "bay"} -> isError False {"operation": "case", "refused": [], "result": {"case": "bay", "position": {"stage": "open", "status": "open", "step": null}, "status": null}}
  state {} -> isError False {"operation": "state", "refused": [], "result": {"cases": {"bay": {"stage": "open", "status": "open", "step": null}, "cove": null, "shoal": null}, "n": 1, "vector_version": "1"}}
  case {"case": "reef"} -> isError True {"operation": "case", "refused": [{"kinds": ["case not held"], "names": ["reef"]}], "result": {}}
cli tok-skipper-1: declarations -> exit 0 {"operation": "declarations", "refused": [], "result": {"actions": [{"action": "open_season", "kind": "write", "params": []}, {"action": "harvest", "kind": "write", "params": ["haul"]}, {"action": "restock", "kind": "write", "params": ["amount"]}, {"action": "close_season", "kind": "write", "params": []}, {"action": "survey", "kind": "read", "params": []}], "cases": ["bay", "cove", "shoal"], "game": "extended fishery", "metrics": ["overcatch", "depletion"], "plays": [], "roles": ["warden", "skipper", "assessor"], "vector_version": "1"}}
cli tok-skipper-1: listing -> exit 0 {"operation": "listing", "refused": [], "result": {"actor": "https://authority.test#skipper-1", "n": 1, "rows": [["harvest", "bay", [[["cannot be determined"], ["under_quota"]]], [], {"under_quota": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"catch": 0.0, "quota": 10.0, "stock": 40.0, "stock_sonar": 40.0, "stock_trawl": 40.0, "\u03c3": "open"}, null, []], ["restock", "bay", [[["cannot be determined"], ["room_to_grow"]]], [], {"room_to_grow": "no posterior state is given here: a listing row has none, and a condition reads it only where it declares so"}, ["metric evaluation", "rule check"], {"stock": 40.0, "stock_sonar": 40.0, "stock_trawl": 40.0, "\u03c3": "open"}, null, []]]}}
cli tok-skipper-1: case bay -> exit 0 {"operation": "case", "refused": [], "result": {"case": "bay", "position": {"stage": "open", "status": "open", "step": null}, "status": null}}
cli tok-skipper-1: state -> exit 0 {"operation": "state", "refused": [], "result": {"cases": {"bay": {"stage": "open", "status": "open", "step": null}, "cove": null, "shoal": null}, "n": 1, "vector_version": "1"}}
cli tok-skipper-1: case reef -> exit 1 {"operation": "case", "refused": [{"kinds": ["case not held"], "names": ["reef"]}], "result": {}}
  stderr: refused: case not held
mcp tok-stranger: tools ['declarations', 'listing', 'case', 'state']
  declarations {} -> isError True {"operation": "declarations", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
  listing {} -> isError True {"operation": "listing", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
  case {"case": "bay"} -> isError True {"operation": "case", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
  state {} -> isError True {"operation": "state", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
  harvest.bay {"haul": 1} -> isError True {"block": "entry", "decision": "refused", "index": "-", "move": null, "n": "-", "operation": "act", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
cli tok-stranger: declarations -> exit 1 {"operation": "declarations", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
  stderr: refused: credential not verified
cli tok-stranger: listing -> exit 1 {"operation": "listing", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
  stderr: refused: credential not verified
cli tok-stranger: case bay -> exit 1 {"operation": "case", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
  stderr: refused: credential not verified
cli tok-stranger: state -> exit 1 {"operation": "state", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
  stderr: refused: credential not verified
cli tok-stranger: act harvest --case bay --param haul=1 -> exit 1 {"block": "entry", "decision": "refused", "index": "-", "move": null, "n": "-", "operation": "act", "refused": [{"kinds": ["credential not verified"], "names": ["credential"]}]}
  stderr: refused: credential not verified
PASSED
notes/mission-3/closure/adapter/tests/test_adapter.py::test_c_b5_22_the_tool_list_is_the_listing_less_the_first_stage_s_refusals PASSED
notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_c1_malformed_calls_and_a_node_out_of_reach_are_refused_not_raised mcp tok-skipper-1: tools ['declarations', 'listing', 'case', 'state']
  listing {"x": 1} -> isError True {"operation": "listing", "refused": [{"kinds": ["malformed draft"], "names": ["listing"]}]}
  case {} -> isError True {"operation": "case", "refused": [{"kinds": ["malformed draft"], "names": ["case"]}]}
  case {"case": 5} -> isError True {"operation": "case", "refused": [{"kinds": ["malformed draft"], "names": ["case"]}]}
  harvest.bay {"haul": "x"} -> isError True {"block": "CheckTx", "decision": "refused", "index": "-", "move": null, "n": "-", "operation": "act", "refused": [{"kinds": ["malformed draft"], "names": ["harvest"]}]}
cli tok-skipper-1: act harvest --case bay --param haul=x -> exit 1 {"block": "CheckTx", "decision": "refused", "index": "-", "move": null, "n": "-", "operation": "act", "refused": [{"kinds": ["malformed draft"], "names": ["harvest"]}]}
  stderr: refused: malformed draft
cli tok-warden: state -> exit 1 {"operation": "state", "refused": [{"kinds": ["code failure"], "names": ["node"]}]}
  stderr: refused: code failure
mcp tok-warden: tools ['declarations', 'listing', 'case', 'state']
  state {} -> isError True {"operation": "state", "refused": [{"kinds": ["code failure"], "names": ["node"]}]}
PASSED
notes/mission-3/closure/image/tests/test_containerfile.py::test_r_3_the_containerfile_parses_and_names_the_pinned_engine_release PASSED
notes/mission-3/closure/image/tests/test_containerfile.py::test_s13_two_stages_pinned_by_digest_and_the_lock_installed_as_locked PASSED
notes/mission-3/closure/image/tests/test_containerfile.py::test_s13_a_numeric_user_one_volume_and_exec_forms PASSED

============================== 9 passed in 17.62s ==============================
```

## Fix round 3: an act's lost reply, garbled replies and stray bytes, Fri 01 Jan 2027, 19:58

This is PM15's round after the delta review. I read the reviewer's tested diff (`rev-e5b/e5d-fix.diff`) and probes 4 to 6; the tests and the code here are this unit's own.

- **Tests first.**
  - In the C1 test, a case of one lone surrogate (`"\udcff"`) is a malformed draft.
  - A parameter 10^5 brackets deep gives exit 1 with MCP's body for a value that is not JSON.
  - An act with no node answers `decision` None and the code failure.
  - With no node, a stranger's four reads are refused `credential not verified`, which shows identification comes before any RPC.
  - New test `test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure`, parametrised over a reply cut short (`IncompleteRead`), `{"response": {"value": None}}` and `None` through a monkeypatched `compare.rpc`. Each gives UNREACHED on the operations and the command line. The tool list falls back to the four reads (`seam.tools`, in process: the monkeypatch cannot reach the seam's child process).
- **Red**, 19:58:13: `4 failed, 5 deselected`. In the C1 test, a `JSONDecodeError` on the command line's empty output, where the lone surrogate raised. In the new test's three cases: `IncompleteRead`, `TypeError ... not 'NoneType'` and `TypeError: 'NoneType' object is not subscriptable`.
- **Fix.**
  - **F1** (C-B5.25): when the node's reply to an act is lost, the reply gives no decision, since the node may have taken the move; its fate is read from the case.
  - **F2:** `LOST` (`OSError`, `RuntimeError`, `ValueError`, `LookupError`, `TypeError`, `AttributeError`, `http.client.HTTPException`) is caught in `_query` and `act`, with the `refused` pop inside the try.
  - **F3:** `_query` hexes the data inside a try, so text that is not UTF-8 is a malformed draft. `command._value` also catches `RecursionError`.
  - **F4:** the seam prints the traceback on standard error before replying a code failure.
  - **README, the C-B5 row:** C-B5.2 now reads "on each of the five, a read before the node is reached", and the lost act's reply is named.
- **Green**, 19:58:32 to 19:58:53: the adapter's and the image's tests, `12 passed in 19.10s`.
- **Count:** 55 changed lines (code 24, tests 29, README 2); this trace beside.

**The PM's defaults, left to E5b's not-run list, to be closed there:**
- the kind for an act's unknown fate: "cannot be determined", as C-B5.25 may read, or "code failure";
- a size bound that refuses a 2 MB act as a malformed draft;
- `_emit` on a malformed body such as `{"refused": "x"}`;
- a `BYOO_ENTRY_KEY` that is not hex.
