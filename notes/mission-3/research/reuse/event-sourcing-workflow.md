# Reuse family 4: event sourcing and durable workflow

WP32's unit U4 (D-1, family 4 of `work-packages/WP32-scope-of-work.md`). It judges the tools of this family against byoo's contracts (`notes/mission-2/architecture/contracts/`) and the sequencing engine's functions (`notes/mission-3/design/sequencing.md`, E-1 to E-12), and recommends nothing: the shortlist is U6's. Read on Thu 31 Dec 2026 (`TZ=America/New_York date`), every page public. Source ids from WP30's `notes/mission-3/research/sequencing/sources-ledgers.md` (F4, D1) are cited, not repeated. The trace is `work-packages/WP32-U4-trace.md`.

Judged against dev at `4c7f8d7e6`: C-B1 0.7, C-B2 0.6, C-B3 0.8, C-B5 0.14, C-P2 0.8, C-P4 0.6.

**What the family is.** Two kinds of tool. An *event store* keeps every change as an immutable event appended to a *stream* (one ordered sequence, often one per entity), and rebuilds current state by replaying it. Appends carry an *expected version*: the append succeeds only if the stream is still at the version the writer read, which is *optimistic concurrency*. A *projection* is a view built by reading streams. Event-sourcing frameworks add the *aggregate*, an entity whose state is replayed from its stream, and its *command handler*, which takes a *command* (a request to change it), decides, and emits events or rejects it. A *durable workflow* engine (also *durable execution*) runs a program whose progress is checkpointed, so that after a crash it resumes where it stopped; its outside calls are *activities* or *steps*, each with timeouts and retries, and its record of progress is its *history*. *Idempotent* means a repeat changes nothing more. *Source-available* means the source can be read but the licence is not an open-source one. Tool-specific words: a *notification log* (the eventsourcing library) numbers every event of an application in commit order; a *dynamic consistency boundary* (Axon) checks an append against the events a query over tags selects, not one stream's version; *BPMN* is a standard notation for business processes, and an *incident* (Zeebe) is a failed job held for a person; a *virtual object* (Restate) is keyed state with one writer per key; a *partition* (Kafka) is one ordered log, an *offset* an entry's place in it, and a *KIP* a Kafka improvement proposal; *JVM* is the Java virtual machine.

**Why it bears on byoo.** byoo's ledger is an append-only record per case with a chain (C-B3.8), handed to a pipeline the custodian binds (C-B3.17); admission is a decision on a call that yields events (C-B5.7 to C-B5.11, C-B5.18); a move is a small state machine that waits for a receipt (C-B5.25); and an execute hands an oracle a job whose answer returns later as a signal, held under the move's identity (C-B5.34, C-B5.37). Each has a twin in this family.

**Searched beyond the named list.** The eventsourcing library (Python), DBOS, Restate and Apache Kafka have entries. Marten, Message DB, Cadence, Prefect and Dagster are set aside at the end, each with its reason. Searched: the vendors' documentation and release pages, PyPI and GitHub's release and repository records.

**The four questions, read across the family.**

