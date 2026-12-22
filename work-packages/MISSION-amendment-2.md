# Mission amendment 2: personas, scenarios and user-testing loops

Drafted by the ACE from the chief engineer's direction of Mon 21 Dec 2026, 19:12 (quoted in `MISSION-decisions.md`). **Approved by him on Mon 21 Dec 2026, 19:15, recut into three packages** (quoted in `MISSION-decisions.md`). The sections below are as approved.

## The change

Once a candidate solution exists, the base is tested by its users, not only by its tests. **The candidate solution** is the state after WP6b and WP6f: two registries, three entries each, the nine pairings assembled or refused, and the operating surface of amendment 3.

- **Personas.** Each is a kind of person who would use byoo, stated with their goal, what they know, what they bring and what would make them give up. Five to start:
  1. a SCAT coder, coding narratives;
  2. an ethnographer reading a network with ANT;
  3. a researcher doing a literature review with the glossary complex;
  4. an operator running agents under the agentic process, who has to show why each decision was made;
  5. a tool maker who brings their own process or domain ontology, the "bring your own" claim itself.
- **Scenarios.** For each persona, two or three tasks with a stated start, a goal and a success test. Each is run on a registry pairing, so the scenarios cover every process and every domain at least once.
- **User-testing loops.** Agents play the personas (synthetic users) and work each scenario through the operating surface of amendment 3 (MCP and command line), and through the base's public API where a persona writes its own pairing. They record where they got stuck, what they misread, and what failed or surprised them. Each finding is triaged:
  - a fix inside an approved scope;
  - a candidate for a later package;
  - or, if it changes the problem, an amendment.
  
  The fixes are made, then the scenarios are run again. **The loop stops when the criteria are met per the tests** (the chief engineer's words), with every finding dispositioned. If three passes do not converge, the ACE brings the criteria and the findings to the chief engineer rather than stopping silently. The protocol is written so that real people, the chief engineer first, can run the same scenarios.

## What it changes in `MISSION.md`

| Where | Now | Amended |
|---|---|---|
| new G7 | none | **Tested by its users.** Stated acceptance criteria; personas and scenarios that cover every registry entry and test those criteria; and user-testing loops on the candidate solution that run until the criteria are met per the tests, with every finding dispositioned |
| new D-10 | none | **User-testing record**: the acceptance criteria, the personas and scenarios, each pass's findings and their dispositions, and the protocol for real users |
| new R-14 | none | Each criterion is tested by at least one scenario; each persona's scenarios are run on the candidate solution; each finding has a disposition; the last pass meets every criterion. Checked by the user-testing record |
| Non-goals | "New interfaces, performance work and releases" | Unchanged. A finding that calls for a new interface becomes a candidate, not built under this amendment |
| Good enough | as now | Adds: G7's stopping rule is met |

## Plan (as approved: three packages)

- **WP6c, the acceptance criteria.** What "usable" means for each persona: the success tests, what counts as a blocking finding, and the measures. It needs no candidate solution, so it may run alongside WP6 and WP6b. Criteria written before the candidate exists are not fitted to it.
- **WP6d, the tests.** The personas and the scenarios, each scenario tied to the criteria it tests, covering every process and every domain at least once, with the protocol for real users. It follows WP6c, and may also run alongside WP6b.
- **WP6e, iterative refinement.** The loops on the candidate solution, which is the state after WP6b, until the criteria are met per the tests. It follows WP6b and WP6d.

WP7's architecture note and its cold read take the findings into account. M3 becomes WP5f (accepted), WP6, WP6b, WP6c, WP6d, WP6e and WP7. The burn-down scope rises from 15 to 18.

## Agent's defaults

1. The synthetic users are agents briefed only with their persona and scenario, never with the code's internals beyond what a user of that kind would read: the docs, the registry entries and the public API.
2. Each pass uses fresh agents, so that what was learnt in one pass does not carry into the next.
3. The private DSG case and any private glossary content are never used as scenario data. Scenarios use public cases (koi, hotel-keys and SCAT's corpus) or synthetic data.
