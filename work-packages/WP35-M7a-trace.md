# WP35-M7a: trace

G-R2, credentials kept in the block store, named by M3 and traded here under the standing rule of 02:22. The page is `notes/mission-3/research/mitigations/credentials.md`; the proof is in `notes/mission-3/research/mitigations/proofs/` (`credentials_app.py`, `credentials_test.py`). Worktree `byoo-wt/WP35-M7a`, branch `WP35-M7a`, from `dev` at `0a0c062e2`. Times are from `TZ=America/New_York date`.

## What was read

- The briefs: `work-packages/briefs/wp35-common.txt` and `wp35-m7a-brief.txt`. `AGENTS.md`. `work-packages/WP35-scope-of-work.md`, whole. `WP35-decisions.md`, every row. `MISSION-3-decisions.md`, the rows of 02:08, 02:09 and 02:22.
- M3's page and proof on branch `WP35-M3` (`1da11e899`, `9ed2861aa`), by `git show`: `refusals.md` (sections 1, 4 and 7 in full), `proofs/refusals_app.py`, `proofs/refusals_test.py`, and the head of its trace.
- WP33's round trip: `app/fishery_app.py`, `compare.py` (`rpc`, `started`, `BINARY`), `node/configure.py`, `node/fetch.py` (`cache_root`), `tests/conftest.py`.
- The contracts: C-B4 (Interface and C-B4.1 to C-B4.8) in `bindings.md`; C-B3.8, C-B3.13, C-B3.17 and C-B3.18; C-B5.1 to C-B5.7, C-B5.16, C-B5.26 and C-B5.29 in `adapter.md`.
- `spec/`: `functional/base.py` (`Who`, `ended`, `with_actor`, `ALLOWED`), `logical/components.py` (`Custodian`, `bind`'s `binds`, `Declared`), `functional/evaluate.py` (where fills are taken), `physical/component_map.py` (`s-authority-state`), `physical/trace.py` (`d8-issuer-in-who`). `tests/contract_examples/fishery.py` (`Yard`, `Run`). `tests/support/harness.py` (`emulated_bind`).
- `notes/mission-3/design/sequencing.md`, E-2 and section 9; `notes/mission-3/design/trade-studies/roles.md`, criterion 3 and its cells; `notes/mission-2/physical/deployment.md` and `notes/mission-2/physical/trace.md`, gap 14.
- The glossary, section 8, read by eye.
- Public sources, each read on Fri 01 Jan 2027 between 03:07 and 03:10 (links in the page's section 2): CometBFT v0.38.17 `spec/abci/abci++_methods.md` and `config/toml.go`; Cosmos SDK v0.50.13 `docs/docs/learn/advanced/01-transactions.md`; Envoy's JWT authentication filter reference (latest, unpinned); RFC 6750, section 5; OWASP's Logging Cheat Sheet.

No private source was opened. No command was run inside a reference clone. No real credential was used: every credential and key is a synthetic test value, the key drawn per test with `secrets.token_bytes`.

## Calls, with their reasons

| Time | Call | Reason |
|---|---|---|
| 03:08 | Option (a): identification at entry beside the node; the block carries the actor, the roles and entry's tag | The only option that drops the credential at entry (C-B5.29), keeps it out of every store (C-B4.4), replays from the blocks alone and assumes no credential form (C-B4.8). The gateway pattern (P-4) |
| 03:08 | `FinalizeBlock` checks no tag and asks no authority | A replay must not depend on the key or on the authority's later answers (P-5: short-lived credentials fail a later check) |
| 03:08 | The tag is an HMAC from the standard library | No new dependency (the scope's default 7); one validator. Ed25519 for several validators is G-C1's option (ii), a recorded call when it arises |
| 03:08 | The actor as `<iss>#<sub>` in `Who.subject` | `spec/physical/trace.py`, `d8-issuer-in-who`: the issuer rides there until `Who` gains a field |
| 03:09 | `Verified` swaps the rig slot's `identify` through `dataclasses.replace` and a fresh `Evaluator` | `Declared.binds` is a read-only mapping and the fills are taken when the evaluator is built; WP33's and `spec/`'s files stay unedited |
| 03:09 | The file scan also looks for the credential in hex | The RPC takes transactions in hex; a scan for raw bytes alone would miss a hex copy in a log |
| 03:10 | The gap test asserts the three stores found by a one-off run (block store, consensus log, transaction index) | Shows the scan finds the gap where it is, so the closed run's empty scan means something |
| 03:11 | No contract text; one reading of C-B4.4 and C-B5.2 for his sight (the block keeps each call's actor and roles) | The block is the call's own record, as the ledger's events carry the actor; no later call reads it |
| 03:11 | G-C1 (the tag key) traded in the page; G-C2 (WP33's application keeps a credential it is sent) placed as a C6 matrix row | The standing rule of 02:22; G-C2 is G-R2 on the harness, not a defect of WP33's fixed sequence |
| 03:11 | The roles study's criterion 3 named as touched, with no rescore asked; WP32's engine trade not touched | The block's copy of actor and roles is the engine's and falls on every option alike; the mitigation changes nothing in the engine |

## The proof, test first

1. `credentials_test.py` was written first. Run: `ModuleNotFoundError: No module named 'credentials_app'`, 1 error.
2. `credentials_app.py` written. Run: 3 failed, 3 passed (`TypeError: 'mappingproxy' object does not support item assignment`, `Declared.binds` is read-only).
3. The binding rebuilt with `dataclasses.replace`. Run: 6 passed.
4. A one-off run (in the session's scratch folder, not kept) listed the files holding the credential on WP33's path: `data/blockstore.db/000001.log`, `data/cs.wal/wal`, `data/tx_index.db/000001.log`. The gap test now asserts those three stores, and the scan looks for hex too. Run at 03:10: 6 passed in 6.12s.

Each node was started and stopped by its own PID through `compare.started`; no other process was stopped. No test sleeps on the clock: each waits on the node's state.

## The checks' output

Run at 03:13, after the last edit to the proof (a docstring line), from the worktree's root:

```text
$ uv run --frozen ruff format --check <the page, the two proof files, this trace>
4 files already formatted
$ uv run --frozen ruff check --no-force-exclude <the two proof files>
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/mitigations
vocabulary: no listed word in notes/mission-3/research/mitigations (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.41s
$ uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest notes/mission-3/research/mitigations/proofs/credentials_test.py -q
6 passed in 6.08s
```

The vocabulary script takes a folder, so this trace's section 8 words were checked by eye. The page's pasted run is this last one.
