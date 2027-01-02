# Sources: production permissioned ledgers and smart-contract ledgers

This file reads one source kind of WP30's research loop (R-2): production ledgers, permissioned and public, and the smart-contract machinery around them. It sets each source on R-2's seven dimensions, sorts each mechanism into machinery or a declared rule (R-3), and gathers what the sources bear on request 6's folded questions. It chooses nothing and writes no contract text: the findings and 6.4's study are U2d's, the design U3's. The chief engineer's direction is cited by time (`notes/inputs/sequencing-engine.md`; `work-packages/WP28-decisions.md`, Thu 31 Dec 2026, 08:04, 08:09, 08:17); he is quoted nowhere here.

**Why these sources.** The unit brief names four: Hyperledger Fabric, CometBFT's ABCI++ with the Cosmos SDK, Ethereum's transaction pool and its typed transactions, and one oracle network (Chainlink). The fifth, the writer's choice, is **Canton with Daml**: it is permissioned like byoo (C-B4), its parties submit commands through hosts the custodian of a domain admits, a sequencer orders without reading content, and its command deduplication scopes an identity by its submitting parties and keeps it for a declared period. Those last two bear directly on 6.3 and 6.9, which neither Hyperledger Besu's permissioning nor Corda's notary would reach as closely.

**Words.** Each source's own words are kept when describing it, each glossed once in byoo's words where it first appears: a *transaction* is a signed request to change the shared ledger state (byoo's nearest word is a move, or a signal for an outside fact); the *mempool* or pool is where pending transactions wait to be ordered; a *nonce* is a number a submitter uses once to tell its submissions apart; a *block* is a batch of ordered transactions fixed together; *finality* is the point after which an ordered entry is never undone. A *smart contract* (Fabric's *chaincode*) is the program that holds the shared rules, byoo's nearest being a game's rules with the machinery. Fabric's *validation phase* and Canton's *validity checks* are those sources' names for the checks after ordering, not the glossary's *validation*. A source's own word for its access and endorsement rules is given here as *rule* or *requirement*, after the glossary's section 8. A blockchain's *oracle* brings an outside fact onto the ledger; in byoo that is either a sensor's reading taken in as an observation or an oracle's answer, and the text says which. byoo's *permissionless* means a game with no roles slot, which is a different sense from a public chain's; here *permissioned* means that who may submit, order or check is admitted by name. *Signal* and *verdict* are used as ruled at 08:28 (WP28-decisions). *Envelope* is cited as the contracts and EIP-2718 use it, and is not adopted (6.13).

## Sources

Every page was opened and read on 2026-12-31 (`TZ=America/New_York date`: Thu 31 Dec 2026, from 08:38). No page is quoted; each is described in this file's own words.

