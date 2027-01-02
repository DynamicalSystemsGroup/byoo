# WP27 — Scope of work: the hookups' and the records' contracts corrected (D-6), batches 4 and 5 applied

| | |
|---|---|
| **Status** | DRAFT (Wed 30 Dec 2026, 14:42, by the scope agent for PM13; revised 14:47 after a fresh review). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP27-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP27-decisions.md` (`ORG.md`; not yet written) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP27-decisions.md`. Inside the package, his review of the contract and glossary text (R-15) is a gate, recorded with its time in `MISSION-3-decisions.md` |
| **Mission** | `MISSION-3.md`: the phase 3 row, D-6, G4, G5, G6, G10, R-15, R-17, R-18. `MISSION-3-decisions.md`, Wed 30 Dec 2026: 14:03 (requests 4 and 5 sent), his rulings of 14:17 (4.1), 14:30 (4.2 to 4.5) and 14:35 (4.6, 5.1, 5.2). `work-packages/MISSION-3-phase-3-breakdown.md` (WP27's line); `notes/mission-3/design/requests/4-hookups.md` and `5-ledger-and-logs.md` as sent (`e2bc5b4d`) |

## Purpose

He has ruled requests 4 and 5: the hookups (a reading's procedure and time, the source as a label, a move's identity, the decision's and the move's state machines, an actuation's unknown status, the oracle's routing) and the ledger and logs (a hash chain, one bounded line per call, the persistence component dropped). This package writes those rulings first as contract and glossary text for his review (R-15), then makes the executable contracts in `spec/` and the pins follow; the map and R-3 to R-9 carry each ruling. `spec/` is the executable specification, not base code, so R-18 is kept.

## Reference commit

| Name | Commit | What it is |
|---|---|---|
| P27 | `345099d8`, the `dev` head this scope is written against | The contracts at C-B1 0.2, C-B2 0.1, C-B3 0.4, C-B5 0.3, C-P4 0.2; `spec/`; the pins of requests 4 and 5; the glossary as amended on 29 and 30 Dec. WP26-U1 (`b0ce2f8f`, his review of 14:37) is not yet merged: it raises C-B1 to 0.3 and C-B5 to 0.4 |
| S2 | `e2bc5b4d` | Requests 4 and 5 as sent at 14:03; the design record reads them at this commit |

## Goals

- **G1. The rulings as contract and glossary text, reviewed before anything follows (R-15; 14:17 to 14:35).** Each ruling is carried by named clauses, Versions raised, and he has reviewed the text before any `spec/`, pin or glossary change lands.
- **G2. The hookups' executable contracts follow the reviewed text (D-6; G4, G6).** A reading's procedure and time, the source as a label, the move's identity, the decision's and the move's state machines, the actuation's status, and the oracle's routing, in `spec/` and checked by the pins.
- **G3. The ledger's and the logs' executable contracts follow (D-6; G5, R-17).** The hash chain with its optional anchor, one bounded line per call, the persistence component dropped, and a test with an emulated log sink that the base keeps no store.
- **G4. The design record kept (D-6).** The ten items of batches 4 and 5 read applied, and the record's checks stay green as Versions rise.

## Non-goals

- Base code (R-18); any dependency; the component trade studies (WP28), including the form of the line, its bound's value, and the hash's byte form.
- Batches 1 to 3, and WP26's blast radius (below); batch 3 (playbooks) is not here.
- Anything the custodian owns: proof of a source, enforcing stronger rules on a hookup, anchoring the ledger, what the machine behind an oracle does, the logs' tooling. The base supports; it requires none of them.
- A timeout for a queued move, a signature on a receipt, a new glossary entry (any is an open decision for him).
- Sending the text to him and recording his review: the ACE's acts. Merges to `main`, tags, releases and settings (the chief engineer's).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The contract text**: the edited clauses of C-B1, C-B2, C-B3 (`bindings.md`), C-B5 (`adapter.md`) and C-P4 (`parts.md`), each with its Version raised, `README.md` section 5's *Stale* row if his review settles it so, and the glossary lines in existing entries, as one reviewable diff (default 1); with a trace table in the unit's report, ruling to clause, which also lists each default (4 to 11) that writes contract text, marked as the ACE's reading | G1 |
| D-2 | **The hookups' executable contracts**: `spec/functional/base.py` (`Read`, `Act`, `MoveResult`, `Reply`, `HeldState`), `spec/functional/byoo.py` (the receipt's input), `spec/logical/binding.py` (`observation`), `components.py` (`advance`), `oracles.py` (`execute`) | G2 |
| D-3 | **The ledger's and the logs' executable contracts**: `spec/functional/base.py` (`Envelope`, `entry`, a chain check, the call's line), `spec/functional/byoo.py` and `spec/logical/components.py` (the persistence component removed; `Custodian`) | G3 |
| D-4 | **The pins as checks**: the fourteen pins of requests 4 and 5 in `tests/contract_examples/`, turned or kept as the map says, with the planted cases of R-3 to R-9 and the emulated sink test | G2, G3 |
| D-5 | **The records**: the design record's ten rows applied and its check reading each request at the commit it was sent; the examples record citing each turned pin | G4 |

**The map** (D-1's starting point; the review may change it) *(default)*:

| Ruling | Against the request's options | Clauses | `spec/` |
|---|---|---|---|
| 4.1 (F3) | (d), and beyond it: a sensor with no declared procedure is refused at assembly (default 8) | C-B1's read call and C-B1.5; glossary *reading* (unchanged) | `Read`, `observation`, a sensor's declared procedure |
| 4.2 (F4) | (a), and beyond it: the contract says the custodian may enforce stronger rules and the base checks no proof | C-B1.5, C-B1.9; glossary *reading* (its spoofing sentence) | none |
| 4.3 (Q2) | (b), and beyond it: the identity optional, used only where intent says so, a refused decision spends none | C-B1's conditional write, C-B1.2, C-B1.7; C-B5.14 to C-B5.16 | `Act`, `advance` |
| 4.4 (RK) | (a) read as two state machines, and beyond it: a queued kind and the queue of admitted moves; *cannot be determined*, *no write* and *actuated* leave the move's kinds; stale reworded to won't do | C-B5's action text, C-B5.11, C-B5.14, C-B5.15, C-B5.16, C-B5.18; README section 5's *Stale* row; glossary *result*, *move* | `MoveResult`, `Reply`, `advance`, `HeldState` |
| 4.5 (X4, X5) | (c), and beyond it: the status named unknown and never pending | C-B1's receipt; C-B5.14 to C-B5.16; glossary *receipt*, *actuation*, *resolution* | `HeldState`, the resolution's input, `MoveResult` |
| 4.6 (Q3) | (a) | C-B2.5, C-B2.7 and a new clause: routing is the whole of the base's hold | `execute` unchanged |
| 5.1 (Q7, X6) | (c), and beyond it: an optional anchor the check accepts | C-B3's envelope, C-B3.8, C-B3.9; C-P4.1, C-P4.4 | `Envelope`, `entry`, a chain check; `LogRule` unchanged |
| 5.2 (F5) | (c), and beyond it: C-B3's store clauses and C-P4.3 move out to the custodian | C-B3.6, .7, .10 to .12 and .15 and C-P4.3 move out; C-B3.5 and .13 are reworded to the pipeline's append; a new clause for the line | `Custodian`, the persistence block and wire |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **The contract text.** Each ruling is carried by the clauses the trace table names; each edited contract keeps its five fields (`README.md` section 2); each new or changed invariant has a trace (the ruling's time) and a test form; each Version rises by exactly one minor over its value at U1's merge base (section 3); no clause makes the base prove a source, require an anchor, or watch an oracle's machine | The unit's diff; a fresh review of the text against the 14:17, 14:30 and 14:35 rows, clause by clause |
| R-2 | **The gate.** Nothing under `spec/`, `tests/contract_examples/`, `docs/vocabulary/` or the contracts lands on `dev` before his review is recorded, and U1 follows WP26-U1's merge; the text merges with the changes he asks for, re-reviewed fresh | `git log --first-parent dev --format='%h %cI %s' -- spec tests/contract_examples docs/vocabulary notes/mission-2/architecture/contracts \| grep ' WP27-'` must show no commit earlier than the review row's time; `git diff <reviewed> <merge> -- notes/mission-2/architecture/contracts docs/vocabulary` shows only the changes he asked for |
| R-3 | **4.1, 4.2.** A reading carries its source (a label), the sensor's declared procedure and the time the sensor took it, beside the resolution index; a sensor declares its procedure and one with none is refused at assembly (default 8); the base checks no proof of a source, and a custodian's stronger rule sits outside it | The two F3 pins turned (two gauges of one stock differ in procedure and in time); the claim check and both F4 pins green; planted: a sensor with no procedure, a sensor that supplies no time |
| R-4 | **4.3.** `Act` gains an optional identity (none by default, so every call without one is a new move, as today); a move with an identity resolves once: a repeat actuates nothing and returns the first move's state; a refused decision spends no identity (default 7) | The retry pin turned (a dropped receipt, then a retry with the same identity: the write counter is one); planted: a repeat with none (a new move), a repeat after a refusal (decided afresh), two cases with one identity |
| R-5 | **4.4.** A decision is admitted, admitted with a warning or refused; a refused decision has no move (no move result, no write, no change to position or queue). An admitted decision's move is applied or queued; a queued move is applied or stale; applied and stale are final. The reply carries the decision and, where there is one, the move's state. The receipt kinds map as default 4 says. The kinds *no write*, *actuated* and *cannot be determined* are not a move's | A transition table in the contract and in `spec/`, and a test that enumerates every state and event and finds exactly those transitions; planted: a refusal makes no move, an applied or stale move meets every event unchanged, an unreachable actuator queues; `git grep -nE 'MoveResult\("(actuated\|no write\|cannot be determined)"' -- spec tests` empty |
| R-6 | **4.5.** An actuation with no receipt has the status unknown, held with its case and readable by a guard as part of the prior state; only a receipt changes it, and a late receipt reaches the held state as an input of a resolution, applying the queued move if it says done, making it stale if it says declined as compensated, and leaving it queued if it says declined as deferred or staged (default 4); nothing names the status pending | The two receipt pins turned (a guard reading the status refuses the second badge; one that does not read it admits it, as the base forces none; a late receipt applies the first badge's move); planted: no receipt ever arrives (stays unknown, held state grows with unsettled moves only); `git grep -inw pending -- spec ':!spec/functional/gds_bridge.py' tests` has no hit |
| R-7 | **4.6.** An oracle's answer is never a reading or an observation and is wired to no actuator, and the contract says that is the whole of the base's hold | A test over the functional wiring finding no path from an answer to the observation or the actuator; `execute`'s answer has a type that is not `Read`; a planted binding that offers an oracle as a sensor or an actuator cannot be built, or is refused by the assembly check that exists at P27 (no new refusal is added) |
| R-8 | **5.1.** Each entry carries its predecessor's hash (none for a case's first), covered by its own hash (default 10); a check over a list says whether each entry links to the one before, and takes an optional anchor, a hash the custodian holds, which the base never requires or stores | The five Q7 pins turned (a dropped entry before the last, a repeat, a reorder and a remade entry but the last are shown); the altered-entry pin green; planted: a remade last entry and a dropped last entry are not shown without an anchor and are with one |
| R-9 | **5.2.** The base has no persistence component: `Custodian` holds the identity and the ledger's pipeline, and the pipeline's entries are as before; for each of the five operations the base gives exactly one line, bounded in length, with no value and no credential (default 9); the base keeps no log store | `git grep -niE 'verbose persistence\|persisting hookup\|def persist\b\|\.persist\b\|persist=\|S_chi\|S_χ' -- spec tests` empty; the ledger examples' entries equal those at P27; the emulated sink test (mission R-17) over a refused and an admitted call of each operation; planted: a secret value in a call is absent from its line |
| R-10 | **The glossary.** Only lines in existing entries (*result*, *move*, *actuation*, *receipt*, *reading*, *resolution*), and the crosswalk definitions that repeat them, as his review approves; no entry added or removed; *identity* stays a player's, the move's identity being named in *move* | `tests/scripts/test_glossary_rulings.py`; `git diff --stat docs/vocabulary`; the review row |
| R-11 | **The records.** F3, F4, Q2, RK, X4, X5, Q3, Q7, X6 and F5 read applied in the design record at the end; the check reads each request at the commit it was sent; the examples record cites each turned pin by its new name | `tests/scripts/test_design_record.py` with a planted case for each reading; `tests/scripts/test_examples_record.py` |
| R-12 | **Bounds and method.** The diff stays in the blast radius and holds no base code (R-18); `uv.lock` unchanged; the glossary's words, none of its section 8, and no new hit of WP23's four renamed words, so no new kept row; the chief engineer quoted nowhere; test first, red before green; units of about 600 hand lines or fewer, each reviewed fresh; no AI attribution; synthetic | `git diff --stat`; `uv lock --check`; `scripts/check.sh`; `tests/scripts/test_vocabulary_renames.py`; `tests/scripts/test_pruning_list.py` (each deleted test file has a row); the units' pasted runs; `git log` |

## Definition of good

- He reads one diff and sees the two state machines, each transition and each ruling in the clauses it changes, beside the clauses it leaves.
- A custodian can secure a hookup more strictly, anchor the chain, and build its logging from the lines alone, with byoo changing none of it.
- WP28 reads the hookup and ledger contracts as settled.

## Definition of good enough

- His review of D-1 recorded with its time; five contracts edited, each Version raised; R-2's log shows no gated path on `dev` before that row.
- The ten design-record rows applied; `test_design_record.py` and `test_examples_record.py` green.
- `uv.lock` unchanged; `test_glossary_rulings.py` green and no glossary entry added or removed; a fresh review bounded to R-1 to R-12 and a fresh vocabulary review find no open defect; `scripts/check.sh --full` and CI on `dev` green.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above.

## Suggested units (the PM's call after approval; not a requirement)

- **U1** (after WP26-U1 merges): the contract text and glossary lines (D-1) on its branch; a fresh review; the ACE sends the diff; his changes made and re-reviewed; merged after his recorded review.
- **U2**: 5.1, the chain (`Envelope`, `entry`, the check, the tender pins). **U3**: 4.1 and 4.2 (`Read`, the sensor's procedure and time, `observation`, the F3 pins). **U4**: 4.4, the two machines (`MoveResult`, `Reply`, `advance`, the forced examples). **U5a**: 4.3, the move's identity (`Act`, `advance`, the retry pin). **U5b** (after U4 and U5a): 4.5, the unknown status, the queue and the late receipt (`HeldState`, the receipt input, `Belief`'s field, the receipt pins).
- **U6**: 4.6, the routing check. **U7a, U7b**: 5.2, the persistence component removed (about 50 files, split at the 600-line bound: the specification first, then the examples and tests). **U8** (after U7b): the call's line and the sink test. **U9** (last): the ten rows applied; the fresh reviews of R-1 to R-12 and of the vocabulary.
- U2 onward wait on his review, which sits in one sitting with WP26-U1b's and WP29's text: that sitting is the package's critical path.
- Each spec unit merges after WP26's last unit on a file it shares (default 14).

## Blast radius

Writes: `notes/mission-2/architecture/contracts/` (`bindings.md`: C-B1, C-B2, C-B3; `adapter.md`: C-B5; `parts.md`: C-P4; `README.md` section 5's *Stale* row only if his review so settles); `docs/vocabulary/glossary.md`, `crosswalk/crosswalk.ttl` and `crosswalk.md` (the lines his review approves); `spec/functional/base.py`, `byoo.py`, `influence.py`, `spec/logical/binding.py`, `components.py`, `oracles.py`, `resolution.py`, `clock.py`, `figures.py`, `spec/physical/component_map.py`, and the files under `spec/*/examples/`, `tests/functional/`, `tests/logical/`, `tests/physical/` and `tests/support/` that a changed symbol forces (every sensor, every move result, every `Custodian`), each listed in its unit's report (default 12); `tests/contract_examples/` (dock gate, fishery, tender, their tests); `notes/mission-3/examples/README.md` (the test cells of turned pins); `notes/mission-3/design/README.md` (status and Version cells), `requests/4-hookups.md` and `5-ledger-and-logs.md` (Version cells, only while unsent) and `tests/scripts/test_design_record.py`; `work-packages/WP18-pruning-list.md` (rows for the deleted test files only); the PM's records (`work-packages/WP27-*.md`, `board.md`, `INDEX.md`, `briefs/`). Shared with WP26 and edited only as named, after its unit on them merges: `observation` (U3 sets two `Read` fields) and `Belief` (U5b adds one field that carries the actuation's status). Not: C-P1 to C-P3, C-P5, C-K1 to C-K6, C-B4; WP26's clauses (C-B1.12, C-B5.4, C-B5.8, C-B5.9, C-B5.24); `Condition`, `Roles`, `Metric`, `rule_holds`, `state_check`, `role_check`, `listing.py`; `MISSION-3.md`; the decisions files other than `WP27-decisions.md`; `pyproject.toml`, `uv.lock`, `.github/`.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **Where the text lives:** a later revision, in place in `contracts/` on U1's branch, after WP26-U1 merges (his review of that text is recorded at 14:37, so WP27 cannot join it); C-B1 0.3 to 0.4, C-B5 0.4 to 0.5, C-B2 0.1 to 0.2, C-B3 0.4 to 0.5, C-P4 0.2 to 0.3. It may go to him in one sitting with WP26's batch 2 and 3 text, as a separate diff with its own gate. *(default)*
2. **The glossary lines go to him with the contract text**, since the glossary changes only by his ruling; no new entry is proposed. *(default)*
3. **The map** above, as D-1's starting point. *(default)*
4. **The state machines.** Decision: admitted, admitted with a warning (the warnings it carries), refused. Move: applied, queued, stale. A write's receipt reads: done is applied; a mismatch is found stale (default 5); declined with the declared outcome deferred or staged is queued, with compensated is found stale (default 5); unreachable or no receipt is queued, the actuation's status unknown. A move with nothing to write is applied. *Cannot be determined* stays an answer of an adapter and a guard, never a move's kind. Shown to him explicitly. *(default)*
5. **Stale** is reached only from queued: a move whose stale test fails at actuation, or whose write is declined as compensated, is queued and found stale in the same resolution. The reply carries the final kind. README section 5's *Stale* row is reworded to say it is a move's final state and no refusal. Shown to him explicitly. *(default)*
6. **The queue and the receipt's input.** Queued moves are held per case in the rig's working state; the base sets no timeout (a game may give up by a guard that reads the unknown status); a late receipt is an input of a resolution (request 4.5 (c)), and the working state grows only with unsettled moves (C-B5.16). Shown to him explicitly. *(default)*
7. **A move's identity** is scoped to the case, named only inside *move* in the glossary (*identity* is a player's), and a refused decision spends none. *(default)*
8. **A sensor declares its procedure**, a name; one with none is refused at assembly as a conformance finding, as C-P3.3 refuses a missing range; every example sensor gains its procedure. Shown to him with D-1. *(default)*
9. **The call's line** is a pure function beside `entry`, not a block, since a call may be a query and a resolution is a move's; it holds the time, the operation, the case, the result's kinds and the entry's hash where there is one, never a value or a credential. The bound's value and the byte form are WP28's. *(default)*
10. **The chain** runs per case in resolution order; the pipeline, which the custodian binds, supplies each predecessor's hash, so the base keeps no head. The anchor is the head's hash, passed to the check. *(default)*
11. **What leaves C-B3 and C-P4:** C-B3.6, .7, .10 to .12 and .15 and C-P4.3 move to the custodian's tooling and are listed as moved, not deleted; C-B3.5 and .13 are reworded to the pipeline's append; C-B2's new clause reads *oracle* in the glossary's sense, and its title is not changed. *(default)*
12. **Forced files:** examples and tests that a changed symbol forces are in the radius, each listed with its reason in the unit's report; a test file whose subject is the dropped persistence component is deleted, not rewritten, with a row in `WP18-pruning-list.md`, its disposition following the list's "How a row is written"; one fresh check says the component is gone. *(default)*
13. **WP23's kept rows:** the new text uses the glossary's words and none of *deployment*, *measurement*, *fitting* or *trajectory*, so no kept row is added. *(default)*
14. **The sequence:** U1 after WP26-U1; each spec unit after WP26's last unit on `base.py`, `components.py`, `binding.py` or `oracles.py` that it shares; U4 before U5a before U5b, U7a before U7b before U8. WP27's edits to a file WP26 or WP29 also edits (the contracts, the glossary and crosswalk, `tests/contract_examples/fishery.py` and its test, the spec examples, the design record's files) come after WP26's last unit on that file, and a merge conflict is resolved in WP27's unit. *(default)*

## Open decisions (for the supervisor)

None. Every ruling WP27 applies is recorded (14:17, 14:30, 14:35). Defaults 4 to 11 write contract text as the ACE's readings and go to him in D-1's trace table (4 to 6 explicitly), so his review settles them without an open decision here.
