# The fit check on the working set

| | |
|---|---|
| **Status** | WP14 unit U5 (deliverable D-6 of `work-packages/WP14-scope-of-work.md`; serves WP14 G4 and G6), under mission D-3. A record for the chief engineer's architecture review at M5. It changes no contract: the revisions it names are U5r's. |
| **Set** | The eight outlines of `mvp-cut.md` option C, a recommendation held to M5, which departs from the text of mission D-3 and is his decision (item (d)): `ai-evaluation`, `requirements-traceability`, `letters-of-support`, `work-packages`, `policy-and-eligibility`, `technology-readiness-documentation`, `shared-pipelines`, `document-assurance`, each under `notes/mission-2/research/catalogue/`. |
| **Written against** | The sixteen contracts at 0.1 (`contracts/README.md`, `parts.md`, `couplings.md`, `bindings.md`, `surface.md`), cited by id and not changed. The outlines are read as evidence: a misfit is as the outline records it, and a line the outline marks *(inferred)* is the outline's guess, not the system's. |
| **Not here** | Any edit to a contract (U5r); the review package (U6); outlines outside the eight; any physical choice. |

**How to read it.** "Mission R-n" and "mission Gn" are `MISSION-2.md`'s; "WP14 R-n" and "WP14 default n" are the scope's; "rec n" and "item (a) to (d)" are `WP13-decisions.md`'s, 26 Dec, 04:10; "point n" is a row of `README.md`, "Open points handed to WP14". A disposition is one of three: **held by** a clause that already resolves the misfit; **needs a clause**, named in the revision table (section 5); or **out of scope**, with its reason, becoming a decision listed for M5 (section 3). Each disposition traces to the outline's line and a contract id.

## 1. The count

`catalogue/summary.md` ("The outlines", the misfit column, and "The misfits, grouped") and `mvp-cut.md` 1.1 give 18 recorded misfits on the eight. Read from the outlines' own heading 10, the count is the same.

| Outline | Misfits (summary.md) | Misfits (heading 10 of the outline) | Ids here |
|---|---|---|---|
| `ai-evaluation` | 3 | 3 (a fourth bullet, one class per domain, is marked "not a misfit") | M1 to M3 |
| `requirements-traceability` | 2 | 2 (a third bullet, "Checked", records a fit) | M4, M5 |
| `letters-of-support` | none | none (checked; the row is thin) | none |
| `work-packages` | 4 | 4 | M6 to M9 |
| `policy-and-eligibility` | 2 | 2 (a third bullet, "Checked", records a fit) | M10, M11 |
| `technology-readiness-documentation` | 2 | 2 ((a) and (b)) | M12, M13 |
| `shared-pipelines` | 3 | 3 | M14 to M16 |
| `document-assurance` | 2 | 2 ((a) and (b)) | M17, M18 |
| **Total** | **18** | **18** | |

The counts agree; no difference to explain. Two of the 18 are conditional in the outline's own words: M4 ("no strain unless the case history must be consulted") and M8 (the outline names no instance of the case-dependent permission). They are counted and disposed of as recorded.

Dispositions: 3 held (M2, M8, M14); 9 need a clause (M3, M4, M6, M9, M10, M12, M13, M16, M17); 6 out of scope (M1, M5, M7, M11, M15, M18).

## 2. The misfits and their dispositions