| Source | Link | Publisher or author | Read | Bears on |
|---|---|---|---|---|
| F1. Transaction Flow (Fabric documentation, main) | https://hyperledger-fabric.readthedocs.io/en/latest/txflow.html | Hyperledger Fabric project (Hyperledger Foundation), Read the Docs | 2026-12-31 | the phases of a transaction; the replay check at endorsement; channel write access |
| F2. The Ordering Service (Fabric documentation, main) | https://hyperledger-fabric.readthedocs.io/en/latest/orderer/ordering_service.html | Hyperledger Fabric project, Read the Docs | 2026-12-31 | ordering blind to content; block cutting; finality; Raft and SmartBFT; who sets the cutting parameters |
| F3. Using configtx.yaml to build a channel configuration (Fabric documentation, main) | https://hyperledger-fabric.readthedocs.io/en/latest/create_channel/create_channel_config.html | Hyperledger Fabric project, Read the Docs | 2026-12-31 | BatchTimeout and BatchSize as channel configuration; channel access rules |
| F4. Hyperledger Fabric: A Distributed Operating System for Permissioned Blockchains (EuroSys 2018), sections 3.2 to 3.4 and 4.2 | https://arxiv.org/abs/1801.10228 (PDF v2) | Androulaki, Barger, Bortnikov, Cachin and others (IBM Research and IBM), arXiv | 2026-12-31 | the transaction identifier from client and nonce; the ordering service's guarantees; deterministic cutting; invalid transactions kept; duplicates filtered after ordering |
| C1. ABCI++ methods (CometBFT specification, main branch) | https://github.com/cometbft/cometbft/blob/main/spec/abci/abci++_methods.md | CometBFT project, GitHub | 2026-12-31 | CheckTx and lanes; PrepareProposal and ProcessProposal; vote extensions; FinalizeBlock's per-transaction codes |
| C2. ABCI++ basic concepts (CometBFT specification, main branch) | https://github.com/cometbft/cometbft/blob/main/spec/abci/abci++_basic_concepts.md | CometBFT project, GitHub | 2026-12-31 | where the application decides block content; outside data by vote extensions; determinism |
| C3. Mempool (CometBFT documentation, next) | https://docs.cosmos.network/cometbft/next/docs/core/mempool.md | CometBFT project, docs.cosmos.network | 2026-12-31 | arrival order; recheck after a block; size limits; the cache of seen transactions; the application-held pool |
| S1. Transaction Lifecycle (Cosmos SDK documentation, latest) | https://docs.cosmos.network/sdk/latest/learn/concepts/lifecycle.md | Cosmos SDK project, docs.cosmos.network | 2026-12-31 | CheckTx and the ante handler; MaxBytes and MaxGas; atomic execution per transaction |
| S2. Transactions, Messages, and Queries (Cosmos SDK documentation, latest) | https://docs.cosmos.network/sdk/latest/learn/concepts/transactions.md | Cosmos SDK project, docs.cosmos.network | 2026-12-31 | sequence numbers as replay protection; unordered transactions |
| S3. Prepare Proposal (Cosmos SDK documentation, v0.53) | https://docs.cosmos.network/sdk/v0.53/build/abci/prepare-proposal.md | Cosmos SDK project, docs.cosmos.network | 2026-12-31 | the application's full say over a block's content; sequence order within a block |
| S4. ADR 070: Unordered Transactions | https://github.com/cosmos/cosmos-sdk/blob/main/docs/architecture/adr-070-unordered-account.md | Cosmos SDK project; changelog names yihuang, tac0turtle, alexanderbez, technicallyty; GitHub | 2026-12-31 | a timeout as an identity's span; bounded memory by pruning |
| E1. Transactions (ethereum.org, page updated 2026-12-13) | https://ethereum.org/en/developers/docs/transactions/ | ethereum.org | 2026-12-31 | account nonces; typed transactions; the lifecycle to finalized |
| E2. Ethereum gas and fees: technical overview (ethereum.org, page updated 2026-11-23) | https://ethereum.org/en/developers/docs/gas/ | ethereum.org | 2026-12-31 | the block gas target and limit; the base fee |
| E3. Command-line Options (go-ethereum) | https://geth.ethereum.org/docs/fundamentals/command-line-options | go-ethereum project | 2026-12-31 | pool limits; the replacement price bump; the lifetime of a queued transaction |
| E4. txpool Namespace (go-ethereum) | https://geth.ethereum.org/docs/rpc/ns-txpool | go-ethereum project | 2026-12-31 | pending and queued transactions, keyed by account and nonce |
| E5. EIP-2718: Typed Transaction Envelope (Final) | https://eips.ethereum.org/EIPS/eip-2718 | Micah Zoltu, Ethereum Improvement Proposals | 2026-12-31 | the type byte before a type's payload; the type inside the signed bytes |
| E6. EIP-1559: Fee market change for ETH 1.0 chain (Final) | https://eips.ethereum.org/EIPS/eip-1559 | Buterin, Conner, Dudley, Slipper, Norden, Bakhta; Ethereum Improvement Proposals | 2026-12-31 | the gas limit as a sizing rule and how far it may move per block |
| L1. Basic Request Model (historical) (Chainlink documentation) | https://docs.chain.link/architecture-overview/architecture-request-model | Chainlink documentation | 2026-12-31 | the request-and-answer flow of one contract and one oracle |
| L2. The oracle node's contract, `Operator.sol`, package `@chainlink/contracts` 1.5.0 (MIT) | https://cdn.jsdelivr.net/npm/@chainlink/contracts@1.5.0/src/v0.8/operatorforwarder/Operator.sol | Chainlink, npm package served by jsDelivr | 2026-12-31 | the request id from sender and nonce; the five-minute expiry; cancel and late answers |
| L3. ChainlinkClient API Reference (Chainlink documentation) | https://docs.chain.link/any-api/api-reference.md | Chainlink documentation | 2026-12-31 | the request-and-answer product marked deprecated |
| L4. Offchain Reporting (Chainlink documentation) | https://docs.chain.link/architecture-overview/off-chain-reporting | Chainlink documentation | 2026-12-31 | many nodes' readings combined into one signed report with a round id and a time |
| L5. Selecting Quality Data Feeds (Chainlink documentation) | https://docs.chain.link/data-feeds/selecting-data-feeds | Chainlink documentation | 2026-12-31 | the consumer's duty to detect stale values and pause |
| D1. Command Deduplication (Daml SDK 2.10.6 documentation) | https://docs.daml.com/app-dev/command-deduplication.html | Digital Asset, docs.daml.com | 2026-12-31 | the change id scoped by submitting parties; the deduplication period; duplicates and submissions in flight; retries |
| D2. Time on Daml Ledgers (Daml SDK 2.10.6 documentation) | https://docs.daml.com/concepts/time.html | Digital Asset, docs.daml.com | 2026-12-31 | ledger time chosen by the submitter; record time by the ledger; bounded skew |
| D3. Overview and Assumptions (Canton architecture, Daml SDK 2.10.6 documentation) | https://docs.daml.com/canton/architecture/overview.html | Digital Asset, docs.daml.com | 2026-12-31 | the sequencer's total order of opaque messages; confirmation rules; a domain-wide timeout; conflict locks; finality |

