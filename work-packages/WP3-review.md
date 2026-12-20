# WP3: acceptance review (fresh context)

Reviewer: a fresh-context reviewer, independent of the builders of WP3 (units U1 to U8). Reviewed at `dev` b9b78e72 (all WP3 units merged), in the worktree of branch `WP3-review`. The reviewer never accepts: the ACE records acceptance (WP3-decisions.md, OD-7), and the supervisor accepts by merging the M2 PR. Nothing was repaired during the review.

**Approval of the scope.** Recorded in `WP3-decisions.md` (ACE, under the mandate, Sun 20 Dec 2026 08:15, "Approved as drafted (a718d77)"). The gate is the ACE's by the mandate, so no PR check applies.

## Evidence produced

| Command | Result |
|---|---|
| `uv run python docs/contracts/check.py` | exit 0; 13 lines, all `ok` (parse, R-4, R-5, xref, ids, R-8, R-9, R-10, R-11, R-13 with 37 of 37 cites resolved, R-14, R-15, R-17). `uv run docs/contracts/check.py` (the scope's form) also exits 0 |
| `uv run python docs/contracts/check.py --selftest` | exit 0; 12 fixtures, each fails exactly the check it should (`good` fails nothing) |
| `ruff check`, `ruff format --check` | clean (89 files formatted) |
| `./scripts/check.sh` | exit 0: lint, format, test (1 passed), lock, attribution all pass |
| Own defects on a scratch copy (11, outside `dev`) | 10 caught with the right check: empty needed-by (parse, R-9); a broken instance retargeted so RR-12 has none (R-5); a library name in DC-4 (R-10); a check column changed in a broken instance (R-5); an unresolvable seam id (ids, R-9); needed-by of table B differing from the contract (R-9); a seam dropped from a table B list (R-9); an emptied "Required" cell (R-4); a heading typo in table A (R-8); a duplicated element id (parse). One not caught, by design: a stage word in plain prose (`draft`) is only checked inside code spans (`NAMES_CODE`), see gap G-5 |
| Seam spot-check, 10 ids against scat-tools `ae1ba7d` | X-4 (`ontology/scat.ttl:229-232`), T-050 (`:333-334`), X-30 (`ops/status.py:207-210`), P-31 (`ops/stub.py:35`), X-13 (`checks/problem.py:9-12`), K-021 (`:1-8`), X-42 (`graph.py:543-551`), P-1 (`mcp_server/server.py:63-75`), O-036 (`mcp_server/stage.py:32-45`), completeness stub-silent (`checks/completeness.py:22-45`): all match their D-1 row text |
| ant-rdf spot-check at `d71b34e` | `cli.py:867-878` (flag `--dry-run/--commit`, line 872), `ingest.py:126-130` (review file to `/tmp`), `verify.py:209-214` (Tier-1 waiver refused, exit 2), core ontology `:28-34` (`owl:versionInfo`), `settings.json:12-13`, `CLAUDE.md:63-64`: all match the spike. All 37 cited ranges exist. `git status` of both checkouts is clean (read only) |
| Blast radius, `git log --name-only` of the WP3 commits | Only `docs/contracts/**` (including `fixtures/`, which is `check.py`'s self-test and inside the owned path), `docs/architecture/logical.md`, and `work-packages/board.md` (PM's, allowed). `MISSION.md`, `glossary.yaml`, `AGENTS.md`, `pyproject.toml`, `uv.lock`, `src/`, tests, `docs/d1-*`, WP2/WP4 paths: untouched by any WP3 commit (the wider `dev` diff shows changes to some of these, all from WP2 and WP4 commits) |

## Items

Verdicts: met, partly, not met.

| Item | Verdict | Evidence | Open items |
|---|---|---|---|
| R-1 process contract | met | `process-contract.md`: (a) PC-7 to PC-10 (tuple, only listed transitions, detect advises); (b) PC-1, PC-2 (X_P parts; field listed, name is no evidence); (c) PC-3 to PC-5; (d) PC-14 to PC-16; (e) PC-17 to PC-19 (hypothetical status); (f) PC-11; (g) PC-12, PC-20 to PC-23, PC-26; (h) PC-28, PC-29; (i) PC-30, PC-31. Every row has needed-by and seams (script R-9) | Wording point CC-1 and SP-5 (G-2); the one-stage case (G-3) |
| R-2 domain contract | met | DC-1 to DC-14: types, fields; references and a record with several (DC-4, DC-5); edge types without a chain (DC-6); scopes and identity (DC-7, DC-8); constraints with kind, sense, tier (DC-9, DC-10); completeness as data in three families (DC-11); templates and guidance (DC-12); no process state, no policy (DC-13) | `Siblings` row says it cites none of their ids but DC-9 cites RR-55 and RR-68 (cosmetic, G-8) |
| R-3 coupling form | met | `coupling-constraints.md`: (a) CC-1 default none; (b) CC-2; (c) CC-7; (d) the cross-term table lists rows 1 to 10 and 9a with a home each (row 10 is "none"); (e) CC-10; (f) CC-11. Assignments agree with the scope's expected assignment | Row 10 has no home of the four, only "not a cross term"; the scope's own default says so, accepted |
| R-4 assembly checks | met | `assembly-checks.md`: 3 checks, 20 AX, 70 RR, message form (found, where, required) stated and every RR row filled (script R-4). Examples of the scope all present (RR-1, RR-3, RR-8, RR-12, RR-26 to RR-28, RR-33, RR-42, RR-47 to RR-51, RR-59). Decidable half and per-action half drawn in a table | Defaults to confirm (call C-8); RR-11 may be unreachable (call C-9); RR-69 and RR-70 have no conditions-table row (G-8) |
| R-5 broken instances | met | 72 BI, each in words with one reason; the eight named by the scope are BI-1, BI-13, BI-8, BI-34, BI-43, BI-61, BI-50, BI-28. Script R-5: each RR, AX and check has an instance, and the check column of each BI matches its reason. Read: the descriptions are concrete and each breaks one thing | None |
| R-6 worked examples | met | (a) `coupling-constraints.md`, "Worked example": checked against `scat.ttl:217-263` (five fields `requiredFrom stub`, `description` from `done`) and `completeness.py:22-45` (stub silent, draft warning, done error): the threshold plus a ladder reproduces SCAT, and the "no default threshold" row is declared as a deliberate change. (b) `assembly-checks.md`, "Worked example": Tier-1 refused, Tier-2 waivable with justification and expiry, checked against `verify.py:209-214` and the spike. Both tables map every part to an element and leave none over | Example (a) needs SCAT's constraints declared soft under RR-68 (call C-1) |
| R-7 test pairing in view | met | `coupling-constraints.md` "The test pairing in view (R-7)"; `assembly-checks.md` "Assembly judges form and not policy" (different permission rule accepted; no coupling accepted and checked as two factors) | None |
| R-8 traceability of inputs | met | Table A has rows for every required input (1 to 24), G-1 to G-14, AC-1 to AC-10; the script parses D-1 section 11 itself and checks paths and headings; deferrals carry reason and owner (AC-5 and AC-10, G-6, G-14, inputs 14, 19, 21 to 24) | Table A is complete. Its "Flagged for the ACE" has stale items (G-6) |
| R-9 seams | met | Table B has all 31 PC, 14 DC, 11 CC, 20 AX; script resolves every id in the three D-1 files and compares full seam lists and needed-by to the contracts; `no code seam yet` on PC-27 (and waiver rows) | None |
| R-10 no physical choice | partly | Script passes (grep list; D-5 exempt). By reading, the contracts name no engine, store or format. But `logical.md` "How a criterion enters a study" makes PH-1, PH-8 and PH-9 gates that "exclude" alternatives of TS-3 and TS-4 and gives the studies a 1-to-5 scoring map: this narrows what WP2 may recommend while the same section says the studies "are not obliged to adopt" the criteria | G-1 |
| R-11 glossary senses | met | `glossary.yaml` untouched by any WP3 commit; "Proposed glossary additions" present and last-but-one section (15 terms); hard/soft used in the glossary's sense | Which terms to add is the ACE's (call C-15) |
| R-12 binds nothing WP2 decides | partly | (a) "What the logical level asks of the physical level" has PH-1 to PH-19, each with a "Scored by". (b) Read against TS-1 to TS-4: no contract sentence depends on one alternative. (c) The logical part's own flag 7 says PH-15 to PH-19 "were added after the PM's review of the three studies' criteria", i.e. content of WP2's drafts reached WP3 through the PM (no file of WP2 is cited or touched) | G-1: gates and (c) |
| R-13 G-7 spike | met | `g7-spike.md`: question, method, evidence, finding ("No confirmation record exists", first stated form), implication (PC-26, PC-27 optional), routing; D-1 erratum on the G-7 gap row found and recorded; 37 cites resolved by script and by me; checkout unchanged | None |
| R-14 logical sections | met | `logical.md` has the seven required sections in order (script), seam ties by pointing to table B, no pairing described; SP, MX, CTR, ASM, CPL, IF, PH ids each traced to the mission | Stale flag 2 in its own flagged list (G-6) |
| R-15 mission R-1 and R-2 in view | met | Script R-15 passes; by reading no pairing name appears in the four contracts outside "Worked example" sections and cells citing D-1 rows; permissions, attestation and deciders are declared by the process ontology and enforced by the base's generic mechanism (PC-12, PC-21, PC-22) | The name list is hand-chosen and bare-word only for some terms (G-5) |
| R-16 amendments raised, not built | met | `MISSION.md` unchanged by any WP3 commit; candidates and dispositions are listed below | The ACE records the dispositions (call C-10) |
| R-17 the script runs | met | Ran from the worktree: exit 0, one line per check, standard library only (script R-17 check), `pyproject.toml` and `uv.lock` unchanged by WP3; self-test shows a failing run on each deliberately defective fixture | None |
| D-1 to D-8 delivered | met | Paths as in the scope (all exist); each traced to its goal in its header | None |
| D-9 records | partly | `WP3-decisions.md` holds the scope approval; this file is `WP3-review.md`. Acceptance is not yet recorded, as it should be | The ACE's acceptance quote (verbatim, with the time) |
| Good enough: R-1 to R-17 met with `check.py` output kept | partly | Output kept above. R-10 and R-12 are partly met (G-1) | Fix G-1 or accept it |
| Good enough: table A has no unanswered row | met | See R-8 | None |
| Good enough: each check and each reason has a broken instance | met | See R-5 | None |
| Good enough: both worked examples, no part left over | met | See R-6 | None |
| Good enough: the spike has a finding with implication and routing | met | See R-13 | None |
| Good enough: no open item in `WP3-decisions.md` | met | The file holds one resolved record. The calls in the next section are open in `traceability.md` and need the ACE; they are not recorded as decisions yet | The ACE resolves or defers each call |
| Non-goals touched | none | Blast radius above. No code other than `check.py`; no format, library or engine choice; no WP6 ontology; no instance; no glossary or mission change | None |
| Definition of good (readable by WP5 alone) | judged: met with the calls open | I read each contract against its requirement. The elements are as small as the two pairings allow, except the optional PC-26, PC-27, DC-14 (call C-11). The SCAT and ANT examples read as ordinary use | The calls below change what WP5 builds in four places (C-1, C-5, C-7, C-9) |

## R-10 judgement: does a contract bind anything WP2 decides?

Beyond what the scope lists, only one thing binds: the gates of `logical.md` (PH-1, PH-8, PH-9) and the study scoring map, G-1. The coupling default (OD-8) is held: CC-1 and CPL-1 state the default as absent, ASM-6 accepts a pairing with none and checks two independent factors, and PH-1 asks that X_D be held and checked without X_P.

## Gaps

| ID | Gap | Kind | Disposition for the ACE |
|---|---|---|---|
| G-1 | The gates PH-1, PH-8, PH-9 and the 1-to-5 scoring rule in `logical.md` narrow WP2's choices, against the scope's R-10 and R-12 ("states a criterion, not a choice"), and the contradiction within the section ("not obliged to adopt" against "excludes"). PH-15 to PH-19 came from the PM's review of WP2's studies (R-12(c)) | not met in part | Recommended: fix before acceptance (small): reword the gates as criteria a study scores, with the exclusion left to the studies' own records, and keep the scoring map out of D-6. Or accept as a recorded call |
| G-2 | CC-1 ("declaring a coupling is the only way a status can change what is valid") and SP-5, CPL-1 are false as worded: PC-14 and PC-15 let a status change which actions are admitted (traceability flag 15) | defect in the contracts | Fix before acceptance (one clause in three places) |
| G-3 | A one-stage pairing with no transition is rejected by RR-3 though PC-7 allows it (flag 6) | inconsistency | Call C-5 |
| G-4 | `RR-11` and BI-12 presume a field the PC-8 tuple does not have (flag 10) | inconsistency | Call C-9 |
| G-5 | R-15's name list in `check.py` is hand-chosen, with the common words (`draft`, `done`, `plan`, `code`) matched only in code spans, so a stage word in plain prose escapes (my defect D4). The scope said the terms of D-1's classification | observation | Accept as is: manual reading found no leak. Or follow-up: derive the list from the classification file |
| G-6 | Stale text: `traceability.md` "Flagged for the ACE" items 18 to 20 describe defects U8 has since fixed; items 1 repeats "left to D-4" in places that now cite RR-55; `logical.md` flagged point 2 says `traceability.md` does not exist | observation | Accept as is, or clean with the fixes of G-1 and G-2 |
| G-7 | Acceptance is not recorded and the `INDEX.md` row waits for it | not yet | The ACE records, at acceptance |
| G-8 | Cosmetic: DC `Siblings` row claim; no conditions table in the domain contract; RR-69 and RR-70 have no row in the process contract's conditions table (flags 20 and 21) | observation | Accept as is |

## The calls the contracts need (traceability.md "Flagged for the ACE", de-duplicated)

Each has a recommended default; the consequence is what changes if the ACE chooses otherwise.

| Call | Question | Recommended default | Consequence of the alternative |
|---|---|---|---|
| C-1 | Hard against blocking (DC-9, CC-4, RR-55, RR-68; flags 1 and 2). Which constraints bound X | Confirm RR-55 and RR-68 as written. SCAT declares the constraints that follow status as soft (its errors can stand on a page, and its writes are not refused for them; the move to the top status is a guard). Then update the three places that say "left to D-4" | Reading hard and blocking as one thing in both directions makes SCAT's status-following errors hard, so the base would refuse every write that leaves an error standing, which SCAT does not do |
| C-2 | What "blocks" means for a soft finding (PC-28, MX-6; flag 3) | State in PC-28 that a blocking soft finding refuses nothing by itself and gates only through a guard (PC-18) | Otherwise tests for WP5 cannot say what a blocking tier does |
| C-3 | The base owns reading and moving the stage (PC-7; D-1 section 12.2; flag 4) | Confirm | If the pairing owned them, the stage mechanism moves out of the base and MX-10 and the interfaces change |
| C-4 | Where an ANT batch's states live (PC-3, PC-7, PC-8, G-6; flag 5) | The contracts say both readings are allowed (batch as stages: one batch at a time; batch as a status-bearing record: concurrent) and WP6 chooses | Holding only the stage reading forbids concurrent batches; only the record reading changes the process worked example |
| C-5 | A one-stage pairing against RR-3 (flag 6) | RR-3 applies only when at least one transition is declared | Otherwise PC-7's "one stage or none" is false |
| C-6 | Plan mode and the trajectory (MX-9, PC-30; flag 7) | A plan run is not a step of the trajectory; whether the review artefact is kept is the pairing's declaration; add it to PC-30 | Keeping every plan run grows the trajectory with actions that changed nothing |
| C-7 | A refusal of a trial copy outside X has no kind (PC-25; flag 8) | Add a tenth kind, "outside the state space", reported as the findings | Tests can still not name the kind of the commonest refusal |
| C-8 | Assembly defaults: check 3 runs only after checks 1 and 2 accept; closure split in two halves; RR-10 placed in check 1 (flag 9) | Confirm all three | Closure entirely per action drops AX-20 and moves its reasons to WP5 tests; RR-10 in check 3 changes only the report |
| C-9 | RR-11 and BI-12 may be unreachable (flag 10) | Make the invariant a base test (WP5) and withdraw RR-11 and BI-12 unless a pairing can state "applied automatically" | Adding the field to the PC-8 tuple makes the tuple larger for a case no pairing needs |
| C-10 | Amendment candidates (flag 12; see below) | Record AC-1, AC-2, AC-3, AC-6, AC-7, AC-8, AC-9 as accepted into the contracts, AC-4 as no amendment | Unrecorded, the mission and the contracts disagree on record |
| C-11 | Elements neither pairing needs: PC-26 (ANT's use open), PC-27, DC-14 (flag 13) | Keep as optional, with the spike as reason | Dropping them removes the signature from SCAT's stage move too (PC-26 is used by SCAT), so only PC-27 and DC-14 are droppable |
| C-12 | `front-ends gate nothing` (IF-4) has no PC element (flag 11) | No element, no amendment; a WP5 test and a WP2 criterion | As an element it is a mission R-10 amendment candidate |
| C-13 | Open points of the domain contract: written-form rules, layer adjacency (flag 14) | Defer to WP5 and its oracle | Adding a constraint kind now builds on an unshown need |
| C-14 | Erratum in the D-1 G-7 row (flag 16) | Correct at the next D-1 revision | None for the contracts |
| C-15 | Glossary additions (flag 17) | Add those the logical part uses (finding, refusal, trial copy, tier, scope, waiver, review artefact, process record); the rest stay local to the contracts | The documents then use terms the glossary lacks |
| C-16 | G-1, G-2 above | Fix before acceptance | Accepting leaves the contracts contradicting themselves in one sentence and WP2 narrowed |

## Amendment candidates for the mission (R-10), with disposition status

| Candidate | Need | Evidence | Mission item touched | Disposition now |
|---|---|---|---|---|
| AC-1 | records with several typed references | DC-5, G-1 | mission G2, D-2, R-5 | adopted in the contracts; the ACE's record is missing (C-10) |
| AC-2 | edge types without a layer chain | DC-6, G-2 | G2, D-2 | adopted; record missing |
| AC-3 | scopes and identity across them | DC-7, DC-8 | G2, D-2 | adopted; record missing |
| AC-4 | waiver as a coupling | CC-10: held as a report filter | R-11 | no amendment, by the ACE's reading; the reading holds in CC-10 |
| AC-5 | an item asserted by records, with who | CC-6 carries only the aggregate | D-2 | deferred to WP5 (owner the ACE); raised only if WP5 needs an element |
| AC-6 | tiered severity as a constraint property | DC-9, PC-28 | G2, R-3 | adopted; record missing |
| AC-7 | permissions with an enforcement mode, an optional signature | PC-22, PC-26 | G2, R-2 | adopted; record missing |
| AC-8 | plan mode and atomic apply | PC-30, PC-31 | G2, D-3 | adopted; record missing |
| AC-9 | which fields are X_P is declared | PC-2, DC-13 | G2, R-1 | adopted; record missing |
| AC-10 | domain change as a governed action | direction | non-goal | deferred to `notes/directions/` |
| New (this review) | none beyond the above. Two contract changes arise that are not mission amendments: a tenth refusal kind (C-7) and a missing element for "front-ends gate nothing" (C-12) | `traceability.md` flags 8 and 11 | none | the ACE's calls |

`MISSION.md` was not changed.

## Recommendation

Recommend acceptance with the listed gaps noted, after G-1 and G-2 are fixed (both small, both in documents already in the package). G-3 to G-8 are accepted as is or follow the calls above. The checks pass; the reading finds the contracts complete against R-1 to R-9 and R-13 to R-17 and the two worked examples verified against the code. R-10 and R-12 are partly met only by the gates in `logical.md`. Acceptance is the ACE's act, recorded verbatim with the time in `WP3-decisions.md`; the supervisor accepts by merging the M2 PR. If a gap is to be fixed, the whole review is rerun.
