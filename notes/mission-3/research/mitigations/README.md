# The mitigations: the summary for his review (WP35, D-6)

The summary of WP35's coverage and of the mitigation for each named gap (`work-packages/WP35-scope-of-work.md`, D-6, G4; R-5, R-7 to R-9). Drafted by unit S, documents only (`work-packages/briefs/wp35-s-brief.txt`; `WP35-decisions.md`, Fri 01 Jan 2027, 05:54), on Fri 01 Jan 2027 from 06:01 (`TZ=America/New_York date`); brought up to C8b by S2 from 13:23 (`work-packages/briefs/wp35-s2-brief.txt`), and up to C8k, the last unit, by S3 from 17:02, on the acceptance review's G-2 (`work-packages/briefs/wp35-s3-brief.txt`; `work-packages/WP35-review.md`). Each line cites its source; the evidence is in the pages and the matrix's fragments. No contract is edited (R-8). The trace is `work-packages/WP35-S-trace.md`.

## 1. The matrix's totals

From `../reuse/roundtrip/coverage/matrix.md`, which joins the twenty-six merged fragments: **126 rows over 82 clauses: 97 pass, 9 differ, 1 known difference, 15 cannot run, 4 stand-in.** The draft's 90 rows (60 pass, 11 differ) gained C7 to C8b's, then C8c to C8k's 22 (21 pass, 1 known difference).

- **Differ:** 5 are the known `spec/` gaps, the node conforming: F-4 in four, M7d's listing gap in one (C-B5.3). F-7 in two (both pass on the clock item's stand-in); F-13's layer 2 in one, on WP33's worker as it stands (it passes on (g)); F-3 in one, the reading at the reply (W-1, yielded).
- **Closed since the draft:** F-6 (C7c), F-14 and F-15 (C7), G-C2 (C7, corrected by C7b), C8's two gaps, F-16 and F-17 (C8b), the thirteen crashes where a rejection belongs, O-6, O-12, O-18 to O-20 and O-22 to O-29 (C8c to C8k), and O-21's halt in the harness (C8j).
- **Known difference:** C8j's bad stamp against the base (O-21): the harness's copy of stock gauging refuses it, the contract example's copy stalls; section 7's item 19 ends it.
- **Cannot run:** 6 refused at assembly, 1 a property no outcome shows, 5 on what `spec/` does not build, 3 on what the harness has no step for.
- **Stand-in:** the fourth form and the batch's state, on M6's application (C-P3.5, C-K4.7, C-B5.35, C-P4.13).
- **R-2:** no hole: C8 runs the actuator worker on the dock gate, the review desk, route choice and stock gauging, each replayed on (g). **R-3:** 82 of 82 clause ids exist in the contracts.

## 2. The named gaps, one line each (R-5)

Seventeen: F-1 to F-15 (`../reuse/roundtrip/findings.md`) and the packet's L-4 and L-5 (`../../design/whole-design-review.md`, section 1); L-6, L-7 and N-3 are F-6, F-7 and F-8. F-16 and F-17, C8's two differences, were traded in `matrix-c8.md` and closed in C8b before their gate; their rows are in section 3. A section sign names the page's section.

