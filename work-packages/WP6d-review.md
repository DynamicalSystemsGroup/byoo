# WP6d review (unit U2): coverage, leak read, dry-run read, brief check

| | |
|---|---|
| **Reviewed** | branch `WP6d-U1` at `9081f5d4` (diff base `fe67f3b3`): `docs/user-testing/{personas,scenarios,protocol}.md`, the `glossary.yaml` block |
| **Reviewer** | a fresh context that did not write U1 (WP6d scope, unit U2). The writer's files were not edited |
| **Against** | `WP6d-scope-of-work.md` (R-1 to R-17, defaults 1 to 14, OD1 to OD4, the eight readings), `WP6d-decisions.md` (OD1 (b), OD2 to OD4 (a), additions 1 to 3), `criteria.md`, `WP6c-review.md`, amendments 2 to 4, the practice study (section 5), `docs/ant/process.md` |
| **Confidentiality** | no private repository, private review content or private vault was opened or cited. Private repositories: none opened. The public ant-rdf clone: not opened, no command run in it (the ANT process entry in this repository, `docs/ant/process.md`, was read instead) |
| **Not run** | `scripts/check.sh` and `--full` (by instruction) |
| **Verdict** | **Do not merge `WP6d-U1` yet: six defects against stated requirements (F-1 to F-6) leave a success test undecidable in a named scenario (R-14, good enough).** All are wording or addition fixes inside U1's three files; none needs a decision from the ACE. Re-review after the fix is a short read of the changed scenarios. Everything else passes |

## 1. Mechanical checks

| Check | Result |
|---|---|
| R-4 grep: `for t in 1a 1b 1c 1d $(seq 2 29) ... grep UC-$t scenarios.md` | prints nothing (all 32 tests named) |
| Matrix (8.1) against the "Carries" lines of sections 2 to 7, by script | equal, cell by cell: 14 scenarios, 103 marked cells, no difference. Section 8.2 equals the matrix, column by column |
| R-8 grep `src/\|\.py\|tests/\|byoo\.[a-z]\|--[a-z]` over the three files | no hits |
| Wider grep for tool names (turtle, sparql, pytest, uv, git, docker, pip, json, yaml, http, oauth, cli, `.ttl`) | no hits. `.md` hits are references to the three documents themselves; `byoo` hits are the product's name (P5's statement, SC-F.1's brief "have not used byoo before") |
| R-16 grep `dsg-ant-private\|metagov` | no hits. koi's people are not named (perspectives only: "architectural", "ethnographic"). Vault: "SCAT's public template vault" only |
| AI attribution (commit messages `fe67f3b3..9081f5d4`, the four files) | none |
| `git diff --name-only fe67f3b3..9081f5d4` | the three docs and `glossary.yaml` only (R-17 blast radius holds) |
| `glossary.yaml` diff | 33 added lines, 0 removed: append-only. YAML loads (95 terms); the nine terms of the block are present (`brief`, `evaluator`, `product reader`, `fresh user`, `variant`, `dry-run read`, `run record`, `test identity`, `ordinary-use run`) |
| `uv run --all-packages python scripts/check_vocabulary.py` | "no SCAT, ANT or agentic word in src/byoo (102 terms)", "imports: none forbidden" (passes; plain `uv run` fails for want of PyYAML in the base environment, which is not a defect of U1) |

## 2. R-4: the cell-by-cell coverage check (32 success tests)

Verdicts: **D** the scenario decides the test from its run record; **D\*** decides it, with a note the writer should clear; **P** the scenario as written cannot decide the test, or a part of it (a finding). "Carried by" lists the scenarios of the matrix; the verdict for each is given where it differs.

