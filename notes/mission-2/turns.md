# Turns, moves and effects: the game's discrete events

A proposal for the chief engineer (27 Dec 2026), following his ruling of 11:06 (`work-packages/MISSION-2-decisions.md`). It examines what happens, event by event, when a game is played, and proposes the words. It is grounded in what the logical architecture already does: `spec/logical/resolution.py`, `components.py`, `binding.py` and `listing.py`.

## 1. What the architecture does today

A game is a discrete-event system. Everything that happens is one of a few kinds of event:

1. **A call** reaches the server. It is either a request to see the listing, or a request to take an action. The listing is evaluated from the held state, writes nothing, and is not part of the step.
2. **The step** takes one requested action through four stages:
   - **check:** the role must permit the action, the guards must hold, and the writes must be within scope. A failed MUST refuses, as *not permitted* or *cannot be determined*. A failed SHOULD warns, as *not met*, and never blocks.
   - **decide:** the action is applied to the game's state.
   - **land:** a write is carried out through the actuator. First comes a stale test: if a fact the guards read has changed since it was observed, the answer is *stale*. Otherwise the answer is *landed* or *no write*.
   - **track:** the step is recorded.
3. **An observation**: sensors bring in changes in the world. The world moves on its own, and the laws of motion cover this.
4. **A revision** (outside play): a new game version is adopted and released.

So there are three things that the word "move" could mean, and they are distinct in the code:
- an **action** offered in the listing, for example "approve the draft";
- the **request** a player makes to take one, now, with its parameters;
- the **landing**, where the decision is carried out on the world beyond the game: code shipped, money moved.

## 2. Proposed words

| Word | What it is | Everyday sense | In code today |
|---|---|---|---|
| **action** | A kind of thing a player can do, offered in its action situation: read, write or execute | same | action |
| **move** | One action a player chooses to take, now, with its details | same: "make a move" | the request, `u` |
| **turn** | The game taking one move: check, decide, carry out, enter in the ledger. It ends in an **outcome** | same: "take a turn" | step |
| **outcome** | How a turn ended: refused (not permitted, or cannot be determined), stale (the world moved since the player looked), carried out, or nothing to carry out. A warning (not met) can accompany any outcome | same | answer |
| **effect** | What a carried-out move changes at the fieldsite, through an actuator, or through an oracle for work done outside | same: "take effect" | land, `landed` |
| **observation** | A change at the fieldsite that the game sees through its sensors, made by no player | same | observe |
| **call** | One request to the server, either a look at the listing or a move. The logs record calls; the ledger records turns | same | (the MCP call) |

**The ??? is *effect*.** A move is inside the game. Its effect is outside, at the fieldsite the game is laid over, and the effect is the reason the game exists. P&I draws the same line, between the admissible actions and the specific action taken. byoo adds the effect, because its actions reach a real fieldsite.

## 3. What it clarifies

1. **"Stale" has a plain meaning:** the world moved since you looked. A player's turn can be refused even though the move was allowed when the listing was shown, because another player's turn, or an observation, changed a fact the guards read. This is time-of-check against time-of-use, explained without the jargon.
2. **The ledger and the logs split cleanly:** the ledger has one entry per turn (who, what, why, the outcome and the effect), and the logs have every call.
3. **Not every turn has an effect.** A read has none. A write that is refused or stale has none. An execute may have an effect through an oracle doing work outside the game.
4. **Turns from many players interleave.** The game takes them one at a time. That is what makes the ledger a single, legible history.
5. **Two time scales again:** turns and observations are play, and fast; revisions are slow.

## 4. "Turn" in AI engineering (his note)

In AI engineering, *turn* already has a meaning inside a session: one exchange in a conversation (a prompt and its response), or one pass of an agent loop, as in agent frameworks' limits on the number of turns. A single such turn can contain many calls to a game: a look at the listing, then a move, then another look. A participant working with an assistant has conversation turns with the assistant, and the assistant makes moves in the game. These are different units, and the same word would confuse them in exactly the logs and traces where an AI engineer looks. Board-game "turns" also suggest players taking turns, while byoo's players act whenever they choose.

Revised proposal, from the session down:

| Unit | What it is | Whose record |
|---|---|---|
| **session** | One connection between a player and the game's server, from start to close | logs |
| **turn** (AI sense only) | One exchange between a participant and an assistant, or one pass of an agent's loop. It is outside the game, and byoo does not use the word | the assistant's or agent's own trace |
| **call** | One request to the server: a look at the listing, or a move | logs |
| **move** | One action a player takes, which the game **resolves**: check, decide, carry out, enter in the ledger, ending in an outcome | ledger |
| **effect** | What a carried-out move changes at the fieldsite | ledger, and the fieldsite itself |

So *move* becomes the game's unit for both the request and its resolution. In code, `step` would become something like `resolve(move)` at the terminology refactor.

## 5. Inside the model, and onto the world (his direction)

byoo is a control system, however it is described. The words must keep apart what happens inside the game's model and what acts on the world outside it.

| Direction | Word | What it is | In code today |
|---|---|---|---|
| inside the game | **move** | A player's action, resolved by the game. It changes only the **state of play**, the game's model of the world | the request, check and decide |
| game to world | **actuation** | The game acting on the world through an actuator: code shipped, money moved. Only a carried-out write move actuates, and only if the stale test passes | land |
| world to game | **observation** | The world reaching the game through a sensor, whether the change was caused by an actuation, a person outside the game, or the world itself | observe |

Four consequences:
1. **The state of play is not the world.** It is the game's model of the world, kept true by observation. A move changes the model. Only an actuation changes the world, and only an observation shows the result.
2. **Reads and executes never act on the world.** In the code an execute writes nothing to the world and moves no case (`spec/logical/processors.py`). An oracle answers questions; it does not act.
3. **The stale test guards the boundary.** Before actuating, the game checks that the facts the move relied on have not changed since they were observed. If they have, it does not actuate.
4. ***Effect* is dropped.** Actuation is the act; what it changes in the world is known only through observation. The ledger records each move and each actuation, and the observations that came back.

*Actuation* is a control word. It is kept because *actuator* is already a hookup, and the pair sensor and observation, actuator and actuation, reads plainly. Guides gloss it once as "the game acting on the world".

## 6. For his decision

1. Superseded by §4: *move* as the game's unit, which the game *resolves*; *turn* left to its AI sense.
2. Superseded by §5: *actuation* for the game acting on the world, and *observation* for the world reaching the game; *effect* dropped.
3. *Outcome* for how a turn ends, with the four kinds in plain words.
