# Request 8 follow-ups: three option sheets after 8.4 and 8.6

His rulings on 8.4 and 8.6 of request 8 (`notes/mission-3/design/requests/8-sequencing.md`) leave three questions that only he can decide. This sheet sets each out in the form of the 8.1 option sheet: what each option means, its pros and cons, what it costs to build and what it closes. It ranks nothing and recommends nothing, and under each question today's behaviour or the least change comes first. Clauses are cited as WP30-U6 leaves them, still in review (C-B5 Version 0.12, C-P4 Version 0.5); costs are rough. A *pin* is a test that fixes today's behaviour.

## 1. What is one entry of the adapter's tool list?

Open because his ruling on 8.4 (`work-packages/WP30-decisions.md`, Thu 31 Dec 2026, 14:46, with his choice of 15:00) says how a move's call is replied to and not what an entry is, so WP30-U6 leaves C-B5.22 unchanged and, as the ACE's 14:46 reading provided, the question returns to him.

- **(a) One action in one case: one row of the listing, as today.** *Pros:* the list is the listing, so each entry carries its row's verdict, reasons and plays (C-B5.3), and the filter by role stays the role check (C-B5.22). *Cons:* the list grows with actions times running cases and changes whenever a case starts, moves or ends; each fetch costs one listing, which calls the oracle for every estimated row (C-B5.4). *Cost:* C-B5.22 gains a sentence for the entry and one for the cost of a fetch, and C-B5's Version is raised; no `spec/` symbol changes; the pins stay. *Closes:* what an entry is, at today's cost.
- **(b) An action, with the case as an argument whose range is the listing's cases.** *Pros:* the list is as long as the actor's actions, not actions times cases, and a player picks a case as a value. *Cons:* each fetch still costs one listing with every row's oracle calls; a case's verdict and reasons ride on the argument's range rather than on an entry of their own. *Cost:* as (a), with the entry an action and the case its argument. *Closes:* what an entry is, with a shorter list at today's cost.
- **(c) An action the actor's roles hold, from the declarations alone; the rows with their verdicts are a separate call, which alone calls the oracle.** *Pros:* a fetch reads no case and calls no oracle, and changes only when the roles or the declarations change; the oracle's cost is paid only when a player asks for the rows. *Cons:* the list shows actions that the state check refuses in every case, and seeing what is admissible takes a second call; the list is no longer the listing, so its filter is a reading of the grants that a test must hold equal to the role check. *Cost:* C-B5.22 is rewritten and C-B5.3's relation to the list stated, C-B5's Version raised; `spec/logical/listing.py` gains the role-only list; a new test compares the list with the grants; the glossary's *listing* entry may change, which is his to rule. *Closes:* what an entry is, and the oracle's cost of a fetch.

| Option | Entries | Oracle calls per fetch | Verdicts in the list | Clauses | `spec/` |
|---|---|---|---|---|---|
| (a) | actions times cases | every estimated row | yes, per entry | C-B5.22 | none |
| (b) | actions | every estimated row | yes, in the argument's range | C-B5.22 | none |
| (c) | actions | none | no; the listing gives them | C-B5.22, C-B5.3 | `listing.py` |

## 2. By what does a player read an execute action's answer later?

Open because his choice of 15:00 on 8.4 has an execute replied to with its decision and without the oracle's answer, which a later query reads (C-B5.37), while no clause says by what the query finds it, and C-B5.2 and C-B4.4 keep nothing of the caller between calls.

