# WP30-U3: trace of the folded questions to the engine's design

Each question folded into WP30 from request 6 (`notes/mission-3/design/requests/6-phase-3-findings.md`), traced to the functions of the engine's functional design (`notes/mission-3/design/sequencing.md`, E-1 to E-12) and to the planned home of its clause (G4; R-3, R-4). Drafted by WP30-U3a on Thu 31 Dec 2026 at 09:35. The logical unit (U3b) fills in the clause numbers and may move a home, saying why (WP30 default 2); request 8 is U3c's. U3b filled in the clauses on Thu 31 Dec 2026 at 10:06: each *Home* cell names them, and the sections after the functions give a row per clause with its tag, the placement, where the text meets WP31's, and the glossary candidates. The evidence is the research record's finding for the question (`notes/mission-3/research/sequencing/README.md`, section 4), with its source ids. His rulings and direction are cited by time (`work-packages/WP28-decisions.md`, 31 Dec 2026); the ACE's call on 6.4 is in `work-packages/WP30-decisions.md` (09:19). Where a row says *needs his decision*, the design stops there and chooses nothing. No folded question lies beyond parity; what the design leaves out as beyond parity is its section 8; the bound on a batch by cost lands in phase 4, as a physical choice. Blockchain words appear only where a source is described: a *transaction* is a signed request to change a ledger's shared state. A mark with no item is an ACE call sent to him with the text (WP31-decisions, 11:33, for 6.14).

## The folded questions

