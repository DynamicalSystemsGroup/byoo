# Source trace: WP14c (functional, at his gate) and WP14d (logical scope, DRAFT)

Read-only trace. Sources: `work-packages/WP14c-decisions.md` (C), `work-packages/WP14d-decisions.md` (Dd), `work-packages/MISSION-2-decisions.md` (M2), `notes/inputs/next-mission-directions.md` (§n, 25 Dec), `MISSION-2.md` (MIS, approved 25 Dec), `AGENTS.md`.

## 1. Classification of the source rows (26 Dec, from 17:00, plus earlier rows the items cite)

| Row | Few words | Class | Note |
|---|---|---|---|
| C 10:21, 10:23 (x2), 10:26, 10:27 | OD1 to OD4 answers; "we need to separate computing..." | I | Rulings on pop-ups |
| C 10:28 | "may be logged as part of the justification" | D | In the scope he approved at 10:48 |
| C 10:31 | "you need to also built glossary with notation" | I | |
| C 10:33, 10:34, 10:35; M2 10:18 | SysML tools allowed; trade-study default; uv; "Own, checked by GDS" | I | |
| C 10:43 | "its okay to null parts" | D, adopted | Placed in the scope's Rulings, approved 10:48, so I by adoption |
| C 10:47, 10:48; M2 09:52 | verbose mode; "Approve the scope" | I | |
| M2 10:05 | "domain ontology needs to be able to include dynamics" | D, adopted | WP14c scope Δ-18, approved 10:48 |
| M2 12:09 | "we cannot (and should not) stop the user from building bad games" | D | Applied since; CON-31 |
| M2 12:29 | "Allow, as a coupling" | I | Ruling |
| C 17:24 | trials checked against code | ACE | On his question |
| C 17:46 | "domain dynamics are surrogates"; "not forcing the learning based control paradigm" | D | "for now i don't think we need to change our model" |
| C 17:47 | "Fix it now" | I | Approves the ACE's wording offer |
| C 17:52, 17:53, 18:03 | R-15 result; merges | ACE | |
| C 17:54 | "handling what to do with surprise belongs on the process ontology..." | D | Has "we should make it clear"; near I, but the ACE offered only the example |
| C 17:56 | "Add it now" | I | The sensor example only |
| C 18:08 | "need to be pre-soldered" | D | ACE labels it "his direction" |
| C 18:13 (a) | "i am okay with this being part of the logical layer architecture" | I | Pre-soldering goes to the logical level |
| C 18:13 (b) | "flight simulator game but with a whole crew" | D | |
| C 18:14 | "architecture out of the box ... fill in the sensors, actuators, and policies" | D | ACE labels it "his direction" |
| C 18:16 | "instruments are basically operator facing views" | D | ACE labels it "his direction" |
| C 18:17 | "reads and executes are still tool calls" | D | ACE labels it "his ruling"; it is a statement |
| C 18:20 (a) | "you need read, write and execute" | D | |
| C 18:20 (b) | "don't assume execute means what-if analysis" | D | Corrects the ACE's reading; narrows a D |
| C 18:25 | "sensors, actuators and processors" | D | |
| C 18:26 | "expected loss function impact ... is an example" | D | |
| C 18:27 (a) | "some cross checking could be good ... something more zoomed out" | D | A tentative yes to the ACE's offer of a gds figure; nearest to I for the cross-check only |
| C 18:27 (b), 18:31, 18:34 | 2.3 defect; oracles as processors; clean-up dispositions | ACE | |
| C 18:28 | "you have some clean up ... you need to make the scope of work" | I | |
| C/Dd 18:37 | "i am worried you injected this requirement ... we expect forcasts or analysis to effect decisions" | D | A challenge that corrects ACE overreach; restores 10:27 (I) |
| C/Dd 18:38 | "considering a possible action or set of alternatives" | D | |
| Dd 18:32, 18:35, 18:41 | FA-1 fences; round 3; final check | ACE | |
| M2 17:27 | "make sure we account for these explicitly when we write the scope" | I | Four boundaries; "don't add features" |
| M2 17:30 | "keep command at arms length" | I | His ruling on the ACE's point |
| M2 17:36 | "custodian provides the facilities ... command provides directives, objectives, budgets" | D | |
| M2 18:40 | "you may have been falling out of the control theory ... perspective" | D | A warning |
| M2 18:41, 18:56, 18:58 | audit request; body-of-work scoring | I | Method requests, not design; 18:58 says "not intended to cause a change" |
| M2 18:44 | "command ... can treat the whole unit as a single actor" | D | |
| M2 19:00 | audit dispositions | ACE | |
| M2 19:05 | "first order system to obey ... very simple action situations" | A | |
| M2 19:08 | purpose; "minimum viable reusable pattern" | A | |
| M2 19:10 | success test | A | |
| Dd 19:12 | his firm's published compute-governance design; "its really the custodian side" | A | §40 (25 Dec) already placed the compute-governance design as the custodian's way of working, "expressly out of scope" |
| Dd 19:13 | "tight cuts ... the MCP server as the game engine" | A | ACE labels it "his direction"; 19:14 classes it as context |
| M2 19:14 | "watercooler talk" | A | Framing |
| Dd 19:16 | "don't cut the explicit boundaries to command and custodian" | I | |
| M2 19:17 | "prepare ... for me to review and approve" | I | |
| MIS Intent l.35 | operators "run the control loop that regulates the real world" | I | Approved mission text |
| MIS G2, G4 | the process's check reads "the estimated change in the metrics"; metrics may "only inform"; oracles drop in | I | Approved |
| MIS defaults l.172, l.176; Scope l.66 to 70; Stakeholders | command and custodian act through versioned declarations and systems; sensors and actuators mediated; identity, role authorities, hosting and log stores are the custodian's; writing oracles and goals are out | I | Approved |
| §9, §15 to §17, §28, §31 to §34, §40 | formal inputs, 25 Dec | D (formal) | Carried into the approved MIS |
| AGENTS.md | test first; check.sh --full and CI | I (standing rule) | |

