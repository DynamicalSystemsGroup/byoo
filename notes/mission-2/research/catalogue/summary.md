# The catalogue: summary

## The outline form

Every outline casts one system as a concrete byoo class under ten headings, in this order (the template, with its rules and an illustration, is [`_form.md`](_form.md)):

1. **System**: name (domain only if private), public or private, sources used.
2. **Domain ontology**: kinds of fact, each with its one authority, and whether byoo reads, writes or observes it.
3. **Process ontology**: stages, steps, actions, guards, re-entry; where AICC sits and between whom.
4. **Metric vector**: losses and oracles, and the improvement setting, or "empty" with the reason.
5. **Logging policy**: what triggers a log and what is logged.
6. **Role policy**: the roles and the identity and role authority.
7. **Couplings**: one line each for role–process, process–domain, domain–metric, process–metric, process–logging, domain–logging.
8. **Persistence points**: where facts, events and attestations live, and what a refused confirm leaves.
9. **Surface**: the operator's view, and the MCP and command line operations.
10. **Misfits**: what the parts and couplings cannot express, each naming what it strains; "none" only when checked.

*(inferred)* in a row means the outline marks it so. The misfits column lists each misfit's primary strain; secondary strains ("also") are in the grouped list.

## The outlines

| System | Process shape | Metric vector | Persistence points | Misfits |
|---|---|---|---|---|
| [Social media engagement](social-media-engagement.md) | Draft, ratified; AICC per reply, person and agent (split *(inferred)*) | Two losses: engagement worth, time spent; inform *(inferred)* | Platform read only; operator's store *(inferred)*; refused: draft staged | none |
| [Social media and brand](social-media-and-brand.md) | Asserted, approved, connected *(inferred)*; AICC per assertion | Two losses: unapproved, unconnected elements; inform *(inferred)* | The two complexes *(inferred)*; refused: assertion staged | none |
| [Technology readiness documentation](technology-readiness-documentation.md) | TRL levels, re-enterable; AICC owner and agent *(inferred)* | One loss: unmet criteria at the current level; inform *(inferred)* | Documentation store *(inferred)*; refused: level unchanged, evidence staged | 2: process–domain, domain–metric |
| [Glossaries](glossaries.md) | Propose, rule, admit; AICC term owner and editor | Two losses: terms not ready, uncited anchors; inform *(inferred)* | Register; working store *(inferred)*; refused admit: term ruled, staged | 1: domain ontology |
| [Letters of support](letters-of-support.md) | AICC loop ask, ingest, conform, confirm inside a stage; signer and drafter | One loss: untraced sentences | Recorded-fact stores *(inferred)*; refused: letter staged | none |
| [Requirements traceability](requirements-traceability.md) | CA/CP: fixed-order stages, re-entry on each design change; AICC engineer and operator | Two losses: untraced requirements, margins; inform *(inferred)* | Flexo MMS, git, append-only stores, image registry; landed attestation compensated by retraction *(inferred)* | 2: process–domain, outside the parts |
| [Service delivery and portfolio](service-delivery-portfolio.md) | Looping stages with hard gates; AICC absent or a gate only *(inferred)* | One loss: projects without traced objectives | Tracker *(inferred)*; refused gate: project stays in stage (deferred) | none |
| [AI evaluation](ai-evaluation.md) | Six steps (scope, declare, plan, execute, determine and attest, report) nested in a contracting lifecycle; AICC domain expert and operator | Empty *(inferred)*: coverage is read by a guard | The record, RDF in git; refused attestation: step open (deferred) | 3: process ontology, role policy, logging policy |
| [Civic claims](civic-claims.md) | *(inferred)* Per claim: pinned, judged, attested, re-entry to judging; AICC analyst and official | One loss: claims lacking support; inform | Version-controlled graph store; events outside; refused: judgment staged *(inferred)* | none |
| [Policy and eligibility](policy-and-eligibility.md) | *(inferred)* Amend, review, release, re-entry to amend; AICC author and policy owner | One loss: unexpected result changes; require within tolerance *(inferred)* | Policy graph, case system *(inferred)*; refused release: draft staged | 2: process–metric, role–process |
| [Contracts and operations](contracts-and-operations.md) | One review per case: running, then stopped or completed; gates raise obligations; AICC at approval | Empty: the consensus metrics are readings | Oracle services; the Track as RDF; outside log store; refused approval: output withheld (staged) | 2: process–metric, logging policy |
| [Shared pipelines](shared-pipelines.md) | Pipeline stages per row, re-entry *(inferred)*; no AICC | Empty *(inferred)* | The sheet; outside log store; refused: move deferred; a landed write compensated | 3: domain ontology, process ontology, surface |
| [Document assurance](document-assurance.md) | Drafted, verified, validated, assured, signed; re-entry to draft; AICC drafter and approver | Empty *(inferred)* | The document repository (git); append-only events; refused: verified, unvalidated (staged) | 2: process–domain, role policy |
| [Governed work](governed-work.md) | None from the row; one governed procedure per instance *(inferred)* | Empty | The governed-work system; custodian's log stores *(inferred)*; refused: deferred | 2: outside the parts |
| [Games and education](games-and-education.md) | Admissible moves, turns looping, one actor *(inferred)* | One metric: mission progress; inform *(inferred)* | Game's own store; refused: move deferred *(inferred)* | 1: process ontology |
| [Work packages](work-packages.md) | Scope, execute (units: build, review, merge), accept; AICC supervisor and agent | Empty | The repository; decisions files and git history; refused: deferred | 4: role–process, role policy, logging policy |
| [Pairing `scat`](pairing-scat.md) | Seven stages with re-entry, plus status per page (stub, draft, done); no AICC block | Empty: tiered findings | Vault, or the instance's git repository; refused: lands nothing; no compensation | 7: domain ontology, process ontology, role–process, process–domain, process–logging, outside the parts |
| [Pairing `ant`](pairing-ant.md) | Stageless; one AICC loop, `ingest` (dry run, batch review, confirmation) | Empty | The instance's git repository; refused: batch staged | 5: domain ontology, process ontology, process–domain, outside the parts |
| [Pairing `agentic-glossary`](pairing-agentic-glossary.md) | Stageless; status draft then accepted; agents act, the chief engineer accepts | Empty | The instance's git repository; refused accept: lands nothing; a trial staged | 6: process ontology, process–domain, process–logging, outside the parts |

