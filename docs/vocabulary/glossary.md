# byoo glossary

Approved by the chief engineer on 27 Dec 2026 at 15:25, as byoo's vocabulary from Mission 3 on (`work-packages/MISSION-2-decisions.md`). It changes only by his ruling, recorded there; section 9 was extended by his ruling at 15:47, and *policy* added by his ruling at 16:25. His rulings of 29 Dec 2026 (the seven entries *adapter*, *assessment*, *binding*, *plugin*, *realisation*, *resolution* and *rig*, and the rows they change) are recorded in `work-packages/MISSION-3-decisions.md`. His ruling of 31 Dec 2026 at 15:47 (*bundle*, and *envelope*'s retired use in section 9) is recorded in `work-packages/WP30-decisions.md`. His ruling of 1 Jan 2027 at 10:19 (*organisation*) is recorded in `work-packages/MISSION-2-decisions.md`. The entries are in three tiers: *Start here* holds the words a designer meets first, sections 1 to 7 the vocabulary the contracts use, and sections 8 and 9 the rest. The tiers order the entries and change no definition; they are the ACE's call under the chief engineer's mandate (`work-packages/MISSION-3-decisions.md`, 1 Jan 2027, 15:11 and 15:30). The entries *base* and *guard*: his ruling of 1 Jan 2027 at 16:09, recorded there. The entries *role*, *identity*, *slot* and *integration*: his ruling of 1 Jan 2027 at 18:14; the entry *rules*: his ruling at 18:54; the entry *world model*: his ruling at 19:03; each recorded there. Earlier drafts are in git history. Each entry starts from the word people will use anyway, and byoo's sense stays close enough to the everyday sense that the glossary clarifies rather than corrects.

## What byoo does

**byoo is a framework for importing an ontology, specifying a game, and putting it into operation, so that participants at a fieldsite take purposive, coordinated action.**

Under the hood, the *game* is a dynamic game overlaid onto the fieldsite; its designer may configure one or more potentials from its metrics, which make it interpretable as a potential game, and a game need have none. This overlay is practically useful only if it brings working machinery, the procedures players actually use to play, and a way to evaluate outcomes, through metrics or by judgement, left open to adjudication. The game becomes a means of governing an organisation populated by participants within the fieldsite.

**Why software.** byoo moves the locus of coordination from tacit agreements and documents into a natively version-controlled substrate. Its world models remain tools; the substrate is what transforms. This is self-governance after endemic generative AI.

**Seen from above:** governance gives a game its purpose, and the custodian gives it its facilities. Between them, the designer builds the game and the players play it.

Underneath, a game is a distributed control system. It sees the world only through a world model that respects what can be observed and what can be acted upon. A game respects the limits of this representation and works effectively and legitimately within those limits.

**Every game is a dynamic game.** Play moves a state of play forward through time under the game's laws of motion. Each part is a slot, filled by a component that meets the slot's contract. A game **must** have a world model and rules, the two parts of the ontology the user must bring. It **should** have roles, metrics, a ledger and playbooks, each optional but easy to add, and it **may** have couplings. Its **game profile** says which of these it fills: a *bare game* has only the two it must have, and a *full game* has every one it should. An empty slot is not model-free: it is a modelling choice.

**Three principles for every game:**
1. **Make the right way the easy way.** What is right comes from governance.
2. **As simple as possible, but no simpler.** A stable pattern of behaviour is the goal. Build the simplest world model that reliably produces it.
3. **Evolve the game rather than future-proof it.** Legible and effective is more legitimate than future-proofed but inscrutable. Configuration management and release control can be used to implement the rules of change.

**How to read the entries.** Each gives the everyday sense, byoo's sense, and the gap between them:
- **same:** use the word as people already do;
- **narrower:** byoo means one part of the everyday sense, and says so once;
- **broader:** byoo's sense covers more than the everyday sense;
- **defined:** a word people will not know, which byoo has to define.

