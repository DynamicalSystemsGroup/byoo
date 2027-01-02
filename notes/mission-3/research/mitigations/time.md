# Time: the base's clock on the node (F-7, L-7)

WP35's mitigation page for F-7 (unit M5; `work-packages/WP35-scope-of-work.md`, D-5, G3; R-5 to R-8). Research and design only, written on Fri 01 Jan 2027 from 02:20 (`TZ=America/New_York date`): no code was written and no node was run. The proof waits for the coverage harness (C1) and the clock-bound sequences (C5); section 5 gives what they will run. No contract is edited (R-8). The unit's trace is `work-packages/WP35-M5-trace.md`.

## 1. The gap

F-7 (`../reuse/roundtrip/findings.md`): in `FinalizeBlock` the application reads the block's time, and the block's time is not the base's clock. Under BFT time a block's time is the median of its last commit's vote times, so with one validator it is when the validator voted for the block before. WP33 measured it 1.05 to 1.19 s behind the wall clock under steady traffic, and 4.0 s before the request it carried after 5 s idle (`tests/test_gaps.py`, L-7). It is the same on every replay; the wall clock is not. Clause by clause, as F-7 states them:

- **C-P4.8**, a batch closing a time after its first item on the base's clock, or once that clock passes a source-time boundary by a grace. Block time does not serve: it lags by up to the idle spell, and with nothing arriving no block is made to close the batch when its time passes (C-B5.31).
- **C-B2.6**, the bound on an execute's job from its taking. Block time does not serve, for the same reason: at the bound byoo enters cannot be determined with nothing else arriving.
- **C-P4.11**, the bound on a per-actor wait. Block time does not serve: a request held at its bound must read cannot be determined with nothing else arriving.
- **C-P4.12**, how long a spent identity is remembered. Block time serves, judged at the repeat's index against the spend's block time, off by at most the difference of the two blocks' lags.
- **The related point F-7 names.** The bound on an estimate's oracle call (C-B2.6) is a wait inside one resolution, on the wall clock. The answer, taken inside `FinalizeBlock`, would have to be recorded for a replay to rebuild it; a replay that calls the oracle again may get another answer and another app hash.

Two more gaps came to light in this research; by the standing rule of 02:22 (`MISSION-3-decisions.md`) the first is traded here, and the second is reported to the PM, since it is not time's:

- **G-T1. The arrival instant (C-B5.28).** Each item is received with its arrival on the base's clock, and C-P4.8's time criterion counts from the first item's arrival; its close-first rule turns on arrivals. WP33-U5b's application takes the block's time as the arrival (`../reuse/roundtrip/app/worker_app.py`), so it inherits F-7's lag. `CheckTx` could read a clock, but it is not replayed.
- **G-T2. A repeat while pooled (C-B5.26, C-B5.36).** With no cache (F-2), a transaction byte-identical to one still in the mempool reaches `CheckTx`, and the mempool then drops it as "already there" (`mempool/clist_mempool.go` at v0.38.17, the `txsMap` check after `CheckTx`). Under a batch rule that holds items in the pool, two calls with no identity and the same bytes would be one move where C-B5.26 makes two. F-2's page (M1) owns it.

## 2. The prior art

Each source read on Fri 01 Jan 2027, between 02:20 and 02:29.

