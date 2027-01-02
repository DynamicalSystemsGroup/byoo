# Reuse survey: blockchain and replicated state machines

This file is WP32's survey of its first family (D-1 (1), unit U1; `work-packages/WP32-scope-of-work.md`). It judges each candidate against byoo's engine as the contracts state it: admission (C-B5.6 to C-B5.14), the decision and move state machines (C-B5.25, C-B5.26), sequencing (C-B5.28 to C-B5.37, E-1 to E-12 of `notes/mission-3/design/sequencing.md`, and the ledger slot's rules C-P4.7 to C-P4.13), and the ledger (C-B3, C-P4). It recommends nothing; the shortlist and the call are U6's (`reuse/recommendation.md`). WP30's `notes/mission-3/research/sequencing/sources-ledgers.md` is cited by its source ids (F1 to F4, C1 to C3, S1 to S4, E1, E3, D1 to D3) and not repeated; its sibling `sources-blockscience.md` bears on the discrete-event family (U2's) and is not needed here. Every page below was read on Thu 31 Dec 2026, from 17:29 (New York). Judged against dev at 4c7f8d7e6 (merged into this branch as b9410313c): C-B2 0.6, C-B3 0.8, C-B5 0.14, C-P3 0.5, C-P4 0.6, C-K7 0.3.

**What the family is.** A *replicated state machine* keeps copies of one state on several machines that all apply the same ordered list of inputs with the same deterministic transition, so that every copy ends in the same state. A blockchain is one kind: a *consensus* algorithm lets *validators* (the machines that agree the order) fix the next *block* (a batch of ordered *transactions*, each a signed request to change the shared state); the application then runs each transaction against the state and *commits* the result. The three steps are the family's core: deliver an ordered input, apply a deterministic transition, commit. *BFT* (Byzantine fault tolerant) consensus tolerates validators that lie, under a third of them; *Raft* tolerates only machines that stop. A *mempool* is where pending transactions wait; *finality* is the point after which an ordered entry is never undone. The family also holds append-only ledgers that need no consensus: a *Merkle tree* is a hash tree whose root commits to every entry, so that a short *inclusion proof* shows an entry is in it and a *consistency proof* shows a later tree extends an earlier one; a *transparency log* publishes such a tree with signed *checkpoints* (a size and root). Other outside words, once each: a *nonce* is a number a sender uses once; *gas* is a metered cost per transaction, paid in fees; the *proposer* is the validator that offers a round's block; a *vote extension* is data a validator attaches to its vote; a *lane* is a class of transactions with its own priority; the *EVM* is Ethereum's virtual machine for contract code; *Wasm* (WebAssembly) is a portable bytecode; a *pallet* is one module of a Substrate runtime; *proof-of-authority* admits validators by name rather than by stake; a *linearizable* read sees every write committed before it; *protobuf* is Google's schema and binary form for messages; a *source-available* licence publishes the code without an open-source grant. Each product's own words (Fabric's *chaincode* and *endorsement*, Canton's *sequencer* and *synchronizer*, Substrate's *extrinsic*) are glossed where the product is described.

**Why it bears on byoo.** The sequencing engine was designed from this family: WP30 took its pool, its batches, its ordering blind to content, its sequence index and its spans for identities from these sources (sources-ledgers, "For the design loop"), and the chief engineer likened an admitted decision to a signed transaction in a mempool (MISSION-3-decisions, Wed 30 Dec 2026, 14:30, 4.4). So the question is not whether the shape fits, but whether a tool that already runs the shape could carry byoo's engine, and at what cost to the contracts.

**Candidates beyond the named list.** Searched on GitHub, the projects' documentation and the web for BFT and Raft frameworks, permissioned ledgers and append-only ledgers: Hyperledger Besu; the Polkadot SDK (Substrate); the Raft libraries etcd-io/raft, hashicorp/raft and PySyncObj; immudb; Tessera with Trillian; Malachite; Amazon QLDB. Set aside with a line each: QLDB, Malachite, Corda, Ethereum's public chain, Hyperledger Iroha 2, Hyperledger Sawtooth, BigchainDB.

