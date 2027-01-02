# WP32-U4: trace of the survey of event sourcing and durable workflow

This unit writes `notes/mission-3/research/reuse/event-sourcing-workflow.md`, family 4 of D-1 in `work-packages/WP32-scope-of-work.md`, which the ACE approved on Thu 31 Dec 2026 at 17:26 (`work-packages/WP32-decisions.md`). Its basis is the common brief, `work-packages/briefs/wp32-common.txt` (PM14), and `MISSION-3-decisions.md`, 17:17 and 17:21. Written on Thu 31 Dec 2026, finished at 17:36 (`TZ=America/New_York date`). The review round (PASS WITH FIXES, F1 to F12) follows a merge of dev at `4c7f8d7e6`, which holds WP30-join and his rulings of 15:47; the record is now judged against C-B1 0.7, C-B2 0.6, C-B3 0.8, C-B5 0.14, C-P2 0.8 and C-P4 0.6.

## What was read

| Input | Used for |
|---|---|
| `notes/mission-2/architecture/contracts/adapter.md` (C-B5, version 0.14) | admission (C-B5.6 to C-B5.14), the two state machines (C-B5.25, C-B5.26), sequencing (C-B5.28 to C-B5.37), the working state (C-B5.16) |
| `parts.md` (C-P2, version 0.8; C-P4, version 0.6) | the ledger slot, C-P4.6 (no working state rebuilt from the log), C-P4.7 to C-P4.13 |
| `bindings.md` (C-B1, C-B2, C-B3) | the conditional write and tokens (C-B1.2), the oracle's bound (C-B2.6, C-B2.8), the chain, its heads kept by the base, and the pipeline (C-B3.5, C-B3.8, C-B3.13, C-B3.17; his ruling of 31 Dec 2026, 15:47 (8.1 (b))) |
| `notes/mission-3/design/sequencing.md` | E-1 to E-12 |
| `notes/mission-3/research/sequencing/sources-ledgers.md` | F4 (invalid transactions kept) and D1 (an identity scoped by its submitter), cited by id |
| `work-packages/WP30-decisions.md` 09:41, 16:12; `WP28-decisions.md` 31 Dec 2026, 07:57 (6.3); `MISSION-3-decisions.md` 30 Dec 2026, 14:35, and 31 Dec 2026, 15:47 (8.1 (b), Q2 (b), 8.5 *bundle*) | the low-level calls and rulings each candidate is read against |
| `docs/vocabulary/glossary.md`, `scripts/vocabulary-prose-terms.txt` | glossary words for byoo's things; section 8's avoided words |

Web pages were read on 2026-12-31 and are listed, each with its date, in each entry's **Sources.** Release dates and licences come from the GitHub API (`/releases`, `/repos`) and the PyPI JSON API, cross-checked against the vendors' pages where they gave one.

## Candidates

| Candidate | Entry or set aside | Why |
|---|---|---|
| KurrentDB, Axon, Temporal, Zeebe | entry | named by the scope |
| eventsourcing (Python), DBOS, Restate, Apache Kafka | entry | named by the unit's brief as examples; each bears on a key question (native Python event store; in-process durable workflow; one writer per key; a log with no conditional append) |
| Marten, Message DB, Cadence, Prefect, Dagster | set aside, one line each | .NET only; quiet since 2022; covered by Temporal's entry; data-pipeline schedulers with no command decision |

## Judgement calls

| Call | Reason |
|---|---|
| The four key questions are answered once in the opening, then per entry | The unit's brief asks them across the family; the entry form stays as the common brief fixes it |
| An event store is read as the custodian's pipeline, not as the ledger's owner | C-B3.17 and his ruling of 30 Dec 2026, 14:35 (5.2): the base keeps no store. The engine keeps each chain's head and writes the predecessor's hash (C-B3.8, 15:47 (8.1 (b))); the store's expected-version check only refuses a fork. Read that way, a store meets C-B3 with no change |
| Admission on an aggregate is "carries a part, in part" and never "carries it" | A rejected command emits nothing (C-B5.18 logs refusals); aggregate state is replayed from its own stream, while facts come from systems of record with tokens (C-B1.2); replaying the ledger is ruled out by C-P4.6 |
| Durable workflow is placed behind the oracle (C-B2.8), not in the base | Its timeouts are the oracle's own; on dev as judged, C-B2.6 sets no byoo bound on an execute's answer, and the workflow's result returns as an execute's answer, a signal held under the move's identity (C-B5.34, C-B5.37; 15:47 (Q2 (b))). Holding those answers, or a case's working state, in a workflow is how the working state is held (C-B5.16, phase 3's): a low-level call |
| A move's machine on a workflow is fit only if receipts still pass the base's sequence | C-B5.27 and C-B5.34 clear a receipt at its own index before the next request on the case |
| "Known production users" are given only where a vendor page names them | No user is asserted from memory. Where no page named any, the entry says so |
| Kafka's idempotent producer is left out | No page read in this unit documents it; the entry cites C-B3.5's content-derived id instead |

## Low-level calls challenged

None is revised. Each entry names the calls a candidate *would* revise if used outside the place the survey gives it. One is a low-level call: holding byoo's execute answers or a case's working state in a durable workflow, which is how C-B5.16 leaves the working state to phase 3 (Temporal's entry). Every other revision found is a change to a contract's meaning (C-P4.6, C-B3.8 and C-B3.9, C-B5.26, C-B5.29 and C-B5.33, C-P2.1), so it is marked for him and not taken under 17:17.

## Checks

- `uv run --frozen ruff format --check notes/mission-3/research/reuse/event-sourcing-workflow.md`: already formatted.
- The prose vocabulary check, as `scripts/check.sh` runs it, with `--base notes/mission-3/research/reuse`: no listed word in the file. Its only output is stale allow entries for files outside that base, which is expected when the base changes.
- About 180 lines, under the 300-line ceiling; the brief asked for about 200.

No private source was opened. No read-only clone was read.