| Id | Outline | Misfit as recorded (strain) | Disposition | Trace and reason |
|---|---|---|---|---|
| M1 | `ai-evaluation` | Independence between roles, "a person may not hold two roles": a constraint on role assignment (role policy) | **out of scope** (X1) | Heading 10, bullet 1. Future scope in the mission (G9; the scope table). The contracts state the boundary: C-P5.5 (no constraint, and a planted one is refused), C-K1.3 (a grant only permits), F-B38. |
| M2 | `ai-evaluation` | Two lifecycles, contracting with the evaluation nested in one of its steps (process ontology) | **held by C-P2.2**, with C-K2.4 and C-B5.5 | Headings 3 and 10. A nested procedure is two classes (C-P2.2). The outline casts the six-step evaluation as the class; the contracting lifecycle is a second class whose "deliver" step is gated by a MUST guard on a named condition that observes the evaluation instance's case position (C-K2.4). That position is a kind of fact whose authority is the other instance, read through an adapter (C-B1) over that instance's own read of a case (C-B5.5; mission G3, "another system can read an instance's state"). C-P2.2's test form already assembles the two-class fixture. Nothing in the outline needs more than the join. See point 12. |
| M3 | `ai-evaluation` | The record is itself the log, so one store holds the facts and their events (logging policy; domain-logging) | **needs a clause** (R11) | Heading 10, bullet 3. The separation the contracts hold is of authority and binding, not of place: the record's items are domain facts with one authority (C-P1.2, C-B1.8), and the base's events are a copy for the record, never read back as the fact (C-K6.7, C-P4.6), through a second binding (C-B3). Two bindings may name one system. No clause says so; R11 states it (a clarification). |
| M4 | `requirements-traceability` | An attestation made outdated by later evidence: strains process-domain only if the case history must be consulted (conditional) | **needs a clause** (R1) | Heading 10, bullet 1. The case history is not needed: the attestation, a fact held in Flexo (heading 2), names the evidence it covered, and "outdated" is a reading derived from that attestation and the evidence's current version token (C-B1.1: the token differs after any change). A MUST guard on a named condition over it refuses (C-K2.4); stale at landing is C-B5.14. What the contracts lack is a declared form for a derived kind that carries its inputs (F-B22): R1. |
| M5 | `requirements-traceability` | Publication of the record to other data products (CA/CP's second half; outside the parts) | **out of scope** (X2) | Heading 10, bullet 2. Future scope in the mission (reporting to other data products, the scope table; `notes/directions/views-and-reporting.md`). No contract speaks of it, rightly. |
| M6 | `work-packages` | A verbal approval is an act in the world reported by an operator with the quote as evidence (R-8); the confirm's authority rests with the reporter's role, not the supervisor's credential (role-process) | **needs a clause** (R7) | Heading 10. The residual is the nature of a report: byoo records that an operator reported an act, with evidence; it does not hold the supervisor's credential. The reporter's role holds the grant (C-K1.5), the evidence is a declared parameter (`logical.md` CN-18), the sign-off is an event kind of the process (CN-19), and the provenance kind "reported" is in the envelope (C-B3.2; mission R-8). What no clause says is how an action is declared a report, so that its event takes that kind (C-B3.2's test form needs a way to cause one): R7. |
| M7 | `work-packages` | Delegation under mandate (the ACE acts for the chief engineer): a named party accountable for another's act (role policy) | **out of scope** (X3) | Heading 10. Future scope (G9; C-P5.5; C-B4.7, which infers no delegation). A class may map both groups to one role (C-P5.3) so that the ACE's act lands; what is lost is the named accountability, which is the delegation itself. |
| M8 | `work-packages` | A permission that depends on the case (role-process); the outline names no instance | **held by C-K1.4**, with C-P2.6 | Heading 10. A grant is keyed by the action's name alone (C-K1.4), so the role check never reads the case (mission R-16). What the state decides is the action's affordance by stage and step (C-P2.6, C-P2.8), and the base permits only when both checks do (mission R-16; `coupling-analysis.md` 2.3, "met by state-dependent admissibility"). Where role r1 may do a at one stage and r2 at another, the class declares two actions, one per stage, each granted to its role. What the contracts do not hold is a grant that reads the case's history with the actor (F-B38; C-P5.5): see M11. Evidence is thin: the outline gives no instance. |
| M9 | `work-packages` | The decisions files are both the approval records (domain facts) and the log of record: one store holds facts and events (logging policy; domain-logging) | **needs a clause** (R11) | Heading 10, last sentence. As M3. Here the log of record stays the decisions files as domain facts (C-B1.8) and byoo's own log is a copy beside them (C-K6.7); an edit to a file outside byoo is an outside change, logged as observed (C-K6.6). |
| M10 | `policy-and-eligibility` | A guard on a loss within tolerance is none of the improvement settings (process-metric) | **needs a clause** (R1, R3, R4) | Heading 10, bullet 1. The recast holds: see point 9. The gate is a MUST guard on a named condition that reads a derived kind, the count of unexpected changes in the replay of the case set under the current and the draft rule version; the tolerance is zero (heading 4, inferred). R1 declares the derived kind; R3 and R4 close the pointers to this verdict. |
| M11 | `policy-and-eligibility` | Separation of duty, "the author may not review", a history constraint (role-process) | **out of scope** (X4) | Heading 10, bullet 2 (stated in the outline as "if wanted"). Future scope (F-B38; mission G9; C-P5.5). Disjoint grants (`propose_amendment` to the author role, `confirm_review` to the reviewer role) hold it only while the authority puts the two people in different groups (C-B4.5); the constraint that one person may not hold both is the future-scope constraint. |
| M12 | `technology-readiness-documentation` | Strictness of a domain rule set by process state: the levels add stricter shapes on the same kinds, and the domain cannot name levels (process-domain) | **needs a clause** (R1, R2, R5) | Heading 10 (a). See point 10, strictness by state. Which kinds each level may write is C-K2.5 (a level is a stage). The stricter shapes are tiers of the domain's own, each a derived kind; a level's advance guard names a condition that reads its tier's kind through C-K2.3. No ladder enters the coupling (C-K2.9 stands). Every line of the outline's levels is *(inferred)* or the row's; the check beyond is weak, as the outline says. |
| M13 | `technology-readiness-documentation` | A loss that depends on the current level, which is process state, while domain-metric feeds oracles domain state only (domain-metric) | **needs a clause** (R1, R6) | Heading 10 (b). See point 10, level-dependent loss. The loss is not level-dependent: the vector holds one loss per tier (unmet criteria at tier t), each fed by its tier's derived kind (C-P3.2, C-P3.3, C-K3.3), and the setting is inform only (heading 7). Which loss the operator foregrounds is a reading of the case position (C-B5.5). |
| M14 | `shared-pipelines` | Outside change is constant and must be noticed per field: the adapter contract's grain (domain ontology; process-domain) | **held by C-B1.3**, with C-B1.1 and C-K6.6 | Heading 10, bullet 1. See point 12. Notice is per record and never overwritten (C-B1.1, C-B1.3); a row is a record, with a token the adapter may compute from a digest of the row. A stage move writes one field of a row conditionally on the row's token (C-B1.2); an outside edit to another field of that row makes the move stale and the operator re-reads: safe, at the cost of more stale refusals. Constant outside change is the normal case the contract is written for (C-B1.3; mission G3). A kind that needs field grain compares two reads in its own terms (C-B1, "Left out"). |
| M15 | `shared-pipelines` | An in-sheet view is outside the base, against the operators' need to act where they already work (surface) | **out of scope** (X5) | Heading 10, bullet 2. "Surfaces beyond MCP and the command line" is a mission non-goal. The five operations are the seam any other surface would use (C-B5.1), and nothing in the contracts prevents one outside the deliverable. |
| M16 | `shared-pipelines` | A row edited by anyone may move stage without byoo: the stage becomes an observed fact and the process only guides (process ontology) | **needs a clause** (R9, R10) | Heading 10, bullet 3. The outline's own resolution holds: the stage is a kind of fact with the sheet as authority, observed (C-B1.3) and logged as observed (C-K6.6); the process reads it through a named condition (C-K2.3) and guides by strength (C-P2.5: SHOULD warns, MAY guides, never blocks). Cases are rows (heading 3), created by anyone, and a case starts nowhere in the contracts (the ACE's 06:46 gap, "no operation that starts a case"): R9 and R10. |
| M17 | `document-assurance` | The approver recorded in an attestation should be the verified identity of the confirmer; whether an action writes that identity into the face or edge (process-domain) | **needs a clause** (R8, R10) | Heading 10 (a). See point 11. The event side is held (the envelope's actor is the verified identity, C-B3, C-B4.3). The domain side is not: an approver typed by the caller is a plain value (C-B5.6) and could name anyone. R8 and R10 let an action declare a parameter that the base fills with the call's verified identity. |
| M18 | `document-assurance` | Delegation, a named approver accountable for an automated or assisted validation (role policy) | **out of scope** (X6) | Heading 10 (b). As M7: future scope (G9; C-P5.5). |

## 3. What goes to M5 as out of scope

Each is a declared out-of-scope misfit, a decision for the chief engineer (WP14 R-10). Five of the six rest on future scope or a non-goal the mission already states; confirming them is the decision.

| Id | Misfit | Reason | Contracts that state the boundary | What would reopen it |
|---|---|---|---|---|
| X1 (M1) | Independence between roles | Constraint on role assignment; future scope (mission G9) | C-P5.5, C-K1.3 | A mission change admitting constraints in the role policy |
| X2 (M5) | Publication of the record to other data products | Reporting downstream; future scope (mission scope table) | none, rightly | The reporting direction (`notes/directions/views-and-reporting.md`) taken up |
| X3 (M7) | Delegation under mandate | Delegation; future scope (mission G9) | C-P5.5, C-B4.7 | As X1 |
| X4 (M11) | Separation of duty | A history constraint; future scope (F-B38) | C-P5.5, C-K1.4 | As X1; it also needs a grant that reads the case's history |
| X5 (M15) | In-sheet view | Surfaces beyond MCP and the command line are a mission non-goal | C-B5.1 | A mission change to the non-goal |
| X6 (M18) | Delegation to a named approver for an assisted validation | As X3 | C-P5.5 | As X1 |

Two residuals of other dispositions are also his, and are named here so that U6 can list them:

- **A gate on a nonzero tolerance** (M10, point 9): the recast carries a tolerance of zero. A nonzero one would put a threshold in the domain's derived kind beside the vector's tolerance, two homes for one number. It is not needed by the set (section 4, point 9).
- **A write checked against a level's stricter shape** (M12): the recast gates the advance out of a level, as the outline's guard does (heading 3). A check of every write against the stricter shape needs a read of the state as if the action had landed, which has no adapter side (`bindings.md`, "Gaps and terms"; rec 2). It stays a named gap for phase 3.

## 4. The ten contract pressures and the open points

### 4.1 The ten pressures of `mvp-cut.md` 1.2

Each verdict is for the contracts as they stand plus section 5's rows. "Tested" means an outline of the set shows it; the three marked "untested on an outline" are stated from the recorded misfits (WP14 R-8).

| # | Pressure | Carried by | Verdict | Tested |
|---|---|---|---|---|
| 1 | A gate on an estimated loss within tolerance | `policy-and-eligibility` (M10) | Recast as an observed-state gate: a MUST guard on a named condition over a derived kind (C-K2.4, R1, R3). No fourth setting. See point 9 | yes |
| 2 | Nesting of one lifecycle in a step of another | `ai-evaluation` (M2) | Held: two classes joined by an observed-state guard (C-P2.2, C-K2.4). Option A2 of the blocks study is not reopened. See point 12 | yes |
| 3 | Strictness of a domain rule set by process state; a loss that depends on the level | `technology-readiness-documentation` (M12, M13) | Held with R1, R2, R5, R6: tiers as derived kinds, one advance guard per level, one loss per tier; no ladder, no level in an oracle. See point 10 | yes, on a thin outline |
| 4 | Per-field notice of outside change | `shared-pipelines` (M14) | Held at record grain (C-B1.1 to C-B1.3); field grain is a kind's own comparison. G-field is not reopened: one outline of the eight. See point 12 | yes, on a thin outline |
| 5 | An attestation's approver as the verified identity | `document-assurance` (M17) | Needs R8 and R10; the pressure is not for a role-domain coupling. See point 11 | yes |
| 6 | One store holding the record and the log | `ai-evaluation` (M3), `work-packages` (M9) | Held in substance (C-K6.7, C-B1.8); R11 states it | yes |
| 7 | A permission or a delegation the role check cannot hold | `work-packages` (M6 to M8), `document-assurance` (M18), `policy-and-eligibility` (M11), `ai-evaluation` (M1) | Split: the case-dependent permission is held (M8); the verbal approval needs R7 (M6); independence, delegation and separation of duty are out of scope (X1, X3, X4, X6) | yes |
| 8 | A per-audience view | `glossaries` (outside the set) | Future scope already (mission scope table; `logical.md` LR-1: a view is a derived fact or future scope). With R1 a class may hold one audience's view as a derived kind; no second ontology. No clause | untested on an outline |
| 9 | A deviation with an expiry | `pairing-ant`, `pairing-agentic-glossary` | No clause. A deviation is allowed at a declared place, to a named role, with a rationale, and always logged (C-P2.7; mission R-8). Admissibility reads no time (C-P2.6; mission R-4), so an expiry is not added as a base concept. A class that needs one records the waiver as a domain fact whose "in force" reading is a derived kind over the waiver and the observation time (R1). See point 8 | untested on an outline |
| 10 | A name map between process and domain vocabularies | `pairing-ant`, `pairing-agentic-glossary` | Held, no clause. The coupling already is the map between the process's names and the domain's kinds (C-K2.3, C-K2.5, C-K3.3); a system's own keys are the adapter's binding (C-B1); tiers to MUST, SHOULD and MAY are the strength each action's guidance carries (C-P2.5). A separate map would be a new concept (direction 57). See point 10 | untested on an outline |

### 4.2 The open points the scope gives U5

**Point 8, a deviation with an expiry.** Verdict: no clause and no new concept; the pressure is not carried by the set (pressure 9). Reason: an expiry is a time condition and admissibility reads no time (C-P2.6; mission R-4); the observed-state route through a derived kind (R1) is the way to express one if a class needs it. Trace: `logical.md` section 7; C-P2.7; pairings' misfits, "A waiver's expiry". Untested on an outline (WP14 R-8).

**Point 9, the tolerance gate.** Verdict: recast as an observed-state gate; no fourth improvement setting. Reason:

1. The one outline in the set that needs the gate is `policy-and-eligibility`, and its own text supplies what the recast needs. Heading 2 makes the calculated results derived facts (deterministic, with the rule version and the case inputs named). Heading 7: amend writes a draft rule version, and release observes "the rule version and the case set". The draft is a landed fact by the time release is asked, so the replay is a reading of present state, not of a state as if an action had landed. Heading 4 sets the tolerance at zero unexpected changes (inferred), which is the "zero" of F-B16's own example.
2. The recast is therefore: a derived kind in the domain (the count of unexpected changes in the replay, with its inputs, F-B22), a named condition over it declared in C-K2 (C-K2.3), and a MUST guard on that condition at the release action (C-K2.4). The loss may also sit in the vector at the inform setting, to show the count in the operator's view; it does not gate (C-K4.7).
3. The outline does not show that it cannot hold. A fourth setting would change what mission G4 says its rules are; the evidence is one outline whose setting is marked inferred, and `coupling-analysis.md` 5 gives the same reason. What the outlines do not test is a gate on a nonzero tolerance, named in section 3.
4. Not decided here, for M5 with the cut: if the chief engineer wants a nonzero-tolerance gate, the fourth setting is one more rule in LB9 and one more name C-K4 may cite, no new coupling (`coupling-analysis.md` 5, reason 3); it changes mission G4, C-K4.3 and C-P3.5 (their "three settings"). The recommendation is the recast.

Revisions: R1, R3, R4. WP14 default 6 is applied.

**Point 10, three questions.**

- *Name map.* Verdict: held; see pressure 10. Untested on an outline.
- *Strictness by process state.* Verdict: carried without a ladder in the coupling. A level is a stage; what a level may write is its write scope (C-K2.5). A level's stricter shape is a tier of the domain's own documentation ontology, which the outline says has a core and stricter shapes added without touching it (heading 2); each tier is a derived kind, so the domain names tiers and never levels (C-P1.4, mission R-17). The coupling maps a level's advance condition to its tier's kind (C-K2.3), and the advance is a MUST guard (C-K2.4). C-K2.9 stands: the coupling declares what a condition observes and what a step may write, and nothing varies by state in it. Revisions: R1, R2, R5. Residual: section 3, the write-time check.
- *A loss that depends on the level.* Verdict: no level enters the vector. The vector holds one loss per tier, the setting is inform only (the outline's own, inferred), and the oracle sees only its batch of states (C-B2.7, C-K3.1). The alternative, the current level as a domain fact with its authority named, would duplicate process state in a domain system, the blur `pairing-scat` records, and is rejected. Revision: R6 (a pointer in C-K3), with R1 for the tier kinds.

**Point 11, an approver as the verified identity.** Verdict: no role-domain pressure appears, and `coupling-analysis.md` 2.3's coupling is not needed. The verified identity is a value (issuer and subject, C-B4.3), not a role, and the role policy is not read: the base fills a declared parameter of the action with it, as it fills the envelope's actor. Reason: the event side is already held (C-B3, the actor field; CN-19). The domain side, the approver inside the face or edge, needs the value to come from the base and not the caller, or accountability rests on a typed name. The check on the outline: `document-assurance` heading 7 says "whether an action writes the actor's identity into the attestation is declared here (process-domain)", which the coupling's write scope (C-K2.5) and the action's declared parameter together express; no third part is named. Revisions: R8, R10. F-B38 is not touched.

**Point 12, two questions.**

- *Nested lifecycles.* Verdict: not needed. `ai-evaluation` is the only outline of the set that nests (one of 19 in all), and it is held as two classes joined by an observed-state guard (M2). The reopen test of `blocks-and-metrics.md` is a second outline that two classes cannot express, or a join that is awkward for operators; the set shows neither. One residual, stated: an operator sees the contract and the evaluation as two cases in two instances' listings (C-B5.3), not as one case; the outline's own operator view (heading 9) lists evaluation cases by step, which is the inner class's. No clause.
- *Per-field notice.* Verdict: not needed as a base grain. `shared-pipelines` is the only outline of the set that presses on it, on a thin, inferred outline. The reopen test of `domain-interface.md` is several outlines needing it by default; the set shows one. Record grain with a digest token holds (M14); the cost is some false stale refusals, which are safe. A residual, named and not filled: the outline logs the old and the new value of a changed field (heading 5, inferred); an observation returns the changed record and its token, and the base keeps no copy to compare (C-K6.7, F-B28), so the old value is not available to the event unless the kind compares two reads in its own terms.

## 5. The revision table

U5r makes these changes, each in the file of the contract named and with its version raised by the README's rule (section 3): a change that alters an invariant or an interface raises the major, a clarification that alters neither raises the minor. Each row is one clause. Test forms are U5r's to write (WP14 R-2). No row adds a part, a coupling, a block or a term the architecture lacks; the wording each needs is in section 7.

| Row | Contract and invariant | What changes | Resolves | Version |
|---|---|---|---|---|
| R1 | C-P1 (`parts.md`), new C-P1.8 | A kind may be declared derived: it names the kinds it derives from, is observed and never written, and each value read carries its inputs (F-B22). Its authority is the system or adapter that computes it (C-P1.2 still holds). A test would declare a derived kind with no inputs (refused) and read one (inputs present) | M4, M10, M12, M13; points 8, 9, 10; pressures 1, 3, 8, 9 | major |
| R2 | C-K2.3 (`couplings.md`) | A named condition reads as met, unmet or cannot be determined from the kinds it observes; the process still defines none (C-P2.5). Where the reading needs a computation (a coverage, a count, a tier's criteria), the kind observed is a derived kind (R1), so no contract leaves the condition's definition unplaced | M10, M12; points 9, 10 | major |
| R3 | C-K4.8 (`couplings.md`) | Replace "the fit check's" with this record's verdict: the coupling declares no gate on a loss within tolerance; the gate is a C-K2.4 gate over a derived kind (point 9); a fourth setting is the chief engineer's at M5, with the reasons of point 9. The test form is unchanged | M10; point 9 | minor |
| R4 | C-K2.4 (`couplings.md`), test form and trace | Replace "The tolerance gate is left to the fit check (point 9, C-K4)" with the verdict, and add that a loss named in an entry is still refused. The invariant is unchanged | M10; point 9 | minor |
| R5 | C-K2.9 (`couplings.md`) | Replace "Whether a class needs strictness to vary by state is the fit check's (point 10)" with the verdict: strictness by state is carried as one condition per level over a tier's derived kind (C-K2.3, R1, R2); the coupling holds no ladder. The invariant is unchanged | M12; point 10 | minor |
| R6 | C-K3 "Rests on" (`couplings.md`) | Replace "A loss that depends on a level is open point 10, the fit check's" with the verdict: the vector holds one loss per tier, the level never enters an oracle (C-B2.7, C-K3.1), and which loss is foregrounded is a reading of the case position | M13; point 10 | minor |
| R7 | C-P2 (`parts.md`), new C-P2.10 | An action may be declared a report of an act done in the world: it carries a required evidence parameter (plain data), lands only the record of the report within its write scope (C-K2.5), and its event takes the provenance kind "reported" (C-B3.2). Byoo does not verify the act; the grant to the reporting role is C-K1's. A report with no evidence is refused at intake (C-B5.6). A test would run one report action and read back its kind | M6; pressure 7 | major |
| R8 | C-P2 (`parts.md`), new C-P2.11 | An action may declare a parameter to be filled with the call's verified identity (issuer and subject, C-B4.3). It is data for a write; it is never an input to a check (C-P2.6, C-K2.7), and it names no role (C-P2.4) | M17; point 11 | major |
| R9 | C-P2 (`parts.md`), new C-P2.12 | A case starts only by an action the process declares for it, naming the stage and step it enters (C-P2.3); the operations interface keeps its five operations (the start is an act, LB13) and the action is granted in C-K1 like any other. This takes the ACE's 06:46 gap, "no operation that starts a case". A test would start a case by a granted role and refuse one by another | M16 | major |
| R10 | C-B5.6 (`surface.md`) | Intake (a) fills a parameter declared by R8 with the verified identity, and refuses a caller-supplied value for it as a conformance finding naming the parameter; (b) accepts, for a start action (R9), a case the instance does not yet hold, and refuses a case not held for any other action, as now | M16, M17; point 11 | major |
| R11 | C-B3 (`bindings.md`), interface | State that a log store and a domain adapter are two bindings that may name one system; the system's own record stays the domain fact, and the base's log stays a copy that is never read back as the fact (C-K6.7). No invariant changes | M3, M9; pressure 6 | minor |

**Rows of the ACE's 06:4x and 06:5x entries (`WP14-decisions.md`).** Taken here: "no operation that starts a case" (06:46), because M16's rows are cases created by anyone (R9, R10). Left to WP14-TIDY, each because no misfit of the eight turns on it:

- no refusal type for a store that definitively declines an append (06:46);
- C-B3's envelope fields beyond LB10 (06:46);
- F-B12 read as a MUST (06:46; section 2 cites mission R-16's "both permit" and not C-B5.11 for M8);
- C-P2.7's provisional "not permitted" and whether a deviation is logged when the policy is silent (06:46; point 8 does not depend on it);
- C-B5's reading of mission R-16 on the estimate (06:47, already in TIDY's list).

## 6. Gaps, named and not filled

- **Thin evidence.** Four of the eight outlines are marked inferred throughout (`policy-and-eligibility`, `technology-readiness-documentation`, `shared-pipelines`, and most of `letters-of-support`). M10 (a tolerance of zero is inferred), M12, M13, M14 and M16 are disposed of on lines the outline's author guessed. A record of the real systems could change them; none is read here (new research is a non-goal).
- **The as-if read and "conform"** of LB12 have no adapter side (C-B1, "Left out"): they bear on the write-time strictness check (section 3) and on any class that wants "no new finding" (C-B5.17).
- **Where a derived kind is computed**: by the system or by the adapter is phase 3's; R1 states only that its authority is the one that computes it.
- **The old value of a changed field in an outside-change event** (point 12): not held by the base.
- **The number of a major raise at 0.x.** `contracts/README.md` section 3 says a change that alters an invariant raises the major and that no contract is 1.0 until the ACE sets it; it does not say how a major raise reads at 0.x. U5r needs the ACE's reading; this record writes "major" and "minor" only. A defect in WP14's own README, left to WP14-TIDY.
- **No outline tests** the deviation expiry, the name map or the per-audience view (pressures 8 to 10).
- **Operator view across two classes** (point 12): one case may appear as two; unmeasured.

## 7. Terms this record uses that `terms.md` and `MISSION-2.md` lack

Used in the sense given, not defined for the architecture:

- **derived kind**: a kind of fact whose values are derived facts (mission R-6 and F-B22 use "derived fact"; `terms.md` has no entry); R1 proposes it;
- **tier**: a stricter shape of a domain's own ontology (the outline's word, "stricter shapes"); used for the domain's side of a level;
- **report action**, **start action** and **actor parameter**: the three declarations R7 to R9 propose, in the mission's words ("reported", "a case"; `logical.md` CN-18) and not in `terms.md`; each is a finding for the ACE, not a coinage, until U5r and the review take them;
- **reading** (of a named condition): met, unmet or cannot be determined, from `catalogue/summary.md` L1 ("recast as readings"); `terms.md` has "named condition" only;
- **record grain**: `domain-interface.md`'s G-key, a version token per record; `terms.md` has "version token" and no grain;
- **observed-state gate**: the scope's and `coupling-analysis.md` 5's phrase for a MUST guard on a named condition (F-B16).