- **(a) The reply carries the request's sequence index, and reading the rig's state shows the answer under it.** *Pros:* every sequenced request has an index (C-B5.33), so every execute's answer can be read, with or without an identity; an index is no actor, so nothing of the caller is kept. *Cons:* reading the rig's state passes no role check (C-B5.5), so any identified caller who holds the index reads the answer; a lost reply loses the index; the working state holds answers, which needs a rule for how long. *Cost:* C-B5.37 (the index in the reply), C-B5.5 (the rig's state shows answers) and C-B5.16 (the working state holds them), C-B5's Version raised; `spec/functional/base.py::Reply` gains the index; one new test. *Closes:* the key, for every execute.
- **(b) The reply carries the move's identity, where the caller gave one.** *Pros:* the caller knows the key before it sends, so a lost reply loses nothing; the identity is scoped to its actor and case (C-B5.26), so only that actor, identified anew at the query (C-B5.2), reads the answer. *Cons:* an execute sent with no identity has no answer a player can read; the answer is kept only for the identity's span (C-B5.36), which with nothing declared lasts while its case is held. *Cost:* C-B5.37, C-B5.36 (the answer is kept with the spent identity) and C-B5.5 (a case read shows it by actor and identity), C-B5's Version raised; `HeldState` keeps answers by identity; one new test. *Closes:* the key, for executes sent with an identity.
- **(c) The answer is read only through the ledger's events.** *Pros:* no new key, query or working state: the answer is recorded with the resolution that takes it, and who reads the ledger is left to the store the ledger slot names. *Cons:* the answer is readable only where the ledger slot names its event (C-B5.18); none of the five operations reads the ledger (C-B5.1), so the player reads it outside the adapter, and must still find its own request's event by a key the event carries. *Cost:* C-B5.37 and C-B5.18 (the answer's event) and C-P4's Interface (the ledger slot may name it), each Version raised; `spec/functional/base.py::Event` gains the answer's kind; one new test. *Closes:* where the answer is kept, not how a player finds its own.

| Option | Key | Without an identity | Who else reads it | Held in working state | Clauses |
|---|---|---|---|---|---|
| (a) | sequence index | yes | any identified caller with the index | yes | C-B5.37, C-B5.5, C-B5.16 |
| (b) | the move's identity | no | none but its actor | for the identity's span | C-B5.37, C-B5.36, C-B5.5 |
| (c) | a key in the event | yes, where the event is logged | whoever the ledger's store lets read | no | C-B5.37, C-B5.18, C-P4 |

## 3. Where does the fourth improvement-rule form compose outside moves settled in their own resolution?

Open because his ruling on 8.6 (14:46) has a fourth-form rule's bound compose along a batch, while the text claims it only for moves settled in the resolution that judges them (C-B5.35, C-P4.13; the ACE, 15:02), which leaves two cases: a move with nothing to write, applied at admission and never meeting the stale test, and a move applied later by its receipt (C-B5.27, his ruling 4.5).

- **(a) The guarantee stops there, as the text now says.** *Pros:* nothing more to build, and no move waits longer or reads another state. *Cons:* a batch holding a no-write fourth-form move, or a move settled by a later receipt, can change the potential by more than the sum of the bounds. *Cost:* nothing beyond WP30-U6's text. *Closes:* neither case.
- **(b) A fourth-form move waits until the batch's earlier queued moves settle.** *Pros:* its judgement again at actuation then sees every earlier move as applied or stale, with no new judgement added. *Cons:* the base bounds no wait (C-B5.30), and a receipt declined as deferred leaves a move queued (C-B5.27), so the move can wait until the bound provisioned under his 8.3 ruling (12:58, as the ACE read it) expires and reads cannot be determined; moves actuate in sequence order (C-B5.35), so the batch's later moves wait too. *Cost:* C-B5.35 gains the wait and C-P4.13 its claim, both Versions raised; `spec/functional/base.py::settle` and `decide` hold the move while the batch's earlier moves are queued; one new test with a delayed receipt. *Closes:* the move applied by its receipt.
- **(c) Under the batch's state, a fourth-form move with no write is judged at its decision against the state the earlier moves left.** *Pros:* such a move meets its bound against what the earlier settled moves applied, with no wait. *Cons:* such a move reads another state than the rest of its batch, a second exception to the batch's one state; it can be refused where the batch's state would admit it; an earlier move still queued is not yet in the state it reads. *Cost:* C-B5.35 and C-P4.13 each gain a sentence, both Versions raised; `spec/functional/base.py::decide` reads the earlier moves' state for such a move; one new test. *Closes:* the move with nothing to write.
- **(d) (b) and (c) together.** *Pros:* the bound composes along the batch for every fourth-form move. *Cons:* those of (b) and (c) together. *Cost:* (b)'s and (c)'s, in the same two clauses; two new tests. *Closes:* both cases.

| Option | No-write move | Move applied by receipt | Waits on receipts | Clauses | `spec/` |
|---|---|---|---|---|---|
| (a) | open | open | no | none | none |
| (b) | open | closed | yes | C-B5.35, C-P4.13 | `settle`, `decide` |
| (c) | closed | open | no | C-B5.35, C-P4.13 | `decide` |
| (d) | closed | closed | yes | C-B5.35, C-P4.13 | `settle`, `decide` |