| Candidate | Fit | Licence | Live (latest release) | Python reach |
|---|---|---|---|---|
| CometBFT with ABCI++ | Carries a part: the sequencing machinery and a store for the ledger; not admission's resolution | Apache-2.0 | v0.40.1 and v0.38.27, 5 Dec 2026 | None maintained |
| Cosmos SDK | Carries a part: entry checks, per-actor order and spans, over CometBFT; brings accounts and fees | Apache-2.0 (core) | v0.55.2, 5 Dec 2026 | Client only |
| Hyperledger Fabric | Carries a part: content-blind ordering, batch cutting, the stale test, a store for the ledger; checks before ordering | Apache-2.0 | v3.1.6, 23 Dec 2026 (v2.5 LTS) | None |
| Canton with Daml | Carries a part: identities, content-blind ordering, guards and roles in Daml, the ledger; rules move to Daml | Apache-2.0 | Canton v3.8.1, 10 Dec 2026 | Client only |
| Hyperledger Besu | The ledger only, and poorly: fee and nonce ordering | Apache-2.0 | 26.12.1, 21 Dec 2026 | Client only |
| Polkadot SDK (Substrate) | Carries a part: a three-valued pool check, order by dependency tags, spans; a Rust runtime | Apache-2.0 runtime; GPL-3.0 client | polkadot-stable2612, 21 Dec 2026 | Client only |
| Raft libraries | Carries a part: one replicated order and a deterministic transition, for the rig's working state | Apache-2.0, MPL-2.0, MIT | etcd raft v3.7.0; hashicorp raft v1.8.0; PySyncObj 0.3.17 | Native (PySyncObj) |
| immudb | The ledger: a tamper-evident store behind the custodian's pipeline | BSL 1.1 (server); Apache-2.0 (client) | v1.12.6, 31 Dec 2026 | Client only |
| Tessera (Trillian) | The ledger: a transparency log, with signed checkpoints and proofs | Apache-2.0 | Tessera v1.0.4, 16 Jul 2026 | None |

**The answers in short.** (1) *Admission and sequencing.* Deliver, transition, commit maps onto E-1 to E-12 almost step for step, and CometBFT's ABCI++ is the closest single fit. It breaks at three places, each a contract's meaning: byoo's resolution reads the sensors and the estimate's oracle at its index and actuates outward (C-B5.34, C-B5.35, C-B5.14), which a deterministic replayed transition cannot do; the base keeps no store and rebuilds nothing from the log (C-B3.17, C-P4.6), which is the opposite of how a replicated state machine recovers; and a rig is one process per deployment (C-B5.23), so consensus among validators buys nothing today. (2) *Ordering.* By block or batch, cut by a proposer (CometBFT, Besu, Substrate), by an ordering service on count, bytes or time (Fabric), by a sequencer's total order (Canton, Tessera), or by a leader's log (Raft); inside a batch by arrival, per-sender counter, fee, priority or dependency tags. byoo's closed list (C-P4's Interface) already keeps every field but the fee, and a priority or dependency tags computed from content. (3) *Guards and refusals.* Every candidate gives a per-transaction code or error, and the refused entry is often kept in the order (CometBFT, Fabric, Substrate), as byoo keeps a refused request's index (C-B5.33). None has byoo's strengths (MUST, SHOULD, MAY: C-P2.5) or warnings, and only Substrate's pool check has a third value like cannot be determined. byoo's guards would stay byoo's code. (4) *The ledger as the custodian's.* Yes, without a contract change: the store behind the pipeline is the custodian's (C-B3's Interface, "Moved"; C-P4.3), the engine writes each predecessor's hash from the head it keeps for the case, or for the events with no case, so a store receives entries already linked (C-B3.8, C-B5.16), and the anchor is the custodian's choice (C-B3.9). immudb, Tessera, a Fabric channel or a Canton synchronizer can each sit there. The *logs* (C-B3.16, one bounded line per call) need no ledger product.

**The engine's functions against the four closest candidates.** Each cell names the candidate's step that does the function's work, or "none". It is the base for the entries below and for U6's ranking.

