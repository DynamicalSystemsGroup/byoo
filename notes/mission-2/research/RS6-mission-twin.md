# RS6: The fit with DSG's mission-twin work

**Question.** The fit with DSG's mission-twin work (private sources as listed in its brief, read and never committed; the record abstracted): byoo as the SOP part of a twin.

Written at the domain level and in Mission 2's terms. The source is private, read for understanding only, and nothing here quotes it. This record informs the trade studies of D-2 and names no winner.

## Findings

1. **A mission twin is a digital twin whose subject is a mission.** It serves a unit's command and operators across sectors [1]. That is the cast of Mission 2's action arena (command, operators, machine systems, the real world), and a twin is a wider thing than one byoo instance [2].
2. **What a twin holds that byoo would be.** Among much else, a twin holds what each actor may do next, given the state of the mission and what a human has permitted that actor [1]. In Mission 2's terms that is the process ontology, the role policy and their coupling: the SOP part. byoo adds lifecycles with AICC loops, MUST/SHOULD/MAY strength, a metric vector and an operator's own view (G2, G4, G6) [2].
3. **The twin's picture of the mission is derived from records, and sources keep authority over their own facts** [1]. This agrees with G3 and with G5's default that the full state is not persisted [2]. A twin's picture is wider than byoo's per-case state, which need only decide admissibility and feed the logging policy.
4. **Four seams separate the SOP part from the rest of a twin**, each already a binding or a leave in Mission 2:

   | Seam | Other side | byoo's side |
   |---|---|---|
   | Engine | Heavy modelling and projection of the mission | An oracle behind the metric vector's oracle interface [2][3] |
   | Runtime | The platform hosting the twin's parts | The custodian's; the instance administers nothing [2] |
   | Authorisation | Whoever grants permissions to act | The identity and role authority behind the role policy (G9); byoo only checks [2] |
   | Evidence | The record the twin's picture is derived from | The log stores the logging policy names, outside the instance (G5) [2][3] |

5. **The seams match the prior-art index**, which lists the engine, the runtime and the authorisation regime as what byoo leaves, and logs as kept outside [3]. Evidence is where byoo is a producer, so its output must be consumable by the twin.
6. **The check is byoo's, the grant is not.** byoo derives roles from an upstream credential check (G9), so no actor can claim roles through byoo [2]. Rules needing the case's history together with the actor, such as separation of duty, are future scope in the coupling hypothesis [4]; a twin that required them would force that scope forward.
7. **A byoo instance can answer whether an action is admissible without acting**, because Mission 2 has byoo refuse violations of MUST and MUST NOT and warn on SHOULD (G2), with each refusal typed (R-5) [2]. This is the closest fit and the least settled (see below).
8. **A twin's parts are loosely coupled, as G1 and G3 ask of byoo's.** byoo's coupling policies are the by-name joins such a system needs, so a twin consumes byoo's contracts and is no reason to widen them [2][4].
9. **A twin would read byoo's per-operator view and rendered procedure** (G6), not rebuild them [2].
10. **Provenance matters to a consumer.** A twin reading byoo's log needs the event envelope (case, time, actor, content hash, schema version) present and stable [3][4], and the versions in force recorded (R-9, R-7, the non-goal that versions in force are recorded, and D-3's "each with its invariants and version") [2].

## Which of byoo's contracts would have to hold

Read against the coupling hypothesis [4]; D-3 is where each is confirmed.

- **Process ontology and role coupling:** the admissible set for an actor and case readable without acting, with reasons. The MCP surface gives this (G2, G6).
- **Role policy and authority interface (G9):** the interface must not assume one identity provider, so a twin's own authority can stand behind it.
- **Logging policy, store interface, envelope (G5):** append-only, ordered per case, with the schema version readable without byoo running.
- **Metric vector and oracle interface (G4):** a slow, remote, fallible oracle must be tolerated, and its failure typed apart from a conformance finding (G1).
- **Domain interface (G3):** a twin's state is another system to observe, never copy.
- **Surface-free contracts (G1):** MCP, the command line or a library call all work.

## Where sources disagree or are thin

- **Maturity.** The whole is unfinished, so the fit is stated at the domain level and against no settled interface. Contracts designed to it now would aim at a moving target.
- **Fit of scope.** The index says byoo is "possibly" the SOP part [3]. Whether one byoo instance maps to one thing in a twin or spans several is not settled.
- **Whose record.** byoo logs exactly what the policy says and persists no full state (G5). If a twin needs more than that carries, one side must change; the source does not say which.
- **Granularity.** A human's permission to an actor may be finer than core role-based access control (G9); a richer role policy is future scope [2].
- **Citation.** The source is private, so an outside reader cannot check these points.

## What byoo takes, what it leaves

**Takes.**
- Its place as a candidate SOP part behind four seams, with no change to byoo to be one.
- The principle that state is derived from records and sources keep authority, which G3 and G5 already hold.
- Four checks for D-3: the ask-without-acting read; an authority interface that names no provider; an event envelope and schema version readable offline; oracle failure typed apart from a finding.

**Leaves.**
- Being a twin; the engine; the runtime; the authorisation regime; the twin's own record.
- Separation of duty and richer authority (future scope).
- Contracts designed to an unfinished target.

## Feeds

- **G1:** surface-free, typed-error and version requirements; a twin is one more consumer.
- **G2, G6:** the admissible-set read, with reasons.
- **G3:** one authority per kind of fact; a twin's state is a system to observe.
- **G4:** a twin's engine is an oracle; failure typed apart from findings.
- **G5, R-9:** envelope and schema version readable offline.
- **G9:** provider-independent authority interface; separation of duty stays future scope.
- **D-2:** no new coupling arises; the role-policy study takes the granularity question.
- **D-4:** nothing; no component is chosen for an unfinished target.

## Sources

1. DSG's mission-twin work (private; read for understanding, abstracted).
2. `MISSION-2.md` (Intent; Scope at a glance; G1 to G6, G9; R-5, R-7, R-9; D-3), repository path.
3. `MISSION-2-prior-art.md`, the entry for DSG's mission-twin work and its concept-table rows, repository path.
4. `notes/mission-2/architecture/coupling-hypothesis.md`, repository path.
