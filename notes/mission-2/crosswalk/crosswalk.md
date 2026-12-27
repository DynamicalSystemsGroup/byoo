# byoo's crosswalk

Generated from `crosswalk.ttl` by `build.py`; edit the graph, not this file. Each row is a byoo term; each cell is the field's word for a related concept, how close it is, and where it differs. The everyday sense is in the glossary draft.

| byoo | institutional economics | AI engineering | control engineering |
|---|---|---|---|
| **action** |   | *action* (related, not the same): What an agent emits at each step. To byoo, an agent's action becomes a move only when it calls the game. |   |
| **actuation** |   |   | *control input* (close)<br>*control* (related, not the same): Steering a plant by its inputs. byoo avoids the word on its own; governance sets goals, and the game actuates within its controllability. |
| **agent** |   | *agent* (close): A system that uses a model in a loop with tools to act toward a goal. byoo adds that it acts for a principal. |   |
| **call** |   | *protocol* (related, not the same): MCP, the wire protocol between clients and servers. The only sense byoo uses.<br>*tool call* (same) |   |
| **controllability** |   |   | *controllability* (byoo's is broader): Whether every state can be reached by some input. byoo uses the plain sense: what the game can and cannot change. |
| **fieldsite** |   |   | *plant* (close): The system being controlled. At byoo's fieldsite, the work and the world the game acts on. |
| **game** | *game* (byoo's is narrower): North's rules of the game: the institutional constraints themselves, apart from the players. byoo's game also includes the world model and the machinery. | *environment* (related, not the same): What an agent acts in and observes. To an agent playing byoo, the environment is the game. | *potential game* (byoo's is broader): A game whose players' incentives align with one shared function. byoo's games are designed to be potential games, whatever the players intend. |
| **governance** | *governance* (close): Collective decision about the rules. byoo's governance is the role that adopts revisions; who holds it is the user's. |   | *control* (related, not the same): Steering a plant by its inputs. byoo avoids the word on its own; governance sets goals, and the game actuates within its controllability. |
| **guarantee** | *institution* (related, not the same): Contested: rules (North), or enduring regularities of behaviour (Crawford and Ostrom). byoo splits it into guarantee and pattern, and avoids the word. | *alignment* (related, not the same): Making a model's behaviour match intended values, in general. byoo aims at alignment local to one game and its goals. | *stability* (related, not the same): Behaviour kept within bounds despite disturbances. byoo says guarantee for what the rules ensure, and recovery for return after a disturbance. |
| **harm bound** |   |   | *robustness* (close) |
| **ledger** |   | *trace* (related, not the same): The record of an agent's steps and calls. Closer to byoo's logs than to its ledger. |   |
| **metric** |   |   | *Lyapunov function* (related, not the same): A function of state that does not increase along the dynamics. byoo's metrics, taken together as the potential, play this part. |
| **move** |   | *action* (related, not the same): What an agent emits at each step. To byoo, an agent's action becomes a move only when it calls the game.<br>*turn* (related, not the same): One exchange in a conversation, or one pass of an agent loop; it may hold many calls to a game. byoo does not use the word. |   |
| **observability** |   |   | *observability* (byoo's is broader): Whether the state can be determined from the outputs. byoo uses the plain sense: what the game can and cannot know. |
| **participant** | *participant* (byoo's is broader): Whoever holds a position in an action situation, human or not. byoo keeps the word for people. |   |   |
| **pattern** | *institution* (related, not the same): Contested: rules (North), or enduring regularities of behaviour (Crawford and Ostrom). byoo splits it into guarantee and pattern, and avoids the word.<br>*rules-in-use* (related, not the same): How people actually behave. byoo never encodes them; the ledger shows them as patterns. |   |   |
| **player** | *players* (related, not the same): North's players are organisations and the people in them, who also make rules. byoo's players only play; making rules is revision. | *policy* (related, not the same): In reinforcement learning, a mapping from states to actions: how an agent chooses. In byoo that belongs to the player, never to the game. |   |
| **principal** | *principal* (close): The party that delegates to an agent, whose agent may be a person. byoo's agents are AI, and accountability follows the principal's authority. |   |   |
| **reading** |   |   | *measurement* (close): The sensor's output. byoo says reading, and keeps measure for quantities computed from the state of play. |
| **receipt** |   | *tool result* (related, not the same): What a tool returns to the agent that called it. Like a receipt, it reports what the tool did, not whether the world changed as intended. |   |
| **recovery** |   |   | *robustness* (close)<br>*stability* (related, not the same): Behaviour kept within bounds despite disturbances. byoo says guarantee for what the rules ensure, and recovery for return after a disturbance. |
| **revision** | *collective-choice rules* (close): Rules about who may change the operational rules, and how. |   |   |
| **role** | *position* (close) |   |   |
| **rules** | *protocol* (close): Rules, norms and shared strategies that pattern behaviour. byoo says rules, and keeps protocol for MCP.<br>*rules-in-form* (close) |   | *admissible actions* (close): The state-dependent set of allowed inputs, in place of a control law. byoo's rules, with roles and the world model together. |
| **session** |   | *session* (close): A conversation's lifetime, or an MCP client's connection to a server. |   |
| **situation** | *action situation* (byoo's is broader): The social space where participants interact, with seven elements. byoo's is one player's slice of it, made precise by the game. |   |   |
| **state of play** | *situation* (related, not the same): In Protocols and Institutions, the state of the whole organisation at a given time. byoo calls that the state of play, and keeps situation for one player's view. |   | *state* (related, not the same): The plant's state. byoo's state of play is the game's estimate of it, kept true by observation. |
| **world model** |   | *world model* (related, not the same): A learned model of an environment's dynamics, often held by an agent. byoo's is the game's, designed and local. | *state-space model* (close) |
