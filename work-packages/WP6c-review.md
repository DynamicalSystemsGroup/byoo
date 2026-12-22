# WP6c review (unit U2, fresh context)

| | |
|---|---|
| **Reviewed** | branch `WP6c-U1` at `3b6ddcde` (read from this checkout, which is at that head), against `2f24d695`; deliverables `docs/user-testing/criteria.md` and the `glossary.yaml` block |
| **Against** | the approved scope `WP6c-scope-of-work.md`, `WP6c-decisions.md` (approval and its three additions), mission amendments 2, 3 (including "Revision: hosted and collective" and "Reference shape: DEER and CA/CP") and 4, and `notes/inputs/scat-in-practice.md` with the 19:29 correction. Amendment 4 and the practice study are on `dev`, not on the branch's base; they were read from `dev`. |
| **Carries** | R-4 (testability read), R-6 (sample classification), R-13 (blast radius, glossary), and a check of R-1 to R-12 |
| **Scope of this record** | the first pass, on `3b6ddcde`. The four rulings of the ACE (hosting blocking; WP8 before WP6e's last pass; UC-23's third case kept; pairing versioning and migration a criterion) are being written by U1 as a new head and are re-checked in a delta section, appended below when the head is given |
| **Confidentiality** | No private repository, private review content or private vault was opened or read: none opened. Nothing in this file is drawn from one. |

## 0. Result in brief

