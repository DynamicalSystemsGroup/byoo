# byoo glossary: draft for review

Draft of 27 Dec 2026, for the chief engineer's review and edits. It follows his rulings and directions of that morning (`work-packages/MISSION-2-decisions.md`), the systems engineering spine (`se-spine.md`) and the game vernacular inventory (`game-vernacular.md`). Once agreed, it replaces the first mission's `glossary.yaml` for Mission 2 and is what WP20 enforces.

## Preamble

**What byoo does, in one sentence: it overlays a potential game onto a fieldsite to coordinate behaviour.** The game is laid over existing practice and does not replace it. The site is surveyed before the game is designed. An overlay gives the potential only if it brings the game's **machinery**, the procedures players actually use. When the players build and revise that machinery themselves, it is **terraforming**: the game made by you.

**One thread: the game.** Every term is about a game: how it is played, how it is built, and what its rules guarantee. A game is designed by a game designer, adopted by governance, provisioned by a custodian, and played by players.

**Two principles for every game.**
1. **Make the right way the easy way.** What is right comes from governance. The game makes it the path of least resistance for players.
2. **As simple as possible, but no simpler.** The goal is the regularity of aggregate behaviour that results, not the model. The simplest world model that produces the desired behaviour is the one to build, and the model's fidelity is not itself an objective. A legible, interpretable game is easier to govern, and so more legitimate.

**Three layers, three anchors.** Each term belongs to the layer whose readers use it. The theory grounds the software and the guidance, but no user has to learn it:

| Layer | The game as | Anchor | Who needs it |
|---|---|---|---|
| **Mission** | played by a team of humans and agents at a fieldsite, toward several goals that compete and are met well enough, not maximised: often a constraint satisfaction problem | Ostrom, each idea attributed to its published source | everyone; governance and players live here |
| **Game** | built and run, across the whole V | AI engineering: MCP servers, harnesses, executable specifications | the game designer and the custodian, with working competency, not deep expertise |
| **Dynamics** | analysed: a dynamic game with a potential, and what its rules guarantee when players cooperate, when some do not, and when the fieldsite pushes back | cooperative control and potential games (Marden and Shamma); *From Nash to Lyapunov*; *Protocols and Institutions* | no one has to. It is built into the software and the guidance, for anyone who wants the details |

**Not only cooperative play.** The theory is called cooperative control, but byoo's guarantees do not depend on players cooperating. A guarantee holds for every allowed action, whoever takes it and whatever they intend. The rules bound the harm any player can do while staying within them, and the game is built to recover from shocks and attacks from its fieldsite. The documentation says this in plain words, never assuming the reader knows control theory.

**Who it is for.** The ideal user is an organisation with a governance use case and little AI engineering competency. Its game designer needs to work in the game layer. The cases come first, and the theory defines them and interprets their results.

**Rules for the glossary.**
1. One object, one name.
2. A word that means different things in different fields is reserved for one sense (see *Restricted words*).
3. Standard terms are assumed from their source, not redefined.
4. A term no page uses is removed.

## The game and its setting (mission layer)

| Term | Definition | Notes | Replaces |
|---|---|---|---|
| **game** | A set of rules, a world model and measures, put together by a game designer, adopted by governance, and run on a custodian's provision. Each adopted version is a **game version** | `Game` in code. The thread of the documentation | configured design, concrete class |
| **game in play** | A game together with its players. What is governed is its behaviour over time | The system of interest | organisation (in its arena sense) |
| **fieldsite** | The real setting a game in play is overlaid on: the organisation, its people and practices, the work, and the world. It is surveyed before the game is designed, and the game touches it only through hookups | Closer to Ostrom's field studies; the systems engineering word is *operational environment* | environment, world |
| **goals** | What governance wants the game in play to achieve at its fieldsite. There are usually several, and they compete. They are balanced and **satisficed** (met well enough, within limits), not one of them maximised | Often a constraint satisfaction problem | objectives (at this layer) |
| **stakeholder** | Anyone the game in play affects. The four roles are stakeholders, and so are those affected by its outcomes | | |
| **play** | The moves players make and the changes they cause, step by step. Fast | | interaction, behaviour |
| **revision** | A change to a game, written, adopted and released through configuration management. It produces a new game version. Slow | Ostrom's collective-choice level (*Governing the Commons*, 1990) | rule change, governance action |
| **terraforming** | Revision done by the players themselves: the people whose behaviour the game coordinates build and revise its machinery | Rennie, ethnography of SourceCred (*Digital Culture & Society*, 2024). The "by you" in byoo | self-governance (in this sense) |
| **regularity** | A pattern that the tracked data of play shows holding over time | Observed; compare *guarantee* | institution (observed) |
| **rules-in-use** | How players actually behave: norms, workarounds and habits beyond what the game's rules require | Ostrom, Gardner and Walker (1994). byoo never encodes them | shared strategies, norms |
| **validation** | Judging whether the game in play serves its goals in its fieldsite. Done by people | Compare *verification* | |

