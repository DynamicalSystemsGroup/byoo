# The sequencing spike

| | |
|---|---|
| **Serves** | WP30's D-1, R-1 and G1 (`work-packages/WP30-scope-of-work.md`, defaults 1 and 7) |
| **Inputs** | The chief engineer's direction in `notes/inputs/sequencing-engine.md`, read through `work-packages/WP28-decisions.md`, Thu 31 Dec 2026: 08:04, 08:09 and 08:18; 6.3's input, a move identity scoped by its actor (07:57); the words *signal* and *verdict* (08:28) |
| **Status** | A sketch kept as evidence. It holds no contract text and no design, which are the design loop's |

## What the sketch does

`sketch.py` uses the standard library only, is imported by nothing and is deterministic: instants are integers on one logical clock, and nothing is random.

- **The fixture** (`STREAM`, `opening`). Fifteen items, listed as they arrive, each with its arrival instant at the base and the instant its source gives it. Three players (ana, ben, cy) send requests for a haul; two gauges send readings of the stock; an oracle sends two answers for the quota; the register, an actuator, sends receipts, one of them for an actuation sent before the stream. The source instants are out of arrival order: the first quota answer is older than a request that arrived before it. ana retries her move h1 with its identity (a repeat). ben sends the identity h1 too, which is a new move, because an identity is scoped by its actor. ben's second request arrives before his first, and his fourth comes with no third. gauge-a's reading taken at instant 3 arrives at 10: the late item.
- **The machinery** (`sequence`, `Run`). Every item enters a pending pool, and the declaration says when a batch of it closes. Closing a batch clears every signal before any request, each part in the declared order (`Run.close`). A signal is admitted against the held state: a receipt settles the queued move it names, and a reading or an answer sets a fact with its source instant (`Run.apply`). A request is decided against the held state: a repeat of a spent identity returns the first move's state (queued or applied), and otherwise the game's rule gives the verdict (`Run.decide`). Each event is fixed at a position, its index in the canonical sequence, with its batch and its slot in the batch (`Run.fix`).
- **The two declarations** (`FIRST_ARRIVAL`, `PER_ACTOR`). Plain data, as a game would give them through the ledger slot. A orders by arrival and closes a batch every four items. B orders by kind (receipts, then readings, then answers), then by source instant, then by arrival; it closes a batch for every five instants of source time once the base's clock has passed the batch's end by a grace of two, refuses a late item, and makes each actor's requests wait for that actor's earlier ones, by their sequence number. `check` refuses a declaration that names a field or an ordering the machinery does not read, an ordering by kind with no priority over every signal kind, a batch that closes other than by count or instant, a late item met other than by refusal or admission, or batches closed by instant with no word on late items; the declaration's form is not checked in full.
- **The game's rule** (`haul_rule`) stands for the rules slot: a haul is admissible while the catch stays within the quota, and cannot be determined before a reading of the stock and an answer for the quota. The machinery calls it and reads nothing of it.

## How to rerun

From the repository's root: `uv run --frozen python notes/mission-3/research/sequencing/spike/sketch.py`. It printed the output below on Thu 31 Dec 2026 at 08:53.

## Output

