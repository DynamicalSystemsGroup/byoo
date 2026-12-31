# The sequencing engine: its functional design

| | |
|---|---|
| **Status** | WP30's D-3, functional section (`work-packages/WP30-scope-of-work.md`; R-3, R-4, G3). Drafted on Thu 31 Dec 2026 at 09:35 for the logical unit, which writes the contract text, and for the chief engineer's review of both together. Nothing here is contract text |
| **Inputs** | His direction (`notes/inputs/sequencing-engine.md`), cited by time through `work-packages/WP28-decisions.md`, 31 Dec 2026: 07:57, 08:04, 08:09, 08:17, 08:18, 08:28, 08:32. The research record, `notes/mission-3/research/sequencing/README.md` ("the research"), with its spike and `study-6-4.md`; the ACE's call on 6.4 (`work-packages/WP30-decisions.md`, 09:19) |
| **Level** | Functional: what the engine does, in the glossary's words (`docs/vocabulary/glossary.md`), with *signal* and *verdict* as ruled at 08:28 and as WP31's text gives them. No module, interface, store, clock or library |
| **Trace** | `work-packages/WP30-U3-trace.md`: each folded question of request 6 to the functions that answer it |

## 1. What this file is

The engine turns the moves and the signals (readings and receipts) that reach a game's base at their own times into one canonical sequence, and resolves the moves in it. This file gives its functions, E-1 to E-12, each with what it takes, what it gives and which part or slot supplies its rule, and tags each *machinery* (the base's, the same for every game) or *rule* (declared by the game), with the research row it rests on (R-3). A research row is cited by the first words of its mechanism in the research's section 3.

It continues `notes/mission-2/functional/spec.md` ("spec") after section 4.9, and changes none of it. It is a file of the design record and not a subsection of spec, for two reasons. Spec is WP14c's accepted record, with a pinned status line and its symbols held to the functional glossary, and the engine needs words that glossary lacks (section 10). And he reviews the engine as one piece with its contract text and request 8. If he wants it in spec, it moves there whole as section 4.11.

## 2. The engine in one figure

```mermaid
flowchart LR
  call["a move or the assessment"] --> entry["E-2 entry checks"]
  signal["a signal: reading, receipt"] --> entry
  entry -- "refused" --> now["a reply at once, no index"]
  entry --> pool["E-3 the pool"]
  pool --> close["E-4 a batch closes"]
  close --> order["E-5 signals, then requests"]
  order --> fix["E-6 sequence indices"]
  fix --> clear["E-7 clear each signal"]
  clear --> resolve["E-8 to E-10 resolve each request"]
  resolve --> record["E-11 record"]
  resolve --> reply["E-12 reply"]
  query["a query"] --> read["E-12 reads the last fixed state"]
```

## 3. The functions

**E-1. Receive.** Every move's call and every signal reaches the base in the order it arrives. That order is spec 5.1's chance node, the arrival order, now taken over every item and not only over players' moves. Each item gets two instants: its arrival, on the base's clock, and the instant its source gives. The source's instant is the time a sensor took a reading, an actuator's time on its receipt, an oracle's time on an execute's answer, or a player's time on its request; a request or answer with no time of its own takes its arrival.
- *Takes:* a call that is a move, the assessment included (spec 4.6), with its credential; or a signal: a reading a sensor reports, a receipt, or an execute's answer (E-7). A query is E-12's, and an estimate's answer is no item: it is E-8's.
- *Gives:* an item with its two instants. *Rule from:* none. *Tag:* machinery. *Rests on:* "Two instants on every item" (spike need 1).