| Gap | Page | The pick | Cost | Proof, and its result | On the engine |
|---|---|---|---|---|---|
| F-1, no recent binaries | `profile.md` §1 | (a) hold v0.38.17 for the round trip; for phase 4, (c) the project's image pinned by digest where byoo ships its image, else (b) a source build; either is a new binary, his, asked at A1 | a new binary (his) and one build stage, or a Go toolchain; (a) falls behind the supported line's patches, ten now, and the gap widens each release (§1) | none: the options are costed, none fetched or tried (the scope's default 6) | the round trip runs v0.38.17 (`findings.md`, F-1) |
| F-2, the transaction cache, with G-T2 | `profile.md` §2 | (c) the cache off, and a fresh nonce on every submission at intake; the 02:05 call amended, not flipped (`WP35-decisions.md`, 02:49) | about 30 bytes a transaction; intake adds the nonce (§2.3) | `proofs/duplicates.py`, tests 6 passed; run of 02:45: without the nonce two identity-less calls were one move, with it two (n 1, n 2); a retry under a new nonce got the first move's state | proved on M1's application over WP33's node; C5's evidence agrees (`matrix-c5.md`); on the carrier, the nonce kept in the state (C7c) and trigger 1's expiry window (C7d to C7h; the matrix's C-B5.2 and C-B5.16 rows) |
| F-3, W-1's late resolution | `worker.md` §2 | (c), the packet's A3 (b): the reply carries queued and the move settles at its receipt's index, the rig optionally holding the reply (text P-1); G-W1 by the status guard and the held reply | contract text; a bound to provision, the held reply waiting two blocks (§2.2) | WP33-U5b's worker, ten calls of ten the same (`findings.md`, F-3); C6's worker on the tender and the fishery, every settled line the base's (the matrix, C-B5.25); C8 on the other four, 0 lines differing in decision, refusals, move and n | working through the worker on all six games; the reading at the reply differs, W-1 yielded (the matrix's C-B5.16 row); P-1 awaits him (H13, A3); text: §4 (2) P-1 |
| F-4, a refusal at entry | `refusals.md` §4, §8 | (b) a refusal record, written to the rig's file before the reply, carried by the next block and linked there with no index; at phase 4 `spec/` splits entry from resolution | a block for each refusal when nothing else is pooled; 144 lines in the proof; a phase 4 `spec/` split (§3, §4) | `proofs/refusals_test.py`, 6 passed (03:09); on the carrier, C7b's refusal at entry and C7c's record, exit 0 for exactly F-4's lines | the node meets C-B5.29 and C-B3.8 on the carrier (C7b, C7c); the base differs in n and, where an update reads the move's time, in a fact (four matrix rows, the known `spec/` gap); a phase 4 input |
| F-5, P-4's fusion | `readings.md` §4 | (b) a fusion the world model declares, run at each reading's index; G-F1 (ii), with text for C-P1.9 | a phase 4 build: a four-field declaration, about forty lines of base, three assembly refusals (§3) | `proofs/readings_test.py`, 6 passed (03:12): the stock fused, the depth not, a dropped sensor not read, the replay the same | proved on M4's application; `spec/` has no fusion form (the matrix's C-P1.9 row, cannot run); built at phase 4; text: §4 (3) |
| F-6, L-6's lost link | `refusals.md` §4 | as F-4, (b) | as F-4 (§3) | the same tests' two restart sequences: the blocks alone rebuild the head; a restart before any block keeps the refusal | proved on M3's application, and on the carrier since C7c: the record linked in the chain of no case and rebuilt by a replay, closing C7b's differs (the matrix's C-B3.8 row, now F-4's known gap alone) |
| F-7, L-7's block time | `time.md` §4 | (c) the proposer's clock item, with a wake; no contract text | about a hundred lines and a wake; a round's delay on every close; an empty block each round a batch is held (§3) | none of the page's own (research and design; T-1 to T-9 planned, §5). C5's reruns on the clock item's stand-in: `harbour.bound` 5 calls, 0 differ; the replay asks the oracle 0 times, results and app hash the same (`matrix-c5.md`) | stand-in; as it stands the matrix's C-B2.6 and C-B5.31 rows differ, and since C7 the handshake halts a replay whose answers differ |
| F-8, N-3's re-judgment | `fourth-form.md` §4 | (a) judged again in `FinalizeBlock`, in block order | a waiting set; the re-estimate recorded in the block; a receipt round trip per waiting move; a phase 4 build (§3, §4) | `proofs/fourth_test.py`, 6 passed (03:29); C4b's six `fourth_run.py` runs, every line the same on the node as in process | stand-in on M6's application; `spec/` builds no fourth form (G-N2, a phase 4 input); G-N1 is H15; text: §4 (4) |
| F-9, the stale test's position half | `worker.md` §3 | (a) the position half at the sending, the token half at the system of record (texts P-2, P-4) | none; the window is the game's, through the status guard (§3.2) | none run: WK-1 tests the position half at the sending, which is contract text awaiting him (P-2, P-4), so the harness does not build it; WK-1 to WK-5 are phase 4's proof plan (§7) | the fixed sequence never moves a position while a write is queued (`findings.md`, F-9); text: §4 (2) P-2 and P-4 |
| F-10, the key of a move with no identity | `worker.md` §4 | (a) the application maps the key to `spec/`'s now; (b) `spec/` keys by sequence index at phase 4; no text | a map per unsettled move; a `spec/` change at phase 4 (§4) | the run of 03:13 shows the receipts' keys (8, 10, 14) as sequence indices | the application maps it; no outcome differs (`findings.md`, F-10) |
| F-11, a lone receipt's block | `worker.md` §5 | (d) a lone receipt closes its own batch (text P-3); if he keeps the clause, (c) | contract text; (c) a few lines, the open batch in the app hash (§5.2) | (c): `proofs/worker_batch_test.py`, 6 passed (03:12); run of 03:13, 10 calls, 0 differ, no empty block while a receipt waits | U5b's application is (a), a block of its own; (c) proved on M2's application; text: §4 (2) P-3 |
| F-12, the block wait | `profile.md` §4 | (c) `timeout_commit` set per rig from its batch rule, 10 ms under the null; F-12's pick refined, not flipped; wording for PC1's second point, the ACE's default and no contract | one wait to set per rig; an empty block each round a batch is held (§4) | WP33-U6's runs at 1 s, 0 s and 10 ms; M1's held batch: 0.8 empty blocks a second at 1 s, 13.8 at 10 ms | the round trip runs at 1 s; 10 ms is the profile's provisional default (`findings.md`, F-12) |
| F-13, replay through the worker | `replay.md` §3, §4 | (g) the reading carried on the request's item, with (f); no text on today's reading of C-B5.34; shown with (e) as V13 | each resolution run twice; the block waits for its slowest sensor, under `timeout_propose` (§3) | M7f: `proofs/replay_g_test.py`, 5 passed; both games 0 differ, the replay's app hash the same (`cac11c3db7ef592c`, `589ecda587560cb5`), every replay read served from an attachment; (e) proved too (`proofs/replay_test.py`, 6 passed) | working: the closure's row moved from stand-in (`WP35-decisions.md`, 05:52); C8 replays the other four games on (g), with the cursor (C-B1.4) and the cannot say path (C-B1.10), each the same; WP33's worker as it stands still halts at layer 2 (the matrix's C-B5.16 rows); text only if he prefers (e): §4 (6) |
| F-14, a settled write's ledger entry | `entries.md` §3 | (c) raise, at the receipt's index, the events the move's final state adds; G-E1 (i), with a sentence for C-B5.2 (H16) | the queued move keeps what its events need until it settles (§3) | `proofs/entries_test.py`; the run of 04:44: 5 calls, 0 differ, the carried path's two entries through the worker, the ledger the same | proved on M7c's application; folded into C6's worker application by C7: the carried path's two entries through the worker (the matrix's C-B5.7 row passes); text: §4 (5) |
| F-15, CheckTx's refusal log | `entries.md` §4 | (b) codespace `intake`, the kind's code, and a JSON log of the check, kinds and names | two lines in WP33's `check_tx` (§5) | the same run: both refusals the same as the base's | built in WP33's `check_tx` by C7 (the matrix's C-B5.6 row passes) |
| L-4, the byte bound | `profile.md` §3 | the tag's defaults as physical values (21 MB a block, 1 MB an item); the block's bound never closes a batch; intake refuses an oversize call at entry with a record (text for C-B5.6, H9) | a round for each batch the block's bound cuts; a size check at intake; contract text (§3) | none: read from the tag's `types/params.go` and `config/config.go`; the fixed sequence's items are under 200 bytes | no change for the block; the item's bound awaits him; text: §4 (1) |
| L-5, the batch and the block interval | `profile.md` §4 | with F-12, (c) | as F-12 (§4) | as F-12 | answered in the packet's L-5 row (section 1) |