```text
== A: first arrival, batches of four
canonical sequence (position, batch.slot, source instant @ arrival instant):
   1  0.1   1 @ 1  gauge-a      stock = 100
   2  0.2   1 @ 3  quota-oracle quota = 10
   3  0.3   3 @ 4  register     receipt done for ('ana', 'h0'): applied
   4  0.4   2 @ 2  ana          admitted ('ana', 'h1') haul 4: queued, catch 6, quota 10@1
   5  1.1   5 @ 6  gauge-b      stock = 97
   6  1.2   4 @ 5  ben          admitted ('ben', 'b2') haul 1: queued, catch 7, quota 10@1
   7  1.3   4 @ 7  ben          not admissible ('ben', 'h1') haul 4
   8  1.4   6 @ 8  ana          repeat of ('ana', 'h1')
   9  2.1   3 @10  gauge-a      stock = 99  (replaced one read at 5)
  10  2.2   8 @11  register     receipt done for ('ana', 'h1'): applied
  11  2.3   9 @12  quota-oracle quota = 12
  12  2.4   7 @ 9  cy           admitted ('cy', 'c1') haul 1: queued, catch 8, quota 12@9
  13  3.1  12 @14  gauge-b      stock = 94
  14  3.2  11 @13  cy           admitted ('cy', 'c2') haul 2: queued, catch 10, quota 12@9
  15  3.3  13 @15  ben          admitted ('ben', 'b4') haul 1: queued, catch 11, quota 12@9
refused or held:
  position 7    4 @ 7  ben          not admissible: catch 7 + haul 4 exceeds quota 10
  position 8    6 @ 8  ana          repeat: the first move's state, queued (position 4)

== B: per-actor order, batches closed every 5 instants with a grace of 2, priority by kind
canonical sequence (position, batch.slot, source instant @ arrival instant):
   1  0.1   3 @ 4  register     receipt done for ('ana', 'h0'): applied
   2  0.2   1 @ 1  gauge-a      stock = 100
   3  0.3   1 @ 3  quota-oracle quota = 10
   4  0.4   2 @ 2  ana          admitted ('ana', 'h1') haul 4: queued, catch 6, quota 10@1
   5  0.5   4 @ 7  ben          admitted ('ben', 'h1') haul 4: queued, catch 10, quota 10@1
   6  0.6   4 @ 5  ben          not admissible ('ben', 'b2') haul 1
   7  1.1   8 @11  register     receipt done for ('ana', 'h1'): applied
   8  1.2   5 @ 6  gauge-b      stock = 97
   9  1.3   9 @12  quota-oracle quota = 12
  10  1.4   6 @ 8  ana          repeat of ('ana', 'h1')
  11  1.5   7 @ 9  cy           admitted ('cy', 'c1') haul 1: queued, catch 11, quota 12@9
  12  2.1  12 @14  gauge-b      stock = 94
  13  2.2  11 @13  cy           not admissible ('cy', 'c2') haul 2
refused or held:
  position 6    4 @ 5  ben          not admissible: catch 10 + haul 1 exceeds quota 10
  no position   3 @10  gauge-a      late: its batch took arrivals up to 7
  position 10   6 @ 8  ana          repeat: the first move's state, applied (position 4)
  position 13  11 @13  cy           not admissible: catch 11 + haul 2 exceeds quota 12
  held         13 @15  ben          waits for its request 3
```

The same fifteen items give two canonical sequences with different verdicts. Under A, ben's b2 is admitted and his h1 refused; under B, the reverse. cy's c2 and ben's b4 are admitted under A; under B, c2 is refused and b4 is held. Under A, the late reading taken at 3 replaces gauge-b's newer one taken at 5 (position 9); under B, it is refused and takes no position. Under A, ana's h1 arrived before the first quota answer, and only because signals clear first did it meet a quota to be checked against (position 4). ana's repeat returns her move as queued under A and as applied under B, where its receipt cleared first. Under both, cy's c1, sent at 7, is checked against a quota answered at 9 (positions 12 and 11).

## What the machinery needed from the declaration

