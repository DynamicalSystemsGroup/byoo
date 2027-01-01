# WP33-U3: trace of the bindings and the size record

The unit writes `notes/mission-3/research/reuse/roundtrip/` (`bindings/`, `node/definitions.py`, an extension of `node/configure.py`, four test files, `size.md`, the README's run and bindings sections, `run.sh`) under the WP33 scope (D-3's bindings, D-6; R-2's definitions clause, R-10, R-11) and its briefs, `work-packages/briefs/wp33-common.txt` and `wp33-u3-brief.txt`. Worked in the worktree `WP33-U3`, cut from dev at `86b8a0385`. Started Fri 01 Jan 2027, 00:51; recorded at 01:01 (`TZ=America/New_York date`).

## What was read

- `AGENTS.md`; both briefs; `work-packages/WP33-scope-of-work.md` whole; `WP33-decisions.md` (all rows); `MISSION-3-decisions.md` 00:21 and 00:22; U2's `roundtrip/README.md`, `node/TAG.md`, `node/fetch.py`, `node/configure.py`, its tests and trace; `scripts/vocabulary-prose-terms.txt` and `check_vocabulary.py`'s docstring; `pyproject.toml`'s pytest and ruff settings; `tests/scripts/test_no_local_paths.py`.
- Public, read on Fri 01 Jan 2027 between 00:52 and 00:56, nothing kept but the five definitions in the cache: at the tag v0.38.17, `proto/tendermint/abci/types.proto` and the four files it imports (their imports listed), `abci/types/messages.go`, `libs/protoio/writer.go` and `reader.go` (the unsigned varint), `spec/abci/abci++_client_server.md` (the transports), `proto/buf.yaml`, `proto/buf.lock`, `go.mod` and `third_party/proto/gogoproto/README.md` (where gogoproto comes from), and the tag's tree and each definition's blob hash through `gh api` (read only); https://github.com/cosmos/gogoproto/blob/v1.7.0/extensions.md (what the options govern); the PyPI JSON records of grpcio-tools, grpcio and protobuf (00:52).
- No private source was opened, and no read-only clone was read.

## Calls (the writer's, as defaults)

1. **The definitions.** `types.proto` and, transitively, the four files of the tag it imports; each downloaded once to a scratch folder to read its SHA-256 and git blob hash, the blob hash checked equal to the contents API's for the path at the tag, then recorded in `size.md`. `node/definitions.py` fetches them from `https://raw.githubusercontent.com/cometbft/cometbft/v0.38.17/` into the cache and refuses any byte that differs from `size.md`; the scratch copies were removed.
2. **gogoproto stripped, not fetched.** `gogoproto/gogo.proto` is not in the tag's source (the tag takes it from the Buf registry), and R-2 allows an outside file only from the same tag or a release already allowed; its options govern Go code generation only. So the strip (comments, the import, every `(gogoproto.*)` option; other options such as `json_name` kept) runs into a temporary folder before the compiler, and is tested on a sample and on the tag's files (every field and number kept). No stop was needed.
3. **google/protobuf** from the compiler package: the copies bundled in grpcio-tools 1.86.1 (libprotoc 35.1).
4. **Three pins, not one.** `grpcio-tools==1.86.1` alone would leave grpcio and protobuf to resolve freely, so both are pinned in every `--with` too; protobuf 7.37.1 (the newest) is at least the generated code's 7.35.1.
5. **Generated code is formatted and headed.** The compiler's output is headed with the command, a file-level `ruff: noqa` (its imports register descriptors and look unused), and formatted by the project's ruff with the root's configuration, so the regeneration test can compare bytes from a temporary folder.
6. **The transport**: the length-prefixed TCP connection, not gRPC (README, with the tag's client-server section). The prose check lists the usual word for that connection, so the records name it by what it is, and the server uses `asyncio` streams.
7. **The server** serves the four connections on one event loop in a background thread, so the application's methods never run at once; a kind with no method gets its empty response. `configure.start(..., proxy_app=None)` leaves the configured `proxy_address(home)`; U2's kvstore tests are unchanged.
8. **Size.** The unit's hand lines pass the brief's "about 300": 346 code, 279 tests, and the records; reported below.

## Test first

The four test files were written first and failed on collection (`No module named 'bindings'`, 00:55). The first generation run failed on a wrong repository root for ruff's configuration (`parents[4]`, fixed to `parents[5]`); ruff check then flagged the generated imports, answered by the header's `ruff: noqa`. Two mutation checks: with grpcio-tools absent the regeneration test skips with its reason (27 passed, 1 skipped); with one byte appended to a generated file it fails (restored after).

## The run and the checks

```text
$ sh notes/mission-3/research/reuse/roundtrip/run.sh
Fri Jan  1 01:00:28 EST 2027
~/.cache/byoo-cometbft/v0.38.17/cometbft
~/.cache/byoo-cometbft/v0.38.17/proto
............................                                             [100%]
28 passed in 13.94s
$ pgrep -fl byoo-cometbft/v0.38.17/cometbft
(none: no node left running)
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip
25 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/research/reuse/roundtrip
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.35s
$ git diff --exit-code dev -- uv.lock pyproject.toml scripts spec tests docs/vocabulary
(no change)
$ grep -rn 0.0.0.0 notes/mission-3/research/reuse/roundtrip
(no match)
```
