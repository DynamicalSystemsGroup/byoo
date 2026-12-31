# The shortlist and the recommendation

WP32's deliverable D-2 (`work-packages/WP32-scope-of-work.md`; G2, R-5; defaults 3 and 5), written by unit U6. It draws its candidates only from the four survey files and sets them beside `evidence.md`; every claim below cites the record's section, by file and entry, and the source that record gives. The trace is `work-packages/WP32-U6-trace.md`. Words are the glossary's, and outside words are glossed in `README.md`, section 5.

**The call: build.** No candidate carries admission, and none carries sequencing without changing a contract's meaning. What tools carry with the contracts as they stand is either C-B5.25's table, which byoo already holds, or work beside the engine, behind a hookup or the ledger's pipeline, which is the custodian's to provision. The engine stays byoo's own code, checked by TLA+ and by Hypothesis's stateful testing, which change no contract.

**Basis.** Judged against dev at `50469cdf6`: C-B1 0.7, C-B2 0.6, C-B3 0.8, C-B4 0.1, C-B5 0.14, C-P2 0.8, C-P3 0.5, C-P4 0.6, C-K7 0.3, and `notes/mission-3/design/sequencing.md` as merged. The five records were judged at `4c7f8d7e6`; the contracts, `sequencing.md` and `spec/` are unchanged between the two.

**WP30-U13.** U13, with him as the text of his answers of 17:16 (`WP30-decisions.md`), changes C-B2.6 (the execute's bound), C-B3.8 (the refusal link), C-B5.4 (the kept answer) and the switch names (*wait* becomes *settle first*, *judge again* becomes *judge in order*). Its text, not yet on dev, also touches C-B3.18, C-B5.7, C-B5.16, C-B5.29, C-B5.30 and C-B5.33 to C-B5.37. The shortlisted claims that rest on those clauses are listed in section 5. They are rechecked once U13 merges, before this unit merges (the ACE's default).

## 1. The shortlist

Ranked by fit, then by the cost of the calls each candidate revises (default 5). *Fit* is how many of the engine's functions (`README.md`, section 3) the candidate carries or checks in its role, as its record judges it: carrying inside the base ranks above sitting beside it. *Cost* counts the contracts' meanings it would change, then the low-level calls it would revise. Ties go to an open-source licence, then Python reach, then liveness.

| Rank | Candidate | Role | Fit | Cost | Licence | Live | Python reach |
|---|---|---|---|---|---|---|---|
| 1 | TLA+ with TLC | verification aid | checks the state machines, sequencing and the ledger's links | none | MIT | 1.8.0, 31 Dec 2026 | none (JSON traces) |
| 2 | P | verification aid | as TLA+, with log checking | none | MIT | 3.1.0, 3 Jun 2026 | none |
| 3 | Hypothesis stateful testing | verification aid, in Python against the base | checks the state machines and sequencing, by sampling | none | MPL-2.0 | 6.179.0, 25 Dec 2026 | native |
| 4 | CometBFT with ABCI++ | the engine's sequencing machinery | carries sequencing in part and a store for the ledger | three contracts' meanings (five clauses); two low-level calls | Apache-2.0 | v0.40.1, 5 Dec 2026 | none maintained |
| 5 | python-statemachine | inside the base | carries C-B5.25's table | none | MIT | 3.2.3, 29 Dec 2026 | native |
| 6 | Temporal | behind a hookup: the oracle's job for an execute | carries that job (C-B2) | none | MIT | server 1.33.0, 17 Dec 2026 | native SDK |
| 7 | Tessera | behind the ledger's pipeline | carries the store, with proofs (C-B3) | none | Apache-2.0 | v1.0.4, 16 Jul 2026 | none official |

**1. TLA+ with TLC.** A check, not a runtime. It verifies E-1 to E-12, C-B5.25, C-B5.26 and the ledger slot's declarations, C-P4.7 to C-P4.13, each declaration a constant (`state-machines.md`, TLA+ with TLC, Fit). Most of the engine's claims are safety properties it states directly: indices only grow, a refusal at entry takes no index, a repeat actuates nothing, signals precede requests, each entry links to the one before (C-B3.8). Closing a batch on the clock and a move held until its bound are liveness properties, which TLC checks under fairness (`state-machines.md`, the three questions, 3). Trace validation then checks the base's recorded runs against the same specification (arXiv 2404.16075, as cited there). It meets every contract and changes none. It is MIT; 1.8.0 is of 31 Dec 2026, and it has been used at AWS since 2011 (the tlaplus v1.8.0 release page and Lamport's industrial-use page, as cited there). Python reach is none: the base writes JSON traces for the check to read. Apalache (Apache-2.0, 0.63.0) and Quint (Apache-2.0, 0.35.1, pre-1.0) check the same specification, symbolically or with tests driven from its traces (`state-machines.md`, Apalache; Quint).

