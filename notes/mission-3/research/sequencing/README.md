# The sequencing research record

## 1. What this record is

This is the research record of WP30, the sequencing engine brought to design parity (`work-packages/WP30-scope-of-work.md`, deliverable D-2, requirements R-2 and R-3, goals G2 and G4). It gathers what the spike and the three source files found: it compares the sources and byoo on R-2's seven dimensions, merges their sorting of mechanisms into machinery and rules, and gives one finding for each question folded into the package from request 6 (`notes/mission-3/design/requests/6-phase-3-findings.md`). It chooses nothing and holds no contract text; the design, its trace and the next request are U3's. The chief engineer's direction is cited by time (`notes/inputs/sequencing-engine.md`; `work-packages/WP28-decisions.md`, Thu 31 Dec 2026, 07:57 to 08:32) and quoted nowhere here. Every claim below is drawn from the files listed next and from the contracts (`notes/mission-2/architecture/contracts/`) and `spec/`, cited by clause and symbol; no source outside them was opened for this record.

- [`spike/`](spike/README.md) (U1): `sketch.py` sequences one fixture of fifteen interleaved requests, readings, answers and receipts under two declarations, and its README lists fourteen needs, each tagged machinery or rule, and ten questions.
- [`sources-ledgers.md`](sources-ledgers.md) (U2a): production ledgers, permissioned and public, and their smart-contract machinery: Hyperledger Fabric, CometBFT with ABCI++, the Cosmos SDK, Ethereum, Chainlink, and Canton with Daml.
- [`sources-blockscience.md`](sources-blockscience.md) (U2b): BlockScience's post on MAIDs, GDS and cadCAD, the works it cites, and gds-core's public documentation.
- [`sources-mechanisms.md`](sources-mechanisms.md) (U2c): games that estimate (scoring rules, peer prediction, a recursive filter), potential games, and mechanism and market design, BlockScience's and the Dynamical Systems Group's included.
- [`study-6-4.md`](study-6-4.md): the trade study for 6.4, the entry's covered fields; it recommends request 6's option (b), and the ACE's call, (b), is recorded in `work-packages/WP30-decisions.md` (09:19).

