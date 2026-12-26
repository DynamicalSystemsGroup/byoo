# Trade study: the logging policy's form (envelope, hashing, store interface)

| | |
|---|---|
| **Status** | WP13 unit U4, a record of deliverable D-3 (`work-packages/WP13-scope-of-work.md`; WP13 R-6). A recommendation for the ACE's call, logged in `work-packages/WP13-decisions.md` and held to the architecture review (M5). |
| **Level** | Logical. A physical option is named only where it is what is compared. |

## Question

What is the shape of a logged event, how is it hashed, what must the log store interface cover, and where does the default log store sit relative to the core?

- **Serves.** Mission G5 and R-9 (events append-only, immutable, schema-versioned, attributed by case, time and actor, content-hashed, partitioned by time and case, written through a store interface, retention declared, working state and response time flat); mission R-8 (landed, observed, reported and deviation told apart). In `functional.md`: F-B31 to F-B35, F-C4, F-I8; and F-B40 and mission G8 for core size.
- **Hard to undo.** Every event written carries the envelope and its hash; a log is immutable, so a later change of envelope or hash is a migration that either rewrites history (refused by F-B32) or leaves two eras to read. Readers outside byoo (F-I8) will depend on the envelope.
- **Not decided here.** The file format, canonical byte form for hashing, directory layout and remote stores (WP13 non-goal; phase 3, D-4). **The default store's place** is U2's block test (WP13 G-6, default 5); this record gives the evidence and a lean.
- **Weighed against directions 55 to 57.** RS4 predates them. It assumes no first-mission behaviour is preserved; its "takes" are candidates (RS4, "What byoo takes"). Where it leans on the first mission's store (`concept-audit.md` CN-57, CN-58), that is evidence of a need, not a constraint (direction 56).

## Sources

- `notes/mission-2/research/RS4-event-logs.md`: findings 2 (CloudEvents attributes, extensions, `source`+`id` uniqueness), 3 (two clocks), 4 (no standard carries integrity or attribution), 7 (compaction against retention), 9 (hash chain against Merkle tree; the whole-file recompute gap), 10 (single writer per partition), 11 (probe: flat latency, tail hash only), 12 (flat state by construction); "Where sources disagree or are thin"; "What byoo takes" (a) to (d).
- `notes/mission-2/research/concept-audit.md`: CN-57 (envelope as block), CN-58 (default store, "proposed disposition for D-2"), CN-61 (state is not read back from events).
- `notes/mission-2/research/RS6-mission-twin.md`, finding 10 (a consumer needs case, time, actor, hash and schema version, readable offline).
- Outside sources as RS4 cites them: CloudEvents spec [2]; OpenTelemetry log data model [4]; RFC 6962 [10]; POSIX `write` [11].
- `MISSION-2.md`, Agent's defaults ("The default log store is local append-only files... standard library only").

## Alternatives

| ID | Option | Concretely |
|---|---|---|
| A | **Reuse CloudEvents as is**, per-event content hash | `id`, `source`, `specversion`, `type`, `time`, `subject` (the case); byoo's fields (actor, role, provenance kind, schema version, content hash) as extension attributes. No link between events. |
| B | **Reuse OpenTelemetry's log record as is**, per-event hash | `Timestamp` and `ObservedTimestamp`, `EventName`, `Resource`, `Attributes`, `Body`; byoo's fields in `Attributes`. No link between events. |
| C | **Build** an envelope, with a chain | byoo's own minimal fields, borrowing the two clocks; a hash link from each event to its predecessor in its partition. |
| D | **Reuse CloudEvents as is, plus a chain** | A, and the store links each event to its predecessor's hash in the partition (head hash the only writer state), with an optional outside anchor for the head (a later option, RS4 finding 9). |

Common to all four: the core builds the event and its content hash; the store owns partitions and any link between events. The **store interface** covers (RS4 "What byoo takes" (d)): append (one event; returns an id or refuses), read by case and time range (bounded to partitions, never the whole log), verify, list partitions, declare and apply retention (whole partitions, itself logged), seal a closed partition, refuse any rewrite or delete outside retention; unsupported capabilities are declared, not assumed.

## Criteria and weights

