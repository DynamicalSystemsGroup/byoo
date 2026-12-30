# The core concepts in the vernacular of the game

> Superseded in part by `se-spine.md` (27 Dec 2026), which governs where the two differ.

A test for the chief engineer (27 Dec 2026). He proposed naming the middle layer "game", not "system", because institutional economics already talks about the players of the game, the rules of the game, and who makes the rules. This note takes each core concept from the terminology proposal (`terminology-proposal.md`) and asks how it reads in that vernacular. Each concept is marked **fits** (the plain phrase works), **strains** (it reads, but the game words add little) or **collides** (a game word would mislead). The light anchors are North (institutions as the rules of the game, organisations as its players) and Ostrom (the action situation, rules-in-form and rules-in-use, and levels of rules).

## 1. The one-liner

The vernacular gives the four roles in a single sentence, and the sentence is accurate:

> **The designer writes the rules, governance adopts them, the custodian puts them into play, and the operators play by them.**

Configuration management is the adoption step: a versioned change to the rules, reviewed, merged and released. In North's sense the game *is* the institution, so the middle layer called "game" means the rules made executable, together with the materials that enforce them. That covers the whole V, as he required, and it does not read as software engineering.

## 2. The layers in this vernacular

| Layer | The game as | Plain question |
|---|---|---|
| Situation (top) | played: a team of humans and agents in a real action situation | Is the game working for those who play it and those it serves? |
| **Game** (middle) | built and run: the rules and materials, designed, implemented, verified, deployed and operated | Are the rules what was adopted, and do they run as written? |
| Dynamics (bottom) | analysed: a cooperative dynamic game with a potential | What do the rules guarantee about where play converges? |

The thread and the middle layer then share a word. That is a fair reading: the thread is the game, and the layers are how it is played, how it is built and how it behaves.

## 3. Inventory

**Roles**

| Concept | In the vernacular | Verdict |
|---|---|---|
| governance | the governing body; who adopts the rules | fits |
| game designer | the one who writes the rules and reads the results of play | fits |
| custodian | the keeper of the grounds: venue, equipment, officials' tools, the official record | fits (the word itself already carries the sense) |
| operator | a player of the game | fits, with a collision (§4.2) |

**The game's parts** (the sockets read as the parts every game has)

| Concept | In the vernacular | Verdict |
|---|---|---|
| socket | a part of the game the designer supplies | fits as prose ("the parts of a game"); keep *socket* as the term |
| component | the designer's version of a part | fits |
| domain ontology | the board and the pieces: what the state of play is made of | fits |
| process ontology | the rules of play: stages, moves and when they are allowed | fits |
| roles | the positions, and who may take them | fits (Ostrom's position rules) |
| metrics | how play is judged | fits, with a collision (§4.4) |
| tracking | the scorebook: what the game records about its own play | fits |
| empty-socket default | the standard rules, where no house rule is given | fits |

**Couplings** (where two parts meet)

| Concept | In the vernacular | Verdict |
|---|---|---|
| grants | which position may make which move, and when | fits |
| condition reads | what each move looks at and what it changes | fits |
| metric bindings | what the judging looks at | fits |
| descent rule | no move may make play worse by the measures | fits |
| process and domain tracking | which moves, and which changes on the board, go in the scorebook | fits |

**Running the game**

| Concept | In the vernacular | Verdict |
|---|---|---|
| game (configured) | a game, or an edition of its rules | fits |
| deployment | the game in play at a venue | fits |
| step | a turn | fits |
| action | a move | fits; keep *action* as the term, since one object gets one name |
| listing and relevant information | the moves open to a player now, and what the player can see | fits (Ostrom's choice and information rules) |
| case | one item played through the stages | strains: no game word helps; keep *case* |
| base block (check, decide, update, track) | the mechanics of a turn | fits as prose |
| mandate | the charter the governing body gives | fits |
| reporting | the results reported to the governing body | fits |
| event log | the official record, kept by the custodian | fits |

**Instrumentation and standards**

| Concept | In the vernacular | Verdict |
|---|---|---|
| hookup, sensor, actuator, oracle | (none) | strains: these are the custodian's equipment and keep their engineering names. That is right, since they are what the custodian provisions, the materiality |
| interface contract, standards level, type level | (none) | strains: these are the designer's engineering words, used only in the game layer's detailed pages |
| fact type | (none) | strains: keep the term |

Of the 37 concepts inventoried (the planes are retired), 28 fit, 9 strain, and none collide outright. The strained ones are all engineering words for the custodian's equipment or the designer's build, and they belong in the game layer's detail, not on the surface.

## 4. Collisions to manage

1. **"Game" can sound trivial, and "gaming the system" means exploiting it.** The documentation opens with the institutional sense, once (North: the rules of the game), and never uses "gamify" or "win".
2. **Operator or player.** The vernacular wants "player", while the earlier proposal reserved "player" for the dynamics layer, and some readers will find "player" odd for employees. Either the term stays **operator**, with "the players of the game" used once to introduce it, or the term becomes **player** everywhere. This is for him to decide.
3. **Rules-in-form and rules-in-use.** The game encodes rules-in-form. What happens in practice also follows rules-in-use: norms, workarounds, side agreements. Validation in the situation layer looks at the gap between them. This is Ostrom's distinction, and it gives the admissible-versus-permissible point a home: the game sets what is admissible, and the community's rules-in-use settle what is permissible.
4. **"Score" and "winning".** A cooperative game has no winner. The players share one potential, and play converges rather than ends. The documentation says *metrics* and *how play is judged*, never "score" or "win".
5. **Strategy.** A strategy belongs to a player and is never part of the game. The game sets the moves open to a player; how a player chooses among them is the player's own.
6. **The referee.** The game's own checks enforce what is admissible, so the rules partly enforce themselves. Human enforcement of what is permissible stays in the situation layer, with governance.

## 5. One more conjecture: Ostrom's levels are "who makes the rules"

Ostrom separates three levels of rules:
- operational rules govern play;
- collective-choice rules govern who may change the operational rules, and how;
- constitutional rules govern who may change the collective-choice rules.

That maps onto the roles: operators act at the operational level. The designer and governance act at the collective-choice level: the designer writes the changes, governance adopts them, and the custodian releases them. Governance's own charter is constitutional. The custodian's provisioned resources and governance's goals and values are the two sides of his constitutive sandwich. This needs verifying against Ostrom (2005) before the documentation leans on it, as does the conjecture in `glossary-frame.md` §2.

## 6. For his decision

1. Layers named **situation**, **game** and **dynamics**, with the game as the thread: played, built and analysed.
2. **Operator** with "players of the game" once, or **player** everywhere.
