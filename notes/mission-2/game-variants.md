# Game profiles: which optional slots a game fills

An investigation for the chief engineer's call (27 Dec 2026, `work-packages/MISSION-2-decisions.md`). A game must have a world model and rules. It should have four more parts, each optional: roles (permissions and identity), metrics (goals with acceptable ranges), the ledger, and playbooks; it may add couplings. Leaving any of them out gives a different **game profile** (his ruling). Every byoo game is a dynamic game; its profile says which optional slots it fills.

## Each slot: why, what, and what its absence means

**An empty slot is not model-free: it is a modelling choice.** Each row says what leaving the slot empty chooses.

| Slot | Tier | Why | What | Left empty, it chooses |
|---|---|---|---|---|
| **World model** | must | A game can only coordinate what it can represent | The facts the game tracks about its fieldsite, with their laws of motion | Cannot be left empty: with nothing represented, there is nothing to coordinate |
| **Rules** | must | Coordination needs the same rules for everyone | The stages work moves through and the conditions on each action, with admissibility decided by the state of play | Cannot be left empty: a game with no rules has no moves |
| **Roles** | should | Some actions should depend on who takes them, not only on the state | Players' identity, the roles they hold, and the actions each role permits | **Permissionless:** everyone is equal; admissibility alone decides what anyone can do, and players need no distinguishing identity |
| **Metrics** | should | Quantifying the goals makes them comparable, shows which way is better, and gives reporting something to report against | Governance's goals quantified as metrics, each with an acceptable range; together they form the potential and the envelope. Metrics are surrogates for real-world goals, not facts | **Unquantified:** to keep the goals unquantified. Readings and measures still exist, but nothing rolls them up into metrics, so it is not interpretable as a potential game. Some games fit their situation better this way, since quantification can create its own problems |
| **Ledger** | should | Procedural legitimacy needs evidence that the rules were followed, and governance needs behaviour explained | The record of the trajectory: each move over time, by whom and why, so that movements in the metrics can be explained on drill-down | **Memoryless:** to keep no record of the trajectory. Records still exist, such as the custodian's logs and the systems' own histories, but nothing reduces them to a ledger, so procedural legitimacy cannot be shown and behaviour is hard to explain |
| **Playbooks** | should | Once the rules have narrowed a situation, the choice left to the player can still be guided | Markdown guidance for each situation, for a person, an assistant or an agent: guidance, not rules | To leave the player's choice unguided: the machinery still enforces the rules, but nothing says what to do within them |
| **Couplings** | may | Some rules depend on facts from more than one part | Three-valued boolean questions (true, false, cannot be determined) over facts from the slots, each an oracle with schemas for its inputs and output | To let the parts stand independent: no rule depends on facts from more than one of them |

The custodian's low-level logs are not a slot: they come with the tooling, as part of the facilities.

## What each absence costs

| Left out | What remains true | What is lost | Nearest established word |
|---|---|---|---|
| **Roles** | Admissibility alone decides what anyone can do | Permission by who you are | **permissionless**, already in the glossary |
| **Metrics** | Moves resolve, actuations go out, the rules hold, and readings and measures still exist | The roll-up into metrics: the game is not interpretable as a potential game, goals are not comparable, reporting has no quantified target, and there is no envelope, and with it no formal satisficing | **game form** in mechanism design: rules, actions and outcomes (in byoo, results), with no payoffs attached (Gibbard 1973). Plain word: **unquantified** |
| **Ledger** | Play still happens, and records still exist: the custodian's logs and the systems' own histories | The record of the trajectory: procedural legitimacy cannot be shown, and movements in the metrics cannot be explained on drill-down | **memoryless**: keeping no trajectory. This matches the control sense: without a ledger, play is Markov in the state of play. With one, couplings can read history, and play is Markov only in the state augmented with the ledger |

## Options

Option 1 was adopted (his rulings of 27 Dec 2026, 12:48 to 12:55); the others are kept for the record.

1. **Adjectives, not names** *(recommended; his words)*. Each absence is a property that composes: a game can be *permissionless*, *unquantified* or *memoryless*, in any combination, so the variants need three words, "playbooks or none" and "couplings or none", not a name each. Two extremes get a name of their own:
   - a **bare game** has only the two required slots: permissionless, unquantified and memoryless;
   - a **full game** has every slot it should: roles, metrics, a ledger and playbooks.
2. **One name per variant.** This precisely names the thirty-two combinations, counting couplings, but it adds over a dozen words nobody will remember, and it breaks the principle of as simple as possible.
3. **Name only the bare game.** This is the smallest change, but it leaves "a game with roles but no metrics" without words, and that is a common early stage of adopting byoo.

## Notes for the call

- **Game form** is exact for the unquantified case and well established. But it is technical, so it suits the crosswalk better than the glossary. Gibbard (1973), "Manipulation of voting schemes", *Econometrica*, is confirmed in the crosswalk's sources.
- **Records and measures exist either way.** The adjectives name what is not reduced: no ledger kept from the records, no metrics rolled up from the measures.
- **Unquantified is a choice, not a lack.** Metrics are surrogates for real-world goals, and quantification can create its own problems.
- **The adjectives point the right way:** each names what a designer can add next, which fits the claim that each "should" slot is optional but easy to add.
- **Bare game** fits the documentation page on why only the two must slots, world model and rules, are required. A bare game is the smallest thing byoo runs, and each "should" slot is a step up from it.
