# WP33-U2: trace of the pinned node, its fetch and its profile

The unit writes `notes/mission-3/research/reuse/roundtrip/` (`node/`, `tests/`, `run.sh`, the README stub) under the WP33 scope (D-2; R-1, R-2, R-3) and its briefs, `work-packages/briefs/wp33-common.txt` and `wp33-u2-brief.txt`. Worked in the worktree `WP33-U2`, cut from dev at `da7c06921`. Recorded Fri 01 Jan 2027, 00:34 (`TZ=America/New_York date`).

**Stopped at step 1, then resumed at 00:37 on the ACE's ruling (below).** The latest stable release, v0.40.1, publishes no binary and no checksum file, so the allowance's one release binary of the latest stable release cannot be fetched, and choosing another tag would be trying another tag. Returned to the PM for the ACE, with the options in `node/TAG.md`. No binary or archive was downloaded or run; `configure.py` and `test_node.py` (steps 3 and 4) wait for the tag, whose configuration reference gives their keys.

## What was read

- `AGENTS.md`; both briefs; `work-packages/WP33-scope-of-work.md` whole; `WP33-decisions.md` (00:28, 00:29); `MISSION-3-decisions.md` 00:21 and 00:22; `WP28-decisions.md` 00:16, 00:18, 00:19.
- `notes/mission-3/research/reuse/proofs/README.md` section 1 and `tla/run.sh` (the precedent for a pinned fetch); `work-packages/WP32-U7-trace.md`; the glossary's section 8; `pyproject.toml`'s pytest and ruff settings; `tests/scripts/test_no_local_paths.py`.
- Public, read on Fri 01 Jan 2027 between 00:31 and 00:33: https://github.com/cometbft/cometbft/releases (through `gh api`, read only: the list, the latest marker, each candidate's notes and assets with their uploader and times); the README on the default branch (its *Supported Versions*); the text of `SHA256SUMS-1.0.1.txt` and `SHA256SUMS-0.38.17.txt` from those releases, printed and not kept.
- No private source was opened, and no read-only clone was read.

## Calls (the writer's, as defaults)

1. **No tag pinned.** The brief asks for the latest stable release; GitHub's latest marker and the list agree it is v0.40.1, with no assets. Picking v1.0.1 (highest version with binaries) or v0.38.17 (newest supported with binaries) is a departure from the allowance's condition, so it is the ACE's. The stray `poc-<n>.txt` uploads on v1.0.1 are recorded as read, with no inference.
2. **The tag-independent part was written, test first.** `fetch.py` and its tests do not depend on which tag is ruled: every release with binaries names its assets `cometbft_<version>_<os>_<arch>.tar.gz` and its checksums `SHA256SUMS-<version>.txt`. `PIN` stays empty, and `main()` refuses to fetch while it is (exit 2), so `run.sh` stops before any download.
3. **Two checks, not one.** The archive must match the release's published checksum and the SHA-256 recorded in `TAG.md` (`PIN`), so a checksum file changed after the record is refused too.
4. **Nothing unpacked to disk but the one binary.** `fetch.py` reads the `cometbft` member from the verified archive and writes only that file; no path from the archive is used.
5. **Reuse.** A cached archive is hashed again on every run; the binary is reused when it equals the archive's member, and rewritten from it otherwise.
6. **No `.gitignore`.** Nothing can land under `roundtrip/`: the cache and the node's data folders are outside the repository.

## Test first

The tests (`tests/test_fetch.py`, eight, no network: the download is replaced) were written first and failed on import (`cannot import name 'fetch'`), then passed once `fetch.py` was written.

## The run (00:34)

```text
$ sh notes/mission-3/research/reuse/roundtrip/run.sh
Fri Jan  1 00:34:17 EST 2027
no tag is pinned yet (TAG.md): nothing fetched
exit 2
```

## Checks

