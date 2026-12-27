# byoo glossary: draft for review

Revised draft, 27 Dec 2026, 13:29. It accounts for the chief engineer's rulings and directions of that day, through 13:21 (`work-packages/MISSION-2-decisions.md`). Earlier drafts are in git history. Each entry starts from the word people will use anyway, and byoo's sense stays close enough to the everyday sense that the glossary clarifies rather than corrects.

## What byoo does

**byoo is a framework for importing an ontology, specifying a game, and putting it into operation, so that participants at a fieldsite take purposive, coordinated action.**

Under the hood, the *game* is a dynamic game overlaid onto the fieldsite; where it has metrics, they make it interpretable as a potential game. This overlay is practically useful only if it brings working machinery, the procedures participants actually use to play, and, through its metrics and ledger, a means to evaluate outcomes. The game becomes a governance surface for an organisation populated by participants within the fieldsite.

**Seen from above:** governance gives a game its purpose, and the custodian gives it its facilities. Between them, the designer builds the game and the players play it.

Underneath, a game is a distributed control system. It sees the world only through a world model that respects what can be observed and what can be acted upon. A game respects the limits of this representation and works effectively and legitimately within those limits.

**Every game is a dynamic game.** Play moves a state of play forward through time under the game's laws of motion. A game **must** have a world model and rules, the two ontologies the user brings. It **should** have roles, metrics, a ledger and playbooks, each optional but easy to add, and it **may** have couplings. Its **game profile** says which of these it fills: a *bare game* has only the two it must have, and a *full game* has every one it should. An empty slot is not model-free: it is a modelling choice.

**Three principles for every game:**
1. **Make the right way the easy way.** What is right comes from governance.
2. **As simple as possible, but no simpler.** A stable pattern of behaviour is the goal. Build the simplest world model that reliably produces it.
3. **Evolve the game rather than future-proof it.** Legible and effective is more legitimate than future-proofed but inscrutable. Configuration management and release control can be used to implement rules about changing the rules.

**How to read the entries.** Each gives the everyday sense, byoo's sense, and the gap between them:
- **same:** use the word as people already do;
- **narrower:** byoo means one part of the everyday sense, and says so once;
- **defined:** a word people will not know, which byoo has to define.

