# WP35: observations, traded at S

Findings outside a unit's bound, recorded under the ACE's call of Fri 01 Jan 2027, 09:24 (`WP35-decisions.md`): each gives its reach on the one-validator localhost rig and is traded at WP35-S, not cut into another unit, unless it breaks a requirement.

| # | Found by | Observation | Reach on the rig | Traded at |
|---|---|---|---|---|
| O-1 | C7g's fresh review (fixed in C7e's round, `c7c77b13d`) | A clock item whose `at` is infinite, or at least about 1.8e299, makes `round(at * 1e9)` raise OverflowError in `C5App`'s ProcessProposal. Malformed `at` values raised errors before C7g as well. | None: only a byzantine proposer could send one, and the rig has one validator, our own. | **Moved to C7e's review round** (the ACE's call after C7e: a crash where a rejection belongs is a defect, whoever can reach it) |
| O-2 | C7h's fresh review | `C5App` reads the clock item's `at` before the oracle is asked, not after, so the instant can precede its answers by up to the job's bound. Both phases and replay agree, since `at` is committed. | None: harbour's oracle is synchronous and in process. | S |
| O-3 | C7h's fresh review | `C5App` takes no file argument and each app gets a fresh rig's file, so a restarted process does not reload `held`; a CheckTx record held but not yet linked at a crash is never proposed again. It predates C7h; the test simulates the reload by assignment. | None in the runs: no process restarts mid-run, and the replay app starts on the stored blocks with nothing held. | S |
| O-4 | C7h's fresh review | The retag signs whatever `held` holds from the rig's file without checking the original tag; the file is the only check on held records. | None: the file is in the rig's own temporary folder. | S |
| O-5 | C7h's fresh review | The retag no longer consults `seen` and relies on linked records leaving `held`. If `held` held a linked nonce (a reload without a replay), the proposer's own ProcessProposal would reject its block as resent at every round. | None: `held` is reloaded only at construction, and the handshake replays from height 0 before any proposal. | S |
| O-6 | C7e's fresh review | `RECORD` checks that a record's `kinds` and `names` are lists, not what they hold. | None: only the key holder can sign a refusal. | S (fix); **fixed in C8d** |
| O-7 | C7e's fresh review | A request's `until` is checked with `isinstance(int)`, so a bool passes. | None: only the key holder can tag a request. | S |
| O-8 | C7e's fresh review | An undeclared action in another proposer's block is resolved at its index (code 0) rather than rejected, although C-B5.29 refuses it at entry. | None on the rig: only a second validator's block reaches it. | S |
| O-9 | C8 | `spec/`'s `settle` raises KeyError for a queued assessment: its receipt names the case of none, and it reads that case's position, which the held state never has. | Every assessment through the worker, where each move is queued (review desk's three); C8's harness gives it a position of none for the call. The base meets it only with an unreachable assessment and a late receipt, which no sequence sends. | S |
| O-10 | C8's fresh review | FinalizeBlock trusts the proposer's `changed`; ProcessProposal could recompute it from the records' tokens and the committed cursor, with no sensor read, and reject one that leaves out a moved record. | None with one validator. | S |
| O-11 | C8's fresh review | The proposer's bound is a count of tries (3), not a time budget under `timeout_propose`; blocking tries could miss the round. | None: the emulated adapter answers at once. | S |
| O-12 | C8's fresh review | `Carrier.tagged_only` (C7f) checks `_past` before the forged check, so a pooled request with a non-int `until` would raise in PrepareProposal. | None: CheckTx refuses such a request first at every node, so no pool holds one. | S (fix); **fixed in C8c** |
| O-13 | C8's fresh review | An attachment value of the wrong type (a text gauge, say) reaches the game's guards unchecked. | None with one validator. | S; `_valued`'s crash on a gauge of `10**400` **fixed in C8e** |
| O-14 | C8b's fresh review | The carried write values are an event attribute only, in neither the results hash, the log nor the app hash, so a replay's "same" does not cover them (as WP33's other C-B1.15 fields). | None: they are deterministic. | S |
| O-15 | C8b's fresh review | `logged` is working state outside the app hash; it grows with back-to-back stray receipts until the next request and puts earlier indexes' entries in that request's outcome. | A client flooding stray receipts grows memory, bounded by the next request; the replay is the same. | S |
| O-16 | C8b's fresh review | The stray path gives the ledger rule empty positions and observation, so a game whose unmatched-receipt rule reads them would log none. | None of the games. | S |
| O-17 | C8b's fresh review | `spec/`'s stock gauging: the `tracked` guard does not cover `stamp`, which the harvest update reads, and the emulated base's actuator raises KeyError on a silent stamp. | The `silent stamp` injection only; the engine side now carries values as none (C8b's round). | S; a `spec/` input for phase 4 |
| O-18 | S2's fresh review | Mixed-type attachment keys pass `Worked.process_proposal`, which checks only that they hash; `sorted` then raises TypeError in FinalizeBlock (`c8.py` 148-149). | A second validator's block only. | fixed in C8d |
| O-19 | S2's fresh review | An attachment not directly before its request makes `replay_g.Proposed.process_proposal` call `.get` on a bool; the AttributeError escapes `Worked`'s except, so ProcessProposal crashes. | A second validator's block only. | fixed in C8d |
| O-20 | S2's fresh review | `C5App` accepts `{"outside": {"bay": 5}}` at CheckTx; FinalizeBlock then raises AttributeError (`c5.py` 173-175). | A client on the rig. | fixed in C8d |
| O-21 | C8e, on the way to the overflow | An attachment whose `stamp` is far below the index (`-10**400`) makes stock gauging's `carried` (`sequences/stock_gauging.py`, drawn from `tests/contract_examples/stock_gauging.py`) loop once for each resolution between the stamp and n: FinalizeBlock does not return, and the node halts. A stamp is a fact of the game, not a reading's index or source instant. | A client, on the one-validator rig: a `record` request carrying a large negative stamp, then a harvest, whose FinalizeBlock grows with the span (0.81 s at `-3*10**6`; C8f's review); and a second validator's attachment. | C8f traded it. **(a)** A bound on an attachment's stamp at ProcessProposal: it stops the halt on the rig, but it is not contract-true. The base cannot know which fact is a stamp. C-B1.12 lets the system of record's values overwrite the facts their update names, unjudged. A late reading (C-P4.9) is a reading whose source instant falls in a closed batch under source-time closing, a ledger slot rule, not a fact's value; and C-B5.34's index is the rig's sequence, and no record's value is an index. **(b)** The game's update bounds its own span (a stamp after n, or more than a declared span before it, raises, so `ex.supplied` makes it a code failure and the harvest is refused, as a level of `10**400` already is): contract-true and a few lines, but it is the example's code, so both copies change and each game guards its own loops. **(c)** A bound on the time of the base's call into a game's code: it closes the class for every game, but a wall-clock bound is not deterministic across validators (one may time out where another does not), so it needs a deterministic budget; a base change, the ACE's. **(d)** Accept, with its reach. **Pick: (b)** as a phase 4 input for the example and the harness together, with **(c)** sent to the ACE as the wider finding; no node change now. **Applied in the harness in C8j** on the ACE's call of 14:55 (`WP35-decisions.md`): the harness's copy (`coverage/sequences/stock_gauging.py`) refuses a stamp outside 0 to n, the resolutions the run has taken (`matrix-c8j.md`); the contract example's copy stays the phase 4 input, and the bad-stamp input is a known difference against the base. |
| O-22 | C8e's property test | A receipt whose `says` is a list or an object raised TypeError in WP33's `fishery_app.decode`, through `carrier.item`, at CheckTx and ProcessProposal, and in `C5App`'s PrepareProposal. | A client. | **fixed in C8f** |
| O-23 | C8e's property test | A signed request whose `roles` is not a list raised TypeError in `Carrier._identify` at FinalizeBlock, and in `Worked`'s PrepareProposal copy; roles that are not text (`[[1]]`) raised at FinalizeBlock on tender, gating and the review desk, which `attested`'s roles-of-text line refuses. | The key holder alone. | **fixed in C8f** |
| O-24 | C8e's property test | A signed request with no `actor` or no `roles` raised KeyError in `Carrier.carry` at FinalizeBlock. | The key holder alone. | **fixed in C8f** |
| O-25 | C8e's property test | A signed request whose `actor` is not text raised TypeError in WP33's `worker_app` event attribute, in `Worked`'s PrepareProposal copy and FinalizeBlock. | The key holder alone. | **fixed in C8f** |
| O-26 | C8e's property test | A signed request whose `case` is a list or an object raised TypeError in harbour's game code at FinalizeBlock; CheckTx refused it (code 2). | A second validator's block, with the key's tag. | **fixed in C8f**; C8f's review moved the check from `attested` to `_forged_tx`, so a client's such case is intake's again (code 2, its record held), not code 5 |
| O-27 | C8f's fresh review | A line of the rig's file that is not an object (`[1, 2]`, `"x"`) raised in every PrepareProposal (`carrying`) and in FinalizeBlock on any committed record; a held object with no `nonce` raised KeyError in FinalizeBlock. | As O-6: whoever can write the rig's file, through O-4's retag. | **fixed in C8f's review round**: only objects are held, and a held record's nonce is read with `get` |
| O-28 | C8f's fresh review (F4) | On `C5App` with the clock item and harbour's oracle, a survey whose `depth` is text passes CheckTx; the proposer's `_ask` caught only TimeoutError, so the oracle's TypeError raised in every PrepareProposal while the survey was pooled; a warm ask of `10**400` raised OverflowError the same way. | A client: one signed survey request through entry. | **fixed in C8i**: `_ask` reads an oracle that cannot say (`ex.CANNOT_SAY`: at the bound, or unreached, as a ConnectionError) as no answer, so cannot be determined (C-B2.5, C-K7.5; the fresh review of C8i and C8k), and carries any other raise as `{"raised": ...}` in the clock item, and `_hook` raises it at FinalizeBlock, where `supplied` types it a code failure (C-B2.5). A proposer could put that answer for any execute, as it can put none (the bound) or a wrong answer today; an oracle whose answer is an object with the one key `raised` would read as a failure |
| O-29 | C8i's widened property test (the explorer, seed 30, case 34) | On `C5App`, a receipt whose `case` is an object or a list passes CheckTx and is finalized; the next request resolved on that application raises TypeError (unhashable) in the base's `settle`, at FinalizeBlock, on every validator. | A client: one unsigned receipt, then any request, such as a harvest. | **fixed in C8k**: `C5App._formless` holds a receipt's case to text or none, so CheckTx refuses it (code 1), PrepareProposal leaves it out (`_forged_tx`) and ProcessProposal rejects it, with or without the clock item. `Worked` reads no receipt case (WP33's one case), so it admits such a receipt as before and nothing raises |

## The trade (WP35-S2)

Each observation from O-2 to O-20 is traded here, on the ACE's call of 09:24, against WP35's requirements and the contracts it cites. There are three options: fix it now in the harness, as a new unit; accept it, with its reach on the one-validator localhost rig (R-10); or carry it as a phase 4 input. O-1 was fixed in C7e's round. Under the ACE's rule (09:55; the PM's row of 09:56), a crash where a rejection belongs is a defect and is fixed, even where only a second validator can reach it. Each observation was checked against that rule. O-6, O-12 and O-18 to O-20 are such crashes in the harness (O-6 and O-18 to O-20 found by S2's fresh review). O-9 and O-17 are raises in `spec/`, outside WP35's writes (the scope's Not), and are listed as base defects in `notes/mission-3/research/mitigations/README.md`, section 8. The 09:56 row records O-2 to O-5 as not crashes. O-21 to O-29 were traded in their rows as they were found, each crash fixed under the 09:55 rule; the second Picks line sums them.

**Picks:** fix, 5 (O-6, O-12, O-18 to O-20); phase 4 input, 8 (O-4, O-5, O-8, O-9, O-10, O-11, O-13, O-17); accept, 6 (O-2, O-3, O-7, O-14, O-15, O-16).

**Picks, O-21 to O-29** (each traded in its row, after S2): fix, 8: O-22 to O-26 in C8f, O-27 in C8f's review round (`6483ce2bb`), O-28 in C8i and O-29 in C8k; O-21, pick (b), applied in the harness's copy of stock gauging in C8j (the ACE's call of 14:55), the contract example's copy a phase 4 input (`notes/mission-3/research/mitigations/README.md`, section 7, item 19). **Over O-2 to O-29:** fix 13, phase 4 input 8, accept 6, and O-21 both, in the harness and at phase 4. With O-1, fixed in C7e's round, every observation has its pick and every fix its unit.

### O-2, the clock item's instant before its answers (C-B2.6; C5's stand-in)

- **Fix:** `C5App` reads `at` after the oracle answers. *For:* the instant follows what it carries. *Against:* it changes a stand-in that both phases and the replay already agree on, since `at` is committed.
- **Accept:** no reach: harbour's oracle is synchronous and in process. *For:* no line depends on the offset, and the comparison and the replay hold (R-1). *Against:* a slow oracle would show the offset, up to the job's bound.
- **Phase 4 input:** the engine's clock item states which instant it carries. *For:* that is where it is built. *Against:* it adds an item that has no reach.
- **Pick: accept.** The instant is in the block, so determinism holds, and C5's application is the clock item's stand-in (the matrix's C-B2.6 row), not the engine's build.

### O-3, `C5App` does not reload `held` on a restart (C-B5.29, C-B3.8)

- **Fix:** `C5App` takes the rig's file, as the carrier does. *For:* a held record outlives a crash there too. *Against:* no run takes that path.
- **Accept:** no reach: no process restarts mid-run, and the replay application starts with nothing held. *For:* the carrier reloads `held` (C7h), and M3's proof runs two restart sequences (`refusals.md`). *Against:* C5's application alone would lose a held record at a crash.
- **Phase 4 input:** the engine's intake keeps the file for every application. *For:* phase 4 builds one application. *Against:* it adds nothing: M3's design already writes the record to the rig's file before the reply (`refusals.md` §4).
- **Pick: accept,** for those reasons: a harness code defect accepted under the 09:24 bound, since it is not a crash (09:55).

### O-4, the retag trusts the rig's file (C-B5.2, M7a's entry; C7h)

- **Fix:** check a held record's first tag before tagging it again. *For:* the file stops being a way to get a record signed. *Against:* a harness fix would not carry over to the engine.
- **Accept:** no reach: the file is in the rig's own temporary folder. *Against:* whoever can write that folder can have a refusal record tagged, though a record moves only the head of the chain of no case.
- **Phase 4 input:** the engine's intake checks a held record's tag before it tags it again. *For:* the engine inherits the retag from M3's record and C7h. *Against:* one more input.
- **Pick: phase 4 input.** It has no reach on the rig, but the file's trust is the engine's to state.

### O-5, a linked nonce in `held` (C-B5.29; C7h)

- **Fix:** the retag leaves out a held record whose nonce the state holds. *For:* the proposer never rejects its own block. *Against:* no run reaches that state.
- **Accept:** no reach: `held` is reloaded only at construction, and the handshake replays from height 0 before any proposal. *Against:* a reload without a replay would reject the proposer's own block at every round.
- **Phase 4 input:** an engine that reloads without a replay drops held records whose nonce its state holds. *For:* it names when the halt bites.
- **Pick: phase 4 input.** On the rig the handshake always replays first; the engine's restore path is phase 4's.

### O-6, a record's `kinds` and `names` checked as lists only (C-B5.29, C-B3.8)

- **Fix:** `RECORD` checks what the lists hold. *For:* the form is exact all the way down, as C7e made the fields. *Against:* only the key holder can sign a record, and entry writes kinds and names from the base's verdict (`carrier.recorded`, from CheckTx's log).
- **Accept:** no reach. *For:* a key holder could sign any request, so a check on contents bounds nothing. *Against:* a malformed record from a key holder would reach the ledger rule.
- **Phase 4 input:** the engine's record form. *Against:* the same reach as here.
- **Pick: fix; fixed in C8d.** A record with NaN in `names`, signed under the key, is accepted at ProcessProposal, then `_link` raises ValueError in FinalizeBlock (S2's fresh review): a crash where a rejection belongs (09:55), reached through O-4's retag by anyone who can write the rig's file.

### O-7, a bool passes as `until` (C-B5.29's instant)

- **Fix:** compare the type exactly, as `RECORDS` does. *For:* one form for every field. *Against:* it changes no outcome. A bool compares as 0 or 1, so the item is past any real instant and refused `expired` at CheckTx (`carrier.check_tx`).
- **Accept:** no reach: only the key holder can tag a request. *For:* the outcome is already a refusal below byoo's, with no record and no index.
- **Pick: accept.**

### O-8, an undeclared action in another proposer's block (C-B5.29)

- **Fix:** ProcessProposal applies intake's form check, as CheckTx does. *For:* C-B5.29 holds against a proposer that skips CheckTx. *Against:* it needs a second validator, outside R-10, and it repeats intake in a second phase.
- **Accept:** no reach: only a second validator's block reaches it.
- **Phase 4 input:** together with O-10 and O-13, ProcessProposal judges a proposer's block as the node's own intake and reads would. *For:* the three are one design point for several validators. *Against:* the fix waits for the phase that brings validators.
- **Pick: phase 4 input.** It is no crash (the action is resolved at its index, code 0), so the 09:55 rule does not reach it.

### O-9, `spec/`'s `settle` on a queued assessment

- **Fix:** none in the harness, which already gives the call a position of none; the fault is in `spec/`.
- **Accept:** it stands as worked around. *Against:* it would hide a fault of the base.
- **Pick: phase 4 input,** the first base defect (`mitigations/README.md`, section 8).

### O-10, FinalizeBlock trusts the proposer's `changed` (C-B1.4)

- **Fix:** ProcessProposal recomputes `changed` from the records' tokens and the committed cursor, with no sensor read. *For:* it is cheap. *Against:* it matters only with a second validator.
- **Accept:** no reach: with one validator, the attachment's records and `changed` are unchecked values, the bound of R-10, as M5's clock item is (`matrix-c8.md`).
- **Pick: phase 4 input,** with O-8 and O-13.

### O-11, the proposer's bound is a count of tries (C-B1.4; (g)'s cost)

- **Fix:** bound the tries by a time budget under `timeout_propose`. *For:* a blocking adapter could not make a round miss. *Against:* no adapter blocks on the rig.
- **Accept:** no reach: the emulated adapter answers at once.
- **Phase 4 input:** the engine's read budget is a time under `timeout_propose`, set with the adapters it binds. *For:* (g)'s cost already names that wait (`replay.md` §3), and the real adapters arrive at phase 4.
- **Pick: phase 4 input.**

### O-12, `tagged_only` checks the instant before the tag (C-B5.2; the proposal path)

- **Fix:** `tagged_only` checks the tag first, as `peeled` does and as C8's round (A) made C8's ProcessProposal do (`WP35-decisions.md`, 11:46). *For:* a crash becomes the leaving-out that belongs there: one condition moved, with a test. *Against:* no pool holds such a request.
- **Accept:** no reach, not even from a second validator. A node's pool holds only what its own CheckTx passed, and another proposer's block goes to ProcessProposal, which checks the tag first.
- **Pick: fix; fixed in C8c.** It is a crash: `_past` compares a non-int `until` with an int and raises TypeError in PrepareProposal, where leaving the item out belongs. The ACE's rule counts the crash, not the reach (09:55). FinalizeBlock also tests `_past` first, but only on committed blocks, which ProcessProposal has checked tag first.

### O-13, an attached value of the wrong type (C-B1.4's attachment)

- **Fix:** ProcessProposal checks each attached value against the world model's declared type. *Against:* it matters only with a second validator.
- **Accept:** no reach with one validator. The guards and the state check run the game's code inside `spec/`'s `supplied`, which turns a raise into a code failure (`spec/functional/base.py`; C-B5.10); but C8b's `_valued` calls the move update outside it, catching only KeyError and TypeError. The state check runs the same update through `supplied` first, so no end-to-end crash was shown.
- **Pick: phase 4 input,** with O-8 and O-10.

### O-14, the carried write values are in no hash (C-B1.15)

- **Fix:** fold them into the results' data, so the results' hash covers them. *For:* the replay's "same" would cover them. *Against:* a unit for values that follow from the block.
- **Accept:** no reach: they are computed at the request's n over the readings the attachment carried (C8b), as WP33's other C-B1.15 fields are. *For:* a replay recomputes them from committed bytes. *Against:* the replay's "same" claims nothing about them.
- **Pick: accept.** They derive from committed data, as the results do.

### O-15, `logged` outside the app hash (C-B5.34)

- **Fix:** clear it at each block, or hash it. *Against:* a line shows the entries of its call by design (`matrix-c8b.md`).
- **Accept:** the reach is memory, bounded by the next request; the replay is the same. *Against:* a client can grow it, until the next request.
- **Pick: accept.** A harness code defect accepted under the 09:24 bound, since it is not a crash (09:55): it is bounded, it enters no decision, and the replay agrees.

### O-16, the stray path gives the ledger rule no positions or observation (C-B5.34, C-B3.2)

- **Fix:** give the rule the state of play's positions and observation. *Against:* no game's rule reads them.
- **Accept:** no reach in any of the games. *For:* a game whose rule reads them would show a differing line, since each line is compared with the base (R-1).
- **Pick: accept.**

### O-17, `spec/`'s emulated base on a silent stamp

- **Fix:** the engine side is fixed already, in C8b's round (D2). The rest is `spec/`'s.
- **Pick: phase 4 input,** the second base defect (`mitigations/README.md`, section 8), with the ACE's 12:38 call and its correction of 12:46.

### O-18 to O-20, crashes in the attachment and the clock application (S2's fresh review)

- **Options:** accept (O-18 and O-19 reach only a second validator's block; O-20 a client on the rig) or a phase 4 input; each is a crash where a rejection belongs, which the 09:55 rule fixes whatever the reach.
- **Pick: fix, each; fixed in C8d.**