| ID | Criterion | Traces to | Weight |
|---|---|---|---|
| L1 | Carries every R-9 field and tells landed, observed, reported and deviation apart (two clocks, provenance kind) | mission R-8, R-9; F-B32, F-B34 | 20 |
| L2 | Established practice, readable by another data product without byoo | mission G5; F-I8 | 15 |
| L3 | Small core: least code and concepts for byoo to own | mission G8; F-B40; direction 57 | 20 |
| L4 | Tamper evidence: a rewrite is refused and an edit detected | mission R-9; F-B32 | 15 |
| L5 | Working state flat as the log grows | mission R-9; F-B33 | 10 |
| L6 | Schema versioned and the store swappable: envelope version independent of the store | mission R-9; F-B3; mission R-17 | 10 |
| L7 | Reversibility: cost of changing the choice after events are written | mission R-13 (hard to undo) | 10 |

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A CloudEvents | B OpenTelemetry | C Build + chain | D CloudEvents + chain |
|---|---|---|---|---|
| L1 | 4: one `time`; observation time and kind are extensions | 5: two clocks and event name native (RS4 f3) | 5: fitted to R-8 | 4: as A |
| L2 | 5: a ready envelope with a duplicate test (`source`+`id`; RS4 f2) | 3: a telemetry model; a SOP record is not telemetry; no JSON Lines form read | 2: readers need byoo's spec | 5: as A; the chain is per-file practice, not a standard (RS4 "thin") |
| L3 | 4: fields and a hash; no chain code | 3: resource and attribute structure byoo must populate | 2: byoo defines and documents all of it, and the chain | 3: A plus a chain held in the store, not the core |
| L4 | 2: a hash of content alone is recomputable with the edit | 2: same | 4: an edit breaks the chain (RS4 f11); a whole-file recompute needs an anchor (f9) | 4: as C |
| L5 | 5: nothing carried | 5: nothing carried | 4: tail hash per open partition, recovered from the file's last bytes (f11) | 4: as C |
| L6 | 4: `specversion` versions the envelope only; byoo's schema version is an extension (f2) | 3: no version field of byoo's own | 5: own schema version | 4: as A |
| L7 | 3: a chain can start later at a partition boundary; earlier events stay unlinked | 3: as A | 2: moving to a standard later re-projects every event and changes its hash | 4: standard envelope; chain already present |
| **Total** | **3.85** | **3.45** | **3.40** | **3.95** |

## Robustness

D leads A by 0.10: the envelope choice is robust, the chain is a close call.

**Method (rerunnable).** Single-weight sweep: for each criterion in turn its weight runs from 0 to 100 and the other six keep their base proportions and are rescaled to sum to 100 minus that weight; totals are recomputed from the Scores table (weighted mean of the scores) at every point, and the flip point is the weight at which another option first leads (a crossing of two totals, solved exactly; the sweep is checked on a 0.01 step). A tie at a weight is not a lead. Scores are not changed.

| Criterion (base) | Flip point of the leader (D) |
|---|---|
| L1 (20) | above 46.7, B leads |
| L2 (15) | none in 0 to 100 (at 100, A and D tie at 5) |
| L3 (20) | above 27.3, A leads |
| L4 (15) | below 10.53, A leads |
| L5 (10) | above 18.2, A leads |
| L6 (10) | above 41.9, C leads |
| L7 (10) | none in 0 to 100 (at 0, A and D tie) |

- **Envelope.** B and C trail D by 0.5 or more; they lead only at the L1 and L6 points above.
- **Chain (D against A).** A wins outside L4 at least 10.53, L3 at most 27.3 and L5 at most 18.2. One point off D's score on L1, L2, L3 or L4 alone hands A the lead; on L5, L6 or L7 alone it ties.
- **Random weights** (20,000 draws, each weight exponential): D 56%, A 32%, C 9%, B 3%. **Each score shifted by -1, 0 or +1** (independently and with equal chance per cell, clipped to 1 to 5; base weights; 20,000 draws, seed 20261226; a tie shares the draw): D 59%, A 35%, B 4%, C 2%.
- **Flip point named:** if the core's budget for the chain matters more than tamper evidence (L3 above 27.3, or L4 below 10.53), choose A. The chain sits in the store, so choosing D does not enlarge the core; the evidence for that is RS4's probe, whose source was not committed and whose line count was not recorded (gap).

## Recommendation

The CloudEvents envelope is a recommendation, not a requirement. It sits behind the log store interface and the envelope and schema version; D-4 or the ACE may substitute any envelope that carries the same fields.

**D: reuse the CloudEvents envelope as is, with byoo's fields as extensions; the core builds the event and its content hash; the store links events in a partition by hash and offers verify, with an outside anchor left as a later option.** It sits behind the **log store interface** (F-B32), with the **event envelope and its schema version** as the contract's other face (F-I8). For the ACE's call.

**For U2 (the store's place; U2 decides).** Evidence: the interface, the envelope and the content hash are the base's, since F-B32 has the base refuse rewrites and F-B31 has it log exactly the policy. A default file store with the chain needed only standard-library calls and a tail hash in the probe (RS4 f11), so it adds no dependency but adds lines (unmeasured). Mission default says it is the default store, which reads as in the core. Lean: put the file store beside the core as the first adapter if the core's own tests can run on a test store of the interface; put it inside only if U2's block test finds an assembled class cannot run without one (F-B31: no store named, no log).

**Problem-level items for the ACE.** (1) No source defines a canonical byte form for hashing; D-4 must set it. (2) A log written without a chain cannot gain one for its past; if A were chosen first, the first sealed partition would start the chain.

## Losing options and what would reopen them

- **A (no chain):** reopen if the core's size budget proves tight enough that U2 moves chain code out of reach, or if command's record is trusted without tamper evidence.
- **B (OpenTelemetry):** reopen if byoo's logs are shipped to telemetry back ends as their main use, so that its two clocks and ingest tooling outweigh L2 (cut to a mapping layer).
- **C (build):** reopen if an envelope standard proves unable to carry R-8's kinds without strain, or CloudEvents moves incompatibly.
- **D's chain by itself:** reopen toward a Merkle form with signed roots (RFC 6962) if an outside party needs proofs of consistency; that is D-4's.
