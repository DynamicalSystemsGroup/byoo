# The conceptual architecture

| | |
|---|---|
| **Status** | WP14c, deliverable D-1 (`work-packages/WP14c-scope-of-work.md`) |
| **Sources** | The chief engineer's directions and rulings of 26 Dec 2026, in `work-packages/MISSION-2-decisions.md` (from 08:48) and `work-packages/WP14c-decisions.md`, cited by time; `MISSION-2.md` |
| **Ids** | `CON-n`. The functional requirements (`requirements.yaml`) trace to these ids |

This file says what byoo is, before any mathematics. The functional architecture (`spec.md`) states it precisely; the glossary (`glossary.md`) binds its terms to symbols.

## What byoo is

| Id | Statement | Source |
|---|---|---|
| CON-1 | To a layman, byoo runs a machine-mediated standard operating procedure: people and programs carry out a procedure through an MCP server that checks each step. With reporting pipelines attached, it also gives a common operating picture of where every case stands. | 10:01 |
| CON-2 | To a control engineer, a byoo game encodes a cooperative control problem, modelled as a potential game whose agent types are defined by roles. | 10:01 |
| CON-33 | byoo is a cooperative control system that steers mixed groups of people and agents toward an outcome in the real world: operations, not science. Its players, human and machine, are controllers in the loop, which closes through them across resolutions. Forecasts and analyses inform their decisions and may gate actions; only a predicted value is held apart from a measured one. | 18:37; 18:40; 10:27; mission Intent, G2, G4 |
| CON-34 | The organisation is hierarchical. To command, the unit is one actor under a mandate. Within it, the procedures (the world model and rules and the other components), the facilities, the sensors and the actuators distribute authority and information among the players. | 18:44 |
| CON-3 | byoo is an abstract base. A user brings their own world model and rules and fills in typed components to make a game; a deployment binds the game to real systems of record. byoo itself encodes the canonical form: a reference architecture for a cooperative game. | 09:40; 10:01; `MISSION-2.md` |
| CON-4 | A game assembles only if its components type-check, so that every wiring holds. | 09:40 |
| CON-30 | The base prespecifies the typed fields a game fills: Boolean-valued for judgements such as guards, real-valued for metrics. With a world model and rules, these suffice to instantiate a cooperative game. | 09:40 |

## The world, the world model and the observer

| Id | Statement | Source |
|---|---|---|
| CON-5 | The full state is out in the world. byoo never holds it. | 10:05 |
| CON-6 | The world model represents the world's state: it gives the state space. byoo observes the world through the systems of record that hold it and conditions every decision on its belief about the world's state. The world model in the MCP server is never mistaken for the world. | 09:05; 10:01; 10:05 |
| CON-7 | The world model can include dynamics: which facts can change, whether through byoo or outside it. The declared dynamics are the world model's surrogate for the world's, and the world may violate them. | 10:05; 17:46 |
| CON-8 | Agents need not have correct or current information about the state or about each other. An agent may act expecting one outcome, the consequence may differ, and the difference may be observed later. | 09:40 |
| CON-32 | Surprise is for the world model and the rules to handle. A report that seems to violate the world model is expressible, and the game's conditions, guards and affordances say what to do with it, such as seeking corroborating evidence. No special machinery is added for it. | 17:54 |

## Motion and permission

| Id | Statement | Source |
|---|---|---|
| CON-9 | The rules give the laws of motion: which actions exist, where they are possible, and where they lead. Through byoo, agents act on the world only through these laws; what they do outside it reaches byoo as outside change. | 09:05; 10:01 |
| CON-10 | The world admits some actions. The rules (the SOP, a set of functions that byoo executes and enforces) restrict them further. The rules never enlarge what the world admits. | 10:05 |
| CON-11 | Roles lump actors into populations. Permission is by role, and a role's grant may name a stage of the lifecycle. Attribution is to the specific actor. | 09:05; 09:50; 10:21 |
| CON-12 | Identity is a boundary concept, and must not creep into the rest of the game. Most likely a token arrives with each message, and the role associated with it determines what may be done (role-based access control). | 09:40 |
| CON-13 | A role reaches the domain only through the process: what a role can change in the domain follows from the process rules it is scoped to. | 08:48 |
| CON-14 | With no roles, every verified actor holds one role, none, and may take any action the process affords; the agents are then of one type. | 10:23; 10:43 |