**How to read a source id.** The letter names the file and the source in its Sources table. In `sources-ledgers.md`: F (Fabric), C (CometBFT), S (the Cosmos SDK; not WP28's studies), E (Ethereum), L (Chainlink), D (Canton with Daml). In `sources-blockscience.md`: B. In `sources-mechanisms.md`: M. The spike is cited as *spike need n* or *spike question n*, after its README's two numbered lists. Contract clauses keep their ids (C-B5.26) and `spec/` its paths and symbols.

**Words.** The glossary's (`docs/vocabulary/glossary.md`), with *signal* and *verdict* as ruled at 08:28. Blockchain words are kept only where a source is described, each glossed once here: a *transaction* is a signed request to change a ledger's shared state (in byoo, a player's request, or a signal for an outside fact); the *mempool* or pool holds transactions received and not yet ordered; a *nonce* is a number a submitter uses once, often a counter, to tell its submissions apart; a *block* is a batch of transactions fixed in order together; *finality* is the point after which an ordered entry is never undone. A blockchain's *oracle* brings an outside fact in, which in byoo is a sensor's reading taken in as an observation, or an oracle's answer. *Envelope* is cited as the contracts use it, and is not adopted (6.13).

## 2. The comparison

One table for each of R-2's dimensions. Each cell summarises what its file found and cites the source ids; "not addressed" means the file found nothing. The row for byoo today cites the contracts and `spec/`; the spike's row cites its sketch and needs.

### 2.1 Pending moves (the pool)

| Source kind | Summary |
|---|---|
| Ledgers | Fabric has no shared pool: endorsed transactions wait at the ordering service until a block is cut (F2; F4, 4.2). CometBFT filters each transaction on entry (`CheckTx`), rechecks the pool after each block, keeps arrival order, skips repeats by a cache and bounds the pool by configuration; an `app` pool hands it all to the application (C1, C3; S1, S3). Ethereum's pool holds pending and queued transactions keyed by account and nonce, bounded, a queued one dropped after a lifetime (E3, E4). Chainlink's request is a transaction that stores a commitment (L1, L2). Canton has no pool; a second submission of a change in flight is refused (D1). |
| BlockScience's frameworks | Not addressed in MAIDs, GDS or cadCAD: every decision is made at its node, and cadCAD calls each function once per substep, synchronously; a pool would have to be a state variable written by an update (B2, B6, B16; the last an inference from B6). |
| Games that estimate and mechanism design | Peer prediction holds every announcement until the last arrives (M3). In a frequent batch auction, orders arrive during the interval, may be changed or withdrawn, and are unseen until the auction runs (M12); CoW takes a snapshot of eligible orders, unfilled ones from earlier auctions included (M14); Augur's orders wait in a book (M15). M1 and M4 take each report or trade as it comes; M2 does not address it. |
| byoo today | No pool: each call is resolved alone, atomically at the index `spec/functional/base.py::HeldState.n` (`notes/mission-2/functional/spec.md` 4.9), and which actor's move is processed at an index is a chance node, the arrival order (spec.md 5). `spec/functional/base.py::HeldState.queue` holds admitted moves awaiting a receipt (C-B5.16), not requests awaiting a decision. A late receipt enters a later resolution and settles first (C-B5.27; `spec/functional/base.py::settle`). |
| The spike | Every item enters a pending pool, and the declaration says when a batch of it closes (`sequence`, `Run`); under per-actor order a request waits for its actor's earlier ones (spike need 9; `Run.waiting`). A request waiting in the pool is in no state of C-B5.25 (spike question 6). |

### 2.2 Ordering

| Source kind | Summary |
|---|---|
| Ledgers | One total order per channel or domain, made by an orderer that does not read content (F2; F4, 3.3; D3). Under ABCI++ the proposer's application may reorder, drop or add transactions, and every validator's deterministic check accepts or rejects the block; lanes carry declared priorities (C1, C2). The Cosmos SDK requires each signer's sequence numbers to rise by one within a block (S3). Ethereum orders an account's transactions by nonce and leaves the rest to the block producer, paid a priority fee (E1, E6). Canton rejects the later of two conflicting transactions in the sequencer's order (D3). |
| BlockScience's frameworks | A MAID is turned into a game tree by any total order consistent with its graph; two decisions with no information edge between them are made together (B2). An order may be fixed in advance or chosen by the agents (B3). cadCAD runs timesteps in sequence and its batches in declared list order; within one batch every function reads the state as the batch began (B6, B9; gds-sim the same, B17). gds-core composes blocks in sequence or in parallel and states no order within one application (B13, B15). |
| Games that estimate and mechanism design | Serial reports, each against the last (M1). Improvement paths with one deviator per move (M6); one player at random, or a declared group, per period (M7). A batch auction has no order within a batch: all clear at one price, with time priority only across batches, while a continuous book processes serially by arrival (M12). Position within a block decides how a trade executes (M13). Order changes attribution, not the end state, under path independence (M4). |
| byoo today | One move per resolution, at the index the base gives it (spec.md 4.9). Within a resolution the checks run in the fixed order identify, role check, state check (C-B5.11), the role and state checks commuting (C-B5.8). Interleaved checks are made harmless for single writes by the stale test (C-B5.14; spec.md 4.9, Proposition 3). A late receipt settles before the next move on its case is checked (C-B5.27). |
| The spike | Two declarations: A orders by arrival; B by kind, then source instant, then arrival, with per-actor order by sequence number (`FIRST_ARRIVAL`, `PER_ACTOR`). In every batch every signal clears before any request (spike need 5). The same fifteen items give two canonical sequences with different verdicts. |

### 2.3 Block or batch sizing

| Source kind | Summary |
|---|---|
| Ledgers | Fabric cuts a block on the first of a count, a byte size or a time since the block's first transaction, values set by channel configuration; a time-to-cut message in the ordered stream makes the time criterion deterministic (F3; F4, 4.2). CometBFT passes the proposer a byte bound (C1); the Cosmos SDK bounds a block by bytes and gas (S1, S3); Ethereum by a gas limit around a target, moving by a bounded amount per block (E2, E6). Not addressed by Chainlink or Canton. |
| BlockScience's frameworks | cadCAD's batch is the partial state update block, whose content the configuration fixes, not the count of arrivals; a timestep holds every block once (B6, B9; B17). gds-core's unit is one application of the composed map (B13, B15). Not addressed in MAIDs (B2, B3). |
| Games that estimate and mechanism design | A batch length chosen by the exchange, its calibration left open (M12); one auction per snapshot (M14); seven-day dispute windows (M15); one block as one period (M9); one report or one deviator at a time (M1, M6); one player or one declared group per period (M7); all raters of an item together, or one at a time (M3). |
| byoo today | No batch: a resolution takes one move (spec.md 4.9); no clause names a batch. |
| The spike | A closes a batch every four items; B every five instants of source time, once the arrival clock has passed the batch's end by a grace of two (spike need 6). Something must close the last batch when nothing arrives: the stream's end here, a tick of the base's clock in a running base (spike need 8). |

### 2.4 How observations clear

| Source kind | Summary |
|---|---|
| Ledgers | Fabric takes an outside fact only as a transaction, and endorsers running before ordering may disagree on one (F4, 3.2). ABCI++ vote extensions carry outside data to the next height's proposer (C1). Ethereum takes outside facts as oracle contracts' transactions. Chainlink's answer is a transaction to a request with a five-minute expiry, after which the requester may cancel; an answer before a cancel is still taken (L2); OCR combines many nodes' readings into one report with a median, a time and a round id (L4); the consumer must detect stale values (L5). Canton treats time alone: the submitter's ledger time and the sequencer's record time must lie within a bound (D2, D3). |
| BlockScience's frameworks | gds-core splits outside inputs into controlled inputs, which feed the decision map, and disturbances, which bypass it and enter the update, its routing check (DST-001) keeping disturbances off decision blocks (B13, B14). In cadCAD only updates and outside processes change the state, and where the outside update sits in the block order is the configuration's (B9; B6). In a MAID an outside fact is a chance node, seen by a decision only through an information edge (B2, B3). MakerDAO's oracle takes a median of listed feeders (B4). |
| Games that estimate and mechanism design | A filter corrects its estimate by the period's readings before carrying it forward (M5); an estimate comes before the decision (M9). A report must be fixed before the fact that judges it is read (M1, M2, M3, M15). A batch auction announces each batch's result before the next (M12). Both orders hold if every observation clears before the moves after it, and a judging fact arrives as a later observation. |
| byoo today | In each resolution the observation reads, before the checks, the records the move names and the sensors' news (`spec/logical/binding.py::observation`). A reading enters the state of play only through the world model's observation update, with its source, procedure and time (C-B1.5, C-B1.12, C-P1.9). A late receipt settles first (C-B5.27; `settle`). An oracle's answer is never written as a reading (C-B2.8), and its call has no bound (C-B2.6). |
| The spike | Every signal clears before any request, whatever the declaration (spike need 5). A fact keeps the source instant of the signal that set it (spike need 12). Under B a late item is refused and takes no position; under A a late reading replaced a newer one (spike need 7; question 2). |

### 2.5 Identities and replay

| Source kind | Summary |
|---|---|
| Ledgers | Fabric derives a transaction's identifier from the client and its nonce and filters duplicates after ordering by the read-version check (F4, 3.2 to 3.4). CometBFT keeps only a cache of seen transactions (C3). The Cosmos SDK uses each account's sequence number, or for an unordered transaction a timeout of at most ten minutes, pruned once passed (S2, S4). Ethereum uses the account nonce (E1); EIP-2718 puts a type byte inside the signed bytes (E5). Chainlink's request id hashes the requester and a nonce, and a second answer is refused (L2). Daml scopes a change id by its submitting parties and keeps it for a declared period, after which a repeat may be accepted again (D1). |
| BlockScience's frameworks | Each MAID decision variable belongs to one agent, so another agent's decision is another variable (B2). cadCAD has no identity and no de-duplication: each recorded state is keyed by run, timestep and substep, and replay is a rerun (B6). gds-core gives no input an identity (B13). |
| Games that estimate and mechanism design | Attribution only: each report is paid to the one who made it against the state before (M1, M4); each rater is known (M3); each improvement path names its deviator (M6); each account enters its own term (M9). Not addressed otherwise. |
| byoo today | A move may carry an identity, scoped to its case; it resolves once, a repeat returning the first move's state, and a refused decision spends none (C-B5.26). `spec/functional/base.py::HeldState.spent` keys it by case and identity and drops none. Another actor naming a spent identity is refused at the role check (`spec/functional/base.py::decide`); the 07:57 ruling, an input, scopes the identity by its actor. An entry's id derives from its content, its predecessor included (C-B3.5, C-B3.8). |
| The spike | Spent identities keyed by actor and identity (spike need 10). Each request carries its actor's sequence number, and the held state keeps each actor's next one (spike need 9). A refused request takes a position and uses its sequence number (spike question 3). |

### 2.6 Finality

| Source kind | Summary |
|---|---|
| Ledgers | Fabric's committed blocks are never reverted, and invalid transactions stay in the block, marked, changing no state (F2; F4, 3.4). CometBFT's application executes the decided block and returns a code per transaction (C1, C2); the Cosmos SDK runs a transaction's messages all or none (S1). Ethereum's block is included, then justified, then finalized (E1). Chainlink has its host chain's. Canton's accepted views are final (D3). |
| BlockScience's frameworks | cadCAD's writes are final when their batch ends; the history only grows (B6, B9; B17). A MAID decision once made is fixed (B2). Not addressed by gds-core (B16). |
| Games that estimate and mechanism design | Each batch's result is fixed and announced at its end (M12). A CoW settlement must be included in a block no later than an absolute block number (M14). An Augur market is final when a dispute round passes undisputed (M15). A forecast is fixed when issued (M2). |
| byoo today | Applied and stale are final and meet every event unchanged; a refused decision has no move (C-B5.25). A queued move waits for its receipt with no timeout from the base (C-B5.16). The base keeps no store; the chain runs per case and is checked over a list (C-B3.8, C-B3.9, C-B3.17). |
| The spike | Each event is fixed at a position, its index in the canonical sequence, with its batch and slot; an item refused before any batch takes it has none (spike need 11). |

### 2.7 Permissioning

| Source kind | Summary |
|---|---|
| Ledgers | Fabric gives every client, peer and orderer an identity from its organisation; each channel names who may read, write and administer, each chaincode who must endorse (F1, F2, F3). CometBFT leaves submitters to the application's `CheckTx`, and the validator set changes through the application's `FinalizeBlock` response (C1, C2). Ethereum has none (E1). Chainlink accepts answers from authorised senders only, and OCR needs a quorum (L2, L4). Canton's domain declares a confirmation rule and a timeout (D3). |
| BlockScience's frameworks | MAID decisions are partitioned among agents (B2). gds-core states the admissible input set as structure, checks of behaviour needing a runtime (B12, B13). cadCAD separates kinds of actor, a controlling party's functions from players' behaviour, not named actors (B9). MakerDAO lists its feeders (B4); legal action sets fix what can be reached (B11). |
| Games that estimate and mechanism design | The center chooses the raters (M3). Each player's allowed actions depend on its previous one (M7). Legal action sets fix what can be reached (M8). Open submission and bidding (M13); solvers bound by enforced rules, traders open (M14); a designated reporter assigned by the market's creator (M15). |
| byoo today | The authority verifies a credential and gives one of three replies (C-B4.1); the actor is issuer and subject together (C-B4.3); the game maps claims to roles (C-B4.5, C-P5); the role check reads only the roles, the action and the stage (C-B5.8); the base keeps no identity (C-B4.4). Players are permissioned, not trustless (08:09). |
| The spike | Not addressed: the sketch's record names no identification or role check. |

## 3. Machinery and rules

The mechanisms the four files tag, merged into one table. *Machinery* is the base's, applied the same way for every game; a *rule* is declared by the game through the ledger slot or another slot (R-3). Where a file splits a mechanism (the value declared, its application fixed), the tag says both. Observations clearing before moves is machinery, fixed by the direction (08:04, 08:18), and never a declared rule.

| Mechanism | Tag | Files that tag it | Where they differ, or a note |
|---|---|---|---|
| One canonical order of everything sequenced, with each event fixed at a position | Machinery | ledgers (F2, F4, D3, C2); spike need 11 | |
| An orderer that does not read content | Machinery | ledgers (F2, F4, D3) | |
| Checks after ordering, in order, with refused entries kept and marked | Machinery | ledgers (F4, C1, D3) | The spike gives a refused request a position (spike question 3) |
| A version or lock check that makes a request stale when what it read changed | Machinery | ledgers (F4, D3) | byoo has it already (C-B1.2, C-B5.14) |
| Holding received requests until a batch takes them in | Machinery | mechanisms (M3, M12, M14); spike (`sequence`) | |
| Observations clearing before moves | Machinery | spike need 5; mechanisms (M5, M12); blockscience (B14, routing check machinery, which input is which a rule); ledgers (C1, C2, carriage machinery, content a rule) | gds-core's routing is narrower: only inputs tagged as disturbances bypass decisions (B14); cadCAD places the outside update by configuration (B9). The direction fixes it for byoo |
| A resolving fact read after the report it judges | Rule, inside the machinery above | mechanisms (M1, M2, M3, M15) | |
| Two instants on every item, its source's and its arrival's | Machinery | spike need 1 | |
| Carrying each reading's source and time, and a fact keeping its source instant | Machinery | mechanisms (M3, M5); spike need 12 | |
| A closed list of fields a declaration may order by, with a check refusing others | Machinery | spike need 2; blockscience (B16 tags structural checks at assembly as machinery, the same kind of check) | |
| When a batch closes: count, size, time, or a length | Rule, applied by machinery | ledgers (F3, F4); blockscience (B6, B9); mechanisms (M9, M12, M14, M15); spike need 6 | `sources-mechanisms.md` tags it rule alone, each length being the designer's choice (M12, M14, M15), and leaves cutting to the base (its part 5); `sources-ledgers.md` splits it: the values are configuration, and cutting on the first criterion met is the orderer's (F3, F4) |
| Closing the last batch when nothing arrives | Machinery | spike need 8 | |
| A bound on a batch by cost | Rule, applied by machinery | ledgers (E2, E6, S1, S3) | |
| The order within a batch | Rule | ledgers (C1, C2, S3); mechanisms (M1, M6, M7, M12, M13); spike need 3; blockscience (B6, B17: the list of batches, applied by machinery) | `sources-blockscience.md` takes cadCAD's snapshot rule, under which every update in a batch reads the state as the batch began, as machinery that makes the order inside a batch need no rule (B6). The spike and the others decide requests one at a time against the state the last left, where the order inside a batch changes verdicts |
| A priority among signal kinds, or lanes | Rule | ledgers (C1); spike need 4 | |
| Ties, rationing, and priority across batches | Rule | mechanisms (M12) | |
| What a player may see while a batch is open | Rule | mechanisms (M12) | |
| The acceptance check on a candidate batch | Rule, run by machinery | ledgers (C1, S3) | |
| A filter on entry to the pool, rechecked after each batch | Machinery, with rules inside | ledgers (C1, C3, S1) | |
| Per-actor sequence order | Rule; the sequence number carried and kept is machinery | ledgers (E1, S2, S3); spike need 9 | |
| An identity scoped by its submitter or actor | Machinery | ledgers (F4, L2, D1, E4); blockscience (B2); spike need 10 | |
| An identity's span, with pruning | Rule, applied by machinery | ledgers (S4, D1) | |
| Refusing a repeat in flight, naming the accepted one | Machinery | ledgers (D1) | |
| Replacing a pending entry for a higher fee | Rule (economic) | ledgers (E3) | The same file advises against it for permissioned players |
| A type tag inside the hashed or signed bytes | Machinery | ledgers (E5) | |
| A call for an outside fact with an id and an expiry | Machinery for the call; rule for the deadline's value | ledgers (L2) | |
| A deadline on an outside reply or an undecided request, and what follows it | Rule, applied by machinery | ledgers (D3); mechanisms (M14, M15) | `sources-mechanisms.md` tags the deadline and its sequel rule alone, each declared by the mechanism (M14, M15); `sources-ledgers.md` splits it: the timeout is a domain parameter, and rejecting on expiry is the machinery's (D3) |
| Combining several readings of one quantity | Rule | ledgers (L4); blockscience (B4; B7, merge machinery, reduction a rule); mechanisms (M3, M5, M9) | cadCAD's default reduction, when none is declared, is a rule its engine fixes, which under R-3 needs an owner (B7) |
| Detecting stale outside data | Rule | ledgers (L5) | |
| Which confirmations a request needs; who may change the ordering's parameters | Rule, checked by machinery | ledgers (F1, F2, F3, D3) | |
| Recording who made each move, the state it was taken against, and each record's index | Machinery | mechanisms (M1, M4, M6); blockscience (B6) | |
| Only updates write state; one update writes one variable | Machinery | blockscience (B6, B9, B13, B15) | |
| The admissible set, and what each decision may depend on | Rule for the content; machinery to test it and to derive an order | blockscience (B2, B3, B12, B13) | |
| An admissibility rule on a fall in a declared potential | Rule, evaluated by the base | blockscience (B11, rule); mechanisms (M6, M7, M8, machinery that applies a rule) | Both give the potential and the rule to the game and the evaluation to the base; they differ in the label only |
| The update order a potential-based convergence result assumes | Rule | mechanisms (M6, M7) | |
| The pricing function, scoring rule or curve | Rule | mechanisms (M1, M2, M4, M10) | |
| A time-driven update between moves | Rule, run by machinery | mechanisms (M9) | |
| When a result becomes final | Machinery for a move; rule for an outside fact | mechanisms (M12, M14, M15) | |
| What a late item meets, refused or admitted | Rule | spike need 7 | |
| A receipt matched to its queued move by key | Machinery | spike need 13 | The spike refuses a receipt that names no queued move; C-B5.27 says one for a settled move changes nothing (spike question 10) |
| Whether a move is admissible | Not the ledger slot's: the rules slot's | spike need 14 | |

## 4. The findings

One finding for each folded question, in request 6's order. Each option is request 6's unless marked constructed, with the file that constructed it. Options run from today's behaviour by how much changes; none is preferred. Each **For the design** line is a suggestion for U3, not a choice.

### 6.2 What a refusal carries when several guards bear on one move

**Question.** When several guards bear on one move, must a refusal carry every kind found, each with its declared name, or one kind alone?

**Today.** No clause says; the specification's reading is every kind found with its names (`spec/logical/components.py::state_check`, `spec/functional/base.py::refused`), and C-B5.11 says a refusal SHOULD report every failed check in its fixed order. The 07:57 ruling, (c) the game declares, is an input, reopened here (08:09).

**Evidence.** Ledgers return one code per request: ABCI++'s application-defined code (C1), Daml's one error per completion (D1), Fabric's valid-or-invalid mark (F4, 3.4); Canton's mediator combines responses into one verdict under the domain's declared confirmation rule (D3). No ledger source refuses with a list of reasons. cadCAD merges outputs by name with a declared reduction, addition by default, an analogy of form only (B7). The mechanism sources do not bear on it. The spike adds two cases no refusal kind covers today: a late item refused with no position, and a request waiting in the pool, undecided and in no state of C-B5.25 (spike question 6).

**Options.**
- (a) Every kind found, each with its declared name, no kind outranking another; the contract states it.
- (b) One kind, in a fixed order the contract states; `sources-blockscience.md` finds no counterpart.
- (c) The game declares how the kinds found combine, and with no declaration the refusal carries every kind (the 07:57 ruling).
- Constructed (`sources-ledgers.md`): one code per refused request, the game choosing it, after ABCI++.
- Constructed (`sources-blockscience.md`): as (c), with maps the game declares over the merged refusal, such as one headline kind; the largest change.

**For the design.** Whether the refusal's content is a fixed form or a declared rule, and whether a late or pooled item needs a refusal kind; it looks like a clause (C-P2.5, C-B5.9), after WP31's text on C-P2.5 (default 6), with a question for request 8 only if the design departs from the ruling.

### 6.3 A spent identity repeated by another actor

**Question.** When an actor other than the one who spent a move's identity repeats it, is the refusal the role check's, the state check's, or a kind of its own?

**Today.** The role check refuses it as not permissible to the role, and the second actor sees nothing of the first move (`spec/functional/base.py::decide`; `tests/functional/test_move_identity.py`; WP27-decisions, 20:09 and 20:14). C-B5.26 scopes an identity to its case. The 07:57 ruling, an input: an identity is scoped by its actor, so the same identity from another actor is a new move, not a repeat, admitted or refused on its merits (for example inadmissible once the first move has resolved); the same-actor rule of WP27's 20:09 row stands.

**Evidence.** Every ledger source scopes an identity by its submitter: client and nonce (F4, 3.2), requester and nonce (L2), submitting parties and command (D1), account and nonce (E4). Daml also shows the ruling's second half: a command that consumes a contract succeeds once, and a later one from anyone is refused on the state (D1). In a MAID each decision variable belongs to one agent (B2). The mechanism sources tie each report to its maker and name each deviator (M1, M3, M4, M6), and none treats one actor's report as a repeat of another's. The spike keys spent identities by actor and identity, and ben's h1 is decided on its merits, refused under A and admitted under B (spike need 10). It also finds that a refused request takes a position and uses its sequence number, while C-B5.26 says a refused decision spends no identity (spike question 3).

**Options.**
- (a) The role check refuses it as not permissible to the role, and C-B5.26 states the reason.
- (b) The state check refuses it as not admissible, naming the identity.
- (c) A refusal of a kind of its own, at the role check, naming that the identity is spent by another actor.
- The 07:57 input, which all three source files set as an option: the identity scoped by actor and case, the second actor's move decided on its merits.
- Constructed (`sources-mechanisms.md`): as the input, and a game that estimates may declare that one actor's report is checked against another's (M3), which reads the record and changes no identity.
- Constructed (`sources-ledgers.md`): the identity scoped by the actor alone, across cases, as Ethereum's account nonce.

**For the design.** How the actor-scoped identity enters C-B5.26 and the key of the spent memory, and whether a refused request takes a position; a clause, under the input.

### 6.4 The covered fields of each version of the entry's byte form

**Question.** Must the contract name the fields that each version of the entry's canonical byte form covers, and their order, or leave them to the code?

**Today.** `spec/functional/base.py::COVERED` lists the fields by version; C-B3's item (b) says only that the form is versioned with the schema version (C-B3.4, C-B3.14). Version 1 keeps its hash and id, and every later version covers the version field (`tests/functional/test_functional_base.py`).

**Evidence.** EIP-2718 puts a type byte before each type's payload, leaves each payload's fields to the proposal that defines the type, and recommends the type byte inside the signed bytes, so that one type's signature cannot pass for another's; old types stay valid (E5). The BlockScience and mechanism sources do not bear on it. The spike asks whether a batch is an entry of its own, which would add a wrapper to version (spike question 8).

**Options.**
- (a) Item (b) stays, and the contract says the list of covered fields is the code's, kept with each version.
- (b) Item (b) names the covered fields and their order for each version, version 1 being today's.
- (c) Every version covers every field but the hash, in a fixed order; no source read uses it (`sources-ledgers.md`).

**For the design.** The ACE's call on the study decides it; a clause in C-B3's item (b), with a note if the design makes a batch an entry.

6.4's study: [`study-6-4.md`](study-6-4.md); the ACE's call is (b) (WP30-decisions, 09:19).

### 6.5 A retry after the head moved

**Question.** When an append is retried after another entry has joined the case's chain, is the retry the entry as built, or may it be built again on the new head?

**Today.** The predecessor is inside the hash and the id (C-B3.5, C-B3.8), so an entry built again on a new head has another id; the base keeps no head, and C-B3.13 says only that a retry of the same event is safe (`tests/functional/test_functional_chain.py`).

**Evidence.** In the ledgers the link is made where the order is fixed, never by the submitter: Fabric's orderer links blocks when it cuts them (F4, 3.3), CometBFT commits results in the next header (C2), and Canton's sequencer is not described as linking (D3). No submission's identity covers a predecessor: Fabric's is fixed by client and nonce before ordering (F4, 3.2), and Daml tells a retry by its change id, the submission id being fresh each time (D1). A Fabric transaction whose reads changed is invalid and built again (F4, 3.4). In cadCAD and gds-sim one loop places every batch and appends each state, so no race can be lost (B6, B17); a GDS trajectory gives each state one predecessor (B13). The mechanism sources do not bear on it. The spike asks whether a late item sent again is a retry or a new request (spike question 9).

**Options.**
- (a) Today, stated: an event built again on a new head is a new entry, and a game or custodian that cannot accept two resends the entry as built.
- (b) A retry resends the entry as built, and the append names the head it was built on, so a lost race is refused.
- (c) The id is taken without the predecessor, the hash still covering it.
- Constructed (`sources-blockscience.md`, from B6 and B17; `sources-ledgers.md` reads Fabric's orderer as linking blocks, F4, 3.3): the machinery that fixes the canonical order assigns the predecessor when it places the entry, so no caller builds on a head; it touches C-B3.8's "the base keeps no head".
- Constructed (`sources-ledgers.md`): the link made at batch cutting rather than per entry, if the design batches.

**For the design.** Where the link is made (the pipeline, the sequencing machinery, or the batch), which decides whether a retry can lose a race at all; a clause in C-B3, decided with 6.6.

### 6.6 Events with no case

**Question.** Do the events that belong to no case form one chain, one chain for each event kind, or none?

**Today.** A list of case-less entries passes `spec/functional/base.py::check_chain` as one chain; each case has its own chain, and C-B3.8 says only that the case fixes it (`tests/functional/test_functional_chain.py`).

**Evidence.** Each ledger keeps one total order per ordering scope, configuration entries in the same chain, and orders per key by versions or locks inside that one order, not by a chain per key (F2; F4, 3.1, 3.4, 4.6; D3; C2). cadCAD's record, a GDS trajectory and a MAID each keep one order for everything (B6, B13, B2). The mechanism sources have events owned by a batch or a period, not a case: a batch's clearing (M12), a per-block decay (M9), a dispute window's fee pool (M15). The spike has no case at all: its one canonical sequence takes every item, and its readings and answers belong to no case (spike need 11; question 8).

**Options.**
- (a) Case-less events form one chain, and the contract says so.
- (b) One chain for each event kind.
- (c) No chain: each carries no predecessor, and the check claims nothing for them.
- Constructed (`sources-ledgers.md`; `sources-blockscience.md`, after the 08:04 direction): one chain for the whole rig's canonical sequence, with or without a case, each case's chain read from it by its key; it changes C-B3.8's chain per case.
- Constructed (`sources-mechanisms.md`): a batch or period as the key of its events' chain, beside the case.

`sources-blockscience.md` and `sources-mechanisms.md` each call their option the largest change, and neither compares them.

**For the design.** Whether the canonical sequence is itself the chain, with each case's chain a view of it; a clause in C-B3.8 and C-B3.9, decided with 6.5.

### 6.8 One sensor for a variable, or several

**Question.** May a declared variable have more than one sensor, or exactly one?

**Today.** Binding refuses a second sensor for a variable (`spec/logical/binding.py::observation`, `spec/logical/binding.py::bind`), and two gauges read one stock under two variables (the fishery example's pins); C-B1.5's test form reads as if two sensors could read one record.

**Evidence.** OCR combines many nodes' readings of one quantity into one report before it reaches the chain (L4), and Chainlink advises checking a single source against independent ones (L5). cadCAD lets several functions give values under one name, combined by a declared reduction before the one update reads them (B6, B7); MakerDAO takes a median of listed feeders (B4); a MAID chance node has one distribution over many parents (B2). A filter's reading vector may be longer than its state, each entry with its own noise (M5); peer prediction keeps each rater's report apart until the rule combines them (M3); conviction voting fuses stakes per period (M9). None combines by arrival order. In the spike, gauge-a's late reading replaced gauge-b's newer one under A, so with two sensors on one variable the order decides which value stands (spike question 2; need 12).

**Options.**
- (a) A variable has exactly one sensor, and the contract says so; `sources-mechanisms.md` adds that a game fusing readings declares one variable per sensor and a derived fact computed by its observation update.
- (b) Several sensors, each reading held apart with its source, procedure and time, a guard naming the reading it reads; M3 and M5 keep readings apart until combined, and no BlockScience source does.
- (c) Several sensors, the observation update reading every reading of the variable and writing the one fact, the combining being the game's (L4, B4, B7, M5).

The files construct no option beyond these.

**For the design.** Whether the order of signals in a batch may decide which reading stands, and so whether combining is the world model's update, a declared rule, or refused at binding; a clause in C-B1.5, or a question for request 8 if the design cannot settle it.

### 6.9 How long a spent identity is remembered

**Question.** For how long must the base remember a spent identity, and what must a repeat after that answer?

**Today.** As long as the held state: `spec/functional/base.py::HeldState.spent` drops none; C-B5.26 is silent, and C-B5.16 says the working state grows only with unsettled moves (`tests/functional/test_move_identity.py`).

**Evidence.** Three patterns in the ledgers: a counter per actor, constant memory and never forgetting (E1, S2); a request carrying its own expiry, forgotten after it and refused as expired (S4, at most ten minutes); a declared period after which a repeat may be accepted again, the host guaranteeing a maximum and warning that retries outlasting it can apply a change twice (D1). go-ethereum drops a queued transaction after a lifetime (E3). The BlockScience and mechanism sources do not bear on it. The spike asks whether the per-actor sequence number is the identity, which would bound memory to one number per actor, while C-B5.26's identity is optional (spike question 4).

**Options.**
- (a) An identity is remembered for as long as its case is held, and C-B5.16's bound is read as excepting it.
- (b) A game declares a span, and a repeat after it is a new move (Daml's pattern, D1).
- (c) A game declares a span, and a repeat after it is refused as cannot be determined, past its span (the Cosmos SDK's pattern, S4).
- Constructed (`sources-ledgers.md`; spike question 4): a per-actor counter orders an actor's moves and needs no span, which changes C-B5.26's identity from the caller's choice to a sequence.

**For the design.** Whether identity memory is bounded by a declared span applied by the machinery or by a per-actor sequence; a clause in C-B5.26 and C-B5.16.

### 6.10 What an actuation carries

**Question.** What must the base hand the actuator with each write: the player, the time asked, and the key by which a later receipt names the move?

**Today.** C-B1's write passes a value, the tokens, the declared status and the identity; the actuator is given the decision and the held state, the key being the identity or the sending resolution's index (`spec/functional/base.py::key_of`); `spec/functional/base.py::Act` has no field for a player or a time; the glossary says an actuation carries its player and its time.

**Evidence.** Chainlink's request commits to its callback and expiry and names its requester, and the answer names the request id (L2); Daml echoes a fresh submission id in each completion (D1); Fabric's proposal carries the client's identity and nonce (F4, 3.2); Daml's ledger time is the requester's, bounded against the record time (D2). A cadCAD update gets the state and the combined values, not which function gave them, and each record is keyed by its index; a gds-core update gets the state and the decision; neither hands a player or a time, a weak bearing toward (a) (B6, B13). The mechanism sources do not bear on it. The spike matches a receipt to its move by key (spike need 13), gives each item two instants (need 1), and asks which time a request may read (question 1) and which receipts are refused (question 10).

**Options.**
- (a) The write as the specification has it, the index as the key for a move with no identity; the player and the time are in the ledger entry, not handed to the actuator.
- (b) The write also lists the player, the time asked and the key, for every write.
- (c) The write lists the key alone, and the glossary's sentence is shortened.

The files construct no option beyond these.

**For the design.** What key a receipt names once moves have positions in a canonical sequence, and which of an item's two instants is the time asked; a clause in C-B1's write and C-B5.27.

### 6.11 A deadline for an oracle's call

**Question.** Must the base bound how long it waits for an oracle's call, and who declares the bound?

**Today.** C-B2.6 names no bound, and `spec/logical/declarations.py::Hooks` declares only `latency`, immediate or later.

**Evidence.** Chainlink's expiry is a constant of the node's contract, five minutes, which only lets the requester cancel; an answer after it still counts unless cancelled (L2). Canton rejects a request whose validity is undetermined within a domain-wide timeout (D3); ABCI++ sets none beyond the round (C1); Daml advises a client deadline shorter than the deduplication period (D1). Augur gives its designated reporter 24 hours and then passes the question on (M15); CoW gives its solver a deadline in blocks (M14); a batch length is a deadline on every order (M12); CoW's is nearest an oracle's call, the others by analogy. The BlockScience sources do not bear on it. The spike holds ben's request for a missing earlier one with no bound, a wait of the same shape, and closes batches on a declared grace (spike question 5; need 6).

**Options.**
- (a) The base sets no bound; a deadline is the custodian's to enforce on the hookup.
- (b) The game declares a deadline with the oracle's binding, after which the answer is cannot be determined and a late answer is discarded.
- (c) The custodian provisions a deadline per hookup, and the base reads an expiry as cannot be determined.
- Constructed (`sources-ledgers.md`, after L2): the deadline lets the requester (in byoo, the base) withdraw the call, and a late answer counts unless it did.
- Constructed (`sources-mechanisms.md`, after M15): as (b), and the game also declares what follows an expiry, such as asking another oracle or waiting for the next batch.

**For the design.** Whether one declared bound serves an oracle's call, a held request's wait and a batch's grace, and who declares it; a clause in C-B2.6, or a question for request 8.

### 6.12 What a tool of the adapter is

**Question.** In the adapter's list of what an actor may call, is one entry an action across cases or one action in one case, and does each fetch of the list cost a listing?

**Today.** No adapter is built and no clause says (C-B5.22); the listing's rows are one per action and case, and an estimated row costs an oracle's call (`spec/logical/listing.py::evaluate`; `tests/logical/test_logical_fa1_listing_rows.py`).

**Evidence.** gds-core states what may be asked from declarations and leaves whether it is admissible now to a runtime (B12, B13, B16); a MAID's factored form stands against a game tree's enumeration of every information set (B2). A cost-function market quotes from the state alone, with no outside call (M4); a batch auction shows nothing while a batch is open (M12). The ledger sources do not bear on it. The spike asks whether a tool's call waits for its batch to close, or replies that the request is pooled and leaves the verdict to a later call (spike question 7).

**Options.**
- (a) An entry is one action in one case, and each fetch costs one listing (B2's enumerated form).
- (b) An entry is an action with the case as an argument, and each fetch costs one listing, oracle calls included (B2's factored form).
- (c) An entry is an action the actor's roles hold, from the declarations alone, and the rows with their verdicts are a separate call, so a fetch of the list costs no oracle call (gds-core's split, B16).
- Constructed (`sources-mechanisms.md`): as (c), and under a batch rule what a row shows while a batch is open is the game's declared choice (M12).

**For the design.** Whether a call's reply waits for its batch or returns a pooled state, which changes what a tool is; a clause in C-B5.22, or a question for request 8.

### 6.13 The word envelope

**Question.** Which word must name a ledger event's wrapper, given that the glossary's *envelope* is the acceptable range of play?

**Today.** Both senses are in use: the glossary's range of play, and the contracts' and `spec/functional/base.py::Envelope`'s wrapper (C-P4.4, C-B3).

**Evidence.** EIP-2718 calls the type byte and payload around a transaction its envelope (E5), so the wrapper sense is the sources' common one; it does not bear on which option holds (`sources-ledgers.md`). The BlockScience and mechanism sources do not bear on it. The spike notes that a batch would wrap its events as the envelope wraps one event (spike question 8), so a second wrapper may need a word.

**Options.**
- (a) Both senses stay, and the glossary's entry records the second.
- (b) The wrapper keeps *envelope*, and the range of play takes another word.
- (c) The glossary keeps *envelope*, and the wrapper takes another word in the contracts and `spec/`.

The files construct no option beyond these; the new word, under (b) or (c), is his to give.

**For the design.** Whether the engine adds a batch wrapper, and the word for each wrapper; glossary text in D-3 for his review, with the choice of word a question for request 8.

## 5. Open across the files

- *Signal* in gds-core: its outside inputs hold the controlled inputs, a user's command among them, so the 08:28 record's split of controlled inputs from signals is not gds-core's partition (`sources-blockscience.md`, part 4, the note after 6.12); it bears on WP31's glossary text.
- Read at abstract only: B5 (its definitions read through gds-core), M10 and M13; B4 read in HTML by U2b and not used by U2c; cadCAD's engine specification showed only its introduction (`sources-blockscience.md`, part 1; `sources-mechanisms.md`, part 1). Chainlink's request-and-answer flow is marked historical (L1, L3).
- The order inside a batch: cadCAD's snapshot rule makes it need no rule (B6), while the spike decides requests serially and the convergence results assume one deviator or one declared group per move (spike need 3; M6, M7); no file reconciles the two meanings of a batch (`sources-blockscience.md`, part 5; `sources-mechanisms.md`, part 5).
- Whether an older reading may replace a newer one, and whose rule that is, is answered by no file (spike question 2; `sources-mechanisms.md`, part 2, the four reads).
- Receipts: the spike refuses every receipt naming no queued move, while C-B5.27 says one for a settled move changes nothing and the specification raises an `unmatched receipt` event (spike question 10; `spec/functional/base.py::unmatched`).
- Three waits with no bound in byoo, an oracle's call, a held request and a batch's grace, are read apart and never as one (spike question 5; `sources-ledgers.md` and `sources-mechanisms.md`, 6.11).
- The improvement rule: C-P3.5 admits a zero change, while M6's margin is strict and on the deviator's payoff; whether the 08:32 coefficient is such a margin is left to the design, under WP31's words (`sources-mechanisms.md`, M6).
- 6.6's two largest constructed options, one canonical chain and a chain keyed by batch, are not compared by the files that construct them (`sources-blockscience.md` and `sources-mechanisms.md`, 6.6).
