# Concept audit: what each concept of the base is, and where it goes

| | |
|---|---|
| **Status** | Deliverable D-1 of `work-packages/WP11-scope-of-work.md` (approved); a research record under mission D-1 (`MISSION-2.md`). A reasoned first draft of the logical architecture's starting point: WP13 tests it. |
| **Audited** | `src/byoo`, `glossary.yaml` and `docs/contracts/` all read at one commit, `5dc1b1a0` (M3), by `git show 5dc1b1a0:<path>`; terms added to the glossary since, up to dev's tip, are mapped in their own section. The packages are read at the same commit for what each concept does. |
| **Read** | `MISSION-2.md`, `MISSION-2-primer.md`, `notes/mission-2/architecture/coupling-hypothesis.md`, `notes/architecture-practice.md`, the four contracts, `glossary.yaml`; `packages/` only for what each concept does for the entries |
| **Not read** | `dsg-ant-private`: none opened |

A verdict says where a concept goes, not how the new design is built (mission R-13; scope R-4). No verdict names a tool or decides a physical choice; the tools named below (`rdflib`, `pyshacl`) are today's facts, never reasons.

## How to read it

**Levels and parts** are those of `MISSION-2.md`: *Base* (the abstract class: mechanism, no policy), *Class* (a concrete class: its five parts, domain ontology, process ontology, metric vector, logging policy and role policy, joined by six coupling policies: role-process, process-domain, domain-metric, process-metric, process-logging, domain-logging), *Instance* (a deployed instance with its outside bindings), and *Surface* (the MCP server and command line, outside the core). A *representation package* is a per-representation package (RDF, SysML v2, SQLite, MongoDB).

**Verdicts.**

- **kept**: the concept stays in the base, its content possibly rewritten.
- **block**: a thin reusable piece inside the base or beside it, which the parts use (the lifecycle and AICC blocks, the event envelope, the guidance strengths, the deviation, the typing and bounding of values).
- **moved out**: the concept leaves the base, to the destination named in its level-and-part cell: a part, a coupling policy, a representation package or the surface.
- **removed**: no destination; no goal or requirement of the mission needs it, or the design replaces it.

