# Traceability, glossary additions and the integrator's flags (WP3 D-7)

Table A answers every listed input, gap and amendment candidate of D-1 by a named section or defers it with a reason and an owner. Table B ties every element of the contracts to the D-1 seams WP5 will carve. The script `docs/contracts/check.py` reads both tables by their column headers and checks them against the documents and against D-1 (`uv run python docs/contracts/check.py`). Nothing here states a physical choice, and the repository glossary is unchanged.

| | |
|---|---|
| **Package** | WP3 (`work-packages/WP3-scope-of-work.md`), deliverables D-7 and D-8; requirements R-8, R-9, R-11; goal G7 |
| **Table A columns** | `Item` (`input n`, `G-n` or `AC-n`); `Answered by` (one or more `path#heading`, separated by a semicolon, each of which exists, or the word `deferred`); `Deferral reason` and `Owner` (both required when deferred); `Notes` (the elements that answer) |
| **Table B columns** | `Element`; `Contract`; `Needed by` (as in the contract); `D-1 seams` (the full list; for a check, its own seams and those of the elements it tests, because the cells of `assembly-checks.md` are abbreviated); `Notes` (`no code seam yet` where only gap ids tie the element) |
| **Evidence** | `docs/d1-commonality-variability.md` (section 11 for the inputs, 9.1 for the candidates) and its three inventories (`docs/d1-classification`, `docs/d1-coupling-policy`, `docs/d1-gaps`) |

## Table A: inputs, gaps and amendment candidates

Input 5 is answered with input 3 and AC-4 by R-3(e) of the scope (CC-10). AC-5 and AC-10 are deferred as the scope's defaults say; G-6 and G-14 likewise.

