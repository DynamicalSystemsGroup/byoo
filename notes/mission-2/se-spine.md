# A systems engineering spine, anchored in the game and its players

A proposal for the chief engineer's review (27 Dec 2026), following his direction of 10:13 (`work-packages/MISSION-2-decisions.md`). It takes a simplified systems engineering ontology as the spine, anchors every term in the game and its players, and uses that spine to untangle the institutional economics terms rather than import them.

Source reread: Zargham and Ben-Meir, *Protocols and Institutions* (preprint of a book chapter, Zenodo, doi:10.5281/zenodo.15116452). It is read for its structure, not copied, and the spine does not adopt its vocabulary wholesale. Where this note differs from `glossary-frame.md` or `game-vernacular.md`, this note governs.

## 1. Why the canon is tangled, and what untangles it

The chapter shows that one word, "institution", covers four different things in the institutional economics canon:
- the rules, norms and shared strategies;
- the physical world;
- the situations those two structure;
- the regularities of behaviour that emerge in those situations.

North's split of players from rules leaves "organisation" spanning both the situation and the physical world. The chapter untangles them by recasting the whole as a second-order dynamical system:
- a state;
- dynamics;
- admissible actions (its protocol);
- measures (its properties);
- stable properties (its institutions).

Governance acts one order up, by changing the protocol.

That dynamical decomposition is byoo's dynamics layer. For users it needs a plainer spine. Systems engineering already has one, and every term in it can be anchored in the game.

## 2. The spine

| Systems engineering | byoo's term | What it is | The chapter's term | The canon's word, untangled |
|---|---|---|---|---|
| system of interest | **the game in play** | the game together with its players. What is governed is its behaviour over time | organisation (implemented protocols and the physical world, with its actors) | "organisation", in its sense of the arena |
| operational environment | **the fieldsite** (ruled 27 Dec) | the broader situation the game is deployed into: the organisation, the work, the world the game reads and acts on. The game touches it only through hookups | (implicit: the physical world, and pressures from outside) | "the physical world"; "the situation", in its broad sense |
| enabling system | **the custodian's provision** | the infrastructure, equipment and hookups the custodian provides: the game's material side | the physical world, as implemented | (no word; it was folded into "organisation") |
| stakeholders | **the four roles**, and those the game affects | governance, game designer, custodian, players, plus people affected by outcomes | actors, and stakeholders by group | "players", in North's sense, who also make rules |
| mission, or need | **goals** | what governance wants the game in play to achieve, in the environment | desired patterns of behaviour | "purpose" |
| system element: the rules | **the rules** | the state-dependent set of allowed actions: the process ontology, roles, grants and guards. They are rules-in-form, as written | protocol (admissible actions) | "rules", "institutions", in North's and early Ostrom's sense |
| system element: the state | **the state of play** | what the game records as true now: the domain ontology's facts | situation (the state) | "situation", in the narrow sense |
| system element: the measures | **metrics** | measures over the state of play. Together they are the game's potential | property (a loss function) | (none) |
| interface: player to game | **a player's action situation** | what one player can see (relevant information), what it can do now (its listing), and the machinery that makes and carries out a decision (the step: check, decide, update, track) | per-actor observables and controllables; local action situations | Ostrom's "action situation", now precise and per player |
| behaviour | **play** | the moves the players make and the changes they cause, step by step | individual behaviour and dynamics | "behaviour", "interaction" |
| behaviour, observed | **how players play** | patterns in players' choices. They belong to the players and are never encoded | pattern of behaviour | "shared strategies", "norms", rules-in-use |
| emergent property, designed | **a guarantee** | a measure the rules keep from getting worse, whatever allowed move a player makes. The descent rule states it | institution, when the protocol ensures it | "institution" |
| emergent property, observed | **a regularity** | a pattern that the tracked data of play shows holding over time | institution, when seen | "institution", "enduring regularity" |
| configuration change | **a revision** of the game | a change to the rules, proposed, reviewed, adopted and released by configuration management. This is the second order, slower than play | governance via secondary rules | "who makes the rules", "collective-choice rules" |
| verification and validation | **verification** and **validation** | verification: the game is as adopted. Validation: the game in play serves the goals in the environment | (implicit) | (none) |

## 3. What changes

1. **Two situations, as he asked.**
   - A **player's action situation** is local and fully defined by byoo: a model of the state of play, the allowed actions, and the machinery of a decision.
   - The **environment** is the broad situation the game in play is deployed into. byoo does not model it. It meets it only through hookups.

   The word "situation" on its own is then retired.
2. **"Institution" is retired** in favour of two plain words:
   - a **guarantee** is designed, and holds whatever allowed move a player makes;
   - a **regularity** is observed in the data.

   Lyapunov stays in the dynamics layer, where the guarantee is proved.
3. **"Protocol" stays reserved for MCP.** The chapter's protocol is the game's **rules**, plain.
4. **"World" folds into the environment.** Sensors, actuators and oracles are the custodian's hookups to it.
5. **"Organisation" is avoided.** It collides with the user's own company or team, which is part of the environment.
6. **The two orders become two time scales:** **play** is fast and **revision** is slow. Configuration management is how a revision happens, as the chapter says of merging updated code into production.

## 3a. Players (ruled 27 Dec)

The fourth role is **player**, which replaces "operator". Players are of two kinds:
- **operators** are human players;
- **agents** are machine players.

byoo does not prescribe which kind a player is. A game may separate what each kind can do through its roles socket, mapping the kind recorded in a player's claims to roles.

## 3b. Ostrom's levels, attributed by source

Ostrom is a key source, used selectively. Her writings are not one consistent theory, so each idea is attributed to the published work it comes from:
- working rules, and rules nested in rules that say how the first may change: *Governing the Commons* (1990);
- rules-in-form and rules-in-use: Ostrom, Gardner and Walker, *Rules, Games, and Common-Pool Resources* (1994);
- the grammar of rules, norms and shared strategies: Crawford and Ostrom, "A Grammar of Institutions" (1995);
- the action situation and its rule types: *Understanding Institutional Diversity* (2005).

Her levels frame "who makes the rules" in the spine:
- **operational** rules govern play, and are the game's rules;
- **collective-choice** rules govern revision: the designer writes, governance adopts, and the custodian releases;
- **constitutional** rules govern who may revise, and how: governance's own charter, set outside byoo.

Each attribution is checked against the source before the documentation relies on it.

## 4. The layers again

With the spine in place, the layers are views of the game in play:

| Layer | Asks | Its words |
|---|---|---|
| **Mission** (top) | Does the game in play serve the goals, in its environment, for its stakeholders? | goals, environment, stakeholders, regularity, validation, revision |
| **Game** (middle, the whole V) | Are the rules and the custodian's provision as adopted, and do they run as written? | rules, state of play, metrics, action situation, play, verification |
| **Dynamics** (bottom) | What do the rules guarantee about play? | potential, allowed actions, guarantee, convergence |

The thread is still the game, and it now has a precise centre: the game in play, set in its environment, with each player in an action situation.

## 5. Size

The spine adds four terms (the game in play, environment, action situation, guarantee and regularity as a pair) and retires five (situation, institution, world, organisation, protocol in its institutional sense). The glossary stays at about 35 entries.

## 6. For his decision

1. The spine as a whole: the game in play as the system of interest, its environment, and a player's action situation.
2. "Institution" retired in favour of **guarantee** (designed) and **regularity** (observed).
3. The top layer named **mission**.
