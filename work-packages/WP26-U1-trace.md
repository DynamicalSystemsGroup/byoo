# WP26-U1: trace of the contract text to his rulings

Batch 1 of request 1, as contract text for his review. Contracts are in `notes/mission-2/architecture/contracts/`; each Version rose by one minor over its value at the branch point, and each has a revision line under its Version. Rulings are cited by time (`MISSION-3-decisions.md`, 30 Dec 2026). Marked **for his explicit sight**: the readings the ACE made and the points that go beyond the options he chose.

## Versions

| Contract | File | Before | After |
|---|---|---|---|
| C-P1 | `parts.md` | 0.2 | 0.3 |
| C-P2 | `parts.md` | 0.3 | 0.4 |
| C-P5 | `parts.md` | 0.1 | 0.2 |
| C-K1 | `couplings.md` | 0.1 | 0.2 |
| C-K2 | `couplings.md` | 0.2 | 0.3 |
| C-B1 | `bindings.md` | 0.2 | 0.3 |
| C-B5 | `adapter.md` | 0.3 | 0.4 |

## The rulings

| Ruling | Clauses changed or added | Note |
|---|---|---|
| 1.1, 13:33 (the world model declares a move's effect, the forecast and an observation's bearing, each possibly empty; moves and observations overwrite what they touch; a forecast only where a check asks; each change has its kind; uncertainty is the game's) | C-P1 interface; C-P1.9 (three updates, each possibly empty), C-P1.10 (kind), C-P1.11 (overwrite; forecast), C-P1.12 (no uncertainty in the base) added; C-K2.3 (a condition may declare a forecast), C-K2.5, C-K2.7; C-B1.12 added (an observation enters through the observation update) | C-B1's other clauses unchanged |
| 1.2, 13:10 (a guard reads the prior state, the move, the posterior state) | C-P2.6; C-K2.3 (parameters and posterior a condition may read); C-B5.4, C-B5.9 | Combines options (b) and (c) of the request, over 1.1's move update |
| 1.3, 13:10 (three values; a reason on the third; handling not fixed in the guard) | C-P2.5; C-K2.3, C-K2.8; C-B5.9; C-B5.24 added (the handler) | |
| 1.4, 13:10 (a grant may name a role, an action and a stage; no role or no stage holds for any) | C-K1 interface; C-K1.1, C-K1.3, C-K1.4 (reversed), C-K1.5; C-P5 interface, C-P5.4, C-P5.5; C-B5.8 | |
| 1.1, 13:34 (the capability kept, no new term) | No clause names it. C-P1.9's inputs and C-P1.10's kinds are what a game builds on | The test is the package's later unit |

## The ACE's readings (defaults 4 to 9)

| Default | Where written | Mark |
|---|---|---|
| 4: the kinds are move, forecast and observation. "Observation" is the glossary's word for the kind his ruling calls a measured update; the glossary's section 8 avoids "measurement" for a sensor's output | C-P1.10; C-B1.12 | **for his explicit sight** |
| 5: a forecast is carried on the reads of the check that asked, and overwrites nothing | C-P1.11; C-K2.3 | **for his explicit sight** |
| 6: the inputs of each update (a move's: state of play, parameters, time; the forecast's: state of play, interval; an observation's: state of play, the reading with its source and time) | C-P1.9 | |
| 7: with an empty move update, each fact the move writes is unknown in the posterior, so a guard's read of it is cannot be determined; a listing row reads a guard over parameters or posterior as cannot be determined, with that reason | C-P2.6; C-B5.4 | **for his explicit sight** |
| 8: a handler receives the action, the guard and the reason; it may refuse, warn or hold the move for a person, and never lets a move land past a MUST guard that was not true; with none, a MUST refuses and a SHOULD warns | C-P2.5; C-B5.9; C-B5.24 | **for his explicit sight** |
| 9: a grant with no role holds for every declared role; an identity mapped to no role is still refused | C-K1.5 | |

## Points beyond the options he chose

| Point | Where | Mark |
|---|---|---|
| 1.1: the observation's declaration, and the change's kind, go beyond option (c) | C-P1.9, C-P1.10, C-B1.12 | **for his explicit sight** |
| 1.2: options (b) and (c) taken together | C-P2.6, C-B5.4, C-B5.9 | **for his explicit sight** |
| 1.3: the reason is optional; a binding may name a handler (the request offered neither as written) | C-P2.5, C-K2.8, C-B5.24 | **for his explicit sight** |
| 1.4: the role is optional as well as the stage | C-K1.3, C-K1.5 | **for his explicit sight** |
| 1.1: the kinds a move's update writes lie within the stage's and the step's scope, refused at assembly. C-K2 already bounds what each stage and step may write, and this stops the move's update from bypassing that | C-K2.5 | **for his explicit sight** |
| 1.3: a handler's attempt to let a move land past a MUST guard that was not true is refused as cannot be determined, the same result as with no handler | C-B5.24 | **for his explicit sight** |

## Settled in the text

- **Where a move's update sits (the map's open point).** In the world model (C-P1.9), under a name of its own; C-K2.5 joins an action to it. C-P1.4 stays true, since the world model names no action, stage or role. This changes C-P1 and one clause of C-K2. The other reading puts the update in C-K2 beside the write scopes: it would leave C-P1 with two updates only, move the move's effect out of the world model, and change more of C-K2.
- **Level of detail.** The contracts name no function, type or library.

## Two lines

- No clause gives the base a form of uncertainty: C-P1.12 says so, and the other clauses add none.
- The dropped coupling contract: Q8 closes with no new contract, and no clause here adds one (the scope's non-goals). The coupling slot's own contract is the ACE's call at the breakdown's next revision.

## Batch 2 (request 2)

| Contract | File | Before | After |
|---|---|---|---|
| C-P3 | `parts.md` | 0.1 | 0.2 |
| C-K4 | `couplings.md` | 0.2 | 0.3 |

| Ruling | Clauses changed or added | Note |
|---|---|---|
| 2.1, 14:17 (no potential is required; where a game provides one it is a function from the metrics to the nonnegative reals) | C-P3.8 added; the glossary's *potential* entry, one sentence, and the crosswalk definition that repeats it | Option (a). The ruling's word for the function is read as the mapping, not the glossary's *policy*; the text says function |
| 2.2, 14:17 (a change of zero is admitted; rules of this kind expressible and enforceable, not required; no overspecifying whose standing) | C-P3.5; C-K4.7 | Option (a). The rule names no case, mover or traveller |
| F6's notice | No contract text changes (kind none) | The notice was shown; its `spec/` edits follow in a later unit |

Points beyond his options, **for his explicit sight**:

| Point | Where |
|---|---|
| 2.1: that a game may provide a potential; whether and where it declares one is not said | C-P3.8 |
| 2.2: a rule of this kind is expressible and enforceable, and no game is required to declare one | C-P3.5 |

Lines that said every game has a potential, reworded now that none is required (approved by the ACE; no entry added or removed; *unquantified* and *potential* already read consistently and are unchanged). All **for his explicit sight**:

| Line | Old | New |
|---|---|---|
| Glossary intro paragraph | "where it has metrics, they make it interpretable as a potential game." | "where it has metrics, they may make it interpretable as a potential game." |
| Glossary, *metric* | "Together the metrics make the game interpretable as a potential game:" | "Together the metrics may make the game interpretable as a potential game:" |
| Crosswalk, *metric* definition | "A measure conditioned to be comparable and used in the game's potential." | "A measure conditioned to be comparable and used in the game's potential, where it has one." |

## Other

- `README.md` section 6 is unchanged. The glossary lines are in *world model*, *rules* and *role* only, with the three crosswalk definitions that repeat them.
- `tests/scripts/test_design_record.py` will read the raised Versions as stale; the PM reconciles it at merge.