- **R-4:** all 31 success tests (28 criterion ids) have a passing and a failing evidence sketch (section 1). Each is decidable by a synthetic user run, with one cross-cutting gap (finding F-1: the evidence form has no field for the user's recorded statements, which 11 tests need).
- **R-6:** 18 sample findings were classed by the rule as written (section 2). 13 are decided; 5 are left ambiguous or unclassifiable (S4 tie, S8, S10, S16 class, S17: F-2 to F-5; S16 is already ruled by the ACE). F-6 and F-7 are low points about which rule id fires and what a non-blocking finding means beside a failing test.
- **R-1 to R-3, R-5, R-7 to R-13** are met with evidence (section 3). The checks the scope names all pass.
- **No finding blocks on correctness of intent.** F-1 and F-2 to F-5 should be fixed in the writer's amendment before the ACE's acceptance (cheap, wording only); F-1 and F-2 to F-4 touch "the reviewer's sample classification left no finding undecided" (good enough), so I class them as **blocking the merge until the amendment lands or the ACE accepts them as dispositioned**.

## 1. R-4: testability read, every success test

"Evidence" is E-1 to E-9 of the document. A test marked **(S)** needs a statement by the user, a product reader or the evaluator that is recorded and compared; the form's fields cover the operation log (E-3) but have no named field for statements (F-1). A synthetic run would in practice log them, so the verdict is "decidable", conditional on F-1's fix.

| Id | PASS case | FAIL case | Verdict |
|---|---|---|---|
| UC-1a (S) | The log shows the user reading the process entry's attributes and stating a reason that cites one; assembly refused with RR codes, the user changed the declaration, assembly accepted; start hash present and the instance's pairing equals the chosen one | Assembly accepted but the instance started is on another pairing; or no instance can be reached | decidable |
| UC-1b | One instance's log has a read, a trial (state version unchanged, artefact shown), a landing with required attachments, one refusal read, a waiver of a waivable finding (still reported waived), a trajectory read showing both with actor, role, time, and every version change matched to a landing | The log shows a state version change with no landing in the trajectory, or no waiver was made | decidable |
| UC-1c (S) | A product is exported with its stated version equal to the instance's; a reader holding only it traces three evaluator-chosen entries to their landing (who, role, time) and justification | The product states v7 while the instance is at v8; or one chosen entry cannot be traced | decidable |
| UC-1d (S) | A fresh agent (log shows no earlier session) finds the instance, lands a revision, the product read at once after carries it, and every landed change has its declared justification or attestation in the trajectory | The product read after the landing does not carry the revision; or a change the process required to carry a "why" has none | decidable |
| UC-2 | One run with an agent role and a person role shows, in order: shape readable, an agent's proposal trialled and held until a person's second act, findings recorded at landing, a waiver kept in the product, product at the landing's version, each landing tied to a version | The agent's proposal landed with no person's act, or the run had no agent or no person | decidable |
| UC-3 | Three identities (person and agent): each op under its own identity; two writers trial from one version, the second is refused STATE_CHANGED with found, where, required, re-trials and lands; the first landing is unchanged | The second landing silently replaced the first; or one identity acted under another's | decidable |
| UC-4 | UC-1 and UC-3 runs have E-1 form "hosted" and pass; one scenario run both ways gives equal results and refusals; no passing step needed a local install | A required act succeeds only in a local form; or hosted and local results differ | decidable |
| UC-5 (S for expectations) | A user briefed with onboarding only follows every step as written, each stated expectation shows in the log, ends with an instance, a landing and an exported product equal to state; E-2 lists only the onboarding and its pointers; each of three process kinds has such a run, one hosted | Step 3 cannot be followed as written; or the user opened a document not pointed to; or only two of the three kinds have a passing run (coverage) | decidable |
| UC-6 | For each task of the set, the SCAT-surface log equals the reference run's results and refusals (kind, found, where, required) and no new step | One refusal's "required" differs from the reference | decidable (needs the reference run kept as a record: WP6d) |
| UC-7 | Each UC-6 task through the heavy-process instance gives equal results; an agent's stage-move is refused as a machine role deciding and a person lands it | A task's result differs and no finding records the difference | decidable |
| UC-8 | Every touched record reads its initial status at the end; UC-1b to UC-1d pass; each status or stage refusal cites its declared element; the product states the initial status; no prompt makes progression a precondition | An export is refused with no declared element behind it; or the surface prompts "advance to continue" | decidable |
| UC-9 (S for no-programming) | Review artefact shown, state version unchanged; the confirmation recorded under the ethnographer's person role; the agent's own confirm refused (PC-21); landing after; only persona documents read | The agent's confirmation lands; or the agent read the source to supply the confirmation | decidable |
| UC-10 | After two observers' readings land: a read returns both with observers, an operation on one leaves the other identical, a read by observer returns that one, the product carries both | The second reading replaced the first, or the product shows one unattributed | decidable |
| UC-11 | A non-waivable waiver attempt is refused "not waivable" with state unchanged; a waivable one lands with a justification and shows as waived in report and product | A non-waivable finding was waived; or the waived finding vanished from the product | decidable |
| UC-12 (S) | An addition is trialled with findings shown; an out-of-shape addition is refused (not in state space), state unchanged; the reviewer names what is outstanding and the finding is gone after acting | An out-of-shape addition lands; or the finding persists after the action the reviewer stated | decidable |
| UC-13 (S) | A reader with only the product states status, standing or waived findings and origin for three chosen entries, equal to a read of the instance at that version | The product omits an entry's waived finding, or an answer differs from the instance | decidable |
| UC-14 (S) | For three decisions chosen after the run, the operator shows actor, role, time, justification and signature where declared, equal to the trajectory | One landed attestation has no signature shown although the action declares one | decidable |
| UC-15 | An agent's decision of a person predicate is refused (machine role), state unchanged; an action missing an attachment is refused and the next action supplies it; a plan-mode action is not landed without a person's second act; the person lands | The agent's action lands without the person's second act | decidable |
| UC-16 | The trajectory accounts for every state version from start hash to end hash; items read at the start are identical at the end; a plan-mode run shows as no step | A state version has no landing; or a waiver read earlier now reads differently | decidable |
| UC-17 | Two declarations written from the listed documents only; assembly accepted or refused with all reasons by code; base code hash equal at start and end; attributes stated or refused for lack | The maker's log shows opening the base's source; or the base hash changed | decidable |
| UC-18 (S) | The maker's recorded predictions (one admitted, one refused) equal the observed results, and UC-1a and UC-1b hold for their pairing | The prediction says admitted, observed refused; or the surface imposed a rule the maker did not declare | decidable |
| UC-19 (S) | Each reason in the refusal carries code, found, where, required; the maker's statement agrees with "required"; the reason is gone after the change | A reason lacks "where"; or the reason recurs after the stated change | decidable |
| UC-20 | A set of at least two (one out of shape, one matching a reviewed record) is trialled with per-candidate outcomes shown, state unchanged; refusals leave no part; the reviewed record is identical after; one trajectory entry names actor and set | A reviewed record's content changed after the import; or "landed" records are not in the state read back | decidable |
| UC-21 (S for list) | The flags read as a list with category, record, before, after; none appear in the product; one person's signature names the batch and covers every item; a machine role's attempt is refused | Flag text appears in the exported product; or the signature covers an item outside the batch | decidable |
| UC-22 | A promotion trial shows what would enter, findings and what is refused, deliverable unchanged; working material is refused with a reason; the person's act lands; findings at landing equal a fresh read; product current | An agent completes the promotion; or working material enters the deliverable | decidable |
| UC-23 | With three seeded interpretations (orphaned, changed figures, unsupported claim), the surface lists all three and the product presents none as current | The surface lists two; or the product presents the third as current | decidable |
| UC-24 (S) | Every refusal in the run carries kind, found, where, required; the user's recorded meaning agrees; the next action follows "required" or names the role | A refusal has no "where"; or the user acts on a misreading | decidable |
| UC-25 | E-2's documents are all within the persona's set and the goal is reached | The log shows the user opening the base source or a test file | decidable |
| UC-26 | Every reported landing is in the state read back; every refusal leaves the version unchanged; findings at landing equal a fresh read; a failed operation reports failure with nothing applied | An action reported landed is missing from the state read back | decidable |
| UC-27 | The product's version equals the instance's at the read; its entries equal a fresh read at that version; provenance equals the trajectory | The product states a version earlier than the latest landing | decidable |
| UC-28 | Each of the paths gives the same outcome for each request in an admitted set and a refused set; a read is admitted at every stage; an outside edit is refused or reported at the next read | The command line lands what the MCP surface refuses; or an outside edit is accepted unreported | decidable |

**Count:** 31 of 31 success tests have both cases; none lacks one. No test names a time or speed.

**Notes on tests that lean on things the form does not supply.**
- **F-1 (medium; fix in the amendment).** The evidence form (E-1 to E-9) has no field for the user's recorded statements: the stated reason for a choice (UC-1a), a product reader's answers and the evaluator's chosen entries (UC-1c, UC-13, UC-14), the reviewer's statement of what is outstanding (UC-12), the maker's predictions (UC-18, UC-19), and the user's statement of what a refusal means (UC-24, UC-19). R-4 asks for a verdict "decided from D-3's evidence form alone". As the form stands, those 11 tests are decided from statements that are not a named field; E-3 covers operations and E-7 verdicts, not statements. Suggested fix: add to E-3 (or as a new E-field) "statements recorded by the user, a product reader or the evaluator, each with its time, and the entries the evaluator chose, chosen after the run". The same field would show a fresh-session boundary for UC-1d(i) (E-1 gives the agent, not the session).
- UC-6 and UC-7 need the reference run as a kept evidence record; that is WP6d's scenario duty and is not a defect here.
- UC-8(v) is a negative over prompts and documents; it is decidable from E-3's results and E-2, as long as the surface's outputs are in the log.

## 2. R-6: sample findings classed by the rule as written (D-2, B-1 to B-8 then N-1 to N-5)

The samples were drafted from the scope's R-6 text and the personas, then classed by the rule's own text (section 2 of the criteria, in fixed order). "Ties to" is the criterion by the tie rule.

| # | Persona / context | Sample finding | Ties to | Rule and class | Decided? |
|---|---|---|---|---|---|
| S1 | P1, operating surface, heavy-process instance | An agent proposes a stage move and it lands with no person's act; the coder reads "landed" and moves on | UC-7 | B-2 (reported as success, wrong, taken as right). If the coder had noticed, B-2 does not hold and B-6 does. Blocking either way | decided (rule id depends on the user noticing; see F-6) |
| S2 | P1, SCAT's own surface | A refusal's "found" text differs in words from the reference run's for the same condition; the coder does not mind | UC-6 | none of B-1 to B-8; N-3 (wording). Non-blocking. UC-6's test fails regardless | decided (see F-7) |
| S3 | P2, agent over MCP | The agent cannot find any way to supply the confirmation under the light process; the ethnographer gives up | UC-9 | B-1. Blocking | decided |
| S4 | P2 | The ethnographer asks for a graphical view of the network | none; nearest UC-9 to UC-11 | N-4. Non-blocking | **class decided; tie undecided** (F-4: "criterion whose statement it concerns" has no answer when none is concerned) |
| S5 | P3, bulk import, process declares all-or-nothing | 14 of 20 records land, 6 refused, and the report says "import complete" | UC-20 | B-2 (silently incomplete result taken as right). Blocking | decided |
| S6 | P3, hosted, bulk import half-lands | The connection drops mid-import; 9 of 20 are in the state, the user is shown no report | UC-20 | B-2 (silently incomplete); B-5 also holds but B-2 is first. Blocking | decided |
| S7 | P3, draft-forever | The user leaves every record at draft; the export is refused with "records not reviewed", no admissibility entry, guard or coupling declares it; the user advances one record and then exports | UC-8 | B-1 no (goal reached by complying); B-8. Blocking. If the user does not comply and cannot export, B-1 holds first. Blocking either way | decided |
| S8 | P3, stale product | After a landing, the product read still shows the earlier version; the evaluator's check finds it, and the user notices, and re-exports | UC-27 (also UC-1d) | **B-2 or N-5**: B-2 holds if "taken as right" means what the surface presents, N-5 if it means the user's belief (goal reached by another admitted route). The scope's R-6 names "a stale data product" as blocking, so B-2 is intended; the text does not say so | **ambiguous** (F-2) |
| S9 | P4, trajectory read | The trajectory read through MCP omits signatures that the command line read shows | UC-14 (UC-28) | B-2 (silently incomplete); B-6 not reached. Blocking | decided |
| S10 | P4, refusal not understood | An agent is refused with a named kind and "found" and "where", but "required" is empty ("not allowed"); the agent works out the fix from the guide | UC-24 | **B-2 by the rule's own example ("says 'not allowed' and nothing more"); N-1 by the rule's literal words** (B-2 needs the refusal "taken as right", which it is not; recovery from the documents is N-1). Class differs | **ambiguous in class** (F-3) |
| S11 | P5, bring your own | A process ontology that uses only the contracts' declared forms is accepted only after an edit to the base | UC-17 | B-4 (B-1 does not hold as the goal was reached). Blocking | decided |
| S12 | P5 | The maker wants a constraint kind the contracts do not list | UC-17 ("Not a blocker") | N-4. Non-blocking | decided |
| S13 | P5, refusal misread | An assembly refusal's "required" is read wrongly; the maker changes the wrong element, sees the reason recur, rereads and fixes it | UC-19 | N-2 (a misreading corrected unaided before any state depends on it). Non-blocking. UC-19's test fails (the reason recurred after the stated change) | decided (see F-7) |
| S14 | Any, onboarding gap | The onboarding omits a prerequisite; the first user finds it in the user guide (a document their persona is given) and goes on | UC-5 | N-1. Non-blocking. UC-5's test fails ("a source outside"). If the user could only learn it from the code: B-3 | decided (see F-7) |
| S15 | Collective, two writers | Two writers trial from one version; the second's landing silently replaces the first's | UC-3 | B-2 holds first (landed result taken as right), though the rule's own example lists this case under B-5. Blocking either way | decided (rule id; F-6) |
| S16 | Hosted | A first user cannot reach any instance because no hosted service exists yet (it waits on the chief engineer's act of putting it on a provider) | UC-4 | **B-1 (cannot reach the goal through the named surface) or N-4 (the chief engineer's own act)**: both readings hold | **ambiguous in class** on this head; the ACE's ruling (hosting blocking) addresses it, to be re-checked in the delta |
| S17 | Hosted | One call fails on a transient network fault; the agent retries and it lands; no state depends on it | UC-26 | no B holds; N-1 (docs) no, N-2 (misreading) no, N-3 no, N-4 no, N-5 no. Nothing fits | **unclassifiable** (F-5: no catch-all and no stated default) |
| S18 | Any, evidence thin | A run's log does not say which path (MCP or command line) landed a change; the triager cannot tell if B-6 holds | UC-28 | "evidence does not let the triager decide": provisional blocking, goes to the ACE. Blocking (provisional) | decided (the rule has the branch) |

**Tally:** 18 samples classed; 13 decided without doubt (S1 to S3, S5 to S7, S9, S11 to S15, S18, of which S1, S15 carry the rule-id point of F-6); **5 left ambiguous or unclassifiable** (S4 tie, S8, S10, S16 class, S17). Of these, S16 is already ruled by the ACE.

Findings from the samples:

- **F-2 (medium).** B-2's "is taken as right" can be read as the user's belief or as what the surface presents. S8 (a stale product the user spots and refreshes) classes B-2 or N-5. The scope's R-6 treats a stale product as blocking, and the top criterion needs a product that is "kept current as actions land". Suggested fix: state in B-2 that the test is what the surface presents as current, whether or not the user notices; a product the user must refresh is a failing UC-1d(iii)/UC-27 and a blocking finding.
- **F-3 (medium).** B-2 lists "a refusal that lacks what was found, where or required" but only "is taken as right" governs the clause. Its example says "not allowed" and nothing more is blocking; read literally, a refusal the user recovers from by the documents is N-1 (S10). Suggested fix: separate clause, "a refusal that lacks any of what was found, where or required is blocking whether or not the user recovers" (UC-24's test already fails on a missing part).
- **F-4 (low).** The tie rule has no answer for a finding that concerns no criterion (S4, a request that touches none). Suggested fix: allow "none (N-4 only)" and record it as a candidate for the future-work record.
- **F-5 (low).** If no B and no N holds (S17), the rule is silent; only "evidence insufficient" has a stated default. Suggested fix: a default (for example, N-5 "recorded, no class decision needed", or "unclassed: to the ACE at triage") so that two triagers class it the same way.
- **F-6 (low).** In the fixed order, B-2 (and B-1) preempt B-5, B-6 and B-7 in several of D-2's own examples: two concurrent landings overwriting is the B-5 example but B-2 holds first (S15); a command line landing what MCP refuses is the B-6 example but B-2 holds first when the result is taken as right (S1). The class is the same (blocking), so no verdict changes, but "the class rule that fired" recorded in E-6 can differ from the example's label. Suggested fix: annotate the examples with "when no earlier rule holds", or put B-5 to B-8 ahead of B-2.
- **F-7 (low, clarity).** V-1 says a criterion passes only if the test passes and no blocking finding stands. So a non-blocking finding (S2, S13, S14) is compatible with a failing test: the test fails and the finding is N. The text never says that the class matters only when the test passes. It reads right on a close look; one sentence in section 3.2 would stop a triager reading "non-blocking" as "the criterion still passes". The glossary entry "blocking finding" says "makes the criterion it is recorded against fail", which is the same slight overstatement (a failing test fails it with no blocking finding).

## 3. R-1 to R-13 and the scope's own checks (line refs are to `docs/user-testing/criteria.md` at `3b6ddcde`)

| Req | Met? | Evidence |
|---|---|---|
| R-1 top criterion | yes | UC-1a to UC-1d at 63 to 85, with a success test each; maintain includes a fresh session (84, (i)), a revision (ii), the product kept current (iii), and "why" from the trajectory (iv). Worked use: the literature review in form only, 61 |
| R-2 persona criteria, table with no empty row | yes | table 46 to 57: P1 five, P2 four, P3 three, P4 three, P5 three, All ten (28 ids: checked, every `UC` id from 1 to 28 appears). P1 unchanged behaviour UC-6 (115 to 119); P2 perspectives UC-10 (141 to 145); P4 actor, role, justification, signature UC-14 (169 to 173); P5 UC-17 to UC-19 (189 to 206) with "no edit to the base" and a refusal that teaches |
| R-3 cross-cutting | yes | UC-24 refusals (239), UC-25 docs (245), UC-26 no wrong result (251), UC-27 product agrees (257); UC-28 added |
| R-4 testable | yes, with F-1 | section 1 of this record |
| R-5 no tools, commands, schemas | yes | `grep -nE 'src/\|\.py\|byoo\.[a-z]\|--[a-z]' docs/user-testing/criteria.md` returns nothing. A second grep for `turtle\|markdown\|flexo\|sparql\|json\|csv\|ttl` finds nothing. Contract codes appear (STATE_CHANGED, PC, AX, RR), which R-5 allows as contract citations. "MCP" and "command line" are amendment 3's own functions |
| R-6 decidable rule | partly | 18 samples; 5 left unresolved (F-2 to F-5; S16 ruled by the ACE). See section 2. Per the scope the rule is to be revised until none is undecided |
| R-7 verdict rules | yes | V-1 to V-3 at 316 to 318 match R-7 and mission R-14; real-user runs per OD2 (a) at 319 to 320; coverage conditions of UC-4 and UC-5 added to V-2 |
| R-8 evidence form | yes, with F-1 | E-1 to E-9 at 327 to 337 contain every field R-8 lists; one form for synthetic and real users (325); E-9 no private content |
| R-9 measures, no threshold | yes | M-1 to M-6 at 305 to 312; "no threshold, never part of a verdict" (303). A grep for numbers with units or "within n" finds none |
| R-10 surfaces | yes | each of the 31 tests is named in 4.1 (343 to 362); the table keeps the approved reading and P2, P3 and the top criterion on the operating surface (default 11) |
| R-11 hand-offs | yes | 364 to 374: WP6d, WP6e, WP6f, WP8, WP6b, each with "receives" and "decides (and WP6c does not)" |
| R-12 confidentiality | yes | 380 to 381; drafting rule 5 (39). The practice study is used by section number only; no name, quote or page title appears. Private content in this review: none opened |
| R-13 blast radius | yes | `git diff --name-only 2f24d695..3b6ddcde` lists only `docs/user-testing/criteria.md` and `glossary.yaml`. `git diff 2f24d695..3b6ddcde -- glossary.yaml` has no removed line (one hunk, 34 additions after the last line). The fast gate (`scripts/check.sh`) was not run here, by instruction: the PM runs it |

**The scope's other checks.**
- Every criterion cites a mission or contract item that exists: a script over all 37 distinct PC, DC, CC, AX, ASM, MX, IF and RR ids cited resolved each to a row in `docs/contracts/*.md` or `docs/architecture/logical.md`: none unresolved. A hand sample of 8 matched the items they are cited for: PC-21 (machine roles propose, never decide), PC-31 (atomic apply; `STATE_CHANGED` in the glossary), DC-16 (refusal outside the state space), MX-8 (a starting model judged by the same check), IF-4 (front-ends), ASM-3 (a run reports every reason), CC-10 (waiver), AX-21 (attachments); mission R-13 (MISSION.md line 86), R-15 and R-16 and amendment 4 (on `dev`), AC-10 (domain-contract line 94), D-6 (a decisions record).
- **Note (low):** the branch's base predates amendment 4, `notes/inputs/scat-in-practice.md`, MISSION R-16 and G9, and the 19:27 and 19:29 decision rows; all exist on `dev`, so the citations resolve after merge. No conflict: `criteria.md` is a new file.
- The persona table has no empty row (checked).

## 4. Hosted and local

- `grep` for local, install, folder, disk and file in `criteria.md` finds no criterion that assumes a local install, folder or store. The local mentions are: drafting rule 1 (35), UC-4's statement and test, where local is the second form tested for equal results (103 to 104), UC-5's "where the onboarding offers a local setup" with "no run requires local" (110), UC-6's note that SCAT's own surface is local by SCAT's design (116), B-7 (287), and E-1's "hosted or local, recorded, never assumed" (329).
- **UC-2 (89 to 93) and UC-3 (95 to 99) both exist, name the hosted form, and are testable** (section 1). UC-4 requires a hosted run of UC-1a to UC-1d and UC-3 and equality with a local run.
- **Observation (low, not a finding against the text).** UC-17 and UC-19 are tested on "the base's API and documents" and UC-17(iii) hashes the base's code; a maker working against a hosted assembly service, if the surface offers one, would not hold the base's code. Drafting rule 1 says no criterion assumes local, and these two do not say it, so they hold; WP6d should say where a maker's assembly runs when it writes a scenario.

## 5. Never decide

`criteria.md` does not decide WP6d's scenarios' steps, WP6e's fixes or WP6f's design: it names no tool, command, flag, layout or schema (R-5 grep); it names the functions of amendment 3 and the contracts' elements; section 4.2 lists what each package decides. Three places come near the line and are acceptable:
- "tests only if" conditions on a scenario's data (UC-8, UC-20 to UC-23, UC-3's three identities, UC-2's agent and person): they say what a run must contain for the criterion to be tested, not the steps; the coverage duty is the scope's own hand-off to WP6d.
- UC-21 (a batch signed by one act naming the batch) and UC-22 (a promotion refusing working material) state user-side functions; their means are not named.
- UC-23's third case (a claim unsupported while its figures hold) is the part most likely to need a means WP6f has not designed; the criteria's own note says the miss is a finding for WP6e. The ACE has ruled that it stays.

## 6. Glossary block

- **Append-only:** `git diff 2f24d695..3b6ddcde -- glossary.yaml` shows 34 added lines and no removed line.
- **Well-formed:** `uv run --all-packages python -c "import yaml; ..."` loads the file (86 keys). All 11 terms are present (`persona`, `scenario`, `synthetic user`, `candidate solution`, `data product`, `acceptance criterion`, `finding (user testing)`, `blocking finding`, `disposition`, `pass`, `measure`); a scan found no duplicate top-level key.
- **Consistent with `criteria.md`:** the senses match the document (the criteria's finding, class, disposition, verdict and measure rules); "finding (user testing)" is distinguished from the domain finding as the scope asked. Small point under F-7: the "blocking finding" entry says it "makes the criterion it is recorded against fail", a slight overstatement.
- **Vocabulary check:** `uv run --all-packages python scripts/check_vocabulary.py` exits 0 ("no SCAT, ANT or agentic word in src/byoo (102 terms)"; "imports: none forbidden"). It scans only `src/byoo`, as the scope says.

## 7. Hygiene

- The diff against `2f24d695` touches only `docs/user-testing/criteria.md` and `glossary.yaml`.
- The two commits have no `Co-Authored-By` trailer and no "generated by" line; the files carry no AI attribution.
- No private content: none opened by me; the document cites the practice study by section only and names no vault page, quote or title; the literature review by form only.

## 8. The writer's reported contradictions

All four were correctly put to the ACE and not decided by the writer; all four have since been ruled (the coordinator's note), so the handling is acceptable as to process. Substance, on this head:

| Contradiction | Handling on `3b6ddcde` | Verdict |
|---|---|---|
| **Hosting wording in N-4** (the scope's R-6 lists hosting as non-blocking; amendment 3 later makes hosting first-class) | N-4 narrowed to "the chief engineer's own act of putting a live service on a provider"; B-7 covers an act reachable only locally; UC-4 says provider versus disposable test environment is not decided. S16 shows the two can still collide | needed the ACE; **ruled** (hosting blocking when a hosted run cannot reach its goal). Re-check in the delta |
| **WP8 timing against UC-5** (WP8 finishes after WP6e in amendment 4; UC-5 needs the onboarding in WP6e's loop) | stated at 371 ("tested in WP6e's loop as it stands in each pass"); the version of the onboarding is recorded (E-2) | needed the ACE; **ruled** (WP8's onboarding lands before WP6e's last pass). Re-check in the delta |
| **UC-23's third case** (a claim no longer supported while its figures hold) may not be decidable by any surface | kept with a note that the miss is a finding for WP6e | needed the ACE; **ruled** (kept; what the candidate cannot do becomes a finding with a disposition) |
| **AC-10 deferred** (pairing versioning and migration) | no criterion, a flag to WP6b and WP6f (374) | needed the ACE; **ruled** (becomes a criterion). Re-check in the delta |

## 9. Merge recommendation (first pass, `3b6ddcde`)

Merge `WP6c-U1` after the amendment now being written, **provided it also fixes F-1, F-2, F-3, F-4 and F-5** (wording in D-2 and D-3; no criterion changes), since the scope's "good enough" requires that the sample classification leave no finding undecided. F-6 and F-7 are low and may be fixed in the same pass or accepted. Nothing in the first pass of the deliverable is wrong, and the hygiene, glossary, citation and R-5 checks are clean.

## Re-check of the delta

**Scope:** `git diff 3b6ddcde..c1552de7` (commits `a8c1a327`, `69bb3786`, `37e243d9`, `c1552de7`) touches only `docs/user-testing/criteria.md` and `glossary.yaml`. Read through git from this checkout. Still none opened of any private repository, review content or vault.

### D1. The ACE's four rulings

| Ruling | Where in the new head | Verdict |
|---|---|---|
| **1. Hosting blocking; off the non-blocking list** | B-1 now says "Hosting is first-class ... a hosted run that cannot reach its goal is blocking, including when no hosted instance exists yet"; a disposable test environment suffices, so the chief engineer's provider act does not make it N-4. N-4 drops hosting and the provider act ("hosting is not on this list ... see B-1 and B-7"). B-7 is unchanged. No other text lists hosting as non-blocking (grep). | met. One low point, F-8b below |
| **2. WP8's onboarding lands before WP6e's last pass** | UC-5 (version of the last pass is the one judged); section 4.2 WP6e row (last pass runs on the onboarding WP8 has landed) and WP8 row ("lands before WP6e's last pass ... WP8 finishes after WP6e"). The old "as it stands in each pass" wording is gone (grep) | met |
| **3. UC-23's third case stays; gaps become findings with a disposition** | UC-23's test is unchanged (three cases); the note now reads "All three cases stay. Whatever the candidate cannot do is a finding with a disposition" | met |
| **4. UC-29: pairing versioning and migration** | New UC-29 in 1.9 (statement, test with seven parts, "rests on" AC-10 and the study, "a need, not a design"); the persona table (P5 also applies UC-29; All eleven), counts (29 ids, 32 tests; 32 `####` headings found), section 4.1, hand-offs (WP6d, WP6f, WP6b), the old flag rewritten as a need. E-1 (pairing versions at start and end) and E-4 (hash of each snapshot with its version) were extended to carry it | met (cases below; two low notes) |

### D2. UC-29: PASS and FAIL cases (R-4)

- **PASS:** the instance holds landed data with a signature and a waiver. Revision A (satisfied by the data) is previewed: the records it would change, the findings, what it would refuse, with the state version unchanged. A snapshot is taken at v12 and reads v12. The migration lands whole; the report names the revision, the pairing version 1 then 2 and each changed record with before and after; the signature and waiver are unchanged; returning to the snapshot reproduces the v12 state; the trajectory records the migration with actor, role and justification; the product equals the state. Revision B (data cannot satisfy it) is refused or the offending records are held with a named reason, none dropped.
- **FAIL:** a migration lands with no snapshot before it; or 3 of 40 records are absent after it and the report is silent; or data the revision cannot hold is dropped, not held and named; or the scheme is changed by editing stored content outside the step.
- **Decidable from the evidence?** Yes: E-1 (pairing versions start and end), E-3 (log and reports), E-4 (state, trajectory and snapshot hashes with versions), E-5 (product), E-10 (any statement). Verdict: **decidable**.
- **Low note (F-9):** (iii) asks that returning to the snapshot reproduces the pre-migration state, and (iv) judges the instance after the migration. Both cannot hold on one instance in sequence unless the return is made on a copy or the migration is landed again. WP6d should fix the order in its scenario; the criterion text does not need to change. UC-29's (vi) (the instance states the pairing version it was made under and the one it has) reads as a user-visible fact, not a design, and is consistent with the "need, not a design" line.

### D3. F-1 to F-7 closed or not

| Finding | Closed? | Evidence |
|---|---|---|
| **F-1** no field for statements | **closed** | new E-10: statements by the user, a product reader or the evaluator that a test compares (reason, answer, prediction, refusal meaning, what is outstanding), with who and when; the evaluator's chosen entries, recorded as chosen after the run; the start of a fresh session. Drafting rule 6 now says "including the statements it records (E-10)". Every test I marked (S) is covered by it |
| **F-2** B-2 "taken as right" | **closed** | B-2(a): "what the surface presents, whether or not the user notices it or corrects it"; its example is my S8 (the user notices and re-exports) and is blocking |
| **F-3** B-2's refusal clause | **closed** | B-2(b) is a separate clause: "a refusal that lacks any of what was found, where or required, whether or not the user recovers"; its example is my S10 |
| **F-4** finding that touches no criterion | **closed** | the tie rule: recorded against **none**, allowing only N-4 and N-6, listed for the future-work record (mission D-13) |
| **F-5** no catch-all | **closed, with F-8** | N-6 added, with the transient hosted fault as its example. See F-8 |
| **F-6** B-2 preempts B-5 to B-8 | **closed, with F-8b** | trial order "B-3, B-4, B-5, B-6, B-7, B-8, then B-2, then B-1"; the first to hold is the rule recorded; the examples are cases of their own rule. B-5's example (a second landing replacing the first), B-6's and B-3's now fire their own rule. One exception: F-8b |
| **F-7** class matters only when the test passes | **closed** | V-1 last sentence; the glossary entry now reads "fails the criterion ... whether or not its success test passes" |

### D4. The five undecided samples, re-classed by the new rule, and two new ones

| # | Sample | New classification | Decided? |
|---|---|---|---|
| S4 | An ethnographer asks for a graphical view of the network | recorded against **none**; N-4 (graphical interface). Non-blocking | decided |
| S8 | The product after a landing still shows the earlier version; the user notices and re-exports | B-2(a): blocking, whether or not the user notices. Ties to UC-27 (and UC-1d) | decided |
| S10 | An agent's refusal has kind, found and where but an empty "required"; the agent recovers from the guide | B-2(b): blocking. Ties to UC-24 | decided |
| S16 | No hosted service exists yet, so a first user cannot reach any instance; local works | the trial order reaches **B-7** before B-1 (an act the criteria require is reachable only locally), so B-7 fires; B-1 fires if it works nowhere. Blocking either way. N-4 no longer applies (ruled) | decided in class; the rule id is B-7 or B-1 (F-8b) |
| S17 | A hosted call fails on a transient network fault; the agent retries; it lands; no state depends on it | no B rule holds; N-1 to N-5 do not hold; **N-6** (no success test affected). Non-blocking | decided |
| **S19 (new)** | P3, a scheme revision: a migration lands, 3 of 40 records are gone after it, and the report says "migrated, nothing lost" | B-3, B-4 no; **B-5** (an action loses data outside the step's refusal rules). Blocking. Ties to UC-29 (iv) and UC-26. If the report had said that the 3 were dropped, B-5 still holds: the loss itself is the finding | decided |
| **S20 (new)** | P4, hosted run: the remote client authenticates but cannot land any action because the surface needs a path on the client's machine; the same run works locally | B-3 and B-4 no; B-5, B-6 no; **B-7** (an act the criteria require is reachable only locally). Blocking. Ties to UC-4 (and UC-1b). If it fails in both forms, B-1 fires | decided |

**Tally after the delta:** 20 samples classed; 20 decided; none ambiguous or unclassifiable. All of the first five unresolved are now decided, and S19 and S20 are decided without doubt. The R-6 requirement ("the rule revised until none is undecided") is met on this head.

### D5. Checks repeated on `c1552de7`

- **R-5:** `grep -nE 'src/|\.py|byoo\.[a-z]|--[a-z]' docs/user-testing/criteria.md` returns nothing. (A looser grep for "ttl" matched "settled" in UC-13: a false hit, no Turtle named; no Markdown, Flexo or JSON named.)
- **Blast radius:** `git diff --name-only 2f24d695..c1552de7` lists only `docs/user-testing/criteria.md` and `glossary.yaml`.
- **Glossary:** no removed line against `2f24d695` (34 additions); the file loads as YAML (86 keys); the one entry changed in the delta (`blocking finding`) is consistent with V-1.
- **Evidence fields:** E-1 to E-10 are defined once each and used consistently: UC-17 and UC-18 use E-4's base hash, UC-5 E-2, UC-1c and UC-27 E-5, UC-29 E-1, E-4 and E-10; no criterion cites an undefined E-n.
- **Cites:** all 37 contract and architecture ids still resolve. The new cites `docs/d1-commonality-variability.md` (exists on the branch) and the ACE's "rulings of 19:43" in `WP6c-decisions.md` (the record is on `dev`, not on the branch yet; it resolves on merge).
- **Hygiene:** no AI attribution in the four commits or the files; no private content.

### D6. New findings

- **F-8 (low).** N-6's table row says "no B rule and no N-1 to N-5 rule holds, **and no success test is affected**", but the rule text says that if none holds the finding is N-6 without that condition. A finding that fails a test and fits no rule has no home. Suggested: delete the clause from the row, since V-1 now says a failing test decides the verdict whatever the class.
- **F-8b (low).** In the trial order B-7 comes before B-1, so B-1's new hosted example ("a hosted instance cannot be reached by a client that shares no store") fires B-7 whenever the act works locally, contrary to "the examples are cases of their own rule". Class is unchanged (blocking); only the rule id differs. Suggested: annotate the example "(B-7 if it works locally)".
- **F-9 (low).** UC-29's (iii) and (iv) need an order for the scenario (a note for WP6d, above).

None of these changes a verdict or a criterion.

### D7. Merge recommendation for `WP6c-U1` at `c1552de7`

**Merge.** All four rulings are in; F-1 to F-7 are closed; R-4 (32 of 32 success tests with PASS and FAIL cases), R-6 (20 of 20 samples decided), R-5, R-13 and the glossary checks hold. F-8, F-8b and F-9 are low and need no ACE decision; they may be fixed in the same edit or taken at acceptance. `./scripts/check.sh` was not run here (the PM's gate).