## Roles

| Term | Definition | Notes | Replaces |
|---|---|---|---|
| **governance** | Sets the goals, provides resources and authority, adopts revisions, and is accountable for the game in play. Who holds it, and how they decide, is for the user | | command |
| **game designer** | Writes the game (its world model, rules and measures) and reads the data of play to propose revisions | Works in the game layer | game provider |
| **custodian** | Provides and secures the game's material side (infrastructure, hookups and security), releases adopted versions, and keeps the event log | | deployer, operator of the system |
| **player** | Anyone who plays a game through a role: a participant, or an agent acting for its principal. byoo does not prescribe which kind of player one is | Ruled 27 Dec | operator |
| **participant** | A human player (proposed, replacing *operator*) | Ostrom's word for whoever holds a position in an action situation, here kept to humans. Avoids the "system operator" reading, which belongs to the custodian | operator |
| **agent** | A machine player that makes moves for a principal, within the constraints its role sets. An assistant that only advises, while a participant makes the move, is a tool, not a player | byoo keeps *agent* for machines. In the wider principal-agent sense a participant may also act for the organisation; the glossary says *acts for* there (BlockScience, "A Systems Engineering Perspective on AI Agents", 2025). A game may separate what participants and agents can do through its roles | |
| **principal** | Who an agent acts for: it sets the agent's purpose, provides it, bounds what it may do, and answers for what it does, because accountability follows authority. Either the organisation as a whole, in which case the custodian provides the agent and is its **handler**, or a participant who brings the agent, such as an AI assistant | The principal-agent pair is the atom of play. Most participants are expected to play with an assistant | |
| **mandate** | Governance's versioned goals, resources and authorities, given to the game designer and the custodian | Ostrom's constitutional level, set outside byoo | |
| **reporting** | What the game designer gives governance: read-only, rolled-up views of play | | reporting pipeline |

## The parts of a game (game layer)

| Term | Definition | Notes | Replaces |
|---|---|---|---|
| **socket** | A part of every game, with a fixed function and an interface contract. The game designer supplies a component for each | | slot, part |
| **component** | What the game designer supplies for a socket. It may be built in any way that meets the contract | | concrete class, filling |
| **world model** | The game's local model of the world it plays in: the state it tracks, the types of its facts, and its **laws of motion**. It is an approximation, good enough for effective play, not a model of the whole fieldsite. Required | The state-space model of the plant | domain ontology |
| **laws of motion** | How the state of play changes: in response to an action, and on its own as the fieldsite moves | Part of the world model. The plant's dynamics | (lost) |
| **rules** | Which actions are allowed, by whom, at which stage of play, and under what conditions: stages, actions, transitions and guards. Required | Rules-in-form. In the dynamics layer, the allowed actions | process ontology |
| **roles** | Which positions players can take, and how a player's claims map to them | The socket where participants and agents may be separated | |
| **metrics** | Named measures over the state of play. Each is a loss (lower is better), usually with a level that counts as good enough. Together they are the game's potential | Measures of performance | losses |
| **tracking** | What the game records about its own play: which events, with which fields | | logging policy |
| **coupling** | A rule where two sockets meet. Six, each with a default: **grants** (roles and rules), **condition reads** (rules and world model: what each guard reads and each action writes; required), **metric bindings** (world model and metrics), the **descent rule** (rules and metrics), **rule tracking** and **world tracking** (tracking with rules or world model) | | secondary socket, coupling policy, C-K1 to C-K6 |
| **descent rule** | How an action must move the metrics: elementwise (no metric may rise), directional, or inform only | Where a guarantee comes from | |
| **default** | What a socket or coupling does when the designer supplies nothing | | empty-socket default |

## Playing (game layer)

