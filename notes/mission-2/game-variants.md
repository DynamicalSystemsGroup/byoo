# Games without the "should" slots: do the variants need names?

An investigation for the chief engineer's call (27 Dec 2026, `work-packages/MISSION-2-decisions.md`). A game must have a world model and rules. It should have three more parts, each optional: roles (permissions and identity), metrics (goals with acceptable ranges), and the ledger. Leaving any of them out gives a different kind of game, and the question is whether each kind needs a name.

## Each slot: why, what, and what its absence means

**An empty slot is not model-free: it is a modelling choice.** Each row says what leaving the slot empty chooses.

| Slot | Tier | Why | What | Left empty, it chooses |
|---|---|---|---|---|
| **World model** | must | A game can only coordinate what it can represent | The facts the game tracks about its fieldsite, with their laws of motion: the domain ontology | Cannot be left empty: with nothing represented, there is nothing to coordinate |
| **Rules** | must | Coordination needs the same rules for everyone | Which actions are admissible in which states, and the stages work moves through: the process ontology | Cannot be left empty: a world with no rules has no moves |
| **Roles** | should | Some actions should depend on who takes them, not only on the state | Participants' identity, the roles they hold, and the actions each role permits | **Permissionless:** everyone is equal; admissibility alone decides what anyone can do, and players need no distinguishing identity |
| **Metrics** | should | Coordination has a purpose, and the purpose must be measurable to be pursued and reported on | Governance's goals as measures, each with an acceptable range; together they form the potential and the envelope | **Unmeasured:** to set no measured goal. It is not a potential game: play is not steered toward goals, nothing says whether it is effective, and reporting has nothing to report against |
| **Ledger** | should | Behaviour must be explainable to be governed and to be legitimate | The state of play and the actions taken over time, by whom and why, so that movements in the goals can be explained on drill-down | **Unrecorded:** to keep no history of play. Play still happens and the custodian's logs record the calls, but behaviour is illegible to participants and governance, and validation has nothing to read |
| **Couplings** | may | Some rules depend on facts from more than one part | Boolean circuits over boolean facts from the parts: oracles computing booleans from booleans | To let the parts stand independent: no rule depends on facts from more than one of them |

The custodian's low-level logs are not a slot: they come with the tooling, as part of the facilities.

## What each absence costs

| Left out | What remains true | What is lost | Nearest established word |
|---|---|---|---|
| **Roles** | Admissibility alone decides what anyone can do | Permission by who you are | **permissionless**, already in the glossary |
| **Metrics** | Moves resolve, actuations land, the rules hold | The potential: with no measured goals, the game is not a potential game, nothing says whether play is effective, and governance's black-box view has nothing to judge | **game form** in mechanism design: rules, actions and outcomes, with no payoffs attached (Gibbard 1973; Hurwicz). Plain word: **unmeasured** |
| **Ledger** | Play still happens, and the custodian's logs still record the calls | The history of play: movements in the goals cannot be explained on drill-down, behaviour is illegible to participants and governance, and validation has nothing to read | No settled term. Plain word: **unrecorded** |

## Options

1. **Adjectives, not names** *(recommended)*. Each absence is a property that composes: a game can be *permissionless*, *unmeasured* or *unrecorded*, in any combination, so eight variants need three words, not eight names. Two extremes get a name of their own:
   - a **bare game** has only the two required slots: permissionless, unmeasured and unrecorded;
   - a **full game** has all five.
2. **One name per variant.** This precisely names the eight combinations, but it adds five words nobody will remember, and it breaks the principle of as simple as possible.
3. **Name only the bare game.** This is the smallest change, but it leaves "a game with roles but no metrics" without words, and that is a common early stage of adopting byoo.

## Notes for the call

- **Game form** is exact for the unmeasured case and well established. But it is technical, so it suits the crosswalk better than the glossary. The citation still has to be checked before it is used: Gibbard (1973), "Manipulation of voting schemes", *Econometrica*.
- **Unrecorded** is plainer than "illegible", which is the consequence, not the property. The glossary can say the consequence in the entry.
- **The adjectives point the right way:** each names what a designer can add next, which fits the claim that each "should" slot is optional but easy to add.
- **Bare game** fits the documentation page on why only the two ontologies are required. A bare game is the smallest thing byoo runs, and each "should" slot is a step up from it.
