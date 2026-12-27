# byoo glossary: draft for review

Rebuilt on 27 Dec 2026 at 10:50, following the chief engineer's direction (`work-packages/MISSION-2-decisions.md`). The earlier draft is in git history. This one starts from the words people will use anyway, and keeps each formal sense close to the everyday one, so the glossary clarifies rather than corrects.

**What byoo does:** it overlays a potential game onto a fieldsite to coordinate behaviour. An overlay holds only if it brings the game's working machinery. When the people being coordinated build that machinery themselves, that is terraforming: the game is made by you.

**Two principles for every game:**
1. Make the right way the easy way. What is right comes from governance.
2. As simple as possible, but no simpler. The behaviour that results is the goal. Build the simplest world model that produces it, because a legible game is easier to govern, and so more legitimate.

**How to read the glossary.** Each entry gives the everyday sense, byoo's sense, and the gap between them:
- **same:** use the word as people already do;
- **narrower:** byoo means one part of the everyday sense, and says so once;
- **defined:** a word people will not know, which byoo has to define.

Words whose everyday sense would mislead are listed under *Words to avoid*, with what to say instead. The theory behind byoo is grounded in Ostrom's work on rules, AI engineering, and cooperative control. It sits under the software and the guides, and a reader never needs it to use byoo.

## 1. Words everyone will use

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **game** | an activity with rules and players; also a trivial pastime | A set of rules, a world model and measures that a team plays to coordinate its work. Each adopted version is a *game version* | narrower. Say once that the game is serious work |
| **player** | someone who takes part in a game | Anyone who plays a game through a role: a person, or an AI agent | same |
| **agent** | an AI agent, which acts for someone | An AI agent that plays for a principal. byoo never uses *agent* for a person | same |
| **principal** | who an agent acts for | Who an agent plays for: who provides it, bounds what it may do, and answers for what it does. A person who brings an AI assistant is its principal. When the organisation is the principal, the custodian provides and handles the agent | same |
| **assistant** | an AI that helps a person | An AI that helps a player. It is a tool while it only advises, and an agent once it makes moves itself | same |
| **role** | a part someone plays; a job | A position in the game: which moves it may make, and when | narrower |
| **rules** | what is allowed and what is not | What moves are allowed, by whom, at which stage, and under what conditions. These are the written rules; how people actually behave can differ | same |
| **move** | something a player does in a game | One action a player takes: a change, a lookup, or a request for outside work | same |
| **turn** | one go | One move taken through the game: checked, carried out and recorded | same |
| **goals** | what we are trying to achieve | What governance wants the game to achieve at its fieldsite. There are usually several, and they compete, so they are balanced and met well enough rather than maximised | same |
| **measures** | how something is judged | The game's own measures of how play is going. Each has a level that counts as good enough | same |
| **record** | a written account | What the game keeps about its own play, and the custodian's full log of every turn | same |
| **governance** | who decides, and how | Whoever sets the goals, provides the resources and authority, adopts changes to the game, and answers for it. byoo does not say who that is or how they decide | same |
| **game designer** | someone who designs games | Writes the game, reads the record of play, and proposes changes | same |
| **custodian** | a caretaker of something held in trust | Provides, runs and secures what the game runs on, puts adopted versions into use, and keeps the log | same |
| **fieldsite** | a real place studied in the field | The real setting a game is laid over: the organisation, its people and practices, the work, and the world. It is studied before the game is designed | narrower |
| **SOP** | a standard operating procedure | A game's machinery, as players meet it: the procedures they actually use, served to them by byoo | same |

## 2. Words byoo defines

These are for game designers and custodians. Players and governance seldom need them.

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **world model** | in AI, a model of how the world works | The game's local, simplified model of the world it plays in: the facts it tracks, and its laws of motion. It is good enough for play, not a model of everything | narrower |
| **laws of motion** | physics | How the facts change: when a move is made, and on their own as the fieldsite changes | defined |
| **state of play** | where a game stands | The current values of the world model's facts | same |
| **action situation** | (none) | What one player faces at one moment: what it can see, what moves it can make, and the machinery that carries out its choice | defined (Ostrom, *Understanding Institutional Diversity*, 2005) |
| **machinery** | the working parts | The procedures that turn a player's choice into a carried-out move. Without it, a game is only a description | same |
| **socket** | where something plugs in | A part every game has, with a fixed job and a contract: the world model, the rules, the roles, the measures, and the record | same |
| **component** | a part | What a designer supplies for a socket. It may be built any way that meets the contract | same |
| **hookup** | a connection | How a game reaches its fieldsite: a *sensor* reads facts, an *actuator* carries out moves, and an *oracle* answers questions the game cannot work out itself | same |
| **coupling** | a link between two parts | A rule where two sockets meet, such as which roles may make which moves. Six in all, each with a default | narrower |
| **deployment** | putting something into use | A game version running on the custodian's infrastructure, connected to its fieldsite | same |
| **revision** | a change | A change to a game: written, adopted and put into use. It produces a new game version | same |
| **terraforming** | reshaping a world to live in | Revision by the players themselves | narrower (Rennie, SourceCred ethnography, 2024) |
| **verification** and **validation** | checking | Verification: the game is as adopted and runs as written. Validation: it serves its goals at the fieldsite, as people judge | narrower |

## 3. What the rules guarantee

These words appear when someone asks whether a game can be trusted, in plain senses. The theory behind them is available, but not required.

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **guarantee** | a promise | Something the rules ensure whatever allowed move a player makes, such as that no move makes the measures worse | narrower |
| **harm bound** | (none) | A limit on how much damage any player can do while keeping to the rules, whatever they intend | defined |
| **disturbance** | an upset | A failure, shock or attack from the fieldsite that pushes play off course | same |
| **recovery** | getting back to normal | How play brings the measures back after a disturbance, and how quickly | same |
| **pattern** | something that keeps happening | A regularity the record of play shows holding over time | same |

## 4. Words to avoid

| Word | Why it misleads | Say instead |
|---|---|---|
| policy | It means something different in public policy, control, AI and software | rules, role, coupling |
| ontology | A specialist word | world model, rules. Keep it for the standards a component may be written in (RDF, OWL), and in the name |
| protocol | It means MCP here, and rules elsewhere | MCP; rules |
| control | It suggests command and control | governance, rules |
| institution | Contested, and too abstract | guarantee, pattern |
| operator | It suggests a system operator, the custodian's job | player, person |
| cooperative | It suggests the game trusts everyone | shared goals; and state the harm bound |
| optimise, maximise | Goals are balanced and met well enough | balance, meet, satisfy |
| win, score, gamify | They trivialise the game, and nobody wins a shared game | measures, how play is going |
| autonomous | It suggests no one is accountable | agent, with its principal |
| simulation mode, production mode | byoo cannot tell the two apart, and does not need to | a game played at a fieldsite, or in a test |

## 5. For his reading

1. A person who plays has no special term: *player* covers people and agents, and *person* or *human player* is used where needed. The alternative is a word such as *participant*.
2. *Measures* in prose, with `metrics` kept as the socket's name in code.
3. *Turn* in prose, with `step` kept in code.
4. *Record* for both the game's own tracking and the custodian's log, distinguished only where it matters.