| # | Source | What it shows |
|---|---|---|
| P-1 | CometBFT v0.38.17, [`spec/consensus/bft-time.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/consensus/bft-time.md) | BFT time: a block's time is the median of its last commit's vote times, fixed in the header, so deterministic on replay but not the time the block is made |
| P-2 | CometBFT v0.38.17, [`spec/abci/abci++_methods.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_methods.md) | `PrepareProposal` may reorder, remove or add transactions, including ones not in the mempool, which CometBFT does not add to the mempool; it "MAY be non-deterministic". `FinalizeBlock` "MUST be deterministic". The `time` both receive is the header's |
| P-3 | CometBFT v0.38.17, [`mempool/clist_mempool.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/mempool/clist_mempool.go), [`docs/core/configuration.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/docs/core/configuration.md), [`config/config.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/config/config.go) | After each commit `Update` rechecks what is left and signals transactions available while the mempool is not empty, so an item `PrepareProposal` withholds keeps the node proposing at every height. `create_empty_blocks_interval` makes empty blocks after an interval with no transactions. Defaults: `timeout_propose` 3 s, `timeout_commit` 1 s |
| P-4 | Proposer-based timestamps: [`spec/consensus/proposer-based-timestamp/README.md`](https://github.com/cometbft/cometbft/blob/v0.40.1/spec/consensus/proposer-based-timestamp/README.md) and [ADR-112](https://github.com/cometbft/cometbft/blob/v0.40.1/docs/references/architecture/adr-112-proposer-based-timestamps.md), at v0.40.1; [`types/params.go` at v1.0.1](https://github.com/cometbft/cometbft/blob/v1.0.1/types/params.go) | The proposer timestamps the block from its own clock; each validator accepts it only if timely, within `PRECISION` and `MSGDELAY` of when the proposed block arrived; times increase strictly, a proposer whose clock is behind waiting. Implemented on the v1.0 line, switched on by `PbtsEnableHeight` (default 0, off). At v0.38.17 only drafts of the spec exist; v0.39.4 and v0.40.1 carry the ADR's text and no implementation (no `PbtsEnableHeight`, no PBTS tests) |
| P-5 | Connect, [`abci/proposals/README.md`](https://github.com/skip-mev/connect/blob/main/abci/proposals/README.md) (archived; last pushed 13 Mar 2025, GitHub API, read 1 Jan 2027); WP33's `../reuse/roundtrip/prior-art.md` | The proposer injects the outside data into the block's first slot in `PrepareProposal`; `ProcessProposal` refuses a block without it and checks it, so the block, not a later call, carries the value the state machine reads |
| P-6 | IBC, [ICS-004](https://github.com/cosmos/ibc/blob/main/spec/core/ics-004-channel-and-packet-semantics/README.md) | A packet's timeout is a height or timestamp judged against the destination chain's consensus state. No chain acts at the timeout on its own: a transaction, usually a relayer's, proves the time has passed |
| P-7 | Temporal, [workflow definition, deterministic constraints](https://docs.temporal.io/workflow-definition) and [timers](https://docs.temporal.io/workflow-execution/timers-delays) | Workflow code must replay deterministically: it reads time through APIs that record it in the event history, and calls outside services only through activities whose results are recorded; timers are persisted and fire through the service |

**What they teach.** A replicated state machine reads time only from its log (P-1, P-4, P-7). A value from outside is fixed in the block by the proposer and checked before it is executed (P-2, P-4, P-5). Nothing in the log acts at a deadline on its own: something outside submits once it passes, and the deadline is judged against the logged time (P-3, P-6, P-7).

## 3. The options

| Option | What it is | Cost | C-P4.8 | C-B2.6 | C-P4.11 | C-P4.12 | G-T1 |
|---|---|---|---|---|---|---|---|
| (a) Block time alone | `FinalizeBlock` reads `request.time` (today) | none | no: lag; no block at the time | no | no | yes, within the lag | no |
| (b) A clock transaction (F-7's smallest change) | a timer beside the node submits an item carrying its time when a declared time passes; `PrepareProposal` closes on it | a timer process; the deadlines must reach it; a second clock beside the arrivals; under the null a signal waits for a request, so the item needs a rule of its own | yes, at the timer's time | yes | yes | yes | no |
| (c) The proposer's clock item, with a wake | `PrepareProposal` reads the custodian's clock and injects one item first in the block: the instant, and the arrival of each item carried; a timer only wakes the node when a due instant passes with nothing pooled | about a hundred lines in the application, the wake's few in the worker; the round's delay on every close; an empty block each round while a batch is held open (P-3) | yes | yes | yes | yes | yes |
| (d) PBTS, adopted | the header's time is the proposer's clock (P-4); `FinalizeBlock` reads it | a release of the v1.0 line, whose binary the ACE refused (`WP33-decisions.md`, 00:36), or a build from source (F-1): a new binary is his; still needs the arrivals and a wake | yes, with a wake | yes, with a wake | yes, with a wake | yes | no |
| (e) A heartbeat | `create_empty_blocks_interval` as the wake in (c), with no timer | a block every interval for ever, giving up the profile's blocks on traffic (PC1, R-6) | yes | yes | yes | yes | with (c) |

(a) fails three clauses. (b) serves the clauses but adds a second clock: arrivals would still be block time, and the timer's time enters as an item that the null would hold for a request. (d) is (c)'s instant moved into the header, the engine's own mechanism, but it is not in the release that runs, and it needs (c)'s other two parts anyway. (e) is simpler than the timer by one process and costs idle blocks.

**Chosen: (c), wrapping the engine as PBTS would (P-4) and injecting as Connect does (P-5); the timer is the wake, with (e) as a profile fallback.** It builds little: the clock is the custodian's clock sensor, which `spec/` already has (`spec/logical/clock.py`, "byoo has no clock": a source the custodian binds). On a release with PBTS, the clock item's instant becomes the header's time and the rest stays.

## 4. The mitigation: the clock item

**What enters.** One *clock item* at the head of every block that carries anything: the instant the custodian's clock read when the block was proposed, and the arrival instant of each item the block carries. It is no signal and takes no sequence index: it is the base's machinery (C-B5), as the emulated world's inputs take none in WP33's application. A block with nothing to carry and nothing due carries no clock item, so the block that carries the last app hash stays empty and the node goes idle (PC1, R-6; `needProofBlock`, WP33-U5).

**Who submits it.** The custodian's validator, in `PrepareProposal` (P-2). Two instants come from that process's clock: the arrival, read in `CheckTx` when an item first passes entry and kept in memory by the transaction's hash (a recheck keeps the first; by G-T2 no two pooled items share a hash); and the block's instant, read in `PrepareProposal`. Neither is read anywhere else.

**`PrepareProposal`.** It reads the instant $t$, then:

1. *Due instants.* It holds the rig's due instants, each derived from recorded instants: a batch's close at its first item's arrival plus the declared time, or a boundary plus its grace (C-P4.8); a held request's bound from its arrival (C-P4.11); an execute job's bound from its taking, which is its resolving block's instant, where `spec/` takes the job (C-B2.6; whether the worker's later dispatch moves the taking is F-3's, M2's page); the wait C-B5.35 caps (C-P4.13). It acts on each due instant $d \le t$ in order.
2. *The close first.* A batch closed at $d$ holds the pooled items whose arrival is before $d$; an item arriving at $d$ or later is in the next batch (C-P4.8). So the batch's content is the one the base closes at $d$, though the block is made at $t$.
3. *A job's bound.* With no answer arriving before $d$, it puts the base's cannot be determined entry for that job in the batch, last, closing it (C-B5.31, C-B5.37); an answer arriving after $d$ goes to the next batch, late, held for no one (C-B5.34).
4. *A held request's bound.* The request is carried in the block outside every batch, marked expired: it is refused as cannot be determined, takes no index and spends no identity (C-B5.30). Being in the block, its refusal's link is replayed (this also closes L-6's second kind for held requests; F-6 is M3's).
5. *The null and counts* close as today; a batch still open is withheld, and, being pooled, it keeps the node proposing at every height (P-3) until its due instant.

**`ProcessProposal`** accepts the block only if the clock item is first, its instant is after the previous block's (P-4's rule; after a restart the previous instant is in the replayed state), not after its own clock by more than a declared precision (P-4's `PRECISION`, a profile value), and every arrival is at or before it; and if each batch closes where the declared criterion puts it given the recorded instants, which is deterministic. At v0.38 it runs on the proposer's own block too, before the prevote (`consensus/state.go` at v0.38.17, about line 1381). A refusal means a nil prevote and a new round, so with one validator it can arise only on a backward step of the custodian's clock. To avoid that, `PrepareProposal` takes the instant as the later of its clock and the previous instant plus the smallest step (1 ms), or waits until its clock passes the previous one, as P-4's rule does.

**`FinalizeBlock`** reads the clock item's instant as the base's clock for the block and each item's recorded arrival as its arrival (C-B5.28); it gives each sequenced item its index as today and reads no clock. Each event's time, arrival and source instants (C-B3.18) come from the block.

**The wake.** With nothing pooled, no block is made, so a due instant with nothing arriving (an execute job's bound; C-B5.35's wait) needs one. Each `FinalizeBlock` emits the next due instant as an event; the custodian's timer beside the node, in the actuator worker's process where there is one (F-3's pattern), subscribes as the worker does and submits a *wake item* once its own clock passes that instant. The wake item carries no time the base uses; it is checked at entry for a bound source (C-B5.29), rides with the clock item, takes no index and changes nothing. Neither the clock item nor the wake item is in C-B5.28's list of signals, so neither takes an arrival order or an index. If the timer is late or down, the close comes at the next block with the same content: the wake bears on latency only. Fallback (e): `create_empty_blocks_interval` set to the finest bound, with no timer, at the cost of idle blocks.

**Replay.** CometBFT replays stored blocks through `FinalizeBlock` only. Every instant the resolution reads (the clock item's, each arrival, each expiry and each cannot be determined at a bound) is in the block, so a replay rebuilds the same state and app hash with no clock read, and the due instants, derived from them, are rebuilt too.

**The estimate's oracle answer.** `PrepareProposal` runs the block's resolutions in order on a copy of the state (P-2 allows it to be non-deterministic); where a check needs an estimate and the first stage allows (C-B5.10), it asks the oracle and waits at most C-B2.6's bound on the custodian's clock, and it attaches the answer, or cannot be determined at the bound, or the typed failure, to that request's item in the block. The answer is never pooled, takes no index and is taken in the resolution that asks (C-B5.34): it is asked for that resolution and read by it. `FinalizeBlock` reads the attached answer where it would call the oracle, as Temporal reads an activity's result from history (P-7); `ProcessProposal` refuses a block whose request lacks one. The same holds for C-B5.35's re-estimate at actuation under the batch's state. Cost: the block waits for its slowest estimate, so the bound must sit well under `timeout_propose` (3 s, scheduled before `PrepareProposal` runs: `consensus/state.go` at v0.38.17), or the round may move on without the proposed block; not examined, a point for the proof. A round that is refused or times out asks the oracle again in the next `PrepareProposal`. Only the answer in the committed block is read, so C-B5.34 holds.

**Each clause, now.**

| Clause | Holds? | Why |
|---|---|---|
| C-P4.8 | yes | the close at $d$ is computed from recorded arrivals, the close first included; the act follows within a round (about 1.04 s, WP33's latency) while items are pooled |
| C-B2.6 (execute) | yes | cannot be determined enters at $d$, in its own batch, woken if nothing is pooled; a late answer is held for no one |
| C-B2.6 (estimate) | yes | the bound is waited in `PrepareProposal`; the answer is recorded in the block and replayed |
| C-P4.11 | yes | the expired request is refused at its bound with no index, its refusal in the block |
| C-P4.12 | yes | the repeat's recorded arrival against the spending block's clock instant, exact to the round |
| C-B5.28 (G-T1) | yes | arrivals read at entry, recorded in the block |

**Whether a contract change is needed.** None. The contracts name the base's clock and never how it is read; the clock item is how a replicated base reads it, the custodian's bound clock recorded where the replay finds it. The logical record (each batch's content, each index, each instant in a bundle) is the one the base makes at each criterion's instant. What differs is when the reply is sent: up to a round after $d$ while items are pooled, and up to the wake's delay otherwise. C-B2.6 already calls latency physical, and C-B5.30's "replied to at once" is read as at the first block after the bound, as are C-B5.31's and C-B5.37's closes at a bound. If he reads "at once" as a bound on that delay, the point is his (R-15); this page proposes no text. The per-transaction arrivals are the proposer's alone: several validators could check the clock item's instant by P-4's timely predicate, but not another's arrivals; that is the one-validator bound's (the scope's non-goal; F-2's first revisit trigger).

## 5. The proof plan

For C5 on C1's harness, or this unit's later proof step; each sequence is compared with the base line by line, and C5 keeps the F-7 result on the application as it stands and the result on the clock item. The application's clock is a clock sensor over an injectable source (`spec/logical/clock.py`), so a test fixes instants exactly while the node runs on 127.0.0.1 (CometBFT v0.38.17, one validator, each process by its own PID).

| Sequence | What it sends | Expected lines on the clock item |
|---|---|---|
| T-1 time close | a time criterion of 3 s; one harvest; nothing more | the batch closes at arrival + 3 s, holding the harvest: decision, move and $n$ the base's, `same`; the block's clock instant at most about 1.2 s after (one round at the default `timeout_commit`; WP33's lag of 1.05 to 1.19 s) |
| T-2 close first | as T-1, a second harvest arriving at exactly the close instant | the second is in the next batch, `same` on both lines |
| T-3 job bound | an execute whose stub never answers, a job bound of 2 s, nothing pooled | a wake item enters; cannot be determined at its own index, closing its batch; a later answer held for no one; `same` |
| T-4 held bound | per-actor order, counters reversed, the earlier never sent, a bound of 2 s | the later is refused as cannot be determined with no index, `same`; its refusal's link in its chain |
| T-5 span | a declared span of 2 s; spend, repeat at 1 s and at 3 s, under each sequel | within: the first move's state; after: a new move, or cannot be determined; `same` |
| T-6 estimate | a rule needing an estimate; a stub giving a different answer each call, then one never answering | one recorded answer per request; cannot be determined at the bound; `same` |
| T-7 replay | after T-1 to T-6, stop the node, start it on its stored blocks with a fresh application whose clock source and oracle stub raise if called | the same app hash at every height; neither called |
| T-8 idle | after T-7, 5 s with no traffic | the height stops at the last block plus the empty one carrying its app hash (R-6 unchanged) |
| T-9 timer stopped | as T-1 with a second item waiting, the timer stopped | the batch still closes at the next block, with the content of a close at its due instant; `same` |

On the application as it stands, T-1 to T-4 are F-7's instances (no close, or a close at block time) and T-6's replay may differ; T-5 passes within the lag.

## 6. The clauses touched

Read, not edited: C-P4.8, C-B2.6, C-P4.11, C-P4.12 (F-7's four); C-B5.28 (G-T1); C-B5.30, C-B5.31, C-B5.34, C-B5.37 and C-P4.13 with C-B5.35 (where the bounds act); C-B5.10 (the estimate); C-B3.18 (the instants in each bundle); C-B5.26 and C-B5.36 (G-T2, to M1). No contract text is proposed.