**E-2. Check at entry.** A request is checked at entry against what does not depend on the state of play. These are intake's form (a declared action, plain values: C-B5.6 except whether the case is held, which E-8 reads) and identification, with role assignment (C-B4, C-P5). The authority's identification is the one signal taken here and never sequenced. The credential is dropped at entry and never waits (C-B4.4): the request waits with its actor and roles. A request refused at entry is replied to at once. It takes no sequence index, changes no state but the head of the chain of no case (C-B3.8) and spends no identity. It still raises its refusal event, with its two instants, no sequence index, and no actor where identification failed, persisted as the ledger rules say (spec 2.4; C-P4.2). A repeat of a request still waiting, with the same actor, case and identity, is joined to it, and both calls receive its one result. This departs from D1, which refuses a repeat in flight: C-B5.26 gives a repeat the first move's result, so the second call is joined, not refused. A signal is checked for a bound source, taken as a label as a reading's source is (C-B1), and for a well-formed key where it settles something: a receipt or an execute's answer names a move. A signal that fails is refused as a conformance finding and recorded where the ledger slot says. Players are permissioned, not trustless (C-B4; 08:09), and this is where.
- *Takes:* an item from E-1. *Gives:* the item, waiting (E-3) with its actor and roles; or a refusal, replied at once: credential not verified, authority unreachable, or a conformance finding.
- *Rule from:* the authority's verdict (C-B4) and the roles slot's mapping (C-P5); nothing from the ledger slot. *Tag:* machinery.
- *Rests on:* "A filter on entry to the pool, rechecked after each batch" (C1, C3, S1); "Refusing a repeat in flight, naming the accepted one" (D1).