| Item | Answered by | Deferral reason | Owner | Notes |
|---|---|---|---|---|
| input 1 | docs/contracts/process-contract.md#1. The process-state factor; docs/contracts/coupling-constraints.md#The elements |  |  | PC-4 the ordered status set; CC-3 takes effect from a status |
| input 2 | docs/contracts/coupling-constraints.md#The elements |  |  | CC-4 tier follows status; the list of rules is pairing data |
| input 3 | docs/contracts/process-contract.md#2. Stages and transitions; docs/contracts/process-contract.md#3. Admissibility, exemptions and guards |  |  | PC-8, PC-9, PC-17; input 5 is answered with this one |
| input 4 | docs/contracts/process-contract.md#3. Admissibility, exemptions and guards |  |  | PC-14 the admissibility table, PC-15 the declared exemption |
| input 5 | docs/contracts/process-contract.md#3. Admissibility, exemptions and guards; docs/contracts/coupling-constraints.md#The elements |  |  | answered with input 3: PC-19 evaluation under a hypothetical status, CC-5 |
| input 6 | docs/contracts/process-contract.md#1. The process-state factor; docs/contracts/domain-contract.md#The elements |  |  | PC-2 to PC-5; DC-13 the domain declares no process state |
| input 7 | docs/contracts/coupling-constraints.md#The cross terms of D-1 section 4.2 and their homes; docs/contracts/coupling-constraints.md#The elements |  |  | CC-6 the derived aggregate; the seam that also holds who asserted is AC-5, deferred |
| input 8 | docs/contracts/process-contract.md#2. Stages and transitions; docs/contracts/process-contract.md#What this document does not cover (deferred or owned elsewhere) |  |  | PC-7 and PC-16; D-1 section 12.2 settled by a default for this contract only (flagged) |
| input 9 | docs/contracts/process-contract.md#4. Roles, permissions and signatures |  |  | PC-12, PC-20 to PC-23, PC-26 |
| input 10 | docs/contracts/process-contract.md#2. Stages and transitions |  |  | PC-11 reader functions |
| input 11 | docs/contracts/process-contract.md#5. Tiers, waivers, plan mode and apply |  |  | PC-30 plan mode, PC-31 atomic apply |
| input 12 | docs/contracts/domain-contract.md#The elements |  |  | DC-5 to DC-8 |
| input 13 | docs/contracts/process-contract.md#5. Tiers, waivers, plan mode and apply; docs/contracts/domain-contract.md#The elements; docs/contracts/assembly-checks.md#The rejection reasons |  |  | PC-28, PC-29; DC-9; RR-26 to RR-28 and RR-54, RR-55 |
| input 14 | deferred | the seam 'an item asserted by records, with who asserted it' is tested against both pairings before it becomes a contract element (scope, Agent's defaults); only the derived aggregate CC-6 is in | the ACE (WP5 scope) | AC-5 |
| input 15 | docs/contracts/process-contract.md#4. Roles, permissions and signatures; docs/contracts/domain-contract.md#The elements |  |  | PC-24 role voice; DC-12 templates and guidance; the split of the prompt text itself is WP5's work |
| input 16 | docs/architecture/logical.md#The interfaces |  |  | IF-4: a front-end gates nothing; no PC element carries it (flagged) |
| input 17 | docs/contracts/domain-contract.md#The elements |  |  | DC-11, DC-10; AX-13 |
| input 18 | docs/contracts/process-contract.md#4. Roles, permissions and signatures |  |  | PC-22 permissions as data with an enforcement mode |
| input 19 | deferred | physical choices of a trade study (TS-1 to TS-4, mission R-12); the logical level states only the criteria PH-1 to PH-19 | WP2 | the criteria are in docs/architecture/logical.md |
| input 20 | docs/contracts/g7-spike.md#4. Finding; docs/contracts/g7-spike.md#6. Routing |  |  | the finding: no confirmation record exists at the recorded commit; PC-26 and PC-27 allow one |
| input 21 | deferred | the ANT process ontology is written by WP6 from the practice; the contracts supply PC-26, PC-28 to PC-31 and the spike's open points | WP6 |  |
| input 22 | deferred | the regression oracle is tested when the SCAT pairing is built; the contracts make each behaviour expressible (CC-3, CC-4, PC-14, PC-15, PC-17) | WP5 |  |
| input 23 | deferred | plots, reports, views and matrices are domain and stay in the SCAT pairing; no contract element is needed | WP5 |  |
| input 24 | deferred | approximate line splits of mixed rows are rechecked before a module is sized for splitting; no effect on the contracts | WP5 |  |
| G-1 | docs/contracts/domain-contract.md#The elements |  |  | DC-5; AC-1 |
| G-2 | docs/contracts/domain-contract.md#The elements |  |  | DC-6; AC-2 |
| G-3 | docs/contracts/domain-contract.md#The elements |  |  | DC-7; AC-3 |
| G-4 | docs/contracts/process-contract.md#5. Tiers, waivers, plan mode and apply; docs/contracts/coupling-constraints.md#The elements |  |  | PC-29 waivers as process records; CC-10 a waiver is not a coupling; AC-4 |
| G-5 | docs/contracts/domain-contract.md#The elements |  |  | DC-11, DC-4, DC-10 |
| G-6 | deferred | nested process machines are needed by neither pairing (scope non-goals); see the flagged point on where an ANT batch state lives | the ACE |  |
| G-7 | docs/contracts/g7-spike.md#4. Finding; docs/contracts/g7-spike.md#6. Routing |  |  | the verdict is updated in the routing; PC-26, PC-27, DC-14 allow and do not require |
| G-8 | docs/contracts/domain-contract.md#The elements |  |  | DC-8 identity across scopes |
| G-9 | docs/contracts/process-contract.md#1. The process-state factor; docs/contracts/domain-contract.md#The elements |  |  | PC-2 the pairing declares the X_P fields; DC-13, DC-3 |
| G-10 | docs/contracts/process-contract.md#5. Tiers, waivers, plan mode and apply; docs/contracts/domain-contract.md#The elements; docs/contracts/assembly-checks.md#Advisory observations (not rejections) |  |  | PC-28 tiers; DC-9; the advisory tier on the ontology itself is the observations AN-1 to AN-5 |
| G-11 | docs/contracts/process-contract.md#4. Roles, permissions and signatures |  |  | PC-12, PC-20 to PC-23; PC-22 enforcement mode |
| G-12 | docs/contracts/process-contract.md#5. Tiers, waivers, plan mode and apply |  |  | PC-30 plan mode and the review artefact |
| G-13 | docs/contracts/process-contract.md#5. Tiers, waivers, plan mode and apply |  |  | PC-31 atomic apply |
| G-14 | deferred | external material with a content-hash provenance is domain content with no base need (D-1 section 6.1); ordinary use of DC-1 and DC-2 | WP6 |  |
| AC-1 | docs/contracts/domain-contract.md#The elements |  |  | DC-5 |
| AC-2 | docs/contracts/domain-contract.md#The elements |  |  | DC-6 |
| AC-3 | docs/contracts/domain-contract.md#The elements |  |  | DC-7, DC-8 |
| AC-4 | docs/contracts/coupling-constraints.md#The elements |  |  | answered by R-3(e): CC-10, a waiver is a soft-constraint report filter and not a coupling, so mission R-11 needs no amendment |
| AC-5 | deferred | tested against both pairings before it is a contract element (D-1 input 14); the derived aggregate enters only through CC-6 | the ACE (WP5 scope) | raised as an amendment candidate only if WP5 finds a contract element is needed |
| AC-6 | docs/contracts/process-contract.md#5. Tiers, waivers, plan mode and apply; docs/contracts/domain-contract.md#The elements; docs/contracts/assembly-checks.md#Advisory observations (not rejections) |  |  | PC-28; DC-9; AN-1 to AN-5 |
| AC-7 | docs/contracts/process-contract.md#4. Roles, permissions and signatures |  |  | PC-12, PC-20 to PC-22, PC-26 |
| AC-8 | docs/contracts/process-contract.md#5. Tiers, waivers, plan mode and apply |  |  | PC-30, PC-31 |
| AC-9 | docs/contracts/process-contract.md#1. The process-state factor; docs/contracts/domain-contract.md#The elements |  |  | PC-2 and DC-13 |
| AC-10 | deferred | a change to the domain ontology as a governed action is a direction, not a contract element; it goes to `notes/directions/` | the ACE |  |

## Table B: elements and their D-1 seams

Every `PC-`, `DC-`, `CC-` and `AX-` element appears once. An element tied only to gap ids has no SCAT code seam and is marked.

| Element | Contract | Needed by | D-1 seams | Notes |
|---|---|---|---|---|
| PC-1 | process | both | X-38, X-37, T-033, T-034, T-057, X-36 |  |
| PC-2 | process | both | X-38, T-024, T-033, G-9 |  |
| PC-3 | process | SCAT | X-39, O-090, T-033, X-37 |  |
| PC-4 | process | SCAT | T-034, T-035, T-036, T-050, X-11, X-12, X-1, X-4, C-044 |  |
| PC-5 | process | SCAT | P-31, P-32, X-37, O-097 |  |
| PC-6 | process | SCAT | O-090, P-1, P-2, P-3, X-30, X-31 |  |
| PC-7 | process | SCAT | O-036, O-039, O-044, T-053, T-059, T-060, T-062, T-065, X-34 |  |
| PC-8 | process | both | T-053, T-067, T-068, T-086, O-049, O-036 |  |
| PC-9 | process | SCAT | O-049, T-053, O-004, X-35, X-36 |  |
| PC-10 | process | both | T-067, T-068, T-086, O-049, P-37 |  |
| PC-11 | process | SCAT | O-003, O-004, O-005, X-35, P-29, T-066 |  |
| PC-12 | process | both | O-049, P-37, P-1, G-11 |  |
| PC-13 | process | both | O-044, O-038, X-33, X-34, P-34, P-35, O-081 |  |
| PC-14 | process | both | X-23, X-24, X-27, X-28, P-21, P-27, O-058, O-086, X-33, X-34, T-059, T-060, O-044 |  |
| PC-15 | process | SCAT | X-28, P-27, O-068, O-077, O-058 |  |
| PC-16 | process | SCAT | O-038, P-34, P-35, O-044, O-017 |  |
| PC-17 | process | SCAT | X-30, X-31, P-2, P-3, O-090 |  |
| PC-18 | process | SCAT | X-30, X-31, P-2, K-021, K-054 |  |
| PC-19 | process | SCAT | K-002, K-005, K-015, X-15, X-16 |  |
| PC-20 | process | both | P-36, O-009, O-007, P-1, O-049, G-11 |  |
| PC-21 | process | both | P-1, O-009, P-36, O-049 |  |
| PC-22 | process | both | P-1, O-025, O-049, P-37, G-11 |  |
| PC-23 | process | both | O-049, P-37, O-039, G-11 |  |
| PC-24 | process | both | O-007, O-009, P-42, P-52, K-049, P-36, T-059 |  |
| PC-25 | process | both | O-081, P-2, P-3, O-044, X-30 |  |
| PC-26 | process | both | O-049, P-37, O-039, O-041, G-11, G-7 |  |
| PC-27 | process | ANT | G-7 | no code seam yet in D-1; since WP6, ANT's light process carries it on its attestation when given (docs/ant/process.md, tests/ant/test_process_entry.py) |
| PC-28 | process | both | G-10, K-021, X-13 |  |
| PC-29 | process | ANT | G-4, G-10, K-021 | no code seam for the waiver itself (SCAT has none, G-4); K-021 is the nearest seam |
| PC-30 | process | both | G-12, O-068, O-077, O-058 |  |
| PC-31 | process | SCAT | O-068, O-077, O-058, G-13 |  |
| PC-32 | process | both | O-049, P-37, O-039, G-11 |  |
| PC-33 | process | both | O-049, P-36, G-11 | added by WP6b-1 (mission R-13); no direct D-1 seam, the seams are those of the declarations attributes most often cite; tests planned in `tests/assembly/test_attributes.py` |
| PC-34 | process | both | T-003, G-7 | added by WP6b-1 (SN-7); tests planned in `tests/assembly/test_versions.py` |
| PC-35 | process | ANT | X-39, T-024, O-044 | added by WP6b-1 (OD-A0-1 (a), R-N8); tests planned in `tests/assembly/test_written_types.py` |
| DC-1 | domain | both | C-019, C-074, T-004, T-018, T-038, T-039 |  |
| DC-2 | domain | both | C-019, C-071, T-022, T-023, T-040, T-041, T-050, K-054, K-072, X-4, X-10 |  |
| DC-3 | domain | both | T-027, T-028, T-051, K-079, G-9 |  |
| DC-4 | domain | both | T-029, T-030, T-049, K-056, K-057, G-5 |  |
| DC-5 | domain | ANT | G-1, T-021, C-008, C-043, C-045 |  |
| DC-6 | domain | both | T-008, T-042, T-046, T-047, T-048, C-043, C-045, G-2 |  |
| DC-7 | domain | ANT | G-3, C-022, C-045 |  |
| DC-8 | domain | ANT | G-8, T-003, K-072 |  |
| DC-9 | domain | both | K-021, K-006, G-10, G-4, X-13 |  |
| DC-10 | domain | both | K-054, K-064, K-072, K-079, K-056, G-1, G-5, G-8 |  |
| DC-11 | domain | both | G-5, K-056, K-090, K-064, C-045 |  |
| DC-12 | domain | SCAT | O-013, O-014, O-015, C-053, O-007, O-009, T-169, K-049, K-109 |  |
| DC-13 | domain | both | X-37, X-38, X-39, T-024, T-033, T-034, T-036, P-30, P-31, P-32, G-9 |  |
| DC-14 | domain | both | G-7, T-003 | since WP6b-1, the name and version are fields of the domain declaration (N-6's domain half, SN-7); tests planned in `tests/assembly/test_versions.py` |
| DC-15 | domain | both | K-006, K-021 |  |
| DC-16 | domain | both | K-021, G-13 |  |
| CC-1 | coupling | both | X-38, X-37, X-39, T-033 |  |
| CC-2 | coupling | SCAT | X-1, X-4, X-10, X-11, X-12, T-050, X-30 |  |
| CC-3 | coupling | SCAT | X-1, X-2, X-3, X-4, X-5, X-6, X-10, X-11, X-12, X-22, X-41, T-050, K-054, K-072, K-090 |  |
| CC-4 | coupling | SCAT | X-13, X-14, X-17, X-18, X-19, X-20, X-21, K-021, P-8, P-19 |  |
| CC-5 | coupling | SCAT | X-15, X-16, K-002, K-005, K-015 |  |
| CC-6 | coupling | SCAT | X-42, C-044 |  |
| CC-7 | coupling | both | X-16, K-021, X-11, X-14 |  |
| CC-8 | coupling | SCAT | X-4, X-11, X-13, X-14, T-050 |  |
| CC-9 | coupling | both | X-1, X-4, X-13, X-42, T-050 |  |
| CC-10 | coupling | ANT | G-4, G-10, K-021 | no code seam for the waiver itself (SCAT has none, G-4); K-021 is the nearest seam |
| CC-11 | coupling | both | X-1, X-13, X-22, X-42 |  |
| AX-1 | assembly | both | O-036, O-039, T-053, T-067, O-044, T-059, T-060, T-062, T-065, X-34, T-068, T-086, O-049 |  |
| AX-2 | assembly | both | T-053, T-067, O-049, P-37, P-36, O-009, T-068, P-1, T-086, O-036, G-11, O-007, O-039, O-041, G-7 |  |
| AX-3 | assembly | SCAT | O-003, O-004, O-049, T-053, O-005, X-35, P-29, T-066, X-36 |  |
| AX-4 | assembly | SCAT | T-034, T-035, P-31, P-32, X-39, O-090, P-1, T-036, T-050, X-11, X-12, X-1, X-4, C-044, X-37, O-097, T-033, P-2, P-3, X-30, X-31 |  |
| AX-5 | assembly | both | O-044, O-038, X-23, X-24, T-034, T-035, O-036, O-039, X-33, X-34, P-34, P-35, O-081, X-27, X-28, P-21, P-27, O-058, O-086, T-059, T-060, T-036, T-050, X-11, X-12, X-1, X-4, C-044, T-053, T-062, T-065, O-068, O-077, O-017, G-12 |  |
| AX-6 | assembly | both | P-1, O-025, O-049, P-37, G-11, O-039 |  |
| AX-7 | assembly | both | G-10, K-021, G-4, X-13 |  |
| AX-8 | assembly | both | C-019, C-074, C-071, T-027, T-028, O-013, O-014, T-004, T-018, T-038, T-039, T-022, T-023, T-040, T-041, T-050, K-054, K-072, X-4, X-10, T-051, K-079, G-9, O-015, C-053, O-007, O-009, T-169, K-049, K-109 |  |
| AX-9 | assembly | both | T-029, T-030, G-1, T-021, T-049, K-056, K-057, G-5, C-008, C-043, C-045 |  |
| AX-10 | assembly | both | T-008, T-042, T-046, T-047, T-048, C-043, C-045, G-2 |  |
| AX-11 | assembly | ANT | G-3, C-022, G-8, T-003, C-045, K-072 |  |
| AX-12 | assembly | both | K-054, K-064, K-021, K-006, G-5, K-056, K-072, K-079, G-1, G-8, G-10, G-4, X-13, K-090, C-045, G-13 |  |
| AX-13 | assembly | both | G-5, K-056, K-090, K-064, C-045 |  |
| AX-14 | assembly | both | X-37, X-38, X-39, T-024, T-033, T-034, T-036, P-30, P-31, P-32, G-9 |  |
| AX-15 | assembly | both | X-39, O-090, X-38, T-024, T-033, X-37, G-9, O-044, O-038, X-33, X-34, P-34, P-35, O-081 |  |
| AX-16 | assembly | both | O-044, O-038, X-33, X-34, P-34, P-35, O-081 |  |
| AX-17 | assembly | SCAT | O-003, O-004, X-30, X-31, K-002, K-005, X-15, X-16, O-005, X-35, P-29, T-066, P-2, P-3, O-090, K-021, K-054, K-015, X-39, T-024, O-044 |  |
| AX-18 | assembly | both | K-021, K-006, G-10, G-4, X-13, X-39, T-024, O-044 |  |
| AX-19 | assembly | both | X-1, X-4, X-2, X-13, X-14, X-42, C-044, G-4, G-10, K-021, K-006, X-10, X-11, X-12, T-050, X-30, X-3, X-5, X-6, X-22, X-41, K-054, K-072, K-090, X-17, X-18, X-19, X-20, X-21, P-8, P-19 |  |
| AX-20 | assembly | both | O-044, O-038, X-28, P-27, O-090, P-1, T-053, T-067, X-33, X-34, P-34, P-35, O-081, O-068, O-077, O-058, P-2, P-3, X-30, X-31, T-068, T-086, O-049, O-036 |  |
| AX-21 | assembly | both | O-049, P-37, O-039, G-11, O-044, O-038, X-33, X-34, P-34, P-35, O-081, P-1, O-009, P-36, O-041, G-7 |  |
| AX-22 | assembly | both | O-049, P-36, G-11, G-10, K-021, X-13, G-4 | added by WP6b-1 (mission R-13) |

## Proposed glossary additions

Terms the documents use and the repository glossary lacks. The glossary is unchanged; the ACE decides which to add.

| Term | Proposed sense | Used in |
|---|---|---|
| finding | A reported result of a check on a record, a scope or the whole, carrying the constraint, the record, the tier and the reason. | logical.md; assembly-checks.md |
| refusal | What the base returns in place of applying an action that is not admissible, or whose trial copy lies outside the state space: what was found, where, what is required, and a stable code or kind. | process-contract.md (PC-25); logical.md (MX-3, MX-7) |
| trial copy | The copy of the state to which an action is applied and which is judged before it replaces the state; the state itself is not touched until the copy passes. | process-contract.md (PC-31); logical.md (MX-4) |
| front-end | A surface that sends the base an action request with an acting identity and a mode and receives its result (a command surface for people, a tool surface for an assistant, a batch driver). It gates nothing. | logical.md (IF-4) |
| tier | A declared grade of finding, in an ordered set. The process ontology states for each tier whether a finding at it blocks, can be waived, or is advisory; a constraint names the tier it carries. | process-contract.md (PC-28); domain-contract.md (DC-9) |
| scope | A case or perspective in which records are read; a declared dimension of the domain factor. The sense proposed by D-1 section 10. | domain-contract.md (DC-7) |
| waiver | A human-justified, append-only exception to a finding of a waivable tier, with a justification, the person, the time and an optional expiry. It filters what is reported and moves no state. The sense proposed by D-1 section 10. | process-contract.md (PC-29); coupling-constraints.md (CC-10) |
| review artefact | What a plan-mode run emits for a person to read before anything is applied: what would change and which findings would result. The sense proposed by D-1 section 10. | process-contract.md (PC-30) |
| assembly check | One of the three checks run at assembly: a well-formed process ontology, a well-formed domain ontology, a compatible pair. Each is a set of requirements AX-n. | assembly-checks.md |
| rejection reason | A stable coded cause (RR-n) for which assembly refuses a pairing, stated as what was found, where, and what is required. | assembly-checks.md |
| broken instance | A deliberately malformed instance (BI-n), named and described in words, that assembly must reject for one stated reason and no other. | assembly-checks.md |
| advisory observation | A note (AN-n) that the assembly report may add to an accepted pairing; it never rejects. | assembly-checks.md |
| process record | A record that is part of the process factor: a signature, a waiver, or one that another declaration introduces. Appended and not edited. Widens the state-space entry, which names the stage, statuses and signatures. | process-contract.md (PC-1, PC-26, PC-29) |
| telling | A record in which an item is asserted, with who asserted it. The sense proposed by D-1 section 10; used by the deferred AC-5. | D-1 section 10 |
| cross term | Any place where the process factor changes what is valid in the domain factor, or the reverse; a coupling constraint is a declared cross term. The sense proposed by D-1 section 10. | coupling-constraints.md |
| when-and-why attributes | What a process ontology states so that a tool's maker can choose it: an answer with citations of declarations, or a declared silence, for each of four required keys (who acts, what a decision must carry, how deep review goes, what is signed and by whom). Proposed by the WP6b scope. | process-contract.md (PC-33); assembly-checks.md (AX-22) |
| name map | A partial map, declared by a pairing and in neither ontology, from the names a process ontology uses for things of the domain side (record types, checks, tiers) to the paired domain's names; with none, every name is read as written. | process-contract.md (PC-35); assembly-checks.md (RR-82, RR-83) |
| pairing version | The names and versions an assembled tool's two ontologies state (PC-34, DC-14), which the tool reports; labels, never compared by the base. | process-contract.md (PC-34); domain-contract.md (DC-14); logical.md (ASM-7) |

## Amendments of WP6b-1 (deliverable D-3)

The amendment set the ACE approved under OD2 (a) (`work-packages/WP6b-1-decisions.md`, Tue 22 Dec 2026 02:29) with its addition (02:57: R-N23 and the name map, OD-A0-1 (a)), and N-1's wording, decided in kind at `work-packages/WP6-decisions.md` 00:34. Each was written on 2026-12-22 by WP6b-1's unit A4; each element carries its own dated note. "Checked by" names the tests the code units write (planned, not yet on `dev`). OD2's conditional registry element in `docs/architecture/logical.md` lapsed with TS-B1's decision (C: no registry code in the base), so none is written. N-2, N-6's domain half and N-15 are routed with no contract change (the scope's table "How this scope sorts the base work"), and only DC-14's place of the name and version is restated here.

| Amendment | Elements | What changed | Source | Checked by |
|---|---|---|---|---|
| 1. The attribute element and its refusal | PC-33 (new); AX-22, RR-80, RR-81, BI-83, BI-84 (new); PC-28, PC-29 coverage | Four required keys, each answered with citations or declared silent; citations of a closed set of kinds; tiers and waiver rules cited against what the process entry carries | mission R-13; amendment 1; R-N23 | `tests/assembly/test_attributes.py` (A5) |
| 2. Names and versions | PC-34 (new); DC-14 (amended); ASM-7 of `docs/architecture/logical.md` (new) | The process ontology states an optional name and version; the domain's sit in its declaration; an assembled tool reports both as its pairing version | SN-7; N-6 (domain half) | `tests/assembly/test_versions.py` (A5) |
| 3. The effect of only appending process records | PC-13 (amended) | A fifth effect value: an action that changes no record, status or stage and lands only process records; it lists no written type and needs no domain operation | P-1 | `tests/assembly/test_written_types.py` (A5) |
| 4. WP5f's R2 | RR-84, BI-87 (new); AX-5 (amended) | Assembly refuses an action that changes a record or a status and lists no written type | WP5f's R2 (`WP5f-decisions.md` 12:55) | `tests/assembly/test_written_types.py` (A5) |
| 5. N-12 | RR-82, BI-85 (new); AX-15 (amended) | The pair check refuses a written type that, read through the name map, the domain does not declare | N-12 | `tests/assembly/test_written_types.py` (A5) |
| 6. The name map | PC-35 (new; amended by A6c: comparisons through the map are on the mapped images); RR-83, BI-86 (new); RR-89, BI-97 (new, A6c: a map that is not idempotent is refused); RR-48, RR-51, RR-54, RR-55, AX-15, AX-17, AX-18 (amended) | A partial map on the pairing, in three parts; identity by default; an unmapped unresolved name is refused as `unresolved name X (no mapping)`; a map entry with no target is refused; the step compares the mapped images of a written type and the listed types (N-b), and a map in which a name is both a target and the source of another entry is refused | OD-A0-1 (a); R-N8; N-b (`WP6b-1-decisions.md` 22 Dec 08:00) | `tests/assembly/test_written_types.py` (A5); `tests/step/test_name_map_images.py`, `tests/assembly/test_name_map_idempotent.py` (A6c) |
| 7. Where the tiers are carried | PC-28, DC-9 (amended) | The process entry carries its tiers and waiver rules and the pairing assembles them; attribute citations of them resolve there | R-N23 | `tests/assembly/test_attributes.py` (A5) |
| 8. The waiver route | PC-29 (amended); RR-85 (amended by A6c: a second waiver rule at one tier), BI-88 (new); AX-7 and the per-action Waivability row (amended); MX-6, MX-9 of `docs/architecture/logical.md` (amended) | A waiver rule names its action, its justification and expiry attachments and two parameter names; the step checks the tier and issues not waivable; findings map to the waiver's; a landing's parameters are kept; desk and step agree | P-2, N-14, SN-6, SN-14, SN-15, SN-16 | `tests/tiers/test_waiver_step.py` (A6) |
| 9. Attachment content as typed content | `docs/records-store.md`, "Attachment content is typed content" (new section) | The records port keeps an attachment's content as the value given (a mapping, an empty string, text with a control character) and reads it back equal | SN-19 (`WP6f-decisions.md` 01:14) | `tests/step/test_records_port_content.py` (A7) |
| 10. N-1's wording | DC-10 (amended) | Four kinds have a checker of the base; the other three are met through the conformance route; no kind added or removed | N-1 | `docs/contracts/check.py`; the ACE's read of the text |
| 11. N-5: one or more target types | RR-33 (amended); BI-89 to BI-93 (new) | A reference names one type or a list of types in order (DC-4: "one or more declared types"); each member is judged on its own, and a list that names no type, a member that is not a type name, a type named twice and two unordered target statements are refused; a reference that reaches a record of a type its target does not list is a finding of the base's checker of the kind reference resolves (DC-4, DC-10), which reads every member | N-5 (`WP6b-1-decisions.md` 09:06, A11) | `tests/assembly/test_check2_target_list.py`, `tests/domain/test_reference_target_list.py`, `tests/ant/test_ant_target_list.py` (A11) |
| 12. One finding per fault | DC-9 (amended: the key `existence`); DC-15 (amended: its refusal at load); AX-12 (amended); RR-86 to RR-88, BI-94 to BI-96 (new) | A constraint of the kind reference resolves may declare `existence = elsewhere` and then reports only a value that reaches a record of an unlisted type, or a blank value; any other value that reaches no record is the finding of a completeness rule of reference resolution that covers its types and fields; the key absent, nothing changes; a misused key is refused at registry load | the ACE's ruling, option (b), on A11 (a fault reported twice is a defect) | `tests/domain/test_reference_existence_key.py`, `tests/ant/test_oracle.py`, `tests/ant/test_ant_target_list.py` (A11) |
| 13. Scope values on records | DC-7, PC-25 (amended: the tenth kind) | A record carries its scope values in the field `scopes`, one per dimension its type uses; a written record without them is refused as the action's declaration not met, and reads are restricted to a scope; per-scope judging is not built | N-2, SN-12, OD4 (b) | `tests/step/test_scopes.py`, `tests/step/test_scope_probes.py`, `tests/step/test_scope_names.py` (A8), `tests/step/test_scope_shared.py` (A8b: a shared value is a list) |
| 14. The status field name | PC-3 (amended); RR-90, BI-98 (new); AX-4 (amended) | A status set names the field of its types' records that holds the status, `status` by default; a name that is malformed, reserved, given differently by two sets of a type, or given by a set with no type is refused at assembly | `work-packages/WP6f-decisions.md` 07:19, option (a) | `tests/step/test_status_field.py` (A8) |

## Flagged for the ACE

Calls and open points found in the consistency pass over the contracts, the logical part and the spike. Nothing in the other documents was changed. The first group needs a call of the ACE; the second is defects `check.py` finds in other units' files, left as they are.

**Calls for the ACE**

1. **The default for a hard constraint's tier (DC-9, CC-4; RR-55, RR-68).** `assembly-checks.md` settles open point 3 of the domain contract by a recommended default: a hard constraint carries a blocking, non-waivable tier (RR-55), and a ladder on it may only be silent or its own tier (RR-68). The domain contract (open point 3, the note of DC-9), the note of CC-4 and the flags of the coupling form still say "left to D-4". Once confirmed, those three places point to RR-55 and RR-68. The alternative is to read hard and blocking as one thing in both directions.
2. **RR-68 against the SCAT worked example.** The worked example of the coupling form puts a ladder (silent, a lower tier, then the constraint's own tier) on one field-presence constraint and states its tier but not its sense, which RR-43 requires. Declared hard, RR-68 rejects SCAT's own ladder; so SCAT's constraints that follow status must be declared soft, or the default of item 1 changes. WP5 must know which.
3. **What "blocks" means for a soft finding (PC-28, MX-6).** PC-28 has each tier say whether a finding at it blocks, but only a hard finding refuses a state (MX-4); a soft finding is reported. The one route by which a blocking soft finding stops anything is a guard that asks whether a finding of at least a severity stands (PC-18). The contracts should say so, or give a blocking soft tier another effect.
4. **PC-7: the base owns the two stage mechanisms** (reading the stage, moving it by listed transitions). The default settles D-1 section 12.2 only for this contract; MX-10 and the interfaces rest on it. The ACE confirms (flagged in the process contract).
5. **Where an ANT batch's states live (PC-3, PC-7, PC-8, G-6).** PC-7 says a pairing without a project lifecycle declares one stage or none, and calls ANT's process a loop of record states; the note of PC-8 and the process contract's worked example have the batch's states (proposed, reviewed, confirmed, committed) as stages; PC-3 lets ANT declare no status-bearing type, and the ANT worked example of the assembly checks declares none. Either the states are stages (one machine in X_P, so one batch at a time) or the batch is a status-bearing record type with status changes (PC-6). Concurrent batches would need a machine per batch, which is the nesting G-6 leaves out. The choice is WP6's, but the contracts must say which reading they hold.
6. **A one-stage pairing against RR-3.** PC-7 allows one stage or none; RR-3 rejects a declared stage that no listed transition enters from the unrecorded stage, so a pairing with one stage and no transition is rejected. Either RR-3 applies only when transitions are declared, or PC-7 requires a start transition.
7. **Plan mode and the trajectory (MX-9, PC-30).** The logical part takes as default that a plan-mode run is not a step of the trajectory and that keeping its review artefact is the pairing's declaration; PC-30 is silent. Settle it in PC-30 or accept it as a statement of the logical part. The ingest practice the spike read writes a review document on every run.
8. **The refusal of a trial copy outside X has no kind (PC-25, MX-4, MX-7).** PC-25 closed the set at nine kinds, all on behalf of the process ontology; the membership refusal is on behalf of the domain and is reported as findings. A test cannot name its kind. State a tenth kind or the form of domain-side refusals (flagged in the assembly checks, point 4, and in the logical part, point 5). Resolved by DC-16, the one domain-side refusal kind, that the result is outside the state space, carrying the hard findings the action introduces; PC-25 stays the process side's closed set, now of ten kinds, the tenth being that the action's declaration is not met (PC-13, PC-32), which covers a record type written outside the declaration and an attachment not met; kept for the numbering. A state changed between a trial and its land has a refusal kind of its own on the base's side, stated under PC-31 beside DC-16's (`STATE_CHANGED`, `state-changed`); it is not an eleventh kind of PC-25.
9. **Two defaults of the assembly checks.** Check 3 judges the pair only after checks 1 and 2 accept; and closure is split so that the structural half is decided at assembly (AX-20 and the cross-references of check 3) and the content-dependent half per action, where one reasonable reading checks closure entirely per action. Also the placement of RR-10 (check 1, where the contract's conditions table has it, or check 3, since a reader is a fact about the pairing). The ACE confirms.
10. **RR-11 may be unreachable.** AX-3, RR-11 and BI-12 presume a pairing can declare a detect predicate applied automatically; the transition tuple of PC-8 has no such field and PC-9 states the rule. Either the tuple gets the field, or RR-11 falls to the base's per-action check.
11. **"Front-ends gate nothing" (IF-4; D-1 input 16) has no PC element.** It follows from mission R-2 and PC-14, and is a test for WP5 and a criterion for WP2. The integrator reads it as no amendment. If the ACE wants it as an element, it is an amendment candidate under mission R-10 and nothing is built on it.
12. **Amendment candidates the contracts build on (mission R-10).** The contracts adopt AC-1, AC-2 and AC-3 (DC-5 to DC-8), AC-6 (DC-9, PC-28), AC-7 (PC-22, PC-26), AC-8 (PC-30, PC-31) and AC-9 (PC-2), and hold AC-4 as no amendment (CC-10). The ACE approved the scope that asks for them, but no recorded decision names them as accepted into the mission, and the mission items they touch (D-1 section 9.1: G2, D-2, D-3, D-5, R-3, R-6, the non-goal on generality) are unchanged in `MISSION.md`. The call is to record them in `WP3-decisions.md` or `WP3-review.md` as accepted amendments, or to name those to remove. If the reading of AC-4 cannot be held, it too is raised and nothing is built on it.
13. **Elements neither pairing needs today.** PC-27 and DC-14 are allowed and not required, on the strength of a G-7 verdict the spike finds ANT's practice does not support (no confirmation record exists); PC-26 is marked as needed by both although ANT's use is open. The scope's definition of good says nothing is in the contracts that neither pairing needs. The call is to keep them as optional (spike, section 5) or to drop them.
14. **Open points the domain contract records, not decided.** Rules about the written form of a record (K-064, K-106, K-109, part of K-072, C-018) are not a kind of constraint (DC-10); if SCAT's oracle needs one, it becomes an amendment candidate. Whether DC-6's end pairs cover the layer-adjacency rule (C-045) is WP5's to show.
15. **A wording point (resolved).** CC-1, SP-5 and CPL-1 now say that a status can also change which actions are admitted (PC-14, PC-15), a route inside the process and not a coupling of validity. Kept for the numbering.
16. **A D-1 erratum (read only).** The G-7 row of the D-1 gaps table says no process records exist to close over; section 7 of D-1 and AC-4 count the waiver as one (the spike, section 4, observation 3). Recorded for the next revision of the record; the G-7 verdict update is routed to the PM of the breakdown.
17. **Glossary.** Which of the proposed terms to add is the ACE's call; "process record" widens the state-space entry, which names the stage, statuses and signatures only.

**Defects `check.py` finds in other units' files** (left red; the owners fix them)

18. Resolved by the later fixes (the interface table and the criteria table); kept for the numbering.
19. Resolved by the later fixes (the grep-list word in `coupling-constraints.md`); kept for the numbering.
20. Resolved by the later fixes (unit names left as owners); kept for the numbering.
21. Conditions without a home (assembly checks, points 2 and 5): the domain contract has no table of the conditions the checks test, and the conditions table of the process contract has no rows for RR-69 and RR-70. Documentation gaps; the owners add the rows or the ACE accepts the present form.

**What the script does not decide.** It checks the scriptable parts of R-4, R-5, R-8, R-9, R-10, R-11, R-13, R-14, R-15 and R-17. Inspection items (that each part of a worked example maps to an element, that a description is concrete, that no sentence binds WP2) are the reviewer's. The cites of the spike are resolved against the reference checkout when it is present and only parsed otherwise.
