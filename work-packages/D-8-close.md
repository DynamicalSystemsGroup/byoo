# D-8: the close of the decisions log

Mission D-8 asks for the decisions log in its final form: the changed SCAT tests with reasons, the trade-study records, the amendments and R-10 raises, and the breakdown as it ended. This is the first part of WP7's U3 (`WP7-scope-of-work.md`, requirement R-4). The log itself is the per-package files named under "Where the decisions are"; this record lists and points, and repeats no decision. `tests/close/test_d8_close_lists.py` checks each list below against the repository.

**Written at:** `dev` head `446731ab` (23 Dec 2026). **Still open, and entered at the close of WP7:** the states of WP6b-2, WP6e, WP7 and WP8 in the breakdown table, the `Decision: pending` header line of each study (it is stale; see "Trade studies"), and the refresh of `docs/release/readiness.md`. They wait on WP6e and WP8's last unit; nothing here pretends otherwise.

## Changed SCAT tests

SCAT's suite is the regression oracle (mission R-4). The import is the join commit `0ed307ac29dbd0ef070caa0bb82a2bf7b14507c1` of WP4 (`work-packages/WP4-import.md`; the exclusion commit after it changes no test). The paths below are exactly the output of `git diff --name-only 0ed307ac29dbd0ef070caa0bb82a2bf7b14507c1..HEAD -- packages/scat-tools/tests`: ten files. No test was deleted or skipped; each change follows a change the ACE approved.

| Test | Change | Reason | Approving record |
|---|---|---|---|
| `packages/scat-tools/tests/mcp_server/test_stage_enforce.py` | `stage.READING` becomes `READING` imported from `scat_tools.process.instance` (WP5a-U4, `1fe63687`) | a moved constant: the set moved from SCAT's stage module to the process instance; the assertions are unchanged | `work-packages/WP5a-review.md` (the table of every changed SCAT test); `work-packages/WP5a-decisions.md` |
| `packages/scat-tools/tests/views/test_dependencies.py` | first `CORE` gains `byoo`, count 3 to 4 (WP5a-U1, `c3d30477`); then each core requirement and the draw extra must be bounded below and above and admit the locked version (WP8 W-A2, `b5964b0c`, `bf48b1ac`) | the dependency count and bounds are asserted from the declared metadata, and byoo became a declared dependency of scat-tools (F-2); the second change tightens the same test to the release rule that every requirement is bounded | `work-packages/WP5a-review.md`; `work-packages/WP8-decisions.md` (22 Dec 10:08 and 10:41) |
| `packages/scat-tools/tests/test_r7_tbox_equality.py` | the assertion that read `scat:requiredFrom` from the TTL is replaced by three: the annotation is absent, the value equals the pairing's declared threshold, and equals a literal table of the values at `ae1ba7d` (WP5c-U4, `2c877420`, `fe46708a`, `8ac712c6`) | the thresholds moved from the ontology to the pairing's `coupling.ini`; the independent check is kept as a literal table with its source cited, as the ACE required | `work-packages/WP5c-review.md` (R-23 table); `work-packages/WP5c-decisions.md` (20 Dec 19:55, call 3) |
| `packages/scat-tools/tests/checks/test_coverage.py` | the rule count 31 to 32 (WP5d-U8, `8aca196c`) | SCAT gained its 32nd rule, SCAT-RECORDS, so the tests that pin the catalogue's size follow | `work-packages/WP5d-decisions.md` (21 Dec 02:56 and 06:07) |
| `packages/scat-tools/tests/checks/test_scopes.py` | the rule count 31 to 32 (`8aca196c`) | SCAT gained its 32nd rule, so the test that pins the number of rules in its scopes follows | `work-packages/WP5d-decisions.md` |
| `packages/scat-tools/tests/machine/test_closing_guards.py` | the rule count 31 to 32 (WP5d-U8, `c037d70a`) | SCAT gained its 32nd rule, so the guard test that pins the number of catalogue kinds follows | `work-packages/WP5d-decisions.md` |
| `packages/scat-tools/tests/machine/test_harness_coverage.py` | the rule count 31 to 32, in two places (`c037d70a`) | SCAT gained its 32nd rule, so the harness test that pins the number of validated rules follows | `work-packages/WP5d-decisions.md` |
| `packages/scat-tools/tests/scripts/test_rules_without_tests.py` | the rule count 31 to 32 (`c037d70a`) | SCAT gained its 32nd rule, so the test that checks every rule has a seeded test follows its count | `work-packages/WP5d-decisions.md` |
| `packages/scat-tools/tests/independent/test_seeded_defects.py` | one seeded defect added for SCAT-RECORDS (`c037d70a`) | SCAT's own rule that every rule has a seeded test; adding it follows that rule, and no pin was loosened | `work-packages/WP5d-decisions.md` |
| `packages/scat-tools/tests/checks/test_records_rule.py` | a new test: a hand edit of `status` is one warning, and a vault with no store has none (WP5d-U8, `104c31a6`) | the seeded-defect test the catalogue's coverage test asks of every rule | `work-packages/WP5d-decisions.md` |