Mislabels in the decisions files: C 18:08, 18:14, 18:16, 18:20, 18:25 and Dd 19:13 say "his direction", and C 18:17 says "his ruling". By the classes above, all are D, and 19:13 is A.

## 2. WP14c

"Cited" is the row the change cites. "Strongest" applies the rule I over D over A over ACE, across every source that covers the item's substance.

| # | Item | Source (time, file) | Cited | Strongest | Note |
|---|---|---|---|---|---|
| 1 | CON-7, surrogate clause | 17:46 then 17:47, C | I | I | "Fix it now" on the ACE's wording offer |
| 2 | CON-32, surprise is the ontologies' to handle | 17:54, C | D | D | 17:56 (I) approved the example (E4m) only, not the statement |
| 3 | CON-33, cooperative control; operators in the loop; forecasts inform and may gate | 18:37, C; 18:40, M2 | D | I | Core in MIS Intent l.35 and G2/G4; the held-apart clause is 10:27 (I). "Operations, not science" and "across steps" are D wording |
| 4 | CON-34, hierarchical | 18:44, M2 | D | D | Untraced at this level (README); 19:05 says it adds no machinery |
| 5 | CON-9 rewording, outside change (uncommitted) | 19:00 audit, M2 | ACE | I | Substance in MIS G3 and 10:05 (Δ-18) |
| 6 | Spec 1.3 and 1.5, Υ_D as the model's surrogate; U° split into systems, model and protocol layers; residual rows in 6.5 and 6.7 (a9476717) | 17:46 to 17:47, C; 17:53 | I | I | The three-layer split is the ACE's reading of 17:46. Hooks for an adaptive layer and "no learning in byoo" are 17:46 (D) |
| 7 | Spec 1.5 seam: containment in U° only while the world keeps to the model (4e3a6164) | 17:53 re-check, C | ACE | ACE | A consequence the ACE drew; "For his attention" item 11 |
| 8 | FR-3 and FR-7 surrogate wording (862f3aab) | 18:34, C | ACE | I | Carries 17:47's wording into the FRs, under 18:28's clean-up |
| 9 | Spec 2.3: the estimate is shown in the listing and the decision event (2cf15d8b) | 18:27 (b), C | ACE | ACE | A defect fix; item 13 |
| 10 | Spec 4.6: forecasts affect decisions (fec4e2c8) | 18:37, C | D | I | Describes existing wiring (MIS G2/G4); the split is 10:27 (I) |
| 11 | FR-28: the rule check's verdict reaches decide (6098d771) | 18:37 and 18:40 nit, C | D | I | As for #10 |
| 12 | Spec 5.2: the loop closes through the operators; byoo holds no strategy; simulator mode (uncommitted) | 18:40, M2; 19:00 R1 | D | I | MIS Intent l.35; "simulator mode" is 18:13 (D) |
| 13 | Output map, Listing and 6.5 strategies wording: the operators hold the strategies and close the loop (uncommitted) | 18:40, M2; 19:00 R1 | D | I | As for #12 |
| 14 | Spec 2.4 and FR-68: the operating picture reaches no check, d or update, and operators may act on it (uncommitted) | 18:37, C; 19:00 R2 | D | I | MIS Intent and Success; the fence itself is FND-1 (ACE, 12:28) |
| 15 | Spec 1.3, glossary, FR-7, 6.6: W is any map, 𝒲 the model's assumption; "measured of the surrogate losses" (uncommitted) | 17:47, C; 19:00 R4 | I | I | |
| 16 | DEP-4, 7, 9 and 10 citations completed; the tiers' n/a wording (uncommitted) | 19:00, M2 | ACE | ACE | Records hygiene |
| 17 | README case rows 18:37 to 18:44; CON-33 traces; CON-34 untraced reason; a test rename (uncommitted) | 19:00, M2 | ACE | ACE | Records |
| A-1 | gds-core as a test-time dependency; SysML and tradespace as tooling | M2 10:18; C 10:33, 10:34 | I | I | |
| A-2 | stage-named grants | C 10:21 (OD1) | I | I | |
| A-3 | optional role coupling; role none | C 10:23 (OD2) | I | I | |
| A-4 | only domain and process required; only the ill-formed is refused | C 10:43; M2 12:09 | I | I | 10:43 adopted by the 10:48 approval |
| A-5 | admissibility reads positions and, under C-K4, y | C 10:23 (OD3); M2 12:29 | I | I | |
| A-6 | measurement as an action; estimate held apart | C 10:26, 10:27 | I | I | |
| A-7 | logging under the verbose mode or a rule | M2 09:52; C 10:47, 10:48 | I | I | |
| A-8 | the domain declares outside change | M2 10:05 (Δ-18) | I | I | Adopted by the 10:48 approval |
| A-9 | logging and role policies may be null (widens A-4) | 10:43, C; drafted by the 19:00 audit | I | I | The ACE drafted it; its substance is in 10:43's words ("leaving out logging rules") |
| A-10 | command: mandate in, rolled-up outcomes out | M2 17:27, 17:30 (I); 18:44 (D); 19:00 audit | I | I | 17:27 was given for the logical scope, not as a mission edit; the ACE chose to amend MIS |
| A-11 | primer's operator row | 18:37 (D), §28; 19:00 audit | D | I | Aligns the primer with MIS Success l.59, R-4 and G5 |
| A-12 | catalogue metrics as losses | §15, §17; MIS l.19 | I | I | |
| A-13 | "machines verify, humans validate" made a class's choice | 18:37 (D), 10:43; 19:00 audit | ACE | ACE | An inference about the compute-governance design's principles (§40; 19:12 context) |