Each need is tagged *machinery* (the base's, whatever the game) or *rule* (declared by the game through the ledger slot), with its place in the sketch.

1. *Machinery*: every item carries two instants, its source's and its arrival at the base; ordering, batching and lateness each read one or both (`Item`).
2. *Machinery*: a closed list of the fields a declaration may order by, and a check that refuses an unknown top-level field, an unknown ordering, a kind ordering with no priority over every signal kind, a close value other than count or instant, a late value other than refuse or admit, and a missing late under instant closing (`KEYS`, `FIELDS`, `check`; a sketch: the declaration's form is not checked in full).
3. *Rule*: the ordering, as a precedence over those fields (`order`).
4. *Rule*: the priority among signal kinds, where the ordering uses kind (`kind_priority`).
5. *Machinery*: in every batch, every signal clears before any request, whatever the declaration (`Run.close`).
6. *Rule*: when a batch closes, after a count of items or at a boundary of source time with a grace on the arrival clock (`batch`).
7. *Rule*: what a late item meets, refused or admitted (`late`). Lateness exists only where batches close by source time, so A has no such field.
8. *Machinery*: something closes the last batch when no item arrives; here the end of the stream, and in a running base a tick of its own clock (`sequence`, its last loop).
9. *Rule*: whether an actor's requests wait for that actor's earlier ones (`per_actor_sequence`). *Machinery*: each request carries its actor's sequence number, and the held state keeps each actor's next one and the requests waiting (`Held.next_seq`, `Run.offer`, `Run.waiting`).
10. *Machinery*: spent identities keyed by actor and identity, so that a repeat is the same actor's and the same identity from another actor is decided on its merits (`Run.decide`).
11. *Machinery*: each event carries its position, with its batch and its slot in the batch; an item refused before any batch takes it (a late one) has none (`Run.fix`, `sequence`).
12. *Machinery*: a fact keeps the source instant of the signal that set it, so that an older value replacing a newer one can be told (`Run.apply`). Whether it may replace it is declared nowhere here (question 2).
13. *Machinery*: a receipt is matched to its queued move by the move's key, and one that names no queued move is refused (`Run.apply`; not exercised by the fixture).
14. Not from the ledger slot: whether a move is admissible is the rules slot's (`haul_rule`). The machinery hands it the held state and takes its verdict.

## Questions it raised

1. May a request read signals of its batch whose source instant is later than its own? Under both declarations, cy's c1, sent at 7, reads the quota answered at 9. It bears on 6.10 only as to the time asked.
2. May an older reading replace a newer one, and is that the ledger slot's rule, the binding's or the base's? Under A, gauge-a's late reading replaced gauge-b's newer one; with two sensors on one variable, the order decides which value stands. It bears on 6.8.
3. Does a refused request take a position and use up its actor's sequence number? Here it does both (B, position 6), while C-B5.26 says a refused decision spends no identity. It bears on 6.3 and 6.9.
4. Is the per-actor sequence number the move's identity? If it were, the base would remember one number per actor rather than every spent identity, which bounds the memory 6.9 asks about; but C-B5.26's identity is optional, given only where a move must not happen twice. It bears on 6.3 and 6.9.
5. How long does a request wait for its actor's missing request (ben's b4, held at the end), and who declares the bound? It has the shape of a deadline for an oracle's call, and of C-B5.16's queued move with no timeout. It bears on 6.11.
6. Is a late item's refusal, with no position, a refusal of a kind the closed set lacks, and is it logged? A request waiting in the pool, not yet decided, is in no state of C-B5.25. It bears on 6.2, what a refusal carries.
7. What does the adapter's tool reply while a request waits for its batch to close: does the call wait, or does it reply that the request is pooled and leave the verdict to a later call? It bears on 6.12.
8. Is a batch an entry of the ledger in its own right, and does the chain run per batch or per case? The readings and answers belong to no case, and a batch would wrap its events as the contracts' envelope wraps one event. It bears on 6.4, 6.6 and 6.13.
9. A late item sent again arrives as a new item in a later batch: is it a retry of the first, or a new request? It bears on 6.5.
10. C-B5.27 says a receipt for a move already applied or stale changes nothing, which is not a refusal; the sketch refuses every receipt that names no queued move, those included. Which receipts are refused, and which only change nothing, is not settled here. The sketch's fixture has only done receipts, and a receipt removes its move from the queue whatever it says, whereas C-B5.27 makes a compensated decline stale and leaves a deferred or staged one queued. It bears on 6.10, as to the key a receipt names a move by.

## Sources

No source outside this repository was opened for the spike; the sources of the research loop are its own units'. No private source opened.