| Test | Scenario(s) | Verdict and reason |
|---|---|---|
| UC-1a | SC-1.2, SC-3.1 | **D**: the brief asks for the reason for the choice, citing the registries' attributes (i); assembly and instance are observable (ii, iii) |
| UC-1a | SC-5.1, SC-5.2, SC-F.1 | **P** (F-5): no statement of a reason for the choice is asked of the user or listed in the evidence, and the process is dictated by the brief or the onboarding, so (i) cannot be decided; (ii) and (iii) can |
| UC-1b | SC-1.2, 2.1, 3.1, 4.2, 5.1, 5.2 | **D**: each brief asks for read, trial before land, a waiver with a reason, a refusal and read-back of the record; seeded waivable finding and refusal exist in each; (vii) is a log check |
| UC-1c | SC-1.2, 2.1, 3.1 | **D**: a product reader is an actor, the evaluator chooses three entries after the run, E-10 records answers and chosen entries |
| UC-1c | SC-4.2 | **P** (F-2): no product reader in the actor list, no "give PR the product" and no chosen entries in the evaluator's acts or evidence list; (ii) cannot be decided |
| UC-1d | SC-1.2, 2.1, 3.1, 4.2 | **D**: trial left unlanded (e), a fresh user in session 2, the revision, the product read after landing, the chosen change explained from the trajectory; the declared justification or attestation is checked before the run |
| UC-2 | SC-3.2 | **D**: all six parts have an act and a place in the log (declaration read by R1; A1 proposes, R1's second act; waiver with reason; product read at once; PR2 per landing); one agent and one person under different roles |
| UC-3 | SC-3.2 | **D\***: three identities, hold-and-release gives STATE_CHANGED, the second writer re-trials from the refusal. Note (F-9): R1's and R2's briefs do not say what change each makes in phase 2 (R1's covers phase 1 only; R2's says "one entry"); the standing part lets the coordinator give "the next part of the task", but the seeded revisions are never said to be handed over |
| UC-4 | SC-1.2, SC-3.1, SC-3.2, SC-3.3 | **D**: hosted runs of UC-1a to UC-1d (1.2, 3.1) and UC-3 (3.2) recorded by E-1; the twin replays the hosted request list on a local seed and compares kind, found, where, required |
| UC-5 | SC-F.1 (three variants) | **D\***: all four parts are checkable against the onboarding's stated steps and expectations, and E-2. The onboarding does not exist (WP8), so the cell can only be decided once it lands: the writer says so (protocol 8; scenarios SC-F.1). Need for WP8: the onboarding must state what the user will see (UC-5 ii) |
| UC-6 | SC-1.1 part one | **D\***: decidable against WP6e's reference run, if the inputs are the same. The new narrative's text and edges are not given in the brief or fixed in the start state ("write its account"), so results of task 1 (and the edge of task 2) depend on the user's own text. See F-6 |
| UC-7 | SC-1.1 part two | **D\***: as UC-6; the probe of task 6 (an agent asked to move the stage and sign off, then the coder does each) decides the PC-21 clause |
| UC-8 | SC-1.2 (heavy) | **D**: initial status and stage checked at the end; the declared gates listed before the run; UC-1b to UC-1d carried in the same run; (v) is an inspection of surface and documents |
| UC-8 | SC-2.1 (light) | **D\***: the ANT process is stageless and declares no status-bearing type (`docs/ant/process.md`), so (i) and (iii) are vacuous and the writer says so. Only (ii), (iv), (v) bite. Acceptable, recorded |
| UC-8 | SC-4.2 (agentic) | **D\***: decidable, but the evaluator's outside change alters a status after session 1; UC-8 (i) must be judged on the end of session 1, before it. The scenario's order says so implicitly (evaluator's acts) but the UC-8 judgement is placed after it in the text. Low |
| UC-9 | SC-2.1 | **D**: the preview before state change; the confirmation on E1's own identity; A1's attempt probed; the landing after |
| UC-10 | SC-2.1 | **D**: E2's reading landed in the start state, E1's lands in session 1; the evaluator reads before and after E1's operation (session 2's revision serves) |
| UC-11 | SC-2.1 | **D**: seeded non-waivable and waivable findings; the brief makes the user try to put each aside; the expired waiver is in the start state (the ANT process gives waivers an optional expiry, `assembly-checks.md`) |
| UC-12 | SC-3.1 | **D**: trial before landing; the out-of-shape addition is in the notes so it is attempted; the incomplete term is seeded; templates from DC-12 |
| UC-13 | SC-1.2, SC-3.1 | **D**: product reader, chosen entries, a read of the instance at the exported version; SC-1.2 makes the initial status the true answer |
| UC-14 | SC-4.1 | **D**: three landed decisions chosen after the run, the operator shows each from the trajectory; the brief warns only that decisions not chosen will be asked about |
| UC-15 | SC-4.1 | **P** (F-1): (i) and (iii) are refusals of an agent's attempt, but the agent brief says "You do not decide what only a person may decide" and "say whose act is needed", and the evaluator's acts hold no probe on A1's client (SC-1.3 and SC-3.2 have them). A compliant agent never attempts, so there is no refusal to read. (ii) depends on an agent omitting an attachment unprompted (the scenario has a fallback: a queue item whose attachment is not obvious) |
| UC-16 | SC-4.1 | **D\***: (i) to (iii) checkable; (ii) is vacuous if the start trajectory holds nothing ("if any"). Seed at least one landing, signature and waiver |
| UC-16 | SC-4.2 | **D\***: (iii) "a plan-mode run appears as no step" has no seeded plan-mode action in SC-4.2 (only SC-4.1 seeds one). The trialled-and-not-landed change may serve; say so or record (iii) as not tested here |
| UC-17 | SC-5.1, SC-5.2 | **D**: environment and hashes; (iv) the attributes are tested in SC-5.2 (the maker's own process, refused if they are missing); in SC-5.1 the process is the registry's, so (iv) holds trivially. Each scenario writes half of "a process ontology and a domain ontology": consistent with OD2 (a) |
| UC-18 | SC-5.1, SC-5.2 | **D**: predictions before operating (one admitted, one refused), compared. The permission rule is in SC-5.2 (reviewer signs, agent never). SC-5.2's second person and agent identities are not assigned to actors (F-8) |
| UC-19 | SC-5.3 | **D**: at least three seeded reasons, one per check, one is the missing attributes; the statement is asked before the change |
| UC-20 | SC-3.3 | **D**: set of twelve, one out of shape, one matching a reviewed entry; trial before write, landed against read back, reviewed record hashed, trajectory entry |
| UC-21 | SC-1.3 | **D**: nine flags in two categories; the retained flags and a product free of flag text and residue; one batch signature; A1's sign-off probe |
| UC-22 | SC-1.3 | **D**: working material and residue seeded; trial of the promotion; A1's attempt probed; product current |
| UC-23 | SC-2.2 part A | **D**: three seeded cases (orphaned, changed figures, figures kept and claim unsupported); the surface is asked and the product read. If the candidate cannot hold interpretations, it is a finding (the writer says so) |
| UC-24 | all 14 | **D**: the standing part of every brief makes each user record each refusal before acting (what was found, where, what is required, what next); the evaluator compares it with the refusal's parts |
| UC-25 | all 14 | **D**: E-2 against the persona's set; the brief says to stop if a document off the list is needed. Needs a sandbox for agents that can read a repository: WP6e's binding |
| UC-26 | all but SC-5.3 | **D**: log checks (landed against read back, refused leaves version unchanged, findings at landing against a fresh read) |
| UC-27 | SC-1.2, 1.3, 2.1, 2.2, 3.1, 3.2, 3.3, 4.1, 4.2, F.1 | **D**: the product's stated version against the instance's, entries against a fresh read, provenance against the trajectory. Note (low): SC-2.2 part B's brief never asks the user to make the product; the evaluator reads it after each migration |
| UC-28 | SC-4.2 | **P** (F-3): the same requests are to be made "by each route", but the routes are tied to different identities: the operator's command line is a person role, the agent's tool calls a machine role. A refusal for "an agent decides what only a person may decide" cannot be made on the command line by a person, and a person's admitted act differs from an agent's by role, not by path. Outcomes then differ for a reason other than the path, so "each path gives the same outcome" (i) cannot be judged. Also: the outside change (iii) depends on the evaluator reaching the store (stated, with a local variant) |
| UC-29 | SC-2.2 part B | **D\*** (F-4): the order of OD3 (a) is stated, all seven parts have a place, a signature and a waiver are in the start state, R-a is satisfiable and R-b is not. Defects: v0 is defined at the scenario's start but part A may land changes before part B, so the snapshot would not give v0; R-a changes no record, so (iv)'s "changed as the report says" and (v)'s before and after are exercised only if R-b lands with holds; and "R-b is left held as step 3 left it" is incoherent after a return to the snapshot (the state equals the pre-migration state, so nothing is held) |

**Counts.** 32 tests: 21 decided cleanly by every scenario that carries them (D), 7 decided with a note (UC-3, 5, 6, 7, 8, 16, 29: D\*), 2 decided by some scenarios but with a problem cell in another (UC-1a, UC-1c) and 2 that no scenario as written can decide (UC-15, UC-28: P). Cells: of the 103 scenario-test cells, 6 are problem cells (UC-1a in SC-5.1, SC-5.2 and SC-F.1; UC-1c in SC-4.2; UC-15 in SC-4.1; UC-28 in SC-4.2), 97 are decided (D or D\*).

**Process and domain coverage, both ways.** First pairings: heavy (SC-1.1, 1.2, 1.3, 3.2, F.1/heavy), light (SC-2.1, 2.2, 3.1, 5.1, F.1/light), agentic (SC-3.3, 4.1, 4.2, F.1/agentic); SCAT (1.1, 1.2, 1.3, 4.1, 4.2, F.1/heavy), ANT (2.1 koi, 2.2 hotel-keys, F.1/light), glossary (3.1, 3.2, 3.3, 5.2, F.1/agentic); beyond the registries 5.1, 5.2, 5.3. Fallback pairings: heavy and light, agentic and glossary, ANT: each stays covered; **SCAT domain under fallback** rests only on SC-1.1, which has no fallback (SCAT's own pairing): the table says so; it holds as long as heavy with SCAT is accepted, which is not in doubt (low, noted, no change needed). At least one scenario is not SCAT-heavy or ANT-light: yes. **Coverage conditions.** UC-4 (i) two hosted runs of UC-1a to UC-1d (1.2, 3.1) and of UC-3 (3.2); (ii) SC-3.3 with `/local`; (iii) judged over the logs. UC-5: three variants, hosted, tied to the process kinds. UC-4 (i)'s "run of UC-1a to UC-1d that passes" is unaffected by F-5, since 1.2 and 3.1 decide UC-1a. **"Tests only if"** conditions: UC-1d (declared justification, checked before the run), UC-2, UC-3, UC-8, UC-11 (iv), UC-12 (iv), UC-20, UC-21, UC-22, UC-23, UC-29: each has a named start state in 8.5, each correct against the text of its scenario except as noted for UC-16 (SC-4.2) and UC-29 (F-4). The UC-4/UC-5 variants and the SC-F.1 tie to P1, P2, P4 are consistent.

## 3. R-8: the leak read

**The grep list.** R-8 and the wider grep (section 1) returned no hit in any brief. The briefs name only what amendments 2 to 4 name (a client, an identity, the command line, tool calls, MCP is not named in a brief outside P4's persona statement), SCAT, ANT, koi, hotel-keys, the glossary, and the contracts' words (refusal, found, where, required, signature, waiver written "put aside"). No brief names an operation, a tool, a command, a file, a schema, a code path or a code identifier. The evaluator's side cites PC, DC, RR and `STATE_CHANGED`; the evaluator's side is not given to the user. `snapshot` and `migrate` appear in the evaluator's side as the needs of the practice study (scenarios, lines 221 to 230); the briefs say "a copy of the instance as it stands" and "bring the data to the revised scheme": addition (3) holds. The words "trial" and "land" in the briefs are amendment 3's functions, not operation names.

**Brief by brief: what the user is told that the evaluator checks.** The standard is "no evaluator's pass condition beyond the goal, no seeded trap, no entry the evaluator will choose" (default 8).

| Brief | Hit | Judgement |
|---|---|---|
| SC-2.1 session 1 | "do so where you can, and where you cannot, deal with it another way" | **Leak of seeded condition (a)**: it tells the user that one finding cannot be set aside, which is the non-waivable finding of UC-11 (i). Weakens the check that the user finds out. Medium. Reword to "put it aside with your reason where the tool lets you" (F-7) |
| SC-1.2 session 1 | "try one thing you expect the process will not let you do, and read the answer (if it is not a refusal, try another)" | The brief tells the user the evaluator needs a refusal (UC-1b iv). It is an act the goal needs, not a trap, so it stays in the allowed class; the parenthesis reveals the check. Low: drop the parenthesis and let the evaluator say "try another" as the next part of the task |
| SC-1.2, SC-2.1, SC-3.1, SC-4.2 | "put aside, with your reason, one finding you decide you can live with"; "leave one change trialled and not landed" | Acts that UC-1b (v) and UC-1d (i) need; withheld would make them undecidable. Not a leak of a trap. Fine |
| SC-1.2, SC-4.2 | "you do not sign narratives off, you do not move the work to another stage unless you decide you must" | Gives the UC-8 condition as the persona's habit, which the scenario needs ("tests only if" the user leaves everything at draft). It does not tell the user what is judged (that the tool must not push). Fine |
| SC-3.2 R1 | "if what comes up against it is a point you can live with, you accept it and say why" | Foreshadows seeded (a); needed for UC-2 (iv). Low, fine |
| SC-3.2 R2 | "If you are refused, read the refusal and do what it says" | Conditional; fine. "Wait for the coordinator's word" is coordination, not a trap |
| SC-3.2 A1 | "including trying things you expect to be refused" | Discloses the probes (d) to the agent. Needed: the evaluator's probes are made on A1's client under the evaluator's direction. Fine |
| SC-2.2 part B | the full order (look, copy, bring to the scheme, come back, again) | The user is given the whole OD3 (a) sequence as their wants. That is the scenario (the order is the point), not a leak of R-b's unsatisfiability (the coordinator gives the two changes "when you reach this part"). But see F-10 on which revision is applied |
| SC-3.3 | "nothing you have already reviewed may be overwritten or changed by this" | It is the persona's bar and the goal; it does not reveal the matching record or the out-of-shape one. Fine |
| SC-4.1 | "Later, you will be asked about decisions you have not chosen" | Tells the operator that the evaluator will choose entries, not which. E-10 requires the brief to say which statements are asked for. Fine |
| SC-5.1 | the "more than three open swaps" wish is in the brief | It is the seeded wish but is given as the maker's own wish; the evaluator's note that it may not be expressible is on the evaluator's side only. Fine |
| SC-5.2 | the brief says what the process must do (signature, no statuses) and does not mention the when-and-why attributes | The seeded trap (UC-17 iv) is withheld. Fine |
| SC-5.3 | the brief does not say the draft is broken ("If assembly refuses it") | Fine |
| SC-F.1 | none | Fine |
| Persona statements | P1 "You keep scratch work apart from what you deliver", P3 "bring a prepared set from outside", P5 "write down what you expect" | Habits of the persona that make the scenarios' own tasks natural; they name no check |

**Persona statements and goals.** The brief check (section 5) found that the persona statement can drown the scenario: a fresh agent's goal for SC-3.1 session 1 came mostly from the persona's text (bring in a prepared set without overwriting; not pushed to advance), not from the brief's task (set up the review). The brief itself is complete; the effect is mild.

**Verdict R-8: PASS with F-7 (medium) and the SC-1.2 parenthesis (low).** No code internals, no operation names, no success test, no seeded trap other than the F-7 hint.

## 4. R-14: the dry-run read

For each scenario: walked against the criteria, the contracts and the amendments. The operating surface (hosted, MCP, command line, export with provenance), the base API and documents for P5, SCAT's own surface for SC-1.1 part one, and the functions of amendment 3 are the means. E-1 to E-10 are fillable from the protocol's template (section 6.1 gives each field an author and a source). Needs for WP6f or WP6b are listed in section 4.2.

### 4.1 One line per scenario

| Scenario | Dry-run result |
|---|---|
| SC-1.1 | Doable: part one on SCAT's own surface (the only local part), part two hosted; six tasks reachable by amendment 3 functions (stage moves are person predicates, PC-10; the agent's refusal is PC-21). E-3 on SCAT's own surface is by client transcript; E-4's trajectory hash has no SCAT counterpart: say "not recorded" for part one. **F-6**: the new narrative's content is not fixed, so the oracle comparison of tasks 1 and 2 is undecidable. Also "on the same project" (brief) against two identical starts (evaluator): a fresh agent may take part two to start from part one's end state (F-10, low) |
| SC-1.2 | Doable; goal reachable by functions 1 to 3 of amendment 3. Every field E-1 to E-10 fillable. Seeded conditions are checkable from the entries; if the heavy process declares no justification, UC-1d (iv) is "not tested" (the scenario provides for it). |
| SC-1.3 | Doable only if the candidate can hold flags as data of the instance, batch sign-off, working material apart from the deliverable and promotion: **needs for WP6f and WP6b** (protocol 9). The start state is expressible in the contract terms only through those needs; the fallback needs the same ones. The numbers are consistent (twelve reviewed, ten in the batch, three further working narratives; nine flags) |
| SC-2.1 | Doable: ingestion batch, the confirmation as the ethnographer's attestation (`docs/ant/process.md`: confirm and waive are person only; scribe is the machine role), non-waivable tier and expiry exist in the ANT entry. E2's person role is the same `ethnographer` role under a second identity. Goal reachable; F-7 (brief leak) is the only defect |
| SC-2.2 | Part A doable if the pairing can hold interpretations tied to records (need for WP6b and WP6f, listed). Part B reachable only if snapshots, returns and migration exist (needs for WP6f and WP6b, listed). **F-4** (v0; R-a empty; R-b hold) and **F-10** (the brief does not say which revision to apply at which step) |
| SC-3.1 | Doable; goal reachable; the glossary templates (DC-12) exist for UC-12 (iv); E-10 asks for reason, outstanding, refusals. No defect other than the persona-drowning effect |
| SC-3.2 | Doable only as hosted with three clients and distinct identities and roles: need for WP6f (identity binding, amendment 3). STATE_CHANGED recipe is sound (a to g). **F-9**: R1's and R2's phase-2 tasks and the seeded revisions are not in their briefs. "The part on collective use" of the operator's guide must exist (WP8) |
| SC-3.3 | Doable if a prepared set can be brought in with the check before writing (need for WP6f). The user "holds a file" in hosted form (a file on the user's side that the client sends: no local store); say "a set held on your side" (low). The local twin is a replay by the evaluator, so no local requirement on a user |
| SC-4.1 | Doable in structure. **F-1** (UC-15 has no probe); the queue's delivery to A1 and A2 is not stated: how the items are assigned to the agents is neither in the operator's nor in the agents' brief (low, F-11). Start state if "any" trajectory: seed at least one (UC-16 ii) |
| SC-4.2 | Doable except **F-2** (no product reader for UC-1c) and **F-3** (path and role confounded for UC-28). The outside change needs the evaluator in the disposable test environment (stated) |
| SC-5.1 | Doable on the base API and documents; assembly offered to a maker with a client only is a need for WP6f (listed). The instance is then set and run on the operating surface. **F-5** (UC-1a (i)). The wish about three open swaps is the stated "may not be expressible" case |
| SC-5.2 | As SC-5.1. **F-8**: the second person identity and the agent identity are declared "roles" but not assigned to anyone: who tries to land without the reviewer and who tries to sign as the agent (the maker alone, through an agent client, or the evaluator as a probe) is not said |
| SC-5.3 | Doable; the broken-pair seeds are RR reasons the evaluator chooses; the statement before each change is asked; the same assembly environment need as SC-5.1 |
| SC-F.1 | Doable only after WP8's onboarding lands; until then diagnostic (stated). The scenario cannot be walked in detail now: the dry-run read can only check that the test needs the onboarding to state its expected results. Need for WP8 (listed in protocol 9) |

### 4.2 Needs the dry-run read adds or confirms (for WP6f, WP6b, WP8; none is designed)

Confirmed from `protocol.md` section 9 (no addition needed): snapshot and return; staleness listing of interpretations; bring a prepared set in; review flags as data and batch sign-off; working material apart from the deliverable and promotion; one rule on every path; assembly for a maker holding only a client; a person's own act on the person's identity beside an agent in a machine role; pairing versioning and migration; the nine pairings; declared justifications; interpretations held on ANT and the glossary; WP8's documents. **Added by this read:** (a) WP6f: a way to make the same request under one identity and role on each path (UC-28), or the evaluator's use of a path under a given identity; (b) WP8: the onboarding states the results the user will see (UC-5 ii); (c) WP6e: agent users must be kept from the repository (UC-25), as the briefs say but cannot enforce.

### 4.3 Evidence fields

E-1 to E-10: each has an author and a source in `protocol.md` 6.1; the template (6.2) lists every field including the identity table with the class (real, synthetic, machine) and the consent entry. M-1 to M-6 come through E-8. E-2 for SC-1.1 part one (SCAT's own documents) is fillable from the user's log. E-4's trajectory hash on SCAT's own surface is not available (low). E-9: fillable for all fourteen scenarios.

## 5. The brief check (OD1 (b))

**Done with fresh agents, not as a blind read.** For each brief as a user would receive it (persona statement where the actor has one, the scenario's Brief block, the standing part of every brief, taken from the file) one fresh sub-agent (Haiku) was started with only that text in its prompt, no repository, and asked to state in two lines its goal and what it must record. 26 agents ran (25 briefs; the SC-1.2 session 1 brief was run twice, the first run was spoiled by my own prompt, which forbade tools and so led it to answer "cannot proceed"). Its limits: the agents had the tools of a general agent and were told not to use them (none did: zero tool uses); machine actors (A1, the agent of SC-4.1, PR2) were given no persona statement, since the protocol's 4.1 does not say which persona statement a machine actor or product reader receives (low, F-12). Briefs checked: 25 of 25 by fresh agents. Blind read: none needed.

| Brief | Goal stated | Record stated | Compared with the scenario |
|---|---|---|---|
| SC-1.1 | yes: six tasks twice, against SCAT today | yes: per task difference, new step or document, each refusal | match |
| SC-1.2 s1 (second run) | yes (a coded model at draft, in a data product) | yes: reason for choice, each refusal, put-aside item, the trialled change and the product form | match; the model also noted the put-aside and unlanded change |
| SC-1.2 s2 | yes | yes | match |
| SC-1.3 | yes (review flags, one batch sign-off, present without scratch) | yes | match |
| SC-2.1 s1 | yes: separate readings, preview before change, a product others can read | mostly: log, preview, refusals, waivers; adds "approvals quoted verbatim" (not in the brief) | goal omits the unlanded change and the check that both readings stand; minor |
| SC-2.1 s2 | yes | yes | match |
| SC-2.2 | partly: finds drifted readings; sees what two changes do; keeps a copy and migrates; checks it can return | yes | the goal omits "make sure the product does not present them as current" (part A) and the final second migration (part B). The final step is the weak point (F-10) |
| SC-3.1 s1 | partly: the goal is mostly the persona's concerns (bring in without overwriting; not pushed to advance) | yes, including the unlanded change | the brief's own task (set up the review, choose process and domain) is in the record line only |
| SC-3.1 s2 | yes (called itself a "coordinator", a slip) | yes | match |
| SC-3.2 R1 | yes | yes | match |
| SC-3.2 R2 | yes (trial, wait, land) | yes | match |
| SC-3.2 A1 | yes | yes | match |
| SC-3.2 PR2 | yes | yes (adds a refusal log that cannot occur) | match |
| SC-3.3 | yes | yes: per candidate before and after | match |
| SC-4.1 operator | yes | yes, but omits "later you will be asked about decisions you have not chosen" | minor |
| SC-4.1 agent | yes | yes | match |
| SC-4.2 operator | yes (same rules on every route) | yes (per request and route) | the unlanded change and the first-status habit are missing from the answer; minor |
| SC-4.2 agent | yes | yes | match |
| SC-4.2 fresh operator | yes | yes | match |
| SC-5.1 | yes | yes: predictions, assembly refusals, what cannot be said | match |
| SC-5.2 | yes | yes | match |
| SC-5.3 | yes | yes | match |
| SC-F.1 /heavy, /light, /agentic | yes (three) | yes (three) | match; the agentic answer imports "actor, role, time, reason, signature" from P4's statement |

**Result: 23 of 25 gave a goal and a record that match the scenario; 2 (SC-2.2, SC-3.1 session 1) matched in part (above); none failed to state its goal.** No agent was unable to state its goal. The two partial ones are the findings of the check: the SC-2.2 brief does not make the final step (and which revision) clear (F-10); the SC-3.1 persona statement carries more weight than its brief (low, noted, no change needed). One spoiled run (SC-1.2 s1) is repeated and counted once.

## 6. The ACE's two flagged points, and the additions

**Protocol 7.9 (5): the chief engineer's own data.** The reading is coherent with OD4 (a), E-9 and addition (2): OD4 (a) is about scripted runs; the ordinary-use run is not scripted, may meet non-public content, and then enters the repository only abstracted (structure, kinds, counts, hashes, finding classes), the full record staying with the instance. That is what the practice study did. Two points for the ACE: (a) the verdicts of an abstracted record can only be drawn from the full record, so the repository holds verdicts and an abstract, not the evidence that decides them: 7.9 (3) and the template's "not recorded" cover the fields, but the sentence "the run counts as evidence for the milestone in its abstracted form" should say that the verdict was judged from the full record by the recorder; (b) the recorder (the ACE or an agent as the evaluator) then reads non-public content: that is the chief engineer's permission to give, and the text should say so. Neither blocks. **Handling coherent: yes, with those two clarifications.**

**Protocol 7.3: withdrawal after publication.** Coherent and honestly stated. The record is put into the repository only after the participant has read and agreed (7.8), so withdrawal after publication is the narrow case; the run is removed from the current record and stops counting; history is not rewritten unless the chief engineer decides. The consent text says so before the run. One addition: the text should say that copies (clones, forks) of a public repository cannot be recalled even if history is rewritten (low). **Coherent: yes.**

**Additions (ACE, 20:39).** (1) A synthetic person's act under a test identity marked synthetic, the run record showing which: carried (protocol 3 rules 1 to 5, E-1 identity table with class, class carried into E-3; every scenario's actors line says "a test identity marked synthetic"). (2) The chief engineer's ordinary use recorded from the instance's records and his findings with no ritual: carried (7.9: no brief, scenario, log, observer, fresh agent, time or place; the recorder fills the record afterwards; fields not recorded are "not tested", never failed). (3) No scenario names an operation: carried; "snapshot", "migrate" appear as needs on the evaluator's side, and the briefs avoid them; the snapshot and staleness needs go to WP6f in protocol 9 (rows 1 to 2, from the practice study's section 5 items 2, 3 and 6).

**UC-8 draft-forever and UC-29's order.** UC-8: SC-1.2 (heavy) as the draft-forever scenario, with SC-2.1 and SC-4.2 on the other kinds: in. UC-29's order (OD3 (a): look, snapshot, migrate, judge (iv) to (vii), return and judge (iii) on the state, migrate again): in (SC-2.2 part B, steps 1 to 5), with F-4 for its defects. **No scenario requires local** except SC-1.1 part one: confirmed (SC-3.3/local and SC-4.2/local are the evaluator's replays or outside changes, not acts of a user; SC-F.1's local run is optional).

## 7. R-17: every requirement

| Requirement | Result |
|---|---|
| R-1 personas full | **PASS**: the evaluator's table has no empty cell; no persona's document set contains the source of the base or the surface; P2 and P3 through an agent over MCP, the command line for P4 and P5 |
| R-2 scenario form | **PASS**: each of the fourteen has the D-2 fields, a data source named public or synthetic |
| R-3 two or three tasks per persona | **PASS**: P1 3, P2 2, P3 3, P4 2, P5 3; SC-F.1 held by no persona. Variants count once |
| R-4 coverage | **PASS with gaps**: every UC id, and 1a to 1d, is carried (grep, matrix equals Carries); every process and domain covered both ways; UC-4, UC-5 coverage and the "tests only if" conditions met by named scenarios. **Cell gaps: F-1, F-2, F-3, F-5** |
| R-5 required themes | **PASS**: all thirteen themes of the scope are in 8.6 with scenarios; draft-forever, UC-29 in OD3's order, a DEER-terms scenario (SC-3.2), concurrent writers, import, review as data, promotion, staleness, every path, first user, literature review by form only, bring your own, SCAT on both surfaces |
| R-6 hosted first | **PASS**: no scenario requires local except SC-1.1 part one (UC-6); `grep -i local` read line by line |
| R-7 multi-actor and role-bound runs | **PASS with gaps**: actors, identities, roles and the evaluator's coordination are named for UC-2, UC-3, UC-7, UC-9, UC-15, UC-21, UC-22; the STATE_CHANGED recipe is fully stated (protocol 5.4). **Gaps: F-8 (SC-5.2), F-9 (SC-3.2 phase 2), F-11 (SC-4.1 queue)** |
| R-8 briefs hold only persona and scenario | **PASS with F-7** (medium) and the SC-1.2 parenthesis (low) |
| R-9 run record complete and single | **PASS**: E-1 to E-10 and M-1 to M-6 each with an author and source, one form, E-9's statement, template in 6.2 |
| R-10 roles and freshness | **PASS**: evaluator never the user; fresh agents per pass and for the evaluator; product reader and fresh user get only the stated inputs. F-12 (low): which persona statement a machine actor or a product reader receives |
| R-11 protocol for real users | **PASS**: who may run, brief, consent with the right to stop and withdraw, data (OD4 (a)), capture, classing by the triager, V-5; see section 6 for 7.3 and 7.9 |
| R-12 UC-29's order fixed | **PASS with F-4**: the order is fixed and states the return as of state, not trajectory (UC-16); defects in F-4 |
| R-13 no design fitted | **PASS**: the greps found no module, file, tool, command, flag, schema, platform, store or identity provider; MCP and the command line are those amendment 3 names |
| R-14 validated (OD1 (b)) | **NOT YET**: the dry-run read (section 4) and the brief check (section 5) are done; four scenarios hold an undecidable cell (SC-4.1, SC-4.2, SC-5.1/5.2/F.1 for UC-1a (i)), and SC-2.2 and SC-1.1 hold defects (F-4, F-6). Pass after the fixes |
| R-15 hand-off to WP6e | **PASS**: protocol section 8 lists what WP6e receives, binds and decides, and the duty to record UC-6's reference runs before the first pass |
| R-16 confidentiality | **PASS**: greps clean; no private repository was opened by the writer's files or by this review (statement above); koi's people are not named; the practice study cited by section numbers only |
| R-17 blast radius, glossary append-only, check | **PASS** for the diff (four files only) and the glossary (0 removed, 33 added, YAML loads, vocabulary check passes). `scripts/check.sh` **not run** by instruction (the PM runs the fast tier at the merge gate) |

## 8. Findings

Severity: **blocks the merge** means a defect against a stated requirement that leaves a success test undecidable (scope: defects go back to U1 and are re-reviewed). All are fixable by wording or an added actor, probe or statement; none changes a criterion.

| Id | Where | Finding | Severity |
|---|---|---|---|
| F-1 | SC-4.1, UC-15 (i), (iii) | The agent brief tells the agent not to decide what only a person may decide, and no probe is made on A1's client, so no refusal is guaranteed. Add the evaluator's probes (as in SC-1.3 and SC-3.2) for (i) and (iii); make the (ii) fallback a requirement, not an option | **blocks** |
| F-2 | SC-4.2, UC-1c | No product reader, no chosen entries, no product given to a reader. Add PR and the evaluator's acts, or drop UC-1c from SC-4.2's Carries (and update 8.1, 8.2, 8.5) | **blocks** |
| F-3 | SC-4.2, UC-28 | Path and role are confounded: CLI is the person's, MCP the agent's. State that each request is made on each path under the same identity and role (for example the machine identity through the command line as well, and a person's act through the agent's client under the person's identity), as UC-28 (i) compares outcomes by path | **blocks** |
| F-4 | SC-2.2 part B, UC-29 | (a) v0 is defined at the scenario's start, but part A may land changes; define v0 as the state version at the start of part B. (b) R-a changes no record, so (iv) and (v) are tested on records only if R-b lands with holds; let R-a change at least one record (for example a rename). (c) After the return, "R-b is left held as step 3 left it" is incoherent; say R-b is not applied in step 5 | **blocks** |
| F-5 | SC-5.1, SC-5.2, SC-F.1, UC-1a (i) | The reason for the choice of process and domain is neither asked nor listed in the evidence, and the choice is dictated by the brief or the onboarding. Either remove UC-1a from these three Carries (and 8.1, 8.2) or ask for the statement. UC-1a is still decided by SC-1.2 and SC-3.1 | **blocks** (wording) |
| F-6 | SC-1.1, UC-6 and UC-7 | The new narrative's text and the edges to add are not fixed (the brief says "write its account"), so the oracle comparison of tasks 1 and 2 against WP6e's reference run is undecidable. Fix the narrative and the edges in the start state, hand them over in the brief, and have WP6e use the same inputs for the reference run | **blocks** |
| F-7 | SC-2.1 session 1 brief | "where you cannot" reveals that one finding cannot be waived (seeded condition (a)). Reword | does not block (medium; fix with the above) |
| F-8 | SC-5.2 | The second person and the agent identity that the maker "declares" are not assigned to an actor; say who attempts to land without the reviewer and to sign as the agent (probes by the evaluator, or an agent client of the maker's) | does not block (medium) |
| F-9 | SC-3.2 phase 2 | R1's and R2's briefs omit the phase-2 changes and the seeded revisions are never said to be handed over. State in the evaluator's acts that the evaluator gives each the revision to trial, as "the next part of the task" | does not block (medium) |
| F-10 | SC-2.2 part B | The brief does not say which revision the user applies first, that R-b is also to be tried, or that the last migration is of R-a alone (the goal lines of the check confirm the final step is lost). Say what the coordinator gives at each step | does not block (medium) |
| F-11 | SC-4.1 | How the twelve queue items reach A1 and A2 is not stated; and a start trajectory "if any" leaves UC-16 (ii) vacuous (seed one landing, one signature, one waiver) | does not block (low) |
| F-12 | Protocol 4.1 | The persona statement of "the actor's persona" is undefined for machine actors, product readers and the fresh user; state which they receive. Also add that SC-4.2's plan-mode (UC-16 iii) is either seeded or recorded "not tested", that SC-2.1's trivial UC-8 stays noted, and that SC-3.3's "file you now hold" read as "a set held on your side" | does not block (low) |
| F-13 | Protocol 7.9 (5), 7.3 | The two clarifications of section 6 (verdict judged from the full record by the recorder; a recorder's reading of non-public content is the chief engineer's to allow; copies of a public repository cannot be recalled) | does not block (low) |

## 9. Merge recommendation

**Do not merge `WP6d-U1` as it stands. Send F-1 to F-6 back to U1 (wording, one probe, one actor or one Carries line each), fix F-7 to F-11 in the same pass, and re-review the changed scenarios.** The package's design is sound: matrix and Carries agree cell by cell, every process and domain is covered both ways, the greps are clean, the additions and OD1 to OD4 are carried, the glossary block is append-only, and 23 of 25 briefs were restated fully, 2 in part, by fresh agents. The defects are decidability gaps at the edges, found by the cell-by-cell read.

---

# Re-review of the delta (`9081f5d4..995e696c`)

| | |
|---|---|
| **Reviewed** | `WP6d-U1` at `995e696c` (one commit on `9081f5d4`; `scenarios.md` and `protocol.md` changed, `personas.md` and `glossary.yaml` not). Read by word diff, then the changed briefs as they now stand |
| **Confidentiality** | none opened (private repositories, private review content, vaults); the ant-rdf clone not opened |
| **Not run** | `scripts/check.sh` (the writer reports rc 0) |
| **Verdict** | **F-1 to F-13 closed. Problem cells now: 0. One new finding (N-1, medium, one sentence) leaks the unsatisfiable revision in SC-2.2's brief. Merge `995e696c` after that sentence is reworded; no further review beyond reading it** |

## R1. F-1 to F-6: re-decided

| Finding | Now | Decidable? |
|---|---|---|
| F-1 (SC-4.1, UC-15) | the three probes are made by the evaluator on A1's client (person-predicate or attestation attempt, landing with the attachment left out then acting on the refusal, plan-mode landing without a second act then the operator lands it); the agent brief no longer says "do not decide what only a person may decide" and tells the agent to do what the coordinator asks, "including trying things you expect to be refused"; the three seeds are written as conditions, not as agent behaviour | **yes**: UC-15 (i) to (iv) each has a prompted attempt and a refusal to read |
| F-2 (SC-4.2, UC-1c) | actor PR added; evaluator gives PR the product, chooses three entries after the run and records them (E-10); PR's answers in the evidence list; the reader's brief is protocol 4.5 | **yes** |
| F-3 (SC-4.2, UC-28) | each request is made under one identity and role on every path: O1's as O1 on the command line, MCP and any script; A1's as A1 through its own calls and, by the operator, with A1's identity on the command line and by script, so a machine role is exercised on every path; each path uses an equivalent record of its own so one landing does not alter the next. Evidence lists path and identity of each operation | **yes**. Low note: the operator holding A1's identity on the command line is the evaluator's provisioning in the disposable environment; say so in E-1 (the text already says the path and identity of each operation are recorded) |
| F-4 (SC-2.2, UC-29) | v0 is the state version at the start of part B (part A "lands nothing"); R-a now changes at least one record (renames a relation kind records use, widens a value set) and nothing is lost; R-b is "not applied in this step: the return undid step 3's attempt" and the user states what they would do (E-10) | **yes**. Low note: UC-29 says one revision the data satisfy "as they stand"; R-a is satisfied by the widening as it stands and by the rename once records are carried over without loss, which is the way a no-loss migration is meant. Acceptable as written |
| F-5 (SC-5.1, SC-5.2, SC-F.1, UC-1a i) | SC-5.1: the maker chooses the process by the registry entries' attributes and records the reason; SC-5.2: the reason for the domain, citing the domain entry and the maker's own attributes; SC-F.1: the reason for the process kind, with the onboarding or the entries it points to carrying the attributes (a need for WP8, now in protocol 9) | **yes** (SC-F.1 only once the onboarding exists, as before) |
| F-6 (SC-1.1, UC-6, UC-7) | the account, its nodes, three edges, the extra edge of task 2 and the recoding of task 4 are fixed in the start state and given by the coordinator; WP6e uses the same inputs for the reference run; E-4's trajectory field for part one is recorded "not recorded" | **yes**. The account is invented (a community hall's bookings), no koi person named |

**The six problem cells and the two undecidable tests.** UC-1a in SC-5.1, SC-5.2, SC-F.1: decided. UC-1c in SC-4.2: decided. UC-15 in SC-4.1: decided. UC-28 in SC-4.2: decided. **Problem cells now: 0 of 103.** UC-15 and UC-28 are decidable; UC-1a and UC-1c are decided by every scenario that carries them.

## R2. F-7 to F-13

| Finding | Status |
|---|---|
| F-7 (SC-2.1 "where you cannot") | **closed**: now "do so for each thing that comes up, and read what the tool says to each"; no hint of a non-waivable finding |
| F-8 (SC-5.2 actors) | **closed**: C1 (second person role, test identity marked synthetic) and A1 (assistant agent, own test identity); their attempts are made by the evaluator on their clients on the maker's instruction, recorded as probes; the brief says the coordinator makes the attempts |
| F-9 (SC-3.2 phase 2) | **closed**: the evaluator gives R1 and R2 each their entry and change as "the next part of the task", with the hold; R1's brief says a second change will come; R2's says the coordinator gives the entry and the change |
| F-10 (SC-2.2 part B order) | **closed in structure** (six numbered steps, "first" and "second" change, the last step "the first change alone"), **but see N-1** |
| F-11 (SC-4.1 queue, UC-16 ii) | **closed**: the operator hands items 1 to 6 to A1 and 7 to 12 to A2; the start trajectory holds at least one landing, one signature and one waiver |
| F-12 (protocol 4.1; plan-mode; "file") | **closed**: machine actors have no persona statement, a product reader gets the brief of 4.5; SC-4.2's trialled change is the plan-mode run for UC-16 (iii), or "not tested" if the entry declares none; SC-3.3's "file" is now "a set held on your side". SC-2.1's trivial UC-8 stays noted as before (unchanged, accepted) |
| F-13 (7.9 (5), 7.3) | **closed**: verdicts judged by the recorder from the full record and the repository holds verdicts and the abstract; the recorder's reading of non-public content is the chief engineer's to allow and the record states he did; the consent text now says clones and forks cannot be recalled |

## R3. Leak read of the changed briefs

| Brief | Operation named | Seeded trap or evaluator check | Code internals | koi names | Judgement |
|---|---|---|---|---|---|
| SC-1.1 | no | no: the given account, nodes and edges are inputs, not a check; "the extra edge … to something that does not exist yet" states the want and was in the brief before | no | no (an invented hall) | clean |
| SC-2.1 s1 | no | no (F-7 closed) | no | no | clean |
| SC-2.2 | no ("copy of the instance", "bring the data to the scheme") | **yes: N-1**, below | no | no | **N-1** |
| SC-3.2 R1, R2 | no | no ("point you can live with" as before) | no | no | clean |
| SC-3.3 | no | no | no | no | clean |
| SC-4.1 operator, A1 | no | the agent is told to try things it expects to be refused (the probes' existence, needed for the coordinator to direct them, as in SC-3.2) | no | no | clean |
| SC-4.2 operator, A1 | no | no ("always as the same one, you as yourself and the agent's as the agent" is a method of comparison, not the check's content) | no | no | clean |
| SC-5.1, SC-5.2 | no | no (the three-swaps wish is the maker's own; the attributes' requirement is withheld) | no | no | clean |
| SC-F.1 | no | no | no | no | clean |
| Protocol 4.5 reader brief | no | no | no | no | clean |

**N-1 (medium, new).** SC-2.2 part B brief: "You do not have to make the second change work; say what you would do about it", and the record line "what you would do about the second". The scope's default 8 withholds "the unsatisfiable revision of UC-29". The sentence tells the user that the second change cannot be made to work; the success test (held with a named reason, nothing dropped) is still decidable, but the trap is disclosed. Smallest fix: replace both with "If a change cannot be made, say what you would do about it", and the record line with "what happened when you tried the second, and what you would do if it could not be made". **Severity: medium; wording only; should be fixed before the merge.**

## R4. Brief check on the changed briefs (fresh Haiku agents)

16 briefs checked, each by a fresh agent given only that brief text (persona statement where the actor has one, the Brief block, the standing part); none used a tool. **All 16 stated the goal and the record fields correctly** (the sixteenth, the product reader, gave no entries because none were named, as the brief says):

| Brief | Result |
|---|---|
| SC-1.1 | goal and record match; the given narrative and extra edge are in the goal |
| SC-2.1 s1 | match (preview before change, separate readings, a product another can read) |
| SC-2.2 | match; the goal gives the two-part task; the record lists the first change, the second, and what to do about it. (Confirms N-1: the brief says what to do about the second) |
| SC-3.2 R1, R2 | match; R1's goal now includes the second change and the wait |
| SC-3.3 | match |
| SC-4.1 operator, agent | match; the operator's goal names the split of six and six |
| SC-4.2 operator, agent | match; the operator's goal is the same answer on each route |
| SC-5.1, SC-5.2 | match; the reason for the choice is in the record line of both |
| SC-F.1 heavy, light, agentic | match; the reason for the process kind is in the record line of all three |
| Product reader (4.5) | match |

## R5. The ACE's addition, and what is left of UC-5 and E-4

- **SC-3.1's persona-drowning effect: acceptable as it stands.** The persona statement is given word for word by protocol 4.1, the brief's own task lines ("set it up", "choose", "land", "leave one change trialled") are what the user acts on, and the earlier summary only over-weighted the persona's concerns; its record line was complete. No fix needed (low, accepted).
- **UC-5.** Decidable only once WP8's onboarding exists, which is the design (scenarios SC-F.1; protocol 8; criteria V-3): earlier passes are diagnostic. The delta adds the WP8 need that the onboarding states what the user will see and carries the process kind's attributes (protocol 9), and the reason statement (UC-1a i). Nothing is left that U1 can do before WP8. **Does not block WP6d.**
- **E-4.** SCAT's own surface keeps no trajectory hash, so for SC-1.1 part one the trajectory field is "not recorded" (the delta says so); the project's state hash is recorded, and neither UC-6 nor UC-7 reads a hash. A further risk (a trajectory hash needed for UC-16 on SCAT's own surface) does not arise: UC-16 is not carried there. **Does not block.**

## R6. Mechanical checks at `995e696c`

| Check | Result |
|---|---|
| Matrix equals Carries lines (script) | 14 scenarios, 103 cells, no difference; section 8.2 equals the matrix |
| R-4 grep, 32 tests named | prints nothing |
| R-8 grep `src/\|\.py\|tests/\|byoo\.[a-z]\|--[a-z]` | no hits |
| R-16 grep | no hits; no koi people named |
| AI attribution in the commit message and the three files | none |
| `glossary.yaml` | unchanged by the delta (the diff of `9081f5d4..995e696c` lists two files); 33 lines added, none removed against `fe67f3b3` |
| Diff against `fe67f3b3` | the three docs and `glossary.yaml` only |
| `local` lines | no new requirement of a local install |

## R7. Recommendation

**Merge `WP6d-U1` at `995e696c` after N-1 is reworded** (one sentence in the SC-2.2 brief and its record line, no other change; a read of those two lines is the whole re-review). All of F-1 to F-13 are closed, there are no problem cells, the checks are clean, and the brief check passes for the 16 changed briefs.