**Counts (strongest):** I 23, D 2, A 0, ACE 5 (30 items). By cited row: I 16, D 8, ACE 6.

**WP14c, resting only on A or ACE** (to mark as proposals he keeps or strikes):
- **A-13**: the one substantive ACE-only proposal.
- **#7** (1.5 seam) and **#9** (2.3 defect): consequences and fixes, already listed under "For his attention" (11, 13).
- **#16, #17**: records hygiene, with no design content.

**WP14c, resting only on D** (mark "from your conversation; keep or strike"):
- **CON-32** (17:54). 17:56's "Add it now" covers only the E4m example.
- **CON-34** (18:44).
- **CON-33**, #10 to #14 cite D rows (18:37, 18:40), but approved MIS text backs their substance. The ACE should cite MIS Intent and G2/G4, and 10:27, beside the D rows.

## 3. WP14d (`WP14d-scope-of-work.md`)

| Item | Source (time, file) | Strongest | Note |
|---|---|---|---|
| Precondition: clean-up alongside | 18:28, C | I | |
| Purpose 1: MCP server "as a game engine" turning the system into a potential game | 19:13, Dd | I (wording A) | The potential game is 10:17 (I) and the logical structure MIS D-2 (I); "game engine" is 19:13 (A) |
| Purpose 2: obeys policies, easy to put in effect and measure, simple action situations | 19:05, M2 | A | "Simple action situations" rests on A alone; "obeys" restates MIS G2 |
| Purpose 3: out of the box, slots, a crew's SOP, flight simulator | 18:13, 18:14, C | I | The board is 18:13 (a); the simulator image is D |
| Purpose 4: operators as controllers, analysis as feedback, world as plant | 18:40, M2 | I | MIS Intent l.35 |
| G1 Pre-soldered board; slots: policies, sensors, actuators, processors; custodian fittings | 18:08 (D), 18:13 (a) (I), 18:14, 18:25 (D) | I | Sensors and actuators: MIS l.33, l.66, §31 and §32. Identity and storage as the custodian's: MIS l.52, l.68. "It hosts the processors": ACE (18:31) |
| G2 Four boundaries as interface contracts | 17:27 (I), 17:30 (I), 17:36 (D), 19:16 (I) | I | |
| G3 Crew stations: seats, knobs, instruments, procedures, executes, considering; what-if as the example | 18:13 (b) to 18:38, C | D | Partial anchor: MIS G6 and R-4 (a view of the operator's own work) |
| G4 Simulator and flight; all tests in simulator mode | 17:46, 18:13 (b), C | D | |
| G5 Middle-altitude stage view with a gds cross-check | 18:27 (a), C | D | The cross-check had his tentative yes |
| G6 Requirements and vocabulary | MIS D-2; C 10:31 | I | |
| G7 The case | ACE | ACE | Method; carried over from WP14c's R-14 |
| FA-1 lead: amends the functional level; WP14c's files untouched | 18:16 to 18:38, C | D | "Files untouched" is ACE, against 18:28 (I); M2 19:00 already flags the tension |
| FA-1.1 Rel_a; every read is a read action; panel as a union | 18:16, 18:17, C | D | The default derivation, "every read" and the union are ACE |
| FA-1.2 Write, read, execute; read as Λ's query (G-11); considering | 18:17, 18:20 (a, b), 18:38, C | D | Read as Λ, the long-running job and "checked like any action" are ACE |
| FA-1.3 One processor pattern; metric blocks as its components; the expected-loss example | 18:25, 18:26, C | D | "Metric blocks as components" is ACE (audit R3) |
| I-1 Forecasts affect decisions; values held apart; only a_y writes y | 10:27, C (I); 18:37 (D) | I | MIS G2/G4. W-55 is ACE |
| I-2 A read, and by default an execute, writes nothing | ACE reading of 18:17 to 18:25 | ACE | His words do not say "writes nothing". 10:26 calls the measurement an action that writes the shared state. Defaults list it for his ruling |
| I-3 Reply only on a permit, filtered to its proposal | Dd 18:32, 18:35 | ACE | |
| I-4 CL-5's listing is ψ_n's | Dd 18:32 | ACE | |
| I-5 The operators' loop is the system's; spec/logical runs listing evaluation | 18:40, M2; Dd 18:41 | I | MIS Intent l.35; the mechanism is ACE |
| Additions: wires W-54, W-55, CL-5 | Dd 18:32 to 18:41 | ACE | They follow FA-1 |
| Additions: types Processed, Listing, widened types | ACE | ACE | |
| Additions: declarations Rel_a, action kind, execute hooks | 18:16, 18:20, 18:25, C | D | |
| Additions: FR-28, FR-48, FR-68 amendments | ACE | ACE | |
| Additions: sections list | ACE | ACE | |
| NG Physical design | MIS phase plan; M2 10:13 | I | |
| NG Learning, adaptation, optimisation engine | 17:46, C | D | |
| NG Command's and custodian's internals, assumed capable | 19:16 (I); 19:05, 19:13 (A) | I | Also MIS Scope (out column) and §40 |
| NG No block beyond FA-1; WP14c's files and MIS unedited | ACE; AGENTS.md (MIS edits are his) | ACE | "WP14c untouched" pulls against 18:28 |
| D-1 board.md | 18:13 (a), C | I | |
| D-2 boundaries.md | 17:27, 17:30, 19:16 (I); MIS l.172 | I | Clauses: budgets and limits 17:36 (D); custodian's "policies as versioned executable code" 19:12 (A only); hosted processors ACE (18:31); the 7.3 rows ACE |
| D-3 crew-stations.md | 18:13 (b), 18:16, C | D | |
| D-4 spec/logical units | 18:13 (a) (I); FA-1 (D); 18:27 (D) | I | Clauses: sensor faulted alone, and drifting or departing by default, are ACE (from 17:46 and 17:54, D); crew in the loop is ACE (18:41) |
| D-5 tests/logical | AGENTS.md (test first) | I | |
| D-6 figures: stage, loop, gds-viz, seat views | 18:27, 18:40, 18:13, 18:16 | D | The 18:44 unit-level figure (an ACE addition) was struck on 19:13 (A); 19:16 did not restore it |
| D-7 requirements and glossary YAML | 10:31, C; AGENTS.md | I | |
| D-8 README case | ACE | ACE | |
| D-9 WP14d-review.md, with proposed revisions (free reads, the loss-only oracle contract) | ACE (work-acceptance) | ACE | |
| D-10 FA-1.md | ACE (18:16 outcome) | ACE | |
| R-1 Classify each block | 18:13 (a) | I | |
| R-2 Reduced examples behave as before | 18:13 (a) | I | The test form is ACE |
| R-3 Only slots filled; sensing by declarations | 18:13 (a) (I); 17:54 (D) | I | |
| R-4 No invention | ACE (level-by-level practice) | ACE | |
| R-5 Each bound item in exactly one boundary; command and custodian limits | 17:27, 17:30, 19:16; MIS l.172 | I | |
| R-6 Open items settled or listed | ACE | ACE | |
| R-7 Seat views generated; Rel_a override | 18:13 (b), 18:16 | D | The override is ACE |
| R-8 I-1 to I-5; reads return rows; refused like any action; recorded when named or verbose | 18:17 (D); I-1 (I) | D | Mostly ACE invariants |
| R-9 Expected-loss execute; at least two simulator runs | 18:20, 18:26, 18:38 | D | "At least two" and the later execute are ACE |
| R-10 Rebinding; simulator marks | 18:13 (b) | D | |
| R-11 Generated loop and stage views; stage rules | 18:27 (a) | D | Specifics are ACE defaults |
| R-12 gds-viz figure regenerates | 18:27 (a) | D | Δ-6 (I) covers GDS checks, not this figure |
| R-13 Trace; terms in D-7 or D-10 | 10:31 (I) | I | |
| R-14 Case maps 17:27 to 19:16 | ACE | ACE | |
| R-15 check --full and CI | AGENTS.md | I | |
| R-16 Crew in the loop: re-entry, drifting world, conflicting losses | 18:40 (D); Dd 18:41, M2 19:00 R7 | D | Specifics are ACE; re-entry has §9 and conflicting losses §15 |
| Definition of good: the crewed simulator; a new SOP only fills slots | 18:13 (b), 18:14 | D | Echoes 19:10 (A) |
| Default 1: paths; gds-viz at test time | ACE (10:35 for uv) | ACE | |
| Default 2: derived Rel_a, W-55, names; the board attaches context | ACE | ACE | |
| Default 3: request as the operator port; execute writes nothing | ACE | ACE | Explicitly for his ruling |
| Default 4: shared emulated fittings; "flight" as a second emulated source | ACE | ACE | |
| Default 5: open items to WP15 to WP17; breakdown row | ACE | ACE | |

**Counts (strongest):** I 22, D 19, A 1, ACE 20 (62 items).

**WP14d, resting only on A or ACE** (to mark as proposals):
- **A only:** Purpose 2, "starts from simple action situations" (19:05).
- **ACE only:** G7; I-2 (execute writes nothing); I-3; I-4; the additions' wires, types, FR amendments and sections list, which fall with FA-1; NG "WP14c untouched", in tension with 18:28; D-8, D-9 and its proposed record revisions, D-10; R-4, R-6, R-14; Defaults 1 to 5.
- **A or ACE clauses inside items otherwise backed:**
  - Purpose 1's "game engine" (19:13, A).
  - D-2: the custodian's "policies as versioned executable code" (19:12, A); "hosts the processors" (ACE, 18:31).
  - NG3's citations of 19:05 and 19:13 (A; 19:16 suffices).
  - D-4's sensor-fault and drift defaults (ACE).
  - The dropped 18:44 unit figure, struck on A.

**WP14d, resting only on D** (mark "from your conversation; keep or strike"):
- G3, G4, G5.
- FA-1 (the lead and items 1 to 3) and the additions' declarations.
- NG learning.
- D-3, D-6.
- R-7 to R-12 and R-16.
- The definition of good.

FA-1 as a whole rests on D (18:16 to 18:38). The only I in reach is 18:28's "clean up ... based on this conversation", which covers gaps, not new capability, as M2 19:00 already notes.