| Question | Functions | Machinery or rule | Home | Evidence |
|---|---|---|---|---|
| 6.2 What a refusal carries when several guards bear on one move | E-8; E-2, E-4 for the engine's own refusals | Rule: how the kinds found combine is declared per action by the rules slot; machinery carries every kind found where nothing is declared. The 07:57 ruling (c), reopened at 08:09, is kept: the design does not depart from it. The engine adds no refusal kind: a refusal at entry, a late item's included, is in the closed set (a conformance finding), and a waiting request has no decision to refuse | C-P2.11, added beside C-P2.5, whose WP31 text is unchanged (default 6); C-B5.29 (entry adds no refusal type) and C-B5.35 (it points to C-P2.11). C-B5.9 and C-B5.11 are unchanged: the combination is a rules slot rule the state check applies as declared | Ledgers return one code per request (C1, D1, F4) and combine responses under a declared rule (D3); cadCAD reduces by a declared rule (B7); spike question 6 |
| 6.3 A spent identity repeated by another actor | E-9 | Machinery: a spent identity is kept under its actor, case and identity; the same identity from another actor is a new move, decided on its merits; a refused request keeps its sequence index and spends no identity. The 07:57 input, applied | C-B5.26 (scoped by actor and case; its test form) and C-B5.36. `spec/functional/base.py::decide` still refuses such a move at the role check; the spec follows his review (WP30 default 4, R-5). C-B4.4 and C-B5.2 are unchanged and read as not covering the actor kept as a key (C-B5.36), **for his explicit sight** (`sequencing.md` section 9, item 8) | Every ledger scopes an identity by its submitter (F4, L2, D1, E4), and a consumed contract refuses a later command on the state (D1); each MAID decision is one agent's (B2); reports are tied to their makers (M1, M3, M4, M6); spike need 10, question 3 |
| 6.4 The covered fields of each version of the entry's byte form | E-11 | Machinery: each schema version names its covered fields and their order; the version that adds the sequence index, the batch and the two instants names its own list, names $n$ where C-B3's table now says a time, and says how a covered extension joins a list | C-B3, item (b) (each version's covered fields in order: version 1 today's eight, with $n$; version 2's list; a covered extension), the envelope table, C-B3.4, C-B3.14 and C-B3.18, by the ACE's call (b) | EIP-2718 and its typed transactions (E5, E6, E7); `study-6-4.md` and its fresh review; the study's findings: 2, the table's time against the code's index and covered extension, answered here; 1, (c)'s wording, moot under (b) |
| 6.5 A retry after the head moved | E-6, E-11 | Machinery either way: the link is made where the sequence is fixed, or supplied by the pipeline | **Request 8**, asked with 6.6: is a case entry's predecessor assigned where the engine fixes the sequence, so that no retry can lose a race, or supplied by the pipeline the custodian binds, the base keeping no head (C-B3.8)? *Needs his decision:* it reopens his ruling of 30 Dec, 14:35 (5.1), as the ACE read it (default 10) | Ledgers link where the order is fixed, never at the submitter (F4, C2, D3), and tell a retry by its change id (D1); one loop places every batch (B6, B17); spike question 9 |
| 6.6 Events with no case | E-6, E-11 | Machinery: the sequence already holds every item, with a case or none | **Request 8**, with 6.5: do events with no case form one chain, one per kind, none, or is the canonical sequence itself the chain, each case's chain read from it? *Needs his decision:* the chain per case is his ruling of 14:35 (5.1) | One total order per ordering scope (F2, F4, D3, C2); one order for everything in cadCAD, GDS and a MAID (B6, B13, B2); events owned by a batch or period (M9, M12, M15); spike need 11, question 8 |
| 6.8 One sensor for a variable, or several | E-7 | Machinery: each fact keeps its reading's source instant, so that an older reading taking a newer one's place can be told; nothing chooses between the options | **Request 8**: may a variable have several sensors, and if so is its fact the last reading in the declared order, held apart per reading, or the world model's update over every reading (request 6's (a) to (c))? *Needs his decision:* (b) and (c) change C-P1's reading of a fact | Readings combined before the chain (L4, L5), by a declared reduction (B6, B7), by a median (B4), or kept apart until a rule combines them (M3, M5, M9); spike question 2 |
| 6.9 How long a spent identity is remembered | E-9 | Rule: the span, and whether a repeat after it is a new move or refused as cannot be determined, declared by the ledger slot and applied by machinery; null: remembered while the case is held | C-P4.12 (the declaration and its null); C-B5.36 (the machinery); C-B5.16 (its bound now names the spent identities and the pool). **For his explicit sight:** the design reads his 08:04 direction, rules from the ledger slot, to settle a question he was asked; request 6's (b) and (c) become declarable and (a) is the null | A counter, a self-expiring request, or a declared period (E1, S2, S4, D1); a lifetime on a queued transaction (E3); spike questions 3 and 4 |
| 6.10 What an actuation carries | E-10 | Machinery: the key is the move's identity under its actor and case, or else its sequence index; the actuation carries its player, what was asked and the request's two instants | C-B1's write and C-B1.15; C-B5.34 (a receipt by its key); C-B5.27. **For his explicit sight:** this follows the glossary's *actuation*, request 6's (b) | A request committing to its requester and callback (L2); ids echoed in completions (D1); a proposal carrying its client (F4); a bounded ledger time (D2); updates handed no player (B6, B13); spike needs 1 and 13, questions 1 and 10 |
| 6.11 A deadline for an oracle's call | E-3, E-4, E-8 | Where a bound exists, a rule applied by machinery, an expiry read as cannot be determined. Who declares it is not settled. A batch's grace is a ledger slot rule (E-4) and not in question | **Request 8**: must the base bound an oracle's call, and a request held for its actor's earlier one; does the game or the custodian declare the bound; and what follows an expiry? *Needs his decision:* who declares (request 6's (b) against (c)) | A five-minute expiry that only allows a cancel (L2); a domain-wide timeout (D3); client deadlines (D1); reporting windows and solver deadlines (M14, M15); a batch length as a deadline (M12); spike question 5, need 6 |
| 6.12 What a tool of the adapter is | E-12 | Machinery: a query reads the state the last fixed index left and never waits. Rule: what a player sees of waiting requests | **Request 8**: what one tool is (request 6's (a) to (c)), and, under a batch rule, does a move's call wait for its batch, or is it replied to that its request waits? *Needs his decision:* a reply that a request waits adds a result to C-B5.25's typed results, his ruling of 30 Dec, 14:30 (4.4), and would hold the actor and roles past the call, against C-B4.4 and C-B5.2 | Questions stated from declarations and settled at run time (B12, B13, B16); factored against enumerated forms (B2); quotes from the state alone (M4); nothing shown while a batch is open (M12); spike question 7 |
| 6.13 The word envelope | E-11 | Neither: a word. The engine adds no second wrapper unless 6.6 makes a batch an entry | **Request 8**: the word for a ledger entry's wrapper (request 6's (a) to (c)), with any glossary text in D-3 for his review. *Needs his decision:* the word is his to give | EIP-2718 calls a transaction's wrapper its envelope (E5); spike question 8 |

## The engine's functions and their clauses

Every function has a clause or, where it settles nothing at the logical level, a stated reason.

| Function | Clauses |
|---|---|
| E-1 Receive | C-B5.28 |
| E-2 Check at entry | C-B5.29 and C-B5.7 (where intake's form and identification run), **for his explicit sight** (section 9, item 1: no sequence index for a request refused at entry); C-B1.16 (a reading's source checked at entry); C-B4 unchanged |
| E-3 Wait | C-B5.30; C-P4.11 (per-actor order) |
| E-4 Close a batch | C-B5.31; C-P4.8, C-P4.9 |
| E-5 Order a batch | C-B5.32; C-P4.10; C-P4's Interface (the closed list of fields, with its reason, WP30-decisions 09:41 (2)) |
| E-6 Fix the sequence | C-B5.33 |
| E-7 Clear a signal | C-B5.34; C-B5.27; C-B1.16 |
| E-8 Resolve a request | C-B5.35; C-P4.13; C-P2.11. Request 8: the fourth improvement-rule form (C-P3.5, pending) under the opening-state batch read; the clauses do not settle it |
| E-9 Keep identities | C-B5.36; C-B5.26; C-P4.11, C-P4.12; C-B5.16 |
| E-10 Actuate | C-B1.15 and C-B1's write |
| E-11 Record | C-B3.18; C-B3 item (b) and its table |
| E-12 Reply | C-B5.37 |
| Section 5 (what is final) | C-B5.33 (an index), C-B5.25 unchanged (a decision, a move), C-B5.34 (a cleared signal), C-B5.30 (the pool is not final). When an outside fact counts as settled is the game's rules, and the base makes nothing final for it: no clause |
| Section 6 (with nothing declared) | C-P4.7; C-B5.31 |

## The clauses

A row per clause of this unit's text, with its tag (R-3): *machinery* is the base's and the same for every game; a *rule* is declared through a slot and applied by machinery, with its null. **For his explicit sight** marks each clause the design's section 9 lists, with its item, in the form of `work-packages/WP27-U1-trace.md`. Section 9's item 2 (the null is today's resolution) is C-P4.7.

| Clause | What changed | Functions | Tag | Questions | Sight |
|---|---|---|---|---|---|
| C-P4 Interface | the sequencing declarations; the closed list of fields with its reason | E-3 to E-9 | rule (the declarations); machinery (the list) | 6.9 | **for his explicit sight** (item 4) |
| C-P4.7 | added: no rule fixed in the base; nulls are today's behaviour | E-3 to E-9; section 6 | machinery, the rules declared | | **for his explicit sight** (item 2) |
| C-P4.8 | added: when a batch closes | E-4 | rule (ledger slot); null each request | | |
| C-P4.9 | added: what a late item meets | E-4 | rule (ledger slot); required under source time | 6.2 | **for his explicit sight** (item 3) |
| C-P4.10 | added: the precedence and the priority among signal kinds | E-5 | rule (ledger slot), over the machinery's list; null arrival | | **for his explicit sight** (item 4) |
| C-P4.11 | added: per-actor order | E-3, E-5, E-9 | rule (ledger slot); null no | | |
| C-P4.12 | added: a spent identity's span and its sequel | E-9 | rule (ledger slot); null while the case is held | 6.9 | **for his explicit sight** (item 5) |
| C-P4.13 | added: what a batch's requests read | E-8 | rule (ledger slot); null the previous index's state | | **for his explicit sight** (item 7) |
| C-P2.11 | added beside C-P2.5: how guards' kinds combine | E-8 | rule (rules slot); null every kind found | 6.2 | |
| C-B1 Interface | the write's actuation fields; a reading reported on its own | E-1, E-10 | machinery | 6.10 | **for his explicit sight** (item 6) |
| C-B1.15 | added: what an actuation carries; its key | E-10 | machinery | 6.10 | **for his explicit sight** (item 6) |
| C-B1.16 | added: a reading reported on its own is a signal | E-1, E-2, E-7 | machinery | 6.8 (its source instant only) | |
| C-B3 item (b) and table | each version's covered fields and order; $n$ in version 1; the sequence's fields from version 2; covered extensions | E-11 | machinery | 6.4 | |
| C-B3.4 | the hash covers exactly the version's list, extensions and payload | E-11 | machinery | 6.4 | |
| C-B3.14 | earlier versions readable and intact by their own lists | E-11 | machinery | 6.4 | |
| C-B3.18 | added: what each event of a sequenced item carries | E-2, E-6, E-11 | machinery | 6.4 | |
| C-B5 Interface | *C-B5 sequencing* | E-1 to E-12 | machinery, applying C-P4's rules | | |
| C-B5 Interface (state machines) | the 6.14 correction: *unreachable* is the system of record's reading or receipt cannot be determined (a reading for a read, a receipt for an actuation), where it said *answer* (the ACE, WP31-decisions) | E-7, E-10 | machinery | 6.14 (wording) | **for his explicit sight** |
| C-B5.7 | intake's form and identification at entry | E-2 | machinery | | **for his explicit sight** (item 1) |
| C-B5.16 | the working state grows with spent identities and the pool | E-3, E-9 | machinery | 6.9 | **for his explicit sight** (item 5) |
| C-B5.26 | an identity scoped by actor and case | E-9 | machinery | 6.3 | |
| C-B5.27 | a receipt clears at its own index | E-7 | machinery | 6.10 | |
| C-B5.28 | added: two instants; arrival over every item | E-1 | machinery | | |
| C-B5.29 | added: the entry checks; no sequence index for a refusal at entry | E-2 | machinery | 6.2 | **for his explicit sight** (item 1) |
| C-B5.30 | added: the pool | E-3 | machinery; per-actor waiting a rule (C-P4.11) | 6.11 (no bound set) | |
| C-B5.31 | added: closing; a receipt never late | E-4 | machinery applying C-P4.8, C-P4.9 | | |
| C-B5.32 | added: signals before requests; total order; reads only the list | E-5 | machinery; the inner order a rule (C-P4.10) | | **for his explicit sight** (item 4) |
| C-B5.33 | added: the sequence index | E-6 | machinery | 6.6 (the sequence holds every case and none) | |
| C-B5.34 | added: clearing a signal | E-7 | machinery | 6.8, 6.10 | |
| C-B5.35 | added: one request at each index; the two values of C-P4.13 | E-8 | machinery; what the checks read a rule (C-P4.13) | 6.2 | **for his explicit sight** (item 7) |
| C-B5.36 | added: identities kept by actor; a waiting repeat joined; the counter's use | E-9 | machinery; span, sequel and per-actor order rules (C-P4.11, C-P4.12) | 6.3, 6.9 | **for his explicit sight** (items 5, 8) |
| C-B5.37 | added: queries read the last fixed state; a move's reply | E-12 | machinery | 6.12 (what it leaves open) | |

Versions raised, each with a Revision line naming WP30 and his review as pending: C-P2 to 0.8 and C-B5 to 0.11, each after WP31-U7a and U7b's pending Version (C-P2 0.7, C-B5 0.10: theirs, reaching him first; the ACE's input, WP31-decisions), so each Revision line runs from their number; C-P4 0.3 to 0.4, C-B1 0.5 to 0.6, C-B3 0.5 to 0.6. C-B2 is unchanged: an oracle's answer is not pooled (C-B5.34) and when an oracle is called stays the process's (C-P3.6). C-B4 is unchanged (section 9, item 8, above).

## Gaps the design leaves

- Who sets a request's counter (C-P4.11, C-B5.36): settled by the ACE (WP30-decisions, 11:33): the caller gives it with its request (E-5; C-P4's Interface).
- The identity span's measure (C-P4.12): left unstated, **for his explicit sight** under section 9, item 5.
- Version 2's field order (C-B3 item (b)): the builder's order, version 1's list then the new fields and the schema version: the ACE's default under 6.4 (WP30-decisions, 11:33).
- What $n$ the event of a refusal at entry carries (C-B5.29, C-B3.18): settled by the ACE (WP30-decisions, 11:33): the last resolution's $n$, unchanged, $n$ being the index of the last resolution whose state the event saw (C-B3 item (b); C-B3.18; E-11). The chain's position is C-B3.8's (the predecessor) and C-B3.9's (the check over a list in order), not C-B3.4's, so the text cites C-B3.8.
  - Phase 4 note, under section 9, item 1: tests/functional/test_example_eligibility.py and tests/logical/test_logical_example_game.py pick an entry refusal's events by n == 2, today's index; they follow item 1 when spec/ applies it. Nothing in spec/ takes n as unique per event: a decision and its actuation already share n, readings share n, check_chain orders by position, and the windows key only estimates, which an entry refusal lacks.

