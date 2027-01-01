# The mitigations: the summary for his review (WP35, D-6)

The summary of WP35's coverage and of the mitigation for each named gap (`work-packages/WP35-scope-of-work.md`, D-6, G4; R-5, R-7 to R-9). A documents-only draft of unit S (`work-packages/briefs/wp35-s-brief.txt`; `WP35-decisions.md`, Fri 01 Jan 2027, 05:54), written on Fri 01 Jan 2027 from 06:01 (`TZ=America/New_York date`). Each line cites its source; the evidence is in the pages and the matrix's fragments. No contract is edited (R-8). The trace is `work-packages/WP35-S-trace.md`.

## 1. The matrix's totals

From `../reuse/roundtrip/coverage/matrix.md`, which joins the nine merged fragments: **90 rows over 77 clauses: 60 pass, 11 differ, 15 cannot run, 4 stand-in.**

- **Differ:** F-4 in four rows (with F-6 in one), F-7 in two (both pass on the clock item's stand-in), F-13, F-14 and F-15 in one each, G-C2 in one, and the known `spec/` gap in one (C-B5.3, M7d's listing gap).
- **Cannot run:** 6 refused at assembly, 1 a property no outcome shows, 5 on what `spec/` does not build, 3 on what the harness has no step for.
- **Stand-in:** the fourth form and the batch's state, on M6's application (C-P3.5, C-K4.7, C-B5.35, C-P4.13).
- **R-2:** one hole, the actuator worker on the dock gate, the review desk, route choice and stock gauging, which C8 runs. **R-3:** 77 of 77 clause ids exist in the contracts.
- C7, C7b and C8 add their rows when they merge (the matrix's last section).

## 2. The named gaps, one line each (R-5)

Seventeen: F-1 to F-15 (`../reuse/roundtrip/findings.md`) and the packet's L-4 and L-5 (`../../design/whole-design-review.md`, section 1); L-6, L-7 and N-3 are F-6, F-7 and F-8. A section sign names the page's section.

| Gap | Page | The pick | Cost | Proof, and its result | On the engine |
|---|---|---|---|---|---|
| F-1, no recent binaries | `profile.md` §1 | (a) hold v0.38.17 for the round trip; for phase 4, (c) the project's image pinned by digest where byoo ships its image, else (b) a source build; either is a new binary, his, asked at A1 | a new binary (his) and one build stage, or a Go toolchain; (a) falls behind the supported line's patches, ten now, and the gap widens each release (§1) | none: the options are costed, none fetched or tried (the scope's default 6) | the round trip runs v0.38.17 (`findings.md`, F-1) |
| F-2, the transaction cache, with G-T2 | `profile.md` §2 | (c) the cache off, and a fresh nonce on every submission at intake; the 02:05 call amended, not flipped (`WP35-decisions.md`, 02:49) | about 30 bytes a transaction; intake adds the nonce (§2.3) | `proofs/duplicates.py`, tests 6 passed; run of 02:45: without the nonce two identity-less calls were one move, with it two (n 1, n 2); a retry under a new nonce got the first move's state | proved on M1's application over WP33's node; C5's evidence agrees (`matrix-c5.md`) |
| F-3, W-1's late resolution | `worker.md` §2 | (c), the packet's A3 (b): the reply carries queued and the move settles at its receipt's index, the rig optionally holding the reply (text P-1); G-W1 by the status guard and the held reply | contract text; a bound to provision, the held reply waiting two blocks (§2.2) | WP33-U5b's worker, ten calls of ten the same (`findings.md`, F-3); C6's worker on the tender and the fishery, every settled line the base's (the matrix, C-B5.25) | working through the worker on two games; the other four are C8's; P-1 awaits him (H13, A3); text: §4 (2) P-1 |
| F-4, a refusal at entry | `refusals.md` §4, §8 | (b) a refusal record, written to the rig's file before the reply, carried by the next block and linked there with no index; at phase 4 `spec/` splits entry from resolution | a block for each refusal when nothing else is pooled; 144 lines in the proof; a phase 4 `spec/` split (§3, §4) | `proofs/refusals_test.py`, 6 passed (03:09) | the node meets C-B5.29; the base differs in n and, where an update reads the move's time, in a fact (four matrix rows); a phase 4 input; C7b's refusal at entry is to come |
| F-5, P-4's fusion | `readings.md` §4 | (b) a fusion the world model declares, run at each reading's index; G-F1 (ii), with text for C-P1.9 | a phase 4 build: a four-field declaration, about forty lines of base, three assembly refusals (§3) | `proofs/readings_test.py`, 6 passed (03:12): the stock fused, the depth not, a dropped sensor not read, the replay the same | proved on M4's application; `spec/` has no fusion form (the matrix's C-P1.9 row, cannot run); built at phase 4; text: §4 (3) |
| F-6, L-6's lost link | `refusals.md` §4 | as F-4, (b) | as F-4 (§3) | the same tests' two restart sequences: the blocks alone rebuild the head; a restart before any block keeps the refusal | proved on M3's application; on WP33's the matrix's C-B3.8 row differs (F-4, F-6) |
| F-7, L-7's block time | `time.md` §4 | (c) the proposer's clock item, with a wake; no contract text | about a hundred lines and a wake; a round's delay on every close; an empty block each round a batch is held (§3) | none of the page's own (research and design; T-1 to T-9 planned, §5). C5's reruns on the clock item's stand-in: `harbour.bound` 5 calls, 0 differ; the replay asks the oracle 0 times, results and app hash the same (`matrix-c5.md`) | stand-in; as it stands the matrix's C-B2.6 and C-B5.31 rows differ |
| F-8, N-3's re-judgment | `fourth-form.md` §4 | (a) judged again in `FinalizeBlock`, in block order | a waiting set; the re-estimate recorded in the block; a receipt round trip per waiting move; a phase 4 build (§3, §4) | `proofs/fourth_test.py`, 6 passed (03:29); C4b's six `fourth_run.py` runs, every line the same on the node as in process | stand-in on M6's application; `spec/` builds no fourth form (G-N2, a phase 4 input); G-N1 is H15; text: §4 (4) |
| F-9, the stale test's position half | `worker.md` §3 | (a) the position half at the sending, the token half at the system of record (texts P-2, P-4) | none; the window is the game's, through the status guard (§3.2) | none run: WK-1 is in the plan for C6 (§7), not among C6's runs | the fixed sequence never moves a position while a write is queued (`findings.md`, F-9); text: §4 (2) P-2 and P-4 |
| F-10, the key of a move with no identity | `worker.md` §4 | (a) the application maps the key to `spec/`'s now; (b) `spec/` keys by sequence index at phase 4; no text | a map per unsettled move; a `spec/` change at phase 4 (§4) | the run of 03:13 shows the receipts' keys (8, 10, 14) as sequence indices | the application maps it; no outcome differs (`findings.md`, F-10) |
| F-11, a lone receipt's block | `worker.md` §5 | (d) a lone receipt closes its own batch (text P-3); if he keeps the clause, (c) | contract text; (c) a few lines, the open batch in the app hash (§5.2) | (c): `proofs/worker_batch_test.py`, 6 passed (03:12); run of 03:13, 10 calls, 0 differ, no empty block while a receipt waits | U5b's application is (a), a block of its own; (c) proved on M2's application; text: §4 (2) P-3 |
| F-12, the block wait | `profile.md` §4 | (c) `timeout_commit` set per rig from its batch rule, 10 ms under the null; F-12's pick refined, not flipped; wording for PC1's second point, the ACE's default and no contract | one wait to set per rig; an empty block each round a batch is held (§4) | WP33-U6's runs at 1 s, 0 s and 10 ms; M1's held batch: 0.8 empty blocks a second at 1 s, 13.8 at 10 ms | the round trip runs at 1 s; 10 ms is the profile's provisional default (`findings.md`, F-12) |
| F-13, replay through the worker | `replay.md` §3, §4 | (g) the reading carried on the request's item, with (f); no text on today's reading of C-B5.34; shown with (e) as V13 | each resolution run twice; the block waits for its slowest sensor, under `timeout_propose` (§3) | M7f: `proofs/replay_g_test.py`, 5 passed; both games 0 differ, the replay's app hash the same (`cac11c3db7ef592c`, `589ecda587560cb5`), every replay read served from an attachment; (e) proved too (`proofs/replay_test.py`, 6 passed) | working: the closure's row moved from stand-in (`WP35-decisions.md`, 05:52); the cursor's unread part and the cannot say path are C8's; text only if he prefers (e): §4 (6) |
| F-14, a settled write's ledger entry | `entries.md` §3 | (c) raise, at the receipt's index, the events the move's final state adds; G-E1 (i), with a sentence for C-B5.2 (H16) | the queued move keeps what its events need until it settles (§3) | `proofs/entries_test.py`; the run of 04:44: 5 calls, 0 differ, the carried path's two entries through the worker, the ledger the same | proved on M7c's application; folded into C6's worker application by C7, to come; text: §4 (5) |
| F-15, CheckTx's refusal log | `entries.md` §4 | (b) codespace `intake`, the kind's code, and a JSON log of the check, kinds and names | two lines in WP33's `check_tx` (§5) | the same run: both refusals the same as the base's | WP33's `check_tx` gains it in C7, to come |
| L-4, the byte bound | `profile.md` §3 | the tag's defaults as physical values (21 MB a block, 1 MB an item); the block's bound never closes a batch; intake refuses an oversize call at entry with a record (text for C-B5.6, H9) | a round for each batch the block's bound cuts; a size check at intake; contract text (§3) | none: read from the tag's `types/params.go` and `config/config.go`; the fixed sequence's items are under 200 bytes | no change for the block; the item's bound awaits him; text: §4 (1) |
| L-5, the batch and the block interval | `profile.md` §4 | with F-12, (c) | as F-12 (§4) | as F-12 | answered in the packet's L-5 row (section 1) |

## 3. Gaps found in the pages and traded there (R-9; the standing rule of 02:22)

Twenty, each traded where it was found. None awaits a unit of its own.

| Gap | Where | The pick | Note |
|---|---|---|---|
| G-T1, the arrival instant | `time.md` §1, §4 | arrivals read at entry and recorded in the clock item | with F-7 |
| G-T2, a repeat while pooled | `profile.md` §2 | the nonce, (c) | with F-2 |
| G-R1, CheckTx refused a case not held | `refusals.md` §7 | (i) now, (iii) at phase 4 | fixed by WP33-U7 (the matrix's C-B5.7 row passes) |
| G-R2, the credential in the stored transaction | `credentials.md` §3, §4 | (a) identification at entry, beside the node | `proofs/credentials_test.py`, 6 passed (03:13); H12 |
| G-C1, entry's tag key | `credentials.md` §7 | (i) an HMAC now; (ii) Ed25519 with a second validator | C7b's MAC is to come (`briefs/wp35-c7b-brief.txt`) |
| G-C2, WP33's application keeps a credential | `credentials.md` §7 | refused at CheckTx through entry | the matrix's C-B4.4 row differs |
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
| G-Y2, the app hash covers the system of record | `replay.md` §4.2 | left out of the hash, fixed forward in C7 (item 4) | to come |
| The app hash covers neither an execute's answer nor the results | `matrix-c5.md` | (f): the answer in the block (M5) and the results in the app hash | the hash half in C7 (item 4) |
| The listing does not reach the node | `matrix-c2.md`; `matrix-m7d.md` | (a) a query through `abci_query`, built by M7d | the matrix's M7d rows |
| `spec/`'s listing calls the measure's oracle | `matrix-m7d.md` | (a) a `spec/` change, no change of meaning | a phase 4 input |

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

Four, each `spec/` lagging accepted contract text, so each is his, since a change to `spec/` is (the packet, section 4):

1. **G-N2**: `spec/` builds no fourth form, no batch's state (C-P4.13) and no actuation with its waiting set and switches (C-B5.35) (`fourth-form.md` §4, §7).
2. **C-K4.3**: `spec/`'s `Action.rule` holds one rule where the contract allows several on one action (`WP35-decisions.md`, 04:23; `matrix-C4b.md`).
3. **M7d's listing gap**: `spec/`'s listing calls the measure's oracle for the assessment row, and for any rule-bound write whose values are not its parameters, against C-B5.3; the pick names the metric's evaluation as not evaluated (`matrix-m7d.md`; `WP35-decisions.md`, 04:41).
4. **F-4**: `spec/` gives a request refused at entry an index, where C-B5.29 gives none; the split of entry from resolution is also a precondition of the comparison for any game whose update reads the move's time (`refusals.md` §8; `WP35-decisions.md`, 05:45).

## 8. Hand-overs to WP36 (R-9)

None yet. By the default of `WP35-decisions.md`, 05:54, this draft is not "S begins" for R-9: the list of gaps closes when S formally begins, after the coverage gate, so a gap C7b or C8 finds is still mitigated in WP35's M7. WP36-E1's draft carries items that follow WP35's working defaults (`WP35-decisions.md`, 05:18 and 05:29); they are constraints, not gaps handed over.

## 9. Still to come

C7, C7b and C8's rows fill the matrix's last section when they merge. The lines above marked "to come" (F-4, F-14, F-15, G-C1, G-Y2, the app hash's half, and the worker and replay on the other four games) are updated then, with the totals.