| Function | CometBFT with ABCI++ | Hyperledger Fabric | Canton with Daml | Polkadot SDK |
|---|---|---|---|---|
| E-1 receive, two instants | A transaction reaches `CheckTx`; a source instant rides in it | A proposal goes to the endorsers | A command carries the submitter's ledger time (D2) | An extrinsic reaches the pool |
| E-2 check at entry | `CheckTx`; one that fails is never in a block (C1) | Endorsement, which runs the whole chaincode (F1) | A repeat in flight is refused (D1) | The runtime's pool check: valid, invalid or unknown |
| E-3 wait | The mempool, checked again after each block (C3) | At the ordering service until a block is cut (F2) | In flight until completion (D1) | The pool, by tags, then priority |
| E-4 close a batch | The consensus round; `PrepareProposal` within a byte bound (C1) | Count, bytes or time since the first (F3) | Not addressed in D3 | The block's author (not read here) |
| E-5 order | `PrepareProposal`, with optional lanes (C1) | The ordering service, blind to content (F2) | The sequencer, blind to content (D3) | Dependency tags, then priority |
| E-6 fix the sequence | Height and place in the block | Block number and place (F4, 3.3) | The sequencer's order, as record time (D3) | Block number and extrinsic index |
| E-7 clear a signal | None; outside data by vote extensions, one height late (C1) | None; outside reads split endorsers (F4, 3.2) | None; time is the only outside fact (D2) | Not read here |
| E-8 resolve a request | `FinalizeBlock`, one code per transaction (C1) | The endorsement and version checks after ordering (F4, 3.4) | Each participant's checks; the mediator's verdict (D3) | Dispatch; a failure raises `ExtrinsicFailed` |
| E-9 keep identities | The application's (C3) | Client and nonce, checked at endorsement (F1; F4, 3.2) | Change id over a declared period (D1) | Nonce as tags; stale and future refused |
| E-10 actuate | None | None | None | None |
| E-11 record | The block; result commitments in the next header (C2) | The block, with its validity mask (F4, 3.4) | Each participant's record, final (D3) | The block and its events |
| E-12 reply | The code from `CheckTx`, then from `FinalizeBlock` (C1) | An event per transaction, valid or not (F1) | A completion naming its submission (D1) | The extrinsic's events |

## CometBFT with ABCI++

**What it is.** A BFT consensus engine in Go that orders and replicates blocks for an application behind ABCI++, its application interface: `CheckTx` filters the mempool, `PrepareProposal` lets the round's proposer choose a block's content, `ProcessProposal` lets every validator accept or reject it, and `FinalizeBlock` hands the decided block to the application, which returns one code per transaction (C1, C2, C3). The specification allows applications in many languages.

**Fit.** Carries a part: the sequencing machinery, and a store for the ledger. `CheckTx` is entry (C-B5.29): a transaction it refuses is never in a block, so it takes no index, as byoo's refusal at entry takes none (WP30-decisions, 09:41 (3)). The mempool is the pool (C-B5.30); `PrepareProposal` closes and orders a batch (C-B5.31, C-B5.32); `FinalizeBlock` fixes each item's index and resolves it in order, a refused transaction keeping its place with a non-zero code (C-B5.33, C-B5.35, under the null of C-P4.13). Admission's resolution does not fit: `FinalizeBlock` must be deterministic and replayable, but byoo's resolution reads the sensors at its index, calls the estimate's oracle and actuates writes conditionally on tokens (C-B5.10, C-B5.14, C-B5.35; C-B1.2). Those reads would have to enter the order first, as signals or as vote extensions (C1), and the actuation would run after commit beside the chain, its receipt coming back as a signal (C-B5.27 already does this for a late receipt). The state machines (C-B5.25, C-B5.26) would stay byoo's code inside the application. Batch closing is the consensus round's, not C-P4.8's criteria: a count or time can be the application's choice inside `PrepareProposal`, but the null (each request closes its batch) means a block per request.

**Meets as they stand.** C-B5.28 (arrival order; a source instant must ride in the transaction), C-B5.29, C-B5.30, C-B5.32 (the application orders inside a block; nothing obliges it to read content), C-B5.33, C-B5.34's execute answer (a signal at its own index, which a transaction carries as it stands), C-B5.36 (replay protection is the application's: C3); C-P4.10, C-P4.11, C-P4.12 as application logic; C-B3.8 (entries arrive already linked); C-B3.9: the custodian can take the anchor, the chain's last entry's hash, from the store, proven against its block hash.

