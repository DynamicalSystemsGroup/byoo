# The glossary's frame: one dynamic game, three layers

> Superseded in part by `se-spine.md` (27 Dec 2026), which governs where the two differ.

A proposal for the chief engineer's review (27 Dec 2026), following his direction of 09:55 (`work-packages/MISSION-2-decisions.md`). It sets the rules the glossary follows before any entry is written. Sources:
- tradespace's layering and its vocabulary check (read through the GitHub API);
- *From Nash to Lyapunov* (BlockScience blog, 2018);
- the DSG blog synthesis (`notes/mission-2/research/dsg-blog.md`);
- the terminology proposal (`notes/mission-2/terminology-proposal.md`).

## 1. The thread: the dynamic game

Every page of the documentation is about one object, **the dynamic game**, seen at one of three layers. The layers are a discipline for vocabulary, not a navigation tree. tradespace works the same way: its layers live in the glossary's preamble, and its navigation follows the user's workflow.

| Layer | The game seen as | Draws on | Whose words |
|---|---|---|---|
| **Situation** (top) | a team of humans and agents working toward goals in a real action situation: alignment that is local and situated, not abstract | Ostrom's action situation and rules-in-use | governance and operators |
| **System** (middle; name to confirm) | the engineered system, across the whole V: requirements and design (the sockets' components, contracts), implementation (the codebase, the MCP server, the harness), integration and verification, deployment and operation on the custodian's infrastructure. It serves the mission and is not the mission | systems engineering; AI engineering; MCP | the game designer and the custodian |
| **Dynamics** (bottom) | a cooperative dynamic game: state, action sets, transitions, a potential that serves as a Lyapunov function, convergence under weak rationality | Marden and Shamma; Lyapunov theory | the game designer, when reasoning about guarantees |

**What is governed** is the game's ongoing behaviour in production, in the situation. It is governed through the system: its codebase and its deployed infrastructure, which are in service of the mission. In V-model terms, verification (built right) belongs to the system layer, validation (the right thing, judged by people) to the situation layer, and guarantees (proofs about convergence and reachable states) to the dynamics layer.

**The constitutive sandwich** sits across the layers. Governance's goals and values are above the game; the custodian's provisioned resources, the constitution's materiality, are below it. Between them, the designer configures the game and the operators play it.

**The spine** is one loop, told in the same words at every layer: goals are set, the game is configured, it is played, its data is tracked, and the reported results revise the goals. tradespace's equivalent is configuration → attributes → metrics.

## 2. A conjecture that ties the layers together

Ostrom's action situation has seven elements (participants, positions, actions, control, information, outcomes, costs and benefits), and seven kinds of rule act on them (boundary, position, choice, aggregation, information, scope, payoff). byoo's sockets look like those rules, encoded:

| Ostrom's rule | Acts on | byoo |
|---|---|---|
| boundary | who participates | the identity hookup and the claims-to-roles map |
| position | the positions | the roles socket |
| choice | what each position may do | grants and guards |
| aggregation | how choices combine into a result | the step's decide, and the process's transitions |
| scope | which outcomes may be affected | write scopes in the process and domain ontologies |
| information | who knows what | the listing and its relevant information, and tracking |
| payoff | costs and benefits | the metrics socket, and the descent rule |

If this holds, it is byoo's thesis in one sentence: **the system layer encodes the rules of a situation-layer action situation as a dynamics-layer cooperative game**, and governance changes the game by changing those rules through configuration management. **To verify** against Ostrom (2005), *Understanding Institutional Diversity*, before the documentation relies on it.

## 3. Rules for the glossary

Adapted from tradespace's vocabulary review, which a test enforces:

1. **One object, one name.** Where several fields name one object, each layer may keep its own word, but each word names one object only.
2. **Reserve an overloaded word for one layer**, with no translation in passing. A term's meaning in other fields goes in an `elsewhere` note, shown only in detailed sections.
3. **Assume rather than redefine, with light anchors.** Standard terms point to one source per layer: Marden and Shamma with *From Nash to Lyapunov* (dynamics), the MCP specification and Python's typing (system), Ostrom (situation). byoo is a tool, not a paper. The documentation cites what a user needs, and no more.
4. **Tag a term's layer only where it might collide.**
5. **No dead entries.** A term no page uses fails the check. byoo already has `scripts/check_vocabulary.py` from the first mission; WP20 would adapt it.
6. **About 35 entries.** A test of marginal value applies to existing entries as well as new ones.

## 4. The overloaded words, and a proposed reservation

| Word | Its senses across the fields | Proposed reservation |
|---|---|---|
| goal / objective | governance's aim; optimisation's objective; an agent's goal | **goal**: situation layer only. The dynamics layer says **potential**. The system layer says **metrics** (the socket that encodes the potential) |
| policy | public policy; a control policy; a reinforcement-learning policy; a GDS policy block; a coupling policy | **avoid**. Use *rule* (situation), *contract* or *guard* (specification), *strategy* or *learning rule* (dynamics). The secondary sockets become **couplings** |
| rule | rules-in-use; a guard; an action set | **rule**: situation layer only, in Ostrom's sense |
| agent | an AI agent; a game-theoretic player; the agent in principal-agent | **agent**: an AI agent, an operator that is software. The dynamics layer says **player** |
| player / operator | one object | **operator** in the situation and system layers; **player** in the dynamics layer |
| control | command and control; control theory | **control**: dynamics layer only. The situation layer says **governance**, **decision rights** |
| protocol | MCP, the wire protocol; protocols as institutions | **protocol**: MCP only. The institutional sense is **rules-in-use** |
| state / outcome | the system's state; an outcome of the situation | **state**: system and dynamics layers. **outcome**: situation layer |
| model | a mathematical model; an ML model; a user's mental model | **avoid** unqualified |
| alignment | AI alignment; organisational alignment | **alignment**: situation layer only, always "situated" |
| equilibrium, convergence, stability | game theory and control | dynamics layer only |
| action, game, role | one object across all three layers | shared spine words: the same in every layer |

## 5. What it means for the earlier proposals

- **The four roles stay:** governance, game designer, custodian and operators, ruled on 27 Dec. "Command" gives way to **governance**, as the blog synthesis recommends.
- **The terminology proposal's 49 items are re-sorted by layer.** The system layer keeps socket, component, hookup, contract, deployment and tracking. The dynamics layer takes potential, action set and descent rule. The situation layer takes goal, rule, outcome and decision rights.
- **Coupling policy becomes *coupling***, since "policy" is avoided.
- **The documentation's navigation follows the four walk-throughs** (designer, operator, governance, custodian). The three layers appear in the glossary's preamble and in one explanation page that tells the thread end to end.

## 6. For his decision

1. Three layers, situation, system and dynamics, with the dynamic game as the thread, and the middle layer's name (system, or another that reads as systems engineering across the V).
2. The reservation table (section 4), especially avoiding "policy" and reserving "protocol" for MCP.
3. Whether to pursue the Ostrom conjecture (section 2) as the explanation's spine.
