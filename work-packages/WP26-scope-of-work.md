# WP26 — Scope of work: the declaration's contracts corrected (D-6), batch 1 applied

| | |
|---|---|
| **Status** | DRAFT (Wed 30 Dec 2026, 13:41, by the scope agent for PM12; revised 13:54 after a fresh review and a drift check; two lines amended 14:01 by PM13: R-9's sent request, default 4 shown explicitly). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Repository** | `DynamicalSystemsGroup/byoo`, on `dev`; this document is `work-packages/WP26-scope-of-work.md` |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP26-decisions.md` (`ORG.md`; not yet written) |
| **Acceptance record** | The ACE's acceptance under the same mandate, in `WP26-decisions.md`. Inside the package, his review of the contract text (R-15) is a gate, recorded with its time in `MISSION-3-decisions.md` |
| **Mission** | `MISSION-3.md`: the phase 3 row, D-6, G4, G5, G6, G10, R-15, R-17, R-18. `MISSION-3-decisions.md`, Wed 30 Dec 2026: 10:46 (the breakdown), 12:02 (request 1 sent), his rulings of 13:10 (1.2, 1.3, 1.4) and 13:33 (1.1), and his clarification of 13:34. `work-packages/MISSION-3-phase-3-breakdown.md` (WP26's line); `notes/mission-3/design/requests/1-declaration.md` as sent (`af18d1ab`) |

## Purpose

He has ruled request 1, the game's declaration. A game's world model declares three updates, what a move does to the facts, the forecast by the laws of motion, and how an observation bears on the facts, each possibly empty; the base applies moves and observations as they come and runs a forecast only where a check asks; each change carries its kind; uncertainty is the game's (1.1). A guard reads the prior state, the move's parameters and the posterior state (1.2); it answers true, false or cannot be determined, with an optional reason, and what follows from cannot be determined is not fixed in the guard (1.3); a grant names an action and may name a role and a stage (1.4). His clarification keeps one capability without a name: a game can still build a Kalman-style estimator over the three updates. This package writes those rulings first as contract text for his review (R-15), then, after it, makes the executable contracts in `spec/` and the pins follow, and proves the capability by a test. `spec/` is the executable specification, not base code, so R-18 is kept. Batches 2 and 3 join by amendment once ruled (default 12).

## Reference commit

| Name | Commit | What it is |
|---|---|---|
| P26 | `57d73738`, the `dev` head this scope is written against | The contracts (WP23's renames merged), `spec/`, the ten pins of request 1, the glossary as amended on 29 and 30 Dec |
| S1 | `af18d1ab` | Request 1 as sent at 12:02; the design record reads request 1 at this commit (this scope's R-9) |

## Goals

- **G1. The rulings as contract text, reviewed before anything follows (R-15; 13:10, 13:33).** Each ruling is carried by named clauses, with Versions raised, and he has reviewed the text before any `spec/`, pin or glossary change lands.
- **G2. The executable contracts follow the reviewed text (D-6; G4, G5, G6).** `spec/` and the pins check the ruled behaviour.
- **G3. The estimator stays implementable, unnamed (13:34).** A test builds one over the declarations and the recorded kinds; neither the glossary nor the base names it.
- **G4. The design record kept (D-6).** Batch 1's items read applied, and the record's checks stay green as Versions rise.

## Non-goals

- Base code (R-18); any dependency; the component trade studies (WP28).
- Batches 4 and 5: C-B1's reading and receipt clauses, C-B2, C-B3, C-P4, C-B5.14 to C-B5.16 (WP27). C-B1 is edited here only where an observation enters the state of play.
- Batches 2 and 3 until the ACE's amendment admits them (default 12).
- An estimator, anything that combines the updates, or any form of uncertainty in the base; a new glossary entry.
- The breakdown's new coupling contract is dropped from WP26: 1.3 kept the third value and its reason on the guard, so Q8 closes without one; the coupling slot's own contract (D-6, mission R-7) is the ACE's call at the breakdown's next revision. Q8's row, of kind new, reads applied with no new contract.
- Sending the text to him and recording his review: the ACE's acts.
- Edits to `notes/mission-3/design/` or `tests/scripts/test_design_record.py` while WP25-F holds them.
- Merges to `main`, tags, releases and settings (the chief engineer's).

## Deliverables

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The contract text**: the edited clauses of C-P1, C-P2, C-P5, C-K1, C-K2, C-B1 and C-B5 in `notes/mission-2/architecture/contracts/` (`parts.md`, `couplings.md`, `bindings.md`, `adapter.md`; and `README.md` section 6 if the review settles it so), each with its Version raised, and the glossary lines in existing entries, as one reviewable diff (default 1); with a trace table in the unit's report, ruling to clause, which also lists each default (4 to 9) that writes contract text against its clause, marked as the ACE's reading, for his review | G1 |
| D-2 | **The executable contracts**: `spec/functional/base.py` (`Belief`, the change's kind), `spec/logical/declarations.py` (`GameDeclaration`, `Action`, `Condition`, `Roles`), `components.py` (`state_check`, `role_check`, the change's kind), `binding.py` (`observation`), `listing.py` | G2 |
| D-3 | **The pins as checks**: the ten pins of request 1 in `tests/contract_examples/`, turned or kept as the map says, with the planted cases of R-3 to R-6 | G2 |
| D-4 | **The estimator test**: a synthetic game and its test in `tests/contract_examples/` (default 11) | G3 |
| D-5 | **The records**: the design record's five rows applied and its check reading each request at the commit it was sent; the examples record citing each turned pin | G4 |

**The map** (D-1's starting point; the review may change it) *(default)*:

| Ruling | Against the request's options | Clauses | `spec/` | Pins |
|---|---|---|---|---|
| 1.1 (Q1) | (c), and beyond it: the observation's declaration, each update possibly empty (an empty move update keeps values from systems of record), the change's kind, and G3 | C-P1 interface and new invariants; C-K2.5, C-K2.7; C-B1 (an observation enters through the world model); C-P1.2, C-P1.4 and the contracts README section 6, for the review to settle: does the move's update sit in the world model, which names no process element (C-P1.4), or in C-K2? | `GameDeclaration`, `Action.values`/`wr`, `observation`, the change's kind | the three Q1 pins turn |
| 1.2 (X7) | (b) and (c) together, over 1.1's move update | C-P2.6; C-B5.4, C-B5.9 | `Belief`, `state_check`, `listing.py` | the quota pin turns |
| 1.3 (F1, Q8) | (b) with the reason optional, and beyond it: the handling left open to a part a binding names | C-P2.5; C-K2.3, C-K2.8; C-B5.9 and a new clause there | `Condition`, `state_check` | Q8 turns; the three F1 pins stay as checks of the default |
| 1.4 (F2) | (a), and beyond it: the role optional as well as the stage | C-K1.1, C-K1.3, C-K1.4 (reversed), C-K1.5; C-P5's interface (the lookup of role and action), C-P5.4, C-P5.5; C-B5.8 | `Roles`, `role_check` | both F2 pins stay as checks |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **The contract text.** Each ruling is carried by the clauses the trace table names; each edited contract keeps the five fields of the contracts README (section 2); each new or changed invariant has a trace (the ruling's time) and a test form; each Version rises by exactly one minor for this package's change, over its value at U1's merge base (section 3) | The unit's diff; a fresh review of the text against the 13:10, 13:33 and 13:34 rows, clause by clause, naming as one item that no clause gives the base a form of uncertainty |
| R-2 | **The gate.** Nothing under `spec/`, `tests/contract_examples/`, `docs/vocabulary/` or the contracts lands on `dev` before his review is recorded; the text merges with the changes he asks for, re-reviewed fresh | `git log --first-parent dev --format='%h %cI %s' -- <paths> \| grep ' WP26-'` against the review row's time; the row names the commit he reviewed, and `git diff <reviewed> <merge> -- notes/mission-2/architecture/contracts docs/vocabulary` shows only the changes he asked for |
| R-3 | **1.1.** The world model declares the three updates, each possibly empty, each over the state of play (default 6). A move or an observation overwrites the facts it touches and no other; a forecast runs only where a condition declares it reads one, and never reaches the world; each change carries its kind, move, forecast or observation (defaults 4, 5); the base holds no form of uncertainty. A game with all three empty whose guards read only the prior state, as every game's do today, runs as before (default 7) | The three Q1 pins turned; planted cases: an empty declaration, a fact an observation leaves untouched, no forecast without a condition asking, each kind on its change; the spec examples' tests green; `git grep -inw -E 'variance\|covariance' -- spec` empty |
| R-4 | **1.2.** A guard reads the prior state, the move's parameters and the posterior state, which is the move's update applied to the prior; a listing row, which has no parameters and no posterior, reads a guard over parameters or posterior values as cannot be determined with that reason, never as allowed (default 7) | The quota pin turned (a haul of 4 at a catch of 8 against a quota of 10 refused not admissible); a planted listing row |
| R-5 | **1.3.** A guard answers true, false or cannot be determined, and may attach a reason to cannot be determined, which the refusal or warning names. By default a MUST refuses as cannot be determined and a SHOULD warns; a binding may name another part that handles it instead (default 8). Nothing reads cannot be determined as true or false (mission R-7) | The Q8 pin turned (two reasons, two refusals); the F1 pins green as checks; planted bindings with and without a handler, including a handler that tries to let a move land past a MUST guard that was not true, which is refused |
| R-6 | **1.4.** A grant names an action and may name a role and a stage: with no role it holds for every declared role, with no stage at every stage; an identity mapped to no role is still refused (C-P5.3; default 9); permission reads the actor's roles, the action and the case's stage, and nothing of the state of play | The F2 pins green as checks; planted cases: a grant with no role, one with no stage, an unmapped identity under a grant with no role |
| R-7 | **The estimator, unnamed.** A game, the fishery's stock tracked by a scalar predict and correct, holds the stock's level and its variance as facts of its world model, and its three declarations form a Kalman-style estimator. Over a fixed sequence of at least six events (moves, observations, and checks whose condition asks a forecast), including a move between two observations under a drift other than the identity, the facts after each move and observation, and each forecast carried on a check's reads, equal a recursion written out in the test within `math.isclose(rel_tol=1e-9, abs_tol=1e-12)`, and the records carry each kind in order. The game uses only the declaration forms D-2 offers. If it cannot be built that way, the unit stops and the ACE takes it to him (13:34) | D-4's test; asserted in it, empty: `git grep --untracked -il 'kalman\|estimator' -- spec docs/vocabulary/glossary.md notes/mission-2/architecture/contracts` and `git grep --untracked -il kalman -- docs/vocabulary` |
| R-8 | **The glossary.** Only lines in existing entries (*world model*, *rules*, *role*), and the crosswalk definitions that repeat them, as his review approves; no entry added or removed; *guard* and *grant* stay contract words. Request 1.3 (b)'s line, that three values belong to a guard too, goes in *rules*, which holds "under what conditions", since *guard* is no entry; *coupling* keeps its own three values unchanged | `tests/scripts/test_glossary_rulings.py`; `git diff --stat docs/vocabulary`; the review row |
| R-9 | **The records.** Q1, X7, F1, Q8 and F2 read applied in the design record at the end (Q8 with no new contract). The check reads each request's Versions and evidence at the commit at which it was sent, recorded in a sent cell of the index's batches table (`af18d1ab` for batch 1), and an unsent request at the live tree; a sent request changes after it was sent only by its **Ruled** header row (WP25-F, `842af82a`). While a request is unsent, U1's merge raises its Version cells and the index's (Q9, F3, F4, Q2, RK, X4, X5). The examples record cites each turned pin by its new name | `tests/scripts/test_design_record.py` with a planted case for each reading; `tests/scripts/test_examples_record.py` |
| R-10 | **Bounds and method.** The diff stays in the blast radius; `uv.lock` unchanged; the glossary's words, none of its section 8, and no new hit of WP23's four renamed words; the chief engineer quoted nowhere; test first, red before green; units of about 600 hand lines or fewer, each reviewed fresh; no AI attribution; synthetic, no private source | `git diff --stat`; `uv lock --check`; `scripts/check.sh` (vocabulary steps); `tests/scripts/test_vocabulary_renames.py`; the units' pasted runs; `git log` |

## Definition of good

- He reads one diff and sees each ruling in the clauses it changes, beside the clauses it leaves.
- A designer can write a game whose world model drifts, is read through noisy sensors and is estimated, with byoo naming none of it.
- WP27 and WP28 read the declaration's contracts as settled.

## Definition of good enough

- His review of D-1 recorded with its time; seven contracts edited, each Version raised; R-2's log shows no gated path on `dev` before that row.
- Of the ten pins, five turned (three Q1, the quota pin, Q8) and five kept as checks (three F1, two F2), with R-3 to R-6's planted cases green.
- D-4's test green; the five design-record rows applied; `test_design_record.py` and `test_examples_record.py` green.
- `uv.lock` unchanged; `test_glossary_rulings.py` green and no glossary entry added or removed; a fresh review bounded to R-1 to R-10 and a fresh vocabulary review find no open defect; `scripts/check.sh --full` and CI on `dev` green.

## Definition of done

Good enough is met, **no open item remains unresolved**, and the ACE has accepted the work by the acceptance record above.

## Suggested units (the PM's call after approval; not a requirement)

- **U0** (after WP25-F merges): the index's sent cells, and the design-record check reading each request at the commit it was sent (R-9), test first.
- **U1**: the contract text and glossary lines (D-1) on its branch; a fresh review; the ACE sends the diff; his changes made and re-reviewed; merged after his recorded review and U0, with the Version cells of any request still unsent, and the index's, raised in the same merge.
- **U2**: 1.4 (`Roles`, `role_check`, the F2 checks). **U3**: 1.3 (`Condition`, the handler, Q8 and F1). **U4a**: 1.1 (the three updates, the change's kind, the Q1 pins). **U4b**: 1.2 (`Belief`, the posterior, the listing row, the quota pin). In that order on shared `spec/` files; these and U1's C-B1 and C-B5 edits sequenced with WP27's units.
- **U5** (after U4b): the estimator test (D-4). **U6** (last): the five rows applied; the fresh reviews of R-1 to R-10 and of the vocabulary.

## Blast radius

Writes: `notes/mission-2/architecture/contracts/` (`parts.md`, `couplings.md`, `bindings.md`, `adapter.md`: batch 1's clauses only; `README.md` section 6 only if his review so settles); `docs/vocabulary/glossary.md`, `crosswalk/crosswalk.ttl` and `crosswalk.md` (the lines his review approves); `spec/functional/base.py`, `spec/logical/declarations.py`, `components.py`, `binding.py`, `listing.py`, and the files under `spec/*/examples/`, `tests/functional/`, `tests/logical/` and `tests/support/` that a changed symbol forces, each listed in its unit's report (default 13); `tests/contract_examples/` (fishery, review desk, their tests, D-4); `notes/mission-3/examples/README.md` (the test cells of turned pins); after WP25-F merges, `notes/mission-3/design/README.md` (the sent cells, the status cells, and the Version cells of unsent items), `requests/3-playbooks.md` and `requests/4-hookups.md` (Version cells, only while unsent) and `tests/scripts/test_design_record.py`; the PM's records (`work-packages/WP26-*.md`, `board.md`, `INDEX.md`, `briefs/`). Not: C-B2, C-B3, C-P3, C-P4, C-K3 to C-K6, C-B5.14 to C-B5.16; `MISSION-3.md`; the decisions files other than `WP26-decisions.md`; WP23's files; `pyproject.toml`, `uv.lock`, `.github/`.

## Agent's defaults

The ACE approves or changes this list as one decision.

1. **Where the draft lives:** edited in place in `contracts/` on U1's branch and sent as its diff, merged after his review. One copy, nothing transcribed after review, each clause seen beside its neighbours with its Version; WP23's glossary gate set the pattern, and R-2 reads `dev`'s first-parent history. *(default)*
2. **The glossary lines go to him with the contract text**, since the glossary changes only by his ruling. *(default)*
3. **The map** above, as D-1's starting point. *(default)*
4. **The kinds' names** are move, forecast and observation: the glossary's *observation* is a reading taken into the state of play; section 8 avoids *measurement* for a sensor's output; and `Belief.measured` already means the last assessment. Shown to him explicitly with D-1, since the rulings' record names the third kind *measured*. *(default)*
5. **A forecast** a condition asks for is carried, with its kind, on the reads of the check that asked; it overwrites no fact, since the ruling names moves and observations as what overwrites. This is the ACE's reading of the 13:33 row's synthesis, shown to him with D-1. *(default)*
6. **The declarations' inputs:** a move's update reads the state of play, the parameters and the move's time; the forecast reads the state of play and the interval asked for; the observation's reads the state of play and the reading, with its source and time. A game can then forecast to a reading's time inside its own observation. *(default)*
7. **The posterior:** where a move's update is empty, each fact the move writes is unknown in the posterior (a system of record supplies it): a guard's read of that posterior value is cannot be determined, and its read of the prior is as today. A listing row reads a guard over parameters or posterior values the same way. Shown to him with D-1: request 1 said the ruling must say what a row shows, and his ruling did not. *(default)*
8. **The handler** a binding names receives the action, the guard and the reason. It may refuse, warn or hold the move for a person, but it may not let a move land that a MUST guard did not find true, since the game is the same whatever binding fills it (the glossary's *binding*). With no handler named, a MUST refuses and a SHOULD warns. Shown to him explicitly with D-1. *(default)*
9. **A grant with no role** holds for every declared role, not for an identity mapped to none. *(default)*
10. **A turned pin** is rewritten and renamed to the new behaviour; the examples record's cell follows, and the design record reads the request as sent. *(default)*
11. **The estimator game** is a scalar predict and correct over the fishery's stock (the ACE's suggestion), synthetic, in `tests/contract_examples/`: one module beside `fishery.py` and one test file; the fishery's own pins stay as they are. *(default)*
12. **Batches 2 and 3 join** when the ACE records a scope amendment in `WP26-decisions.md` after his rulings on them, provided they touch only the contracts and `spec/` symbols the breakdown's batch 2 and 3 rows name, need no new glossary entry, pass the same gate (text to him first), come to about 1,800 hand lines or fewer in units of 600 or fewer, and WP26 is not yet at acceptance. The amendment states the deliverables, requirements, blast radius and good-enough rows it adds. Otherwise they are scoped as a package of their own. *(default)*
13. **The blast radius's forced files:** spec examples and tests that a changed symbol forces are in it, each listed with its reason in the unit's report. *(default)*

## Open decisions (for the supervisor)

None. Every ruling WP26 applies is recorded (13:10, 13:33, 13:34). Defaults 4 to 9 write contract text as the ACE's readings and go to him in D-1's trace table (4, 5, 7 and 8 explicitly), so his review settles them without an open decision here; the others are defaults 1 to 3 and 10 to 13. The dropped coupling contract (Non-goals) is the ACE's call, shown to him with D-1.
