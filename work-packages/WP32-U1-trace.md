# WP32-U1: trace of the blockchain and replicated state machine survey

The unit writes `notes/mission-3/research/reuse/blockchain.md` (WP32 D-1 (1); the common brief, `work-packages/briefs/wp32-common.txt`). Worked from Thu 31 Dec 2026, 17:29, to 17:40 (New York, from `TZ=America/New_York date`). Public sources only; no private source was opened. Local reference clones were not read: every source was a public web page, a GitHub repository read through the GitHub API, or WP30's sources file.

## What was read in the repository

The WP32 scope, the common brief, `AGENTS.md`, and the basis rows of `MISSION-3-decisions.md` at 17:17 and 17:21. The contracts: `adapter.md` (C-B5.1 to C-B5.37, with the state machines' table), `parts.md` (C-P4), `bindings.md` (C-B3, and C-B1.2, C-B1.6, C-B1.14, C-B4.1, C-B4.2, C-B4.4 by grep), `README.md` (ids, refusal types). `notes/mission-3/design/sequencing.md` (E-1 to E-12). WP30's `sources-ledgers.md` in full (its ids are cited, not repeated) and `sources-blockscience.md`'s source table. The decision row headers of WP26, WP28, WP30, WP31 and MISSION-3, with the full rows of WP30-decisions 09:19 and 09:41 and MISSION-3-decisions 14:30 and 14:35. The glossary's word list and section 8; `scripts/check.sh` and the vocabulary script's terms. The first draft read the contracts at the branch's cut, before WP30-join merged; after the review round (below) they were read again on dev at 4c7f8d7e6, merged into the branch as b9410313c, at the Versions C-B2 0.6, C-B3 0.8, C-B5 0.14, C-P3 0.5, C-P4 0.6 and C-K7 0.3.

## What was searched

| Query or page | Where | What it settled |
|---|---|---|
| Repository metadata and latest release for the named candidates and others in the niche | GitHub API: cometbft, cosmos-sdk, fabric, canton, daml, besu, polkadot-sdk, etcd-io/raft, hashicorp/raft, PySyncObj, immudb, immudb-py, trillian, tessera, malachite (two orgs), py-abci, fabric-sdk-py, fabric-gateway, corda, iroha, py-substrate-interface, dazl-client, cosmpy, sawtooth-core, bigchaindb | Licence, archive state, last push, latest release and date for every table row |
| immudb LICENSE | GitHub | BSL 1.1 from v1.9DOM.2, the use grant, Apache 2.0 after four years |
| polkadot-sdk crate licences | `Cargo.toml` of `sp-runtime`, `frame-executive`, the client transaction pool | Apache-2.0 runtime; GPL-3.0-or-later with Classpath exception client |
| `transaction_validity.rs`, `frame/system/src/lib.rs` | polkadot-sdk on GitHub | Valid, invalid, unknown; priority, requires, provides, longevity; `ExtrinsicFailed` |
| immudb `preconditions.go` | GitHub | The three write preconditions |
| py-abci, dazl-client, PySyncObj, Tessera, Trillian, Malachite, etcd raft, Canton READMEs | GitHub | Python reach; Tessera's purpose; Trillian's maintenance notice; Malachite's alpha status; etcd raft's users |
| Cosmos SDK `enterprise/poa` README | GitHub | A proof-of-authority module, under a source-available licence |
| CometBFT README and `spec/abci/README.md` | GitHub | Supported line; applications in many languages |
| Fabric "What's new" | hyperledger-fabric.readthedocs.io | SmartBFT in v3.0; v2.5 LTS |
| hashicorp/raft | pkg.go.dev | `FSM.Apply`, `ApplyFuture.Response`; Consul |
| Besu permissioning and QBFT pages | docs.besu-eth.org (redirected from besu.hyperledger.org) | Local and account permissioning; QBFT recommended for private networks |
| Daml "Add Constraints to a Contract" | docs.daml.com (SDK 2.10.6), fetched and stripped locally because the fetch tool returned only its menu | `ensure`, `assertMsg`, atomic transactions |
| tlog-tiles | c2sp.org | Checkpoint, tiles, entry bundles; clients compute proofs |
| QLDB end of support | web search, then InfoQ, 26 Jul 2024 | Support ended 31 Jul 2025 |

Pages that failed or gave nothing: AWS's QLDB developer guide (404); docs.polkadot.com and developers.polkadot.com transaction pages (redirect, then 404); docs.immudb.io (404); Besu's permissioning plugin page (404); docs.rs for `sp-runtime` 51 (its build failed); Daml 2.10.6 templates and choices reference pages (only the menu came back); the Canton 3.4 templates page (a notice that the docs moved). None is cited for content; the Canton notice is cited only for the move.

## Judgement calls

1. **Which candidates beyond the list.** Besu, the Polkadot SDK, the Raft libraries, immudb and Tessera get entries: each bears on one of the four questions in a way the named four do not (Substrate's three-valued pool check and dependency tags; Raft as the only native-Python order; immudb and Tessera as stores behind the pipeline). Malachite, QLDB, Corda, Ethereum's public chain, Iroha 2, Sawtooth and BigchainDB are set aside with a line each, by liveness or by WP30's earlier reasons.
2. **The Raft libraries are one entry.** They share the question (one replicated order for the rig's working state) and differ only in language and licence; three entries would repeat one judgement.
3. **"Custodian logs" read as both of byoo's records.** The glossary keeps the *ledger* (the realisation, behind the custodian's pipeline, C-B3) apart from the *logs* (the custodian's one line per call, C-B3.16). The survey answers for the ledger (yes, with no contract change, since the store is the custodian's) and says the logs need no ledger product.
4. **Contract's meaning against low-level call.** A change to what a clause promises (C-B5.34, C-B5.35, C-P4.6, C-B3.17, C-B5.23, C-B5.7, C-B5.32, C-P2.5) is marked contract's meaning, for him. A row is marked low-level call where its clause names it as deferrable (C-P4.8's byte bound, phase 4: WP30-decisions 09:41 (4)) or where its clause keeps its promise (WP28-decisions 01:59, the restart); a row embodied in a clause whose meaning changes goes with that clause, for him (WP30-decisions 09:41 (2), with C-B5.32 and C-P4.10, for Besu). Where a row is met, it is cited under *Meets*, not *Would change*. These marks were re-judged against dev at 4c7f8d7e6; 15:02 and 15:14 are no longer cited, since an execute's answer is already a signal on dev.
5. **Fabric's checks before ordering.** Read as a change to C-B5.7 and C-B5.35, not as a fit to C-P4.13's batch value: endorsers read the state before ordering, not the state the batch's signals left. The entry says so rather than claim the batch value is met.
6. **Claims kept to what was read.** Production users are named only where a page read names them (etcd raft's README; hashicorp raft's Consul); elsewhere the entry says none was read. Claims first drafted from memory and not found in a page read were cut: a query at the committed height for CometBFT, reverted transactions kept in Besu blocks, Substrate's release cadence and users, immudb's tree form, a Canton 3.x Python client.
7. **CometBFT's Python reach is "none maintained".** py-abci is archived and predates ABCI++; that ABCI admits many languages is noted, but no maintained Python path exists.
8. **The function table.** A table of E-1 to E-12 against the four closest candidates was added to the opening, as the base U6 will rank from; each cell cites a sources-ledgers id or a page read here, and "not read here" where nothing was read.
9. **No recommendation.** The file names fits and costs only; the call is U6's (D-2).

## Checks

`uv run --frozen ruff format --check` on the file: formatted. The prose vocabulary check as `scripts/check.sh` runs it: no listed word; run again with `--base notes/mission-3/research/reuse`: no listed word. No local path in the file.

## Review round (PASS WITH FIXES), after merging dev

Recorded on Thu 31 Dec 2026, 17:49 (New York). dev was merged into the branch (b9410313c), and the survey's claims were checked against it. Claims that rested on superseded text, all fixed:

- C-B3.8: the predecessor's hash was said to be the pipeline's to supply; on dev the engine writes it from the head it keeps for each chain (C-B5.16, C-B5.33), so a store receives entries already linked.
- C-B5.34, C-B5.37, C-B2.6: an execute's answer was treated as not sequenced, with WP30-decisions 15:02 and 15:14 cited as calls to revise; on dev it is a signal at its own index (his ruling 15:47, Q2 (b)), which CometBFT carries as it stands. Now under *Meets* for CometBFT; Canton's line names it too.
- C-B5.16: the working state now also holds the chains' heads and the execute answers kept under identities; the Raft entry lists them, and CometBFT's restart change now cites C-B3.17 with C-P4.6 rather than C-B5.16.
- C-B3.8 and C-B3.9: a chain is a case's or the one chain of events with no case; every per-case mention now names both, and each anchor claim says the custodian takes the chain's last entry's hash from the store, proven against the store's own root.
- *Envelope*: C-B3 0.8 renamed it *bundle*; the survey does not use either word for the event's wrapper, so nothing changed.
- C-B5.33, C-B5.35 (*wait*), C-B5.36, C-P3.5: the claims made (a refused request keeps its index; resolution under the null) still hold.

Other fixes from the review: the basis line in the opening; one gloss each for twelve outside words; Canton's E-4 cell; the closed list's excluded fields (fee, and priority or tags computed from content); Substrate's tags; Tessera's deduplication and Python reach (tlog-scales, third-party, work in progress); Iroha's last core release (rc.2.1, June 2025).