**2. P.** The same fit, in the shape of communicating state machines: the base, its hookups and the players exchange events, and the checker's interleavings are the arrival orders, late receipts and lost pools of E-1, E-3 and E-7. PObserve checks logs against the specification (`state-machines.md`, P, Fit). It changes no contract. It is MIT, 3.1.0 of 3 Jun 2026, and used by AWS teams (p-org.github.io/P and NuGet's index, as cited there). It is a .NET tool, with no Python reach.

**3. Hypothesis stateful testing.** A check run against the base itself. Its rules deliver requests, readings, receipts and execute answers, advance the clock, close batches and restart the rig. Its invariants assert E-6, E-9, C-B5.25 and C-B5.26 after every step, against a plain-Python statement of E-1 to E-12. It samples and does not exhaust (`state-machines.md`, Hypothesis stateful testing, Fit). It changes no contract. It is not in `uv.lock`, so adding it is a later package's change to the lock. It is MPL-2.0, 6.179.0 of 25 Dec 2026, and native (hypothesis.readthedocs.io and PyPI, as cited there).

**4. CometBFT with ABCI++.** The closest single fit to the engine's sequencing. `CheckTx` is entry, the mempool is the pool, `PrepareProposal` closes and orders a batch, and `FinalizeBlock` fixes each index and resolves in order. It meets C-B5.28 to C-B5.30, C-B5.32, C-B5.33, C-B5.36 and C-B5.34's execute answer, with C-P4.10 to C-P4.12 as application logic and C-B3.8 and C-B3.9 for the store (`blockchain.md`, CometBFT with ABCI++, Fit and Meets; sources C1 to C3 of `sources-ledgers.md`). It breaks at three places, each a **contract's meaning, for him**: a reading and an estimate's answer would enter the order before the move that reads them (C-B5.34, C-B5.35); the application rebuilds its state by replaying blocks (C-P4.6, C-B3.17); one process per deployment becomes a node, an application and possibly several validators (C-B5.23). Two **low-level calls** would be revised: WP28-decisions, Thu 31 Dec 2026, 01:59 (the restart, a phase 4 input), where the blocks are not the ledger; and WP30-decisions, 09:41 (4) (the byte bound returns) (`blockchain.md`, CometBFT, Would change). It is Apache-2.0, at v0.40.1 and v0.38.27 of 5 Dec 2026. Its Python reach is none maintained: py-abci is archived and predates ABCI++ (`blockchain.md`, Python reach; github.com/cometbft/cometbft and github.com/davebryson/py-abci, as cited there).

**5. python-statemachine.** The best statechart engine for C-B5.25's table, one instance per move. It ignores an event no transition takes by default, as C-B5.25's final states need, and makes no instance for a refused decision (C-B5.11). C-B5.26's identity stays a keyed memory outside it, and its two-valued guards do not fit admission (`state-machines.md`, python-statemachine, and the three questions, 1). It changes no contract: holding a move as an instance is a reading of C-B5.16, not a revision. It is MIT, 3.2.3 of 29 Dec 2026; 3.2.0 fixed CVE-2026-47103, code run by `eval` when an untrusted SCXML file is loaded; it is native (github.com/fgmacedo/python-statemachine and PyPI, as cited there). byoo already holds the table in a few lines, so it takes no load off the engine (`state-machines.md`, For U6).

**6. Temporal.** The job behind an oracle for an execute, which is the custodian's provisioning (C-B2.8). It meets C-B2.6 (on dev, byoo sets no bound on an execute's answer), C-B2.8, C-B5.34 and C-B5.37 (its result returns as an execute's answer, a signal held under the move's identity) and C-B5.16 (`event-sourcing-workflow.md`, the four questions, 3, and Temporal, Meets). Behind the oracle it changes nothing. Holding byoo's execute answers, or a case's working state, in a workflow would be how C-B5.16's working state is held, a **low-level call** (phase 3's). It is MIT; server 1.33.0 is of 17 Dec 2026, and temporalio 1.38.0 is a native SDK; the vendor names Snap, Coinbase and Vinted as users (github.com/temporalio/temporal, temporal.io/in-use and PyPI, as cited there). DBOS (MIT, 3.9.0, native, in-process over PostgreSQL) fills the same place. Using its workflow ids as byoo's identities would revise C-B5.26's scope (WP28-decisions, 07:57 (6.3)), a **contract's meaning, for him** (`event-sourcing-workflow.md`, DBOS).