1. *The ledger and the custodian's logs on an event store (C-B3, C-P4).* Yes, as the custodian's pipeline, with no contract changed: one stream per chain (each case's, and the one chain of no case) holds the entries (C-B3.8). The engine writes each predecessor's hash from the head the base keeps for that chain (C-B3.8, C-B5.16; his ruling of 31 Dec 2026, 15:47 (8.1 (b))); an append at the expected version lets the store refuse a fork, and a retry resends the entry as written (C-B3.13), which an append with the same event ids makes idempotent (C-B3.5). No store here builds byoo's hashes: the base builds both (C-B3.4, C-B3.8). A projection may serve reporting outside the base. A projection that rebuilt the rig's working state from the ledger would break C-P4.6, a change to a contract's meaning.
2. *Admission as an aggregate's command handler.* Only in part. A command handler decides and emits events, but three things differ. A rejected command emits nothing, where byoo logs refusals as the ledger slot says (C-B5.18, C-P4.1) and a refused request keeps its sequence index (C-B5.33), as Fabric keeps its invalid transactions in the block (F4). The aggregate's state comes from its own stream, where byoo's facts are read from systems of record through adapters with version tokens (C-B1.1, C-B1.2, C-B5.9). And replaying the ledger to rebuild state is ruled out (C-P4.6). An aggregate can hold the case's position and its queued moves in a store of its own, which C-B5.16 leaves to phase 3; it cannot be the ledger.
3. *An execute's job and the move's state machine on a durable workflow (C-B2.6, C-B5.37).* The job fits well behind the oracle: what the machine behind an oracle does is the custodian's provisioning (C-B2.8). Temporal's activity timeouts bound one attempt and the whole call, but they are the oracle's own (C-B2.8); On dev as judged, byoo sets no bound on an execute's answer, which enters as a signal at its own index whenever it comes (C-B2.6, C-B5.34, C-B5.37); a bound on the job, ruled (a) at 17:16 (WP30-decisions), awaits its text, and the recommendation rechecks this once it lands. A move's machine (C-B5.25) fits a workflow that waits for a receipt with no timeout (C-B5.16). The global sequence does not fit: these engines order per workflow or per key, where byoo fixes one sequence over every case and batch (C-B5.33, C-P4.8).
4. *Licences.* KurrentDB is source-available (Kurrent License v1); from 26.2 a multi-node deployment needs a paid key, and a single node stays free. Axon Framework's core is Apache-2.0, but Axon Server's free plan is for development only, and its connector moved to the commercial Axoniq Framework in 5.1. Temporal is MIT. Zeebe's source is under the Camunda License 1.0, and since 8.6 production use needs the Enterprise licence. Restate's server is Business Source License 1.1, which allows one's own production use.

| Candidate | Fit | Licence | Live | Python reach |
|---|---|---|---|---|
| KurrentDB | carries a part: the ledger's pipeline | Kurrent License v1, source-available; multi-node paid from 26.2 | 26.2.3, 19 Oct 2026 | client only |
| eventsourcing (Python) | carries a part: the pipeline, or the working state | BSD-3-Clause | 9.5.10, 11 Dec 2026 | native |
| Axon Framework and Axon Server | carries a part: admission's pattern, in part; JVM only | Framework core Apache-2.0; Server free plan not for production | Framework 5.4.4, 30 Dec 2026 | none |
| Temporal | carries a part: the execute job; a move's machine | MIT | server 1.33.0, 17 Dec 2026 | native SDK |
| Zeebe (Camunda 8) | carries a part: the execute job; licence bars free production | Camunda License 1.0; production needs Enterprise | 8.10.16, 28 Dec 2026 | client only |
| DBOS | carries a part: the execute job, in-process over PostgreSQL | MIT | 3.9.0, 18 Dec 2026 | native |
| Restate | carries a part: per-case serial resolution | server BSL 1.1; Python SDK MIT | 1.8.2, 17 Dec 2026 | SDK |
| Apache Kafka | carries a part: the pipeline's transport | Apache-2.0 | 4.4.0, 22 Oct 2026 | client only |

## KurrentDB

**What it is.** The event-store database formerly called EventStoreDB, renamed with 25.0. Streams numbered from 0, an all-events stream giving one commit order, appends checked against an expected version (an exact number, *no stream*, *exists* or *any*), atomic appends across several streams from 25.1, catch-up and persistent subscriptions, server-side projections, and per-stream retention by age, count or truncation.

**Fit.** Carries a part: the ledger's pipeline (C-B3), and the custodian's logs, one line per call (C-B3.16). No fit to admission, the state machines or sequencing: the store orders commits, while byoo fixes each sequence index before resolution (C-B5.33).

**Meets as they stand.** C-B3.8 (one stream per chain, a case's or the chain of no case; the expected version refuses an append that would fork a chain the engine links); C-B3.5 and C-B3.13 (a retry with the same ids writes no duplicate); C-B3.17 and C-P4.3 (the store and its retention are the custodian's); C-B3.14 (the schema version is the bundle's, independent of the store); WP30-decisions 16:12 (entries of no case go to a chain of no case, which is one more stream).

**Would change.** Nothing, if it stays the pipeline. Taking the all-events commit position as the sequence index would revise C-B5.33 (indices fixed in the batch before resolution, a refused request keeping its index) and C-B5.29 (a refusal at entry takes none; WP30-decisions 09:41 (3)): contract's meaning. Building working state from a projection of the ledger revises C-P4.6: contract's meaning. Letting a stream's revision stand in for the hash chain revises C-B3.8 and C-B3.9, his ruling of 30 Dec 2026, 14:35 (5.1) and of 31 Dec 2026, 15:47 (8.1 (b)): contract's meaning.

**Licence.** Kurrent License v1: use, copying and derivative works are allowed, but the software may not be offered as a hosted service, and its licence-key mechanisms may not be circumvented. Not open source. From 26.2, multi-node deployments, archiving and encryption at rest need an Enterprise key; a single node stays free for production, and 26.1 and earlier keep their terms.

**Maturity and liveness.** 26.2.3 of 19 Oct 2026, with 26.0 and 24.10 still patched (24.10.17 of 20 Nov 2026); the repository was active on 24 Dec 2026. The vendor's page carries testimonials from users such as Holcim and Linedata.

**Python reach.** Client only: kurrentdbclient 1.3.6 of 31 Oct 2026, BSD-3-Clause, synchronous and asynchronous.

**Sources.** <https://docs.kurrent.io/server/v25.1/features/streams.html>; <https://docs.kurrent.io/clients/python/v1.3/appending-events.html>; <https://docs.kurrent.io/clients/python/>; <https://github.com/kurrent-io/kurrentdb/blob/master/LICENSE.md>; <https://kurrentdb.kurrent.io/blog/licensing-in-kurrentdb-v26-2-and-beyond-what-s-free-and-what-s-licensed>; <https://github.com/kurrent-io/kurrentdb/releases>; <https://pypi.org/project/kurrentdbclient/>; <https://www.kurrent.io/>. All read 2026-12-31.

## eventsourcing (the Python library)

**What it is.** A Python library for aggregates and event-sourced applications. Each stored event carries its aggregate's id and version, and a recorder keeps one event per position, so a second writer at the same version fails and none of its events is stored. Each event is also given a number in one application-wide *notification log*, recorded atomically with it. Persistence is in memory, SQLite or PostgreSQL, with extension projects for others (Axon Server among them), and optional compression and AES encryption.

**Fit.** Carries a part: the ledger's pipeline in-process, or the store of the rig's working state (C-B5.16). The notification log, numbered in commit order across every aggregate, is the nearest thing in the family to byoo's one sequence across cases (C-B5.33), but it numbers commits, not items before resolution. Admission fits only as question 2 says.

**Meets as they stand.** C-B3.8 (the version check per chain refuses a fork of a chain the engine links); C-B5.16 (a working-state store, its form phase 3's); C-B3.17 holds if it sits in the custodian's pipeline, outside the core.

**Would change.** As KurrentDB's entry: nothing as pipeline or working-state store, and C-P4.6 (contract's meaning) if the working state were replayed from the ledger. Writing admission as aggregate command methods needs refusals logged beside them (C-B5.18), which the library does not do.

**Licence.** BSD-3-Clause.

**Maturity and liveness.** 9.5.10 of 11 Dec 2026; the repository was active on 24 Dec 2026. The pages read name no production users.

**Python reach.** Native.

**Sources.** <https://eventsourcing.readthedocs.io/en/stable/topics/persistence.html>; <https://github.com/pyeventsourcing/eventsourcing>; <https://pypi.org/project/eventsourcing/>. All read 2026-12-31.

## Axon Framework and Axon Server

**What it is.** A JVM framework for commands, queries and event sourcing (Axon Framework, now at 5.x), with Axon Server as its event store and message router. A command handler on an event-sourced entity checks its input and appends events, which are published when the unit of processing commits. Version 5 adds a *dynamic consistency boundary*, under which an append is checked against the events matching a query over tags rather than against one stream's version. Axon Server 2026.0 can convert stores to that form.

**Fit.** Carries a part: admission's pattern of decide then emit, in part, and the ledger's pipeline through Axon Server. The consistency boundary resembles a write's consistency scope (C-B1.6), but over events, not systems of record.

**Meets as they stand.** As eventsourcing's entry for the pipeline (C-B3.8, C-B3.17); C-B5.7's order fits a handler that runs the checks before appending.

**Would change.** A rejected command emits no event, so refusals must be logged beside it (C-B5.18). Entities replayed from the ledger revise C-P4.6: contract's meaning. It is JVM only, so a Python rig reaches it only over the network, outside the core (C-B3.17; the pipeline is the custodian's).

**Licence.** Axon Framework's core is Apache-2.0. From 5.1 the Axon Server connector, event storage on Axon Server, the DistributedCommandBus and DistributedQueryBus and the dead-letter queue are in the commercial Axoniq Framework, under the Axoniq Terms of Service, with a 14-day evaluation for company use. Since 2025.2 Axon Server shows the AxonIQ Software Subscription Agreement: the free Developer plan is for development and testing, and running past 14 days, or in production, needs a paid plan.

**Maturity and liveness.** Axon Framework 5.4.4 of 30 Dec 2026; Axon Server 2026.0 (Java 21 minimum). The pages read name no production users.

**Python reach.** None from AxonIQ; an extension project of the eventsourcing library reaches Axon Server.

**Sources.** <https://github.com/AxonIQ/AxonFramework>; <https://docs.axoniq.io/axon-framework-reference/5.1/release-notes/major-releases/>; <https://docs.axoniq.io/axon-framework-reference/5.1/commands/command-handlers/>; <https://docs.axoniq.io/axon-framework-reference/5.1/framework-comparison/>; <https://docs.axoniq.io/axon-server-reference/v2026.0/rn-as-major-releases/>; <https://discuss.axoniq.io/t/sudden-license-change-of-axon-server/6539>. All read 2026-12-31.

## Temporal

**What it is.** A durable-workflow engine: a server, persisted in Cassandra, MySQL or PostgreSQL (SQLite for development only), and SDKs. A workflow's code is replayed from its history, so it must be deterministic. Activities carry four timeouts (schedule-to-start, start-to-close, schedule-to-close and heartbeat) and retry settings. A running workflow takes *updates* (tracked writes; a validator may reject one before it reaches the history), Temporal *signals* (asynchronous messages, not the glossary's *signal*) and Temporal queries (reads of a workflow from outside, not the glossary's *query*). One open run per workflow id. A history ends the run past 51,200 events or 50 MB, and continue-as-new starts a fresh one.

**Fit.** Carries a part: the oracle's job for an execute (C-B2, C-B5.37) and a move's machine (C-B5.25). A workflow per case could hold the case's working state, one writer at a time (C-B5.16). A move's workflow must still take its receipt from the base, at the receipt's sequence index (C-B5.27, C-B5.34), and not straight from the actuator. It does not carry sequencing: it orders messages per workflow, not one sequence over every case (C-B5.33), and a single sequencing workflow would meet the history limit.

**Meets as they stand.** C-B2.6 (on dev as judged, no byoo bound on an execute's answer; a late result still enters as a signal); C-B2.8 (the job and its timeouts are the custodian's); C-B5.34 and C-B5.37 (the workflow's result reaches byoo as an execute's answer, a signal held under the move's identity; the execute's call awaits only the taking of the job, which a started workflow is); C-B5.16 (a queued move waits with no timeout from the base; a workflow can wait for a receipt indefinitely).

**Would change.** Nothing, behind the oracle. Holding the answers byoo now holds (C-B5.34; his ruling of 31 Dec 2026, 15:47 (Q2 (b))), or a case's working state, in a workflow is how the working state is held, which C-B5.16 leaves to phase 3: low-level call. Admission in an update validator leaves no record of a refusal in the history, so byoo's own refusal log stays (C-B5.18).

**Licence.** MIT, server and Python SDK.

**Maturity and liveness.** Server 1.33.0 of 17 Dec 2026, with 1.32 and 1.31 patched on 18 Dec 2026; about 25,000 stars. The vendor names users such as Snap, Coinbase and Vinted.

**Python reach.** Native SDK: temporalio 1.38.0 of 9 Dec 2026, MIT.

**Sources.** <https://github.com/temporalio/temporal>; <https://github.com/temporalio/temporal/releases>; <https://docs.temporal.io/encyclopedia/detecting-activity-failures>; <https://docs.temporal.io/encyclopedia/workflow-message-passing>; <https://docs.temporal.io/develop/python/message-passing>; <https://docs.temporal.io/workflow-execution/workflowid-runid>; <https://docs.temporal.io/workflow-execution/limits>; <https://docs.temporal.io/temporal-service/persistence>; <https://temporal.io/in-use>; <https://pypi.org/project/temporalio/>. All read 2026-12-31.

## Zeebe (Camunda 8)

**What it is.** Camunda 8's engine, which runs BPMN process instances (a standard notation for business processes). Job workers activate jobs by type; a job not completed within its timeout may go to another worker, so handlers must be idempotent. A failed job with no retries left raises an *incident*, which waits for a person; a second worker's completion of the same job is rejected.

**Fit.** Carries a part: the oracle's job for an execute, as Temporal does. Its state machine is BPMN's, which byoo's two blocks (C-P2.1) and C-B5.25 would have to be mapped into; no fit to sequencing or the ledger.

**Meets as they stand.** C-B2.6 and C-B2.8, behind the oracle; an incident resembles a handler holding a move for a person (C-B5.24), but on the oracle's side.

**Would change.** Nothing behind the oracle. Carrying byoo's rules as BPMN would revise C-P2.1 (two blocks only): contract's meaning.

**Licence.** Source under the Camunda License 1.0; compiled software under a proprietary non-production or Enterprise licence. Since 8.6, production needs the Enterprise licence; up to 8.5 the Zeebe Community License allowed it.

**Maturity and liveness.** 8.10.16 of 28 Dec 2026; case studies name users such as Magenta Telekom and Proximus.

**Python reach.** Client only: the official camunda-orchestration-sdk (10.5.2 of 30 Dec 2026), and the community pyzeebe (MIT, 4.7.0 of 15 Oct 2025).

**Sources.** <https://docs.camunda.io/docs/reference/licenses/>; <https://camunda.com/blog/2024/10/camunda-licensing-what-you-need-to-know/>; <https://docs.camunda.io/docs/components/concepts/job-workers/>; <https://github.com/camunda/camunda/releases>; <https://docs.camunda.io/docs/apis-tools/python-sdk/>; <https://pypi.org/project/pyzeebe/>; <https://camunda.com/case-studies/>. All read 2026-12-31.

## DBOS

**What it is.** A durable-workflow library, not a server: workflows and steps checkpointed in PostgreSQL, resumed after a crash from the first step with no saved output. A workflow id makes a repeat run once and return the first result; a timeout, stored in the database, cancels a workflow and its children.

**Fit.** Carries a part: the oracle's job for an execute, in-process. The id's repeat rule resembles C-B5.26, but its scope is the application, where byoo's, like Canton's (D1), is the submitter's: the actor and the case. A refused decision in byoo spends no identity.

**Meets as they stand.** C-B2.6 and C-B2.8, behind the oracle; C-B5.34 and C-B5.37 (the oracle runs the job; its answer returns to byoo as a signal).

**Would change.** Nothing behind the oracle. Using its workflow ids as byoo's identities would revise C-B5.26's scope (WP28-decisions, 31 Dec 2026, 07:57 (6.3)): contract's meaning.

**Licence.** MIT (the library); its Conductor and enterprise extensions are optional add-ons, whose terms were not read.

**Maturity and liveness.** 3.9.0 of 18 Dec 2026. The pages read name no production users.

**Python reach.** Native: dbos 3.9.0, MIT.

**Sources.** <https://docs.dbos.dev/architecture>; <https://docs.dbos.dev/python/tutorials/workflow-tutorial>; <https://github.com/dbos-inc/dbos-transact-py>; <https://pypi.org/project/dbos/>. All read 2026-12-31.

## Restate

**What it is.** A durable-execution server with SDKs. A *virtual object* is keyed state with one writer at a time per key: its requests queue per key, and keys run in parallel. A workflow's main handler runs once per id.

**Fit.** Carries a part: one writer per case, which gives only the per-case part of the null filling's one-after-another resolution (C-P4.7; WP30-decisions 09:41 (1) orders the whole batch across cases). Not one sequence across cases (C-B5.33), batches (C-P4.8) or signals cleared before requests (C-B5.32).

**Meets as they stand.** C-B5.16 (a case's working state held per key); C-B2.6 and C-B2.8, behind the oracle.

**Would change.** Ordering per case only would revise C-B5.33's one sequence over every case and none (E-6): contract's meaning.

**Licence.** Server: Business Source License 1.1, which allows any production use running one's own services and bars offering it as a public platform; each release becomes Apache-2.0 four years after it ships. Python SDK: MIT.

**Maturity and liveness.** 1.8.2 of 17 Dec 2026. The pages read name no production users.

**Python reach.** SDK: restate-sdk 1.6.0 of 9 Dec 2026; the server is a separate binary.

**Sources.** <https://github.com/restatedev/restate/blob/main/LICENSE>; <https://github.com/restatedev/restate/releases>; <https://docs.restate.dev/foundations/services>; <https://github.com/restatedev/sdk-python>; <https://pypi.org/project/restate-sdk/>. All read 2026-12-31.

## Apache Kafka

**What it is.** A partitioned, replicated append-only log: each partition is totally ordered by offset, with retention by time or size per topic. An append conditioned on the expected offset was proposed as KIP-27 and never adopted.

**Fit.** Carries a part: the transport of the custodian's pipeline. With no conditional append, nothing in Kafka refuses a fork; the engine supplies each predecessor's hash (C-B3.8), so one producer per partition suffices. Admission and sequencing: no fit.

**Meets as they stand.** C-B3.8 (the engine keeps the head; the partition carries entries in order) and C-B3.17; C-B3.5 (the event's id, from its content, still tells a retry from a new event).

**Would change.** Nothing, as transport.

**Licence.** Apache-2.0.

**Maturity and liveness.** 4.4.0 of 22 Oct 2026, with 4.3.2 of 23 Oct 2026; the repository was active on 31 Dec 2026. The pages read name no users.

**Python reach.** Client only, for example confluent-kafka 2.16.2 of 18 Nov 2026, Apache-2.0.

**Sources.** <https://kafka.apache.org/community/downloads/>; <https://cwiki.apache.org/confluence/spaces/KAFKA/pages/60623883/KIP-27+-+Conditional+Publish>; <https://issues.apache.org/jira/browse/KAFKA-2260>; <https://github.com/apache/kafka>; <https://pypi.org/project/confluent-kafka/>. All read 2026-12-31.

## Set aside

- **Marten** (MIT, V10.7.0 of 23 Dec 2026; <https://github.com/JasperFx/marten>): an event store on PostgreSQL, the same shape as eventsourcing's entry, but .NET only, with no Python reach.
- **Message DB** (MIT; <https://github.com/message-db/message-db>): a PostgreSQL event store with an expected-version write, but its last release is v1.3.0 of 13 Oct 2022 and its last push April 2024.
- **Cadence** (Apache-2.0, v1.4.6 of 18 Dec 2026; <https://github.com/cadence-workflow/cadence>): the engine Temporal forked from, the same shape; Temporal's entry covers it, and Temporal has the native Python SDK.
- **Prefect** (Apache-2.0, 3.10.0 of 30 Dec 2026; <https://pypi.org/project/prefect/>) and **Dagster** (Apache-2.0, 1.13.35 of 18 Dec 2026; <https://pypi.org/project/dagster/>): schedulers for data pipelines, with no append conditioned on a version and no decision on a command; for an oracle's batch job, Temporal and DBOS fit more directly.

All read 2026-12-31. For the shortlist (U6): eventsourcing or KurrentDB as the custodian's pipeline, and Temporal or DBOS behind the oracle, whose answer returns to byoo as a signal. Each meets the contracts as they stand in that place, and none carries admission or the sequencing engine without changing a contract's meaning.