**The name.** byoo stands for *bring your own ontology*, and is said "by you", for the self-governance it serves. *Ontology* has its computer-science sense. It is a designed artefact that specifies the vocabulary for modelling a domain: its classes of things, their attributes and relationships, what each means, and the constraints on using them consistently. It sits at the level of meaning, apart from any implementation, and may take any form, from a plain glossary to a logical theory; an ontology in RDF Schema or OWL is one narrower way to write one (Gruber, *Ontology*, in the *Encyclopedia of Database Systems*, 2009; [PDF](https://tomgruber.org/writing/definition-of-ontology.pdf)). What a user brings is their game's ontology: at least its world model and rules, and whatever else they add, such as what an identity is. To commit to an ontology is to keep what one says and does at an interface consistent with it, whatever one's internal workings. So a game's players, people or agents, commit to its world model and rules at the game's interface, and need not think in those terms inside. byoo's ontologies explicitly include dynamics. The laws of motion are part of what is specified, as constraints on how the state of play may change.

The theory behind byoo comes from three places: Ostrom's work on rules, at the top, with governance; AI engineering, in the middle, with the players; and distributed control and potential games, at the bottom, in the game as a control system. It is built into the software and the guides, and no reader needs it to use byoo.

## Start here

The words a designer meets first, in the order [the first game's page](../guides/simple-game.md) lists them. Each is an entry here only; sections 1 to 7 hold the rest of the vocabulary the contracts use.

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **game** | an activity with rules and players; also a pastime | A world model and rules, usually with roles, metrics, a ledger and playbooks, that players play to coordinate real work. Each adopted version is a *game version* | narrower. Say once that the game is serious work |
| **world model** | in AI, a model of how the world works | The game's local, simplified model of the world it plays in: the facts it tracks, and its laws of motion. It declares three updates of the state of play, each possibly empty: what a move does to the facts, the forecast by the laws of motion, and how an observation bears on the facts. A move overwrites the facts it touches for its own check and, through its actuation, in the world, and a later move sees that write only as the world is observed again; an observation overwrites the facts it touches in the state of play; a forecast runs only where a check asks for one. Any uncertainty about the facts is the game's, not the base's. Good enough for play, not a model of everything, and judged by whether it serves play, not by whether it is true | narrower |
| **rules** | what is allowed and what is not | What a player may do, at which stage, and under what conditions. A move must be both **admissible** (the world model allows it) and **permissible** (the player's role allows it). Admissibility depends only on the state of play before the move, the move's parameters, the state of play after it and, where a guard asks, who is moving by their identity, never by their role; permissibility depends on who is moving through the roles alone, and on the case's stage where a rule names one. A guard has three values, true, false or cannot be determined, and may give a reason for the third; what follows from cannot be determined is not fixed in the guard; in a permissionless game every admissible move is permissible. The rules also lay out the stages each case moves through | narrower |
| **case** | one instance of something to handle | One item moving through the stages of play, such as one order or one request | same |
| **stage** | a step in a process | One of the named steps a case moves through, as the rules lay them out. The stage decides which actions are available, and each stage limits what may be written | same |
| **action** | something someone does | A kind of thing a player can do in its situation: **read** (query: look something up inside the game), **write** (change the state of play) or **execute** (ask an oracle to work something out). As a mass noun, as in the opening line, *action* keeps its everyday sense | narrower |
| **move** | something a player does in a game | One write or execute a player takes, now; a read is a query, not a move. The game **resolves** a move: checks it, decides, applies it to the state of play at once or after it has waited, and, where there is a ledger, enters it there. A move may carry an identity, scoped to its case, which a player gives it only where the move must not happen twice; a move with an identity resolves once, and a repeat is the first move | narrower |
| **result** | what something came to | How a move was resolved. The decision is admitted, admitted with a warning, or refused, and a refused decision has no move. An admitted move is applied or queued, and a queued move is applied or becomes stale: it waited, the state of play changed since the player looked (or its write was undone), and it will not now be applied. Applied and stale are final. A result is in the game; it never stands in for an outcome | narrower |
| **player** | someone who takes part in a game | Whoever makes moves inside the game: players are in the game, participants in the world. Inside the game it is always just *player*, never saying whether the player is a person, directly or with an assistant, or an agent. Every player has an identity in the game's own sense, which may be none (see *identity*) | narrower. Say once that an agent can be a player |
| **bare game** | (none) | A game with only the two slots it must have: permissionless, unquantified, memoryless, and without playbooks | defined |
| **rig** | equipment assembled for a purpose | A game version with its binding, deployed or not. A test plays a rig against a stand-in for the world; a deployment is a rig on the custodian's facilities, connected to its fieldsite | narrower |
| **governance** | who decides, and how | Whoever sets the goals, provides resources and authority, adopts changes to the game, and answers for it. byoo does not say who that is or how they decide | same |
| **rules of change** | how the rules get changed | The rules by which a game's own rules change: who may propose a revision, how it is decided, and how it is adopted and put into use. Governance sets them on its surface; play cannot change them. They are themselves part of the rules, and they name who adjudicates | same |
| **revision** | a change | A change to a game: written, adopted under the rules of change and put into use, producing a new game version. The adopted version is the one in force. Slow, where play is fast | same |
| **custodian** | a caretaker of something held in trust | Provides, runs and secures the game's facilities, puts adopted versions into use, and keeps the logs | narrower |
| **base** | what something rests on, or starts from | byoo's own machinery, which checks and applies every move for any game. The contracts say what the base requires and what it offers at each boundary, and assembly is its check of a game. Every game profile, from a bare game to a full game, runs on the same base with nothing added to it | narrower |
| **verdict** | a decision reached after judging | What a check returns: a guard, the role check and the state check give true, false or cannot be determined, with a reason for the third where there is one, and the identification of a caller gives verified, not verified or cannot be determined. An oracle's reply is its answer, not a verdict | narrower |
| **guard** | someone or something that keeps watch and stops what should not pass | A check an action must pass, with its strength: MUST or MUST NOT refuses; SHOULD or SHOULD NOT warns and never blocks. It names a condition, which the rules do not define, and gives true, false or cannot be determined, with a reason for the third where there is one; nothing reads cannot be determined as true or false. A move a MUST guard finds false is refused; one it cannot determine is refused too, unless the binding names a part to handle it, which may hold the move for a person but never lets it through | narrower |

## 1. People and responsibilities

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **participant** | someone who takes part | A person in the world around a game. Participants may take part in its governance, and they experience outcomes, which happen in the world. Participants are always human | narrower |
| **organisation** | a group of people arranged for a purpose | What wraps a game and acts on it: its governance, game designer, custodian and players. It is embedded in the world through its participants and the game's hookups, so a game never specifies it fully: the game declares only its own parts and the roles through which players play it. Players act inside the game; the other three act on it from outside, to keep it fit for the organisation and the world | narrower |
| **game designer** | someone who designs games | Writes the game, calibrates its metrics, reads the ledger and logs, and proposes changes | same |
| **identity** | who someone is | Who a player is, as an identity authority the custodian connects vouches for it; byoo keeps none of it. What an identity is belongs to the ontology the user brings: anything from nothing, for anonymous and indistinguishable players, to a strict identity regime. byoo binds only to an abstract contract; identity standards are ones a component may meet, never dependencies | narrower |
| **agent** | an AI agent, which acts for someone | An AI agent acting for a principal. Used outside the game; inside it, an agent is a player, with a known human principal. Outside the game, an agent whose principal is unknown is treated as a possible threat, not presumed aligned | narrower |
| **principal** | who an agent acts for | The participant an agent acts for, who bounds what it may do and answers for what it does. An agent always has one. When an organisation provides the agent, the custodian provisions and handles it | narrower |
| **assistant** | an AI that helps a person | An AI that helps a participant. It is a tool while it only advises, and an agent once it makes moves itself | narrower |
| **stakeholder** | anyone with a stake | Anyone the game affects: the participants, and those affected by what it does at the fieldsite | same |

## 2. The game and its setting

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **state of play** | where a game stands | The current values of the world model's facts. It is the game's picture of the world, not the world | same |
| **laws of motion** | how things move | How the facts change: when a move is applied, and on their own as the world changes. They encode the game's understanding of cause and effect, in interpretable parts of the ontology the user brings, not claims about the world | narrower |
| **fieldsite** | a real place studied in the field | The real setting a game is laid over: the organisation, its people and practices, the work, and the world. It is studied before the game is designed | narrower |
| **world** | everything out there | What lies beyond the game at its fieldsite, which the game can only observe and actuate | narrower |
| **goals** | what we are trying to achieve | What governance wants the game to achieve at its fieldsite: its purpose, made specific. There are usually several, and they compete, so they are balanced and met well enough, not maximised | same |
| **facilities** | the buildings and services something needs to operate | Everything the custodian provides and runs for a game, taken together: where it runs, its storage, its hookups, the means of sign-in and access, the logs, and the means to release a version | narrower |

## 3. Playing

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **situation** | the circumstances someone is in | What one player faces at one moment: what it can see, which actions it can take, the machinery that resolves its choice, and the playbook, where there is one, that guides it | narrower |
| **role** | a part someone plays; a job | A position in the game. It sets which actions are permissible for the player who holds it, so permission attaches to players through roles. A rule granting an action may name a role, a stage, both or neither: with no role it holds for every role, with no stage at every stage. A game with no role differentiation has one role, held by every player. The roles slot holds no identity: it maps what the identity authority vouches for onto roles. A game with no roles slot at all is *permissionless* | narrower |
| **session** | a period of use | A bounded sequence of related activity by one player in the game: it is started and ended, and what happens in it belongs together | narrower |
| **turn** | a player's go | One pass by a player within a session: for an agent, one pass of its loop; for a person or an assistant, one exchange. It may hold many calls, queries and moves alike | broader |
| **call** | a request | One request to the game: a query or a move | narrower |
| **listing** | a list | The actions a player may take now, with what it needs to see to choose | narrower |
| **query** | a question put to a database | A read: looking something up inside the game, in the state of play, the ledger or the listing. It never leaves the game; a question the game cannot answer from inside goes to an oracle | narrower |
| **play** | a planned set of moves in a team game; also the act of playing | One item of a playbook, a noun apart from *play* as playing (*state of play*, *run of play*): a text that gives a recommended course of action, how to assess or interpret it, and when it has run its course, for a situation addressed by role and stage, either of which may be left off to mean any. It may say whether it worked: yes, no or cannot be determined, none read as another; the game reads none. A play may be implemented as a skill file, the only use of that phrase. It is guidance, not rules | narrower |
| **playbook** | a set of plays for given situations | The game's guidance: a collection of plays, each for an addressable situation. It need not hold a play for every situation, and may hold several for one. A person, an assistant or an agent can read it. It is guidance, not rules: the machinery enforces the rules, and the choice stays the player's | narrower |
| **policy** | a course of action adopted by an organisation | A player's way of choosing: a mapping from what the player sees (the listing and features of the state of play) to a move. The rules say what is allowed; a policy chooses within them. It may be written by hand, follow a playbook, or be learned: a pipeline of classifiers or regressors can be one. The game supplies none; a policy belongs to a player, though a designer may write one for an agent | narrower |
| **SOP** | a standard operating procedure | What players meet in a situation: the machinery, which enforces the rules through the calls they make, and the playbook, where there is one, which guides their choice | narrower |
| **machinery** | the working parts | The procedures that turn a player's choice into a resolved move, and an actuation where there is one. Players meet it, with the game's playbooks where it has them, as SOPs. Without it, a game is only a description | narrower |
| **resolution** | a decision; how sharp an image is | The game's handling of one move or assessment, from the request through the machinery's checks in order to its result and any actuation. Each is resolved once; the resolution index counts them. A resolution takes in the receipts that have arrived since the last, and settles the queued moves they answer before it checks the next move | defined |
| **realisation** | making something real; in probability, one sample path of a random process | One run of play as the sequence of moves and assessments and their resolutions, in order. The ledger is its record | narrower |

## 4. Between the game and the world

A game is a control system. These words keep apart what happens inside its world model and what reaches the world.

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **hookup** | a connection | How a game reaches outside itself: a **sensor** takes readings, each carrying its source, an **actuator** actuates, scoped to what it is provisioned to do and returning a receipt, and an **oracle** answers a question the game cannot answer by querying itself (see *oracle*). The custodian keeps hookups calibrated and secure, and replaces any that are compromised | narrower |
| **oracle** | a source of authoritative answers | A hookup: a machine outside the game's own machinery, provided to answer a question the game cannot answer by querying itself. Its contract is a question in and an answer out, each interpretable through a declared schema or data dictionary that says what it means; whatever sits behind it, such as an AI model, a solver, a service or a lookup elsewhere, is free and hidden. Executes are answered by oracles, and a coupling is an oracle in a slot. An oracle never acts on the world, and what it returns is an answer, not a reading: outside data about the world arrives through a sensor | narrower |
| **reading** | what an instrument shows | What a sensor returns from the world: a value, with its source (which sensor took it, a label), the procedure the sensor declares (how) and the time the sensor took it. A reading never arrives unqualified. The game takes a source as a label and checks no proof of it; the custodian owns the hookups and secures them, and may enforce stronger rules. Its source, with the custodian's choice of which sensors are bound, is what lets a game resist spoofing, keep its sensors calibrated, and drop or replace a sensor that is hacked, attacked or no longer useful | narrower |
| **observation** | seeing something | A reading taken into the state of play: the world reaching the game, whether or not an actuation came first | narrower |
| **outcome** | how things turned out | What happens in the world, as participants experience it. Outcomes are evaluated, through metrics or by judgement; assessment pulls them back into the game, where they can be analysed. The evaluation stays open to adjudication, and the game's results and metrics never replace the outcomes themselves | narrower |
| **actuation** | making something move | The game acting on the world through a named actuator, for a resolved move: code shipped, money moved. An actuation never goes out unqualified. It carries which move and player it serves, what was asked, and when. The actuator returns a receipt, and only a later reading confirms what changed. Only an admitted write can actuate, and only if it is not stale: the facts it relied on have not changed since the player looked. An actuation with no receipt has an unknown status, since a receipt may never come; a receipt that comes later settles its move | narrower |
| **receipt** | proof that something was done | An actuator's own report of what it did for an actuation, or that it failed. It says what the actuator did, not what changed in the world; only a later reading confirms that. A receipt may arrive after the resolution that sent the actuation; done applies the queued move, a decline that undid the write makes it stale, and any other decline leaves it queued | narrower |
| **signal** | something that carries information; in engineering, a quantity that varies to carry it | Everything that reaches the game from its hookups (a sensor's reading, an actuator's receipt, an oracle's answer) and from the authority that identifies callers (its identification of a caller). Each kind keeps its own word, and *signal* names them together. A player's request, a move or a query, is not a signal | narrower |
| **observability** | how much can be seen | What the game can know about the world through its sensors, and so what it cannot | narrower |
| **controllability** | how much can be steered | What the game can change in the world through its actuators, and so what it cannot | narrower |
| **adapter** | a part that joins two things that do not fit | Code that joins the game to something outside it without changing the game: the adapter through which players and the custodian make their calls (named in section 9), and the adapters that make an outside system serve as hookups | narrower |
| **plugin** | an add-on that extends a host | An adapter bound into a slot: it plugs into the slot's declared contract without changing the game | narrower |

## 5. Measuring and recording

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **measure** | how something is quantified | A quantity computed from the state of play. A reading is about the world; a measure is about the game's picture of it | narrower |
| **metric** | a number used to judge performance | A measure conditioned to be comparable with the others: a quantified surrogate for governance's goals, not a fact about the world. From the metrics the designer may configure one or more potentials, and need configure none; each makes the game interpretable as a potential game. Each has an acceptable range. Once a measure becomes a metric, play steers towards it and it drifts from what it stood for, so governance can change the metrics | narrower |
| **potential** | stored energy, in physics | A function, built from the metrics, that improves when any player improves its own standing within the rules. A game may have one or more, each configured by its designer, and need have none; each is a function from the metrics to the nonnegative reals. Through one, the game is interpretable as a *potential game*, and coordination follows from each player pursuing its own aims | defined |
| **ledger** | a book of accounts | The record of the realisation: each move, by whom and why, its result, and any actuation. It shows that the rules were followed (procedural legitimacy) and explains movements in the metrics on drill-down; it serves validation | narrower |
| **bundle** | things tied or wrapped together; in ledgers, transactions taken together; in market design, goods bid on together | The fields the base puts around every ledger entry's payload: who acted and in which roles (the base, for its own events), the kind, the provenance kind, the versions in force, the case, the indices, the predecessor's hash and the time, which the entry's content hash covers, with the entry's id, its schema version and the hash itself. The ledger slot cannot alter it | narrower |
| **logs** | low-level machine records | The custodian's detailed record of every session and call, used to verify the implementation. The designer may read them too. They come with the tooling, as part of the facilities, so every game has them; they are not a slot | same |
| **reporting** | summaries for decision-makers | Rolled-up views of the ledger and the metrics, for governance and for any stakeholder. What they show bears on legitimacy | broader |
| **assessment** | judging the value or quality of something | The game's own act of computing its metrics from the state of play, including what observations have brought in from the world, and recording them with the resolution index. It is computation inside the game: it takes no reading and makes no actuation | narrower |
| **continuous analysis (CA)** | (none) | Governance's affordance for keeping the game fit for purpose: watching the game's realised behaviour, its realisation, as play runs, from whatever it keeps (its metrics and envelope, its ledger, its reporting), so that it is kept aligned with governance's goals rather than repaired after it drifts. Where continuous integration and delivery address the game's code, it addresses what the code does in play. Its specifics belong to the rig, not the base | defined |
| **continuous publication (CP)** | (none) | Governance's affordance for keeping the game fit for purpose: making what continuous analysis finds in the realisation available to the stakeholders as it comes, as their common operating picture. It supports validation. Its specifics belong to the rig, not the base | defined |

## 6. Building and changing a game

For game designers and custodians.

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **slot** | a place where something fits | A part of a game with a fixed job and a contract; a component fills it. A game **must** fill the world model and the rules, **should** fill the roles (mapping what an identity authority vouches for onto roles), the metrics, the ledger and the playbooks, and **may** add couplings | narrower |
| **component** | a part | What fills a slot. Supplied by the designer, it may be built any way that meets the slot's contract | same |
| **coupling** | a link between two parts | An optional rule linking slots, such as a permission that holds only while a metric is in its acceptable range. A coupling is an oracle in a slot, answering a boolean question over boolean facts from the slots. Its booleans are three-valued: true, false, or cannot be determined, and an unknown fact never silently counts as false. Its contract is these values in and one out, with the schemas, from the ontology the user brings, that say what each one means; behind that contract it can be anything. The slot holds its contract; what answers stays outside the game's machinery, computing over facts that a query can only look up | narrower |
| **game profile** | (none) | Which optional slots a game fills: roles or none (*permissionless*), metrics or none (*unquantified*), a ledger or none (*memoryless*), playbooks or none, and couplings or none. Every byoo game is a dynamic game; the profile says what kind | defined |
| **permissionless** | open to anyone | A game with no roles slot: admissibility alone decides what anyone can do, so it has no identity-based permissions, and its players need no distinguishing identity | narrower |
| **unquantified** | not put into numbers | A game whose goals are not rolled up into metrics. Readings and measures still exist. With no metrics its designer configures no potential, so it is not interpretable as a potential game, and it has no envelope, so no formal guarantee, harm bound or hazard. Some games fit their situation better this way, since metrics are surrogates for real goals | narrower |
| **memoryless** | without memory | A game that keeps no ledger. Records still exist, but none is reduced to a record of its realisation, so procedural legitimacy cannot be shown. Its next state depends only on the current state of play | narrower |
| **full game** | (none) | A game with every slot it should have: roles, metrics, a ledger and playbooks. Couplings remain optional | defined |
| **deployment** | putting something into use | A rig running on the custodian's facilities, connected to its fieldsite | same |
| **continuous integration (CI)** | testing and building each change to code as it is made | The same practice, as the custodian's affordance for keeping the game running: each revision of the game's code is tested and built. Not *integration* in byoo's sense, which connects a game to its fieldsite. Its specifics belong to the rig, not the base | same |
| **continuous delivery (CD)** | handing each tested change over ready for use | The same practice, as the custodian's affordance for keeping the game running: each adopted version, tested by continuous integration, is handed to the custodian's deployment. Putting it into use is the custodian's, who may automate it, so that an adopted version goes into use once merged. Its specifics belong to the rig, not the base | same |
| **integration** | putting parts together so they work as one | Connecting a game to its fieldsite: its hookups, the tools participants already use, and the identity authority they already trust. The assembled whole is then verified. Done by the custodian with the designer, again whenever a hookup changes | narrower |
| **calibration** | adjusting an instrument so it reads true | Keeping readings true, actuations as asked, and metrics comparable. The custodian calibrates hookups. The designer calibrates metrics, which is the conditioning that turns a measure into a metric. It is ongoing, not a one-off | same |
| **adjudication** | settling a dispute | Settling, after the fact, a dispute the rules did not settle in advance, by whoever the rules of change name, including how outcomes in the world were measured and judged. It keeps those choices contestable rather than taken for granted, and its rulings can lead to a revision | same |
| **governance surface** | the controls a governing body can reach | The parameters through which governance can change the game, and through it the organisation: the goals, the metrics and their acceptable ranges, the rules and the rules of change, the roles, and the resources. It is worked in layers: the designer configures and calibrates the game as far as the rules of change allow, the custodian changes the facilities it runs on, and governance keeps the rest: the goals, the acceptable ranges, the roles, the resources and the rules of change. What governance sees comes back separately, through the metrics, the ledger and reporting. It should be large enough to keep the goals reachable and no larger. Players are the fast inner loops of play; governance closes a slower outer loop around them, steering the game rather than making moves | defined |
| **verification** | checking it was built right | Checking that the game is as adopted and runs as written. The logs serve it | same |
| **validation** | checking it is the right thing | Judging, as people, whether the game is fit for its purpose at the fieldsite. It is not a proof that the game is correct. The ledger serves it | same |
| **binding** | a tie that holds things together | What fills a game's slots and hookups for one rig, supplied together when the rig is assembled. The game is the same whatever binding fills it | narrower |

## 7. What the rules guarantee

These words appear when someone asks whether a game can be trusted, or what could go wrong. They are plain words for ideas from control and safety engineering, which [the crosswalk](crosswalk/crosswalk.md) maps; the theory is available, not required.

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **envelope** | the limits within which something operates safely | The range of play that counts as acceptable: every metric within its acceptable range. Set by governance's goals, encoded by the designer. Envelopes need metrics: each acceptable range works as a requirement, so whether the goals are met well enough can be checked formally (*satisficing*, in the crosswalk) | narrower |
| **guarantee** | a promise | What the rules are written to ensure, whatever permitted moves players make: that play the game mediates stays within the envelope, and that it tends to return to the envelope if a disturbance knocks it out | narrower |
| **reach** | what could happen | Every state of play the rules allow from here, whatever players choose. What lies outside the reach cannot happen through play | narrower |
| **harm bound** | (none) | How far outside the envelope any player can push play while keeping to the rules, whatever it intends: the edge of the reach, measured against the envelope; zero where the guarantee holds | defined |
| **sensitivity** | how strongly something responds | How much play changes when something small changes: a reading, a setting of the game, one player's move. A game with low sensitivity is harder to manipulate and easier to trust | same |
| **hazard** | a source of danger | A state of play outside the envelope that could lead to harm at the fieldsite. The rules are written to keep play away from hazards | narrower |
| **disturbance** | an upset | A failure, shock or attack from the world that pushes play off course | same |
| **recovery** | getting back to normal | How play returns to the envelope after a disturbance, and how quickly | same |
| **pattern** | something that keeps happening | A regularity the ledger shows holding over time | same |
| **black box** | something judged only by what it does | A game seen only by its behaviour. Governance judges play this way (is it effective, within the envelope and towards the goals?), but steers through the glass box, on its governance surface | same |
| **glass box** | something you can see into | A game whose rules, and its rules of change, anyone can read without touching its implementation. Effectiveness can be judged from outside, but substantive and procedural legitimacy need the glass box | narrower |
| **white box** | something open to full inspection | A game open down to its implementation: the code, the facilities and the logs. This is the designer's and custodian's view, used for verification | narrower |
| **legitimacy** | being accepted as rightful | Whether a game and its changes are accepted as rightful. It has three senses, which can disagree. **Substantive:** the participants judge its rules and their outcomes in the world good, by their values and its purpose. **Procedural:** the rules were followed, and changes came through the rules of change. **External:** outside parties, such as another organisation, a regulator or a state, accept it; each judges for itself, and they need not agree with the participants or with each other. The first two are internal: held by the game's own participants and its own record; the third is conferred from outside, and it matters at the hookups, where actuation depends on others accepting what the game does. Procedural legitimacy can be proved, from the ledger and the record of revisions; substantive legitimacy is argued | narrower |

## 8. Words to avoid

| Word | Why it misleads | Say instead |
|---|---|---|
| cause, effect | They are about the world, which byoo does not suppose it can truly know; outside direct actuation, cause is only the mirror of effect | laws of motion, for the game's understanding; actuation, then observation, for what happened |
| policy, for the rules or for governance's decisions | In public policy and access control it means what is allowed or what was decided; byoo keeps it for a player's way of choosing | rules, role; goals, revision |
| ontology | A specialist word, with other senses in philosophy | world model, rules. Kept in the name and in *the ontology the user brings*, in Gruber's broad sense (see *The name*). Its narrower semantic-web sense, an ontology written in RDF Schema or OWL, appears only where a component uses those standards |
| protocol | It means MCP here, and rules elsewhere | MCP; rules |
| control (on its own) | It suggests command and control | governance; actuation; controllability |
| institution | Contested, and too abstract | guarantee, pattern |
| operator | It suggests a system operator, the custodian's job | participant, player |
| socket, port | Socket suggests web sockets; in byoo's code a port is an interface to a store, and to most readers a network port | slot |
| measurement, for a sensor's output | In control engineering it is a sensor's output, too close to *measure* | reading |
| game form | In mechanism design it means a game without payoffs, so it cannot name a profile that includes metrics | game profile; unquantified |
| skill, skill file (except as the way a play is implemented) | It assumes an AI reader, and a player may be a person. *Skill file* is allowed only as the way a play is implemented, and avoided in every other use; *skill* on its own stays avoided | playbook |
| model (on its own) | It could mean several models | world model; the designer's analysis |
| system (on its own) | Too vague: it could mean almost anything. Systems concepts stay, used precisely | the precise term: control system, distributed control system; or name what is meant: the game, the fieldsite, a hookup, an organisation |
| cooperative | It suggests the game trusts everyone | shared goals; and state the harm bound |
| optimise, maximise | Goals are balanced and met well enough | balance, meet, satisfy |
| win, score, gamify | They trivialise the game, and no one wins a shared game | metrics, how play is going |
| autonomous | It suggests no one answers for an agent | agent, with its principal |
| simulation mode, production mode | byoo cannot tell the two apart, and does not need to | a game played at a fieldsite, or in a test |

## 9. Code names to change at the terminology refactor

| Code today | Glossary word |
|---|---|
| `step` | a resolution; resolving a move |
| `land` | actuation |
| `observe` | reading, then observation |
| answer, for a move's result | result; *answer* is kept for an oracle's reply |
| `Outcome`, for a move's result | result; *outcome* is kept for the world |
| domain ontology | world model |
| process ontology | rules |
| tracking | the ledger, or the state of each case |
| event log | logs |
| oracle, for a metric's loss functions | measure, computed from the state of play; *oracle* is kept for machines outside the game's own machinery |
| queries, for an oracle's inputs | an oracle's question; *query* is kept for looking something up inside the game |
| class, `ClassDecl` | game; a game's declaration |
| instance | rig; a deployment where it runs on the facilities at its fieldsite |
| pairing | a game's world model and rules |
| `logging`, for the ledger slot | ledger; *logs* are kept for the custodian's records |
| loss, loss vector | metric, metrics; *measure* for a quantity not conditioned to compare |
| tolerance | acceptable range |
| processor | oracle |
| proposal | move |
| permit | admissible and permissible |
| finding | the fault a refusal names |
| plant | the world; in test support, the emulated world behind emulated hookups |
| seat | a role at a stage, whose view is the listing |
| knob | action |
| surface, for the MCP and command-line adapter | the MCP and command-line adapter; *governance surface* is unaffected |
| tier (for a guard's strength), waiver | none: a guard's strength (MUST, SHOULD) and a warning |
| envelope, for a ledger event's wrapper; `Envelope` | bundle; *envelope* is kept for the acceptable range of play (the rename follows his review) |
| `Measurement` | `Assessment`: the game's act of computing its metrics (the rename follows the chief engineer's approval) |
| `fitting` | plugin where it fills a slot, adapter where it serves a hookup (the rename follows the approval) |