| Call | Where | Basis | Sight |
|---|---|---|---|
| The caller gives the counter | E-5; C-P4 Interface; C-P4.11 | The ACE's call (WP30-decisions, 11:33), consistent with his rulings 4.3 and 6.3 | **for his explicit sight** (item 8) |

## Placement (WP30 default 2)

The clauses land in existing contracts, not a new one. The rules are the ledger slot's, an existing part, so they are C-P4's, beside its other declarations; the machinery extends the action contract's flow, its identity, its receipts and its working state, which are C-B5's, so the order of the checks stays in one contract; what an actuation and an entry carry are C-B1's and C-B3's. A new contract would split C-B5's order across two contracts and add an id to the contracts README's table with nothing new to hold.

## Where the text meets WP31's

C-P2.5 (WP31's text for 6.7 (b)) is unchanged; C-P2.11 sits beside it for 6.2. C-B5.9 and C-B5.14, as WP31 left them, are unchanged. The glossary's *signal* and *verdict* are used as WP31 gives them, and no glossary entry is edited. No clause of this text edits or cites C-K7.2, C-K7.5, C-P3.5 or C-K4, which WP31-U7a and U7b are changing: E-8's rule sources among them are reached through C-B5.35's reference to C-B5.6 to C-B5.14.

## Glossary candidates

For the ACE to send with the text (WP30-decisions, 09:41). None is adopted until he rules, and the glossary is not edited. The glossary's *resolution* (it takes in the receipts that arrived since the last) may need revisiting: under C-B5.27 and C-B5.34 a receipt clears at its own index.

| Word | Proposed sense | Where used | Nearest existing word |
|---|---|---|---|
| *pool* | Where requests and signals that passed entry wait, in arrival order, until a batch takes them; working state, not the sequence | C-B5.30, C-B5.37; C-P4.7 | *queue* (C-B5.16; the glossary's *result*: a queued move), which holds admitted moves waiting for a receipt |
| *batch* | The set of waiting items fixed in the sequence together, its close declared by the ledger slot | C-P4.7 to C-P4.10, C-P4.13; C-B5.30 to C-B5.35; C-B3.18 | *resolution* (glossary), one move's handling; a batch may hold several |
| *sequence index* | An item's place in the one canonical sequence of everything a batch takes, given once and never moved | C-P4.9; C-B5.29, C-B5.33 to C-B5.37; C-B1.15; C-B3 item (b), C-B3.18 | *resolution index* ($n$; glossary *resolution*), which counts the moves and assessments resolved only |
| *counter* | The number an actor's request carries that orders it among that actor's requests, under per-actor order | C-P4 Interface, C-P4.11; C-B5.32, C-B5.36 | *identity* (of a move; glossary *move*), which makes a move resolve once and orders nothing |