## 3. Gaps found in the pages and traded there (R-9; the standing rule of 02:22)

Twenty-six, each traded where it was found. C7e's tag domain, F-16 and F-17 were found and closed in the coverage units; the last three were found by C8e and C8g and traded in C8f, C8g and C8h. None awaits a unit of its own.

| Gap | Where | The pick | Note |
|---|---|---|---|
| G-T1, the arrival instant | `time.md` §1, §4 | arrivals read at entry and recorded in the clock item | with F-7 |
| G-T2, a repeat while pooled | `profile.md` §2 | the nonce, (c) | with F-2 |
| G-R1, CheckTx refused a case not held | `refusals.md` §7 | (i) now, (iii) at phase 4 | fixed by WP33-U7 (the matrix's C-B5.7 row passes) |
| G-R2, the credential in the stored transaction | `credentials.md` §3, §4 | (a) identification at entry, beside the node | `proofs/credentials_test.py`, 6 passed (03:13); H12 |
| G-C1, entry's tag key | `credentials.md` §7 | (i) an HMAC now; (ii) Ed25519 with a second validator | built: C7b's HMAC, the nonce (C7c), the instant (C7d), the item's kind (C7e) |
| G-C2, WP33's application keeps a credential | `credentials.md` §7 | refused at CheckTx through entry | closed by C7 and C7b: the matrix's C-B4.4 row passes |
| G-W1, a later call reads the position before the receipt | `worker.md` §2.3 | (i) the status guard and (ii) the held reply | P-1 carries (ii) |
| G-W2, a write done, its receipt lost, acted on again | `worker.md` §6 | (b) where the system of record offers a key, else (a) | a reading of C-B1.2 for him (section 5) |
| G-W3, an actuation silently missed | `worker.md` §6 | (c) the worker pulls from a cursor, with (b)'s setting on | |
| G-F1, a fused fact's provenance | `readings.md` §4 | (ii), with text for C-P1.9 | H10 |
| G-F2, a reading missing or stale | `readings.md` §4 | (iii) the combining decides | |
| G-F3, a sensor dropped | `readings.md` §4 | (ii) the custodian's binding item in the block | H11 |
| G-N1, the null's guarantee reaches no write | `fourth-form.md` §7 | (ii) *settle first* under either value, with text | H15, a flip of his 17:16 (4) |
| G-N2, `spec/` builds no batch's state | `fourth-form.md` §7 | (i) `spec/` builds it at phase 4 | a phase 4 input |
| G-E1, whose entry the settlement writes | `entries.md` §7 | (i), with a sentence for C-B5.2 | H16 |
| G-Y1, a reading older than the request | `replay.md` §4.2 | (i) with (ii) | (e)'s design |
| G-Y2, the app hash covers the system of record | `replay.md` §4.2 | left out of the hash, fixed forward in C7 (item 4) | built by C7 |
| The app hash covers neither an execute's answer nor the results | `matrix-c5.md` | (f): the answer in the block (M5) and the results in the app hash | the hash half built by C7 (item 4) |
| The listing does not reach the node | `matrix-c2.md`; `matrix-m7d.md` | (a) a query through `abci_query`, built by M7d | the matrix's M7d rows |
| `spec/`'s listing calls the measure's oracle | `matrix-m7d.md` | (a) a `spec/` change, no change of meaning | a phase 4 input |
| Entry's tag covered an item's value, not its kind | `matrix-c7e.md`, from an automated security review (`WP35-decisions.md`, 08:50) | the kind bound into the tag; a record's fields and types checked | closed in C7e |
| F-16, a stray receipt writes no log entry through the worker | `matrix-c8.md` | a harness defect: the game's ledger rule run on the unmatched receipt at its index | closed in C8b; the matrix's C-B5.34 row |
| F-17, the worker computes a write's values at time 0 | `matrix-c8.md` | (a) the actuation carries the values the engine computed (`WP35-decisions.md`, 11:22) | closed in C8b; the matrix's C-B1.15 row |
| The base's call into a game's code is unbounded (C8e, through O-21's loop) | `c8g-game-call-bound.md` | a deterministic step bound per call, set by the custodian, shortened by the game, exhaustion reading cannot be determined; the meter physical, with no default (`WP35-decisions.md`, 14:37 and 14:46) | text C-B5.38, section 4 (7); the meter, section 7's item 17 |
| A coupling's answer read in `FinalizeBlock`, where C-K7.5's timeout is a wall-clock verdict (C8g) | `c8h-coupling-answer.md` | A: the proposer calls each coupling in `PrepareProposal` under C-B2.6's bound and records the answer in the block; `FinalizeBlock` and every replay read the record | no change of meaning; C-B2.6's optional sentence not carried (WP39 default 9), section 4 (8); the build, section 7's item 18 |
| O-21, a stamp far below the index stalls `FinalizeBlock` (C8e; a client reaches it) | `work-packages/WP35-findings.md`, O-21 | (b) the game's update bounds its own span, a stamp outside 0 to n a code failure | built in the harness's copy by C8j (`WP35-decisions.md`, 14:55); the example's copy, section 7's item 19 |

## 4. Proposed contract text, for his review (R-15)

Quoted exactly from the pages; none is merged. Each item is **for his review (R-15)**.

**(1)** **C-B5.6, for L-4** (M1; `profile.md` §3; the packet's H9), added at the end of the clause:

> "A call whose encoded form exceeds the rig's declared item bound, a physical value of the engine's profile, is refused as a conformance finding at entry, naming the check (intake) and the kind, never the value."

**(2)** **C-B5.37, C-B5.14, C-B5.31 and C-B5.35's first test line, for F-3, F-9 and F-11** (M2; `worker.md` §8; the packet's A3 (b) and H13):

> - **P-1, C-B5.37 (F-3; the packet's A3 (b)).** In place of "A write resolves atomically in its call: the call is replied to once its request is resolved at its index, or, under C-B5.35's *settle first*, once its wait ends, with the decision and the move's state (C-B5.25); with nothing declared that is at once, and under a declared batch rule the call waits for its batch." read: "A write is replied to once its request is resolved at its index, or, under C-B5.35's *settle first*, once its wait ends, with the decision and the move's state (C-B5.25): applied or stale where its receipt came within that resolution, and otherwise queued, the move reaching applied or stale at its receipt's later index (C-B5.27), which its actor reads by reading the case. The rig may hold the reply until that receipt settles the move, within a bound the custodian provisions, and reply with the settled state, or queued at the bound. With nothing declared the resolution is at once, and under a declared batch rule the call waits for its batch." The test column's "Under the null, a write's result comes back in its own call" no longer stands; it reads: "Under the null, a write's call returns its decision and the move's state: applied or stale where its receipt came within the resolution, or where the rig held the reply until it came; otherwise queued, the move settling at its receipt's index."
>
> - **P-2, C-B5.14 (F-9).** In place of "is asked to still hold at actuation, and each write is conditional on the tokens of its consistency scope" read: "is asked to still hold at actuation: the position where the base sends the actuation, at the sending index, and each observation by the system of record, each write being conditional on the tokens of its consistency scope". After "one mismatch refuses the whole write (C-B1.6)." add: "A position that another move changes while a move on the case is queued is for the game to guard, through the status (C-B5.16)." In the test column, "Change the case's position in between by another applied action: stale" reads "between the check and the sending".
>
> - **P-3, C-B5.31 (F-11).** In place of "With nothing declared, each request closes the batch that holds it and every signal received before it." read: "With nothing declared, each request closes the batch that holds it and every signal received before it, and a receipt with no request after it closes the batch that holds it, as the cannot be determined entered at a job's bound does, so that its move settles at its own index without waiting on a later request." In the test column, "a receipt alone waits for the next request" reads "a receipt alone clears in its own batch", and "a receipt then a request make one batch of two" reads "a receipt with a request already pooled make one batch of two", which is all it held on the node. **Under a declared criterion too** (his, since it touches C-P4.8's batches): a count rule holds a write's lone receipt until the count fills, and under W-1 every write has one. So after the sentence above, add: "Under any declared criterion, a receipt received with no request pooled closes the batch that holds it in the same way." With requests pooled, the receipt joins their batch and settles first when it closes (C-B5.27), so no count is cut short. If he declines, (c) stands with no text, and under a count the receipt waits for the batch, as the write's call does (C-B5.37).
>
> - **P-4, C-B5.35's first test line (F-9 under the batch's state).** After "the second is found stale at actuation and writes nothing" add: "where the first changed a record the second read; where it changes only the case's position, which moves at the first's receipt, the second passes the position half at its sending, and a guard on the status (C-B5.16) refuses it." The clause's own text needs none: it actuates in sequence order under C-B5.14, which P-2 revises.

**(3)** **C-P1.9, for G-F1** (M4; `readings.md` §4; the packet's H10):

> **Proposed text, for his review (R-15); not merged.** C-P1.9, after "naming the variable, the sensors whose readings it reads and the fact it writes": "A fused fact carries the fusion as its source and, for each reading it read, the sensor, the procedure, the source instant and the index; a guard that reads it reads these with it."

**(4)** **C-P3.5, C-B5.35 and C-P4.13, for G-N1** (M6; `fourth-form.md` §7; the packet's H15, a flip of his 17:16 (4)):

> - C-P3.5: "*settle first*, whether its moves wait until no earlier move ~~of their batch~~ **on their case, of their batch or an earlier one,** is queued with a write sent … ; ~~the switches change nothing under the null~~ ***settle first* acts under either value, and *judge in order* under the batch's state only**".
>
> - C-B5.35: "~~The switches act under the batch's state only: under the null a move applied by a later receipt stays outside the claim whatever they say.~~ ***Settle first* acts under either value, waiting on every earlier move on the move's case still queued with a write sent, of its batch or an earlier one; *judge in order* acts under the batch's state only.**"
>
> - C-P4.13: "~~the switches change nothing under the null~~ ***settle first* acts under either value (C-B5.35)**".

**(5)** **C-B5.2, for G-E1** (M7c; `entries.md` §7; the packet's H16), a sentence added:

> The actor and roles bound for a call are kept as the record of its queued move, read by no check and no other call, until the move settles.

**(6)** **Only if he prefers (e) for F-13: C-B5.34, C-B5.35, C-B1.16 and C-B1.5** (M7b; `replay.md` §6; the packet's V13). Under the working default (g) no text is needed:

> - **C-B5.34.** In place of "Each request's observation still reads the sensors at its own index." read: "Each request's observation reads the readings held at its own index, each carried by a signal before it (C-B1.16); it asks no sensor, so that the sequence carries every reading."
>
> - **C-B5.35.** In place of "its observation reads the sensors at that index, after its batch's signals have cleared" read "its observation reads the readings held at that index, after its batch's signals have cleared (C-B5.34)"; in place of "each request's observation reads the sensors once, when those signals have cleared" read "each request's observation reads the readings held once those signals have cleared".
>
> - **C-B1.16.** After its first sentence add: "A resolution asks no sensor: every reading reaches the state of play as such a signal, reported by the sensor or by a reader the custodian binds beside the base."
>
> - **C-B1.5.** In place of "It enters the state of play beside the index of the resolution that read it" read "It enters the state of play beside the index of the signal that carried it". Its test lines stand.

**(7)** **C-B5.38, for the base's unbounded call into a game's code** (C8g; `c8g-game-call-bound.md`, The contract change, for him; `WP35-decisions.md`, 14:37 and 14:46). **Proposed; carried by WP39** (WP39-C4, not yet merged). In `adapter.md` after C-B5.37:

> **C-B5.38** *Machinery.* Each call the base makes into a game's own code (a move's update, the forecast, the observation update and a fusion (C-P1.9), a condition a guard names (C-P2.5), a metric's conditioning function (C-P3.1), and the potential where the game declares one (C-P3.8)) is bounded by a number of steps, counted by a meter the game's image fixes, so that the same call on the same inputs counts the same on every run, in every process and on every validator, and never by a clock. The custodian provisions the bound when the rig is built, and a game may declare a shorter one, never a longer one, refused at assembly as a conformance finding naming the bound. A call that reaches its bound ends there and reads as cannot be determined, with the bound as its reason: a guard on that condition refuses a MUST and warns on a SHOULD (C-P2.5); the facts a move's update writes are unknown in the posterior, as an empty update's are (C-P2.6); an observation update or a fusion that reaches it leaves the facts it writes unknown, the reading still held apart (C-B5.34); a forecast, a conditioning function or the potential that reaches it gives the estimate cannot be determined (C-B5.10). It is never a code failure, which stays a raised fault (C-B2.5). Work the count does not reach is stopped, if at all, by stopping the rig, never by a verdict. A call into an oracle or a coupling is bounded by C-B2.6, not here.

> With it, C-B5's Refusals name C-B5.38 beside C-B5.9 at the state check's first stage and beside C-B5.10 at the estimate, and their last sentence reads: "At assembly: a conformance finding naming the bound, for a game's bound on an oracle's call, an execute's job, a held request's wait or a call into its own code longer than the custodian's (C-B2.6, C-P4.11, C-B5.35, C-B5.38)."

Its Trace and its Test form are on the page. The meter is physical and has no default (section 7's item 17).

**(8)** **A C-B2.6 sentence, for C8h: not carried** (`c8h-coupling-answer.md`, The contract change). C8h's pick changes no meaning, and the optional clarification drafted there is not carried into the contracts (`work-packages/WP39-scope-of-work.md`, default 9; a no-text row in `work-packages/WP39-trace.md`). It read:

> in C-B2.6, "That bound applies where a call awaits an answer, an estimate's or a coupling's (C-K7.5), and not to an execute's taking of a job (C-B5.37)"; test form: "A coupling stub that answers after the bound, and one that never answers, under a guard: cannot be determined at the bound, the late answer discarded (C-K7.5)."

**(9)** **Otherwise, from C7 to C8k, none.** C8b's option (a) rides in the conditional write's value (`bindings.md`, Interface), and C-B1.15's text stands: no clause's meaning moved (`WP35-decisions.md`, 11:46 and 12:37; `matrix-c8b.md`). C7d names a game's shortening of entry's window as new text, shaped like C-P4.12's span, which would be his (R-15), and drafts none (`matrix-c7d.md`, notes). The tag (C7b, C7c, C7e) and the expiry chain (C7d to C7h) build what M7a's and M1's pages designed, and propose no text. C8c to C8k fix the harness, and C8j's span bound is the harness's copy of a game, not a contract (O-21).

## 5. Readings for his sight, with no text

Each is the page's reading of a clause as it stands; if he reads the clause otherwise, the point is his (R-15).

- **H7**, "at once" on the engine is the first block after the instant (`time.md` §4).
- **H8**, C-B3.8's "when the base records it" is the block that carries the refusal record, and its number r is bookkeeping (`refusals.md` §4).
- **H11**, a fused fact keeps its value after a sensor is dropped, until the variable's next reading (`readings.md` §4).
- **H12**, a call's actor and roles in its block are the call's own record (`credentials.md` §4).
- **H14**, C-B2.6's "its taking" is the move's resolution (`worker.md` §2.4).
- C-B1.2's identity sentence concerns a new write, not the same actuation delivered twice under its key (`worker.md` §6, §8).
- The nonces kept until their expiry, the answer to F-2's first revisit trigger, are added replicated state, the ACE's default; an echo passed over is no call (`profile.md` §2.5).
- C-B5.34's "at its own index" is read as made for that index, up to a round earlier, since C-B1.5 makes an index a position, not an instant; V13's pick turns on it (`replay.md` §6).
- Proposition 3 keeps its meaning by comparing facts read through n up to the same renumbering; narrowing its premise instead is the alternative shown to him (`refusals.md` §8; `WP35-decisions.md`, 04:48).

## 6. The default shown to him as two options (V13)

F-13, what a request's observation reads when a restart replays the blocks (the packet's V13; `replay.md` §8). (g), the reading made for the index in `PrepareProposal` and carried on the request's item, totals 4.30 and needs no text on the reading of "at its own index" as made for that index. (e), readings as their own signals, totals 4.25 and needs the text of section 4's last item. They are within noise: (e) leads in 44.0% of random weightings, (g) in 31.6%, and read strictly (g) needs text as well, when (e) leads, 4.25 to 4.15. (g) is the working default, proved by M7f; (e) is proved by M7b. No lean is given (`WP35-decisions.md`, 05:22).

## 7. The phase 4 inputs

**Nineteen, in one list;** this is the count WP35's records use. Each is phase 4's to build, fix or trade, and none is built here. The builds that section 2's picks leave to phase 4 are in that table and are not counted again.

*`spec/` lagging accepted contract text, four, each his, since a change to `spec/` is (the packet, section 4):*

1. **G-N2**: `spec/` builds no fourth form, no batch's state (C-P4.13) and no actuation with its waiting set and switches (C-B5.35) (`fourth-form.md` §4, §7).
2. **C-K4.3**: `spec/`'s `Action.rule` holds one rule where the contract allows several on one action (`WP35-decisions.md`, 04:23; `matrix-C4b.md`).
3. **M7d's listing gap**: `spec/`'s listing calls the measure's oracle for the assessment row, and for any rule-bound write whose values are not its parameters, against C-B5.3; the pick names the metric's evaluation as not evaluated (`matrix-m7d.md`; `WP35-decisions.md`, 04:41).
4. **F-4**: `spec/` gives a request refused at entry an index, where C-B5.29 gives none; the split of entry from resolution is also a precondition of the comparison for any game whose update reads the move's time (`refusals.md` §8; `WP35-decisions.md`, 05:45).

*Base defects, six, set out in section 8:* 5. `settle` on a queued assessment (O-9); 6. the emulated base on a silent stamp (O-17); 7. a positions-only move settled by an invented receipt; 8. the stale test on the position in test support only; 9. `settle`'s missing ledger entry at a receipt (F-14's `spec/` half); 10. `key_of` keying a move with no identity by n (F-10).

*The engine's, from the observations' trade, six* (`work-packages/WP35-findings.md`; its other two phase 4 picks, O-9 and O-17, are items 5 and 6):

11. **O-4**: intake checks a held record's tag before it tags it again.
12. **O-5**: an engine that reloads without a replay drops held records whose nonce its state holds.
13. **O-8**: `ProcessProposal` applies intake's form check to another proposer's block.
14. **O-10**: `ProcessProposal` recomputes the attachment's `changed` from the records' tokens and the committed cursor.
15. **O-13**: `ProcessProposal` checks each attached value against the world model's declared type. Items 13 to 15 are one design point for several validators.
16. **O-11**: the proposer's read budget is a time under `timeout_propose`, set with the adapters it binds.

*Found by the last coverage units, three:*

17. **C8g's meter** (`c8g-game-call-bound.md`, What phase 4 would build): C-B5.38's step bound needs a meter, which has no default and is phase 4's trade (`WP35-decisions.md`, 14:46). An adopted sandbox (F) leads, 4.25 to 4.05, and its binary needs his allowance (R-15); B's standard-library count re-enters only if it counts the same fresh and warm.
18. **C8h's build** (`c8h-coupling-answer.md`, What phase 4 would build): the proposer's record of each coupling's answer in `PrepareProposal`, the call off the application's thread under C-B2.6's bound, the block's budget under `timeout_propose`, `ProcessProposal`'s check, and its proof sequences.
19. **O-21's contract-example copy**: `tests/contract_examples/stock_gauging.py` bounds its own span, as the harness's copy does since C8j, which ends the matrix's one known difference (`WP35-findings.md`, O-21; `matrix-c8j.md`).

## 8. Base defects for phase 4

Faults in `spec/` met on the round trip, each a `spec/` fix at phase 4 that he sees (`WP35-decisions.md`, 12:38); none is built here. They are section 7's items 5 to 10, in this order.

1. **`settle` on a queued assessment** (O-9; C8, `WP35-decisions.md`, 11:20). `spec/`'s `settle` raises KeyError for a queued assessment: its receipt names the case of none, and it reads that case's position, which the held state never has. Every assessment through the worker is queued and meets it; C8's harness gives it a position of none for the call.
2. **The emulated base on a silent stamp** (O-17; C8b's D2, `matrix-c8b.md`; the ACE's row of 12:38, and its correction of 12:46, which withdraws 12:38's clause on expiry). Stock gauging's `tracked` guard does not cover `stamp`, which the harvest update reads, and the emulated base's actuator raises KeyError on a silent stamp. The engine carries the values as none and the move stays queued with its status unknown for the run, since C-B5.16 sets no timeout, so there is no base line to match.
3. **A positions-only move settled by an invented receipt** (WP28-G5b's finding 2: `notes/mission-3/design/proposals/bare-game-actuator.md` merged in gate pm15-22; `WP28-decisions.md`, 12:33). `actuation_state` settles it by a receipt taken from the disturbance's default disposition, though nothing was sent, against C-B1.14.
4. **The stale test on the position lives only in test support** (G5b's finding 1, the same page). C-B5.14's position half is in `tests/support/world.py` and two examples' copies, offered to no rig.
5. **`settle` writes no ledger entry at a receipt** (F-14's `spec/` half; `../reuse/roundtrip/findings.md`, F-14; `WP28-decisions.md`, 13:22 and 13:26), against C-B5.7. The engine's side was fixed by C7.
6. **`key_of` keys a move with no identity by n** (F-10; `findings.md`, F-10; `WP28-decisions.md`, 13:22 and 13:26), where C-B1.15 keys it by its sequence index; no outcome differs.

Items 3 and 4 come with G5b's pick (a) and its proposed text for his sight, merged in gate pm15-22 (13:33; `notes/mission-3/design/proposals/bare-game-actuator.md`). The observations picked as phase 4 inputs for the engine, not for `spec/`, are section 7's items 11 to 16.

## 9. Hand-overs to WP36 (R-9)

None; R-9's closed list is recorded in `work-packages/WP35-decisions.md`, Fri 01 Jan 2027, 16:58. By the default of `WP35-decisions.md`, 05:54, the draft was not "S begins" for R-9: the list of gaps closes when S formally begins, after the coverage gate, so C8's two gaps, F-16 and F-17, were mitigated in WP35, in C8b, and the three found by C8e and C8g (section 3's last rows) were traded in C8f, C8g and C8h, O-21's pick built in C8j. WP36-E1's draft carries items that follow WP35's working defaults (`WP35-decisions.md`, 05:18 and 05:29); they are constraints, not gaps handed over.

## 10. Still to come

Nothing from the units. The coverage gate merged at 16:29 (gate pm15-24, `WP35-decisions.md`), and every observation from O-2 to O-29 has its pick in `work-packages/WP35-findings.md`, each fix built in a named unit. The acceptance review (`work-packages/WP35-review.md`) recommends acceptance with fixes, which S3 makes; its delta review and the ACE's acceptance follow.