**E-3. Wait.** Items that pass entry wait in the pool, in arrival order, until a batch takes them. A waiting request has no decision: it has not reached the decision, where C-B5.25's decision machine starts, and it has no move. A request waits past the batch that would take it only by a rule: under per-actor order (E-5), it waits for its actor's earlier requests by their counter. The pool is working state beside the positions and the queue of C-B5.16, and it is not the queue, which holds admitted moves waiting for a receipt. Nothing in the pool is in the sequence yet, so a restart that loses the pool loses no fixed event; a call left with no reply may be sent again under its identity, safely (C-B5.26), and a pooled receipt the restart loses leaves its move queued, with status unknown (C-B5.16).
- *Takes:* items from E-2. *Gives:* the waiting items to E-4.
- *Rule from:* the ledger slot, for per-actor order. *Tag:* machinery (the holding); rule (waiting for an actor's earlier requests).
- *Rests on:* "Holding received requests until a batch takes them in" (M3, M12, M14; spike); "Per-actor sequence order" (E1, S2, S3; spike need 9). A request held for its actor's earlier ones waits at most the bound the custodian provisions, or a shorter one the ledger slot declares, and is then refused as cannot be determined (his ruling of 12:58 on 8.3, as the ACE read it; C-P4.11, C-B5.30).

**E-4. Close a batch.** A batch is the set of waiting items fixed in the sequence together. The ledger slot declares when one closes: after a count of items, after a time on the base's clock since the batch's first item (F3's time criterion), or at a boundary of source time once the base's clock has passed it by a declared grace. These criteria are the machinery's interface for closing; the game declares their values (section 7). Bounds by bytes or gas (F3, C1, S1, E2) are left out as physical, phase 4's. The machinery closes a batch when its criterion is met, on its own clock when the criterion is met by time alone and nothing arrives. Where batches close by source time, an item whose source instant falls in a batch already closed is late. The ledger slot then declares what a late item meets: refused at entry as a conformance finding naming the ledger slot's rule, with no sequence index, or taken into the open batch. A receipt or an execute's answer is never refused as late: it joins the open batch, since a refused receipt would leave its move queued for ever (C-B5.16, C-B5.27). With nothing declared, each request closes the batch that holds it and every signal received before it (section 6).
- *Takes:* the pool, the clock, the declaration. *Gives:* a closed batch.
- *Rule from:* the ledger slot (C-P4). *Tag:* rule (the criterion; what a late item meets), applied by machinery (closing, the clock, finding an item late).
- *Rests on:* "When a batch closes" (F3, F4; B6, B9; M9, M12, M14, M15; spike need 6); "Closing the last batch when nothing arrives" (spike need 8); "What a late item meets" (spike need 7).

**E-5. Order a batch.** In a closed batch every signal comes before every request, whatever the declaration: observations clear before moves (08:04, 08:18). The ledger slot declares the order inside each of the two parts as a precedence over a closed list of fields. The list is the machinery's interface, all that the ledger slot can see of an item, so that no rule reads content, a move's identity, or its actor beyond the counter. Its fields are a signal's kind (reading or receipt), with a priority over both where kind is used; the source instant; the arrival instant; and, for requests, the actor's counter, which orders one actor's requests and no actor against another. The caller gives the counter with its request, as a sender gives its sequence number (S3, E1); it is the machinery's interface. Of the fields production systems order by, arrival, a declared priority (C1's lanes, here among signal kinds) and a per-sender sequence (S3, E1, here the counter) are on the list. A fee or priority fee (E6) is left out because permissioned players buy no place (section 8). The sender is left out beyond its own counter (spec 2.5; C-P4.5). A proposer's reordering by content (C1) and execution that depends on position (M13) are left out because the ordering reads no payload. Arrival breaks every tie the precedence leaves, so the order is total. The ordering reads neither the state of play nor a role. A declaration naming a field outside the list, or ordering by kind with no priority over every signal kind, is refused at assembly as a conformance finding naming the ledger slot. With nothing declared, both parts are in arrival order.
- *Takes:* a closed batch and the declaration. *Gives:* the batch in one total order.
- *Rule from:* the ledger slot (C-P4). *Tag:* machinery (signals first; the closed list and its check; arrival as the last tie-break; reading no content); rule (the precedence; the priority among signal kinds; per-actor order).
- *Rests on:* "Observations clearing before moves" (spike need 5; M5, M12; B14; C1, C2); "A closed list of fields a declaration may order by" (spike need 2; B16); "The order within a batch" (C1, C2, S3; M1, M6, M7, M12, M13; spike need 3); "A priority among signal kinds, or lanes" (C1; spike need 4); "An orderer that does not read content" (F2, F4, D3); "Ties, rationing, and priority across batches" (M12), a declared tie rule entering as a field of the precedence.

**E-6. Fix the sequence.** Each item of an ordered batch gets the next sequence index, with its batch's number and its place in the batch. Indices only grow, and a fixed index is never undone, moved or given again. The sequence holds every item a batch takes, across every case and none: each request, whatever its decision, and each signal. The resolution index $n$ keeps counting the moves and assessments resolved (spec 4). At the same step the engine writes each entry's predecessor's hash from a head it keeps per case and one for the events with no case (8.1 (b), his ruling of 15:47, as the ACE read it; C-B3.8, C-B5.33); a move C-B5.35's *wait* holds writes its entries when its wait ends (C-B3.8).
- *Takes:* an ordered batch. *Gives:* each item fixed at its index, its entries linked. *Rule from:* none. *Tag:* machinery.
- *Rests on:* "One canonical order of everything sequenced, with each event fixed at a position" (F2, F4, D3, C2; spike need 11).

**E-7. Clear a signal.** At its index each signal is taken in against the state the previous index left. A receipt settles the queued move it names, by the move's key (E-10), as C-B5.27, C-B5.15 and C-B5.25 say. A receipt for a move already applied or stale changes nothing, and one naming no move changes nothing and is recorded. A reading is taken in as an observation through the world model's observation update (C-P1.9, C-B1), and the fact keeps the reading's source instant beside its value, so that an older reading taking a newer one's place can be told. A variable may have several sensors: each sensor's reading is held apart, taking the place only of its own sensor's earlier one, and readings are fused into one fact only by a fusion the world model declares (his ruling of 12:58 on 8.2, as the ACE read it; C-P1.9, C-B5.34). The two ways a reading arrives meet in the state of play: a reading a sensor reports clears at its own index, before the batch's requests, and each request's observation (E-8; spec 4.1, stage 3) still reads the sensors at its own index, with the tokens the stale test checks. An estimate's answer is not pooled: it is taken in the resolution that asks. An execute's answer is a signal, by his ruling of 15:47 on Q2 (b), which reopens its being not pooled and replaces the ACE's call of 15:14: at its index it is held in the working state under the actor, case and identity of the move it answers, for the identity's span, and that actor alone reads it, by reading the case under the identity; an answer to a move with no identity is recorded and held for no one (C-B5.5, C-B5.34, C-B5.36).
- *Takes:* a signal at its index and the state. *Gives:* the settled move, or the observation.
- *Rule from:* the world model (its observation update, C-P1). *Tag:* machinery.
- *Rests on:* "A receipt matched to its queued move by key" (spike need 13); "Carrying each reading's source and time, and a fact keeping its source instant" (M3, M5; spike need 12).

**E-8. Resolve a request.** At its index each request is resolved as today. The resolution runs whether the case is held (the rest of intake), observation, the role check and the state check, the estimate, the decision, actuation and the record (spec 4.1, stages 3 to 8). Its observation reads the sensors at that index, after the batch's signals have cleared. One request is resolved at each index. The ledger slot declares what its checks read: the state the previous index left (null; today's), or the state the batch's signals left, for every request of the batch. Under the second, each request's observation reads the sensors once, when the batch's signals have cleared. Under the second, each admitted move is actuated in sequence order under the stale test, as spec 4.9's interleaving with $n'$ the batch's opening; for single writes Proposition 3 gives the serial run of the actuated moves; a move the stale test catches actuates nothing (spec 4.9; C-B5.25). There a move that fourth-form improvement rules bind is judged again at actuation against the state the batch's earlier moves left, and is stale if it no longer meets each bound, so the bounds compose along the batch's moves with a write so judged and settled in that resolution, with no other applied move changing the potential between them, as they do under the null (8.6, as the ACE read his ruling of 14:46; C-B5.35). Each fourth-form rule's two switches, *wait* and *judge again*, widen this as C-B5.35 says (his ruling of 15:47 on Q3). Under the null, play stays a sequence of unilateral moves (spec 6.2), as the convergence results assume, one deviator or one declared group per move (M6, M7). Where several guards bear on the request, the refusal carries the kinds found as the game declares they combine, and every kind found where it declares nothing (6.2; the 07:57 ruling, kept).
- *Takes:* a request at its index and the state. *Gives:* the decision, and for an admitted move its move and actuation (E-10).
- *Rule from:* the rules slot (admissibility, C-P2, with C-P2.5 as WP31 gives it), the roles slot through C-K1, the metrics through C-K4, the coupling slot (C-K7); the ledger slot only for what the checks read. *Tag:* machinery (one request at each index; the stale test); rule (what the checks read), serial by default; the combination of refusal kinds is a rule of the rules slot.
- *Rests on:* "Checks after ordering, in order, with refused entries kept and marked" (F4, C1, D3); "A version or lock check that makes a request stale" (F4, D3; C-B1.2, C-B5.14); "Whether a move is admissible" (spike need 14); "The order within a batch", whose note sets cadCAD's snapshot (B6) against serial verdicts (spike need 3; M6, M7).

**E-9. Keep identities.** The base remembers each spent identity under the actor that spent it, the case and the identity (6.3's input, 07:57). A request with an identity its own actor has spent on its case is a repeat: it actuates nothing and returns the first move's state (C-B5.26). The same identity from another actor is a new move, decided on its merits, and may be refused because the first has resolved. An admitted decision spends the identity; a refused one spends none, though it keeps its sequence index. Under per-actor order a request's counter is used when it is sequenced, whatever its decision: the counter orders requests, not results. The ledger slot declares how long a spent identity is remembered and what a repeat after that meets: a new move, or refused as cannot be determined. With nothing declared, an identity is remembered while its case is held, as today.
- *Takes:* a request with an identity, and the spent identities. *Gives:* a repeat's reply, or the request on to E-8; the identity spent on admission.
- *Rule from:* the ledger slot (the span and its sequel; per-actor order). *Tag:* machinery (the key, the repeat, spending, the counter's use); rule (the span and what follows it; per-actor order).
- *Rests on:* "An identity scoped by its submitter or actor" (F4, L2, D1, E4; B2; spike need 10); "An identity's span, with pruning" (S4, D1); "Per-actor sequence order" (E1, S2, S3).

**E-10. Actuate.** An admitted move with a write is actuated as today (C-B5.14, C-B1). The actuation carries the player it serves (its actor), what was asked, the request's two instants, and the key a later receipt names it by. The key is the move's identity, under its actor and case, where it has one, and otherwise its sequence index, which takes the place of the sending resolution's index. The base sets no timeout on a receipt (C-B5.16).
- *Takes:* an admitted move with a write. *Gives:* the actuation; the move queued until its receipt clears (E-7).
- *Rule from:* none; the actuator is the binding's (C-B1). *Tag:* machinery.
- *Rests on:* "A receipt matched to its queued move by key" (spike need 13); "Recording who made each move, the state it was taken against, and each record's index" (M1, M4, M6; B6); the glossary's *actuation*.

**E-11. Record.** Each index raises its events as today (spec 2.4, 4.5), a cleared signal's included, and the ledger rules decide what persists (C-P4, C-K5, C-K6). Each event of a sequenced item carries its sequence index, its batch and its item's two instants, and a move C-B5.35's *wait* holds writes its entries when its wait ends (C-B3.8); a refusal at entry's event carries its two instants and no sequence index or batch (E-2). An event of a refusal at entry carries the last resolution's $n$, unchanged: it takes no index of its own (C-B5.29), and the chain's own position orders entries (C-B3.8). An entry that carries them is a new schema version, and item (b) names that version's covered fields and their order as it names version 1's, today's eight (6.4; the ACE's call (b)). Version 1 holds the index $n$ where C-B3's table says a time; the new version's list names both, and says how a covered extension, such as the custodian's time, joins a version's list (the study's finding 2). An entry joins its case's chain where the rig holds the case once the item resolves, and otherwise the one chain of events with no case, and the engine writes its predecessor (E-6); an entry with no index is linked when it is recorded, in the chain of no case (C-B3.8, for his sight).
- *Takes:* the events of each index. *Gives:* the entries handed to the pipeline (C-B3).
- *Rule from:* the ledger slot (what persists, C-P4, C-K5, C-K6). *Tag:* machinery (what each event carries; the version's list); rule (what persists).
- *Rests on:* "Recording who made each move, the state it was taken against, and each record's index" (M1, M4, M6; B6); "A type tag inside the hashed or signed bytes" (E5); `study-6-4.md`.

**E-12. Reply to a query and to a move.** A query (reading the declarations, the listing, a case or a rig's state: C-B5's operations) never waits and takes no index. It reads the state the last fixed index left, and nothing in the pool; the listing is a lookup that runs no estimate and calls no oracle (Q1, his ruling of 15:47, as the ACE read it; C-B5.3, C-B5.22). A move's call receives its result once its request is resolved; with nothing declared, that is at once, as today. The reply follows the action's kind: a write resolves atomically in its call, which under a declared batch rule waits for its batch, and under a fourth-form rule's *wait* until its wait ends (C-B5.35); an execute is replied to with its decision and without the oracle's answer, its call awaiting only the oracle's taking of the job, so its reply carries no answer and no cannot be determined; the answer enters later as a signal (E-7), which the move's actor reads through the move's identity, and an execute with no identity has no readable answer (8.4, with his choice of 15:00; his ruling of 15:47 on Q2 (b), replacing the ACE's calls of 15:14, 15:20 and 15:27; C-B5.37). Receipts settle queued moves as before. No reply says that a request waits, so a query shows a player nothing of its waiting requests, and no actor or role is held past the call.
- *Takes:* a query, or a resolved request. *Gives:* the query's reply; the move's result.
- *Rule from:* none: what a player sees while a batch is open is settled by 8.4. *Tag:* machinery.
- *Rests on:* "What a player may see while a batch is open" (M12).

## 4. A refusal or a wait, at each point

| Point | What a refusal means | What a wait means |
|---|---|---|
| Entry (E-2, E-4) | Credential not verified, authority unreachable, or a conformance finding (a malformed request, an undeclared action, an unbound source, a late reading or request where the ledger slot refuses it). Replied to at once; no sequence index, no state changed but the head of the chain of no case, no identity spent | None: entry does not wait |
| The pool (E-3) | Cannot be determined, for a request held past its bound (C-B5.30); otherwise none: a waiting request has no decision | Until its batch closes; under per-actor order, also until its actor's earlier requests are sequenced, at most the bound (C-P4.11) |
| The decision (E-8) | The closed set of the contracts README, section 5, from intake's whether the case is held to the metrics. The request keeps its sequence index and uses its counter; it has no move and spends no identity (C-B5.11, C-B5.26) | None: decided at its index, except a move with nothing to write that a fourth-form rule binds with *wait* and *judge again* on, decided once the earlier moves it waits on settle, at most C-P4.11's bound (C-B5.35) |
| The move (E-8, E-10) | None: stale is a final state, not a refusal (C-B5.25) | Queued until a receipt clears at a later index; no timeout from the base (C-B5.16); under *wait* a fourth-form move is not actuated until the batch's earlier moves it waits on settle, at most C-P4.11's bound, at which it writes nothing and stays queued (C-B5.35) |
| A signal (E-7) | Only at entry | Until its batch closes. A receipt for a settled move changes nothing |

## 5. What is final

- A sequence index, once given (E-6): never undone, moved or reused. The base is the one orderer and players are permissioned, so no later confirmation is needed (C-B4; 08:09).
- A decision once made, and a move applied or stale (C-B5.25). A queued move is final only when a receipt or the stale test settles it.
- A cleared signal, at its index. The fact it set may be overwritten by a later observation; its place in the sequence is not.
- Not final: an item in the pool, which a restart may lose (E-3).
- When an outside fact counts as settled, such as after a dispute window, is the game's to write in its rules; the base makes nothing final of its own for it ("When a result becomes final": machinery for a move, rule for an outside fact).

## 6. With nothing declared

A game whose ledger slot declares no sequencing rule, or that has no ledger slot, takes the null filling (spec 4.2). Each request closes a batch that holds it and every signal received before it, both in arrival order, with no late item and no per-actor order. This is today's resolution as the glossary defines it: the receipts that have arrived since the last are settled before the next move is checked (C-B5.27), and a signal with no request after it waits for the next, as a receipt does today. The order is then the arrival order, spec 5.1's chance node, and not a rule of the base's, so the base fixes no ordering or sizing rule (R-3). The minimal game (spec 4.8) is unchanged.

## 7. What the ledger slot declares

Each is a rule the machinery applies, with its null filling. A sequencing declaration fills the ledger slot even where it names no store (C-P4.1). Like the rest of the ledger slot, it names no role, metric or other part (C-P4.5), and no declared rule reads a payload or the state of play.

1. When a batch closes: after a count, after a time since the batch's first item, or at a source-time boundary with a grace (E-4). Null: each request.
2. What a late reading or request meets: refused at entry, or taken into the open batch (E-4); a receipt or an execute's answer always joins it. Required when batches close by source time, and its absence then is refused at assembly as a conformance finding naming the ledger slot; otherwise there is no late item.
3. The precedence over the closed list, for signals and for requests (E-5). Null: arrival.
4. The priority between the signal kinds, where kind is in the precedence (E-5). Required where kind is in the precedence, its absence refused at assembly (E-5); otherwise none.
5. Per-actor order: whether an actor's requests wait for its earlier ones by counter, and a bound on that wait shorter than the custodian's (E-3, E-5; C-P4.11). Null: no; the custodian's bound.
6. How long a spent identity is remembered, and what a repeat after that meets (E-9). Null: while its case is held.
7. What a player may see of its own waiting requests: no longer a rule, since under 8.4's ruling nothing is shown (E-12).
8. What a batch's requests read: the state the previous index left, or the state after the batch's signals clear (E-8). Null: the previous index's.

## 8. Not here

- No acceptance check of a batch by other parties, no vote and no consensus: the base is one orderer, and players are permissioned ("The acceptance check on a candidate batch", C1, S3; beyond parity, by the non-goals).
- No fee, no place bought, and no waiting request replaced for a higher fee ("Replacing a pending entry for a higher fee", E3, which its file advises against for permissioned players).
- No bound on a batch by cost or by bytes: byoo has no measure of a request's cost, and a byte or gas bound is physical, phase 4's ("A bound on a batch by cost", E2, E6, S1, S3; F3, C1). A count bounds a batch (E-4).
- "Which confirmations a request needs; who may change the ordering's parameters" (F1 to F3, D3): no confirmation is needed (section 5), and who may change the parameters is the rules of change: a declaration changes only with a new game version, and the base adds no change at run time.
- "A time-driven update between moves" (M9) is the world model's forecast, run where a check asks for one; it needs no function here.
- "A resolving fact read after the report it judges" (M1, M2, M3, M15) needs nothing beyond E-5: the fact arrives as a later signal and clears before the moves after it.
- Fusing several readings is the world model's declared observation update (C-P1.9), and an oracle call's bound is C-B2.6's and a held request's C-P4.11's: his rulings of 12:58 on 8.2 and 8.3.
- No ledger software, clock, store or wire format: phase 4's. No contract text, invariant or test form: the logical unit's.

## 9. For his explicit sight

The design's own readings, each where the folded questions and his direction leave a choice.

1. Identification and intake's form run at entry, so the credential never waits; whether the case is held is read at the decision (E-2). This moves where C-B5.2 and C-B5.6 run (spec 4.1, stages 1 and 2), not what they refuse. A request refused at entry takes no sequence index, where today a refused resolution takes an index $n$; Proposition 3 already compares $n$ up to the renumbering of refused resolutions.
2. The null filling is today's resolution (section 6).
3. A late item is refused as a conformance finding, so no refusal type is coined (the contracts README, section 5).
4. The ordering's fields name no actor and no role (E-5; spec 2.5; C-P4.5).
5. 6.9: the span of a spent identity is a ledger slot rule, with today as its null (E-9). C-B5.16's "the working state grows only with unsettled moves" is then read as leaving out the spent identities, as request 6's option (a) said, and the pool (E-3), which is also working state.
6. 6.10: the actuation carries its player, what was asked and when, as the glossary's *actuation* says (E-10).
7. Whether a batch's requests read the state the previous index left or the state the batch's signals left is a ledger slot rule, serial by default (E-8; WP30-decisions 09:41), settling an open point of the research's section 5.
8. E-9 keeps spent identities and each actor's counter, keyed by actor, across calls; C-B4.4 and C-B5.2 keep no identity between calls. The caller gives the counter with its request (E-5; the ACE, WP30-decisions, 11:33).

## 10. Words

*Pool*, *batch*, *sequence index* and *counter* are used in their everyday senses and are not in the glossary; they are candidates for the glossary, sent to him with the text and not adopted until he rules (WP30-decisions, 09:41). *Position* is not used for the index, as the research and the spike use it, because C-B5.16 uses it for a case's stage, step and status. *Envelope* is not used (6.13).
