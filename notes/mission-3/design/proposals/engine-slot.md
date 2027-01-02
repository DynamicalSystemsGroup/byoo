# The engine as a slot: proposed clause text, for his sight

WP28-G7 (`work-packages/WP28-decisions.md`, Fri 01 Jan 2027, 12:14 and 12:15), drafted Fri 01 Jan 2027, 12:17. It proposes text for three places in the contracts, from his ruling that the engine is a slot (`work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 12:13), and edits no contract and nothing in `spec/`. The ruling: the base resolves a simple game by itself, in one process, with atomic writes; CometBFT is the filling a game takes when it declares sequencing rules; W-1, his yield of Thu 31 Dec 2026, 19:51 (a write may reply queued and settle by its receipt at a later index), applies only to those games. The finding behind it is the review round's first (`notes/mission-3/design/review-round-2027-01-01.md`), resting on `notes/mission-3/design/sequencing.md` section 6 (the null filling).

Read at dev `b185f8c33`: C-P4 0.8 (`notes/mission-2/architecture/contracts/parts.md`), C-B5 0.18 (`adapter.md` there), C-B1 0.7 and C-B2 0.7 (`bindings.md` there). Two words are used as the ruling uses them. The **null filling** is the base alone, the engine slot's default. The **sequencing filling** is the one a game takes when its ledger slot declares a sequencing rule, CometBFT with ABCI++ today (A1, read as the 12:13 row reads it). Neither is a single rule's null (C-P4.8 to C-P4.13), which today's C-P4 Interface item and C-P4.7 also call its *null filling*: a game on the sequencing filling still takes the null of every rule it does not declare (see Open, item 6).

## 1. C-P4's sequencing sentence

**Today** (`parts.md`, C-P4, Interface, fourth item): "The part also declares the sequencing rules the base's machinery applies (C-B5.28 to C-B5.37), each with its null filling (C-P4.7 to C-P4.13). A sequencing declaration fills the ledger slot even where it names no store. What a player may see of its own waiting requests has no declaration here: none is shown (C-B5.37; 8.4)."

**Proposed:** the same three sentences, then: "The engine that applies them is a slot with two fillings. The null filling is the base alone: a game whose ledger slot declares no sequencing rule, or that has no ledger slot, is resolved as C-P4.7 says, each request closing the batch that holds it and every signal received before it, in arrival order, each write resolving atomically in its call (C-B5.37), in one process (C-B5.23). A game whose ledger slot declares a sequencing rule (C-P4.8 to C-P4.13) takes the sequencing filling, whose component is a physical choice (CometBFT with ABCI++ today: `notes/mission-3/research/reuse/recommendation.md`). Only a game on the sequencing filling is reached by his yield on the atomic write (31 Dec 2026, 19:51, confined by his ruling of 1 Jan 2027, 12:13)."

**Meaning.** On the null filling: none changes. C-P4.7 already says such a game "runs as the base runs today", and the sentence adds no rule, no refusal and no declaration. On the sequencing filling: the engine is named as the slot's filling and W-1's reach is stated, as ruled; no clause of C-P4 changes, and which rules a game declares still changes only with a new version of the game (C-P4.7). The sentence's boundary, *declares a sequencing rule*, is open point 4: as written it takes a game that restates a rule's null, or declares only a shorter bound (C-P4.11) or a span (C-P4.12), onto the sequencing filling and out of the atomic write; and its *null filling* meets the rule's *null filling* of the sentence before it (open point 6). Neither is settled here, and the sentence enters only once both are.

**Test form.** Assemble one fixture three ways: with no ledger slot, with a ledger slot naming only stores, and with one declaring a count of three. The first two run on the base alone, with no engine loaded and one process, and give C-P4.7's test's decisions, move states and event kinds, each write's result in its own call (as WP28-G8's null-filling test shows the base alone). The third assembles onto the sequencing filling: its deployment holds the node beside the application (C-B5.23 as proposed).

## 2. C-B5.23 for the sequencing filling

**Today** (`adapter.md`, C-B5.23): "One image per game and one process per deployment: two rigs of one game run side by side with separate state, cases and logs, and a game outside the repository runs without a change to the core. The image definition builds locally." The same rule stands in C-B5's Interface (*C-B5 adapters*): "there is one image per game and one process per deployment (rec 6)."

**Proposed,** C-B5.23: "One image per game. On the null filling (C-P4), one process per deployment. On the sequencing filling, the image holds the game's application and the node beside it, run under one process supervisor that starts and stops them together, so a deployment is still started and stopped as one. On either filling, two rigs of one game run side by side with separate state, cases and logs, and a game outside the repository runs without a change to the core. The image definition builds locally." Interface, *C-B5 adapters*: "there is one image per game, and one process per deployment on the null filling (C-B5.23; rec 6)."

**Meaning.** On the null filling: none changes; today's one process is kept. On the sequencing filling: one process becomes a node and an application under one supervisor, which is L-3 (`recommendation.md` section 2, no concern to him at 19:30), restated as the review round proposes; nothing else changes. The supervisor's restart rule is physical (phase 4).

**Test form.** The null filling: today's test, and the running rig is one process. The sequencing filling: start two rigs of one game; act on a case of one, and the other's cases, state, log and node state are unchanged; stop the deployment through its supervisor, and the node and the application both stop; start it again, and both start. Build each image locally.

## 3. The reach of the W-1 clauses

W-1's text is not yet in any contract: WP32 edited none (R-4), and when the contracts take it is A3, his. So today's clauses give every game the atomic write, which is already right for the null filling. What is proposed here is the reach: whenever W-1's text enters a clause, under A3 (a) or (b), it enters for the sequencing filling only, in this form, and today's words stay as the null filling's. No clause's text changes before then.

**The clauses W-1 touched.** Found from W-1 itself (`recommendation.md` section 2; the packet's A3, in `notes/mission-3/design/whole-design-review.md`), the packet's rows that rest on it (H13 to H16), the WP30 and WP31 rows behind the clauses it names, and every *queued* in the contracts.

| Clause | How W-1 touches it | Reach proposed |
|---|---|---|
| C-B5.37 | named: a write no longer resolves in its call (WP35-M2's P-1, in `notes/mission-3/research/mitigations/worker.md` section 8) | 3.1 |
| C-B5.14 | named: the stale test runs beside the chain, not at actuation in the call (P-2) | 3.2 |
| C-B5.35 | named: actuation in sequence order and the re-judgment under fourth-form rules (P-4; H15, with C-P3.5 and C-P4.13) | 3.3 |
| C-B5.31 | H13: every write's receipt comes later, and a lone receipt has no batch of its own (P-3) | 3.4 |
| C-B1.2 | named in A3; WP35-M2 reads it as needing no text (a mismatch still refuses; the base still finds the move stale) | none while WP35-M2's reading stands (for him); any text it takes reaches the sequencing filling only |
| C-B2.6 | H14: "its taking" read as the move's resolution, no text | none under H14 (a), as read (his); under (b), the sequencing filling only |
| C-B5.2 | H16: keeping a queued move's actor and roles until it settles (M7c's proposed sentence) | open (item 7) |

Found and not touched, on either filling: the Interface's action and state-machine items and the table, with C-B5.25 (a move with a write is "queued when admitted and may be settled in the resolution that admitted it", so W-1 only takes the later branch); C-B5.15, C-B5.16, C-B5.26, C-B5.27, C-B5.34 (a receipt settling a queued move at a later index, which the null filling has today for a write left queued); C-B5.30 (a lost receipt leaves its move queued, on either filling); C-B1.7; C-P4.11 (its bound caps C-B5.35's wait); C-P3.5; and the README's *Stale*. The WP30 rows (Thu 31 Dec 2026, 14:46, 15:00 and 15:02, 8.4's atomic write into C-B5.37, C-B5.34 and C-B2; 16:08 and 16:17, *settle first* into C-B5.35 and C-P4.11) and the WP31 rows (11:32, C-P3.5's fourth form, which C-B5.35 judges again; 19:26, a repeat returns the move's state now, C-B5.26) produced the text above; they are reached only through those clauses.

### 3.1 C-B5.37

**Today** (`adapter.md`, C-B5.37): "A write resolves atomically in its call: the call is replied to once its request is resolved at its index, or, under C-B5.35's *settle first*, once its wait ends, with the decision and the move's state (C-B5.25); with nothing declared that is at once, and under a declared batch rule the call waits for its batch."

**Proposed reach:** before that sentence, "On the null filling (C-P4):"; after it, "On the sequencing filling, a write is replied to as W-1's text for this clause says (his ruling, 31 Dec 2026, 19:51)." The sentence itself is unchanged until A3 gives W-1's text.

**Meaning.** On the null filling nothing is declared, so the sentence reads "at once", as today; *settle first*'s wait and a declared batch rule arise only on the sequencing filling. On the sequencing filling: W-1, as ruled, and nothing else. **Test form.** C-B5.37's "Under the null, a write's result comes back in its own call", run on the null filling with no engine loaded; on the sequencing filling, the same fixture compared on settled outcomes, as the round trip's worker table compares them (`notes/mission-3/research/reuse/roundtrip/worker.md`).

### 3.2 C-B5.14

**Today** (`adapter.md`, C-B5.14): "The test: the state the checks read, which is the case's position and each observation with the token it carried, is asked to still hold at actuation, and each write is conditional on the tokens of its consistency scope, and one mismatch refuses the whole write (C-B1.6)."

**Proposed reach:** after it, "On the sequencing filling, where actuation follows the index that fixed the move, the test is asked as W-1's text for this clause says; on the null filling, at actuation in the call, as written."

**Meaning.** On the null filling: none changes. On the sequencing filling: only where the test is asked, which is W-1's. **Test form.** C-B5.14's four test lines on the null filling, unchanged; on the sequencing filling, the four as W-1's text for this clause gives them (P-2 moves the position change to between the check and the sending).

### 3.3 C-B5.35

**Today** (`adapter.md`, C-B5.35): "The switches act under the batch's state only: under the null a move applied by a later receipt stays outside the claim whatever they say."

**Proposed reach:** after it, "On the null filling a write is settled in the resolution that judges it, except one left queued (C-B5.14, C-B5.27); W-1's text for this clause reaches the sequencing filling only; where H15's change reaches is H15's (open, item 7)."

**Meaning.** On the null filling: none changes. The batch's state is a declared rule (C-P4.13), so that half of the clause is the sequencing filling's already, and his ruling of Thu 31 Dec 2026, 17:16 (4), keeps its full reach: every write settled in its call is inside the claim. On the sequencing filling: H15 stands as the packet puts it, for a game there that takes C-P4.13's null. **Test form.** C-B5.35's null lines on the null filling, unchanged; WP35-M6's two fourth-form writes (`notes/mission-3/research/mitigations/fourth-form.md`) on the sequencing filling.

### 3.4 C-B5.31

**Today** (`adapter.md`, C-B5.31): "With nothing declared, each request closes the batch that holds it and every signal received before it."

**Proposed reach:** none to the clause. Where H13's P-3 reaches is H13's (open, item 7): a game on the sequencing filling may leave C-P4.8 at its null, and on the null filling a write left queued has a lone receipt too.

**Meaning.** On the null filling: none changes; a receipt arrives only for a write left queued, and waits for the next request as today. On the sequencing filling: nothing beyond the ruling. **Test form.** C-B5.31's null lines on the null filling, unchanged.

## Open, not decided here

1. **A3 (b)'s shape:** W-1's text for each clause (P-1 to P-4), and when the contracts take it. His.
2. **The block store's owner** on the sequencing filling (the review round: the custodian's; C-B3.17 keeps no store in the base).
3. **The node as a binary:** R-12's dependencies, and a pinned build that needs his allowance (A1's note).
4. **What counts as declaring a sequencing rule:** a declaration that restates a rule's null; a shorter wait bound (C-P4.11) or an identity's span (C-P4.12) alone, which need no batches.
5. **A game that declares a sequencing rule where no sequencing filling is provisioned:** refused at assembly, or not. No refusal is proposed here.
6. **Two senses of *null filling*:** today's C-P4 Interface item and C-P4.7 call a rule's null its *null filling*, and the proposed C-P4 text gives the same words to the base alone, in the same item; C-B5.35's "under the null" means C-P4.13's, and the proposed 3.3 sentence would sit beside it. A game on the sequencing filling takes the nulls of the rules it does not declare. The contracts need one word for each.
7. **The reach of H13, H15 and H16:** each question arises on the null filling too, for a write left queued (C-B5.27): a lone receipt (H13's P-3), the switches under C-P4.13's null (H15's change), and a queued move's actor and roles (H16's sentence, with C-B4.4). Confining any of them to the sequencing filling is not W-1's reach alone.
8. **A game moving between fillings** with a new version: how a rig's state crosses from the base's working state to blocks, or back.
9. **Several validators** (L-3's second half): the proposed C-B5.23 names one node.
10. **The adoption's other revisions** (L-1 to L-7) reach, on the 12:13 row's reading of A1, the sequencing filling only; none of the three items here restates them.
11. **The word *slot*:** the glossary's *slot* is a part of a game whose component the designer supplies (glossary, section 6); the engine's filling is chosen by the ledger slot's declaration and supplied with the rig, so calling the engine a slot may need a glossary sense, which is his.