A row's *lines* are not stated per row; the module table below assigns each module's lines to one primary row, and the summary adds them by verdict. A concept the base lacks and the design adds (the metric vector and oracles, the improvement rule, the role policy's authority interface, the AICC block, the case, the authority declared per kind of fact, the event envelope as a whole, the MCP server) is not audited here: it belongs to WP13.

## The concept list: sources and listing commands

The list is generated from three sources. Re-run these from the repository root; each item they print appears in the mapping tables below, and none is left out.

| Source | Command | Items |
|---|---|---|
| Modules of `src/byoo` | `git ls-tree -r --name-only 5dc1b1a0 src/byoo \| grep '\.py$'` | 67 files; lines by `git show 5dc1b1a0:<path> \| wc -l`, 14,998 in all |
| Names in `__all__` | `git ls-tree -r --name-only 5dc1b1a0 src/byoo \| grep '\.py$' \| while read f; do git show 5dc1b1a0:$f \| uv run python -c "import ast,sys; [print(sys.argv[1],e.value) for n in ast.parse(sys.stdin.read()).body if isinstance(n,ast.Assign) and any(getattr(x,'id','')=='__all__' for x in n.targets) for e in n.value.elts]" $f; done` | 294 names in 19 modules |
| First-mission terms | `git show 5dc1b1a0:glossary.yaml \| grep -E '^[a-zA-Z][^:#]*:' \| cut -d: -f1` | 118 terms |
| Terms added since M3 | `diff <(git show 5dc1b1a0:glossary.yaml \| grep -E '^[a-zA-Z][^:#]*:' \| cut -d: -f1) <(grep -E '^[a-zA-Z][^:#]*:' glossary.yaml \| cut -d: -f1)` | 8 terms, in their own section below |
| Contract element ids | `for f in process-contract domain-contract coupling-constraints assembly-checks; do git show 5dc1b1a0:docs/contracts/$f.md; done \| grep -oE '\b(PC\|DC\|CC\|AX)-[0-9]+\b' \| sort -u` | 84 ids (PC 35, DC 16, CC 11, AX 22) |

The four contracts also cite `RR-n` (reasons), `MX-n`, `IF-n` and `TS-n`; these are requirement and trace ids of the contracts' own build, not elements of the four, and each is carried by the row of the element it traces. `docs/contracts/g7-spike.md` and `traceability.md` are records, not contracts. `__init__` re-exports are mapped by the module that defines the name.

### Source to concept row

A row's items, by source. A name in `__all__` is written `module:name`. Lines are at `5dc1b1a0`; each is counted once. A module shared by two rows is split as stated (`n of m`), by one rule: a row takes the lines from the first to the last line of each definition it names (decorators included), blank lines between definitions and helper functions not counted, the ranges being given in the concept table;  the row listing it plain takes the rest. A term marked † was added after M3.

| Row | Modules (lines) | Glossary terms | Contract ids | Exported names |
|---|---|---|---|---|
| CN-01 | - | pairing, pairing bundle, contract | - | `assembly:Pairing` |
| CN-02 | `assembly/__init__.py` (276), `assembly/reason.py` (22) | assembly | - | `assembly:AssemblyError`, `assembly:Outcome`, `assembly:Rejection`, `assembly:assemble`, `assembly:check`, `assembly.reason:AssemblyError`, `assembly.reason:Rejection`, `assembly.reason:reason` |
| CN-03 | - | concrete tool, model instance, instance | - | `assembly:ConcreteTool` |
| CN-04 | - | entry version | PC-34, DC-14 | `assembly:Label`, `assembly:PairingVersion` |
| CN-05 | `process/assembly.py` (571), `assembly/names.py` (42) | - | AX-1, AX-2, AX-3, AX-4, AX-5, AX-6, AX-21 | `process:AssemblyError`, `process:Rejection`, `process:assemble`, `process:check_process` |
| CN-06 | `assembly/domain.py` (533) | - | AX-8, AX-9, AX-10, AX-11, AX-12, AX-13 | - |
| CN-07 | `assembly/pair.py` (408) | - | AX-15, AX-17, AX-18, AX-19 | - |
| CN-07a | `assembly/pair.py` (36 of 444) | - | - | `assembly:PairDeclaration` |
| CN-08 | `assembly/tiers.py` (230) | - | AX-7 | - |
| CN-09 | `assembly/attributes.py` (147) | when-and-why attributes, attribute schema | PC-33, AX-22 | `process:REQUIRED_KEYS`, `process:Attribute`, `process:Citation`, `process:CitationKind` |
| CN-10 | `process/ontology.py` (326), `process/__init__.py` (100) | process ontology | - | `process:ProcessOntology` |
| CN-11 | `process/stage.py` (247) | stage, unrecorded stage, transition, predicate | PC-7, PC-8 | `process:Direction`, `process:MoveCause`, `process:Moved`, `process:ResolvedMove`, `process:StageEngine`, `process:Transition` |
| CN-12 | `process/detect.py` (48) | detect, reader function | PC-9, PC-11, PC-18 | `process:Advice`, `process:DetectRegistry`, `process:Reader` |
| CN-13 | - | decider | PC-10, PC-12 | `process:PredicateKind` |
| CN-14 | - | status, status scheme, status-bearing type | PC-3, PC-4, PC-5 | `process:RESERVED_RECORD_KEYS`, `process:STATUS_FIELD`, `process:StatusScheme` |
| CN-15 | `process/status.py` (131) | status change | PC-6 | `process:StatusAllowed`, `process:StatusChange`, `process:StatusGate` |
| CN-16 | - | action, action declaration, admissible action | PC-13 | `process:Action`, `process:Effect` |
| CN-17 | - | - | - | `process:check_writes` |
| CN-17a | `process/attachments.py` (39 of 236) | - | - | - |
| CN-18 | `process/attachments.py` (197) | attachment | PC-32 | `process:ACTOR_ATTACHMENT`, `process:Attachment`, `process:check_attachments`, `process:check_trial_supported`, `process:pending_attachments` |
| CN-19 | - | signature | PC-26, PC-27 | - |
| CN-20 | `process/admissibility.py` (173) | admissibility table, always-admissible set | PC-14, PC-16 | `process:ANY`, `process:Admissibility`, `process:AdmissibilityCause`, `process:AdmissibilityEntry`, `process:Admission` |
| CN-21 | - | exemption | PC-15 | `process:Exemption` |
| CN-22 | `process/guard.py` (51) | guard | PC-17 | `process:Guard`, `process:GuardRegistry`, `process:GuardVerdict` |
| CN-23 | `coupling/hypothetical.py` (45) | hypothetical status | PC-19, CC-5 | `coupling:HypotheticalRefused`, `coupling:evaluate_as_if`, `coupling:overlay` |
| CN-24 | - | name map† | PC-35 | - |
| CN-25 | - | role voice | PC-24 | - |
| CN-26 | `process/refusal.py` (123) | refusal, declaration not met, not in the state space | PC-25 | `process:Refusal`, `process:RefusalKind`, `process.refusal:Refusal`, `process.refusal:RefusalKind`, `step:DomainRefusalKind`, `step:StepRefusalKind`, `step.step:StepRefusalKind` |
| CN-27 | - | role, machine role | PC-20, PC-21 | `process:Role`, `process:RoleKind` |
| CN-28 | `process/permission.py` (141) | permission rule | PC-22 | `process:PermissionRule`, `process:Permissions`, `process:Permitted` |
| CN-29 | - | enforcement mode | - | `process:Enforcement` |
| CN-30 | - | attribution | PC-23 | `process:Attribution` |
| CN-31 | - | - | - | - |
| CN-32 | `domain/__init__.py` (61) | domain ontology | DC-1, DC-2, DC-3, DC-4, DC-5, DC-6 | `domain:DeclarationError`, `domain:Domain`, `domain:EdgeTypeDecl`, `domain:FieldDecl`, `domain:RecordTypeDecl`, `domain:parse_declarations` |
| CN-33 | `domain/loader.py` (305) | - | - | `domain:REFERENCE`, `domain:TEXT`, `domain:VALUE_SET`, `domain:load_domain` |
| CN-34 | `domain/registry.py` (761), `domain/completeness.py` (177) | rule registry, completeness rule | DC-9, DC-10, DC-11 | `domain:BASE_EXCEPTIONS`, `domain:KINDS`, `domain:LOCALITIES`, `domain:SENSES`, `domain:Finding`, `domain:Record`, `domain:Refusal`, `domain:Registry`, `domain:Rule`, `domain:load_registry`, `domain:read_locality`, `domain:run` |
| CN-35 | `domain/conform.py` (158) | conformance adapter, plain shape | - | `domain:CONFORM`, `domain:conform` |
| CN-36 | `domain/region.py` (196), `domain/neighbourhood.py` (45) | locality, declared reach, checked region | DC-15 | `domain:CheckedRegion`, `domain:checked_region`, `domain:judge_region`, `domain:restrict_shapes` |
| CN-37 | `domain/guidance.py` (54) | - | DC-12 | - |
| CN-38 | `step/scopes.py` (326) | - | DC-7, DC-8 | `step:SCOPES`, `step:ScopeDeclaration`, `step.scopes:CAUSE`, `step.scopes:SCOPES`, `step.scopes:ScopeDeclaration`, `step.scopes:in_scope`, `step.scopes:scope_pairs` |
| CN-39 | - | - | DC-13, AX-14 | - |
| CN-40 | - | page, vault, telling | - | - |
| CN-41 | - | written form, declared exceptions, relay, loader fact, records loader, status reader, differential test | - | - |
| CN-42 | `tiers/tierset.py` (87), `tiers/__init__.py` (33) | tier set | PC-28 | `tiers:Tier`, `tiers:TierSet` |
| CN-43 | `tiers/waiver.py` (259), `tiers/route.py` (285) | waiver | PC-29, CC-10 | `tiers:Finding`, `tiers:Reported`, `tiers:Waiver`, `tiers:WaiverDesk`, `tiers:WaiverRoute`, `tiers:WaiverRule`, `tiers:apply_waivers`, `tiers:not_waivable`, `tiers:waiver_finding` |
| CN-44 | `tiers/ledger.py` (40), `tiers/memory.py` (46), `records/ledger.py` (81) | ledger | - | `records:RecordLedger`, `tiers:InMemoryLedger`, `tiers:WaiverLedger` |
| CN-45 | - | - | CC-1 | - |
| CN-46 | `coupling/__init__.py` (46), `coupling/declaration.py` (115) | coupling constraint, coupling declaration, ladder, sign-off coupling† | CC-2, CC-3, CC-4, CC-7, CC-8, CC-9, CC-11 | `coupling:DIRECTION`, `coupling:KINDS`, `coupling:Coupling`, `coupling:CouplingError`, `coupling:Facts`, `coupling:Finding`, `coupling:OwnConstraint`, `coupling:Reason`, `coupling:Rung`, `coupling:StatusSet`, `coupling:TierSet`, `coupling:check` |
| CN-46a | `coupling/evaluate.py` (144), `coupling/validate.py` (257) | - | - | `coupling:Evaluator`, `coupling:Graded`, `coupling:verify_couplings` |
| CN-47 | `coupling/aggregate.py` (31) | - | CC-6 | `coupling:derive_status` |
| CN-48 | `step/step.py` (941), `step/__init__.py` (77) | land | - | `step:GuardSubject`, `step:Landing`, `step:MissingParam`, `step:NoSuchRecord`, `step:Request`, `step:Step`, `step.step:NOT_A_PERSON`, `step.step:NOT_THIS_TRIAL`, `step.step:NO_TRIAL`, `step.step:STATE_CHANGED`, `step.step:GuardSubject`, `step.step:Landing`, `step.step:Request`, `step.step:Step`, `step.step:json_copy` |
| CN-49 | - | trial, touched set | PC-30 | `step:Trial`, `step.step:Trial` |
| CN-50 | `step/judge.py` (298) | closure, introduced finding | DC-16, AX-20 | `step:COMPLETENESS_RULE`, `step:CONSTRAINT`, `step:COUPLING_CONSTRAINT`, `step:Finding`, `step:Judge`, `step:Judgement`, `step:RegionJudge`, `step:StateSpaceRefusal`, `step:WholeJudge`, `step:introduced` |
| CN-51 | - | - | PC-31 | - |
| CN-52 | - | state changed since the trial, staleness | - | - |
| CN-53 | - | - | AX-16 | `step:Operation`, `step.step:Operation` |
| CN-54 | `process/port.py` (56), `step/state.py` (739) | state port | - | `process:InMemoryPort`, `process:StatePort`, `step:InMemoryTrialPort`, `step:ProcessRecord`, `step:TrialCopy`, `step:TrialPort` |
| CN-55 | `step/records_port.py` (379) | - | - | `step:STEP_KINDS`, `step:RecordsTrialPort`, `step.records_port:STEP_KINDS`, `step.records_port:RecordsTrialPort` |
| CN-56 | - | state space | PC-1, PC-2 | - |
| CN-57 | `records/kinds.py` (526), `records/hooks.py` (45), `records/__init__.py` (128) | process record | - | `records:CARRIES`, `records:KINDS`, `records:RETIRES`, `records:Actor`, `records:AppendHook`, `records:Declaration`, `records:Field`, `records:FieldType`, `records:KindRegistry`, `records:KindSpec`, `records:Record`, `records:Refused`, `records:StoreError`, `records:normalise_instant`, `records:resolve_actor`, `records:system_clock`, `records:takes_text`, `records.serialize:normalise_instant` |
| CN-58 | `records/store.py` (404), `records/batch.py` (39) | store | - | `records:EMPTY_STORE_MARKER`, `records:SUBJECT_CARRIED_AWAY`, `records:CheckResult`, `records:InitResult`, `records:Problem`, `records:RecordStore`, `records:default_directory`, `records:init_store`, `records.batch:append_together` |
| CN-59 | `records/serialize.py` (139), `records/view.py` (182) | - | - | `records:JoinedGraph`, `records:NodeNames`, `records:from_turtle`, `records:names_of`, `records:record_id`, `records:to_turtle`, `records.serialize:B`, `records.serialize:R`, `records.serialize:from_turtle`, `records.serialize:record_id`, `records.serialize:to_turtle`, `records.view:ABOUT`, `records.view:JOIN_FIELDS`, `records.view:JoinedGraph`, `records.view:NodeNames`, `records.view:names_of` |
| CN-60 | `records/history.py` (177) | - | - | `records:Fork`, `records:ForkError`, `records:ForkFound`, `records:Participant`, `records:SignOffView`, `records:WaiverView`, `records:current_status`, `records:fork_finding`, `records:forks`, `records:heads`, `records:signoffs`, `records:status_changes`, `records:waivers_applying`, `records.port:ForkFound`, `records.reconcile:Fork`, `records.reconcile:fork_finding` |
| CN-61 | `records/port.py` (107) | - | - | `records:RecordStatusReader`, `records:RecordsStatePort`, `records:StatusRead`, `records.port:RecordStatusReader`, `records.port:RecordsStatePort`, `records.port:StatusRead` |
| CN-62 | `records/reconcile.py` (293) | - | - | `records:Finding`, `records:Fix`, `records:Names`, `records:PagePort`, `records:check`, `records:check_store`, `records:has_store`, `records:heads_of`, `records:reconcile_records`, `records.reconcile:APPEND_RENAMING`, `records.reconcile:APPEND_STATUS_CHANGE_AFTER_HEADS`, `records.reconcile:FORK`, `records.reconcile:ORPHAN_RECORD`, `records.reconcile:RECORD_STATUS`, `records.reconcile:RESTORE_PAGE`, `records.reconcile:RESTORE_PAGE_STATUS`, `records.reconcile:UNRECORDED_STATUS`, `records.reconcile:Finding`, `records.reconcile:Fix`, `records.reconcile:Names`, `records.reconcile:PagePort`, `records.reconcile:check`, `records.reconcile:heads_of`, `records.reconcile:reconcile_records` |
| CN-63 | `records/command.py` (640), `records/__main__.py` (7) | - | - | `records:Appended`, `records:append_kind`, `records:subcommand_name`, `records:subcommand_names` |
| CN-64 | - | trajectory | - | `step:TrajectoryEntry` |
| CN-65 | `shown.py` (568), `bounded.py` (582) | - | - | `process.refusal:DETAIL_ENTRIES`, `process.refusal:DETAIL_NODES`, `process.refusal:NAME_SHOWN`, `process.refusal:REFUSAL_BYTES`, `process.refusal:REFUSAL_TEXT_BOUND`, `process.refusal:bounded_text`, `process.refusal:shown_name`, `step.canonical:shown_name` |
| CN-66 | `shown_registry.py` (126) | - | - | - |
| CN-67 | `process/kinds.py` (338), `assembly/kinds.py` (197), `coupling/facts.py` (101), `kinds_of.py` (118) | - | - | - |
| CN-68 | `step/canonical.py` (377) | - | - | `step.canonical:CONTENT_DEPTH`, `step.canonical:INT_BITS`, `step.canonical:KEYS_COLLIDE`, `step.canonical:PARAM_INT_BITS`, `step.canonical:SHARING_EXTRA`, `step.canonical:SHARING_TOO_WIDE`, `step.canonical:Budget`, `step.canonical:Uncopyable`, `step.canonical:canonical`, `step.canonical:kind_name`, `step.canonical:scalar_subclass_refusal`, `step.step:CONTENT_DEPTH` |
| CN-69 | - | operating surface, operations layer, surface operation, adapter, installed pairing, hosted form, local form | - | - |
| CN-70 | - | form | - | - |
| CN-71 | - | data product, build manifest | - | - |
| CN-72 | - | admission, snapshot, return, migration | - | - |
| CN-73 | - | registry | - | - |
| CN-73a | - | pairing matrix†, evidence mapping† | - | - |
| CN-74 | - | entry, worked case, alignment, worked instance, finish line† | - | - |
| CN-75 | - | persona, scenario, synthetic user, candidate solution, acceptance criterion, finding (user testing), blocking finding, disposition, pass, measure, brief, evaluator, product reader, fresh user, variant, dry-run read, run record, test identity, ordinary-use run | - | - |
| CN-76 | - | base, mechanism, policy | - | - |
| CN-77 | `__init__.py` (21) | - | - | `__init__:__version__`, `__init__:domain`, `__init__:process`, `__init__:records` |
| CN-78 | - | getting-started path† | - | - |
| CN-79 | - | release set†, release runbook† | - | - |

Folded items, stated: the names `kinds_of` (`str_kind_text`, `kind_among`, `is_empty`, `bounded_lines`, `raised_by`, `kept_as`) and `process/kinds.py` and `assembly/kinds.py` readers are one concept (CN-67); `AX-16` and `AX-20` are single elements of check 3 that land with the operation (CN-53) and the closure judge (CN-50) and not with the pair check (CN-07); `CC-10` is a statement that a waiver is not a coupling and lands with the waiver (CN-43); `PC-18` lands with the conditions a process reads (CN-12) and `PC-2` with the two-factor frame (CN-56).

### Glossary terms added since M3

`glossary.yaml` holds 126 terms at dev's tip: the 118 of M3 and these 8, each mapped, so that nothing is unmapped when this record lands.

| Term | Row |
|---|---|
| pairing matrix | CN-73a |
| evidence mapping | CN-73a |
| name map | CN-24 |
| sign-off coupling | CN-46 |
| finish line | CN-74 |
| getting-started path | CN-78 |
| release set | CN-79 |
| release runbook | CN-79 |

## The concepts

| Id | Concept | Where it lives today | Verdict | Level and part | Reason |
|---|---|---|---|---|---|
| CN-01 | Class declaration: the bundle a class hands to assembly | `assembly.Pairing`; the entries' `bundle.py` | **kept** | Base; composes all five parts and the couplings | G1 and R-1 need a class assembled from declared parts; the form widens from two ontologies plus policy data to five parts and six coupling policies (WP13 draws it). |
| CN-02 | Assembly: compose or refuse, every reason reported, no repair | `assembly/__init__.py` (`check`, `assemble`, `Outcome`); `assembly/reason.py` (`Rejection`, `AssemblyError`) | **kept** | Base; all parts and couplings | R-1 and R-17 require an inconsistent class to be refused naming the part or coupling and the fault; the refuse-with-all-reasons behaviour already exists and typed reasons serve G1. |
| CN-03 | Assembled class that hands out the engines (concrete tool) | `assembly.ConcreteTool` | **kept** | Base; the core that each deployed instance runs | R-14 needs two instances of one class with separate state; the engines it hands out change to the five parts' checks, but the assembled value is what an instance runs. |
| CN-04 | Name and version label of a part or class | `assembly.PairingVersion`, `Label`; optional `name` and `version` of each ontology | **block** | Base; carried by every part | R-7 versions the metric vector and R-9 schema-versions events, and the mission records the versions in force; today the label is optional and never compared, so one small shared label serves all parts. |
| CN-05 | Process-ontology check (check 1: names, stages, roles, predicates, statuses, actions, permissions, attachments) | `process/assembly.py` (571); `assembly/names.py` (42) | **kept** | Base; process ontology | G1 and R-1 keep assembly as the base's mechanism; its content is rewritten over the lifecycle and AICC blocks (R-3), and its permission part leaves with the rows that move. |
| CN-06 | Domain-ontology check (check 2: types, fields, value sets, references, edges, scopes, rules) | `assembly/domain.py` (533), over the in-memory `DomainDeclaration` | **kept** | Base; domain ontology | G1 requires contracts that assume no representation, and this check already judges an in-memory declaration, not a graph; it shrinks only by the rows that move out of the domain part. |
| CN-07 | Pair check (check 3): the parts agree on names, operations, guards, tiers and couplings | `assembly/pair.py` (`check_pair`, `facts_of`) | **kept** | Base; generalised from the process-domain pair to all six coupling policies | R-17 has assembly check each coupling policy, refusing an undeclared one or one that names a part wrongly, and the coupling hypothesis has the base alone compose the parts; the check stays in the base and widens from one pair to six. |
| CN-07a | Pair declaration: what a class declares beside the ontologies (names asked, guards, name map) | `assembly/pair.py` `PairDeclaration`, `NameMap`, `GuardDecl`, `Ask` (36 lines: 58-65, 68-75, 78-86, 89-99) | **moved out** | Coupling policy: process-domain (the declaration only) | R-17 makes each coupling policy a declaration naming both parts, declared in neither part; the declaration moves to its coupling policy while CN-07 keeps the check. |
| CN-08 | Tier and waiver declaration check | `assembly/tiers.py` (230) | **kept** | Base; guidance strengths and deviations | R-1 and R-8 need declared deviations and strengths checked at assembly; the check follows rows CN-42 and CN-43 and is rewritten with them. |
| CN-09 | When-and-why attributes and their required-key rule | `assembly/attributes.py` (147); `process.REQUIRED_KEYS`, `Attribute`, `Citation` | **moved out** | Process ontology part (the when-and-why content); the surface only renders it | R-10 renders purpose, roles, checks and guidance from the declarations alone, so the content is the process part's own and the surface renders it (G6); no requirement of R-1 to R-17 makes assembly refuse its absence. |
| CN-10 | Process ontology as one bundle (roles, stages, statuses, actions, tables, permissions, attributes) | `process/ontology.py` (326); `process/__init__.py` (100) | **moved out** | Process ontology part; its roles and permissions go to the role policy and the role-process coupling (CN-27, CN-28) | G1 and R-17 make the five parts independent; this one value mixes the process's own content with role policy and domain references, so it splits along the parts. |
| CN-11 | Stage machine: stages, the unrecorded stage, transitions with a direction | `process/stage.py` (247); `Transition`, `StageEngine` | **block** | Base block (lifecycle); process ontology | G2 and R-3 build procedures from a lifecycle block that re-enters stages and needs no final state; today's stage engine is one flat machine. |
| CN-12 | Conditions the process reads from the domain: detect predicates, reader functions, what a guard may ask | `process/detect.py` (48); `DetectRegistry`; guards that query domain checks | **moved out** | Coupling policy: process-domain | R-4 makes admissibility depend on observed state, and R-17 forbids the process part naming the domain; the coupling declares which domain facts each named condition observes. |
| CN-13 | Person predicate, decider and the person's second act on a trial | `Transition.decider`; `PredicateKind.PERSON`; `PLAN_WITHOUT_PERSON` in `step/step.py` | **block** | Base block (AICC confirm step, held by a role); process ontology | The primer maps a sign-off to Confirm held by a role; today's decider and person-act rule are that idea inside the flat machine, and R-4 needs the role named by the role-process coupling, not by the transition. |
| CN-14 | Status scheme: ordered statuses per status-bearing record type, with an initial status | `ontology.StatusScheme`; `process.status_fields()` | **block** | Base block (AICC status of a case's step); process ontology | Proposed disposition for D-2 (block); a trade-study choice stays D-2's. The Intent, G2, R-3 and the coupling hypothesis place the process's state in stage, step and AICC status, so an ordered per-record status becomes a position inside a block; whether any per-record status survives in the domain is open for WP13. |
| CN-15 | Status change with a decider, a guard and a gate | `process/status.py` (131); `StatusChange`, `StatusGate` | **block** | Base block (AICC step move); process ontology | Proposed disposition for D-2 (block); a trade-study choice stays D-2's. G2 gives the AICC block loops with guarded moves; a status change is today's move of one record's status and becomes a move of a step. |
| CN-16 | Action declaration: effect, attachments, support for a trial | `ontology.Action`, `Effect` | **moved out** | Process ontology part; the base keeps only the contract | R-4 and R-5 need each action declared with its guidance and affordance, and G1 puts that declaration in the process part's own terms; it loses the write list (CN-17) and the attribution switch (CN-30). |
| CN-17 | Write bound: the record types an action may write, as declared | `Action.writes`; RR-84 | **moved out** | Coupling policy: process-domain (the declaration) | The coupling hypothesis assigns what each stage and step may write to the process-domain coupling, which declares it in neither part. |
| CN-17a | Write-bound check at landing | `process/attachments.py` `check_writes` (39 lines: 163-201, helpers not counted) | **kept** | Base; the action pipeline, generalised to the declared coupling | R-5 has the base refuse a write beyond the stage and step, and R-17 has the base check the coupling; the declaration moves (CN-17) and the refusal stays. |
| CN-18 | Attachments: required, optional or none, person-only, landing in the record | `process/attachments.py` (236); `Attachment`, `pending_attachments` | **block** | Base block (evidence and sign-off carrier); process ontology | R-8 logs operators' reports with evidence and sign-offs by role; an attachment is the thin carrier, whose content the base never reads. |
| CN-19 | Signature: an attestation by an identity in a role, with the guidance version | `Attachment` of kind attestation; `SignOff`, `Participation` records | **block** | Base block (confirm); logged through the logging policy | R-8 and R-9 need an attributed, versioned sign-off in the log; the primer records the versions each action ran under. |
| CN-20 | Admissibility table and the always-admissible set | `process/admissibility.py` (173); `Admissibility` | **kept** | Base; process ontology | R-4 makes admissibility depend only on stage, step, observed state, affordance and where required the estimated change in V; the table is the right mechanism, with its key changed from status to step and observed state. |
| CN-21 | Exemption: a rewrite in a refused status that keeps the status | `ontology.Exemption`; `Admissibility` | **removed** | none | Proposed disposition for D-2 (removed); a trade-study choice stays D-2's. Lifecycles re-enter stages and AICC loops repeat (R-3), so a rewrite inside a step is an ordinary admissible action; SCAT uses one exemption (`instance.py` line 314), which R-11 needs restated as an admissible action within the step, so SCAT keeps its behaviour. |
| CN-22 | Guard hook and registry: a named predicate that refuses a move | `process/guard.py` (51); `GuardRegistry`, `GuardVerdict` | **block** | Base block (normative guard: MUST and MUST NOT refuse); process ontology | G2 makes MUST and MUST NOT guards whose violation is refused; today's guard is that block without the strengths. |
| CN-23 | Evaluation under a hypothetical status | `coupling/hypothetical.py` (45); `overlay`, `evaluate_as_if` | **block** | Base block (estimate before landing) | The primer has a trial estimate f(x, u) before landing, and R-7 estimates V per trial; a one-call substitution view is the thin mechanism. |
| CN-24 | Name map: the pairing reads the process's names as the domain's | `PairDeclaration.name_map`; `NameMap` | **moved out** | Coupling policy: process-domain | It is the first coupling policy by another name (declared in neither ontology, naming both), so R-17 makes it the model of the six. |
| CN-25 | Role voice: text addressed to a role (stage guidance, refusal wording, prompts) | `PC-24` text of the pairing; not held by the base | **moved out** | Process ontology (normative guidance); wording in the surface | R-4 gives each action its guidance, which the process part owns, and G6 shows it to operators through the surface. |
| CN-26 | Typed refusals: a closed set of kinds that say what was found, where and what is required | `process/refusal.py` (123); `Refusal`, `RefusalKind`; `StepRefusalKind`, `DomainRefusalKind` | **kept** | Base; all parts | G1 and R-5 need typed, distinct refusals; the closed set is revised to R-5's list (not afforded, stale, improvement rule broken, malformed oracle output, code failure, role and authority refusals). |
| CN-27 | Roles as data, with a person or machine kind and the rule that a machine never decides | `ontology.Role`, `RoleKind` | **moved out** | Role policy | G9 puts the role names and their mapping from the authority's claims in the role policy; the machine-never-decides rule is a candidate invariant for the role-process coupling (WP13). |
| CN-28 | Permission rules: role, action, optional status and stage, allow or deny, reason | `process/permission.py` (141); `Permissions`, `PermissionRule` | **moved out** | Coupling policy: role-process; the status and stage keys are dropped | Proposed disposition for D-2 (moved out); a trade-study choice stays D-2's. R-16 evaluates the role check and the process check independently, neither reading the other's inputs, and R-4 keys admissibility to stage, step and state alone, so a permission keyed by stage or status has no place; SCAT's two rules deny role and status together (the assistant may not set or leave done) and are restated as an action split: the done move is split so that the role-process coupling grants it only to the coder, which keeps SCAT's behaviour (R-11). |
| CN-29 | Enforcement mode: enforced by the base, or recorded and enforced outside | `PermissionRule.enforcement` | **removed** | none | Proposed disposition for D-2 (removed); a trade-study choice stays D-2's. R-16 has the base permit an action only when both checks permit; a rule the base records and does not refuse has no place. |
| CN-30 | Attribution of an action: the actor required, optional or none | `ontology.Attribution`; `records.Declaration.attribution` | **block** | Base block (the event envelope's actor) | R-8 and R-9 make every logged event attributed by actor, so the per-action switch is replaced by one envelope field. |
| CN-31 | Acting identity bound to a role | `StatePort` acting role; a pairing's own binding | **moved out** | Role policy; instance binding to the identity and role authority | G9 and R-16 have byoo check a credential with an upstream authority through a typed interface and bind the verified identity to roles; today the binding is the pairing's. |
| CN-32 | Domain declaration form: record types, fields, value sets, references, edges | `domain/__init__.py` (61); `FieldDecl`, `RecordTypeDecl`, `EdgeTypeDecl`, `Domain` | **moved out** | Domain ontology part; the base keeps only a representation-free contract | G3 and G1 put the kinds of fact and their schemas in the domain part, in its own terms, over systems byoo does not own. |
| CN-33 | Loader of the domain ontology from an RDF graph in a meta-vocabulary | `domain/loader.py` (305), imports `rdflib` | **moved out** | Representation package: RDF | R-2 keeps every representation's library out of the core, and G7 and D-6 give RDF a package of its own. |
| CN-34 | Rule registry and runner, with completeness rules as one family | `domain/registry.py` (761); `domain/completeness.py` (177); `Rule`, `Registry`, `run` | **block** | Base block (conformance); domain ontology states the rules as data | G1 and R-5 need a conformance finding typed apart from a bug, and the primer pairs Conform with the metric vector; the runner is the thin mechanism, but at 938 lines (6.3% of the base) it is the largest single concept. |
| CN-35 | Constraint-engine adapter: rules written as shapes, run by the engine | `domain/conform.py` (158), imports `pyshacl` | **moved out** | Representation package: RDF | R-2 and R-12 keep a representation's engine out of the core; today `pyshacl` is one of the two core runtime dependencies. |
| CN-36 | Locality and checked region: judge only the records a change could affect | `domain/region.py` (196); `domain/neighbourhood.py` (45), imports `rdflib` | **moved out** | Representation package: RDF | G3 has the instance hold observations, not the full state, and the hop-counting runs over a graph (R-2); a representation that needs incremental checking keeps it. |
| CN-37 | Templates and guidance per record type, held as opaque text | `domain/guidance.py` (54); `Guidance` | **moved out** | Domain ontology part | The content is the domain's and the base never reads it (DC-12); R-10 may render it, which is the surface's job. |
| CN-38 | Scope values on records and identity across scopes | `step/scopes.py` (326); `ScopeDeclaration` | **moved out** | Domain ontology part | G3 has the domain part declare each kind of fact and its schema, and no requirement of R-1 to R-17 names scope values, whose module holds 326 lines (2.2% of the base); the case as first-class is new and WP13's. |
| CN-39 | A domain declares no process: no stage, status or policy | `assembly/domain.py` check; `DomainDeclaration` fields | **kept** | Base; domain ontology | G1 and R-17: no part refers to another, and the process-free domain is the oldest form of that rule. |
| CN-40 | Page, vault and telling: SCAT's authoring units of the domain | `packages/scat-tools`; glossary only (not in `src/byoo`) | **moved out** | Domain ontology part of the SCAT example class | G7 rebuilds the existing processes and domains as example classes; these are that domain's own terms. |
| CN-41 | SCAT-shaped rule vocabulary: written form, declared exceptions, relays, loader facts, status readers, the differential test | glossary; `docs/domain-rules.md`; `tests/domain/` | **moved out** | Representation package: RDF; and the SCAT example class | R-11 preserves SCAT's behaviour and R-2 keeps the core free of a representation; these terms describe how SCAT's rules sit over RDF. |
| CN-42 | Tier set: ordered tiers that block, can be waived, or advise | `tiers/tierset.py` (87); `tiers/__init__.py` (33); `Tier`, `TierSet` | **block** | Base block (normative strengths: MUST, SHOULD, MAY) | G2 and R-5 give three strengths (refuse, warn, guide); an ordered tier set that blocks, waives or advises is the same idea held as policy data. |
| CN-43 | Waiver: a record naming a finding that excuses it, with a justification, a person and an expiry; its step route | `tiers/waiver.py` (259); `tiers/route.py` (285); `WaiverDesk`, `WaiverRoute` | **block** | Base block (declared deviation); logged through the logging policy | R-8 allows a deviation only where declared, to the named role, with a rationale, and always logged; the 544 lines are cut to that rule. |
| CN-44 | Waiver ledger: a four-call append-only interface and an in-memory stand-in | `tiers/ledger.py` (40); `tiers/memory.py` (46); `records/ledger.py` (81) | **removed** | none | A deviation is a logged event through the one store interface (R-8, R-9), so a second store interface for one kind of event has no place. |
| CN-45 | Default of no coupling: absent unless declared | `assembly` accepts a pairing with none; `coupling` (`CC-1`) | **kept** | Base; all coupling policies | R-17 has no part refer to another and a coupling only where two parts must meet; absence is the default. |
| CN-46 | Coupling declaration form: a status binds a domain constraint (threshold, ladder) | `coupling/__init__.py` (46); `coupling/declaration.py` (115); `Coupling`, `Facts`, `Rung` | **moved out** | Coupling policy: process-domain, then each of the six (the declaration) | It is today's one coupling form, binding process position to domain findings; R-17 generalises it to a declaration naming both parts, so the content leaves the base. |
| CN-46a | Coupling evaluator and validity rules | `coupling/evaluate.py` (144); `coupling/validate.py` (257); `Evaluator`, `verify_couplings` | **block** | Base block; one evaluator and one validity check for all six coupling policies | The Intent keeps the mechanism in the base and R-17 has assembly check couplings, so the evaluation stays as one block generalised from the process-domain case (R-4 and R-7 use it for the estimated change). |
| CN-47 | Derived aggregate: an item's status is the least advanced of the records that assert it | `coupling/aggregate.py` (31); `derive_status` | **moved out** | Domain ontology part (derived facts) | R-6 has derived facts carry their inputs; the aggregate is a derived fact, not a coupling. |
| CN-48 | The step: resolve, admit, trial, judge, land, with a fixed order of checks | `step/step.py` (941); `step/__init__.py` (77); `Step`, `Request`, `Landing` | **kept** | Base; the action pipeline across parts | G2 and R-16 need both checks run separately before an action lands; the largest module (6.3% of the base) is rewritten to the order identify, check, estimate, land, log. |
| CN-49 | Trial (plan mode): the changes, the touched set and the findings, with nothing applied | `Step.trial`, `Trial` | **kept** | Base; process and domain | The primer's trial estimates f(x, u) before landing, and R-7 estimates V per trial. |
| CN-50 | Judge of a trial copy: only an introduced hard finding refuses | `step/judge.py` (298); `Judge`, `WholeJudge`, `RegionJudge` | **kept** | Base; domain conformance with the process | G3 notices outside change without blaming the action for what was already there, and G1 types the finding apart from a bug; the closure idea is kept. `RegionJudge` works over a graph (it imports `rdflib`), and that graph form follows CN-36 to the RDF package (R-2). |
| CN-51 | Atomic apply: the state is replaced whole or not at all | `Step.land`; `TrialPort.replace` | **moved out** | Domain ontology part, through its adapters; SCAT's own class keeps all-or-nothing on its local store | Proposed disposition for D-2 (moved out); a trade-study choice stays D-2's. R-6 has a write land through the authoritative system's affordance and declare what a refused confirm leaves (deferred, staged or compensated), which a base-held whole-state replace cannot promise; R-11 keeps SCAT's behaviour, which SCAT's own adapter on its local store provides, so SCAT loses nothing; SCAT's process records are no longer replaced together with its domain state, so any SCAT test that relies on that is listed and approved under R-11. |
| CN-52 | State changed since the trial: a landing on a changed state is refused, not overwritten | `StepRefusalKind.STATE_CHANGED`; `TrialPort.version` | **kept** | Base; observer and domain | G3 and R-5 keep stale and outside change typed and never overwritten; the M3 surface's drift flag (staleness) is the same idea. |
| CN-53 | Domain operation behind each action | `step.Operation`; AX-16 | **moved out** | Domain ontology part (affordance through an adapter) | G3 lands an action through the authoritative system's affordance, which R-2 keeps representation-bound. |
| CN-54 | State port and trial port, with an in-memory reference implementation | `process/port.py` (56); `step/state.py` (739) | **moved out** | Domain ontology part's adapter implementations (instance binding); the base keeps only the interface as a contract; the in-memory form is a test stand-in | G3 has no state in the base beyond observations, so the implementations belong to the domain adapters, while G1 and D-3 keep the interface a base contract (worded as CN-32); most of `step/state.py`'s 739 lines (795 with `process/port.py`) is plain-copy hardening of the kind in CN-67 and CN-68. |
| CN-55 | Records-backed trial port: the stage and domain in memory, the records and trajectory in the store | `step/records_port.py` (379) | **removed** | none | It glues a state port to a log store, which G1 separates; domain adapters and a log store replace it. |
| CN-56 | Two factors: state X = X_D x X_P, with X_P's fields declared per record | glossary; `PC-1`, `PC-2` | **removed** | none | G3 and the primer replace it with the domain's observed state and the process part's case position; the base owns no X_D. |
| CN-57 | Process record kinds, the record and its id, the actor and clock injected | `records/kinds.py` (526); `records/hooks.py` (45); `records/__init__.py` (128) | **block** | Base block (the event envelope: id from content, actor, time, schema version) | R-9 makes events immutable, schema-versioned, attributed and content-hashed; the five kinds become event kinds the parts define. |
| CN-58 | Append-only store: one file per record, atomic batch append | `records/store.py` (404); `records/batch.py` (39) | **block** | Base block (the default log store behind the store interface); the logging policy chooses it | Proposed disposition for D-2 (block); a trade-study choice stays D-2's. The mission's defaults place the default log store in the core as local append-only files, standard library only, with other formats and remote stores from D-4 outside it; R-9 requires the store interface and flat working state, which today's read-in-full reconcile does not give, and the Turtle form (CN-59) leaves it. |
| CN-59 | Turtle serialisation of a record and the joined graph of records and pages | `records/serialize.py` (139); `records/view.py` (182), import `rdflib` | **moved out** | Representation package: RDF | R-2 keeps a representation's library out of the core; a graph view is also how another system could read an instance (R-1), which that package serves. |
| CN-60 | Status history with a git-like fork rule and heads | `records/history.py` (177); `heads`, `forks`, `fork_finding` | **moved out** | Domain ontology part of the vault-based example class | The fork rule serves SCAT's clones of a vault (R-11); the mission's logs are partitioned and append-only, and state lives in its authoritative system. |
| CN-61 | Records status port and reader over the store | `records/port.py` (107); `RecordStatusReader` | **removed** | none | R-9 writes events through a store interface and does not read state back from them, and CN-54 moves the state port's implementations to the adapters; this 107-line adapter (0.7% of the base) joins two ends that both change. |
| CN-62 | Reconcile: where the pages and the records disagree, as findings with fixes as data | `records/reconcile.py` (293) | **block** | Base block (outside-change detection); domain | G3 and R-6 notice change made outside byoo and never overwrite it; the page-specific part moves to the vault example (CN-40). |
| CN-63 | The records command: init, check and one subcommand per kind | `records/command.py` (640); `records/__main__.py` (7) | **moved out** | Surface; the command line adapter | R-2 makes the command line an adapter over the same interface, so 647 lines of core go to the surface. |
| CN-64 | Trajectory: one record per landing, with its parameters | `TrajectoryEntry`; `TrialPort.trajectory` | **moved out** | Logging policy; coupling policies process-logging and domain-logging | G5 and R-9 log exactly what each class's policy says, through its two couplings, and not by default. |
| CN-65 | Bounded, safe text for any value a refusal or finding shows | `shown.py` (568); `bounded.py` (582) | **block** | Base block (typed refusal's bounded detail) | Proposed disposition for D-2 (block); a trade-study choice stays D-2's. R-5 types refusals and G6 has operators read them, so one bound is needed; 1,150 lines (7.7%) for it is the measured excess, and R-12 sets the bar. |
| CN-66 | Producer registry: every place that builds reader-facing text, driven by one test | `shown_registry.py` (126) | **removed** | none | Proposed disposition for D-2 (removed); a trade-study choice stays D-2's. It is scaffolding for a test over CN-65; R-12 counts only `src/byoo`, and the test can read the source itself. |
| CN-67 | Kind readers: a declared name is exactly text, judged before use, repeated per module | `process/kinds.py` (338); `assembly/kinds.py` (197); `coupling/facts.py` (101); `kinds_of.py` (118) | **block** | Base block (one typing of declarations at the boundary) | Proposed disposition for D-2 (block); a trade-study choice stays D-2's. G1 types errors and R-12 counts lines: one rule is repeated in four modules totalling 754 lines (5.0%); one shared block serves it. |
| CN-68 | Canonical plain copy of every action parameter and attachment at the step's boundary | `step/canonical.py` (377) | **block** | Base block (action intake) | Proposed disposition for D-2 (block); a trade-study choice stays D-2's. R-5 types failures at the boundary, and the step then reads only values it has copied; the block is kept thin and shared with CN-67. |
| CN-69 | Operating surface: operations layer, surface operations, the MCP and command-line adapters, installed pairing | `packages/byoo-surface` (14,534 lines, not audited); glossary | **moved out** | Surface | G6 and R-2 serve each class as an MCP server with the command line an adapter over the same interface; these are today's surface terms. |
| CN-70 | Form: the files a store keeps for X_D, read back (SCAT pages, ANT Turtle) | `packages/byoo-surface` `forms.py`; glossary | **moved out** | Representation package (one per representation) | G7 and D-6 give each representation its package, and R-2 keeps that content out of the core. |
| CN-71 | Data product and build manifest: an export, the same state giving the same bytes | `packages/byoo-surface` `export/`; glossary | **moved out** | Surface | G3 and R-1 need another system to read an instance's state, which the surface exports. |
| CN-72 | Admission, snapshot, return and migration of an instance | `packages/byoo-surface` `layer/`; glossary | **removed** | none | Snapshot and return fall under the non-goal "persisting or rebuilding the full state"; migration under the non-goal on changing ontologies through byoo, whose versions in force are recorded; admission, a change that no process declares, against R-6 (facts move only by declared actions). D-3's surface contract may reinstate one (WP13). |
| CN-73 | Registry of entries: finding a class by name, version and attributes | `packages/byoo-registry`; glossary | **moved out** | Surface; the index of example and catalogue classes, fed by the process part's when-and-why content (CN-09) | Proposed disposition for D-2: no mission item needs the registry and none retires it; it is first-mission surface code kept outside the core, and per the glossary no registry code sits in the base (`registry`: its physical form is a trade study's). |
| CN-73a | Pairing matrix and evidence mapping | `packages/byoo-registry` `catalogue.py`; glossary | **removed** | none | The matrix of tried pairings becomes the example classes' tests (G7, R-11); the evidence mapping was never built and no requirement of R-1 to R-17 names it. |
| CN-74 | Example entries and worked cases: SCAT, ANT, agentic, glossary | `packages/*-entry`; glossary | **moved out** | Example classes | G7 and D-7 rebuild the existing processes and domains as example classes outside the core; R-12 measures each process entry against its M3 line count. |
| CN-75 | User-testing method: persona, scenario, synthetic user, run record and the rest | `docs/user-testing/`; glossary | **moved out** | Outside the core: the user-testing method, under D-9 (WP6e and the rest of WP7) | D-9 carries the first mission's runs into this one, and these terms are that mission's method, not runtime concepts; R-14's guides-as-tests are the guides' (CN-78), not the method's. |
| CN-76 | Mechanism apart from policy: the base holds no domain, process or policy content | glossary; `byoo/__init__.py` docstring | **kept** | Base | The mission's Intent keeps the base as mechanism with no policy. |
| CN-77 | Public API apart from private modules; the halves imported on first use | `byoo/__init__.py` (21) | **kept** | Base; the package surface | R-15 asks for a public API kept apart from private modules. |
| CN-78 | Getting-started guides, each run as written by a test | `docs/guide/`; glossary (added since M3) | **moved out** | Surface; the guides (D-8) | G6 and D-8 cover the whole path from writing a class to using an instance, and R-14 runs the guides as tests through the installed command and MCP. |
| CN-79 | Release set and release runbook | `docs/release/`; glossary (added since M3) | **removed** | none | Publishing the PyPI release (#31) is a non-goal and the release is the chief engineer's act (`AGENTS.md`, outward acts); neither is a concept of the base. |

## Summary

83 concept rows. By verdict, rows and the lines of `src/byoo` at `5dc1b1a0` that the verdict's modules hold (each module's lines go to one primary row, or are split as the source table states; 14,998 in all):

| Verdict | Rows | Lines | Share of 14,998 |
|---|---|---|---|
| kept | 18 | 3,754 | 25.0% |
| block | 20 | 6,390 | 42.6% |
| moved out | 35 | 4,075 | 27.2% |
| removed | 10 | 779 | 5.2% |
| **Total** | **83** | **14,998** | 100% |

Reading it: the lines are today's, a first cut of where the weight goes and not a size estimate for M4. Lines in "moved out" rows leave the core only where the destination is outside `src/byoo` (representation packages and the surface do; a part's declaration form may keep a contract in the base, for WP13 to size); "kept" and "block" lines are rewritten, so phase 7 measures them with the count script. The ten rows with the most lines:

| Row | Concept | Lines | Verdict |
|---|---|---|---|
| CN-65 | Bounded, safe text for any value a refusal or finding shows | 1,150 | block |
| CN-48 | The step: resolve, admit, trial, judge, land, with a fixed order of checks | 1,018 | kept |
| CN-34 | Rule registry and runner, with completeness rules as one family | 938 | block |
| CN-54 | State port and trial port, with an in-memory reference implementation | 795 | moved out |
| CN-67 | Kind readers: a declared name is exactly text, judged before use, repeated per module | 754 | block |
| CN-57 | Process record kinds, the record and its id, the actor and clock injected | 699 | block |
| CN-63 | The records command: init, check and one subcommand per kind | 647 | moved out |
| CN-05 | Process-ontology check (check 1: names, stages, roles, predicates, statuses, actions, permissions, attachments) | 613 | kept |
| CN-43 | Waiver: a record naming a finding that excuses it, with a justification, a person and an expiry; its step route | 544 | block |
| CN-06 | Domain-ontology check (check 2: types, fields, value sets, references, edges, scopes, rules) | 533 | kept |

Where the 35 moved-out rows land, by the first destination named:

| Destination | Rows |
|---|---|
| the domain ontology part | 9 |
| a coupling policy | 6 |
| a representation package | 6 |
| the surface | 5 |
| the process ontology part | 4 |
| the role policy | 2 |
| the logging policy | 1 |
| an example class | 1 |
| outside the core (the user-testing method) | 1 |

## The M3 baseline (for mission R-12)

The ACE has confirmed these figures at `5dc1b1a0`; `scripts/count_core.py` (D-3, written by another unit) reproduces them, and `tests/scripts/test_count_core.py` (D-4) asserts them.

| Measure | M3 at `5dc1b1a0` |
|---|---|
| `.py` lines under `src/byoo` | 14,998 (67 files) |
| Core runtime dependencies | `pyshacl`, `rdflib` (`[project].dependencies` of the root `pyproject.toml`) |
| Process module, heavy (`packages/scat-tools/src/scat_tools/process/instance.py`) | 358 |
| Process module, agentic (`packages/agentic-entry/src/agentic_entry/process.py`) | 258 |
| Process module, light (`packages/ant-entry/src/ant_entry/process.py`) | 255 |

This audit re-derived the first four by hand (`git ls-tree` and `git show | wc -l` over the 67 files gives 14,998; the three process modules give 358, 258 and 255) and found them equal. The tree at `1025e796` holds 15,029 lines: the audit's per-module figures are those of `5dc1b1a0`.

## Where the weight is

- The **records store and its command** (CN-57 to CN-64, 2,687 lines, 17.9%) mostly leave: the default store stays as a block (CN-58), the command goes to the surface, the Turtle and graph views to the RDF package. The event envelope and outside-change detection stay.
- The **hardening of declared values** (CN-65 to CN-68, 2,407 lines, 16.0%; most of the 739 lines of `step/state.py` in CN-54 is more of the same) is the largest block of code that no requirement of G1 to G9 names as such. It is proposed as blocks, an open call for D-2, and whether four copies of one rule are justified is the first thing WP13 and the count script will test.
- The **process side** (CN-05, CN-10 to CN-31, 2,234 lines) keeps the check, the table, the guard and the refusals, and splits the roles and permissions out to the role policy and the role-process coupling; the new blocks (lifecycle, AICC) replace the flat machine.
- The **domain side** (CN-32 to CN-41, 2,083 lines at the module level) loses the RDF loader, the constraint engine and the graph locality to the RDF package; the rule runner stays as a base block and the declaration form is a part's.
- The **step** (CN-48 to CN-56) is rewritten rather than removed: it is the action pipeline G2 and R-16 name. The **coupling** side keeps its checking and evaluation in the base (CN-07, CN-17a, CN-46a) and moves only the declarations to the coupling policies.

## Verdicts a reviewer is likely to contest

Every verdict that touches a trade-study choice is a proposed disposition for D-2 (mission R-4, R-13), not the choice.

1. **The hardening layer stays as blocks** (CN-65 to CN-68). 2,407 lines guard against values that lie about their kind. G1 and R-5 need typed, bounded refusals, not four per-module copies of the kind rule. An open call for WP13: remove, type once at the boundary, or keep.
2. **Atomic apply moves out of the base** (CN-51). R-6 settles it: a write lands through the authoritative system and declares what a refused confirm leaves. R-11 is met because SCAT's own adapter on its local store keeps all-or-nothing, so SCAT keeps its behaviour.
3. **Permissions lose their stage and status keys and enforcement mode goes** (CN-28, CN-29). R-16 and R-4 settle it. SCAT's two rules deny role and status together (the assistant may not set or leave done), so they are restated as an action split: the done move is split so that the role-process coupling grants it only to the coder.
4. **The status scheme becomes the AICC status of a step, and the exemption is removed** (CN-14, CN-15, CN-21). The Intent, G2, R-3 and the coupling hypothesis settle the direction; whether any per-record status survives in the domain is open for WP13. SCAT uses one exemption (`instance.py` line 314), which R-11 needs restated as an admissible action within the step.
5. **Snapshot, return, migration and admission are removed; the registry is moved out** (CN-72, CN-73). The non-goals (persisting or rebuilding the full state; changing ontologies through byoo) and R-6 retire the first four; nothing in the mission retires the registry, since G7 and the catalogue choose a class by its attributes, so only its physical form is open. The surface package implements all of them, and the first mission's UC-29 used migration.

## What the sources left unmappable

Nothing in the three sources is unmapped at `5dc1b1a0`: every module, exported name, glossary term (118) and contract id above appears in a row, and so do the 8 terms added since. Two points are stated rather than hidden. First, the audit reads `packages/` only for what each concept does for the entries, so the surface and registry rows (CN-69 to CN-75, CN-78 and CN-79) rest on the glossary and the package layout, not on a reading of their code. Second, concepts the design adds (listed under "How to read it") have no source in the base and are for WP13.

