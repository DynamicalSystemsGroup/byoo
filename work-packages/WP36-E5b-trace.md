# WP36-E5b: trace

The adapter's rest: the seven items of `work-packages/briefs/wp36-e5b-brief.txt`, with `wp36-common.txt`. Worktree `../byoo-wt/WP36-E5b`, branch `WP36-E5b`, cut from E5's `7aae96368` with `dev` merged in first (`19b3caff5`, clean). The first time recorded from `date` was Fri 01 Jan 2027, 20:11:00.

## Read

The two briefs; `WP36-decisions.md`, the rows "E5's items (ACE)" (19:27) and "E5's lost reply: cannot be determined, not code failure (ACE default)" (19:58); E5's trace; the closure README's C-B5, S12 and S13 rows; C-B5.2, C-B5.5, C-B5.20 to C-B5.23, C-B5.25 and C-B5.29 (`notes/mission-2/architecture/contracts/adapter.md`, Version 0.24 as merged; Version 0.25 on `dev` since, whose C-B5.22 reads "calls no oracle or coupling", the form the brief's item 4 gives and the one run here); `candidate.md` section 4 (base defects 19 to 25, N1 to N5); `fishery/slots.py` (`COUPLED`, the two watches); the harness, imported and not edited: `carrier.py` (`on_node`), `compare.py`, `node/configure.py` (`node_home`, `free_numbers`); the node's `config.toml` as CometBFT v0.38.17 writes it (`max_header_bytes`, `max_tx_bytes`); the `mcp` 2.4.1 package from uv's cache: `Client`, `streamable_http_client`, `Server.streamable_http_app`, `TransportSecuritySettings`, `AuthSettings`, `TokenVerifier`, `AccessToken`, the request context's `request` and `meta`. No private source was opened.

## Calls, each with its reason

1. **Files.** New: `closure/adapter/wire.py` (the signed-digest check, 23 lines) and `adapter/tests/test_adapter_rest.py`. Changed: `operations.py`, `seam.py`, `command.py`, and `tests/test_adapter.py` (the lost reply's two asserts and `cli`'s extra environment). Rows touched in `closure/README.md`: S12, C-B5 (from "E5, through the node" to the cell's end) and the counts line. No contract, `spec/`, `tests/` or harness file changes; `uv.lock` and `pyproject.toml` are unchanged, and no library is added: `uvicorn` and `httpx2` come with `mcp==2.4.1`.
2. **Item 1, C-B5.21.** The wire is the SDK's: `seam.http_app` serves the same server over Streamable HTTP on 127.0.0.1, its `TransportSecuritySettings` admitting only that host and origin, each request's bearer token passed unchanged as its credential (none gives none, so identification refuses credential not verified). The token's audience is the SDK's too: with a `TokenVerifier`, `AuthSettings(validate_token_resource=True)` refuses a token issued for another resource at the wire. The stand-in's tokens carry no audience, so the test's verifier is a stub naming each token's audience, as the clause's "stub wire" allows. A signed request: `wire.digest` is SHA-256 over the canonical call (tool name and arguments); the signed digest comes in the call's `_meta` as `byoo/digest` over MCP and in `BYOO_DIGEST` on the command line, and `wire.checked` drops the credential on a mismatch. The signature itself stays the authority's (C-B4).
3. **Item 2, C-B5.2.** `tok-down` on each of the five, on both adapters: the same body, authority unreachable; a wrapped `compare.rpc` shows no read reaching the node, and the act's only node traffic is entry's refusal record (C-B5.29), with no index taken and `n` unchanged.
4. **Item 3, C-B5.5.** The fishery's `survey` is its declared fact read: a skipper is refused not permissible to the role, the scientist admitted; a visitor's case read returns the position; the rig's state holds no fact.
5. **Item 4, C-B5.22.** An oracle stub that counts (`oracled`, wrapping the game's `oracle calls`): fetching the tool list counts none, an act counts; the entries equal the listing's rows less those the first stage refuses as not afforded or not admissible, one per action and case, then the four reads. The coupling count does not hold on this rig (finding below).
6. **Item 5, C-B5.20.** Two fresh rigs per adapter, the applied fishery's sequence and the coupled fishery's (E1b's `slots.COUPLED`, whose quota watch answers outside its schema at a catch equal to the quota), then a node out of reach: eleven refusal types, each body equal on MCP and on the command line, block and index included, every refusal an error and no success one. Cannot be determined is item 6's, on both adapters.
7. **Item 6, the ACE's default.** A lost reply now answers `decision: None`, refused cannot be determined naming the node (`operations.UNKNOWN`); code failure (`UNREACHED`) stays for byoo's own faults, a read's reply that is cut, garbled or unreachable. The test lets `broadcast_tx_commit` reach the node and then loses its reply: both adapters answer cannot be determined, and a state read shows both moves applied.
8. **Item 7.** (a) The bound: `MAX_TX = 500000` bytes for an act's signed transaction. Its source is the node's own configuration: CometBFT's RPC carries the transaction in hex in the request line, two characters a byte, and `max_header_bytes` is 1048576 as the node writes it (the mempool's `max_tx_bytes`, also 1048576, binds later). Past it the adapter refuses a malformed draft with no index; just under it the node's intake answers. (b) A node body whose `refused` is not a list of objects is an unreadable reply, the node's code failure. (c) A `BYOO_ENTRY_KEY` not in hex: `operations.entry_key` raises a `ValueError` naming it; the command line answers a body refused code failure naming `BYOO_ENTRY_KEY`, exit 1, and the seam exits 1 with one line on standard error, neither with a traceback. (d) `from_env`: the seam run with no node named starts a CometBFT child beside the application, plays a move through it, and the child is gone once the session ends.
9. **Test first.** The tests were written against E5's code and run red on a scratch copy of `HEAD` with only the new tests and `wire.py` laid over it (the run below: 7 failed, 1 error). The items whose clauses E5's code already met (2, 3, 4, 5 and 7 (d)) passed there, so each was shown red by a planted fault on a scratch copy of the new code (`e5b_plants.sh`, `e5b_plant_aud.sh`), each failing its named test.
10. **Statuses.** No row moves: S12 stays working, now naming the HTTP wire and `from_env`; C-B5 stays working in part, its E5b clauses and the ones not run named. Counts unchanged: 6/20/2/9/4 of 41, on the merged table.

## Findings and reports to the PM

- **E5b-F1 (new, standing rule 1):** on the applied fishery, a measure output of -1.0 for the restock gives `admitted with a warning`, not a refusal as malformed measure output (C-B2.4); the node's own outcome row reads so (probe below). Why is not traced; the outcome row carries no warning's reasons, so neither adapter can show them either (C-B5.9's warning travels with the result). No section 4 item names either.
- **E5b-F2 (new):** an act past `MAX_TX` is refused by the adapter, so its refusal event reaches no chain (C-B5.29 records a refusal at entry in the chain of no case). Recording it needs a small record the node can carry, a carrier change outside this unit.
- **C-B5.22's coupling count (base defect 23):** over the coupled fishery, each fetch of the tool list asks the floor watch once (probe below), where Version 0.25 says a fetch calls no coupling.
- **Not run, with reasons:** C-B5.2's no identity kept between calls (outside E5b's items; reported); C-B5.3's guidance (base defect 24); C-B5.5's execute answer by identity (base defect 19); C-B5.20's malformed measure output (E5b-F1) and conformance finding (a signal's, carried by no adapter call, C-B5.29).
- **No past trade reopened.** S12's point 17 now has its HTTP part run: the 2.x SDK's wire gives the host, origin and audience checks behind the one seam file.
- **At the 600 stop:** 486 changed lines (code 126, tests 354, README 6), this trace and its re-pastes beside.

Lines by file (`git diff --cached --numstat`, insertions and deletions): README 3/3; `command.py` 19/8; `operations.py` 21/3; `seam.py` 47/5; `tests/test_adapter.py` 8/4; `tests/test_adapter_rest.py` 342/0; `wire.py` 23/0. Total 463 insertions, 23 deletions: 486 changed lines.

## Checks

This unit's nodes were started and stopped by `compare.serving`, and the seam's own by `from_env`, each by its own PID. After the runs one CometBFT process was up, another unit's (parent `pytest … scratchpad/rev-e3a2b/…/test_oracle.py`), and was not touched.

```text
$ uv run --frozen ruff format --check notes/mission-3/closure
21 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/closure
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q   # after git add
2 passed in 0.46s
$ grep -rnE '([0-9]{1,3}\.){3}[0-9]{1,3}' notes/mission-3/closure | grep -v '127\.0\.0\.1'   # R-8: empty
$ grep -rnoE 'v0\.[0-9]+\.[0-9]+' notes/mission-3/closure | grep -v 'v0\.38\.17'   # R-8: empty
$ git diff --exit-code $(git merge-base dev HEAD) -- uv.lock pyproject.toml   # R-5: unchanged
```

## Runs

Red, on a scratch copy of `HEAD` with the new tests and `wire.py` over it (`pytest …/adapter/tests -q`, the failing lines):

```text
Fri Jan  1 20:30:10 EST 2027
E       AttributeError: module 'seam' has no attribute 'http_app'
E       AttributeError: module 'operations' has no attribute 'UNKNOWN'
E       AttributeError: module 'operations' has no attribute 'UNKNOWN'
E       AttributeError: module 'operations' has no attribute 'UNKNOWN'
E       AttributeError: module 'operations' has no attribute 'UNKNOWN'
E       AttributeError: module 'operations' has no attribute 'UNKNOWN'
E       AttributeError: module 'operations' has no attribute 'MAX_TX'
E       AssertionError: assert {'operation':... 'result': {}} == {'operation':...': ['node']}]}
E         
E         Omitting 1 identical items, use -vv to show
E         Differing items:
E         {'refused': 'x'} != {'refused': [{'kinds': ['code failure'], 'names': ['node']}]}
E         Left contains 1 more item:
E         {'result': {}}
E         Use -v to get more diff
FAILED test_adapter.py::test_s12_c1_malformed_calls_and_a_node_out_of_reach_are_refused_not_raised
FAILED test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[reply0]
FAILED test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[reply1]
FAILED test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[None]
FAILED test_adapter_rest.py::test_item_6_an_act_whose_reply_is_lost_cannot_be_determined_its_fate_read_from_the_case
FAILED test_adapter_rest.py::test_item_7_an_act_too_big_to_carry_is_a_malformed_draft
FAILED test_adapter_rest.py::test_item_7_a_garbled_refusal_and_a_key_not_hex_are_refused_with_their_own_type
ERROR test_adapter_rest.py::test_c_b5_21_the_wire_s_checks_on_both_adapters
7 failed, 10 passed, 1 error in 67.92s (0:01:07)
Fri Jan  1 20:31:19 EST 2027
```

Planted faults on a scratch copy of the new code, each run on its named test:

```text
Fri Jan  1 20:31:34 EST 2027
== plant P1a: seam.py; test_c_b5_21_the_wire_s_checks_on_both_adapters
E               assert 200 == 401
E                +  where 200 = <Response [200 OK]>.status_code
1 failed in 3.93s
== plant P1b: seam.py; test_c_b5_21_the_wire_s_checks_on_both_adapters
E       AssertionError: assert [] == [{'kinds': ['...credential']}]
E         
E         Right contains one more item: {'kinds': ['credential not verified'], 'names': ['credential']}
== plant P1c: seam.py; test_c_b5_21_the_wire_s_checks_on_both_adapters
E           AssertionError: assert 200 == 421
E            +  where 200 = <Response [200 OK]>.status_code
E            +    where <Response [200 OK]> = <function post at 0x10b101b20>('http://127.0.0.1:59333/mcp', json={'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list', 'params': {}}, headers=({'Authorizat
== plant P1d: command.py; test_c_b5_21_the_wire_s_checks_on_both_adapters
E       AssertionError: assert ([] == [{'kinds': ['...credential']}]
E         
E         Right contains one more item: {'kinds': ['credential not verified'], 'names': ['credential']}
Fri Jan  1 20:31:54 EST 2027
Fri Jan  1 20:31:54 EST 2027
== plant P2: operations.py; test_c_b5_2_an_unreachable_authority_refuses_each_of_the_five_first
E       AssertionError: assert (['status', 's...'status', ...] == ['broadcast_t...st_tx_commit']
E         
E         At index 0 diff: 'status' != 'broadcast_tx_commit'
== plant P3: operations.py; test_c_b5_5_a_read_copies_no_fact_and_a_fact_read_is_a_granted_action
E       assert ('stock' not in '{"operation...sion": "1"}}'
E         
E         'stock' is contained here:
== plant P4: seam.py; test_c_b5_22_a_fetch_is_one_listing_calling_no_oracle
E           assert [1, 1, 1, 1, 1, 1, ...] == []
E             
E             Left contains 7 more items, first extra item: 1
== plant P5: command.py; test_c_b5_20_every_refusal_type_gives_one_body_on_both_adapters
E       AssertionError: assert ([(False, {'op...e, ...}), ...] == [(False, {'bl...e, ...}), ...]
E         
E         At index 1 diff: (True, {'operation': 'act', 'decision': 'refused', 'refused': [{'kinds': ['not admissible'], 'names': ['under_quota']}], 'move': None, 'n': 1, 'block': 3, 'index': 1}) != (F
== plant P7: operations.py; test_item_7_from_env_starts_and_stops_the_node_with_the_seam
E       AssertionError: assert (None == 'admitted')
1 failed in 1.38s
Fri Jan  1 20:32:49 EST 2027
```

Green, the whole adapter and image folders (`uv run --frozen` with the six pins, `pytest notes/mission-3/closure/adapter/tests notes/mission-3/closure/image/tests -v`):

```text
Fri Jan  1 20:32:57 EST 2027
adapter/tests/test_adapter.py::test_c_b5_1_and_c_b5_19_five_operations_and_one_file_touches_the_sdk PASSED
adapter/tests/test_adapter.py::test_s12_an_mcp_client_plays_a_move_and_reads_the_listing_through_the_node PASSED
adapter/tests/test_adapter.py::test_s12_the_command_line_plays_a_move_and_reads_the_listing_through_the_node PASSED
adapter/tests/test_adapter.py::test_c_b5_20_both_adapters_give_the_same_body_for_the_same_call PASSED
adapter/tests/test_adapter.py::test_c_b5_22_the_tool_list_is_the_listing_less_the_first_stage_s_refusals PASSED
adapter/tests/test_adapter.py::test_s12_c1_malformed_calls_and_a_node_out_of_reach_are_refused_not_raised PASSED
adapter/tests/test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[reply0] PASSED
adapter/tests/test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[reply1] PASSED
adapter/tests/test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[None] PASSED
adapter/tests/test_adapter_rest.py::test_c_b5_21_the_wire_s_checks_on_both_adapters PASSED
adapter/tests/test_adapter_rest.py::test_c_b5_2_an_unreachable_authority_refuses_each_of_the_five_first PASSED
adapter/tests/test_adapter_rest.py::test_c_b5_5_a_read_copies_no_fact_and_a_fact_read_is_a_granted_action PASSED
adapter/tests/test_adapter_rest.py::test_c_b5_22_a_fetch_is_one_listing_calling_no_oracle PASSED
adapter/tests/test_adapter_rest.py::test_c_b5_20_every_refusal_type_gives_one_body_on_both_adapters PASSED
adapter/tests/test_adapter_rest.py::test_item_6_an_act_whose_reply_is_lost_cannot_be_determined_its_fate_read_from_the_case PASSED
adapter/tests/test_adapter_rest.py::test_item_7_an_act_too_big_to_carry_is_a_malformed_draft PASSED
adapter/tests/test_adapter_rest.py::test_item_7_a_garbled_refusal_and_a_key_not_hex_are_refused_with_their_own_type PASSED
adapter/tests/test_adapter_rest.py::test_item_7_from_env_starts_and_stops_the_node_with_the_seam PASSED
image/tests/test_containerfile.py::test_r_3_the_containerfile_parses_and_names_the_pinned_engine_release PASSED
image/tests/test_containerfile.py::test_s13_two_stages_pinned_by_digest_and_the_lock_installed_as_locked PASSED
image/tests/test_containerfile.py::test_s13_a_numeric_user_one_volume_and_exec_forms PASSED
======================== 21 passed in 72.86s (0:01:12) =========================
Fri Jan  1 20:34:11 EST 2027
```

E5b-F1's probe (`e5b_warn_probe2.py`: the applied fishery, the measure output made -1.0 once the bay's catch is 1, then a restock of 5, the node's own outcome row):

```text
Fri Jan  1 20:31:29 EST 2027
[(['admitted with a warning', [], 'applied', 2, 39.0], 4, 2)]
```

The coupling count's probe (`e5b_coupled_probe.py`: `slots.COUPLED` through the node, the floor watch's recorded calls counted around each fetch of the tool list):

```text
Fri Jan  1 20:31:19 EST 2027
{'operation': 'act', 'decision': 'admitted', 'refused': [], 'move': 'applied', 'n': 0, 'block': 2, 'index': 0}
fetch 1 1 ['harvest.bay', 'restock.bay', 'declarations', 'listing', 'case', 'state']
fetch 2 1
{'operation': 'act', 'decision': 'refused', 'refused': [{'kinds': ['malformed answer'], 'names': ['quota_watch']}], 'move': None, 'n': 1, 'block': 3, 'index': 1}
after act 2
```

## Merge of dev and round A

**Merge.** `dev` at `5d4fafecf` merged in as `58f7a2665`. The closure README conflicted in two hunks: the S10, S11 and S12 rows take `dev`'s S10 and S11 and E5b's S12; the counts line is `dev`'s, with "E5b moves no row" inside its parentheses. The merge also corrects this trace's counts to 6/20/2/9/4.

**Round A**, from the fresh review (PM15's rounds A and B; the reviewer's drafts in the scratchpad's `rev-e5b2`):

1. **A1, the lost-reply path narrowed.** Only a reply lost in transit (`OSError`, the RPC's timeout among them, `RuntimeError` or `HTTPException`, where the move may be taken) answers cannot be determined. A CheckTx refusal of byoo's own item (the carrier's `RuntimeError` names the item sent) or a garbled reply is byoo's fault: code failure, the 19:58 default. `test_adapter.py`'s garbled-reply expectation follows; `test_item_6_an_act_the_node_refuses_as_byoo_s_own_fault_is_code_failure` gives an entry key not the node's on both adapters: code failure, the case unmoved.
2. **A2.** `BYOO_HTTP` and `BYOO_NODE_RPC` that are not numbers are refused in `seam.main`'s check, exit 1 with one line and no traceback, before any node starts (the key-not-hex test, now over the three settings).
3. **A3.** The C-B5 row says what is run: no bearer token refused over HTTP only; no credential reaching the authority asserted on MCP's digest mismatch; the audience check only where a verifier is given, `seam.main` serving HTTP with none. The coupling count cites base defect 23, the oracle sweep's #2 (`spec/logical/listing.py:97` into `components.py:563`).

Red, the new and changed tests on round A's tests over E5b's code:

```text
Fri Jan  1 21:05:30 EST 2027
E       AssertionError: assert [{'kinds': ['...s': ['node']}] == [{'kinds': ['...s': ['node']}]
E         
E         At index 0 diff: {'kinds': ['cannot be determined'], 'names': ['node']} != {'kinds': ['code failure'], 'names': ['node']}
E         Use -v to get more diff
E       AssertionError: assert [{'kinds': ['...s': ['node']}] == [{'kinds': ['...s': ['node']}]
E         
E         At index 0 diff: {'kinds': ['cannot be determined'], 'names': ['node']} != {'kinds': ['code failure'], 'names': ['node']}
E         Use -v to get more diff
E           assert (1 == 1 and 'Traceback' not in "Traceback (...se 10: 'x'\n"
E            +  where 1 = CompletedProcess(args=['<python>', PosixPath('<worktree>...=int(number))\n                              ^^^^^^^^
E             
E             'Traceback' is contained here:
E               Traceback (most recent call last):
E             ? +++++++++
E                 File "notes/mission-3/closure/adapter/seam.py", line 152, in <module>
E                   main()
E                 File "notes/mission-3/closure/adapter/seam.py", line 146, in main...
E             
E             ...Full output truncated, use '-vv' to show)
E       AssertionError: assert (True and [{'kinds': ['...s': ['node']}] == [{'kinds': ['...s': ['node']}]
E         
E         At index 0 diff: {'kinds': ['cannot be determined'], 'names': ['node']} != {'kinds': ['code failure'], 'names': ['node']}
E         Use -v to get more diff)
FAILED notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[reply1]
FAILED notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[None]
FAILED notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_item_7_a_garbled_refusal_and_a_key_not_hex_are_refused_with_their_own_type
FAILED notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_item_6_an_act_the_node_refuses_as_byoo_s_own_fault_is_code_failure
4 failed, 1 passed, 14 deselected in 5.79s
Fri Jan  1 21:05:37 EST 2027
```

Green, the adapter, image and closure fishery suites with the six pins:

```text
Fri Jan  1 21:06:13 EST 2027
141 passed in 199.53s (0:03:19)
Fri Jan  1 21:09:33 EST 2027
```

## Round B

PM15's round B, with the ACE's reading of C-K4.7 (C-B2.4 refuses a malformed measure output on every call, under every form; "never refuses" covers only the verdict on a well-formed estimate):

1. **F2, option (a).** An act past `MAX_TX` sends intake's own record, `carrier.recorded(key, wal, "intake", ["malformed draft"], [action])`, linked through `on_node` in the chain of no case: block `entry`, no index, `n` unchanged. E5b-F2 is closed and leaves the row's not-run list.
2. **B1, in E1b's `several`** (`fishery/applied.py`): a refused estimate (a `Ruling`) is refused with the estimate's own refusal under every form, inform only included, where the verdict so far allows. The -1.0 case had two reasons: `spec/`'s inform-only branch, which turns the refused estimate into a warning (base defect 20), and `several` returning that verdict, fixed here. E5b-F1 is closed on the node path.
3. **B2.** `OperationsApp._finalize` adds the decision's warnings, each with its reason, as the outcome's last entry; `act` returns a `warnings` list, empty where nothing reached a decision.
4. **Tests.** C-B5.20's test takes two more sequences on both adapters: a measure giving -1.0 on every call, whose refusal as malformed measure output (the twelfth type) comes at the season's opening, bound to the inform-only rule alone (corrected in round C, which said the restock: the restock after it meets a season not open), and the coupled fishery's shoal run, whose SHOULD warnings arrive each with its reason (not met; the floor watch's raise). The too-big act's test expects block `entry`.

Red, the two tests on round B's tests over round A's code:

```text
Fri Jan  1 21:13:46 EST 2027
E       AssertionError: assert {'authority u... answer', ...} == {'authority u... answer', ...}
E         
E         Extra items in the right set:
E         'malformed measure output'
E         Use -v to get more diff
E       AssertionError: assert ([{'kinds': ['... ['harvest']}] == [{'kinds': ['... ['harvest']}]
E         
E         Use -v to get more diff and '-' == 'entry'
E         
E         - entry
E         + -)
FAILED notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_c_b5_20_every_refusal_type_gives_one_body_on_both_adapters
FAILED notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_item_7_an_act_too_big_to_carry_is_a_malformed_draft
2 failed, 8 deselected in 40.16s
Fri Jan  1 21:14:27 EST 2027
```

Red again with F2 and B1 in and B2 not yet, the warnings' assert alone:

```text
Fri Jan  1 21:14:42 EST 2027
E       AssertionError: assert [] == [{'kinds': ['...untimeError'}]
E         
E         Right contains 2 more items, first extra item: {'kinds': ['not met'], 'names': ['above_floor'], 'reason': None}
E         Use -v to get more diff
FAILED notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_c_b5_20_every_refusal_type_gives_one_body_on_both_adapters
1 failed, 1 passed, 8 deselected in 43.29s
Fri Jan  1 21:15:26 EST 2027
```

Green, the adapter, image and closure fishery suites with the six pins:

```text
Fri Jan  1 21:15:46 EST 2027
141 passed in 213.29s (0:03:33)
Fri Jan  1 21:19:21 EST 2027
```

## Round D

From the delta review of rounds A and B (the reviewer's drafts in the scratchpad's `rev-e5bab`):

1. **`operations.py`.** Intake's record names the action cut to its first 1000 characters, so an act whose name alone is past the wire's bound is still recorded at entry, not lost on the way. The outcome's parse (`refused`, `warned`, `decided`) moves inside the `try`, so an outcome of no form is byoo's code failure on both adapters, not a raise.
2. **`test_adapter.py`.** Three more replies for the act: the RPC's `RuntimeError` of a timeout answers cannot be determined; a DeliverTx code 1 refuses byoo's own item, a code failure; a `tx_result` whose data decodes to an outcome of no form, a code failure. With these, A1's two arms untested in round A, byoo's own item refused and a `RuntimeError` in transit, are covered.
3. **`test_adapter_rest.py`.** The lost reply carries no warnings; a name of `2 * MAX_TX` characters is refused `drafted("x" * 1000)` at block `entry`.

Red on the tip (round B's code), the new tests:

```text
Fri Jan  1 21:45:35 EST 2027
E       IndexError: list index out of range
E       AssertionError: assert ([{'kinds': ['...s': ['node']}] == [{'kinds': ['...xxxxxxxxxx']}]
E         
E         At index 0 diff: {'kinds': ['cannot be determined'], 'names': ['node']} != {'kinds': ['malformed draft'], 'names': ['xxx…
E         
E         ...Full output truncated, use '-vv' to show)
FAILED notes/mission-3/closure/adapter/tests/test_adapter.py::test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure[reply4]
FAILED notes/mission-3/closure/adapter/tests/test_adapter_rest.py::test_item_7_an_act_too_big_to_carry_is_a_malformed_draft
2 failed, 6 passed, 14 deselected in 8.86s
Fri Jan  1 21:45:46 EST 2027
```

Green, the adapter, image and closure fishery suites with the six pins:

```text
Fri Jan  1 21:45:58 EST 2027
144 passed in 220.34s (0:03:40)
Fri Jan  1 21:49:39 EST 2027
```

## Round C

The ACE's ruling (a), the clause's words (`WP36-decisions.md`, 21:45): under inform only, only malformed measure output refuses (C-B2.4); cannot be determined and code failure warn, as a SHOULD does (C-B5.24); all three refuse under a bound rule of another form. From the reviewer's `e5bab-roundC.diff`:

1. **`several`, narrowed** (`fishery/applied.py`): where the verdict so far allows and the estimate is refused, its malformed measure output refuses under every form, and its other kinds only where a bound rule is not inform only; `MALFORMED` names the kind, and the later `bound` line goes, computed once above.
2. **`test_c_k4_7_an_estimate_of_no_value_is_refused_where_a_bound_rule_refuses_and_malformed_always`** (`fishery/tests/test_applied.py`), in process: each of the three kinds on the restock, under its fourth-form binding (refused) and under the inform-only rule alone (refused only as malformed, else `spec/`'s warning stands), and an earlier refusal kept.
3. **The C-B5 row**: the -1.0 case is a season's opening, bound to the inform-only rule alone, and the in-process `several` clause cites C-B2.4, C-K4.7 as WP28-T4 words it, base defect 20 and the ruling. Round B's trace said "restock" for the -1.0 case; corrected above: the refusal comes at the opening, and the restock after it meets a season not open.

Red on the tip (round D's code), the new test:

```text
Fri Jan  1 21:50:37 EST 2027
E               AssertionError: assert Ruling(status... earlier=None) == Ruling(status... earlier=None)
E                 
E                 Omitting 3 identical items, use -vv to show
E                 Differing attributes:
E                 ['status', 'kinds', 'names', 'warnings']
E                 
E                 Drill down into differing attribute status:
E                   status: 'refused' != 'allowed'...
E                 
E                 ...Full output truncated, use '-vv' to show
FAILED notes/mission-3/closure/fishery/tests/test_applied.py::test_c_k4_7_an_estimate_of_no_value_is_refused_where_a_bound_rule_refuses_and_malformed_always
1 failed, 1 passed, 5 deselected in 34.85s
Fri Jan  1 21:51:12 EST 2027
```

Green, the adapter, image and closure fishery suites with the six pins:

```text
Fri Jan  1 21:51:31 EST 2027
145 passed in 221.60s (0:03:41)
Fri Jan  1 21:55:14 EST 2027
```