## Objectives

| Id | Statement | Source |
|---|---|---|
| CON-15 | The metric vector is a vector of non-negative real-valued metrics, each a surrogate. A metric may read where cases are in the process as well as the domain facts. | 09:05; 10:23 |
| CON-16 | Two computations are held apart. The estimate is what the metrics would be after a proposed action, and so the change in a metric conditioned on that action; it writes nothing to the shared state. The assessment is the metric of the current state; it is an action that writes to the shared state, made on demand, and the process may require when it is made. | 10:26; 10:27 |
| CON-17 | A game is analysed both by the expected reduction in its metrics and by the measured metrics. Once instantiated, it admits stability and convergence analysis, but no guarantee holds without the specific components and world dynamics. | 09:43; 10:17 |

## The record

| Id | Statement | Source |
|---|---|---|
| CON-18 | The ledger is the game's record of its own behaviour. It is not a record of the world the world model describes. | 09:54 |
| CON-19 | The ledger slot acts on the raw log: it reads the raw events and triggers the ledger pipeline, which writes to the persistent store. | 09:05; 09:53 |
| CON-20 | An action's expected consequences, its estimate, may be logged as the justification for taking it. | 10:28 |
| CON-21 | byoo always supports a verbose mode that persists the raw log, every actuation included. It can be turned off because of volume, and it may run in production. Ledger rules are independent of it. With neither, the writes to the systems of record suffice as the record. (Removed from the base by WP27: the verbose mode is gone, and the ledger rules are the one record, FR-36.) | 09:52; 10:43; 10:47; 10:48 |

## Structure

| Id | Statement | Source |
|---|---|---|
| CON-22 | The parts are independent components. Couplings are optional cross terms, layered on once the primary components are in place, to express constraints between them. | 09:05 |
| CON-23 | Only the world model and rules are required. Every other part may be null and the reference architecture still works. Roles, metrics and a ledger are layered in as a real game needs them, never forced. | 10:43 |
| CON-24 | A game is a discrete event system: it moves at events, the actions it processes, not at clock ticks. | 10:01 |
| CON-25 | One state update is a data pipeline whose terminal state is the new state, on which later updates condition. Its blocks are slots for computation, and its wires are slots for data flows. | 09:40; 09:43 |
| CON-31 | The reference architecture is more expressive than the set of useful models. It refuses only what is ill-formed. Whether a game is a good game, stable, convergent or live, is for analysis, never a refusal. | 12:09 |

## Levels of architecture

| Id | Statement | Source |
|---|---|---|
| CON-26 | The architecture is built level by level: conceptual (this file), functional, logical, physical. | 10:13 |
| CON-27 | The functional architecture is stated as mathematics in GDS, as block diagrams, and as multi-agent influence diagrams mapped to computation DAGs. It separates abstract functions and data types from concrete ones. It is done when it is mathematically consistent, traces to this file, reads as a canonical-form cooperative potential game, passes a battery of conformance tests, and comes with diagrams and requirements tables. It must be suitable for defining the logical architecture. | 09:05; 10:01; 10:13; 10:17 |
| CON-28 | The logical architecture modularises the components, so that each works as long as it conforms to its data standard and the inputs and outputs on every wire match. | 10:01 |
| CON-29 | The physical architecture of the package is a set of abstract base classes, with worked examples showing that byoo truly lets a user bring their own ontology. | 10:01 |
