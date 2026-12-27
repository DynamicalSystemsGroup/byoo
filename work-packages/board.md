# Board
State values: `todo`, `active`, `built` (written, reviewed or awaiting review or gate), `review`, `merged`, `accepted`, `absorbed`, `blocked`. One row per unit of work. Updated by the PM.
| Unit | Agent | Branch | State | Waits on | Done |
|---|---|---|---|---|---|
| WP0 | ACE (PM: pm agent) | dev | accepted | WP0-U1, WP0-U2, WP0-U3 | accepted; M1 merged to main 2026-12-20 (9e2f2496) (INDEX.md) |
| WP0-U1 | Python developer | WP0-U1 | merged | | its deliverables committed on its branch and checked |
| WP0-U2 | release engineer | WP0-U2 | merged | | D-4 and D-5 committed; R-7 and R-8 checks pasted |
| WP0-U3 | technical writer | WP0-U3 | merged | | its deliverables committed on its branch and checked |
| WP1 | ACE (PM: pm agent) | dev | accepted | WP1-U1 to U6, then U7 (checks), U8 (record) | accepted; M1 merged to main 2026-12-20 (9e2f2496) (INDEX.md) |
| WP1-U1 | ontology designer | WP1-U1 | merged | | rows for src/scat_tools top level and guides |
| WP1-U2 | ontology designer | WP1-U2 | merged | | rows for checks/ |
| WP1-U3 | ontology designer | WP1-U3 | merged | | rows for mcp_server/ and ops/ |
| WP1-U4 | ontology designer | WP1-U4 | merged | | rows for scat.ttl, lifecycle, contracts |
| WP1-U5 | systems analyst | WP1-U5 | merged | | coupling and policy inventories |
| WP1-U6 | ontology engineer | WP1-U6 | merged | | ANT gaps, narrative, K1-K7, prior-art questions |
| WP1-U7 | test engineer | WP1-U7 | merged | | check scripts and assembly |
| WP1-U8 | technical writer | WP1-U8 | merged | | the D-1 record |
| WP2 | ACE (PM: pm agent) | dev | merged | accepted by the ACE; merged to main with M2 (dc76a3c8) | WP2 R-1..R-17 and WP2-review.md; the ACE's decisions TS-1, TS-2/4, TS-3 |
| WP2-U4a | Python developer / test engineer | WP2-U4a | merged | | tradelib.py, check_studies.py, fixtures |
| WP2-U1 | trade analyst | WP2-U1 | merged | | TS-1 study |
| WP2-U2 | trade analyst | WP2-U2 | merged | | TS-2/TS-4 study (mission D-6) |
| WP2-U3 | trade analyst | WP2-U3 | merged | | TS-3 study |
| WP2-U4b | systems engineer | WP2-U4b | merged | | joint-consistency, README index |
| WP3 | ACE (PM: pm agent) | dev | merged | accepted by the ACE; merged to main with M2 (dc76a3c8) | WP3 R-1..R-17 |
| WP3-U1 | ontology designer | WP3-U1 | merged | | process contract |
| WP3-U2 | ontology designer | WP3-U2 | merged | | domain contract |
| WP3-U3 | ontology designer | WP3-U3 | merged | | coupling-constraint form |
| WP3-U4 | ontology designer | WP3-U4 | merged | | assembly checks |
| WP3-U5 | systems analyst | WP3-U5 | merged | | G-7 spike |
| WP3-U6 | systems architect | WP3-U6 | merged | | logical.md |
| WP3-U7 | integrator | WP3-U7 | merged | | traceability.md, check.py, review draft |
| WP4 | ACE (PM: pm agent) | dev | merged | accepted by the ACE; merged to main with M2 (dc76a3c8) | WP4 R-1..R-13 and WP4-review.md |
| WP4-U1 | release engineer | WP4-U1 | merged | | import, wiring, baseline |
| WP4-U2 | release engineer | WP4-U2 | merged | | CI count rule (environment skips) |
| WP3-U8 | technical writer | WP3-U8 | merged | | check.py defects fixed |
| WP3-U9 | technical writer | WP3-U9 | merged | | review gaps G-1, G-2 |
| WP4-F1 | release engineer | WP4-F1 | merged | | skips pinned per platform; contracts check in the fast tier; reviewer ran --full (5741 passed, 26 skipped) |
| WP2b | ACE (PM: pm agent) | dev | merged | accepted by the ACE (01f41430); D-6 decided (iv-a); merged to main with M2 (dc76a3c8) | spike units U1 to U5 merged; WP2b-review.md |
| WP5a | ACE (PM: pm agent) | dev | merged | accepted by the ACE (209a288c); merged to main with M2 (dc76a3c8) | process carve-out; U1 to U7 merged; baseline 5746/26/5772 |
| WP5b | ACE (PM: pm agent) | dev | merged | accepted by the ACE (6aa27be6); merged to main with M2 (dc76a3c8) | domain carve-out; U0 to U7 merged |
| WP5a-U1 | Python developer | WP5a-U1 | merged | | wiring, skeleton, process structures, ports |
| WP5a-U2 | Python developer | WP5a-U2 | merged | | stage engine (ACE ran review and gate; baseline +4) |
| WP5a-U3 | Python developer | WP5a-U3 | merged | ACE's gate (rebased onto dev; baseline +2 rule) | status set and seam |
| WP5a-U4 | Python developer | WP5a-U4 | merged | | admissibility table, exemptions, always-open set |
| WP5b-U0 | Python developer | WP5b-U0 | merged | | domain skeleton, pySHACL pin |
| WP5b-U1 | ontology engineer | WP5b-U1 | merged | | D-1 classification and script |
| WP5b-U2 | Python developer | WP5b-U2 | merged | | loader and tbox facade |
| WP5b-U3 | Python developer | WP5b-U3 | merged | | registry, runner, rules as data |
| WP5b-U4 | Python developer | WP5b-U4 | merged | two minor fixes from the review | conformance adapter, 23 of 31 rules proven as shapes |
| WP5b-U5 | Python developer | WP5b-U5 | merged | | guidance and role-voice split |
| WP5b-U6 | systems analyst | WP5b-U6 | merged | | status-reader locator (ACE ran review and gate) |
| WP2b-U1..U5 | researchers and engineers | WP2b-U1..U5 | merged | | converter prototype, measures, readout |
| WP5c | ACE (PM: PM4 session) | dev | merged | accepted by the ACE (9508d764; the final `--full` pasted in WP5c-review.md); merged to main with M2 (dc76a3c8) | coupling, tiers, assembly, test pairings, R-11 checks; WP5c-review.md written (22 met, 8 met with note) |
| WP5c-U0 | systems analyst / test engineer | WP5c-U0 | merged | | build map, golden captures |
| WP5c-U1 | Python developer | WP5c-U1 | merged | | tiers, waivers, ledger interface |
| WP5c-U2 | Python developer | WP5c-U2 | merged | | coupling form, evaluator |
| WP5c-U7 | Python developer | WP5c-U7 | merged | | completeness checkers |
| WP5c-U8 | Python developer | WP5c-U8 | merged | | assembly reason type, check 2 |
| WP5c-U12 | test engineer | WP5c-U12 | merged |  | R-11 independence checks (R-28, R-29) |
| WP5d | ACE (PM: PM4 session) | dev | merged | accepted by the ACE (96caa337; the final `--full` pasted in WP5d-review.md); merged to main with M2 (dc76a3c8) | records store, export, SCAT adoption; U1 to U10 merged |
| WP5d-U0 | technical writer | WP5d-U0 | merged | | five glossary terms |
| WP5d-U1 | prototype engineer | WP5d-U1 | merged | | end-to-end prototype, readout |
| WP5d-U2 | Python developer | WP5d-U2 | merged |  | deterministic export; ordinal tests added |
| WP5e | ACE (PM: PM4 session) | dev | merged | accepted by the ACE (9508d764; the final `--full` pasted in WP5e-review.md); merged to main with M2 (dc76a3c8) | the 31 rules as plain shapes over loader facts (23 judging, 4 with loader facts, 4 relays); real-loader differential; declared exceptions |
| WP3-F1 | Python test engineer | WP3-F1 | merged | | R-11 accepts a term proposed or adopted |
| WP5c-U3 | Python developer | WP5c-U3 | merged |  | derived aggregate (CC-6); merged-tree --full green, SCAT equals baseline |
| WP5c-U4 | Python developer | WP5c-U4 | merged |  | SCAT adopts thresholds and ladders; review PASS, narrow re-review PASS, --full green (5747/26/5773, +1 guard case for coupling.py) |
| WP5c-U9 | Python developer | WP5c-U9 | merged | RR-67 and RR-60 aggregation half in U9b | check 3, tier half of check 1 |
| WP5e-U2 | ontology engineer | WP5e-U2 | merged |  | the eight rules classified by run (as re-scoped: the eight are 4 judging with loader facts and 4 relays, 23 judging in all; no form) |
| WP5a-U5 | Python developer | WP5a-U5 | merged | | done refusal, roles, permissions |
| WP5a-U6 | Python developer | WP5a-U6 | merged | | vocabulary script, process assembly, trace test |
| WP5a-U7 | Python developer / writer | WP5a-U7 | merged | | cleanup, glossary block, WP5a-review.md |
| WP5b-U7 | acceptance reviewer | WP5b-U7 | merged | | WP5b-review.md |
| WP5a-F1 | release engineer | WP5a-F1 | merged | | fresh-checkout fix: root tests run with --all-packages |
| WP5c-F1 | Python developer | WP5c-F1 | merged | | fix forward: coupling names the vocabulary check flags (dev fast check red) |
| WP5d-U3 | trade analyst | WP5d-U3 | merged |  | TS-5 decided (L3, W1, I4) |
| WP3-F2 | technical writer | WP3-F2 | merged | | refusal in glossary.yaml |
| WP5b-F1 | Python test engineer | WP5b-F1 | merged | | guard word rule on data files |
| WP5c-U13 | test engineer | WP5c-U13 | merged | SCAT clause enabled by U4 (runs under BYOO_FULL) | R-11 with a coupling (R-30) |
| WP5d-U4 | Python developer | WP5d-U4 | merged |  | records core, L3, W1, ledger order (at, id); two reviews, --full green |
| WP5c-U9b | Python developer | WP5c-U9b | merged |  | RR-67/RR-60 aggregation-half tests, BI-76; second commit checked by the PM (reviewer saw the content), ACE OK |
| WP5c-F2 | release engineer | WP5c-F2 | merged |  | check.sh --full exports BYOO_FULL=1 |
| WP5c-F3 | Python test engineer | WP5c-F3 | merged |  | ledger order is (at, id) in the contract; fresh review PASS, --full green |
| WP5e-U6a | Python developer | WP5e-U6a | merged |  | real-loader adapter and differential (gated with BYOO_FULL) |
| WP5c-U5 | Python developer | WP5c-U5 | merged | | SCAT adopts the hypothetical status; review PASS, --full green |
| WP5d-U5 | Python developer | WP5d-U5 | merged | | reconciliation, port, combined read; L3 trigger measured (does not fire); two reviews, --full green |
| WP5e-U5 | Python developer | WP5e-U5 | merged | | loader facts L7-L13, the eight shapes proven equal to SCAT; split 23/4/4; review PASS, --full green |
| WP5d-F1 | Python developer | WP5d-F1 | merged | | the store follows carries renamings; carried-away name refused NOT_ADMISSIBLE; review PASS, --full green |
| WP5c-U6 | Python developer | WP5c-U6 | merged | | F10 fix texts and three status literals are pairing data; review PASS, --full green |
| WP5d-U6 | Python developer | WP5d-U6 | merged | | records command, init marker, reference doc; fresh review plus two narrow checks PASS, --full green |
| WP5e-U6b | test engineer | WP5e-U6b | merged | | adapter states L7-L13, replay of all 31, test_loader_facts; fresh review PASS |
| WP5d-F2 | Python developer | WP5d-F2 | merged | | status change names `from` (from-missing, from-not-head); no auto-fill; fork rule; review PASS, --full green |
| WP5c-U10 | Python developer | WP5c-U10 | merged | | composing entry, one reason type, SCAT's pairing bundle (31 rules), test pairing, worked examples; declared exceptions; defect (filter and relax) caught at review and fixed; --full green 5748/26/5774 |
| WP5d-U7 | Python developer | WP5d-U7 | merged | | SCAT adoption of the records store (adapter, adoption, write path, conflict markers); review PASS, --full green 5749/26/5775 |
| WP5e-F1 | ontology engineer | WP5e-F1 | merged | | 11 bridged rules judged against DC-10: 0 map; declared exceptions stand (ACE); --full green |
| WP5c-U14 | test engineer | WP5c-U14 | merged | | trace test (R-25) and element names (merge 15490688) |
| WP5c-F4 | Python developer | WP5c-F4 | merged | | remaining literal status reads in SCAT source follow the process instance; output byte-identical |
| WP5c-U15 | test engineer | WP5c-U15 | merged | | stronger no-coupling probe and static scan (U12 F1, F2, F5) |
| WP5c-U11 | technical writer | WP5c-U11 | merged | | WP5c review package and glossary block |
| WP5c-F5 | Python developer | WP5c-F5 | merged | | each declared exception shows its own reason per rule in the assembly outcome (RR-41 per rule) |
| WP5c-U16 | test engineer | WP5c-U16 | merged | | two-status-type fixture; the guard on a status of another type (CC-5, PC-19) |
| WP5d-U8 | Python developer | WP5d-U8 | merged | | SCAT's one new check (SCAT-RECORDS); baseline 5757/26/5783 (merge 9508d764) |
| WP5d-U10 | test engineer | WP5d-U10 | merged | | R-11 on SCAT real vaults, two real-vault clones, a raw marker as status |
| WP5d-U9 | technical writer | WP5d-U9 | merged | | the WP5d review package (R-19 carries the final --full on dev 9508d764) |
| WP5e-U8 | technical writer | WP5e-U8 | merged | | WP5e review package (merge 424a163c) |
| M2 tidiness | technical writer | M2-T1456 | merged | | merge df544396; the reviewer found no defects |
| M2 PR | ACE | milestone/m2 | merged | | PR #2 merged into main by the chief engineer 2026-12-21 (dc76a3c8); branch milestone/m2 kept for now |
| WP5f | ACE (PM: PM4 session) | dev | accepted |  | ACCEPTED by the ACE 2026-12-21 at 0468ff6e (INDEX.md); signatures, plan mode, atomic apply, locality |
| WP5f-U0 | technical writer | WP5f-U0 | merged | | contract amendments: PC-32, DC-15, DC-16, RR-76 to RR-79, BI-79 to BI-82, tenth kind DECLARATION_UNMET; review PASS x3, --full green (merge 62b856f1) |
| WP5f-U1 | test engineer | WP5f-U1 | merged | | the three shapes and their conformance test (R-5); 18 passed, 8 skipped until U2/U3 (skip ids in docs/mechanics/shapes.md); review PASS twice, --full green (merge 1beab82e) |
| WP5f-U4 | ontology engineer, test engineer | WP5f-U4 | merged | | locality per rule (9 record, 18 neighbourhood, 5 global), equivalence with 34 break seeds and 18 neighbour seeds, RR-79 refusal at load; review PASS x2, --full green |
| WP5f-U6 | Python developer | WP5f-U6 | merged | | the agentic word list in the vocabulary check (R-15); review PASS, --full green (baseline 5757/26/5783) |
| WP5f-U2 | Python developer | WP5f-U2 | merged | | action declaration, attachments, RR-23/8/76/77, tenth refusal kind, SCAT instance declarations (status changes only); review PASS, --full green |
| WP5f-C1 | technical writer | WP5f-C1 | merged | | contract wording: malformed locality refused at registry load; DC-16 by kind and id |
| WP5f-U3 | Python developer | WP5f-U3 | merged | | the step: trial, land, trajectory; DC-16; STATE_CHANGED; named-record admissibility; zero skips in tests/mechanics; review PASS x3, --full green |
| WP5f-C2 | technical writer | WP5f-C2 | merged | | RR-25 names an attachment requirement |
| WP5f-C3 | technical writer | WP5f-C3 | merged | | STATE_CHANGED under PC-31 (ACE) |
| WP5f-U7 | test engineer | WP5f-U7 | merged | review PASS x2; combined --full gate OK (rc=0, root 2393, SCAT 5757/26/5783) | SCAT merge/rename equality test (on the unreplaced instance), WP5f-review.md, glossary block; first review PASS |
| WP5f-U8 | ontology engineer | WP5f-U8 | merged | combined --full gate with U7 OK (rc=0, root 2393, SCAT 5757/26/5783) | SCAT instance: written record types for all twelve writing actions; review PASS; 69 tests incl. merge/rename trials through the step |
| WP6 | ACE (PM: PM4) | dev | accepted | | accepted by the ACE at ebf254db (3985d095); his --full with the clone set: rc 0, root 2888 passed, 0 skipped, SCAT at the baseline |
| WP6-U0 | data engineer | WP6-U0 | merged | | merge 813b7a2c: snapshot incl. koi (15 files), inverted guard, manifest and notices; gate OK (SCAT 5757/26/5783), narrow re-review PASS |
| WP6-U1 | ontology engineer | WP6-U1 | merged | | merge 1489d0ba: ANT domain entry, alignment table (101 rows), oracle equal to ant-rdf on hotel-keys and koi, DC-14 rows; gate OK (SCAT 5757/26/5783); review PASS after F-1..F-3 closed |
| WP6-U2 | Python developer | WP6-U2 | merged | | merge 3d9f2420: light process entry, attributes, light shape on the entry, PC-27 row; gate OK, review PASS (27 mutants killed) |
| WP6-U3 | developer | WP6-U1b | merged | | merged 7f1a3dff on gate OK (with the N-11 fix and the edit_record killing test) |
| WP6-U4 | test engineer | WP6-U4 | merged | | merged d123fa71 on --full gate OK (base 990b7547) and a fast check on the merged tree; review PASS (R-12 met; N-15 carried) |
| WP6-U5 | developer | WP6-U5 | merged | | merged f4448091; gate OK on an older base, accepted for this case by the ACE; U4 gate covers the combination |
| WP6-U6 | test engineer, fresh reviewer | WP6-U6 | merged | | merged 389113a7: review PASS (3 wording fixes), needs table of 17 rows; dropped-escape mutant run and red; fast check rc 0 |
| WP6c | ACE (PM: pm agent) | dev | merged | | ACCEPTED by the ACE at 2db20664 (b1eb85f7); leftovers: F-8, F-8b to WP6e (first edit of the finding rule), F-9 (UC-29 restore/migrate order) to WP6d |
| WP6c-U1 | technical writer | WP6c-U1 | merged | | merge 08fb7f41: criteria.md (29 criteria) and the glossary block |
| WP6c-U2 | reviewer | WP6c-U2 | merged | | merge 7ec8852c: WP6c-review.md (20 samples decided; F-1..F-7 closed; F-8, F-8b, F-9 low) |
| WP6d | ACE (PM: pm agent) | dev | accepted | WP6d-U1, WP6d-U2 | scope APPROVED (445dadfd; merged fe67f3b3); personas, scenarios, protocol written and reviewed; fast check.sh gate |
| WP6d-U1 | technical writer | WP6d-U1 | done | | merged f135433a (fast check rc 0); review and re-review closed F-1..F-13 and N-1 |
| WP6d-U2 | reviewer | WP6d-U2 | done | | merged f135433a; WP6d-review.md with the re-review |
| WP6f | ACE (PM: pm agent) | dev | active | WP6f-U0..U2 (studies), then the ACE decision gate, U3 design note, then code units U4..U12 | scope APPROVED (4ff5e725; merged aefb4d19); studies and design done; code units U4..U12 merged; the operating-surface hardening units (U12c, U12d, U13 stack, U15, U16, U17, U13-8, U14, U11b) are in flight: see their rows; acceptance after they merge |
| WP6f-U2 | trade analyst | WP6f-U2 | merged | | merged 234ae76c (fast check rc 0); studies decided by the ACE at the 22:15 gate |
| WP6f-U3 | systems architect | WP6f-U3 | merged | | merged 77691eea (fast check rc 0); design note and needs SN-1..SN-14; OP-1..OP-13 and defaults U3-1..U3-29 ruled by the ACE |
| WP6f-U4 | developer | WP6f-U4 | merged | | merged aee03009 on --full gate OK (base d123fa71), review PASS + fix round re-check PASS, ACE approved the uv.lock member |
| WP6f-U5 | developer | WP6f-U5 | merged | | gate #1 with U6 and U7 (--full rc 0; U5 final 946d22c1 stands on the ACE pre-ruling plus fast check and BYOO_FULL=1 tests/surface); git store, concurrency, outside changes |
| WP6f-U6 | developer | WP6f-U6 | merged | | gate #1; snapshot, return, migrate |
| WP6f-U7 | developer | WP6f-U7 | merged | | gate #1; sets, flags, promote, staleness |
| WP6-U5b | developer | WP6-U5b | merged | | merged 2c3cd559 on reviewer PASS (9/10 mutants; the dropped-escape survivor has a killing test, mutant run left to WP6-U6) and a fast check |
| WP6f-U1 | trade analyst | WP6f-U1 | merged | | merged 234ae76c (fast check rc 0); studies decided by the ACE at the 22:15 gate |
| WP6f-U0 | trade analyst | WP6f-U0 | merged | | merged 234ae76c (fast check rc 0); studies decided by the ACE at the 22:15 gate |
| WP7 | ACE (PM: pm agent) | | todo | WP6e, WP8 | the architecture note; takes the findings into account; D-8 closed; gains D-13, the ranked recommended future work (amendment 4) |
| WP8 | ACE (PM: pm agent) | | active | WP6f (onboarding lands before WP6e's last pass, which tests it); finishes after WP6e | onboarding, documentation, release readiness (amendment 4, amended 21 Dec: the onboarding lands before WP6e's last pass); scope drafted alongside WP6f; publishing stays with the chief engineer; scat-tools has no licence file (matters only at release); units W-A, W-A2, W-A3, W-B1 merged (rows below) |
| WP6e | ACE (PM: pm agent) | | todo | WP6b, WP6d, WP6f | refinement on the candidate solution until the criteria are met (amendment 2) |
| WP6-U6b | developer | WP6-U6b | merged | | merged b235e3b7: the ant-rdf clone path read from BYOO_ANT_RDF_CLONE (tests skip when unset); fast check rc 0 |
| WP6f-U8 | developer | WP6f-U8 | merged | | gate #2 (with U9, A3); MCP adapter; uv.lock/pyproject approved; code-before-tests breach recorded, red-first killing tests added |
| WP6f-U9 | developer | WP6f-U9 | merged | | gate #2; command line |
| WP6f-U10 | developer | WP6f-U10 | merged | | merged ab3a57a1 on gate #3a (--full rc 0, SCAT 5757/26/5783); export after-write observer; the Watched wrapper dropped for U4b's hook |
| WP6f-U4b | developer | WP6f-U4b | merged | | merged 23461b21 on gate #3a; wiring, after-write hook, bundle adapter, SN-17..SN-21; form-clash refusal |
| WP6b-1 | ACE (PM: pm agent) | | active | A0-A4 merged (A0 readings, A1 TS-B1 C, A2 TS-B2 X2, A3 N-11, A4 contract text); A5, A6 built or running; A9 started; A7 after A6; A8 after A6, A7; A6b (switch on RR-85 and the step route, ANT adopts) proposed; A10 last | base, contracts and studies: A0-A9, A11, A6c-1, A6c-2a/2b, A8 merged; A6c-2c, A8b built; A13 running; A6c-2d..2g, A6c-3, A14, A10 to do (rows below) |
| WP6b-2 | ACE (PM: pm agent) | | todo | WP6b-1 accepted | entries, registries, matrix (B0-B5) |
| WP6b-A5 | developer | WP6b-A5 | merged | | gate #4 (merge 20fb02ce); declarations: names, versions, four attributes, RR-80..RR-84 |
| WP6b-A6 | developer | WP6b-A6 | merged | | gate #4; waiver route with tier match (PC-22 step side) |
| WP6b-A9 | developer | WP6b-A9 | merged | | gate #4; region route with a base checker (N-15) |
| WP6b-A6b | developer | WP6b-A6b | merged | | gate #4; RR-85 on, route in the step, PC-13, ANT tier-2 as a waiver rule, desk bypass closed, RegionJudge wired, kits to RR-80/84/85; second rule at one tier refused |
| WP6f-U11 | developer | WP6f-U11 | merged | | gate #4; deploy definitions, disposable environment, readiness record (17 steps, his acts) |
| WP8-W-A | release engineer | WP8-WA | merged | | gate #4; per-member licences, imports, versions 0.1.0, sdist trim, byoo-ant rename; ACE approved the pyproject/lock diff |
| WP8-W-B1 | technical writer | WP8-WB1 | merged | | gate #4; reference generator and docs/reference (R-6) |
| WP6b-A7 | developer | WP6b-A7 | merged | | merge cc662584 on a partial re-gate (ACE, cdc3356f): BYOO_FULL test file 1638 passed, SCAT 5757/26/5783, fast check rc 0 (the first --full gate #6a failed on a NaN equality in the test's own sweep, fixed test-only at d48ce945); typed attachment content SN-19; A6c cases 1 to 9 in its README |
| WP6b-A11 | developer | WP6b-A11 | merged | | merge 6bb9ccf0 on gate #5b (--full rc 0, SCAT 5757/26/5783); N-5 a reference's target is one or more type names; `existence = elsewhere` (RR-86 to RR-88); ANT blank literal AD-3; the unbounded echo and a >4300-digit int / 100000-deep list in finding text go to A6c |
| WP6f-U12 | developer | WP6f-U12 | merged | merged to dev e975ac48 with A8: partial re-gate (ACE, 46565cb5): gate9 7223 root tests passed bar one U12 test (torn-refs flake, wall clock: fixed in the test, clock seam, 4 tests); SCAT 5757/26/5783 rc=0; fast check rc=0; torn_refs x3 rc=0 | review of 4297c0fa not clean; the round-6 hardening moved to U12c, the echoes to U15 |
| U12-R10 | developer | WP6f-U12 | merged (fixed without timing, 63af6108; stale row corrected 23 Dec 16:05) | | defect found in merged work (the git store's reader took the instant between a landing's two ref moves as an outside change, once, under load; `test_R10_a_reader_pinning...`): fixed test first with no timing-dependent fix (ACE) in U12 round 5 |
| WP6f-U13 | developer | WP6f-U13 | absorbed | into the stack U13-2 .. U13-7 (ACE slice plan) | the seventh review of d2452982 was not clean; the unit was re-cut into the six-slice stack; branch WP6f-U13 is a read-only reference (delete after the stack merges) |
| WP6f-U13-1 | developer | | merged | merged to dev (150e5842): full gate8 on b3b372bb plus the slice, rc 0, SCAT 5757/26/5783 equals the baseline; re-gate rule: records only since b3b372bb (ACE, decisions/driver-log/briefs/board only, each scanned before its push); the fast check on the merged tree was stopped by the PM at 23 percent on the ACE's order | identity: oidc.py, identity.py, the dependency commit (about 460 source lines); test_oidc |
| WP6f-U13-2 | developer | | merged | U13-1 merged | merged to dev (quick shards on dev+U13-2 rc=0, 8546 ids equal; tests/surface BYOO_FULL=1 2116 passed rc=0); U13-3..7 follow as one stack head after the merge-forward |
| WP6f-U13-3 | developer | | merged | | merged into dev (gate g19, 23 Dec: dev 000594cf); stack head c1a5b1e5 |
| WP6f-U13-4 | developer | | merged | | merged into dev (gate g19, 23 Dec: dev 000594cf); stack head c1a5b1e5 |
| WP6f-U13-5 | developer | | merged | | merged into dev (gate g19, 23 Dec: dev 000594cf); stack head c1a5b1e5 |
| WP6f-U13-6 | developer | | merged | | merged into dev (gate g19, 23 Dec: dev 000594cf); stack head c1a5b1e5 |
| WP8-W-A2 | release engineer | WP8-WA2 | merged | | gate #5a; scat-tools requirements bounded to admit locked versions |
| WP8-W-A3 | release engineer | WP8-WA3 | merged | | gate #5a; every published requirement has a floor and an upper bound; dependency groups left unbounded (ACE) |
| WP6f-U11b | developer | WP6f-U11b | merged | - | dev d9417b33 (gate g23 + domain rerun + D7 on the rebuilt image) |
| WP6b-A6c-1 | developer | WP6b-A6c | merged | merged to dev (b7f59e07): partial re-gate (ACE, WP6b-1-decisions 20:16 row): byoo suite 5837/6 + lint/format/lock from gate7-full.log, SCAT alone 5757/26/5783 = baseline, fast check on the merged tree rc 0; the review fixes at 0ad8d0bb were approved by the ACE after its own read | the step name map and RR-89 only (red 95e066ce, green 00ebb4b5; about 65 source and contract lines) |
| WP6b-A6c-2 | developer | WP6b-A6c-2 | merged (2a to 2g; 2d 9614aab7, 2e 2fcab873, 2g 29acf251 on dev; stale row corrected 23 Dec 16:05) | 2a, 2b, 2c merged; 2d built 57831d1c, fresh review running (ab548d2260edc7586); 2e writer started stacked on 2d; 2f, 2g after | 2a/2b merged (30e49f8a); 2c assembly built 2d6fda00, review FAIL on one block (a name-map end with __eq__ raising against others), fix round running; 2d coupling+domain, 2e records, 2f step+tiers, 2g process next (SN-22 in 2e/2f); then A6c-3 |
| WP6b-A6c-3 | developer | | merged | (g33; dev 297cc375) | writer aa3191e35ec904539; findings outside its files to findings.txt |
| WP6f-U20b | test engineer | WP6f-U20b | merged (sized gate g28u) | dev | head 26dbf568: visit count deterministic (<= pulls*(limit//bytes+1)+2; real counts 2.8M-4.2M vs whole-record walk 3.5M-5M+), took backstops items 5.5, none5M 3.0, none10M 3.6, shared 6.0, pairs 19.0 s (max(3x old, 4x slowest)), child timeout 20->30 s; 43 tests; 5 mutants killed | writer ae534b18e2bee6546 |  |
| WP6b-A6c-3r | developer | WP6b-A6c-3r | merged (g28; pool-peak partial re-gate) | A6c-3's findings.txt; load under 15 | writer a830255d42b267ce0 | |  |
| WP6b-A6c-3g | developer | WP6b-A6c-3g | merged (g27) | A6c-3's findings.txt; load under 15 | head f787adc9 (+6/-3 byoo/__init__.py; 66 tests, 6 mutants); text change: backslash shown undoubled | |  |
| WP6f-U14 | developer | WP6f-U14a / U14b | U14a head 86e9d839 (OrderedDict family copy; delta verified by PM) was in g34, which is RED (not merged): 26 ids of tests/test_bounded_everywhere.py that only a whole-tree collection runs (the surface drivers in the base file's generic tests): U14a takes a GATE-FIX round limited to the 26 reds (ACE 15:37): (1) the base file and its child import the surface producers (TI-4 folded in), (2) the codec's exception messages bounded in src, (3) layer-declared fed the missing hostile values or an unfit with its reason; then a fresh narrow reviewer reads (2) and a partial re-gate (fast, surface + that file, sweeps, rest). U14c (scope +1): S1/S2 killers + lower codec-write memory (kill kept). U14b also takes the nested-list HTTP 500 | writer a3fdf037d2d244de1 | |
| WP6f-U12b | developer | | absorbed | into WP6f-U13-8 (ACE): both touch ready() and /healthz | /healthz answers 503 not-ready on `surface:busy` (a held ref lock), naming the lock file; live test and mutant; U11b's readiness wording follows if needed; WP6f acceptance needs it (scope +1, ACE) |
| WP6f-U12c | developer | WP6f-U12c | merged | merged to dev 2d60603c (partial re-gate (ACE, a4515c6b): quick shards rc=0 bar one skip in a test body, fixed to skipif; fixed files + whole tests/surface BYOO_FULL=1 rc=0); U12d next | the git store's lock hardening |
| WP6f-U15 | developer | WP6f-U15 | merged | - | dev d9417b33 (gate g23 + domain rerun + D7 on the rebuilt image) |
| WP6f-U16 | developer | WP6f-U16 | merged | head babe38be after a failed first review (findings/outstanding/stale read the status the default way: fixed with the read-path table, 21 tests, 3 mutants killed); in the next full gate | merged (gate g19, 000594cf) |
| WP6f-U12d | developer | WP6f-U12d | merged | | merged into dev (gate g20, 23 Dec: dev 0bbe90a7) |
| WP6f-U13-7 | developer | | merged | | merged into dev (gate g19, 23 Dec: dev 000594cf); stack head c1a5b1e5 |
| WP6f-U13-8 | developer | | merged | - | dev d9417b33 (gate g23 + domain rerun + D7 on the rebuilt image) |
| WP6f-U17 | developer | WP6f-U17 | merged | - | dev d9417b33 (gate g23 + domain rerun + D7 on the rebuilt image) |
| WP6f-U18 | developer | WP6f-U18 | merged | - | dev 2f803a76 (gate g25 + partial re-gate g25b, ACE d8a5d9dd) | before WP6f acceptance |
| WP6f-U12e | test engineer | WP6f-U12e | merged | - | dev dbe7d621 (sized gate g26u: fast rc0, surface BYOO_FULL=1 8804 passed in 16:37; the one-off test passed there too) | writer starting | |
| WP6f-U12f | test engineer | WP6f-U12f | merged (g31, tests only) dev 8e26e6fd; burners 10/10 iterations clean | - | opened by ACE ruling (a test that fails under load is a defect): git-timeout files, inventory + deterministic reds first, burners after g29; writer a3c1c2f8d09b2da17 | | |
| WP6f-U19 | developer | WP6f-U19 | merged | - | dev d9417b33 (gate g23 + domain rerun + D7 on the rebuilt image) | |
| WP6f-U20 | developer | WP6f-U20 | merged (f1c9e540 and U20b 26dbf568 are on dev; stale row corrected 23 Dec 16:05) | g24 | head f1c9e540 (low 1 judged true: no fix) | |
| TI-1 | developer | | merged | merged to dev 25b40952 (quick shards on dev+TI-1+U12c rc=0; its own single-process fast check rc=0; four real-fork files pass) | the test worker cap BYOO_TEST_WORKERS |
| TI-2 | developer | TI-2 | merged | - | dev d9417b33 (gate g23 + domain rerun + D7 on the rebuilt image) | before the next gate |
| TI-3 | developer | TI-3 | merged | - | dev d9417b33 (gate g23 + domain rerun + D7 on the rebuilt image) | |
| WP6b-A6c-2e | developer | WP6b-A6c-2e | merged (2fcab873 on dev, with A6c-2g 29acf251; stale row corrected 23 Dec 16:05) | g24 with U20 (2e's merge brings 2d) | head 2fcab873 (merge of 2d 9614aab7; factors 193, records and scat_records green) | |
| WP6b-A6c-2f | developer | WP6b-A6c-2f | merged | - | dev 2f803a76 (gate g25 + partial re-gate g25b, ACE d8a5d9dd) | writer a314ae9df8d91ec66 started | |
| WP6b-A6c-2g | developer | WP6b-A6c-2g | merged | - | dev 0ace2067 (gate g26 + partial re-gate of test_codec_front_floor, ACE 40950e62) | writer started | |
| WP6b-A8 | developer | WP6b-A8 | merged | merged to dev 2dceddab (partial re-gate (ACE, 46565cb5)); A8b and U16 may start | scope values on records (part 1 built, approved) and the status field named by the declaration (PC-3, RR-90); one merge |
| WP6b-A8b | developer | WP6b-A8b | merged | | merged into dev (gate g20, 23 Dec: dev 0bbe90a7) |
| WP6b-A13 | developer | WP6b-A13 | merged | - | dev d9417b33 (gate g23 + domain rerun + D7 on the rebuilt image) |
| WP6b-A15 | developer | WP6b-A15 | merged | tests only (ACE, scope +1): the 13 GB test `test_probe3d_a_refusal_with_a_million_entries...` shares one wide object; plus a 1,000-distinct case; head 4f77622d; in the gate g19 | merged (gate g19, 000594cf) | the g19 merge |
| WP6b-A16 | developer | WP6b-A16 | merged | - | dev 2f803a76 (gate g25 + partial re-gate g25b, ACE d8a5d9dd) | writer a10b49f62c64daf75 started | |
| WP6b-A14 | developer | WP6b-A14 | merged (g29; via A14b) | B1 reach shape, B2 DomainDeclaration five fields; L1, L6; docs sentence for RR-83 to the ACE | head d8f74973 (c0c224fb + docs f6a5a7a2 + tests-only 202 old->new d8f74973) |
| WP6b-A14b | developer | WP6b-A14b | merged (g29; worktree removed) | stacked on A14 | +139/-29 src in 4 files; 652 tests; 12 mutants; differential 468 variants identical | writer a3fb7a3235de00858 |  |
| WP6b-A18 | developer | WP6b-A18 | merged (g29) | stacked on A14 | head 07bfeb32 | writer a52dbdad35c9e2d11 |  |
| WP6b-A18b | developer | WP6b-A18b | merged (g32, in A18d) dev 609fe270 | A18 final head | writer a2473173929be7342, from 07bfeb32 | brief wp6b-brief-a18b.txt |  |
| WP6b-A14c | developer | WP6b-A14c | merged (g30, alone, full) dev d3ec63a1; worktrees and branches removed | A14b verified (same files) | writer ac839fd547e19b4ee; merges A14 forward when A14 lands | brief wp6b-brief-a14c.txt |  |
| WP6b-A14d | developer | WP6b-A14d | merged (g31) dev a574049c; worktree and branch removed | A14c verified (same files) | Facts, TierSet, Admissibility and other public hand-reachable entry points judge their input; a test pins that check()/assemble reach check_pair, facts_of only after checks 1 and 2 | brief wp6b-brief-a14d.txt |  |
| WP6b-A18d | developer | WP6b-A18d | merged (g32, with A18b and A18e) dev 609fe270: fast rc 0; locality 40; domain 2989/2 skipped; surface 9010; rest 18063; SCAT 5757/26; collect 30107; worktrees removed | A18b round committed (stacked) | the VERSION TEXT: keys ordered with no author method (B1), every plain kind and subclass written by content so a state and its copy share one version (B2), the _tame memo; gate A18b + A18d together | ACE re-cut 23 Dec |  |
| WP6b-A18e | python developer | WP6b-A18e | merged (g32, in A18d) dev 609fe270 | - | ZoneInfo regression (B1), lenient pin (L1), key hash (L2); stacked on A18b c4980274; L4 awaits ACE | | |
| WP6b-A18f | developer | WP6b-A18f | review PASSED; round 2 delta verified by PM; head 8f69ad2a (corpus tests renamed `..._is_pinned`); in g35 (running) | A18d merged | the version text of a state tells apart a tuple from a list, a non-str key from its text, a text from a kind's repr, exact Counter/OrderedDict/defaultdict from a mapping, a cycle by its ancestor; ordinary states byte-identical; one-time change for the others | writer a021c532ab2c6040c; reviewer a308259110bf7cb2e | |
| WP6b-A18c | developer | WP6b-A18c | todo | A18b merged/verified | surface keep str(), depth-bounded copy refusal (RecursionError), records_port onto the same copy; reachability first | ACE 23 Dec, F1-F3 |  |
| WP6b-TI-3b | developer | WP6f-TI-3b | merged (g29t sized) | dev | pool recycling asserted by held counts and PIDs, not RSS (tests only) | writer ab32f40cc75ad9444; ACE g28 pool-peak flake |  |
| WP6b-A17 | developer | WP6b-A17 | review PASSED (b32ec854; merged dev 2a05cd3b); in g35 (running; g34 was red for another unit, A17's ids all passed there) | A14, A14b, A14c and A14d merged (same process/ files, one writer per file set) | the process/assembly checks are quadratic at 10^5 declarations (RR-2 duplicates, grouping, reachability): seen-sets and an indexed reachability, identical findings and order, test first (ACE: a defect fix, a large ontology is legitimate input) | brief wp6b-brief-a17.txt |
| WP6b-A6c-3 | test engineer | WP6b-A6c-3 | merged | (g33; dev 297cc375) | registry interface first (U14 stacks on it), repo-wide property test | writer aa3191e35ec904539 started | |
| WP6b-A6c-4 | developer | WP6b-A6c-4 | merged | (g33; dev 297cc375) | an echo's cost O(bound), not O(input): cut before escaping in shown.py (ACE: scope +1; A6c-3's review must not move); red 4 MiB control-character echo in a child process; differential vs old code; delta check by PM | | |
| WP6b-A14e | developer | WP6b-A14e | review of rounds 2-3 (fdf19707) FAILED: 2 contract-text blocks + N1-N4 narrowings; ROUND 4 running (ACE 15:50: restore N1-N4 by the parent-oracle method, reads_as drops its lookup-override refusal, B2 wrap every dict() failure, B1 sentence, the 11-sentence split); a fail of the next review re-cuts it | A14d merged | the engines handed a non-ontology (Permissions, StatusGate, StageEngine, Step, check_attachments, check_trial_supported, check_writes, pending_attachments, ConcreteTool) and stage/status call values; files: process/permission, status, stage, attachments, guard, step/step.py | writer aad8087782bbfba75 | |
| WP6b-A14f | developer | WP6b-A14f | WITHDRAWN, superseded by A14f-1, A14f-2, A14f-3 (two failed reviews at the size cap; head f0f671f0 stays as the donor, worktree WP6b-A14f) | | coupling and tier call values, waiver family, registries, parse_declarations: re-cut by package, the parent as oracle | | |
| WP6b-A14g | developer | WP6b-A14g | todo (scope +1, ACE 23 Dec; RE-SCOPED 15:50 to the parent-oracle method) | A14e merged (same files) | the collaborators the author supplies (Step port, clock, judge, ConcreteTool.step clock, StageEngine(port)/(registry), enforce_deciders read as exactly bool, assemble/check given a non-Pairing): NO refusal at construction; where the parent raised at use, a bounded reason; parent-differential first | ~60 lines est. | |
| WP6b-A14h | developer | WP6b-A14h | todo (scope +1, ACE 23 Dec) | A14e and A14f merged | `process/refusal.read_status` and `process/stage.reads_as` call `byoo.kinds_of` (settled by the parent where `has` and `reads_as` differ); `facts_kinds` (A14d) reads a str-kind name as plain characters (red first; A14d's sentence becomes 'a name of no str kind') | | |
| WP6b-A17b | developer | WP6b-A17b | built (head 53e0cca3; 7+/1- src; PM delta check OK); in g35 (running) | A17 head b32ec854 | the RR-53 finding text rendered once per status_type (10^5 missed asks over 10 s today; the parent costs the same); findings and order byte-identical; red first | writer a8b5f35abbb316978 | |
| WP6f-U14c | developer | WP6f-U14c | todo (scope +1, ACE 23 Dec) | U14a merged | S1 (`dict.copy` vs `dict(arguments)`) and S2 (empty iterating subclass returned as the subclass) killer tests; codec-write driver memory cut (peak 950 MB vs the 1<<30 kill; kill kept) | | |

| WP6b-A14f-1 | developer | WP6b-A14f1 | active: writer a8a65995c0820db74 (coupling call values + `src/byoo/kinds_of.py` without `has`; shown net for coupling); red first, then fix | the re-cut of A14f (ACE 15:28) | brief wp6b-brief-a14f1.txt + wp6b-brief-a14f-recut-common.txt (the parent is the oracle; duck collaborators called; a raise becomes a bounded reason; data whole) | | |
| WP6b-A14f-2 | developer | WP6b-A14f2 | built, head 479891ab (src +244/-64; red 3c91e0cc 476/1648 and 202/238 on assertions; 1647-case parent matrix: 476 differ, all where the parent raised; 18 mutants killed); fresh reviewer abf22c1eb29110670 running | the re-cut of A14f (ACE 15:28) | brief wp6b-brief-a14f2.txt | writer ae94758091f63c0e4 | |
| WP6b-A14f-3 | developer | WP6b-A14f3 | built, head b15df5c8 (src +219/-28; red ff88c52d 154/879 on assertions; 715-case parent matrix; 14 mutants; contract sentence 'A refusal is whole' in assembly-checks.md); fresh reviewer a470d787161638529 running on ec1373d1 | the re-cut of A14f (ACE 15:28); kinds_of.py (3947cffb of A14f-1) merged alone | domain registry and loader call values: data whole, bounded text, duck collaborators called, library error classes kept | writer a1de24238cc10ceae | |
| WP6b-TI-4 | developer | | FOLDED into U14a's gate fix (ACE 15:37; scope -1) | | the base net file imports the surface producers itself so its ids do not depend on what else is collected | | |
| WP6f-U21 | developer | | CANCELLED, never entered (ACE 15:20; scope -1): deploy/Containerfile.dockerignore already limits the build context; our build-cache entries total ~1 GB | | | | |
| g34 | PM | gate34 (tree removed) | RED, not merged: every shard rc 0 but the coverage check showed 443 ids of tests/test_bounded_everywhere.py in no shard; run whole (932 ids) 26 failed (surface drivers in the base file's generic tests) | | U14a gate-fix round; A17, A17b, A18f went into g35 | | |
| g35 | PM | gate35 | RUNNING since 15:53 (full, 2 workers, image rebuilt): dev + A17 + A17b + A18f; gate-shards now runs test_bounded_everywhere with the surface shard | | verdict S/g35-verdict.txt | | |
## State at 23 Dec 17:xx (supersedes the rows above where they differ)

- **g35 PASSED and is merged** (7de16db2): A17, A17b, A18f. **G36 RUNNING** (gate36, label g36; image build context fixed in the gate commit b8328e40, the readmes of W-A4's `readme` fields): U14a 8ec10f64, A14e 049f247f, A14f-3 45d67752, U14d+U14e a24d9bda, U22 63395bd9, U27 101a4034, U24a 8f0d2ba5, U24b c181edfc, W-D, W-C3 bd56ff4a, W-C1, W-B2 (partial), W-A4.
- **Dropped to feature branches** (ACE 16:04, 17:xx): A14f-1 (FW-1, `feature/FW-1-coupling-kind-reasons`), A14f-2 (FW-2, `feature/FW-2-tiers-kind-reasons`), A14f (`feature/FW-1-2-a14f-original`), A14g, A14h, A18c, U14c. U14b(i) not built (FW-8). The A14f worktrees are removed; the local branches stay.
- **Built, for G37:** U23 d7dde2c4 (export/product reachable; sentence awaiting the ACE), U30 4c2e8e6f (remote client errors), U24b-B1 fix 55ed9cbe (security review block: record names that collide on a case-blind file system; refused in `_lay`).
- **In flight:** U26 (admit-outside/return; writer aed7cf61256590b0e, cut from U23), U29 (seeds and params keys shown; aab02a7201a6ca59b, cut from WP6f-int1 = origin/dev + U22 + U24a + U24b). **Queued:** U28 (read views need no identity; local default actor) behind U26 (shared `cli/local.py`), U25 (the image serves ANT and SCAT; waits for U24b, docker run by the PM), W-B2 finish (heavy.md, light.md, the getting-started test; waits for U22-U25).
- **Then:** G37 = U23, U24b-B1, U26, U28, U29, U30, U25, W-B2 finish, then A10 (WP6b-1 review), the WP6f review and the M3 PR.
- **Audit F-1..F-14** (done): recorded gaps 1-12; the cut taken: U28, U29, U30 and the W-C3 additions (done, bd56ff4a); FW-11..13 deferred.

## State at 23 Dec 20:xx (supersedes the rows and sections above where they differ)

- **Everything built is merged and gated.** G38 (first run, surface 5 reds, fixed), G38b (partial, ACE-approved) and **G39, the final sharded `--full`** (every shard rc 0: surface 9853, bounded 1128, locality 40, domain 3972/2, rest 22299/8, SCAT 5759/26 = baseline 5785, lint ok, coverage 37305 ids; the fast stage's one red was the reviews brief's own wording, fixed and re-checked): `work-packages/evidence/g39-verdict.txt`. Merged: A17, A17b, A18f, A14e, A14f-3, U14a, U23, U24b, U25, U26, U28 to U32, GF1, the WB2b work, A10 (the docs tidy, ANT's `PROVISIONAL` removed). The rows above that read todo, built, active or in a gate for those units are out of date.
- **Dropped to feature branches** (FW-1 to FW-17, `work-packages/future-work.md`): A14f-1, A14f-2, A14g, A14h, A18c, U14c and the rest listed there.
- **The two reviews are the deliverable:** `WP6b-1-review.md` and `WP6f-review.md`, each judged once by a fresh reviewer, the ACE's dispositions in `WP6b-1-decisions.md` (20:14) and `WP6f-decisions.md` (20:09). **Next:** the M3 PR text (the ACE opens the PR; the chief engineer merges).

## State at 24 Dec 08:3x: WP8-CI1, the Linux CI (PM5; supersedes the rows and sections above where they differ)

| Unit | Head | Concern | Review | Linux rig | State |
|---|---|---|---|---|---|
| WP8-CI1-H1 + H2 (branch WP8-CI1-H2) | d468e273 | one own-peak memory reading for every child watcher (`tests/support/own_peak.py`); H round 2: the helper's own test measures in a fresh child | H1 FAIL (in-process peak test), fixed in round 2, PM delta-checked; H2 PASS | all touched files green | review-passed, waits for the combined gate |
| WP8-CI1-G | 8dfb4b8e | the git store gives git no caller value as an argument (product); round 2 killing tests; round 3 producers registered | PASS | git files and `test_bounded_everywhere -k git` green | review-passed |
| WP8-CI1-R | 7d26a84f | the release set's offline install from a locked-sync cache; round 2 restores the extras case | PASS | green on a fresh cache | review-passed |
| WP8-CI1-T | 3bdb6cf3 | two test helpers kept under Linux's per-argument limit; round 2 names the limits (`tests/support/platform_limits.py`, ERROR_LIMIT multiple) | PASS (round 1); round 2 PM delta-checked | round 1 green | review-passed |
| WP8-CI1-P | 40aa8434 | a platform's narrower OSError accepted by MRO where the parent recorded OSError (ACE ruling) | PASS | to run | review-passed |

Next: rig `scripts/check.sh --full` in one process on the combined tree (running), then the T and P deltas in the rig, then the macOS full gate, merge, push; the pass is GitHub CI green on dev. Review observations: FW-34 to FW-36 (#16 to #18).

## State at 24 Dec 18:45 (PM5; supersedes the rows and sections above where they differ)

Merged into dev since 08:3x: gate44 (WP8-CI1 H1, H2, G, R, T, P, M; WP6e-TS-E1; 44f396a0) and gate48 (TQ1-U3, WP8-CI1-N, TQ1-U7, WP6b2-B1, WP6b2-B2; 5dc1b1a0, macOS green, ci/gate48 green).

| Unit | Head | State | Next |
|---|---|---|---|
| WP6b2-B3 (B3a, B3b, B3c) | 99db58cd | built (reviewed; surface shard green) | in gate49 (6e46d3f9, running) |
| WP6b2-B4 | 0143289c | built (reviewed; rounds 2 and 3 delta-checked) | surface shard, gate50 |
| TQ1-U6a | 3ed1de4b | built (reviewed; round 2 delta-checked) | bounded run under BYOO_FULL, gate50 |
| WP8-CI1-V | ec053815 | built (reviewed) | surface shard, gate50 |
| WP8-CI1-W | bf787f62 | built (delta-checked) | gate50 |
| WP8-CI1-S | 18d45b93 | review | one fresh reviewer, then a gate |
| WP6b2-B5 | | todo | after B4 merges |
| TQ1 class 1 fork fix, tier 1 rest, tier 2, U5a to U5e | | todo | after gate50 |

Details, rulings and the gate50 plan: `work-packages/briefs/pm-handover.md` (PM5 section).

## State at 24 Dec 23:11 (PM6; supersedes the rows and sections above where they differ)

Merged into dev since 18:45: gate49 (WP6b2-B3; 244e692d, PM5), gate50 (TQ1-U6a, WP6b2-B4, WP8-CI1-V, WP8-CI1-W; 8eadeab2, PM5, Linux proof ci/gate51b), gate51b (WP6b2-B4b, WP6b2-B5 (B5a, B5b), WP8-CI1-S, G51-fix; d8258828), WP8-GUARD-SCOPE (1488b6dc, PM5: the gate guard acts only on runs located in our trees) and gate52 (WP6b2-B4c, TQ1-U1a, TQ1-U4, WP6e-U1; 0539baed, macOS green and ci/gate52 run 51717558976 green; fork-with-threads warnings 21, against gate51's 1518). WP6b-2: reviewed (`WP6b-2-review.md`, 272258d1: acceptance recommended with the listed gaps noted); waits on the chief engineer's own run of `docs/guide/agentic.md` and the milestone PR after M3.

| Unit | Head | State | Next |
|---|---|---|---|
| TQ1-U2c (expected sets from ledgers) | b9f39662 | reviewed (3 rounds), delta-checked; dev merged | gate53 seam fix: tests/support/records.py renamed ledgers.py (U4's folder/module guard) |
| TQ1-U2a, U2a-2 (sizes: step, shown, records) | in U2b | reviewed, delta-checked (U2a round 3: a child-loaded module imported tests/support) | gate53, inside U2b |
| TQ1-U2b (sizes: the rest; carries U2a and U2a-2) | c018cdca | reviewed (2 rounds), delta-checked; dev merged | gate53 |
| TQ1-U1b (the shared child kit; step and process on it) | 39ea6be5 | reviewed PASS; dev merged | gate53 |
| TQ1-U5a0 (the impostor catalogue, tests/support/hostile.py) | 7c665afa | reviewed (2 rounds), delta-checked; dev merged | gate53 |
| TQ1-U5a1..U5a4 (F1 prune by folder: assembly; process; step and records; surface, coupling, tiers) | | writing, in parallel, from U5a0's head (re-cut after the map: about 2,400 lines) | review; merge dev after gate53 |
| TQ1-U4b (children inherit the parent's import roots) | | todo (ACE; brief written) | after U1b merges (shared files) |
| TQ1 class 1: U1c, U1d, U1e | | todo | after U1b lands |
| TQ1 class 5: U5b (F2), U5c (F3, F7), seeds prune, duplicates map | | todo | after U5a |
| WP6e U2 onward | | todo | U1 landed in gate52 |

Standing (ACE): dev is merged into each unit before its review and again before its gate. Details: `work-packages/briefs/pm-handover.md` and the shared notes `pm6-notes.md`.

## State at 25 Dec 00:39 (PM6; supersedes the section above where they differ)

Merged into dev: gate53 (TQ1-U2c, U2a, U2a-2, U2b, U1b, U5a0; 735594b7). macOS green, s4 by a partial re-gate (ACE, 24 Dec 23:40) after the U1b x U1a seam fix. ci/gate53b run 51726059736 green, s2 in 54 min. Dev's Linux CI on 0539baed had one flaky failure in the use path's finish line: DEF-FINISH (test pairing) and DEF-WHY (the "why" answer's records name their entry; ACE ruling (a)).

| Unit | Head | State | Next |
|---|---|---|---|
| TQ1-U5a1, U5a2, U5a3, U5a4 (F1 prune by folder) | b18968e6, 68b5ddc4, 57e7fc80, 8835182c | reviewed, delta-checked | merge dev; gate54 |
| TQ1-U5c (F3, F7 on the catalogues) | 8d075569 | reviewed, delta-checked | merge dev; gate54 |
| TQ1-U5d (F5 seeds to 50; F6 has no random pairs, left whole) | ad1a7528 | reviewed PASS (F5 4,811 to 1,958) | merge dev; gate54 |
| WP6e-U2k1, U2k2 (binding kit checker; hosted listing) | 8da8f957, dd8d951f | reviewed, delta-checked | merge dev; gate54 |
| DEF-FINISH (the finish line pairs by the product's positional rule) | ca3a0c4e | reviewed: the test fix is correct; it hid DEF-WHY | gate54 (ACE) |
| DEF-WHY (process records gain `entry`) | ca332ef7 | written | surface shard (g902), then review; at merge a row in WP6b-2-decisions.md |
| DEF-TYPEEQ (exact-kind checks by identity, kind_among) | 51101215 | written; surface shard (g901) | review |
| TQ1-U5b1 (hostile texts, the formatter grid, pilot) | 2b7b9198 | review FAIL (routing checks don't bite); fix round 2 | delta, then U5b2 to U5b4 merge it |
| TQ1-U5b2, U5b3, U5b4 (F2 prune by group; surface) | | writing, routing checks in the tagged form | review |
| TQ1-U5e (the duplicates map) | | mapping | ACE reads the map |
| WP6e-U2k3a, U2k3b (sandbox: confinement; lifecycle, output, the python3 shim) | a935f5ce, 01f65537 | U2k3a PASS; U2k3b in review (frozen list; ACE threat model) | gate54 or 55 |
| TQ1-U4b (children inherit the parent's import roots) | | todo, first now that gate53 has landed | cut from dev |
| TQ1 class 1: U1c, U1d, U1e | | todo | after U4b |
| DEF-FINISH follow-on (the finish line pairs by `entry`) | | todo | after DEF-WHY and DEF-FINISH land |
| WP6e U2f, U2g, U2r | | todo; briefs carry the void rule, a fresh home per agent, harness findings kept apart, pipes only, the client's interpreter and $TMPDIR | after U2k |

## State at 25 Dec 01:46 (PM6; supersedes the section above where they differ)

Merged into dev: gate54 (TQ1-U5a1 to U5a4, U5c, U5d, WP6e-U2k1, U2k2, DEF-FINISH; 7e8ceba1). macOS green, and ci/gate54 run 51734531516 green.

| Unit | Head | State | Next |
|---|---|---|---|
| WP6e-U2k3a + U2k3b (sandbox) | c635eed0 | reviewed (U2k3a PASS; U2k3b fix round delta-checked) | gate55; the merge row says whether the python3 shim test ran on macOS |
| DEF-TYPEEQ (identity kind checks; R4 inline check) | c030ef11 | reviewed PASS | gate55 (its s3 runs in the gate) |
| DEF-WHY (process records gain `entry`) | 70b96f96 | reviewed PASS | gate55; at merge a row in WP6b-2-decisions.md |
| TQ1-U4b (children inherit the import roots) | 83c42742 | in review | gate55 if it passes |
| TQ1-U5b1 (hostile texts, the formatter grid, pilot; tagging spy) | 41733b1f | review FAIL, then 2 fix rounds; round 3 delta PASS | gate55 |
| TQ1-U5b2 (F2: coupling, overlay, domain, guidance type, tiers) | bf237243 | written (465 lines) | review (PM7); swap to U5b1's spy |
| TQ1-U5b3a, U5b3b (F2: records; step and scope probes) | 7bc149a9, f2329235 | written, split before review | review (PM7); swap to U5b1's spy |
| TQ1-U5b4 (F2 at the surface) | e9890912 | review FAIL: the CLI routing check reads raw JSON | fix round (PM7), with the swap to U5b1's spy |
| TQ1-U5f (the 148 duplicates of the U5e map) | dev | cut (byoo-wt/TQ1-U5f); brief 09f8189f | writer (PM7) |
| DEF-FINISH follow-on (the finish line pairs by `entry`) | | todo | after DEF-WHY lands |
| U5a1's _CHILD sys.path lines | | todo (ACE approved) | after U4b lands |
| TQ1 class 1: U1c, U1d, U1e | | todo | after U4b |
| U5b5 and the busy-file follow-ons (test_named_scaling; test_records_port_content) | | todo | after gate55 |
| WP6e U2f, U2g, U2r | | todo; briefs carry the rulings in pm-handover's PM6 section | after U2k3 lands |

## State at 25 Dec 03:43 (PM6; supersedes the sections above where they differ)

Merged into dev: gate55b (WP6e-U2k3a+b, DEF-TYPEEQ, DEF-WHY, TQ1-U5b1; 2de87bcf). macOS g55 plus the partial re-gate g55b (ACE, 25 Dec 02:45) green; ci/gate55 and ci/gate55b green.

| Unit | Head | State | Next |
|---|---|---|---|
| TQ1-U4b, U5b4, U5b3a, U5b2 | dbef26ba, 628824c7, a1dc0a0e, 389547c9 | reviewed; fix rounds delta-checked | gate56 (tree 27975e31): macOS running, ci/gate56 running |
| TQ1-U5b6 (the shared spy; carries U5b3b's step changes) | 64ed2f14 | re-cut; reviewed; fix round delta-checked | gate57 (tree c384e3d6): ci/gate57 running, macOS queued |
| TQ1-U5g (nine untested bound checks) | fa42ec7f | reviewed; fix round delta-checked | gate57 |
| TQ1-U5f (148 duplicates) | | writer running | review, then gate58 |
| DEF-FINISH follow-on (pair by `entry`) | | todo (DEF-WHY landed) | cut from dev |
| TQ1 class 1: U1c, U1d, U1e | | todo | after U4b lands |
| U5b5 and the busy-file follow-ons | | todo | after gate56 |
| WP6e U2f, U2g, U2r | | todo; U2k3 landed; the briefs carry the rulings (pm-handover's PM6 section) | cut from dev |

## State at 25 Dec 04:47 (PM6; supersedes the sections above where they differ)

Merged into dev: gate57b (TQ1-U4b, U5b2, U5b3a, U5b4, U5b6, U5g; 62a5da91), with gate56b in it. macOS g57 plus the partial re-gate g57b (ACE, 25 Dec 03:44) green; ci/gate57b green. Their worktrees, branches and gate trees removed (U5b3b too, merged earlier).

| Unit | Head | State | Next |
|---|---|---|---|
| DEF-FINISH-2, WP6e-U2k4, WP6e-U2f | c04a3dc4, 91c281f2, 8f3d41a3 | reviewed PASS | gate58 (tree 25a346de): macOS full run starting, ci/gate58 running |
| WP6e-U2w (walk sheet) | f50fcb5b | reviewed; fix delta PASS | gate59 |
| WP6e-U2d (host a maker's entry) | c4be0df3 | reviewed; fix delta PASS | gate59 |
| WP6e-U2r (SC-2.1, SC-4.1, SC-5.1 bindings) | ef5fac7c | seeds and records reviewed; fix rounds delta PASS | gate59 |
| WP6e-U2g (glossary bindings, SC-3.2-agentic) | 145d9a10 | seeds PASS; records and SC-3.2-agentic FAIL; fix round running (the ACE's two rulings in it) | delta, then gate59 |
| WP6e-U2h (one real person; flagged run identities) | 60e9027c | round 2 written; review in two parts running | gate59, with or after U2g and U2r |
| TQ1-U5f (148 duplicates) | | writer running | review, then gate59 |
| TQ1 class 1: U1c, U1d, U1e | | todo; U4b landed | cut from dev |
| U5a1's _CHILD sys.path lines | | todo (ACE approved); U4b landed | cut from dev |
| U5b5 and the busy-file follow-ons | | todo; gate56b landed | cut from dev |
| WP6e U3 to U6 | | todo | after U2 lands |

## State at 25 Dec 05:58 (PM6; supersedes the sections above where they differ)

Merged into dev: gate58b (DEF-FINISH-2, WP6e-U2k4, WP6e-U2f, DEF-HARNESS-LINUX; 7fd3009f). macOS g58 plus the partial re-gate g58b (ACE, 25 Dec 05:03) green; ci/gate58b green.

| Unit | Head | State | Next |
|---|---|---|---|
| WP6e-U2w, U2d, U2r, U2g, U2h; TQ1-U5f; DEF-SEAM-SC51 | f50fcb5b, c4be0df3, ef5fac7c, 6d6d7471, 89203ff9, f72afa3c, c974b470 | reviewed PASS | gate59b (8bdc12e8): macOS g59 full running, then fast and s4 on gate59b; ci/gate59b running (ci/gate59 red on the U2r/U2h seam, fixed by DEF-SEAM-SC51) |
| TQ1-U1c, U1c2, U1d, U1e, U5d2, U5b5b | 4f010736, e735d4cc, 763d98da, ad037d80, f17a2e5d, a9397c82 | reviewed; fix rounds checked | gate60 |
| TQ1-U5b5a (echo_bounded_more, records_port_content) | | writer running | review, then gate60 |
| WP6e U3 to U6 | | todo | after U2 lands (gate59b) |

## State at 25 Dec 07:05 (PM6; supersedes the sections above where they differ)

Merged into dev: gate59b (WP6e-U2w, U2d, U2r, U2g, U2h, TQ1-U5f, DEF-SEAM-SC51; e05ac852). macOS g59 plus the partial re-gate g59b (ACE, 25 Dec 05:45) green; ci/gate59b green. WP6e U2 is all on dev.

| Unit | Head | State | Next |
|---|---|---|---|
| TQ1-U1c, U1c2, U1d, U1e, U5d2, U5b5b | gate60 8953f8ed | ci/gate60 green; macOS g60 full running | merge on g60 DONE |
| TQ1-U5b5a | 11019b1b | reviewed PASS (fix delta-checked) | gate61 (the last TQ1 unit) |
| WP6e U3 to U6 | | todo | scope and cut, now that U2 is on dev |

## State at 25 Dec 07:14 (PM6; supersedes the sections above where they differ)

Merged into dev: gate60 (TQ1-U1c, U1c2, U1d, U1e, U5d2, U5b5b; 2723084d). macOS g60 full and ci/gate60 green.

| Unit | Head | State | Next |
|---|---|---|---|
| TQ1-U5b5a (the last TQ1 unit) | gate61 93b42d53 | reviewed PASS; gate60 merged in, with the U1c conflict resolved and checked | ci/gate61 and macOS g61 full running |
| DEF-WALKER-BEARER | | writer running (the ACE's ruling: service-side bearers as digests) | review, then a gate; ships in the next milestone PR |
| WP6e U3 to U6 | | prep: U3/U4/U5 briefs drafting; WP6e-U6a (the review skeleton) writing | no run until M3 merges and the ACE says start |

## State at 25 Dec 08:55 (PM6; FROZEN at the chief engineer's order; supersedes the sections above where they differ)

Merged into dev: gate61 (TQ1-U5b5a; 4b4ef828). All TQ1 units are on dev. Nothing is running.

| Unit | Branch head | State | Next, when unfrozen |
|---|---|---|---|
| DEF-WALKER-BEARER | be52912e | reviewed PASS | gate62 |
| DEF-FORM-GUARD | 114c88a2 | reviewed PASS | gate62 |
| WP6e-U6a | d9b1abd2 | reviewed PASS | gate62 |
| DEF-HARNESS-CHANNEL | dda4fcff | reviewed PASS; two follow-ups not started | follow-ups, then gate62 |
| DEF-MAKER-DIR | 14dd2ae0 | fix round done | PM delta check, then gate62 |
| DEF-HARNESS-CLIENT | 4e4709f9 | fix round done | PM delta check plus the mid-run arrival test, then gate62 |
| CLI-NAME (the command is `byoo`; brief work-packages/briefs/cli-name-byoo.md, a3afff82) | | queued: the first unit after the parked six | write and review; about 95 files including tests and deploy, so gated on its own or with the parked units, never stacked under a running gate |

## State at 25 Dec 13:51 (PM7; Mission 2 approved, freeze lifted; supersedes the sections above where they differ)

Guards running from PM7's scratchpad (/private/tmp/claude-501/s/224327342969/scratchpad): watchdog pid 71346, gate guard pid 71347; the gate lock stays at scripts/gate-lock-path's path.

| Unit | Branch head | State | Next |
|---|---|---|---|
| DEF-WALKER-BEARER | be52912e | reviewed PASS | gate62 |
| DEF-FORM-GUARD | 114c88a2 | reviewed PASS | gate62 |
| WP6e-U6a | d9b1abd2 | reviewed PASS | gate62 |
| DEF-HARNESS-CHANNEL | dda4fcff | reviewed PASS | follow-ups at the stack tip, then gate62 |
| DEF-MAKER-DIR | 14dd2ae0 | fix round F1 to F4: fresh delta review running (rv-harness-delta-brief.txt) | gate62 |
| DEF-HARNESS-CLIENT | 4e4709f9 | fix round C1 to C3: same delta review running | stack-tip commit (CHANNEL follow-ups; the mid-run arrival test), then gate62 |
| CLI-NAME | (cut from acd7b9a3) | writer running in byoo-wt/CLI-NAME | review; gate63 on its own after gate62 |
| WP9b, WP10, WP11, WP12 scopes | | scope agents drafting (scope-agent-m2-brief.txt) | PM check, then the ACE's approval |

## State at 25 Dec 13:55 (PM7; supersedes the sections above where they differ)

Scopes approved by the ACE (5492bb8e): WP9b, WP10, WP12. WP11's scope (db38d3ae) is with the ACE.

| Unit | Branch | State | Next |
|---|---|---|---|
| WP10-RS1 to RS7 | WP10-RS1 … WP10-RS7 (byoo-wt/WP10-RSn, from 5492bb8e) | researchers running (wp10-rs-brief-common.txt; RS6's private addendum in PM7's scratchpad only) | a fresh reviewer each; merge into dev (records, no gate) |
| WP12-C0 | WP12-C0 | writer running (the outline form) | review; then C1 to C5 in parallel, then C6 |
| WP9b | | waits on WP9a's six and CLI-NAME | writer, then a cold reviewer |
| WP9a's six, CLI-NAME | as in the section above | delta review and CLI-NAME writer running | gate62, then gate63 |

## State at 25 Dec 14:01 (PM7; supersedes the sections above where they differ)

All four phase-1 scopes approved (WP11 at 161912c4). Merged into dev (records, no gate): WP12-C0 (bca7d8e2), WP10-RS4 (20d9edc7), RS2 (ca0a507b), WP11-U3 (d9873310), RS3, RS5, RS7 (f830c5ea, 36f125a4, 7d202d32), RS1 (22e2ef81).

| Unit | Branch head | State | Next |
|---|---|---|---|
| WP10-RS6 | WP10-RS6b 24f4441d | first version FAILED confidentiality (remote branch deleted); rewritten on a fresh branch; fresh re-review running | merge on PASS |
| WP11-U1 (concept audit) | WP11-U1-audit | writer running | review, merge |
| WP11-U2 (count script) | WP11-U2-count c32b1091 | review running | sized gate with CLI-NAME (gate63) |
| WP12-C1 to C5 | WP12-Cn | writers running (wp12-outline-brief-common.txt) | review each; then C6 summary |
| CLI-NAME | 3672a726 | written (red 87b67323); review running | gate63 after gate62 |
| WP9a harness stack | 4e4709f9 | delta review running | stack-tip commit, gate62 |

## State at 25 Dec 14:12 (PM7)

- **WP10:** RS1 to RS7 on dev (RS6 at 3276416e). Ready for the ACE's acceptance. The ACE is reviewing the RS6 incident. New rule (ACE 14:05, now in both research briefs): a record drawn from private sources is pushed only after its confidentiality review passes.
- **WP9a:** the harness delta review PASSED (MAKER-DIR and CLIENT fix rounds). DEF-HARNESS-TIP (brief def-harness-tip-brief.txt) is being written at the stack's tip. CLI-NAME's fresh review PASSED; it waits for gate63. Then gate62 runs with the six.
- **WP11:** U2 review PASS with 2 fixes, fix round running. U1 written (4e7779e0, 279 lines), fresh review running (rv-wp11-u1-brief.txt). U3 merged.
- **WP12:** fresh reviews of C1 to C5 are in. No leaks and no missing headings. Fix rounds are running for all five, committed locally and not pushed until checked. C6 comes after.

| Unit | Head | State | Next |
|---|---|---|---|
| DEF-WALKER-BEARER, DEF-FORM-GUARD, WP6e-U6a | be52912e, 114c88a2, d9b1abd2 | PASS | gate62 |
| DEF-HARNESS-CHANNEL, MAKER-DIR, CLIENT | dda4fcff, 14dd2ae0, 4e4709f9 | PASS (delta) | TIP commit, then gate62 |
| CLI-NAME | 3672a726 | PASS | gate63 (with WP11-U2) |
| WP11-U1 | 4e7779e0 | written | review |
| WP11-U2 | c32b1091 | PASS, 2 fixes | fix round, then gate63 |
| WP12-C1 to C5 | 057e480d, 6c6d1b24, 7f9f7dd4, cbffd11a, aa56fd8a | reviewed | fix rounds, then PM delta check |
| WP12-C6 | | queued | after C1 to C5 |

## State at 25 Dec 15:26 (PM7; supersedes the sections above where they differ)

- **WP10, WP12:** all units on dev. Acceptance reviews are with the ACE.
- **WP11:** U1 and U3 merged. U2 waits for gate63.
- **WP9a:** gate62 (the parked six, plus the harness tip) was red on both platforms. Two fixes were made: the WP6e pending check is now keyed on the review's Status row (ACE option A), and the sandbox tests were corrected for Linux bwrap's private /tmp, with a fresh review and no writable host path. A partial re-gate was approved by the ACE: macOS green, Linux CI running. gate63 follows at once.
- **Rule 7 (WP8-O2 family):** O2 accepted. O2b and O2c are off the critical path; each joins gate63 only if its review has passed by then.

| Unit | Head | State | Next |
|---|---|---|---|
| gate62: DEF-WALKER-BEARER, DEF-FORM-GUARD, WP6e-U6a, DEF-HARNESS-CHANNEL, DEF-MAKER-DIR, DEF-HARNESS-CLIENT | tree 671c5b56 | partial re-gate: macOS green | Linux CI, then merge |
| CLI-NAME | 0b4e1812 | PASS | gate63 |
| WP11-U2 | 0d5ac584 | PASS (delta) | gate63 |
| WP8-O2 | 9d2eb8d6 | PASS | gate63 |
| DEF-HARNESS-FILES | 43f7af34 | PASS (delta, round 2) | gate63 |
| WP8-O2b | | being written | review; off the critical path |
| WP8-O2c | 2dce4ef5 | written | review; off the critical path |
| WP8-O2d | | todo, off the critical path, staffed by PM8 | test_bounded_everywhere.py: the child is killed at its bound (seconds(400)), and both bases are padded. Measure its 1,020 cases under BYOO_FULL at low load, set the base from the measurements (rule 7), and kill at twice the bound (the WP8-O2c idiom). |

## State at 25 Dec 17:02 (PM7; supersedes the sections above where they differ)

- **gate62** MERGED (6eb1b91b).
- **gate63** is CLI-NAME's gate no longer (its guide edits broke WP6e's run pins; ACE option A). It holds WP11-U2, WP8-O2, WP8-O2c and DEF-HARNESS-FILES, tree d1262875. The macOS partial re-gate is green; Linux CI is running.
- **gate64** = CLI-NAME + DEF-BINDING-PINS. Then WP9b (PM8).
- **Chief engineer's direction 56** (Mission 2 supersedes Mission 1): WP8-O2d is cancelled. WP8-O2b finishes only if its current round passes its next review; otherwise it is superseded.

| Unit | Head | State | Next |
|---|---|---|---|
| WP11-U2, WP8-O2, WP8-O2c, DEF-HARNESS-FILES | gate63 tree d1262875 | partial re-gate: macOS green | Linux CI, then merge |
| CLI-NAME | a0b4911d | PASS | gate64 |
| DEF-BINDING-PINS | f7961394 | written | fresh review, then gate64 |
| WP8-O2b | 235e6943 | round 3 written | one fresh review; superseded if it fails (direction 56) |
| WP8-O2d | | CANCELLED (chief engineer's direction 56: Mission 2 supersedes Mission 1; the test is Mission 1's, and Mission 2 rebuilds the suite) | none |

## State at 25 Dec 17:17 (PM7; supersedes the sections above where they differ)

| Unit | Head | State | Next |
|---|---|---|---|
| WP8-O2b | 235e6943 (origin/WP8-O2b, kept for reference) | SUPERSEDED (chief engineer's direction 56; ACE ruling: no round 4; its last review failed at two sites) | none: Mission 2 rebuilds the suite |
| DEF-BINDING-PINS | f7961394 | review: rework (5 fixes) | fix round; if its review fails, a re-cut goes to the ACE |

## State at 25 Dec 19:04 (PM7, draining; supersedes the sections above where they differ)

- **gate64 MERGED** (3fa0e677): CLI-NAME, DEF-BINDING-PINS (with the cache fix cd674c25), COUNT-REPO. macOS: full gate on 42b289a4, then the partial gate64b on df7ce279 (ACE). Linux: run 51863567095, green. Worktrees, branches and ci/gate64 removed.
- **COUNT-BACKSTOP** (byoo-wt/COUNT-BACKSTOP, c625340f): reviewed, PASSES on its property (ACE, WP11-decisions). Goes in the next gate.
- **COUNT-UNREADABLE**: new unit for PM8, not started (the silent zero on an unreadable folder; the git nit). Brief notes in pm-handover's PM7 section.
- **WP9b**: next, on the critical path; PM8 staffs it.
- **WP8-O2b**: superseded (origin/WP8-O2b kept for reference). **WP8-O2d**: cancelled (direction 56).
- Nothing of PM7's is running: no writer, reviewer, gate or watcher. Hand-over: pm-handover.md, the PM7 section.

## State at 25 Dec 21:27 (PM8; supersedes the sections above where they differ)

- **PM8** started 21:16 (handover: pm-handover.md, PM7 to PM8). Its guards (watchdog, gate-guard) run from its scratchpad; PM7's were stopped by PID. Notes: pm8-notes.md in the shared notes folder.
- **Phase 0:** WP9b accepted (ACE, 3cd9396e); FRONT-RECORDS landed; M4 open as PR #35 from milestone/m4, for the chief engineer's merge.
- **COUNT-BACKSTOP** (byoo-wt/COUNT-BACKSTOP): reviewed, PASSES; dev merged in locally (cd108fed). Gates with COUNT-UNREADABLE as gate65.
- **COUNT-UNREADABLE** (byoo-wt/COUNT-UNREADABLE, stacked on cd108fed): red 1b6f6544, fix 68cec556; fresh review FAILED round 1 (--ref with an unreadable --repo blamed git; Path.is_dir/is_file hide EACCES on Python 3.14). Fix round 2 with the writer; a third failed round is a re-cut to the ACE.
- **COUNT-PY314** (new, ACE): COUNT-BACKSTOP's three tests that fail on 3.14 and the 3.11 docstring; red first on 3.14; staffed after gate65; off the critical path.
- **WP13** scope drafted (branch WP13-scope, 099a1749, local); fresh check READY after fixes; the ACE finds it sound and has put OD1 (the minimum-viable-product cut) to the chief engineer. Pushed and started (U1) only on the ACE's recorded approval.

## State at 25 Dec 22:23 (PM8; supersedes the sections above where they differ)

- **gate65 MERGED** (41bf7bba): COUNT-BACKSTOP and COUNT-UNREADABLE (round 2, cd23a102). Partial re-gate (ACE, WP11-decisions): macOS test_count_core 37 passed on 3.12 and on 3.14, check.sh fast tier passed; Linux run 51884389560 on ci/gate65 green. ci/gate65, the worktrees and the branches removed.
- **COUNT-PY314** (byoo-wt/COUNT-PY314, from 41bf7bba): red 397bca07, fix 73a3294e (docstring 3.12; tests/README rule 1 entry; tree and ref agree: a package is reported only when its src holds a .py; the packages/ symlink-loop refusal pinned). In fresh review. Off the critical path.
- **WP13** scope (WP13-scope, 099a1749, local): with the chief engineer for OD1 (the ACE). Pushed and started on the ACE's recorded approval.
- **M4**: PR #35 open, for the chief engineer's merge.

## State at 25 Dec 23:41 (PM8; supersedes the sections above where they differ)

- **gate66 MERGED** (14dc6f6e): COUNT-PY314 (e5ead25b) and COUNT-CORE-EMPTY (f5c4784b). Partial re-gate (ACE, WP11-decisions): macOS test_count_core 59 passed on 3.12 and on 3.14, check.sh fast tier passed; Linux run 51891983872 on ci/gate66 green. ci/gate66, the worktrees and the branches removed.
- **The count script's unit list is FROZEN** (ACE): later reviews of scripts/count_core.py are bounded to R-12's measure on a real repository; an edge case that cannot change it goes in the unit's report.
- **Phase 0: no unit left.** M4 is PR #35, waiting on the chief engineer's merge.
- **WP13** scope (branch WP13-scope, 099a1749, local): waits on the chief engineer's answer to OD1 (the minimum-viable-product cut). Pushed and U1 started on the ACE's recorded approval.
- Running: nothing but PM8's guards (watchdog, gate-guard). Worktrees: main, WP13-scope.

## State at 26 Dec 02:47 (PM9; supersedes the sections above where they differ)

- **PM9** started 02:45 (handover: pm-handover.md, PM8's state and drain). Guards (watchdog, gate-guard) run from PM9's scratchpad; notes: pm9-notes.md in the shared notes folder. WP13-scope's worktree and branch removed (its commits are in dev).
- **WP13** (the architecture, phase 2, mission D-2) approved by the ACE (02:44). Units, in order: U1 functional; U2 logical and the core boundary (after U1); U3 trade studies on declarations and the domain, U4 trade studies on the outside bindings (both after U1, in parallel); U5 coupling analysis (after U2 to U4); U6 cut proposal, index and terms (after U5). Records only, under notes/mission-2/architecture/. Gate: ruff format --check, tests/architecture and tests/close, check.sh fast tier, Linux CI green.

| Unit | Agent | Branch | State | Waits on | Done |
|---|---|---|---|---|---|
| WP13-U1 | systems architect (writer), fresh reviewer | WP13-U1 | active | | functional.md (WP13 D-1) |
| WP13-U2 | systems architect | | todo | U1 | logical.md (D-2) |
| WP13-U3 | trade analyst | | todo | U1 | trade studies: blocks-and-metrics, domain-interface, oracles, gds-core (D-3) |
| WP13-U4 | trade analyst | | todo | U1 | trade studies: logging-form, mcp-image, role-policy-authority (D-3) |
| WP13-U5 | systems architect | | todo | U2, U3, U4 | coupling-analysis.md (D-4) |
| WP13-U6 | systems engineer | | todo | U5 | mvp-cut.md (D-5), README.md and terms.md (D-6) |

## State at 26 Dec 03:11 (PM9; supersedes the sections above where they differ)

- **Reviewed, fix rounds closed:** U1 (functional.md, 67f15664), U2 (logical.md, 00e0bda5), U3 (four studies, a8e1bc78), U4 (three studies, 94245041), U5 (coupling-analysis.md and the hypothesis pointer, 6150cbb0), and WP13-TIDY (new small unit: four stale-pointer lines in functional.md and logical.md after the coupling analysis, 6ade4a85).
- **gate68** (byoo-wt/gate-trees/gate68, head 469f2ac9 = dev 99908758 + U1 to U4): fast tier and Linux CI (ci/gate68) running. gate67 was folded into it on the ACE's order: its fast tier stopped by PID, ci/gate67 and its tree removed. One fast tier at a time from now on.
- **U6** (mvp-cut.md, README.md, terms.md): writer working, from U5's head. gate69 = U5 + TIDY + U6 after gate68.
- Briefs for every WP13 writer and reviewer: work-packages/briefs/wp13/.

| Unit | Agent | Branch | State | Waits on | Done |
|---|---|---|---|---|---|
| WP13-U1 | systems architect, fresh reviewer | WP13-U1 | built | gate68 | functional.md; review PASS, 1 fix round |
| WP13-U2 | systems architect, fresh reviewer | WP13-U2 | built | gate68 | logical.md; review FAIL then PASS (1 fix round) |
| WP13-U3 | trade analyst, fresh reviewer | WP13-U3 | built | gate68 | four studies; review PASS, 1 fix round + tie clause |
| WP13-U4 | trade analyst, fresh reviewer | WP13-U4 | built | gate68 | three studies; review PASS, 1 fix round |
| WP13-U5 | systems architect, fresh reviewer | WP13-U5 | built | gate69 | coupling analysis; review PASS, 1 fix round |
| WP13-TIDY | technical editor, fresh reviewer | WP13-TIDY | built | gate69 | pointers; review FAIL (brief's citation) then PASS |
| WP13-U6 | systems engineer | WP13-U6 | active | | mvp-cut, README, terms |

## State at 26 Dec 04:59 (PM9; supersedes the sections above where they differ)

- **WP13's six units and WP13-TIDY merged into dev at 3d7f3b11** (gate68: macOS fast tier and Linux CI green; gate69: ruff, the 38 record tests and Linux CI green, resting on gate68's fast tier by the ACE's approval). Gate trees, ci/ branches and unit worktrees removed.
- **WP13-TIDY2** (new small unit for the acceptance review's G-2 and G-3: status rows, stale pointers, logical.md §7, full flip-point tables in mcp-image.md and logging-form.md): fresh review PASS, two notes fixed. gate70 (records-only basis, confirmed by the ACE): ruff clean, 38 passed, Linux CI green on ci/gate70. Merged into dev.
- **Acceptance review** (work-packages/WP13-review.md, fresh acceptance reviewer): recommend acceptance; G-1 to G-3 resolved on re-check; open only Linux CI on dev's head. Merged into dev. With the ACE for acceptance.

| Unit | Agent | Branch | State | Waits on | Done |
|---|---|---|---|---|---|
| WP13-U1 to U6, TIDY | writers, fresh reviewers | (removed) | merged | | dev 3d7f3b11 |
| WP13-TIDY2 | technical editor, fresh reviewer | (removed) | merged | | statuses, pointers, flip points; review PASS |
| WP13 acceptance | fresh acceptance reviewer | (removed) | merged | ACE acceptance; Linux CI on dev | WP13-review.md |

## State at 26 Dec 05:07 (PM9; supersedes the sections above where they differ)

- **WP13:** units, TIDY2 and the acceptance review on dev; the ACE accepts on Linux CI green on dev's head (records only).
- **WP14 scope drafted** (work-packages/WP14-scope-of-work.md): six units (U1 conventions and part contracts; U2 couplings; U3 outside bindings; U4 the MCP surface with the operations interface and action contract; U5 the fit check on the working set of 8; U6 the review package, stopping at M5). Fresh check READY, 0 blocking, 6 minor, all fixed (2e9f9914). With the ACE for approval after WP13's acceptance. Briefs: work-packages/briefs/wp14/.

## State at 26 Dec 06:45 (PM9; supersedes the sections above where they differ)

- **WP14 U1 to U4 merged into dev** (e87818d5): `notes/mission-2/architecture/contracts/`, 16 contracts at 0.1. Gate71 (U1) and gate72 (U1 to U4) on the records-only basis; Linux 51937505893 and 51938694427 green. Each unit reviewed fresh, one fix round each.
- **Next: U5** (the fit check), then **U5r**, then **U6** (the review package; stops at M5). Not staffed: PM9 drains here, and PM10 takes WP14 from U5.

| Unit | Agent | Branch | State | Waits on | Done |
|---|---|---|---|---|---|
| WP14-U1 to U4 | interface architects, fresh reviewers | (removed) | merged | | contracts/, e87818d5 |
| WP14-U5 | | | pending | PM10 | |
| WP14-U5r | | | pending | U5 | |
| WP14-U6 | | | pending | U5r | |

## State at 26 Dec 26 Dec 08:35 (ACE; supersedes the sections above where they differ)

- **WP14 accepted** at 6bb5a3d1. No PM ran after PM9; the ACE staffed U5, U5r, WP14-TIDY, WP14-TIDY2, U6 and WP14-TIDY3 directly under the mandate (`WP14-decisions.md`). Gates 73 and 74 were superseded by 75; gate76 carried TIDY3 and the review.
- **Next: M5**, the chief engineer's architecture review of `notes/mission-2/architecture/review-package.md`. Phase 3 (WP15 to WP17) starts after M5.

| Unit | Agent | Worktree | State | Waits on | Result |
|---|---|---|---|---|---|
| WP14-U5 | systems engineer, fresh reviewer | (removed) | merged | | fit-check.md, gate74 |
| WP14-U5r | interface architect, fresh reviewer | (removed) | merged | | contracts revised, gate74 |
| WP14-TIDY | interface architect, fresh reviewer | (removed) | merged | | contracts' gaps, gate74 |
| WP14-TIDY2 | interface architect, fresh reviewer | (removed) | merged | | four contract lines, gate75 |
| WP14-U6 | systems engineer, fresh reviewer | (removed) | merged | | review-package.md, gate75 |
| WP14-TIDY3 | editor, the acceptance reviewer's delta check | (removed) | merged | | three stale lines, gate76 |
| WP14d | PM | dev | done, awaiting acceptance | none: R-15 met on b964d757 | scope approved 21:21; units below merged on dev (fa77bb7a); `briefs/pm-handover.md` |
| WP14d-U1 | technical editor | dev | merged | | A-1 to A-13 applied (ca8240e8); WP14c R-15 filled |
| WP14d-U2 to U5, R1 | architects, reviewer | dev | merged | | D-10, D-1, D-2, D-3 reviewed and fixed |
| WP14d-U6a to U6d, R2, R3 | python developer, reviewers | dev | merged | | core step, board tables, base components, minimal; slot checker |
| WP14d-U7a to U7c, R5 | python developers, reviewer | dev | merged | | letters, eligibility, traceability, sensing, game reduced (R-2, R-3); fixes U8c1 |
| WP14d-U8a, U8b, U8c2, U8d, R6 | python developers, reviewer | dev | merged | | FA-1: Rel_a, reads, listing, executes, expected loss, jobs bound to the case |
| WP14d-U9, U17, U18, R7 | simulation engineer, reviewer | dev | merged | | binding seam, emulated world, clock sensor, stamped stores, simulator seal |
| WP14d-U10, U12, U19, R8 | developers, reviewer | dev | merged | | seat views, crew in the loop (R-16), fixes |
| WP14d-U11, U16, U20, R9 | developers, reviewer | dev | merged | | time example (R-17), placement guide D-11 (R-18), records and requirements (52 tested) |
| WP14d-U13, U13b, U14 | diagram engineer | dev | merged | | functional step and influence figure cross-step fix (rendered and looked at); logical figures (D-6) |
| WP14d-U15 | requirements engineer | dev | merged | | D-7 requirements and glossary |
| WP14d-U21 | haiku | dev | merged | | worker-cap guard (CI failure on 6a78af2e) |
| WP14d-U22 | technical writer | dev | active | | D-8 `logical/README.md` |
| WP14d-R10 | fresh reviewer | dev | active | | whole-package review against R-1 to R-18 (feeds D-9) |
| WP14d-U23 | technical writer | dev | todo | U22, R10 | D-9 `WP14d-review.md` |
| WP14d-U25 to U33 | developers, reviewers | dev | merged | | the extra review round and the re-check minor, each test first and reviewed fresh |
| WP15 | PM (rotated at the ACE's request) | byoo-wt/WP15, branch WP15-int | merge pending | merge to dev after WP14d's full check, full check, CI | D-1..D-8 done; `WP15-review.md` recommends acceptance with gaps noted once R-9 is green |
| WP15-U1 sprints S1 to S9, decisions PD-1 to PD-10 | researchers, trade analysts; fresh reviewers (3 rounds) | WP15-int | done | | all `proposed`; 0 blockers open |
| WP15-U2 test design D-5, physical tests D-6 | test engineers; fresh reviewers | WP15-int | done | | tests/physical: 327 passed, 6 strict xfails (PD-10 remedy) |
| WP15-U3 deployment.md D-4, component-map.md D-1 (with R-12 net), trace.md D-7, generators in spec/physical | writers with tests; fresh reviewers | WP15-int | done | | reviews fixed forward; both generators `--check` clean |
| WP15-U4 WP15-review.md D-8 and morning brief | technical writer | WP15-int | done | | brief 373 words |
| WP18 | PM10 (ACE accepts) | dev | active | U0 to U6 | scope approved by the ACE 27 Dec 2026, 16:35 (`WP18-decisions.md`) |
| WP18-U0 | test engineer | WP18-U0 | todo | | P recorded, kept-battery baseline, pruning list skeleton and its checker |
| WP18-U1 | Python developer | WP18-U1 | todo | | R-6: component map reads the engine from git at b19acf7a |
| WP18-U2 | Python developer | WP18-U2 | todo | | R-7, R-11: count script and vocabulary check run without the deleted paths |
| WP18-U3 | Python developer | WP18-U3 | todo | U0, U1, U2 | engine, surface, entries, registry, their tests, deploy and gate scripts deleted; pyproject, uv.lock, check.sh, CI |
| WP18-U4 | Python developer | WP18-U4 | todo | U3 | scat-tools, baselines, --scat, SCAT job, NOTICE |
| WP18-U5 | technical writer | WP18-U5 | todo | U3 | docs (but images), spikes, MISSION.md, glossary.yaml, amendments; check.sh steps that read docs |
| WP18-U6 | technical writer | WP18-U6 | todo | U3, U4, U5 | first-mission work-package records and briefs; pointers; INDEX; list totals; R-12 search |