Searches whose results were not opened as pages (third-party tutorials, forks, patents) are not cited. Two pages were opened and gave nothing usable for this file: Chainlink's Data Feeds landing page and Price Feeds page, which carry no text on update triggers or staleness in what they serve; they are not cited above.

## How each source works

One table per source, on R-2's seven dimensions. "Not addressed" means the pages read are silent on it.

### Hyperledger Fabric (F1 to F4)

Fabric orders after it executes: a client has endorsing peers run the chaincode against their current state, without writing, collects their signed results (a read set with the version of each key read, and a write set), and sends the endorsed transaction to the ordering service; peers check each ordered transaction afterwards and commit only the valid ones (F1; F4, sections 3.2 to 3.4).

| Dimension | How Fabric works |
|---|---|
| Pending moves (the pool) | No shared pool is described. Endorsed transactions wait at the ordering service until a block is cut (F2; F4, 4.2). The ordering service may check whether a client may broadcast on a channel (F4, 3.3). |
| Ordering | A separate ordering service puts transactions into one total order per channel and does not read their content, run chaincode or hold ledger state; only channel configuration transactions are checked against the channel's rules (F2; F4, 3.3). The paper states four guarantees for each channel: correct peers deliver the same block at each number, each block carries the hash of the one before, no number is skipped, and no transaction is invented; fairness to clients is left to each ordering implementation (F4, 3.3). Raft (crash-tolerant) and SmartBFT (tolerating under a third faulty nodes) are the implementations named (F2). |
| Block or batch sizing | A block is cut when the first of a transaction count, a byte size or a time since the block's first transaction is reached (F3; F4, 4.2). The values are channel configuration, changed only by a configuration update that the channel's rules accept; by default a majority of the ordering organisations' administrators approves a change to the cutting parameters (F3). The time criterion is made deterministic by a time-to-cut message in the ordered stream: every ordering node cuts on the first such message for a block number, so all nodes cut the same blocks (F4, 4.2). |
| How observations clear | Not addressed as outside facts: a fact reaches the ledger only as a transaction. Because endorsers execute before ordering, results that depend on anything outside the shared state can disagree between endorsers and fail the endorsement requirement (F4, 3.2, design discussion). |
| Identities and replay | A transaction proposal (Fabric's name for the request sent to endorsers) carries the client's identity, a nonce the client uses once (a counter or random value), and a transaction identifier derived from the two (F4, 3.2). Endorsers check that it was not submitted before (F1). The ordering service does not prevent duplicates; they are filtered by the read-write check after ordering (F4, 3.3). That check compares the version of every key read with the current state, in block order, and marks a transaction invalid on any change (F4, 3.4). |
| Finality | Deterministic: a committed block is never reverted and the ledger does not fork (F2). Invalid transactions stay in the block, marked by a bit mask, and change no state; the paper keeps them for audit (F4, 3.4). Peers emit an event per transaction saying whether it was valid (F1). |
| Permissioning | Every client, peer and ordering node has an identity from its organisation's membership service provider (MSP). Each channel names who may read, write and administer it; each chaincode names which peers must endorse; the ordering service enforces read and write access to a channel (F1, F2, F3). Channels keep separate ledgers among subsets of organisations (F1; F4, 3.1). |

Where the application declares: the endorsement requirement per chaincode and the check after ordering are the application's; the cutting parameters are the channel's configuration; the ordering itself is not the application's (F2, F4).

### CometBFT and ABCI++ (C1 to C3)

CometBFT orders and replicates blocks; the application, behind ABCI++, decides what is valid and what goes into a block.

| Dimension | How CometBFT with ABCI++ works |
|---|---|
| Pending moves (the pool) | `CheckTx` lets the application check a transaction, without or with state, before it enters the mempool; one that fails is neither relayed nor put in a block (C1, C2). It is a filter only: it does not bind the block that later executes the transaction (C2). After each committed block the pool is checked again against the new state, unless turned off (C1, C3). The default pool keeps arrival order, so two nodes may hold different orders, and the application may need nonces to refuse out-of-sequence transactions (C3). An LRU cache of seen transactions skips repeats; pool size and transaction size are bounded by configuration (C3). An `app` pool type hands storage, checking and rechecking to the application (C3). |
| Ordering | `PrepareProposal` runs on the round's proposer and may reorder, drop or add transactions; it need not be deterministic (C1, C2). `ProcessProposal` runs on every validator and accepts or rejects the candidate block; it must be deterministic and cannot change the block, and the specification advises accepting where only part is invalid (C1, C2). Optional lanes: the application declares lane identifiers and their priorities in its `Info` response and assigns each transaction a lane in `CheckTx`; with none declared every transaction is in one lane (C1). |
| Block or batch sizing | `PrepareProposal` receives a byte bound and the application must drop transactions to stay within it (C1). |
| How observations clear | Vote extensions: each validator may attach application data to its precommit (`ExtendVote`, not deterministic), others check it (`VerifyVoteExtension`, deterministic, a rejection discarding the vote), and the accepted extensions reach the next height's proposer in `PrepareProposal` (C1). The pages do not name oracles, but the mechanism is general enough to carry outside data; a fact so gathered reaches a block one height after it was read (C1). |
| Identities and replay | CometBFT holds none beyond the seen cache; replay protection is the application's (C3). |
| Finality | `FinalizeBlock` hands the decided block to the application, which must execute it deterministically and return a code per transaction, zero only for a fully valid one; the commitments to the results go into the next block's header (C1, C2). The pages do not use the word finality and do not state a no-fork guarantee in those words (C2). |
| Permissioning | The validator set changes through the application's `FinalizeBlock` response (C1). Who may submit is not addressed beyond what the application's own `CheckTx` refuses (C2). |

Where the application declares: nearly everything about content: the pool filter, the lanes and their priorities, the block's composition within the byte bound, the acceptance of a candidate block, and the outside data carried by vote extensions (C1, C2).

### Cosmos SDK (S1 to S4)

The Cosmos SDK is a framework for the application side of ABCI++.

| Dimension | How the Cosmos SDK works |
|---|---|
| Pending moves (the pool) | `CheckTx` decodes a transaction and checks signatures, sequence numbers, fees and gas; those that pass wait in the pool (S1). Since ABCI++ the application can hold its own pool (S3). |
| Ordering | The application has full say over a candidate block: it can reorder, drop or inject transactions (S3). The default handler walks the application's pool and keeps transactions that verify, and for ordered transactions requires each signer's sequence numbers to rise by one within the block; with no pool it passes CometBFT's arrival order (S3). |
| Block or batch sizing | A block is bounded by bytes (`MaxBytes`) and by gas (`MaxGas`), enforced when the block is built and checked by `ProcessProposal` (S1, S3). |
| How observations clear | The SDK provides a check of vote extensions' signatures that requires more than two thirds of voting power (S3). Otherwise not addressed. |
| Identities and replay | Each account's sequence number is the replay protection of an ordered transaction (S2). An unordered transaction skips the sequence check and carries instead a timeout no later than ten minutes after block time; the ledger keeps one entry per signer and timeout, refuses a transaction whose entry exists or whose timeout has passed, and deletes entries once their timeout is earlier than block time, so the memory is bounded (S4). The ADR's Status reads accepted, not implemented; S2 describes the feature as available in v0.53 (S2, S4). |
| Finality | The messages of one transaction execute atomically: all or none (S1). Otherwise as CometBFT. |
| Permissioning | Not addressed in the pages read. |

Where the application declares: the pool's order, the block's content within bytes and gas, and whether a transaction is ordered by sequence or unordered with a timeout (S3, S4).

### Ethereum (E1 to E6)

| Dimension | How Ethereum works |
|---|---|
| Pending moves (the pool) | A go-ethereum node's pool holds *pending* transactions, ready for the next blocks, and *queued* ones, scheduled for later execution, which E3 calls non-executable (E3, E4). Both are keyed by sending account and then by nonce, and several transactions may share one account and nonce (E4). Slots are bounded per account and in all; a queued transaction is dropped after a lifetime, three hours by default (E3). |
| Ordering | Within one account, nonce order (E1). Across accounts a validator picks transactions into its block (E1); the sender's priority fee goes to the block producer (E6). The pages read give no further ordering rule. A pending transaction is replaced by another with the same account and nonce that pays at least a set percentage more, 10 by default and 100 for blob transactions (E3). |
| Block or batch sizing | A block's gas used may not pass its gas limit; the target is half the limit, and a base fee rises or falls by at most an eighth per block as use departs from the target (E2, E6). The limit may move by less than 1/1024 of the parent's per block and changes with validators' signalling and upgrades (E2, E6). |
| How observations clear | Not addressed by the ledger itself; outside facts arrive as transactions from oracle contracts (see Chainlink). |
| Identities and replay | The account nonce, rising by one per transaction, orders an account's transactions and names each one's place (E1). EIP-2718 wraps each transaction as a type byte followed by that type's payload, and recommends that the type byte be the first byte signed, so that a signature for one type is not valid for another; receipts are typed the same way (E5). |
| Finality | A block is first included, then justified, then finalized, after which change is very unlikely (E1). |
| Permissioning | None: anyone with an account submits (E1). |

Where the application declares: nothing about ordering or block size; a contract decides only what its own calls do. The gas limit is the producers' within the per-block bound (E6).

### Chainlink (L1 to L5)

L1 marks its request-and-answer flow as historical, and L3 marks the product deprecated in favour of newer offerings; it is read here because it is the clearest public statement of a request, a deadline and an answer on a ledger.

| Dimension | How Chainlink works |
|---|---|
| Pending moves (the pool) | A request is an on-chain transaction to the oracle node's contract, which stores a commitment for it and emits an `OracleRequest` event that the node's off-chain job reads (L1, L2). |
| Ordering | The answer is another transaction, ordered by the host chain like any other (L1). OCR's report is sent by one node on a randomised schedule, with others taking over if it is not confirmed in time (L4). |
| Block or batch sizing | Not addressed. The answer must carry at least a set amount of gas for the consumer's callback (L2). |
| How observations clear | The node's job fetches and converts outside data and calls the contract's answer function, which calls back the requester (L1, L2). The contract sets an expiry five minutes after the request; after it the requester may cancel and be refunded, and the cancel deletes the commitment, so a later answer fails; the answer path itself checks no time, so an answer after the expiry and before a cancel is still accepted on the chain (L2). In OCR, many nodes each sign a reading, a leader combines them into one report, and the contract checks the quorum's signatures and exposes the median with a time and a round id (L4). The consumer is told to detect stale, delayed or missing values and to define pause or fallback behaviour (L5). |
| Identities and replay | The request id is a hash of the requester's address and a nonce the requester gives; a request whose id already has a commitment is refused, and the answer deletes the commitment, so a second answer is refused (L2). |
| Finality | That of the host chain. |
| Permissioning | Only senders the node's contract authorises may answer (L2). OCR's report needs a quorum of the network's signatures (L4). |

Where the application declares: the job, the callback and the payment; the five-minute expiry is a constant of the contract, not the requester's (L2).

### Canton with Daml (D1 to D3)

| Dimension | How Canton with Daml works |
|---|---|
| Pending moves (the pool) | No shared pool is described. A submission is in flight from its sending to its completion; a second submission of the same change while one is in flight is refused as already in flight (D1). |
| Ordering | Each sync domain has a sequencer that only orders messages and delivers them to their named recipients; the content is encrypted and the sequencer does not see it (D3). Its total order is the domain's global time, which participants use to detect conflicts and to time out (D3). A participant locks each contract a transaction would consume when it checks the request, and rejects a later transaction that uses a locked contract, so between two conflicting transactions in flight the later in the sequencer's order is rejected (D3). |
| Block or batch sizing | Not addressed. |
| How observations clear | Not addressed as outside facts. Time is the one outside fact the pages treat: the submitter chooses a ledger time, the sequencer assigns a record time, and the two must lie within a bound the domain sets; the sequencer cannot check this bound, so the receiving participants do (D2, D3). A submitter can thus make a transaction be recorded before a given record time or fail, but cannot steer its result by record time (D3). |
| Identities and replay | The change id is the submitting parties, the application id and a command id the application chooses for the intended change (D1). A submission is a duplicate if a change with that id was accepted within the deduplication period, which the submission gives as a duration or an offset, or if one is in flight; a duplicate is refused naming the earlier accepted submission (D1). The participant guarantees a maximum period and may extend a period at its discretion; after the period a resubmission may be accepted again, so a change can be applied twice if retries outlast it (D1). A command that consumes a contract can succeed once only in any case, a repeat being refused because the contract is no longer active (D1). The application gives each submission a fresh submission id, echoed in the completion, to tie a completion to its submission (D1). |
| Finality | Once approved, accepted views are final and never removed from participants' records (D3). |
| Permissioning | Parties are hosted on participants; a domain chooses a confirmation rule that says which participants must confirm a view (a trusted party's, the signatories', or every informee's), trading trust against liveness; a mediator combines the responses into one verdict per request without seeing content (D3). If validity cannot be determined within a domain-wide timeout, the transaction is rejected (D3). |

Where the application declares: the command id and the deduplication period, within the participant's maximum; the domain declares its confirmation rule, its timeout and the time bound (D1, D2, D3).

## What machinery and what rule

Machinery is what every game would share, applied the same way whatever the game; a rule is what a game would declare through the ledger slot or another slot (R-3). A mechanism that a source fixes for everyone but whose value varies is split: the application of the value is machinery, the value a rule.

| Mechanism | Sources | Machinery or rule | Reason |
|---|---|---|---|
| One total order of everything that reaches the ledger, per ordering scope | F2, F4, D3, C2 | Machinery | Every source has exactly one; none lets the application decide whether there is an order, only what it contains. |
| An orderer that does not read content | F2, F4, D3 | Machinery | Fabric and Canton make it a defining feature; it keeps the order independent of any game's rules. |
| Checks after ordering, in order, with invalid entries kept and marked | F4, C1, D3 | Machinery | The order fixes which of two conflicting requests is checked first; keeping the invalid ones is fixed in Fabric for audit. |
| A version or lock check that makes a request stale when what it read has changed | F4, D3 | Machinery | It is the same for every chaincode; byoo's token and stale test (C-B1.2, C-B5.14) is this mechanism already. |
| When a batch is cut: count, bytes, time since the first entry | F3, F4 | Rule, applied by machinery | The values are channel configuration; cutting on the first criterion met, deterministically, is the orderer's. |
| A bound on a batch by cost (gas) | E2, E6, S1, S3 | Rule, applied by machinery | The limit is a declared value; refusing a batch that passes it is the machinery's. |
| Which entries a batch holds and in what order | C1, C2, S3 | Rule | ABCI++ hands this wholly to the application, inside the byte bound the machinery enforces. |
| Lanes, each with a declared priority | C1 | Rule | The application declares the lanes and assigns each entry one; CometBFT applies them. |
| The acceptance check on a candidate batch | C1, S3 | Rule, run by machinery | Deterministic and the application's; the machinery runs it and votes on its verdict. |
| A pool filter on entry, rechecked after each batch | C1, C3, S1 | Machinery, with rules inside | Running the filter and the recheck is CometBFT's; what it checks is the application's. |
| Per-actor sequence order (a nonce rising by one) | E1, S2, S3 | Rule | Ethereum fixes it for all; the Cosmos SDK lets a transaction opt out, so it is a choice a game can declare. |
| An identity's span, after which it is forgotten | S4, D1 | Rule, applied by machinery | The span is declared (ten minutes at most in S4; a period per submission, bounded by the participant, in D1); keeping and pruning are the machinery's. |
| An identity scoped by its submitter | F4, L2, D1, E4 | Machinery | Every source scopes it so (client and nonce, sender and nonce, submitting parties and command, account and nonce); none leaves it to the application. |
| Refusing a repeat in flight and naming the accepted one | D1 | Machinery | The same for every Daml application. |
| Replacement of a pending entry for a higher fee | E3 | Rule (economic) | A fee bump is a declared percentage, meaningful only where fees order entries; byoo's players are permissioned and pay no fee. |
| A type tag inside the signed or hashed bytes | E5 | Machinery | It is fixed for all transaction types so that no type's signature passes for another. |
| Outside data brought in by the orderers before the batch that uses it | C1, C2 | Machinery for the carriage, rule for the content | ABCI++ carries and checks extensions; what they hold is the application's. |
| A request for an outside fact with a commitment, an id and an expiry | L2 | Machinery for the call, rule for the deadline's value | The commitment and the id are the same for every request; the five minutes is a constant someone chose. |
| Combining many readings of one quantity into one value | L4 | Rule | The median and the quorum are the network's choice of combination. |
| Detecting stale outside data and pausing | L5 | Rule | Chainlink leaves it to each consumer. |
| A deadline after which an undecided request is rejected | D3 | Rule, applied by machinery | A domain parameter; rejecting on expiry is the machinery's. |
| Which confirmations a request needs | F1, F3, D3 | Rule | Fabric's endorsement requirement and Canton's confirmation rule are declared per chaincode or per domain. |
| Who may submit, read or change the ordering parameters | F2, F3, D3 | Rule, checked by machinery | Declared in the channel's or domain's configuration; enforced by the orderer. |

## Bearing on the folded questions

Each question is cited from request 6 (`notes/mission-3/design/requests/6-phase-3-findings.md`); today's byoo behaviour comes first, then what the sources show, then the options they suggest by how much changes. Nothing here leans.

### 6.2 What a refusal carries when several guards bear on one move

Today: the specification's reading is every kind found, each with its declared name; no clause says it, and his ruling (c), the game declares, is an input reopened here.
Evidence: ABCI++ returns one code per transaction, application-defined (C1); Daml reports one error code per completion (D1); Canton's mediator combines the per-view responses into one verdict per request under the domain's declared confirmation rule (D3); Fabric marks each transaction valid or invalid in a bit mask (F4, 3.4). None of the pages read shows a request refused with a list of reasons.
Options suggested: keep every kind found, as today; one code per request, the application choosing the code (ABCI++); a combination declared above the single check, as Canton's domain declares how responses combine (closest to ruling (c)).

### 6.3 A spent identity repeated by another actor (an input: the identity is scoped by its actor)

Today: C-B5.26 scopes an identity to its case; a different verified actor naming a spent identity is refused at the role check as not permissible to the role, and sees nothing of the first move (`tests/functional/test_move_identity.py`; WP27-decisions, Wed 30 Dec 2026, 20:09 and 20:14). The ruling of 07:57, an input here, makes that use a new move, decided on its merits.
Evidence: every source scopes an identity by its submitter: Fabric's identifier is derived from the client and its nonce (F4, 3.2); Chainlink's request id hashes the requester and its nonce (L2); Daml's change id includes the submitting parties (D1); Ethereum keys the pool by account and nonce (E4). Daml also shows the second half of the ruling: a command that consumes a contract can succeed once only, and a later one from anyone is refused because the contract is no longer active, which is a refusal on the state and not on the identity (D1).
Options suggested: the role check's refusal (today); the identity scoped by actor and case, the second actor's move decided on its merits (the input); the actor alone across cases, as Ethereum's account nonce is.

### 6.4 The covered fields of each version of the entry's byte form

Today: `COVERED` lists the fields per version in the code; C-B3's item (b) says only that the form is versioned with the schema version.
Evidence: EIP-2718 puts a type byte before each type's payload, leaves each payload's fields to the EIP that defines the type, and recommends the type byte inside the signed bytes so that one type's signature cannot pass for another's (E5). Each new field set is thus a new type with its own stated list; old types stay valid.
Options suggested: the list stays the code's, where from version 2 the version field is already covered, as EIP-2718 signs the type byte (today); each version names its fields and order in the contract, as EIP-2718 leaves each type's payload to its own EIP (option (b)); every version covers all fields but the hash (option (c)), which no source read uses.

### 6.5 A retry after the head moved

Today: an event built again on a new head has another id; C-B3.13 says only that a retry of the same event is safe; the base keeps no head.
Evidence: in Fabric the link to the previous block is made by the ordering service when it cuts a block, never by the submitter (F4, 3.3); in CometBFT the submitter sends a bare transaction, and the results' commitments go into the next block's header (C2); Canton's sequencer orders and timestamps and is not described as linking (D3). In none of them does a submission's identity cover a predecessor. Fabric's identifier is fixed by client and nonce before ordering (F4, 3.2). Daml tells a retry from a new change by the change id alone, the submission id being fresh on every attempt (D1). A Fabric transaction whose read versions changed is invalid after ordering and must be built again (F4, 3.4).
Options suggested: today, stated; the retry resends the entry as built and the append names its head (option (b)); the id taken without the predecessor (option (c)), the separation Fabric makes by linking at the ordering service and identifying at the submitter; a fourth shape, linking at batch cutting rather than per entry, follows if the design batches.

### 6.6 Events with no case

Today: entries with no case pass the check as one chain; each case has its own chain.
Evidence: each source keeps one total order per ordering scope (a Fabric channel's chain, a Canton sync domain's sequence, a CometBFT chain), with configuration blocks in the same chain; Fabric's channels each have their own total order, not coordinated with the others (F4, 3.1 and 4.6; F2; D3; C2). Ordering per key is by versions or locks inside the one order, not by a chain per key (F4, 3.4; D3).
Options suggested: today (case-less events form one chain); one chain per event kind; no chain for them; or, from the sources, one chain for the whole rig's sequence, with the case kept as a key the check can filter by, which changes C-B3.8's per-case chain.

### 6.8 One sensor for a variable, or several

Today: binding refuses a second sensor for a variable.
Evidence: OCR gathers each node's signed reading of one quantity and combines them into one report before it reaches the chain, which exposes the median with a time and a round id (L4); Chainlink advises comparing a single source with independent references and defining a fallback (L5). The ledger holds the combined value, not each reading.
Options suggested: one sensor per variable (today); several held apart, each with its source; several combined by a declared rule into one fact before the moves that read it clear, as OCR does upstream of the chain.

### 6.9 How long a spent identity is remembered

Today: as long as the held state; C-B5.26 is silent, and C-B5.16 says the working state grows only with unsettled moves.
Evidence: three patterns. A monotone counter per actor needs constant memory and never forgets (E1, S2). A request that carries its own expiry lets the ledger forget it after the expiry and refuse it as expired thereafter (S4, bounded at ten minutes). A declared period after which a repeat may be accepted again, with a maximum the host guarantees and an explicit warning that retries outlasting it can apply a change twice (D1). go-ethereum also drops a queued transaction after a lifetime (E3).
Options suggested: as long as the case is held (today, stated); a declared span after which a repeat is a new move (Daml's pattern); a declared span after which a repeat is refused as past its span (the Cosmos SDK's pattern); a per-actor counter that orders an actor's moves and needs no span (Ethereum's), which changes C-B5.26's identity from the caller's choice to a sequence.

### 6.10 What an actuation carries

Today: the write carries a value, the tokens, the declared status and the identity; the specification keys a receipt by the identity or the resolution's index; the glossary says an actuation carries its player and its time.
Evidence: Chainlink's request commits to the payment, the callback and the expiry, and its event names the requester; the answer names the request id (L2). Daml echoes a fresh submission id in each completion so that the application can tie a completion to its submission, besides the change id (D1). Fabric's proposal carries the client's identity and its nonce (F4, 3.2). Daml's ledger time is the requester's chosen time, bounded against the record time (D2).
Options suggested: as the specification has it (today, stated); the write carries the player, the time asked and a key by which the receipt names it, as a Chainlink request carries its requester and id and a Daml submission its id; the key alone.

### 6.11 A deadline for an oracle's call

Today: C-B2.6 names no bound; the declaration has only `latency`.
Evidence: Chainlink's expiry is a constant of the oracle node's contract, five minutes, which the requester cannot set; it only enables a cancel, and an answer after it is still taken unless the requester cancelled (L2). Canton rejects a request whose validity cannot be determined within a domain-wide timeout (D3). ABCI++ sets no deadline on vote extensions beyond the round itself (C1). Daml's retry advice sets a client-side deadline much shorter than the deduplication period (D1).
Options suggested: no bound in the base, the hookup's own (today, close to Chainlink, where the provider fixes it); a game-declared deadline after which the result is cannot be determined and a late answer is discarded; a deadline provisioned per hookup by the custodian (close to Canton's domain parameter). Chainlink adds a variant the request did not list: the deadline lets the requester withdraw, and a late answer counts unless it did.

### 6.13 The word envelope

Today: the glossary's *envelope* is the acceptable range of play; the contracts use it for a ledger event's wrapper.
Evidence: EIP-2718 names the type byte and payload around an Ethereum transaction a typed transaction envelope (E5), so the blockchain sources use the word for a wrapper.
Options suggested: the evidence shows only that the wrapper sense is the common one in the sources this research reads; it does not bear on which of request 6's three options holds.

Not borne on by these sources: 6.12 (what a tool of the adapter is).

## For the design loop

1. Take a single order made blind to content, with every check after it in that order and refused entries kept and marked (F2; F4, 3.3 and 3.4; D3).
2. Take batch cutting as declared values (count, size, time) applied deterministically by the machinery, the time criterion entering the order as an entry of its own (F3; F4, 4.2).
3. Take the application's say over a batch's content and order, inside bounds the machinery enforces, with lanes as one form of a declared priority among moves, beside the fixed clearing of observations first (R-3; C1; C2; S3).
4. Take a declared, bounded span for identities, with pruning, and say what a repeat after it gets (S4; D1); avoid unbounded identity memory.
5. Avoid fee-based ordering and replacement: they settle contention among parties who are not admitted by name, which byoo's permissioned players are (E3; E6; C-B4).