**Would change.** C-B5.34 and C-B5.35: a reading and an estimate's answer enter the order before the move that reads them, and an observation no longer reads the sensors at the request's index (contract's meaning, for him). An execute's answer already enters as a signal (C-B5.34, his ruling 15:47 Q2 (b)), which CometBFT carries as it stands. C-P4.6 and C-B3.17: the application rebuilds its state by replaying blocks after a restart (contract's meaning); this holds where the blocks serve as the ledger; if they do not, replay is the Raft case, a physical choice behind C-B5.16; WP28-decisions, Thu 31 Dec 2026, 01:59 (the restart a phase 4 input; low-level call). C-B5.23: one process per deployment becomes a node and an application, and several validators if several custodians share a rig (contract's meaning). C-P4.8: the block's byte bound returns, which WP30-decisions, 09:41 (4) left to phase 4 (low-level call).

**Licence.** Apache-2.0.

**Maturity and liveness.** v0.40.1 and v0.38.27, both 5 Dec 2026; v0.38.x, which brought ABCI 2.0, is the supported line in the README; commits in the last week. The engine of the chains built on the Cosmos SDK (S1); no user list was read.

**Python reach.** None maintained. The one Python ABCI library, py-abci, is archived (last release v0.8.4, June 2023) and targets Tendermint 0.34 and ABCI 0.17, before ABCI++; a Python application would need its own protobuf bindings.

**Sources.** C1, C2, C3 (sources-ledgers). <https://github.com/cometbft/cometbft> (README, supported versions) and its releases; <https://github.com/cometbft/cometbft/blob/main/spec/abci/README.md> (applications in many languages); <https://github.com/davebryson/py-abci> (archived; README). All read 2026-12-31.

## Cosmos SDK

**What it is.** A Go framework for the application side of ABCI++: modules, accounts with sequence numbers, an *ante handler* (the chain of checks run before a transaction's messages: signatures, sequence, fees, gas), messages that execute atomically, and an application-held mempool (S1 to S4). Its enterprise modules add a proof-of-authority validator set run by an admin, under a separate licence.

**Fit.** Carries a part, over CometBFT: everything said there, plus ready parts for entry and identities. The ante handler is entry (C-B5.29); an account's sequence number is a per-actor counter (C-P4.11); an unordered transaction with a timeout is a span after which a repeat is refused (C-P4.12, S4). But identity is per account across all cases, where byoo scopes it by actor and case (C-B5.26), and the framework brings tokens, fees and gas that byoo's permissioned players do not pay (sources-ledgers, "For the design loop", 5). A game's rules would be a Go module, so the Python specification would be reimplemented.

**Meets as they stand.** As CometBFT, with C-P4.11 and C-P4.12 (the refused-after-span sequel) from the framework.

**Would change.** As CometBFT. Also C-B5.26 and C-P4.12's other sequel (a repeat after the span as a new move): the framework's sequence is per account, not per case, and its timeout refuses (contract's meaning if adopted as is; MISSION-3-decisions, Wed 30 Dec 2026, 14:30, 4.3, the identity as a nonce, is met in spirit). C-P4.8: gas as a batch bound (WP30-decisions, 09:41 (4); low-level call).

**Licence.** Apache-2.0 for the core; the enterprise proof-of-authority and group modules carry a source-available evaluation licence.

**Maturity and liveness.** v0.55.2, 5 Dec 2026, with v0.53.9 the same day; daily commits. The pages read name no users.

**Python reach.** Client only: cosmpy (Apache-2.0, v0.12.2, May 2026).

**Sources.** S1 to S4 (sources-ledgers). <https://github.com/cosmos/cosmos-sdk> and its releases; <https://github.com/cosmos/cosmos-sdk/tree/main/enterprise/poa> (README and licence notice); <https://github.com/fetchai/cosmpy>. All read 2026-12-31.

## Hyperledger Fabric

**What it is.** A permissioned ledger that executes, then orders, then checks: endorsing peers simulate a transaction's *chaincode* (its smart contract) and sign a read set and a write set; a content-blind ordering service (Raft, or SmartBFT since v3.0) cuts blocks by count, bytes or time; peers then check each transaction's *endorsement* requirement (which peers must sign) and the versions of what it read, keeping invalid transactions in the block, marked (F1 to F4). Identities come from each organisation's membership service.

**Fit.** Carries a part: content-blind ordering and batch cutting (C-B5.32; C-P4.8's count and time, F3), the stale test (the version check after ordering is C-B5.14's token check, sources-ledgers, "What machinery and what rule"), refused entries kept and marked (C-B5.33), and the channel ledger as a store. But it checks before it orders: chaincode runs at endorsement against the state before ordering, so byoo's checks would run before the sequence index, where C-B5.7 and C-B5.35 run them at it. The nearest value is C-P4.13's batch one (a batch's requests read one shared state, not each other's), with the stale test catching conflicts; but Fabric's shared state is each endorser's at simulation, before ordering, not the state the batch's signals left. Membership services can stand as the authority (C-B4), and channels as ordering scopes.

**Meets as they stand.** C-B5.14, C-B5.29 (a failed endorsement is never ordered), C-B5.32, C-B5.33; C-P4.8 (count, time), C-P4.13 in part; C-B4.1 by a membership service; C-B3.8 (entries arrive already linked); C-B3.9: the custodian can take the anchor, the chain's last entry's hash, from the store, proven against its block hash.

**Would change.** C-B5.7 and C-B5.35: the checks run before ordering, against unsequenced state (contract's meaning). C-B5.34: as CometBFT, since endorsers that read outside data disagree (F4, 3.2) (contract's meaning). C-P4.8: bytes as a criterion (WP30-decisions, 09:41 (4); low-level call). C-B5.23 (contract's meaning).

**Licence.** Apache-2.0.

**Maturity and liveness.** v3.1.6, 23 Dec 2026, and v2.5.17, 17 Dec 2026; v2.5 is the long-term support line. Commits this week.

**Python reach.** None: chaincode and the Fabric Gateway client are Go, Node and Java; fabric-sdk-py's last release is a 2020 beta for Fabric 1.4.

**Sources.** F1 to F4 (sources-ledgers). <https://hyperledger-fabric.readthedocs.io/en/latest/whatsnew.html> (v3 SmartBFT; v2.5 LTS); <https://github.com/hyperledger/fabric> and its releases; <https://github.com/hyperledger/fabric-gateway>; <https://github.com/hyperledger/fabric-sdk-py>. All read 2026-12-31.

## Canton with Daml

**What it is.** Daml is a language for multi-party contracts; Canton runs them. Parties are hosted on participant nodes; each *synchronizer* (Canton 3's name for a sync domain) has a sequencer that totally orders encrypted messages it cannot read and a mediator that combines confirmations into one verdict per request (D3). Commands are deduplicated by submitting parties, application and command id over a declared period (D1); the submitter's ledger time is bounded against the sequencer's record time (D2). A Daml template states preconditions with `ensure`, a choice is granted to its `controller`, a choice body refuses with `assertMsg` or `abort`, and a transaction succeeds or fails whole.

**Fit.** Carries a part, and the closest in spirit: permissioned parties, ordering blind to content, an identity scoped by its submitter with a span, two instants. In byoo's terms `controller` is a grant (C-K1), `ensure` a MUST guard over the posterior state, `assertMsg` one over the parameters (C-B5.9), and deduplication C-B5.26 with C-P4.12. But the rules would be written in Daml, replacing the rules slot's declarations (C-P2), and Daml has no SHOULD warning, no third verdict and no estimate (C-B5.10). Nothing in it observes or writes an outside system of record (C-B1): actuation and receipts would sit outside, as with CometBFT. As a ledger it is a strong multi-party record: each party keeps the views it saw, and accepted views are final (D3).

**Meets as they stand.** C-B5.26 and C-P4.12 (period and a new move after it; the change id lacks the case, which the command id can carry), C-B5.28 (ledger time and record time), C-B5.7 (each participant's validity checks run after sequencing, D3), C-B5.29, C-B5.32, C-B5.8 (`controller` reads only the party), C-B5.11 in part (one error per command); C-P4.11's bound in spirit (a domain-wide timeout rejects an undecided request, D3; MISSION-3-decisions, Thu 31 Dec 2026, 12:58, 8.3); C-B4 by party hosting; C-B3.9: the custodian can take the anchor, the chain's last entry's hash, from the store, proven against its participants' records.

**Would change.** C-P2 and C-P2.5: rules in Daml, with no SHOULD or MAY strength and no cannot-be-determined verdict (contract's meaning). C-B5.10 and C-B5.34: no estimate's oracle call inside a transaction (contract's meaning); an execute's answer can enter as a command of its own, as C-B5.34 has it. C-B5.23 (contract's meaning).

**Licence.** Apache-2.0 for the Canton repository and Daml.

**Maturity and liveness.** Canton v3.8.1, 10 Dec 2026, after v3.8.0 (3 Dec) and v3.7.7 (8 Dec); Daml SDK 2.10.6, 17 Aug 2026, for the 2.x line. The Canton 3.x documentation has moved to docs.canton.network; production users were not established from the pages read.

**Python reach.** Client only: dazl (Apache-2.0, v8.9.0) serves Canton 2.x's Ledger API and is not for 3.x; for Canton 3.x the pages read name no Python client.

**Sources.** D1, D2, D3 (sources-ledgers). <https://docs.daml.com/daml/intro/5_Constraints.html> (preconditions, assertions, atomic transactions; SDK 2.10.6); <https://github.com/digital-asset/canton> (README) and its releases; <https://github.com/digital-asset/daml>; <https://github.com/digital-asset/dazl-client> (README); <https://docs.canton.network/build/3.4/reference/daml/templates.html> (the move notice). All read 2026-12-31.

## Hyperledger Besu

**What it is.** A Java Ethereum client for public and private networks; QBFT, a proof-of-authority BFT consensus in which at least two thirds of approved validators sign each block, is its recommended consensus for private networks. Node and account permissioning restrict who connects and what an account may do; local permissioning binds only the node that holds it.

**Fit.** The ledger only, and poorly. As an Ethereum client it orders by account nonce and fee (E1, E3), which byoo excludes (C-P4's Interface); guards would be EVM contract code; local account rules are not enforced in blocks other nodes produce. As a store behind the pipeline it works but adds an EVM and gas for nothing byoo needs.

**Meets as they stand.** C-B3.8 (entries arrive already linked); C-B3.9: the custodian can take the anchor, the chain's last entry's hash, from the store, proven against its block hash.

**Would change.** C-B5.32 and C-P4.10: fee ordering, with WP30-decisions, 09:41 (2), the call those clauses embody (with the clause, contract's meaning). C-B5.34, C-B5.35, C-B5.23, as CometBFT.

**Licence.** Apache-2.0.

**Maturity and liveness.** 26.12.1, 21 Dec 2026; daily commits.

**Python reach.** Client only, over Ethereum's JSON-RPC.

**Sources.** E1, E3 (sources-ledgers). <https://docs.besu-eth.org/private-networks/concepts/permissioning>; <https://docs.besu-eth.org/private-networks/how-to/configure/consensus/qbft> (updated 21 Dec 2026); <https://github.com/hyperledger/besu> and its releases. All read 2026-12-31.

## Polkadot SDK (Substrate)

**What it is.** A Rust framework for chains: a runtime compiled to Wasm, written with FRAME pallets, and a client with a transaction pool. Each *extrinsic* (a transaction or other input from outside the chain) is checked for the pool by the runtime, which returns valid, invalid or unknown. A valid one carries a priority, the tags it `requires` and `provides`, a `longevity` in blocks and whether to propagate it; the pool orders by the dependency graph of tags, then priority. Invalid kinds include stale and future (a nonce too low or too high) and bad proof; unknown kinds include cannot look up. An included extrinsic whose dispatch fails stays in the block and raises an `ExtrinsicFailed` event.

**Fit.** Carries a part, conceptually the richest. The pool check is three-valued, like a byoo verdict: unknown is cannot be determined (C-B5.9). Tags generalise the per-actor counter: an actor's next request requires the tag its last one provides (C-P4.11). Longevity, and a transaction's birth-block era, give a span after which it is invalid (C-P4.12). A failed dispatch keeps its place (C-B5.33). But priority is computed by the runtime from the call, so ordering reads content (C-B5.32), a runtime is Rust, and the client is GPL. Resolution's outside reads break as for CometBFT.

**Meets as they stand.** C-B5.29 (invalid at the pool takes no place), C-B5.33, C-P4.11 (by tags), C-P4.12 (a span, after which a repeat is refused; the other sequel, a new move, has no counterpart in the pool and stays byoo's code).

**Would change.** C-B5.32 and C-P4.10 where priority is used, and tags other than account and nonce (contract's meaning), or none if every priority is equal and the tags are account and nonce. C-B5.34, C-B5.35, C-P4.6, C-B5.23, as CometBFT.

**Licence.** Apache-2.0 for the runtime primitives and FRAME (for example `sp-runtime`, `frame-executive`); GPL-3.0-or-later with the Classpath exception for client crates such as the transaction pool.

**Maturity and liveness.** polkadot-stable2612, 21 Dec 2026; daily commits. It is the SDK Polkadot itself is built with; no user list was read.

**Python reach.** Client only: py-substrate-interface (Apache-2.0, v1.9.0, 26 Nov 2026).

**Sources.** <https://github.com/paritytech/polkadot-sdk/blob/master/substrate/primitives/runtime/src/transaction_validity.rs> (ValidTransaction, InvalidTransaction, UnknownTransaction); <https://github.com/paritytech/polkadot-sdk/blob/master/substrate/frame/system/src/lib.rs> (`ExtrinsicFailed`); the crates' `Cargo.toml` licence lines; <https://github.com/paritytech/polkadot-sdk/releases>; <https://github.com/polkascan/py-substrate-interface>. All read 2026-12-31.

## Raft libraries (etcd-io/raft, hashicorp/raft, PySyncObj)

**What it is.** Libraries that keep one replicated log among a few machines and apply each committed entry to a deterministic state machine. etcd-io/raft (Go) implements only the algorithm, leaving storage and transport to the user, and runs etcd, Kubernetes, CockroachDB and TiKV. hashicorp/raft (Go) calls an `FSM.Apply` on each committed entry and returns its value to the proposer; it ran Consul. PySyncObj replicates a Python class's state by Raft, with log compaction and membership changes.

**Fit.** Carries a part: one total order and a deterministic transition, with no blocks, fees or guards. The leader's log order is arrival order, C-P4.10's null. Its use for byoo is the rig's working state (C-B5.16: positions, the queued moves with each sent actuation's status, spent identities and the execute answers held under them, the chains' heads, the pool), replicated so that a restart is established from what the rig holds rather than read as cannot be determined. That is a physical choice behind C-B5.16, not a contract change, as long as the replicated log is not byoo's ledger (C-P4.6). Admission, the machines and the batch rules stay byoo's code on top.

**Meets as they stand.** C-B5.16, C-B5.33 (the log's index only grows), C-P4.10's null, C-B5.37 (linearizable reads, etcd raft).

**Would change.** C-B5.23 only if the rig runs on several machines (contract's meaning); WP28-decisions, Thu 31 Dec 2026, 01:59 (the restart a phase 4 input) is where it would land (low-level call).

**Licence.** etcd-io/raft Apache-2.0; hashicorp/raft MPL-2.0; PySyncObj MIT.

**Maturity and liveness.** etcd-io/raft v3.7.0, 23 Jun 2026; hashicorp/raft v1.8.0, 16 Sep 2026; PySyncObj 0.3.17, 30 Aug 2026, a small project.

**Python reach.** Native: PySyncObj. The Go libraries: none.

**Sources.** <https://github.com/etcd-io/raft> (README, users); <https://pkg.go.dev/github.com/hashicorp/raft> (FSM, `ApplyFuture.Response`); <https://github.com/bakwc/PySyncObj> (README); the three repositories' releases. All read 2026-12-31.

## immudb

**What it is.** A database in Go, run as a server or embedded, holding key-value, document or SQL data that is only ever added to: every write is a new version, and clients verify reads and the history against a cryptographic state they keep, so the server need not be trusted. A write may carry preconditions (a key must exist, must not exist, or must not have changed since a given transaction).

**Fit.** The ledger: a tamper-evident store behind the custodian's pipeline (C-B3, "Moved"). byoo's entries keep their per-case chains and the chain of no case (C-B3.8); immudb's verified state, held by the custodian, backs the anchor for C-B3.9. The not-modified precondition resembles C-B1.2's token, but that is a domain adapter's matter, not the ledger's. It carries no admission or ordering.

**Meets as they stand.** C-B3.8 and C-B3.14 by storing each entry as built, its predecessor's hash and schema version included; C-B3.9: the custodian can take the anchor, the chain's last entry's hash, from the store, proven against its verified state; C-B3.13 (a retry tells by the entry's id, C-B3.5); C-P4.6 (the base reads nothing back).

**Would change.** None.

**Licence.** Business Source License 1.1 from v1.9DOM.2: production use is allowed except a competing hosted or embedded offering, and each version becomes Apache 2.0 four years after its publication. The Python client is Apache-2.0.

**Maturity and liveness.** v1.12.6, 31 Dec 2026; daily commits.

**Python reach.** Client only: immudb-py (v1.6.0, 14 Dec 2026), with the preconditions.

**Sources.** <https://github.com/codenotary/immudb> (README; LICENSE); <https://github.com/codenotary/immudb/blob/master/embedded/store/preconditions.go>; <https://github.com/codenotary/immudb-py> and its releases. All read 2026-12-31.

## Tessera (with Trillian)

**What it is.** A Go library for tile-based transparency logs (the C2SP tlog-tiles interface): it assigns each entry an index, adds it to a Merkle tree, and serves a signed checkpoint, the tree's hashes as tiles and the entries in entry bundles (tlog-tiles' word, not byoo's bundle), all as static files, from which a client computes any inclusion or consistency proof; best-effort deduplication is optional. Trillian, its predecessor, is in maintenance mode and recommends Tessera for new logs.

**Fit.** The ledger, as evidence: a public, append-only record whose checkpoints a custodian can publish or witness, and whose proofs let anyone check an entry without the whole log. It sits behind the pipeline as immudb does, and its checkpoint is the strongest proof for C-B3.9's anchor in this family. It orders only by arrival into one global tree, so byoo's per-case chains and the chain of no case stay in the entries.

**Meets as they stand.** C-B3.8 (entries arrive already linked); C-B3.9: the custodian can take the anchor, the chain's last entry's hash, from the store, proven against its checkpoint; C-B3.13 (met if the custodian's pipeline drops a repeat by its id before the log; Tessera's own deduplication is best-effort); C-P4.6.

**Would change.** None; one global tree beside the per-case chains and the chain of no case is the 6.6 option sources-ledgers names, not required.

**Licence.** Apache-2.0 (both).

**Maturity and liveness.** Tessera v1.0.4, 16 Jul 2026, with commits today; Trillian v1.8.1, 8 Dec 2026, maintenance only. Tessera's README draws on a decade of running transparency logs in production.

**Python reach.** None official; tlog-scales (PyPI) is a third-party, work-in-progress tlog-tiles reader; the API is plain HTTP.

**Sources.** <https://github.com/transparency-dev/tessera> (README) and its releases; <https://c2sp.org/tlog-tiles> (checkpoint, tiles, proofs); <https://github.com/florolf/tlog-scales> (README: work in progress); <https://github.com/google/trillian> (README, maintenance notice) and its releases. All read 2026-12-31.

## Set aside

- **Amazon QLDB.** Its support ended on 31 July 2025; AWS points to Aurora PostgreSQL (<https://www.infoq.com/news/2024/07/aws-kill-qldb>, read 2026-12-31).
- **Malachite.** A Rust library of Tendermint consensus, alpha and unaudited by its own README; it adds nothing over CometBFT for a rig one custodian runs (<https://github.com/circlefin/malachite>, v0.9.0, read 2026-12-31).
- **Corda.** Set aside by WP30 for these questions (sources-ledgers, "Why these sources"); its latest open-source tags are of a 4.15 release line.
- **Ethereum's public chain.** Fee ordering and no admission by name (sources-ledgers, "For the design loop", 5).
- **Hyperledger Iroha 2.** Its latest core release is still a v2.0.0 release candidate, rc.2.1 (June 2025); later tags are SDK builds.
- **Hyperledger Sawtooth.** Archived on GitHub since February 2024.
- **BigchainDB.** No commits since July 2024.