**7. Tessera.** A transparency log behind the custodian's pipeline, with signed checkpoints and inclusion and consistency proofs. It meets C-B3.8 (entries arrive already linked), C-B3.9 (the custodian takes the anchor from its checkpoint, the strongest such proof in the family), C-B3.13 (where the pipeline drops a repeat by its id) and C-P4.6. It changes nothing; one global tree beside the chains is `sources-ledgers.md`'s 6.6 option, not required (`blockchain.md`, Tessera). It is Apache-2.0, v1.0.4 of 16 Jul 2026, with Trillian in maintenance; it has no official Python reach (github.com/transparency-dev/tessera and c2sp.org/tlog-tiles, as cited there). immudb fills the same place with a Python client, under the Business Source License 1.1 (`blockchain.md`, immudb).

**Left off the shortlist.** Hyperledger Fabric and Canton with Daml change as many contracts' meanings as CometBFT, or more, with less Python reach. Fabric's checks run before ordering (C-B5.7, C-B5.35), and it has no Python reach. Canton's rules move into Daml (C-P2, C-P2.5, C-B5.10), and its Python client does not serve Canton 3 (`blockchain.md`, Hyperledger Fabric; Canton with Daml). The discrete-event kernels fit best as a test bench, and as the engine they carry at most the pool and batch closing; no slot takes them (`discrete-event.md`, findings 1, 4 to 6). cadCAD and radCAD are the designer's analysis, not the engine. The synchronous languages are a reading, not a runtime. The other statechart engines lose to python-statemachine on the same table. KurrentDB, the eventsourcing library and Kafka take Tessera's place without its proofs. The Raft libraries matter only if C-B5.23 changes. Restate and Zeebe order per key or need a paid licence for production (`event-sourcing-workflow.md`, Restate; Zeebe).

## 2. The recommendation: build

**Reason.** Four findings, one from each survey, point the same way:

- No candidate admits. None knows a credential, a role, a three-valued guard with a strength, or a typed refusal (`discrete-event.md`, finding 2; `state-machines.md`, the three questions, 1; `blockchain.md`, the answers in short, 3; `event-sourcing-workflow.md`, the four questions, 2).
- None sequences as the contracts stand. CometBFT, the closest, changes three contracts' meanings (`blockchain.md`, the answers in short, 1). The kernels order by the event's own time and run a simulation's clock (`discrete-event.md`, findings 1 and 4). Event stores and workflows order per stream, per workflow or per key, not one sequence over every case (`event-sourcing-workflow.md`, the four questions, 3).
- What a runtime carries as the contracts stand inside the base is C-B5.25's table, which byoo already holds (`state-machines.md`, For U6).
- What carries load without a change is either outside the engine (a store behind the pipeline, a job behind an oracle, both the custodian's) or a check of it (`state-machines.md`, the three questions, 3).

Adopting a tool would move the engine's meaning to fit the tool. Wrapping one behind a slot has no slot to stand behind: the engine is the base's machinery, the same for every game, and no slot takes it (`discrete-event.md`, finding 6).

**The contracts it would revise.** None: building keeps every clause and every decisions row as it stands. It leaves one gap to settle, a new **low-level call**, not a revision. Which batch takes an item that arrives at the instant a time criterion is met, or whose source instant equals the boundary, is stated nowhere (C-P4.8, C-B5.31, E-4; `discrete-event.md`, PythonPDEVS, Would change). A TLA+ specification would have to state it. Adding Hypothesis to `uv.lock` is a later package's change to the lock, not to a contract.

**What would change it.** Each of these is a **contract's meaning, for him**:

- If a reading and an estimate's answer may enter the order before the move that reads them (C-B5.34, C-B5.35), and a rig's state may be rebuilt by replay (C-P4.6, C-B3.17), CometBFT's machinery fits. Wrapping it inside the base becomes the call, though no maintained Python path to ABCI++ exists today.
- If one rig must run on several machines, or several custodians share one (C-B5.23), consensus earns its place: CometBFT or Canton for the order, or a Raft library for the working state (`blockchain.md`, Raft libraries; the restart lands at WP28-decisions, 01:59, a low-level call).
- If working state may be rebuilt from the log (C-P4.6), an event store could hold it (`event-sourcing-workflow.md`, the four questions, 1).

A failed proof in U7 would change the verification aid, not the call.

## 3. The proof for U7

**The top two: TLA+ (rank 1) and Hypothesis stateful testing (rank 3).** P (rank 2) is passed over for the second proof. It is TLA+'s alternative of the same shape (`state-machines.md`, For U6), so a second proof of that shape would add little, while Hypothesis is the cheapest check inside the repository.

**What each drives (default 3).** The fishery, `tests/contract_examples/fishery.py`, on one fixed sequence of calls: the season opened, the gauges' readings, harvests within and past the quota, and their receipts. Each proof compares its outcomes with the base's, as `spec/` states them: each call's decision and refusals, each move's state (C-B5.25) and each index. The ticket desk, `tests/logical/test_logical_roles_metric_ledger.py`, is the fallback where a claim needs the ledger slot's rules, since the fishery's ledger slot is empty (its docstring).

- **TLA+.** A small specification of the fishery's decision and move machines and its indices. TLC checks the base's run of the fixed sequence, written as a JSON trace, against it (trace validation). It runs from the pinned public release, `tla2tools.jar` of v1.8.0, driven by a script under `proofs/`, and needs a JVM.
- **Hypothesis.** A rule-based state machine whose rules are the fishery's calls, run once on the fixed sequence, with its invariants checked after each step. It runs as `uv run --with hypothesis python notes/mission-3/research/reuse/proofs/<script>.py`.

Both leave `uv.lock` and `pyproject.toml` unchanged. Neither is part of `scripts/check.sh` or touches `spec/` or `tests/` (R-4).

## 4. The evidentiary burden's bearing

Against `evidence.md`'s rows not met:

- **Tessera** bears on EV-3 (proofs a third party checks without the whole log) and on EV-5 (signed checkpoints a custodian can publish or have witnessed). With an anchor taken, the remade or dropped last entry of EV-1 and EV-2 shows (C-B3.9). It sits where `evidence.md` places a Merkle tree, as the custodian's (Notes on integrity, open points).
- **immudb** bears on EV-17 (a store only ever added to) and EV-23 (the original stays readable). Both are the store's, moved to the custodian (C-B3.6).
- **TLA+, P and Hypothesis** bear on EV-10. A check of the base's recorded runs or ledger entries against a specification, tied to a release, is the conformance report that `evidence.md` names as the custodian's and the tests' (Notes on authentication, open points).
- **CometBFT**, as the engine, would give one order across every chain (EV-2), at its contract cost.
- No shortlisted candidate supplies a third party's time (EV-4) or a seal (EV-7), or bears on EV-8 or EV-22.

The three open points for him are unchanged, and no candidate settles them:

- **EV-5, the anchor.** Requiring one revises his ruling of 14:35 (5.1).
- **EV-8, the principal.** An agent's principal is a required field and a new schema version (C-B3.14).
- **EV-22, the commitment.** A commitment to the payload changes what C-B3.4 covers.

Each is a contract's meaning (`evidence.md`, the notes' open points).

## 5. Claims that rest on WP30-U13's clauses

Rechecked once U13 merges, before this unit merges:

- **TLA+, P and their alternates:** the chain-link property (C-B3.8); the move held under the first switch until its bound, and the four switch settings (C-B5.35, C-P3.5, the switch names); the execute answer read under its identity (C-B5.34, C-B5.36), to which C-B2.6's bound adds a timed property.
- **Hypothesis:** its rule that delivers execute answers, to which C-B2.6's bound adds an expiry.
- **CometBFT:** entries arrive already linked (C-B3.8); an execute's answer carried as a signal (C-B5.34); and, under U13's wider text, C-B5.29, C-B5.30, C-B5.33 and C-B5.36 among its *Meets*.
- **Temporal and DBOS:** C-B2.6 as met because byoo sets no bound on an execute's answer. U13 has the custodian bound the job and byoo enter cannot be determined at the bound, so the claim is rechecked first. Temporal's timeouts remain the oracle's own (C-B2.8).
- **Tessera and immudb:** entries arrive already linked (C-B3.8).
- **python-statemachine:** none.

No shortlisted claim rests on C-B5.4.