A note on the record: the WP8 row of 22 Dec 07:19 says SCAT's tests are not changed in byoo; W-A2's change to `test_dependencies.py` followed at 10:08, when the ACE widened W-A2 to the extras, and the final diffs were approved at 10:41. The later rows govern.

## Trade studies

Physical choices that are hard to undo were made by a recorded trade study over stable, available tools, with reuse as is among the alternatives (mission R-12). Each study is a recommendation; the ACE's decision, or the chief engineer's, is in the record named. The header line `Decision: pending` of each study document predates its decision and is left for the markers pass at the close.

| Study | What was decided | Decision record |
|---|---|---|
| `docs/trade-studies/ts1-conformance-engine.md` | TS-1: A, pySHACL as is; the declared rule form is not built (closed 20 Dec 18:15) | `work-packages/WP2-decisions.md` |
| `docs/trade-studies/ts2-ts4-canonical-store-and-process-state.md` | TS-2 and TS-4 (mission D-6): option (iv-a), X_D canonical in SCAT's pages, X_P in a deterministic Turtle store of process records per scope, appended by a command; chosen by the chief engineer | `work-packages/WP2-decisions.md`; `work-packages/MISSION-decisions.md` |
| `docs/trade-studies/ts3-serialization.md` | TS-3: A, pages keep frontmatter and Markdown tables; the records are Turtle | `work-packages/WP2-decisions.md` |
| `docs/trade-studies/joint-consistency.md` | the joint view of TS-1 to TS-4; it decides nothing itself and informed the D-6 decision | `work-packages/WP2-decisions.md` |
| `docs/trade-studies/ts5-records-store-layout-serialisation-and-command.md` | TS-5: L3 one file per record; W1 rdflib's Turtle serializer as it is (a departure from the study's lead); I4 a Python API with a thin command | `work-packages/WP5d-decisions.md` |
| `docs/registry/studies/tsb1-registry-physical-form.md` | TS-B1: C, an RDF catalogue in DCAT 3 read by rdflib, one Turtle descriptor per entry or pairing version | `work-packages/WP6b-1-decisions.md` |
| `docs/registry/studies/tsb2-xp-vocabularies.md` | TS-B2: X2, the base's records mapped to PROV-O outside the base, with an additive EARL layer | `work-packages/WP6b-1-decisions.md` |
| `docs/registry/studies/tsb2-mapping.md` | the mapping table TS-B2 rests on (a part of that study) | `work-packages/WP6b-1-decisions.md` |
| `docs/surface/studies/tsf1-hosting-platform.md` | TS-F1: category only, one long-running OCI container with a persistent volume behind a TLS-terminating proxy; the provider is the chief engineer's | `work-packages/WP6f-decisions.md` |
| `docs/surface/studies/tsf2-shared-store.md` | TS-F2: B, a git repository behind the service with one version ref moved by a conditional `update-ref` | `work-packages/WP6f-decisions.md` |
| `docs/surface/studies/tsf3-identity-provider-and-binding.md` | TS-F3: category Q, the MCP authorisation flow with an OpenID Connect provider; the actor from the environment stays the local option | `work-packages/WP6f-decisions.md` |
| `docs/surface/studies/tsf4-mcp-server-framework.md` | TS-F4: A, the official SDK as locked, on its low-level server, its imports in one module | `work-packages/WP6f-decisions.md` |
| `docs/surface/studies/tsf5-export-forms.md` | TS-F5: W1 and X0, Turtle by rdflib and a generic Markdown writer with a manifest | `work-packages/WP6f-decisions.md` |
| `docs/surface/studies/joint-hosted-choices.md` | the joint view of the hosted choices; it decides nothing itself | `work-packages/WP6f-decisions.md` |

The studies' scripts and checker are indexed in `docs/trade-studies/README.md`.

## Amendments and R-10 raises

Mission amendments, each approved by the chief engineer and carried in `MISSION.md`:

| Amendment | What it changed | Approved |
|---|---|---|
| `work-packages/MISSION-amendment-1.md` | two registries, of process ontologies and of domain ontologies | 21 Dec 08:30 |
| `work-packages/MISSION-amendment-2.md` | personas, scenarios and user-testing loops, as three packages | 21 Dec 19:15 |
| `work-packages/MISSION-amendment-3.md` | an operating surface and data products (the non-goal lifted) | 21 Dec 19:17 |
| `work-packages/MISSION-amendment-4.md` | delivered ready to use: onboarding, documentation, release readiness, recommended future work | in force from 21 Dec 19:27 |

The amendment candidates AC-1 to AC-10 that D-1 raised under mission R-10, as the contracts' traceability answers them (`docs/contracts/traceability.md`, table A) and as the ACE disposed of them (`work-packages/WP3-decisions.md`, 20 Dec 10:22, C-10, for AC-1, 2, 3, 6, 7, 8 and 9; AC-4, AC-5 and AC-10 as table A states them): AC-1, AC-2 and AC-3 adopted as the domain contract's DC-5 to DC-8; AC-4 no amendment (a waiver is a report filter, CC-10); AC-5 deferred, raised only if a contract element is needed; AC-6 adopted as PC-28 and DC-9; AC-7 as PC-22 and PC-26; AC-8 as PC-30 and PC-31; AC-9 as PC-2 and DC-13; AC-10 deferred to `notes/directions/`. None changed `MISSION.md`.