```text
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip
5 files already formatted
$ uv run --frozen ruff check --no-force-exclude <roundtrip>/node/fetch.py <roundtrip>/tests/*.py
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip (13 terms, 0 allowed hits)
$ uv run --frozen pytest notes/mission-3/research/reuse/roundtrip/tests -q
8 passed
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed
$ git ls-files notes/mission-3/research/reuse/roundtrip | grep -Ei '\.(tar|gz|zip)$|/cometbft$'
(no match)
$ grep -rn 0.0.0.0 notes/mission-3/research/reuse/roundtrip
(no match)
```

## Resumed: the tag v0.38.17 (00:37)

The ACE ruled option (b), v0.38.17 (`WP33-decisions.md`, Fri 01 Jan 2027, 00:36), relayed by PM15 with four steps: pin it, record the gap in the README, open `findings.md` with F-1, then steps 3 to 5 of the brief.

- **Read** (public, Fri 01 Jan 2027, 00:37 to 00:39): at the tag, `config/toml.go` (the configuration reference: `proxy_app`, `[rpc] laddr`, `grpc_laddr`, `pprof_laddr`, `[p2p] laddr`, `pex`, `[mempool] type`, `[consensus] create_empty_blocks`, `[instrumentation] prometheus`), `config/config.go` (the defaults: the RPC on 127.0.0.1, P2P on every address, which the profile overrides), `CHANGELOG.md` and `proto/tendermint/abci/types.proto` (the priority mempool and `CheckTx`'s `priority` removed in v0.38), `consensus/state.go` (`needProofBlock`) and `abci/example/kvstore/kvstore.go` (its app hash).
- **Calls.** (1) The idle height expected is 1: block 1 is always made at the initial height, and kvstore's app hash after an empty block equals the eight zero bytes its `InitChain` gives, so no proof block follows. (2) With `--proxy_app=kvstore` the application runs inside the node, so no ABCI listener exists; `proxy_app` is still set to 127.0.0.1 for U4. (3) The listening addresses are read with `lsof` on the node's own PID; the test skips with a reason where `lsof` is absent. (4) Free address numbers are taken from the standard library's HTTP server bound to 127.0.0.1 and closed, since the prose check flags the usual module's name even in code. (5) The node is stopped by its PID (SIGTERM, then SIGKILL after 15 s), and its home is a `tempfile.TemporaryDirectory`, removed after.
- **Test first.** `test_node.py` failed on import (`cannot import name 'configure'`) before `configure.py` was written. The first real run (00:39:39) found a defect: the section pattern missed `[p2p]`, whose name holds a digit (`[rpc] laddr found 2 times`); fixed, and the run repeated.
- **The one download** (00:39:39): `cometbft_0.38.17_darwin_arm64.tar.gz`, 9,334,882 bytes, SHA-256 `0809221df1ed6b1471b266a8bbdc673331c7ac45f26c20af91bb383e3e6457a5`, equal to `SHA256SUMS-0.38.17.txt` and the pin; `cometbft version` prints 0.38.17. Later runs reused the cache. A manual `cometbft init` in a scratch folder, to read the written configuration, was removed after.

```text
$ sh notes/mission-3/research/reuse/roundtrip/run.sh
Fri Jan  1 00:40:26 EST 2027
~/.cache/byoo-cometbft/v0.38.17/cometbft
............                                                             [100%]
12 passed in 13.81s
$ pgrep -fl byoo-cometbft/v0.38.17/cometbft
(none: no node left running)
$ uv run --frozen ruff format --check notes/mission-3/research/reuse/roundtrip
8 files already formatted
$ uv run --frozen ruff check <roundtrip>/node/*.py <roundtrip>/tests/*.py
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/reuse/roundtrip
vocabulary: no listed word in notes/mission-3/research/reuse/roundtrip (13 terms, 0 allowed hits)
$ grep -rn 0.0.0.0 notes/mission-3/research/reuse/roundtrip
(no match)
```