## The misfits, grouped

One line per misfit, under its primary strain, its sources after the dash. No misfit strains the metric vector; domain–logging appears only as a secondary strain ("also"). "Outside the parts" holds misfits that name a goal (G3, G5), the scope or the whole class rather than a part or coupling.

**Domain ontology**

- A per-audience view has no place as a view until it is cast as a derived fact or as future-scope glossary views. — `glossaries`
- A shared actant spans perspectives: one kind of fact in several scopes; the authority grain may be refined. — `pairing-ant`
- Status is a page field, so process state lives in a domain system and the authority line blurs (also process ontology). — `pairing-scat`
- Renaming that carries a page's history strains record identity. — `pairing-scat`
- Outside change is constant, not exceptional, and must be noticed per field: the adapter contract's grain (also process–domain). — `shared-pipelines`

**Process ontology**

- Two lifecycles, one nested in a step of the other: the form has no word for nesting. — `ai-evaluation`
- The primer has no process the row names (possibly empty). — `games-and-education`
- One confirmation covers a batch reviewed as a whole, where the form has step-level AICC. — `pairing-ant`
- A waiver's expiry, a time condition, remains beyond R-8's declared deviation (`pairing-ant` names domain and process). — `pairing-ant`, `pairing-agentic-glossary`
- The lock by status at `accepted` is admissibility by status; the case grain is the record. — `pairing-agentic-glossary`
- Stage (project) and status (page) are two machines; the case grain is unclear. — `pairing-scat`
- A stage moved outside byoo becomes an observed fact; the process then only guides. — `shared-pipelines`