| Term | Definition | Notes | Replaces |
|---|---|---|---|
| **state of play** | What the game records as true now: the current values in its world model | | state, situation (narrow) |
| **action** | A move a player can make: **write** (changes the state of play), **read** (looks something up), or **execute** (calls on an oracle to do work) | | |
| **action situation** | What one player faces at one moment: what it can see, what it can do now, and the machinery that turns its choice into a carried-out move | Ostrom's term (*Understanding Institutional Diversity*, 2005), made precise per player | situation (local) |
| **listing** | The actions a player may take now, each with its relevant information | What the player sees of its action situation | |
| **relevant information** | What an action declares it needs read, shown or computed before a player chooses | | |
| **machinery** | The working procedures of a game that turn a player's choice into a carried-out move: the step, the hookups and their checks, served to players as executable SOPs (an MCP server) | Without it, an overlay is a description, and the potential does not hold | SOP (in prose) |
| **step** | One turn of play: a player's request checked, decided, applied and tracked | | |
| **case** | One item moving through the stages of play, such as one order or one ticket | | |

## The custodian's provision (game layer)

| Term | Definition | Notes | Replaces |
|---|---|---|---|
| **provision** | What the custodian provides for a game to run: infrastructure, hookups and security | The enabling system | |
| **deployment** | A game version running on a provision, with its hookups connected | | instance |
| **hookup** | A connection between a game and its fieldsite: a **sensor** (reads facts), an **actuator** (carries out actions) or an **oracle** (answers questions the game cannot compute itself) | | |
| **event log** | The custodian's stamped, versioned record of every step | | log |
| **tracking entry** | One record the game's tracking writes | | log entry |

## Building and checking (game layer)

| Term | Definition | Notes | Replaces |
|---|---|---|---|
| **interface contract** | What a component must meet to fill a socket, at two levels: the **standards level** (an external standard, such as RDF or SCXML) and the **type level** (the Python protocol byoo checks) | | |
| **ontology** | Used only at the standards level, for a world model or rules written in a standard ontology language such as RDF or OWL | The name keeps it: bring your own ontology | (overused) |
| **verification** | Checking that a game is as adopted and runs as written. Done by byoo's checks and the designer's tests | Compare *validation* | |

## What the rules guarantee (dynamics layer)

| Term | Definition | Notes | Replaces |
|---|---|---|---|
| **potential** | The metrics taken together, as one quantity that play should not increase. Low enough is the aim, not a single optimum | Marden and Shamma | |
| **allowed actions** | The actions the rules permit in a given state of play | *Protocols and Institutions*: admissible actions | |
| **guarantee** | A property the rules keep, whatever allowed action a player takes: here, that the potential does not rise | Designed; compare *regularity*. A Lyapunov argument | institution (designed) |
| **adversarial player** | A player who acts against the goals while staying within the rules | The guarantees cover such players, because they hold for every allowed action | |
| **harm bound** | A limit on how far any allowed action, or any run of them, can worsen the metrics, whoever takes it | Where the guarantee is weaker than strict descent (directional or inform only), the bound says how much harm remains possible | |
| **disturbance** | A change from the fieldsite, accidental or hostile, that pushes the state of play off course: a failure, a shock, an attack | Plain word for a perturbation | perturbation |
| **recovery** | How play brings the metrics back after a disturbance, and how quickly | Plain word for stability under disturbance | robustness, stability (to a general audience) |
| **convergence** | Play settling toward states where the potential is low, under weak assumptions about how players choose | *From Nash to Lyapunov* | |

## Restricted words

| Word | Use only for | Otherwise say |
|---|---|---|
| policy | not used as a term | rules, coupling, grants, the descent rule; for an agent's behaviour, *how it plays* |
| ontology | the standards level | world model, rules |
| protocol | MCP, the wire protocol | rules |
| agent | a machine player | player (both kinds) |
| control | the dynamics layer | governance, decision rights, rules |
| goal | the mission layer | metrics (game layer), potential (dynamics layer) |
| situation | only in *action situation* | fieldsite, state of play |
| institution | not used | guarantee, regularity |
| cooperative | the dynamics layer, with *harm bound* in reach | shared measures; players working toward the same goals |
| stability, Lyapunov, equilibrium | the dynamics layer | recovery, guarantee, where play settles |
| model | only in *world model* | game, component |
| win, score, gamify | not used | metrics, how play is judged |
| organisation | the user's own organisation only | game in play, fieldsite |

## Open for his review

1. Whether *rules* is the right name for the socket that was the process ontology. It reads well, but it is broader than the socket alone, since roles and couplings are rules too.
2. *Provision* for the custodian's side, or another word.
3. Whether *mandate* and *reporting* stay as terms or become plain prose.
4. *Rule tracking* and *world tracking* for C-K5 and C-K6.