Other raises, each in its package's record: the findings that may amend the mission from the trade studies (`work-packages/WP2-review.md`, the section on R-10 candidates); the contract amendments of WP5f, made under the ACE's OD6 and not touching `MISSION.md` (`work-packages/WP5f-review.md`, the table of amendments); the routed needs and amendment candidates of the ANT pairing (`work-packages/WP6-review.md`); the contract amendments of WP6b-1 (`work-packages/WP6b-1-review.md`, R-13). The split of WP6b into two packages is recorded in `work-packages/MISSION-decisions.md` (22 Dec 02:29).

## The breakdown's final state

The plan is `work-packages/breakdown.md` (a plan, not a contract: it was revisited at each acceptance). The live state is `work-packages/INDEX.md`; the board, `work-packages/board.md`, is the PM's working list and lags the index for some rows. The states below are those the index and the decisions files show at the head named above.

| Package | Goal | State at this head | Records |
|---|---|---|---|
| `WP0` | setup and working agreements | accepted; merged to main with M1 | `work-packages/WP0-review.md` |
| `WP1` | D-1, the commonality and variability record | accepted; M1 | `work-packages/WP1-review.md` |
| `WP2` | trade studies TS-1 to TS-4 | accepted; M2 | `work-packages/WP2-review.md` |
| `WP3` | the contracts, at the logical level | accepted; M2 | `work-packages/WP3-review.md` |
| `WP4` | SCAT brought in with its history | accepted; M2 | `work-packages/WP4-review.md` |
| `WP2b` | converter spike for D-6 | accepted; M2 | `work-packages/WP2b-review.md` |
| `WP5a` | base carved out: process | accepted; M2 | `work-packages/WP5a-review.md` |
| `WP5b` | base carved out: domain | accepted; M2 | `work-packages/WP5b-review.md` |
| `WP5c` | base carved out: coupling, waivers, assembly, test pairings | accepted; M2 | `work-packages/WP5c-review.md` |
| `WP5d` | base carved out: records store and export | accepted; M2 | `work-packages/WP5d-review.md` |
| `WP5e` | base carved out: the rules as plain shapes over loader facts | accepted; M2 | `work-packages/WP5e-review.md` |
| `WP5f` | process mechanics: signatures, plan mode, atomic apply, locality | accepted | `work-packages/WP5f-review.md` |
| `WP6` | the ANT pairing | accepted | `work-packages/WP6-review.md` |
| `WP6c` | user-testing acceptance criteria | accepted | `work-packages/WP6c-review.md` |
| `WP6d` | user-testing personas and scenarios | accepted | `work-packages/WP6d-review.md` |
| `WP6b-1` | the base, contracts and studies of the registries | review delivered; acceptance at M3 | `work-packages/WP6b-1-review.md` |
| `WP6b-2` | the entries, two registries and the nine-pairing matrix | scope approved 23 Dec 20:58; not yet built | `work-packages/WP6b-2-decisions.md` |
| `WP6f` | the operating surface | review delivered; acceptance at M3 | `work-packages/WP6f-review.md` |
| `WP6e` | refinement on the candidate solution | scope drafted; rulings of 23 Dec 20:58 | `work-packages/WP6e-decisions.md` |
| `WP7` | the architecture note and the close | scope approved 23 Dec 20:58; in execution | `work-packages/WP7-decisions.md` |
| `WP8` | onboarding, documentation, release readiness | scope approved 22 Dec; in execution | `work-packages/WP8-decisions.md` |

Milestones: M1 (D-1 and the breakdown) and M2 (the contracts, the base, the SCAT pairing, the storage record) are merged to main; M3 is open. The recommended future work, mission D-13, is `work-packages/future-work.md` today and becomes its own document in WP7's U4.

## Where the decisions are

Every package keeps its own decisions file, in which each approval and acceptance is quoted verbatim with its time. The mission's are in `work-packages/MISSION-decisions.md`.

`work-packages/MISSION-decisions.md`, `work-packages/WP0-decisions.md`, `work-packages/WP1-decisions.md`, `work-packages/WP2-decisions.md`, `work-packages/WP2b-decisions.md`, `work-packages/WP3-decisions.md`, `work-packages/WP4-decisions.md`, `work-packages/WP5a-decisions.md`, `work-packages/WP5b-decisions.md`, `work-packages/WP5c-decisions.md`, `work-packages/WP5d-decisions.md`, `work-packages/WP5e-decisions.md`, `work-packages/WP5f-decisions.md`, `work-packages/WP6-decisions.md`, `work-packages/WP6b-1-decisions.md`, `work-packages/WP6b-2-decisions.md`, `work-packages/WP6c-decisions.md`, `work-packages/WP6d-decisions.md`, `work-packages/WP6e-decisions.md`, `work-packages/WP6f-decisions.md`, `work-packages/WP7-decisions.md`, `work-packages/WP8-decisions.md`.
