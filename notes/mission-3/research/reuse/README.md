# The reuse record: tools that could carry the engine, and the ledger as evidence

## 1. What this record is

This is the record of WP32, the reuse spike for the engine (`work-packages/WP32-scope-of-work.md`). byoo's engine is admission, the sequencing engine with its two state machines, and the ledger. The chief engineer asked whether battle-tested tools could carry it better than code of byoo's own, even at the cost of some low-level calls, and what a ledger must hold to stand as evidence for entities run largely by software (`MISSION-3-decisions.md`, Thu 31 Dec 2026, 17:21). The record answers in three deliverables:

- **D-1, the survey (G1):** one file per family, each candidate judged against byoo's contracts by clause id.
- **D-2, the recommendation (G2):** `recommendation.md`, a trade of three engines against building (`WP32-decisions.md`, 19:35) and one call: adopt, wrap behind a slot, or build. U7's proof, under `proofs/`, follows it.
- **D-3, the evidentiary burden (G3):** `evidence.md`, requirements from public sources, each set beside C-B3 and C-P4.

The record changes no contract, `spec/` or `uv.lock`, and adopts nothing: any adoption is a later package. Changes to a contract's meaning are marked for him; low-level calls are preferred defaults (`MISSION-3-decisions.md`, 17:17). It is not indexed in `notes/mission-3/research/README.md`, whose sections and Items table `tests/scripts/test_research_record.py` checks (D-4), and it is not legal advice.

## 2. Method

- **One entry form.** Every tool file opens with what the family is, why it bears on byoo, the candidates searched beyond the scope's list, and a summary table (candidate, fit, licence, liveness, Python reach). Each candidate then has one entry with fixed labels, in order: what it is; its fit; the contracts it meets as they stand; the contracts it would change; licence; maturity and liveness; Python reach; sources with the date read. A candidate set aside gets one line with its reason (R-1). `evidence.md` has its own form: an opening, a table of requirements, and notes per topic.
- **Judged against dev's contracts by clause id** (R-2): C-B1 to C-B5, C-P1 to C-P6, C-K1 to C-K7 (`notes/mission-2/architecture/contracts/`) and E-1 to E-12 (`notes/mission-3/design/sequencing.md`). Each file names the dev commit and the contract Versions it judged against in its opening. Every file was judged at `4c7f8d7e6`; the contracts and `sequencing.md` are unchanged from there to `50469cdf6`, where `recommendation.md` was written; it was rechecked against WP30-U13's merge, at `a002dd89d` (its section 5).
- **A low-level call against a contract's meaning** (17:17). Where a candidate would revise a decisions row, the row is named by file and time and marked either *low-level call* (a preferred default, revisable with its reason in a trace) or *contract's meaning* (what a clause promises), and the latter is marked for him.
- **Sources** (R-3). Public sources only, each linked with the date read. WP30's `sources-ledgers.md` and `sources-blockscience.md` (in `notes/mission-3/research/sequencing/`) are cited by source id and not repeated. No private source is named or quoted, and no read-only clone was read by a command run inside it.
- **Two defaults of the scope.** A candidate's fit is read against the engine's functions as the contracts state them (default 2, section 3). Where C-B3 and C-P4 meet a requirement of `evidence.md` only in part, it is marked not met, with what is missing (default 6).
- **Each file was reviewed fresh** before it merged, with its claims rechecked after dev moved; each unit's trace (`work-packages/WP32-Un-trace.md`) records what was read, the calls its writer made and its review rounds.

## 3. The criteria

A candidate's fit is judged against these functions of the engine (default 2), each as its clauses state it:

| Function | Clauses |
|---|---|
| Admission | C-B5.6 to C-B5.14 |
| The decision and move state machines | C-B5.25, C-B5.26 |
| Sequencing | C-B5.28 to C-B5.37; E-1 to E-12; the ledger slot's rules, C-P4.7 to C-P4.13 |
| The ledger | C-B3, C-P4 |
| The slots and the bindings | C-P1 to C-P6, C-K1 to C-K7; C-B1, C-B2, C-B4 |