**Logging policy**

- One store holding both the domain record and the event log strains their separation (also domain–logging). — `contracts-and-operations`, `ai-evaluation`, `work-packages`

**Role policy**

- Independence between roles, a constraint on role assignment, is future scope. — `ai-evaluation`
- Delegation, a named party accountable for another's act, is future scope. — `document-assurance`, `work-packages`

**Role–process**

- A permission that depends on the case, as when a rule is conditioned on a page's status, reads process state against R-16's independence. — `pairing-scat`, `work-packages`
- Separation of duty (the author may not review) is future scope. — `policy-and-eligibility`
- A verbal approval reported by an operator leaves the confirm's authority with the reporter's role, not the supervisor's credential. — `work-packages`

**Process–domain**

- An attestation's recorded approver (and time) should be the verified identity of the confirmer; the coupling declares writable kinds, not a value bound to that identity. — `document-assurance`, `pairing-agentic-glossary`
- A name map between process and domain vocabularies (class names or record types to type keys; tiers to MUST, SHOULD, MAY under G2). — `pairing-ant`, `pairing-agentic-glossary`
- A domain rule's strictness set by process state (tiers graded by status; stricter shapes per level) has no home in the coupling. — `pairing-scat`, `technology-readiness-documentation`
- Deciding an attestation's staleness strains it only if the case history must be consulted. — `requirements-traceability`

WP14: the name map (both sources say to check it there) and the strictness-by-state grain (`technology-readiness-documentation`).

**Domain–metric**

- A loss that depends on the current level, which is process state, while the coupling feeds oracles domain state only. — `technology-readiness-documentation`

WP14: this line.

**Process–metric**

- A guard on a loss within tolerance is none of the improvement settings. — `contracts-and-operations`, `policy-and-eligibility`

**Process–logging**

- A record that is process state or content and a log at once (signatures and status history; an authored log entry and justification), where Mission 2 keeps logs outside. — `pairing-scat`, `pairing-agentic-glossary`

**Outside the parts**

- The custodian level is out of scope: the system is a neighbour, not a class. — `governed-work`
- Coordination across many instances is the mission twin's, out of scope. — `governed-work`
- Publication of the record to other data products is future scope. — `requirements-traceability`
- The first mission's surface holds domain facts and process records in a store byoo owns (strains G3 and G5). — `pairing-scat`, `pairing-ant`, `pairing-agentic-glossary`

**Surface**

- An in-sheet view is outside the base, against the operators' need to act where they already work. — `shared-pipelines`

## Lessons for WP13

- A gate on zero, full coverage or closure over observed state is a MUST guard on a named condition, joined by process–domain (R-4, R-5), not process–metric, since G4 and R-7's improvement rules apply to the estimated change in V; a gate on an estimated loss within tolerance remains the process–metric misfit above (corrected in `ai-evaluation`, `civic-claims`, `contracts-and-operations`, `document-assurance`; the misfit kept in `contracts-and-operations`, `policy-and-eligibility`).
- Several systems are not several domain ontologies: one ontology spans systems, one authority per kind of fact (G3, R-6); several glossaries are instances of one class or several kinds of fact (corrected in `social-media-and-brand`, `glossaries`).
- Outside change is expected, noticed and never overwritten, not a misfit (G3, R-6) (corrected in `games-and-education`).
- "Staged" and a trial are not missing concepts: a refused confirm leaves deferred, staged or compensated (R-6), and V is estimated per trial (R-7) (corrected in `pairing-ant`, `pairing-scat`).
- AICC steps are not lifecycle stages: AICC loops sit inside stages (G2) (corrected in `letters-of-support`).