**The name.** byoo stands for *bring your own ontology*, and is said "by you", for the self-governance it serves. *Ontology* has its computer-science sense. It is a designed artifact that specifies the vocabulary for modelling a domain: its classes of things, their attributes and relationships, what each means, and the constraints on using them consistently. It sits at the level of meaning, apart from any implementation, and may take any form, from a plain glossary to a logical theory; an RDF or OWL ontology is one narrower way to write one (Gruber, *Ontology*, in the *Encyclopedia of Database Systems*, 2009; [PDF](https://tomgruber.org/writing/definition-of-ontology.pdf)). What a user brings is their game's ontology: at least its world model and rules, and whatever else they add, such as what an identity is. To commit to an ontology is to keep what one says and does at an interface consistent with it, whatever one's internal workings. So a game's players, people or agents, commit to its world model and rules at the game's interface, and need not think in those terms inside. byoo's ontologies explicitly include dynamics. The laws of motion are part of what is specified, as constraints on how the state of play may change.

The theory behind byoo comes from three places: Ostrom's work on rules, at the top; AI engineering, in the middle; and cooperative control and potential games, at the bottom. It is built into the software and the guides, and no reader needs it to use byoo.

## 1. People and roles

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **participant** | someone who takes part | Any person involved with a game, in any role. Participants are always human | same |
| **governance** | who decides, and how | Whoever sets the goals, provides resources and authority, adopts changes to the game, and answers for it. byoo does not say who that is or how they decide | same |
| **game designer** | someone who designs games | Writes the game, calibrates its metrics, reads the ledger and logs, and proposes changes | same |
| **custodian** | a caretaker of something held in trust | Provides, runs and secures the game's facilities, puts adopted versions into use, and keeps the logs | same |
| **player** | someone who takes part in a game | Whoever makes moves inside the game. Inside the game it is always just *player*, never saying whether a participant acts directly, with an assistant, or through an agent. Every player has an identity in the game's own sense, which may be none (see *identity*) | narrower |
| **identity** | who someone is | What a game holds of who a player is. What an identity is belongs to the ontology the user brings: anything from nothing, for anonymous and indistinguishable players, to a strict identity regime. byoo binds only to an abstract contract; identity standards (ISO/IEC 24760-1, Trust over IP, W3C verifiable credentials) are ones a component may meet, never dependencies | narrower |
| **agent** | an AI agent, which acts for someone | An AI agent acting for a principal. Used outside the game; inside it, an agent is a player | same |
| **principal** | who an agent acts for | The participant or organisation an agent acts for, which provides it, bounds what it may do, and answers for what it does. When the organisation is the principal, the custodian provides and handles the agent | same |
| **assistant** | an AI that helps a person | An AI that helps a participant. It is a tool while it only advises, and an agent once it makes moves itself | same |
| **stakeholder** | anyone with a stake | Anyone the game affects: the participants, and those affected by what it does at the fieldsite | same |

## 2. The game and its setting

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **game** | an activity with rules and players; also a pastime | A world model and rules, usually with roles, metrics, a ledger and playbooks, that players play to coordinate real work. Each adopted version is a *game version* | narrower. Say once that the game is serious work |
| **fieldsite** | a real place studied in the field | The real setting a game is laid over: the organisation, its people and practices, the work, and the world. It is studied before the game is designed | narrower |
| **world** | everything out there | What lies beyond the game at its fieldsite, which the game can only observe and actuate | same |
| **goals** | what we are trying to achieve | What governance wants the game to achieve at its fieldsite: its purpose, made specific. There are usually several, and they compete, so they are balanced and met well enough, not maximised | same |
| **machinery** | the working parts | The procedures that turn a player's choice into a resolved move, and an actuation where there is one. Players meet it, with the game's playbooks where it has them, as SOPs. Without it, a game is only a description | narrower |
| **facilities** | the buildings and services something needs to operate | Everything the custodian provides and runs for a game, taken together: where it runs, its storage, its hookups, the means of sign-in and access, the logs, and the means to release a version. Governance gives a game its purpose; the custodian gives it its facilities | narrower |

## 3. Playing

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **situation** | the circumstances someone is in | What one player faces at one moment: what it can see, which actions it can take, the machinery that resolves its choice, and the playbook, where there is one, that guides it. A formalisation of Ostrom's *action situation* (*Understanding Institutional Diversity*, 2005), cut to one player | narrower |
| **action** | something someone does | A kind of thing a player can do in its situation: **read** (query: look something up inside the game), **write** (change the state of play) or **execute** (ask an oracle to work something out) | narrower |
| **query** | a question put to a database | A read: looking something up inside the game, in the state of play, the ledger or the listing. It never leaves the game; a question the game cannot answer from inside goes to an oracle | same |
| **move** | something a player does in a game | One action a player takes, now. The game **resolves** it: checks it, applies it to the state of play, and enters it in the ledger | same |
| **outcome** | how something ended | How a move was resolved: refused, stale (the world changed since the player looked), applied, or applied and actuated. A warning can come with any of them | narrower |
| **rules** | what is allowed and what is not | What a player may do, at which stage, and under what conditions. A move must be both **admissible** (the world model allows it) and **permissible** (the player's role allows it). Admissibility depends only on the state of play, never on who is moving; permissibility depends on who is moving, through the roles. The rules handle how the two meet, and keep track of where each case stands. These are the written rules; how people actually behave can differ | same |
| **role** | a part someone plays; a job | A position in the game. It sets which actions are permissible for the player who holds it, so permission attaches to players through roles. A game with no role differentiation has one role, held by every identified player. The roles slot also holds players' identity: who each one is, and which roles they hold. If it leaves identity empty, identity is inherited from the systems the game acts on, such as the accounts people already have there. A game with no roles slot at all is *permissionless* | narrower |
| **case** | one instance of something to handle | One item moving through the stages of play, such as one order or one request | same |
| **stage** | a step in a process | One of the named steps a case moves through, as the rules lay them out. The stage decides which actions are afforded, and each stage limits what may be written | same |
| **session** | a period of use | A bounded sequence of related activity by one player in the game: it is started and ended, and what happens in it belongs together; the player may be a participant acting directly or through an assistant or agent. Its natural implementation is a session in the AI engineering sense, such as a conversation or an agent run, but byoo does not define it that way | same |
| **call** | a request | One request to the game: a look at the listing, or a move | same |
| **listing** | a list | The actions a player may take now, with what it needs to see to choose | narrower |
| **playbook** | a set of plays for given situations | The game's guidance for a situation: a markdown file saying what to do, once the state of play, role and stage have narrowed the choices. A person, an assistant or an agent can read it. It is guidance, not rules: the machinery enforces the rules, and the choice stays the player's | narrower |
| **SOP** | a standard operating procedure | What players meet in a situation: the machinery, which enforces the rules through tools they call, and the playbook, where there is one, which guides their choice | narrower |

## 4. Between the game and the world

A game is a control system. These words keep apart what happens inside its model and what reaches the world.

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **hookup** | a connection | How a game reaches its fieldsite: a **sensor** takes readings, each carrying its source, an **actuator** actuates, scoped to what it is provisioned to do and returning a receipt, and an **oracle** answers a question the game cannot answer by querying itself (see *oracle*). The custodian keeps hookups calibrated and secure, and replaces any that are compromised | narrower |
| **oracle** | a source of authoritative answers | A hookup: a machine provided outside the game to answer a question the game cannot answer by querying itself. Its contract is a question in and an answer out, each interpretable through a declared schema or data dictionary that says what it means; whatever sits behind it, such as a model, a solver, a service or a lookup elsewhere, is free and hidden. Executes and couplings are answered by oracles. An oracle never acts on the world, and what it returns is an answer, not a reading: outside data about the world arrives through a sensor | narrower |
| **world model** | in AI, a model of how the world works | The game's local, simplified model of the world it plays in: the facts it tracks, and its laws of motion. Good enough for play, not a model of everything, and judged by whether it serves play, not by whether it is true (Clarke and Primo, *A Model Discipline*, 2012) | narrower |
| **state of play** | where a game stands | The current values of the world model's facts. It is the game's picture of the world, not the world | same |
| **laws of motion** | physics | How the facts change: when a move is applied, and on their own as the world changes | narrower |
| **reading** | what an instrument shows | What a sensor returns from the world: a value, with which sensor took it, how, and when. A reading never arrives unqualified. Its source is what lets a game resist spoofing, keep its sensors calibrated, and drop or replace a sensor that is hacked, attacked or no longer useful | narrower |
| **observation** | seeing something | A reading taken into the state of play: the world reaching the game, whatever caused the change | same |
| **actuation** | making something move | The game acting on the world through a named actuator, for a resolved move: code shipped, money moved. An actuation never goes out unqualified. It carries which move and player it serves, what was asked, and when. The actuator returns a receipt, and only a later reading confirms what changed. Only an applied write can actuate, and only if the facts it relied on have not changed since they were observed | narrower |
| **receipt** | proof that something was done | An actuator's own report of what it did for an actuation, or that it failed. It says what the actuator did, not what changed in the world; only a later reading confirms that | narrower |
| **observability** | how much can be seen | What the game can know about the world through its sensors, and so what it cannot | narrower |
| **controllability** | how much can be steered | What the game can change in the world through its actuators, and so what it cannot | narrower |

## 5. Measuring and recording

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **measure** | how something is quantified | A quantity computed from the state of play. A reading is about the world; a measure is about the game's picture of it | same |
| **metric** | a number used to judge performance | A measure conditioned to be comparable with the others. Together the metrics make the game interpretable as a potential game: a quantified surrogate for governance's goals, not a fact about the world. Each has an acceptable range. Conditioning is the designer's calibration work; most people need to know it was done legitimately, not how | narrower |
| **potential** | (none) | One function, built from the metrics, that improves when any player improves its own position within the rules. Where it exists, the game is interpretable as a *potential game*, and coordination follows from each player pursuing its own aims (Marden and Shamma, *Game Theory and Control*, 2018) | defined |
| **ledger** | a book of accounts | The record of the trajectory of play: each move, by whom and why, its outcome, and any actuation. It shows that the rules were followed (procedural legitimacy) and explains movements in the goals on drill-down; it is used to validate behaviour | narrower |
| **logs** | low-level system records | The custodian's detailed record of every session and call, used to verify the implementation. The designer may read them too. They come with the tooling, as part of the facilities, so every game has them; they are not a slot | same |
| **reporting** | summaries for decision-makers | Rolled-up views of the ledger for governance | same |

## 6. Building and changing a game

For game designers and custodians.

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **slot** | a place where something fits | A part of a game with a fixed job and a contract, where a component drops in. A game **must** fill the world model and the rules. It **should** fill the roles (with players' identity), the metrics (goals quantified, each with an acceptable range), the ledger, and the playbooks; each is optional but easy to add. It **may** add couplings. An empty slot is not model-free: it is a modelling choice | narrower |
| **component** | a part | What a designer supplies for a slot. It may be built any way that meets the contract | same |
| **coupling** | a link between two parts | An optional rule linking slots, such as a permission that holds only while a metric is in its acceptable range. A coupling is an oracle answering a boolean question over boolean facts from the slots. Its booleans are three-valued: true, false, or cannot be determined, and an unknown fact never silently counts as false. Its contract is these values in and one out, with the schemas that say what each one means. A coupling over a few facts can be read whole as a truth table. Those belong to the ontology the user brings, so a coupling can be anything behind its contract without adding to the framework. Always possible, though sometimes bespoke | narrower |
| **game profile** | (none) | Which optional slots a game fills: roles or none (*permissionless*), metrics or none (*unquantified*), a ledger or none (*memoryless*), playbooks or none, and couplings or none. Every byoo game is a dynamic game; the profile says what kind | defined |
| **permissionless** | open to anyone | A game with no roles slot: admissibility alone decides what anyone can do, so it has no identity-based permissions, and its players need no distinguishing identity | narrower |
| **unquantified** | not put into numbers | A game whose goals are not rolled up into metrics. Readings and measures still exist. It is not interpretable as a potential game, and some games fit their situation better this way, since metrics are surrogates for real goals | narrower |
| **memoryless** | without memory | A game that keeps no ledger. Records still exist, but none is reduced to a record of its trajectory, so procedural legitimacy cannot be shown. Its next move depends only on the current state of play (Markov, in control terms); with a ledger, couplings can read history | narrower |
| **bare game** | (none) | A game with only the two slots it must have: permissionless, unquantified, memoryless, and without playbooks | defined |
| **full game** | (none) | A game with every slot it should have: roles, metrics, a ledger and playbooks. Couplings remain optional | defined |
| **deployment** | putting something into use | A game version running on the custodian's facilities, connected to its fieldsite | same |
| **integration** | putting parts together so they work as one | Connecting a game to its fieldsite: its hookups, the tools participants already use, and, where the roles slot leaves identity empty, the identities those systems already hold. The assembled whole is then verified. Done by the custodian with the designer, again whenever a hookup changes | same |
| **calibration** | adjusting an instrument so it reads true | Keeping readings true, actuations as asked, and metrics comparable. The custodian calibrates hookups. The designer calibrates metrics, which is the conditioning that turns a measure into a metric. It is ongoing, not a one-off | same |
| **rules of change** | how the rules get changed | The rules by which a game's own rules change: who may propose a revision, how it is decided, and how it is adopted and put into use. Governance sets them on its surface; play cannot change them. They are themselves part of the rules, and they name who adjudicates. In Hart's terms, secondary rules: rules about rules | same |
| **adjudication** | settling a dispute | Settling, after the fact, a dispute the rules did not settle in advance, by whoever the rules of change name. Its outcomes can lead to a revision | same |
| **revision** | a change | A change to a game: written, adopted under the rules of change and put into use, producing a new game version. The adopted version is the one in force. Slow, where play is fast | same |
| **verification** | checking it was built right | Checking that the game is as adopted and runs as written. The logs serve it | same |
| **validation** | checking it is the right thing | Judging, as people, whether the game is fit for its purpose at the fieldsite. It is not a proof that the game is correct. The ledger serves it | same |

## 7. What the rules guarantee

These words appear when someone asks whether a game can be trusted, or what could go wrong. They are plain words for ideas from control and safety engineering, which the crosswalk maps; the theory is available, not required.

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **envelope** | the limits within which something operates safely | The range of play that counts as acceptable: every metric within its acceptable range. Set by governance's goals, encoded by the designer | narrower |
| **guarantee** | a promise | What the rules ensure, whatever permitted moves players make: that play the game mediates stays within the envelope, and that it tends to return to the envelope if a disturbance knocks it out | narrower |
| **reach** | what could happen | Every state of play the rules allow from here, whatever players choose. What lies outside the reach cannot happen through play | narrower |
| **harm bound** | (none) | How far outside the envelope any player can push play while keeping to the rules, whatever it intends: the edge of the reach, measured against the envelope | defined |
| **sensitivity** | how strongly something responds | How much play changes when something small changes: a reading, a setting of the game, one player's move. A game with low sensitivity is harder to manipulate and easier to trust | same |
| **hazard** | a source of danger | A state of play outside the envelope that could lead to harm at the fieldsite. The rules are written to keep play away from hazards (Leveson, *Engineering a Safer World*, 2011) | same |
| **disturbance** | an upset | A failure, shock or attack from the world that pushes play off course | same |
| **recovery** | getting back to normal | How play returns to the envelope after a disturbance, and how quickly | same |
| **pattern** | something that keeps happening | A regularity the ledger shows holding over time | same |
| **governance surface** | the controls a governing body can reach | The parameters through which governance can change the game: the goals and acceptable ranges, the rules and the rules of change, the roles, and the resources. What governance sees comes back separately, through the metrics, the ledger and reporting. It should be large enough to keep the goals reachable and no larger, since a larger surface also widens reach into harm. Players are the fast inner loops of play; governance closes a slower outer loop around them, steering the game rather than making moves | defined |
| **black box** | something judged only by what it does | A game seen only by its behaviour. Governance judges play this way (is it effective, within the envelope and toward the goals?), but steers through the glass box, on its governance surface | same |
| **glass box** | something you can see into | A game whose rules, and its rules of change, anyone can read without touching its implementation. Effectiveness can be judged from outside, but substantive and procedural legitimacy need the glass box | narrower |
| **white box** | something open to full inspection | A game open down to its implementation: the code, the facilities and the logs. This is the designer's and custodian's view, used for verification | narrower |
| **legitimacy** | being accepted as rightful | Whether a game and its changes are accepted as rightful. It has three senses, which can disagree. **Substantive:** the participants judge its rules and outcomes good, by their values and its purpose. **Procedural:** the rules were followed, and changes came through the rules of change. **External:** other systems, such as another organisation, a regulator or a state, accept it; each judges for itself, and they need not agree with the participants or with each other. The first two are internal to the game; the third is conferred from outside, and it matters at the hookups, where actuation depends on others accepting what the game does. Procedural legitimacy can be proved from the ledger. Substantive legitimacy is argued, because what counts as good is contested, and the metrics and models encode the designer's assumptions, which must stay open to revision; contested substance is settled through the rules of change, whose procedural legitimacy lets a disputed outcome stand | narrower |

## 8. Words to avoid

| Word | Why it misleads | Say instead |
|---|---|---|
| turn | In AI engineering it is one exchange in a conversation or one pass of an agent loop, which may hold many calls | move; session |
| effect | It blurs the game's model and the world | actuation, then observation |
| policy | It means different things in public policy, control, AI and software | rules, role, coupling |
| ontology | A specialist word, with other senses in philosophy | world model, rules. Kept in the name, in Gruber's broad sense (see *The name*). Its narrower semantic-web sense, an ontology written in RDF or OWL, appears only where a component uses those standards |
| protocol | It means MCP here, and rules elsewhere | MCP; rules |
| control (on its own) | It suggests command and control | governance; actuation; controllability |
| institution | Contested, and too abstract | guarantee, pattern |
| operator | It suggests a system operator, the custodian's job | participant, player |
| socket, port | Socket suggests web sockets; in byoo's code a port is an interface to a store, and to most readers a network port | slot |
| measurement | In control engineering it is a sensor's output, too close to *measure* | reading |
| game form | In mechanism design it means a game without payoffs, so it cannot name a profile that includes metrics | game profile; unquantified |
| skill, skill file | It assumes an AI reader, and a player may be a person | playbook |
| model (on its own) | It could mean several models | world model; the designer's analysis |
| cooperative | It suggests the game trusts everyone | shared goals; and state the harm bound |
| optimise, maximise | Goals are balanced and met well enough | balance, meet, satisfy |
| win, score, gamify | They trivialise the game, and no one wins a shared game | metrics, how play is going |
| autonomous | It suggests no one answers for an agent | agent, with its principal |
| simulation mode, production mode | byoo cannot tell the two apart, and does not need to | a game played at a fieldsite, or in a test |

## 9. Code names to change at the terminology refactor

| Code today | Glossary word |
|---|---|
| `step` | resolving a move |
| `land` | actuation |
| `observe` | reading, then observation |
| answer | outcome |
| domain ontology | world model |
| process ontology | rules |
| tracking | the ledger's tracking |
| event log | logs |
| oracle, for a metric's loss functions | measure, computed from the state of play; *oracle* is kept for outside hookups |
| queries, for an oracle's inputs | an oracle's question; *query* is kept for looking something up inside the game |