For each, an entry says whether the candidate carries it, carries a part (which), or does not fit, with the reason. `recommendation.md` weighs four options on the same rows, these functions among them, with only his problem-level rulings as constraints (`WP32-decisions.md`, 19:33 and 19:35, in place of default 5's ranking).

## 4. Index

| File | Unit | Finding |
|---|---|---|
| [`blockchain.md`](blockchain.md) | U1 | Deliver, transition and commit map onto E-1 to E-12 almost step for step, and CometBFT with ABCI++ comes closest, but every candidate that would carry admission or sequencing breaks a contract's meaning at resolution's outside reads, the base's keeping no store, or one process per rig; stores such as immudb and Tessera sit behind the custodian's pipeline with no change |
| [`discrete-event.md`](discrete-event.md) | U2 | Every kernel's tie rule ends in arrival, as C-B5.32's does, but each orders by the event's own time first, none admits or keeps a ledger, and their clocks are a simulation's; their best place is a test bench, and they leave one gap, which batch takes an item arriving at a batch's closing instant |
| [`state-machines.md`](state-machines.md) | U3 | Statechart engines carry only C-B5.25's table, which byoo already holds in a few lines, and synchronous languages are a reading of batches, not a runtime; the verification tools (TLA+, P, Hypothesis's stateful testing) check what is load-bearing and change no contract |
| [`event-sourcing-workflow.md`](event-sourcing-workflow.md) | U4 | An event store can be the custodian's pipeline, and a durable workflow the job behind an oracle, each with no contract changed; none carries admission or the one sequence across cases without changing a contract's meaning |
| [`evidence.md`](evidence.md) | U5 | Twenty-four requirements: against C-B3, 3 met, 16 not met, 5 not addressed; against C-P4, 6 met, 1 not met, 17 not addressed; the gaps lie mostly outside the entry's form (trusted time, an outside anchor, proofs, a seal, the agent's principal, an erasable payload), and three are his |
| [`recommendation.md`](recommendation.md) | U6, U6b, U6c | Adopt, on a trade of three engines against building: CometBFT as the engine's sequencing machinery, the game's rules its application in Python, with its one problem-level revision (a write's applied or stale state arrives as a signal after commit) yielded by him (19:51), so it rests on no open one, and the rest low-level; TLA+ and Hypothesis's stateful testing check it beside the trade; its proof, a Python ABCI++ round trip, is a later package's |
| [`roundtrip/README.md`](roundtrip/README.md) | WP33 | That proof: the fishery's fixed sequence through one pinned CometBFT node gives the base's outcomes on all ten calls, with the actuation inside `FinalizeBlock` and again through an actuator worker outside it; the operating profile holds on the game, and twelve findings go to his review (`roundtrip/findings.md`) |

## 5. Words

The glossary's words (`docs/vocabulary/glossary.md`) name byoo's own things. Outside words are kept in their tools' or sources' senses. Each is glossed below once, gathered from the five files, each of which may keep its own gloss too; the tag names the file: (1) `blockchain.md`, (2) `discrete-event.md`, (3) `state-machines.md`, (4) `event-sourcing-workflow.md`, (E) `evidence.md`. Where a tool's word is also a byoo word (*actor*, *bundle*, *guard*, *signal*, *query*), it is the tool's only where that tool is described. cadCAD's words are used as `sources-blockscience.md` glosses them (2).

- *actions*, a tool's: code run on a transition, not byoo's actions (3).
- *active object*: a tool's concurrent unit with its own event queue (3).
- *activity*, or *step*: a durable workflow's outside call, with timeouts and retries (4).
- *actor*, a tool's (XState, Ptolemy II, QP): a concurrent unit with its own state and mailbox, not the contracts' actor, the one who calls (3).
- *aggregate*: an entity whose state is replayed from its own stream (4).
- *algorithmic entity*: LoPucki's term for an entity that no person directs (E).
- *anchor*: as C-B3 uses it, a hash the custodian holds outside the ledger (E).
- *ante handler*: the Cosmos SDK's chain of checks run before a transaction's messages: signatures, sequence, fees, gas (1).
- *atomic model*: DEVS's timed state machine, with a time advance, external and internal transitions and an output function (2).
- *bag*: an unordered multiset of the inputs an atomic model takes at one instant, in Parallel DEVS (2).
- *BFT* (Byzantine fault tolerant): consensus that tolerates validators that lie, under a third of them (1).
- *block*: a batch of ordered transactions, fixed together by consensus (1).
- *bounded* checking: model checking that stops at a depth (3).
- *BPMN*: a standard notation for business processes (4).
- *Bundle*, Hypothesis's: a named pool of generated values, not byoo's bundle (3).
- *chaincode*: Fabric's smart contract (1).
- *checkpoint*: a transparency log's signed statement of its size and root (1).
- *command*: a request to change an aggregate; its *command handler* decides, and emits events or rejects it (4).
- *commit*: the step after which a replicated state machine's transition is applied and kept (1).
- *confluent transition* (`δcon`): how Parallel DEVS settles an input that coincides with an internal transition (2).
- *consensus*: an algorithm by which validators agree the next block (1).
- *consistency proof*: the list of hashes that shows a later Merkle tree extends an earlier one (1, E).
- *coupled model*: DEVS's wiring of atomic models by their inputs and outputs (2).
- *DAO*: the statutes' name (Wyoming, Utah) for an entity run largely by software; Wyoming's *algorithmically managed* DAO vests its management in a smart contract (E).
- *DES* (discrete-event simulation): a clock that advances from one event to the next, each event changing the state at one instant (2).
- *DEVS*: Zeigler's Discrete Event System Specification, a formalism (2).
- *durable workflow*, or *durable execution*: a program whose progress is checkpointed, so that after a crash it resumes where it stopped (4).
- *dynamic consistency boundary* (Axon): a check of an append against the events a query over tags selects, not one stream's version (4).
- *endorsement*: Fabric's requirement of which peers must sign a transaction's simulated result (1).
- *event queue*: a kernel's list of scheduled events in time order (OMNeT++'s *future event set*) (2).
- *event store*: a store that keeps every change as an immutable event appended to a stream, and rebuilds state by replaying it (4).
- *EVM*: Ethereum's virtual machine for contract code (1).
- *execution control chart*: an IEC 61499 function block's state machine (3).
- *expected version*: the version a writer read; an append carrying it succeeds only if the stream is still at that version, which is *optimistic concurrency* (4).
- *external transition* (`δext`): a DEVS atomic model's step on an input and the time elapsed (2).
- *extrinsic*: Substrate's transaction or other input from outside the chain (1).
- *fairness*: an assumption that an action continuously or repeatedly enabled is eventually taken (3).
- *finality*: the point after which an ordered entry is never undone (1).
- *formal verification*: checking a design against stated properties by tool, not the glossary's verification of a game (3).
- *function block*: IEC 61499's unit of event-driven code (3).
- *gas*: a metered cost per transaction, paid in fees (1).
- *guard*, a tool's (SCXML's `cond`): a true-or-false condition on a transition; a byoo guard is three-valued and has a strength (C-P2.5) (3).
- *hiding commitment*: a value that binds its maker to a datum without revealing it (E).
- *history*: a durable workflow's record of progress (4).
- *idempotent*: a repeat changes nothing more (4).
- *incident* (Zeebe): a failed job held for a person (4).
- *inclusion proof*: the short list of hashes that shows one entry is under a Merkle root (1, E).
- *inductive* checking: model checking that shows a property holds at every depth (3).
- *internal transition* (`δint`): a DEVS atomic model's step when its time advance runs out (2).
- *JVM*: the Java virtual machine (4).
- *kernel*: the loop that takes a simulation's next event (2).
- *keyed hash*: a hash computed with a secret key, so that without the key it cannot be linked to its input (E).
- *KIP*: a Kafka improvement proposal (4).
- *lane*: a class of transactions with its own priority (1).
- *linearizable*: of a read, one that sees every write committed before it (1).
- *liveness* property: one that says something good eventually happens (3).
- *macrostep*: SCXML's handling of one event, made of *microsteps*, each taking one set of transitions (3).
- *mempool*: where pending transactions wait (1).
- *Merkle tree*: a hash tree whose root commits to every entry, hashing entries in pairs, level by level (1, E).
- *model checker*: a tool that explores every reachable state of a written specification and returns a counterexample trace when a stated property fails (3).
- *nonce*: a number a sender uses once (1).
- *notification log* (the eventsourcing library): a numbering of every event of an application in commit order (4).
- *output function* (`λ`): what a DEVS atomic model emits just before an internal transition (2).
- *pallet*: one module of a Substrate runtime (1).
- *Parallel DEVS* (PDEVS): DEVS in which an atomic model takes all its simultaneous inputs as one bag (2).
- *partition* (Kafka): one ordered log; an *offset* is an entry's place in it (4).
- *process* (SimPy, salabim): a Python generator that yields to wait (2).
- *projection*: a view built by reading streams (4).
- *proof-of-authority*: admission of validators by name rather than by stake (1).
- *proposer*: the validator that offers a round's block (1).
- *protobuf*: Google's schema and binary form for messages (1).
- *qualified (trust service) provider*: one audited and listed under eIDAS, whose services carry the presumptions the regulation gives (E).
- *Raft*: consensus that tolerates only machines that stop (1).
- *reaction*: one logical step of a synchronous language, reading all its inputs at once; Esterel calls it an *instant*, and its present-or-absent values *signals*, neither in byoo's sense (3).
- *real-time mode*: a kernel's clock paced to the wall clock (2).
- *refinement*: a proof that a detailed design does only what an abstract one allows (3).
- *replicated state machine*: copies of one state on several machines, each applying the same ordered inputs by the same deterministic transition (1).
- *run-to-completion*: one event handled fully before the next is taken (3).
- *safety* property: one that says nothing bad happens (3).
- *seal*: the EU's signature of a legal person (E).
- *sequencer* and *synchronizer*: Canton's orderer of messages it cannot read, and the domain it orders (1).
- *SMT* (satisfiability modulo theories): a solver for logic over integers and data (3).
- *source-available*: a licence that publishes the code without an open-source grant (1, 4).
- *statechart*: Harel's state machine with nested states, parallel regions and history (3).
- *stream*: one ordered sequence of events, often one per entity (4).
- *synchronous language*: a language that reacts in discrete logical steps, each reading all its inputs at once (3).
- *Temporal's signals, queries and updates*: asynchronous messages, outside reads and tracked writes to a running workflow, not the glossary's *signal* or *query* (4).
- *time advance* (`ta`): how long a DEVS atomic model's current state lasts (2).
- *time-stamp token*: a third party's signed statement that a given hash existed at a given time (E).
- *trace validation*: a check that a program's recorded runs are runs the specification allows (3).
- *transaction*: a signed request to change a ledger's shared state (1).
- *transparency log*: an append-only log whose keeper publishes signed heads (checkpoints) that anyone can check (1, E).
- *validator*: a machine that takes part in agreeing the order (1).
- *virtual object* (Restate): keyed state with one writer per key (4).
- *vote extension*: data a validator attaches to its vote (1).
- *Wasm* (WebAssembly): a portable bytecode (1).
- *WORM*: storage that can be written once and never rewritten (E).
- *zero-member LLC*: Bayern's term for an LLC whose sole manager is software (E).

`evidence.md` also glosses the mission record's word for entities run largely by software, a word the glossary avoids (section 8) because it suggests that no one answers for an agent; this record says *entities run largely by software*, and the agent, with its principal.
